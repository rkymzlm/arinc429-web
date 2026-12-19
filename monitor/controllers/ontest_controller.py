"""TestController — tek bir testin raporu ve JSON indirme geçmişi (görüntüleme).
Config'lerin test durumu config listesinde gösterildiği için ayrı bir test listesi yoktur."""
from django.shortcuts import get_object_or_404, render

from ..models import JsonIndirmeleri, TestBulgulari, TestCalistirmalari
from ..security import giris_gerekli
from ..services.config_test import KURAL_ADLARI


@giris_gerekli
def test_detay(request, pk):
    run = get_object_or_404(TestCalistirmalari.objects.select_related("config", "kullanici"), pk=pk)
    bulgular = sorted(TestBulgulari.objects.filter(calistirma=run),
                      key=lambda b: (b.seviye != "HATA", b.label_oktal or ""))
    for b in bulgular:
        b.kural_adi = KURAL_ADLARI.get(b.kural, b.kural)
    return render(request, "testler/test_detay.html", {
        "run": run, "bulgular": bulgular,
        "indirmeler": JsonIndirmeleri.objects.filter(calistirma=run).select_related("kullanici"),
    })


@giris_gerekli
def indirme_gecmisi(request):
    return render(request, "testler/indirme_gecmisi.html", {
        "indirmeler": JsonIndirmeleri.objects.select_related("config", "kullanici", "calistirma")[:200]})
