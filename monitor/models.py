"""
MODEL katmanı — DATABASE FIRST

Bu sınıflar `database/schema.sql` ile oluşturulan veritabanından
`python manage.py inspectdb` komutuyla ÜRETİLMİŞTİR
(ham çıktı: database/models_inspectdb_output.py).

Üretilen koda yalnızca şu düzenlemeler yapılmıştır:
  * Okunabilirlik için max_length, __str__ ve sıralama (ordering)
  * Django'nun INSERT sırasında NULL göndermemesi için varsayılan değerler (default)
  * Arayüzde seçim listeleri için choices
Tablo adları, sütun adları ve ilişkiler veritabanındaki ile birebir aynıdır.
`managed = False` sayesinde Django bu tabloları oluşturmaz/değiştirmez (migration yok).
"""
from datetime import datetime

from django.db import models

KODLAMA = [("bnr", "BNR (ikili sayı)"), ("bcd", "BCD (ondalık hane)"), ("char", "CHAR (karakter)")]
FORMAT = [("", "—"), ("hr_min", "Saat:Dakika (hr_min)"), ("date", "Tarih (date)")]
BUS_HIZI = [("HS", "HS (yüksek hız)"), ("LS", "LS (düşük hız)"), ("Auto", "Auto")]


class Roller(models.Model):
    rol_id = models.AutoField(primary_key=True)
    rol_adi = models.CharField(unique=True, max_length=30)
    aciklama = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        managed = False
        db_table = "roller"
        ordering = ["rol_id"]

    def __str__(self):
        return self.rol_adi


class Kullanicilar(models.Model):
    kullanici_id = models.AutoField(primary_key=True)
    ad = models.CharField(max_length=50)
    soyad = models.CharField(max_length=50)
    kullanici_adi = models.CharField(unique=True, max_length=30)
    eposta = models.CharField(unique=True, max_length=100)
    parola_hash = models.CharField(max_length=255)
    rol = models.ForeignKey(Roller, models.DO_NOTHING)
    aktif = models.BooleanField(default=True)
    kayit_tarihi = models.DateTimeField(default=datetime.now)
    son_giris = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = "kullanicilar"
        ordering = ["kullanici_id"]

    def __str__(self):
        return f"{self.ad} {self.soyad}"

    @property
    def tam_ad(self):
        return f"{self.ad} {self.soyad}"


class LabelTanimlari(models.Model):
    """Label kütüphanesi: simülatörün tanıdığı label'lar ve varsayılan parametreleri."""
    label_id = models.AutoField(primary_key=True)
    label_oktal = models.CharField(max_length=3)
    ad = models.CharField(max_length=80)
    birim = models.CharField(max_length=20, default="", blank=True)
    format = models.CharField(max_length=10, choices=FORMAT, blank=True, null=True)
    lsb = models.IntegerField()
    msb = models.IntegerField()
    min_deger = models.FloatField(default=0)
    max_deger = models.FloatField(default=0)
    cozunurluk = models.FloatField(default=1)
    kodlama = models.CharField(max_length=4, choices=KODLAMA)
    rx_kanal = models.IntegerField(default=0)
    tx_kanal = models.IntegerField(default=0)
    bus_hizi = models.CharField(max_length=4, choices=BUS_HIZI, default="HS")
    aktif = models.BooleanField(default=True)

    class Meta:
        managed = False
        db_table = "label_tanimlari"
        ordering = ["label_oktal", "tx_kanal"]

    def __str__(self):
        return f"{self.label_oktal} — {self.ad}"


class JsonConfigleri(models.Model):
    """Simülatöre verilecek bir JSON dosyası."""
    config_id = models.AutoField(primary_key=True)
    config_adi = models.CharField(unique=True, max_length=80)
    aciklama = models.CharField(max_length=300, blank=True, null=True)
    olusturan = models.ForeignKey(Kullanicilar, models.DO_NOTHING)
    olusturma_tarihi = models.DateTimeField(default=datetime.now)
    son_degisiklik = models.DateTimeField(default=datetime.now)

    class Meta:
        managed = False
        db_table = "json_configleri"
        ordering = ["config_adi"]

    def __str__(self):
        return self.config_adi


class ConfigLabelleri(models.Model):
    """Config'teki bir label: kütüphaneden kopyalanan parametreler + girilen değer."""
    kayit_id = models.AutoField(primary_key=True)
    config = models.ForeignKey(JsonConfigleri, models.DO_NOTHING)
    kaynak_label = models.ForeignKey(LabelTanimlari, models.DO_NOTHING, blank=True, null=True)
    sira = models.IntegerField(default=0)
    label_oktal = models.CharField(max_length=3)
    ad = models.CharField(max_length=80)
    birim = models.CharField(max_length=20, default="", blank=True)
    format = models.CharField(max_length=10, choices=FORMAT, blank=True, null=True)
    lsb = models.IntegerField()
    msb = models.IntegerField()
    min_deger = models.FloatField(default=0)
    max_deger = models.FloatField(default=0)
    cozunurluk = models.FloatField(default=1)
    kodlama = models.CharField(max_length=4, choices=KODLAMA)
    rx_kanal = models.IntegerField(default=0)
    tx_kanal = models.IntegerField(default=0)
    bus_hizi = models.CharField(max_length=4, choices=BUS_HIZI, default="HS")
    deger = models.CharField(max_length=40, blank=True, null=True)

    class Meta:
        managed = False
        db_table = "config_labelleri"
        ordering = ["sira", "kayit_id"]

    def __str__(self):
        return f"{self.label_oktal} — {self.ad}"


class TestCalistirmalari(models.Model):
    SONUC = [("BASARILI", "Başarılı"), ("UYARILI", "Uyarılı"), ("BASARISIZ", "Başarısız")]

    calistirma_id = models.AutoField(primary_key=True)
    config = models.ForeignKey(JsonConfigleri, models.DO_NOTHING)
    kullanici = models.ForeignKey(Kullanicilar, models.DO_NOTHING)
    tarih = models.DateTimeField(default=datetime.now)
    sonuc = models.CharField(max_length=10, choices=SONUC)
    label_sayisi = models.IntegerField(default=0)
    hata_sayisi = models.IntegerField(default=0)
    uyari_sayisi = models.IntegerField(default=0)

    class Meta:
        managed = False
        db_table = "test_calistirmalari"
        ordering = ["-calistirma_id"]


class TestBulgulari(models.Model):
    bulgu_id = models.AutoField(primary_key=True)
    calistirma = models.ForeignKey(TestCalistirmalari, models.DO_NOTHING)
    seviye = models.CharField(max_length=5)
    kural = models.CharField(max_length=20)
    label_oktal = models.CharField(max_length=3, blank=True, null=True)
    mesaj = models.CharField(max_length=300)

    class Meta:
        managed = False
        db_table = "test_bulgulari"
        ordering = ["bulgu_id"]


class JsonIndirmeleri(models.Model):
    indirme_id = models.AutoField(primary_key=True)
    config = models.ForeignKey(JsonConfigleri, models.DO_NOTHING)
    calistirma = models.ForeignKey(TestCalistirmalari, models.DO_NOTHING)
    kullanici = models.ForeignKey(Kullanicilar, models.DO_NOTHING)
    tarih = models.DateTimeField(default=datetime.now)
    dosya_adi = models.CharField(max_length=120)
    label_sayisi = models.IntegerField()
    sha256 = models.CharField(max_length=64)

    class Meta:
        managed = False
        db_table = "json_indirmeleri"
        ordering = ["-indirme_id"]
