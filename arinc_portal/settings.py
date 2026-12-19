"""
ARINC 429 Veri İzleme ve Test Yönetim Sistemi — Django ayarları.

Mimari notları:
  * DATABASE FIRST: Şema database/schema.sql dosyasındadır. Modeller inspectdb ile
    üretilmiştir ve `managed = False` olduğu için Django migration çalıştırılmaz.
  * Kimlik doğrulama Django'nun hazır auth tabloları yerine, kendi tasarladığımız
    `kullanicilar` / `roller` tabloları üzerinden yapılır (monitor/security.py).
  * Oturum verisi imzalı çerezde tutulur; bu sayede veritabanında Django'ya ait
    hiçbir tablo bulunmaz.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get("ARINC_SECRET_KEY", "dev-only-arinc429-portal-change-me-in-production-3f9a1c")
DEBUG = os.environ.get("ARINC_DEBUG", "1") == "1"
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "monitor",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "monitor.security.CurrentUserMiddleware",
]

ROOT_URLCONF = "arinc_portal.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.messages.context_processors.messages",
                "monitor.security.user_context",
            ],
        },
    },
]

WSGI_APPLICATION = "arinc_portal.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "database" / "arinc429.db",
        "OPTIONS": {"init_command": "PRAGMA foreign_keys = ON;"},
    }
}

# Oturum: imzalı çerez (DB tablosu gerektirmez), tarayıcı kapanınca biter, 8 saat geçerli
SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_AGE = 8 * 60 * 60
SESSION_EXPIRE_AT_BROWSER_CLOSE = True
MESSAGE_STORAGE = "django.contrib.messages.storage.cookie.CookieStorage"

PASSWORD_HASHERS = ["django.contrib.auth.hashers.PBKDF2PasswordHasher"]

LANGUAGE_CODE = "tr"
TIME_ZONE = "Europe/Istanbul"
USE_I18N = True
USE_TZ = False

STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.AutoField"

LOGIN_URL = "/giris/"
