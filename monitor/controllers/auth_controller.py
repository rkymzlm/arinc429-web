"""AuthController — giriş, kayıt, çıkış ve kullanıcının kendi profili."""
from datetime import datetime

from django.contrib import messages
from django.contrib.auth.hashers import check_password
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods, require_POST

from ..forms import GirisForm, KayitForm, ParolaDegistirForm
from ..models import Kullanicilar, Roller
from ..security import IZLEYICI, dogrula, giris_gerekli, hash_parola, oturum_ac, oturum_kapat


@require_http_methods(["GET", "POST"])
def giris(request):
    if request.kullanici:
        return redirect("anasayfa")
    form = GirisForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        k = dogrula(form.cleaned_data["kullanici_adi"], form.cleaned_data["parola"])
        if k:
            oturum_ac(request, k)
            Kullanicilar.objects.filter(pk=k.pk).update(son_giris=datetime.now())
            messages.success(request, f"Hoş geldiniz, {k.tam_ad}.")
            nxt = request.GET.get("next", "")
            if url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
                return redirect(nxt)
            return redirect("anasayfa")
        form.add_error(None, "Kullanıcı adı/parola hatalı ya da hesap pasif.")
    return render(request, "auth/giris.html", {"form": form})


@require_http_methods(["GET", "POST"])
def kayit(request):
    if request.kullanici:
        return redirect("anasayfa")
    form = KayitForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        k = Kullanicilar.objects.create(
            ad=d["ad"], soyad=d["soyad"], kullanici_adi=d["kullanici_adi"], eposta=d["eposta"],
            parola_hash=hash_parola(d["parola"]),
            rol=Roller.objects.get(rol_adi=IZLEYICI),        # yeni kayıtlar en düşük yetkiyle başlar
        )
        oturum_ac(request, k)
        messages.success(request, "Kaydınız oluşturuldu. Rolünüz: İzleyici (yetki yükseltme için yöneticiye başvurun).")
        return redirect("anasayfa")
    return render(request, "auth/kayit.html", {"form": form})


@require_POST
def cikis(request):
    oturum_kapat(request)
    messages.info(request, "Oturum kapatıldı.")
    return redirect("giris")


@giris_gerekli
@require_http_methods(["GET", "POST"])
def profil(request):
    form = ParolaDegistirForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        k = request.kullanici
        if not check_password(form.cleaned_data["mevcut"], k.parola_hash):
            form.add_error("mevcut", "Mevcut parola hatalı.")
        else:
            k.parola_hash = hash_parola(form.cleaned_data["yeni"])
            k.save(update_fields=["parola_hash"])
            oturum_ac(request, k)
            messages.success(request, "Parolanız güncellendi.")
            return redirect("profil")
    return render(request, "auth/profil.html", {"form": form})
