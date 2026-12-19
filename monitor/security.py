"""
Kimlik doğrulama (Authentication) ve yetkilendirme (Authorization).

Kullanıcılar veritabanındaki `kullanicilar` tablosunda, parolalar PBKDF2-SHA256 özeti olarak
saklanır. Giriş yapan kullanıcının kimliği imzalı oturum çerezinde tutulur.

  * CurrentUserMiddleware : Her istekte oturumdaki kullanıcıyı yükler -> request.kullanici
  * @giris_gerekli         : Giriş yapmamış kullanıcıyı giriş sayfasına yönlendirir
  * @rol_gerekli(...)      : Rolü yetmeyen kullanıcıya 403 döner (AJAX isteklerinde JSON)

Rol hiyerarşisi:  Admin  >  Muhendis  >  Izleyici
"""
from functools import wraps

from django.contrib.auth.hashers import check_password, make_password
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse

from .models import Kullanicilar

SESSION_KEY = "kullanici_id"

ADMIN, MUHENDIS, IZLEYICI = "Admin", "Muhendis", "Izleyici"
YAZMA_ROLLERI = (ADMIN, MUHENDIS)

hash_parola = make_password


def dogrula(kullanici_adi: str, parola: str):
    """Kullanıcı adı/e-posta + parola doğrular; başarılıysa Kullanicilar nesnesi döner."""
    k = (Kullanicilar.objects.select_related("rol")
         .filter(kullanici_adi__iexact=kullanici_adi).first()
         or Kullanicilar.objects.select_related("rol").filter(eposta__iexact=kullanici_adi).first())
    if k and k.aktif and check_password(parola, k.parola_hash):
        return k
    return None


def oturum_ac(request, kullanici):
    request.session.cycle_key()                   # oturum sabitleme (session fixation) önlemi
    request.session[SESSION_KEY] = kullanici.kullanici_id


def oturum_kapat(request):
    request.session.flush()


class CurrentUserMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.kullanici = None
        uid = request.session.get(SESSION_KEY)
        if uid:
            k = Kullanicilar.objects.select_related("rol").filter(kullanici_id=uid, aktif=True).first()
            if k is None:                            # kullanıcı silinmiş/pasifleştirilmiş
                request.session.flush()
            request.kullanici = k
        return self.get_response(request)


def _is_ajax(request):
    return (request.headers.get("x-requested-with") == "XMLHttpRequest"
            or request.path.startswith("/api/"))


def giris_gerekli(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if request.kullanici is None:
            if _is_ajax(request):
                return JsonResponse({"ok": False, "hata": "Oturum açmanız gerekiyor."}, status=401)
            return redirect(f"{reverse('giris')}?next={request.get_full_path()}")
        return view(request, *args, **kwargs)
    return wrapper


def rol_gerekli(*roller):
    def decorator(view):
        @wraps(view)
        @giris_gerekli
        def wrapper(request, *args, **kwargs):
            if request.kullanici.rol.rol_adi not in roller:
                if _is_ajax(request):
                    return JsonResponse({"ok": False, "hata": "Bu işlem için yetkiniz yok."}, status=403)
                return render(request, "hata_403.html", {"gerekli_roller": roller}, status=403)
            return view(request, *args, **kwargs)
        return wrapper
    return decorator


def user_context(request):
    """Şablonlarda {{ kullanici }}, {{ yazabilir }}, {{ admin_mi }} değişkenleri."""
    k = getattr(request, "kullanici", None)
    rol = k.rol.rol_adi if k else None
    return {"kullanici": k, "rol": rol, "yazabilir": rol in YAZMA_ROLLERI, "admin_mi": rol == ADMIN}
