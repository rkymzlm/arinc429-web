"""AdminController — kullanıcı yönetimi (sadece Admin rolü)."""
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from django.contrib import messages
from django.shortcuts import redirect

from ..forms import KullaniciEkleForm, KullaniciForm
from ..models import Kullanicilar, Roller
from ..security import ADMIN, hash_parola, rol_gerekli
from .crud import ajax_sil, form_kaydet


@rol_gerekli(ADMIN)
def kullanici_listesi(request):
    kullanicilar = list(Kullanicilar.objects.select_related("rol"))
    for k in kullanicilar:
        k.ben = _kendisi_mi(request, k)
    return render(request, "admin/kullanici_listesi.html", {"kullanicilar": kullanicilar, "roller": Roller.objects.all()})


@rol_gerekli(ADMIN)
def kullanici_ekle(request):
    """Admin yeni kullanıcı tanımlar ve rolünü seçer."""
    form = KullaniciEkleForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        Kullanicilar.objects.create(ad=d["ad"], soyad=d["soyad"], kullanici_adi=d["kullanici_adi"],
                                    eposta=d["eposta"], parola_hash=hash_parola(d["parola"]), rol=d["rol"])
        messages.success(request, f"{d['kullanici_adi']} kullanıcısı {d['rol']} rolüyle oluşturuldu.")
        return redirect("kullanici_listesi")
    return render(request, "partials/form_sayfa.html", {"form": form, "baslik": "Kullanıcı", "yeni": True,
                                                        "geri": "kullanici_listesi"})


@rol_gerekli(ADMIN)
def kullanici_duzenle(request, pk):
    k = get_object_or_404(Kullanicilar, pk=pk)
    return form_kaydet(request, KullaniciForm, "partials/form_sayfa.html", "kullanici_listesi", instance=k,
                       baslik="Kullanıcı", extra={"geri": "kullanici_listesi"})


def _kendisi_mi(request, k):
    return k.kullanici_id == request.kullanici.kullanici_id


@rol_gerekli(ADMIN)
@require_POST
def kullanici_rol(request, pk):
    """AJAX: tablo içindeki açılır listeden rol değiştirme."""
    k = get_object_or_404(Kullanicilar, pk=pk)
    if _kendisi_mi(request, k):
        return JsonResponse({"ok": False, "hata": "Kendi rolünüzü değiştiremezsiniz."}, status=400)
    k.rol = get_object_or_404(Roller, pk=request.POST.get("rol_id"))
    k.save(update_fields=["rol"])
    return JsonResponse({"ok": True, "mesaj": f"{k.kullanici_adi} → {k.rol.rol_adi}"})


@rol_gerekli(ADMIN)
@require_POST
def kullanici_aktif(request, pk):
    k = get_object_or_404(Kullanicilar, pk=pk)
    if _kendisi_mi(request, k):
        return JsonResponse({"ok": False, "hata": "Kendi hesabınızı pasifleştiremezsiniz."}, status=400)
    k.aktif = not k.aktif
    k.save(update_fields=["aktif"])
    return JsonResponse({"ok": True, "aktif": k.aktif,
                         "mesaj": f"{k.kullanici_adi} {'aktif' if k.aktif else 'pasif'} yapıldı."})


@rol_gerekli(ADMIN)
@require_POST
def kullanici_sil(request, pk):
    k = get_object_or_404(Kullanicilar, pk=pk)
    if _kendisi_mi(request, k):
        return JsonResponse({"ok": False, "hata": "Kendi hesabınızı silemezsiniz."}, status=400)
    return ajax_sil(k, "Kullanıcı")
