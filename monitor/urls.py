"""URL yönlendirmeleri: her URL bir Controller fonksiyonuna (action) bağlanır."""
from django.urls import path

from .controllers import (admin_controller as admin, auth_controller as auth, json_controller as cfg,
                          label_controller as lbl, ontest_controller as tst)

urlpatterns = [
    # --- Kimlik doğrulama
    path("giris/", auth.giris, name="giris"),
    path("kayit/", auth.kayit, name="kayit"),
    path("cikis/", auth.cikis, name="cikis"),
    path("profil/", auth.profil, name="profil"),

    # --- JSON config'leri (ana sayfa)
    path("", cfg.config_listesi, name="anasayfa"),
    path("configler/", cfg.config_listesi, name="config_listesi"),
    path("configler/yeni/", cfg.config_ekle, name="config_ekle"),
    path("configler/<int:pk>/", cfg.config_detay, name="config_detay"),
    path("configler/<int:pk>/duzenle/", cfg.config_duzenle, name="config_duzenle"),
    path("configler/<int:pk>/sil/", cfg.config_sil, name="config_sil"),
    path("configler/<int:pk>/label/", cfg.config_label_ekle, name="config_label_ekle"),
    path("configler/<int:pk>/test/", cfg.config_test_et, name="config_test"),
    path("configler/<int:pk>/json/", cfg.config_json_indir, name="config_json"),
    path("config-labelleri/<int:pk>/kaydet/", cfg.config_label_kaydet, name="config_label_kaydet"),
    path("config-labelleri/<int:pk>/sil/", cfg.config_label_sil, name="config_label_sil"),

    # --- Test raporu (config ekranındaki "rapor" linki) ve JSON indirme geçmişi
    path("testler/<int:pk>/", tst.test_detay, name="test_detay"),
    path("indirmeler/", tst.indirme_gecmisi, name="indirme_gecmisi"),

    # --- Label kütüphanesi
    path("labeller/", lbl.label_listesi, name="label_listesi"),
    path("labeller/yeni/", lbl.label_ekle, name="label_ekle"),
    path("labeller/<int:pk>/duzenle/", lbl.label_duzenle, name="label_duzenle"),
    path("labeller/<int:pk>/sil/", lbl.label_sil, name="label_sil"),
    path("labeller/<int:pk>/aktif/", lbl.label_aktif_degistir, name="label_aktif"),

    # --- Kullanıcı yönetimi (Admin)
    path("yonetim/kullanicilar/", admin.kullanici_listesi, name="kullanici_listesi"),
    path("yonetim/kullanicilar/yeni/", admin.kullanici_ekle, name="kullanici_ekle"),
    path("yonetim/kullanicilar/<int:pk>/duzenle/", admin.kullanici_duzenle, name="kullanici_duzenle"),
    path("yonetim/kullanicilar/<int:pk>/rol/", admin.kullanici_rol, name="kullanici_rol"),
    path("yonetim/kullanicilar/<int:pk>/aktif/", admin.kullanici_aktif, name="kullanici_aktif"),
    path("yonetim/kullanicilar/<int:pk>/sil/", admin.kullanici_sil, name="kullanici_sil"),

    # --- JSON önizleme (AJAX)
    path("api/configler/<int:pk>/json/", cfg.api_config_json, name="api_config_json"),
]
