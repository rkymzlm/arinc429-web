"""
LabelController — label kütüphanesi (simülatörün tanıdığı label'lar).

Config'e label eklenirken parametreler buradan kopyalanır.
  * Görüntüleme             : herkes
  * Ekleme / düzenleme / silme : yalnızca Admin
"""
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from ..forms import LabelForm
from ..models import KODLAMA, LabelTanimlari
from ..security import ADMIN, giris_gerekli, rol_gerekli
from .crud import ajax_sil, form_kaydet


@giris_gerekli
def label_listesi(request):
    return render(request, "labeller/label_listesi.html", {"labels": LabelTanimlari.objects.all(),
                                                            "kodlamalar": KODLAMA})


@rol_gerekli(ADMIN)
def label_ekle(request):
    return form_kaydet(request, LabelForm, "labeller/label_form.html", "label_listesi", baslik="Label")


@rol_gerekli(ADMIN)
def label_duzenle(request, pk):
    return form_kaydet(request, LabelForm, "labeller/label_form.html", "label_listesi",
                       instance=get_object_or_404(LabelTanimlari, pk=pk), baslik="Label")


@rol_gerekli(ADMIN)
@require_POST
def label_sil(request, pk):
    return ajax_sil(get_object_or_404(LabelTanimlari, pk=pk), "Label")


@rol_gerekli(ADMIN)
@require_POST
def label_aktif_degistir(request, pk):
    """AJAX: listede anahtar (switch) ile label'ı config'lere eklenebilir / eklenemez yapar."""
    lbl = get_object_or_404(LabelTanimlari, pk=pk)
    lbl.aktif = not lbl.aktif
    lbl.save(update_fields=["aktif"])
    return JsonResponse({"ok": True, "aktif": lbl.aktif,
                         "mesaj": f"Label {lbl.label_oktal} {'etkin' if lbl.aktif else 'devre dışı'}."})
