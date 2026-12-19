"""Konfigürasyon ekranlarında tekrar eden ekle/düzenle/sil akışı için küçük yardımcılar."""
from django.contrib import messages
from django.db import IntegrityError, transaction
from django.http import JsonResponse
from django.shortcuts import redirect, render


def form_kaydet(request, form_class, template, basari_url, instance=None, baslik="", extra=None, on_save=None):
    """GET: formu göster, POST: doğrula + kaydet + yönlendir."""
    form = form_class(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                obj = form.save(commit=False)
                if on_save:
                    on_save(obj)
                obj.save()
        except IntegrityError as e:
            form.add_error(None, f"Veritabanı kısıtı ihlali: {e}")
        else:
            messages.success(request, f"{baslik} kaydedildi.")
            return redirect(basari_url)
    ctx = {"form": form, "baslik": baslik, "yeni": instance is None, "nesne": instance}
    ctx.update(extra or {})
    return render(request, template, ctx)


def ajax_sil(obj, ad: str):
    """AJAX ile silme. FK kısıtı varsa (kayıt başka tabloda kullanılıyorsa) anlamlı hata döner."""
    try:
        with transaction.atomic():
            obj.delete()
    except IntegrityError:
        return JsonResponse({"ok": False, "hata": f"{ad} başka kayıtlar tarafından kullanıldığı için silinemez."},
                            status=409)
    return JsonResponse({"ok": True, "mesaj": f"{ad} silindi."})
