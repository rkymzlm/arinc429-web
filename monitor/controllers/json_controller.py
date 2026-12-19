"""
JsonController — simülatöre verilecek JSON config'lerinin hazırlanması.

Akış:  config oluştur  →  label ekle + değer gir  →  TEST ET  →  JSON indir

Yetkiler:
  * Admin    : config oluşturur; label ekler (kütüphaneden veya sıfırdan); label'ın TÜM
               alanlarını (bitmap, aralık, çözünürlük, kodlama, kanal, hız, değer) değiştirir
  * Mühendis : config oluşturur; kütüphaneden label ekler; yalnızca DEĞER girer
  * İzleyici : config'leri görür, test eder, JSON indirir
  * Test ve JSON indirme: herkes. JSON yalnızca config'in son hali testten hatasız geçtiyse indirilir.
Bu sistem değerleri ENCODE ETMEZ ve simülatörle haberleşmez; sadece JSON dosyası üretir.
"""
from datetime import datetime

from django.contrib import messages
from django.db.models import Count, Max
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.views.decorators.http import require_GET, require_POST

from ..forms import ConfigForm, ConfigLabelAdminForm, ConfigLabelDegerForm
from ..models import ConfigLabelleri, JsonConfigleri, JsonIndirmeleri, LabelTanimlari, TestCalistirmalari
from ..security import ADMIN, MUHENDIS, giris_gerekli, rol_gerekli
from ..services import config_json, config_test
from .crud import ajax_sil

LABEL_ALANLARI = ["label_oktal", "ad", "birim", "format", "lsb", "msb", "min_deger", "max_deger",
                  "cozunurluk", "kodlama", "rx_kanal", "tx_kanal", "bus_hizi"]


def _degisti(config_id):
    """Config değişince zaman damgasını günceller; önceki test JSON indirmeye artık yetmez."""
    JsonConfigleri.objects.filter(pk=config_id).update(son_degisiklik=datetime.now())


def _kart_html(request, k):
    """Bir label kartını HTML olarak üretir (sayfa ilk açılışta ve AJAX ile eklemede aynı şablon)."""
    k.denetim = config_test.deger_denetle(k)
    k.ipucu = config_test.ipucu(k)
    return render_to_string("configler/_label_kart.html", {"k": k}, request=request)


# ------------------------------------------------------------------ Config'ler
@giris_gerekli
def config_listesi(request):
    configler = list(JsonConfigleri.objects.select_related("olusturan")
                     .annotate(label_sayisi=Count("configlabelleri", distinct=True),
                               indirme_sayisi=Count("jsonindirmeleri", distinct=True)))
    son = {}
    for r in TestCalistirmalari.objects.order_by("-calistirma_id"):
        son.setdefault(r.config_id, r)
    for c in configler:
        c.son_test = son.get(c.config_id)
        c.guncel = bool(c.son_test and c.son_test.tarih >= c.son_degisiklik)
    return render(request, "configler/config_listesi.html", {"configler": configler})


@rol_gerekli(ADMIN, MUHENDIS)
def config_ekle(request):
    form = ConfigForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        c = form.save(commit=False)
        c.olusturan = request.kullanici
        c.save()
        messages.success(request, "Config oluşturuldu. Şimdi label ekleyip değerlerini girin.")
        return redirect("config_detay", pk=c.config_id)
    return render(request, "configler/config_form.html", {"form": form, "yeni": True})


@rol_gerekli(ADMIN, MUHENDIS)
def config_duzenle(request, pk):
    c = get_object_or_404(JsonConfigleri, pk=pk)
    form = ConfigForm(request.POST or None, instance=c)
    if request.method == "POST" and form.is_valid():
        c = form.save(commit=False)
        c.son_degisiklik = datetime.now()
        c.save()
        messages.success(request, "Config bilgileri kaydedildi.")
        return redirect("config_detay", pk=c.config_id)
    return render(request, "configler/config_form.html", {"form": form, "nesne": c})


@rol_gerekli(ADMIN, MUHENDIS)
@require_POST
def config_sil(request, pk):
    return ajax_sil(get_object_or_404(JsonConfigleri, pk=pk), "Config")


@giris_gerekli
def config_detay(request, pk):
    c = get_object_or_404(JsonConfigleri.objects.select_related("olusturan"), pk=pk)
    labeller = list(ConfigLabelleri.objects.filter(config=c))
    son = TestCalistirmalari.objects.filter(config=c).first()
    return render(request, "configler/config_detay.html", {
        "c": c,
        "kartlar": [_kart_html(request, k) for k in labeller],
        "label_sayisi": len(labeller),
        "kutuphane": LabelTanimlari.objects.filter(aktif=True),
        "son_test": son,
        "son_guncel": bool(son and son.tarih >= c.son_degisiklik),
        "gecerli_test": config_test.gecerli_test(c),
        "indirmeler": JsonIndirmeleri.objects.filter(config=c).select_related("kullanici")[:5],
    })


# ------------------------------------------------------------------ Config label'ları (AJAX)
@rol_gerekli(ADMIN, MUHENDIS)
@require_POST
def config_label_ekle(request, pk):
    """Kütüphaneden label ekler (parametreler kopyalanır). Admin 'bos=1' ile sıfırdan label ekleyebilir."""
    c = get_object_or_404(JsonConfigleri, pk=pk)
    sira = (ConfigLabelleri.objects.filter(config=c).aggregate(m=Max("sira"))["m"] or 0) + 1
    if request.POST.get("bos") == "1":
        if request.kullanici.rol.rol_adi != ADMIN:
            return JsonResponse({"ok": False, "hata": "Kütüphanede olmayan label'ı yalnızca Admin ekleyebilir."},
                                status=403)
        k = ConfigLabelleri.objects.create(config=c, sira=sira, label_oktal="000", ad="Yeni label", birim="",
                                           lsb=9, msb=28, min_deger=0, max_deger=100, cozunurluk=1,
                                           kodlama="bnr", rx_kanal=0, tx_kanal=0, bus_hizi="HS")
    else:
        lb = LabelTanimlari.objects.filter(pk=request.POST.get("label_id"), aktif=True).first()
        if lb is None:
            return JsonResponse({"ok": False, "hata": "Eklenecek label'ı listeden seçin."}, status=400)
        k = ConfigLabelleri.objects.create(config=c, kaynak_label=lb, sira=sira,
                                           **{a: getattr(lb, a) for a in LABEL_ALANLARI})
    _degisti(c.config_id)
    return JsonResponse({"ok": True, "mesaj": f"{k.label_oktal} — {k.ad} eklendi.", "html": _kart_html(request, k)})


@rol_gerekli(ADMIN, MUHENDIS)
@require_POST
def config_label_kaydet(request, pk):
    """Kartın alanlarını kaydeder. Admin tüm alanları, Mühendis yalnızca değeri gönderebilir.
    Tip hatası olan alanlar (örn. LSB'ye harf) kaydedilmez; değer metin olarak kaydedilir ve denetlenir."""
    k = get_object_or_404(ConfigLabelleri, pk=pk)
    admin = request.kullanici.rol.rol_adi == ADMIN
    form = (ConfigLabelAdminForm if admin else ConfigLabelDegerForm)(request.POST, instance=k)
    if not form.is_valid():
        return JsonResponse({"ok": False, "hatalar": {f: [str(e) for e in errs] for f, errs in form.errors.items()}},
                            status=400)
    k = form.save()
    _degisti(k.config_id)
    denetim = config_test.deger_denetle(k)
    return JsonResponse({"ok": True, "denetim": [{"seviye": b.seviye, "mesaj": b.mesaj} for b in denetim],
                         "baslik": f"{k.label_oktal} · {k.ad}"})


@rol_gerekli(ADMIN, MUHENDIS)
@require_POST
def config_label_sil(request, pk):
    k = get_object_or_404(ConfigLabelleri, pk=pk)
    config_id = k.config_id
    resp = ajax_sil(k, "Label")
    _degisti(config_id)
    return resp


# ------------------------------------------------------------------ Test ve JSON (herkes)
@giris_gerekli
@require_POST
def config_test_et(request, pk):
    """AJAX: config'i test eder, bulguları döner."""
    c = get_object_or_404(JsonConfigleri, pk=pk)
    run, bulgular = config_test.calistir(c, request.kullanici)
    return JsonResponse({
        "ok": True, "calistirma_id": run.calistirma_id, "sonuc": run.sonuc,
        "hata": run.hata_sayisi, "uyari": run.uyari_sayisi, "json_izinli": run.sonuc != "BASARISIZ",
        "bulgular": [{"seviye": b.seviye, "kural_adi": b.kural_adi, "label": b.label_oktal,
                      "kayit_id": b.kayit_id, "mesaj": b.mesaj}
                     for b in sorted(bulgular, key=lambda x: x.seviye != "HATA")],
    })


@giris_gerekli
def config_json_indir(request, pk):
    """Simülatöre yüklenecek JSON dosyası. Geçerli bir test yoksa indirilmez."""
    c = get_object_or_404(JsonConfigleri, pk=pk)
    test = config_test.gecerli_test(c)
    if test is None:
        messages.error(request, "JSON indirmeden önce config'i test edin; test hatasız geçmeli.")
        return redirect("config_detay", pk=pk)
    labeller = list(ConfigLabelleri.objects.filter(config=c))
    icerik = config_json.metin(config_json.belge(c, labeller, test))
    ad = config_json.dosya_adi(c)
    JsonIndirmeleri.objects.create(config=c, calistirma=test, kullanici=request.kullanici, dosya_adi=ad,
                                   label_sayisi=len(labeller), sha256=config_json.sha256(icerik))
    resp = HttpResponse(icerik, content_type="application/json; charset=utf-8")
    resp["Content-Disposition"] = f'attachment; filename="{ad}"'
    return resp


@giris_gerekli
@require_GET
def api_config_json(request, pk):
    """AJAX: JSON'un sayfada önizlemesi (kayıt oluşturmaz)."""
    c = get_object_or_404(JsonConfigleri, pk=pk)
    belge = config_json.belge(c, ConfigLabelleri.objects.filter(config=c), config_test.gecerli_test(c))
    return JsonResponse(belge, json_dumps_params={"ensure_ascii": False})
