# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class ConfigLabelleri(models.Model):
    kayit_id = models.AutoField(primary_key=True, blank=True, null=True)
    config = models.ForeignKey('JsonConfigleri', models.DO_NOTHING)
    kaynak_label = models.ForeignKey('LabelTanimlari', models.DO_NOTHING, blank=True, null=True)
    sira = models.IntegerField()
    label_oktal = models.CharField()
    ad = models.CharField()
    birim = models.CharField()
    format = models.CharField(blank=True, null=True)
    lsb = models.IntegerField()
    msb = models.IntegerField()
    min_deger = models.FloatField()
    max_deger = models.FloatField()
    cozunurluk = models.FloatField()
    kodlama = models.CharField()
    rx_kanal = models.IntegerField()
    tx_kanal = models.IntegerField()
    bus_hizi = models.CharField()
    deger = models.CharField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'config_labelleri'


class JsonConfigleri(models.Model):
    config_id = models.AutoField(primary_key=True, blank=True, null=True)
    config_adi = models.CharField(unique=True)
    aciklama = models.CharField(blank=True, null=True)
    olusturan = models.ForeignKey('Kullanicilar', models.DO_NOTHING)
    olusturma_tarihi = models.DateTimeField()
    son_degisiklik = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'json_configleri'


class JsonIndirmeleri(models.Model):
    indirme_id = models.AutoField(primary_key=True, blank=True, null=True)
    config = models.ForeignKey(JsonConfigleri, models.DO_NOTHING)
    calistirma = models.ForeignKey('TestCalistirmalari', models.DO_NOTHING)
    kullanici = models.ForeignKey('Kullanicilar', models.DO_NOTHING)
    tarih = models.DateTimeField()
    dosya_adi = models.CharField()
    label_sayisi = models.IntegerField()
    sha256 = models.CharField()

    class Meta:
        managed = False
        db_table = 'json_indirmeleri'


class Kullanicilar(models.Model):
    kullanici_id = models.AutoField(primary_key=True, blank=True, null=True)
    ad = models.CharField()
    soyad = models.CharField()
    kullanici_adi = models.CharField(unique=True)
    eposta = models.CharField(unique=True)
    parola_hash = models.CharField()
    rol = models.ForeignKey('Roller', models.DO_NOTHING)
    aktif = models.BooleanField()
    kayit_tarihi = models.DateTimeField()
    son_giris = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'kullanicilar'


class LabelTanimlari(models.Model):
    label_id = models.AutoField(primary_key=True, blank=True, null=True)
    label_oktal = models.CharField()
    ad = models.CharField()
    birim = models.CharField()
    format = models.CharField(blank=True, null=True)
    lsb = models.IntegerField()
    msb = models.IntegerField()
    min_deger = models.FloatField()
    max_deger = models.FloatField()
    cozunurluk = models.FloatField()
    kodlama = models.CharField()
    rx_kanal = models.IntegerField()
    tx_kanal = models.IntegerField()
    bus_hizi = models.CharField()
    aktif = models.BooleanField()

    class Meta:
        managed = False
        db_table = 'label_tanimlari'


class Roller(models.Model):
    rol_id = models.AutoField(primary_key=True, blank=True, null=True)
    rol_adi = models.CharField(unique=True)
    aciklama = models.CharField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'roller'


class TestBulgulari(models.Model):
    bulgu_id = models.AutoField(primary_key=True, blank=True, null=True)
    calistirma = models.ForeignKey('TestCalistirmalari', models.DO_NOTHING)
    seviye = models.CharField()
    kural = models.CharField()
    label_oktal = models.CharField(blank=True, null=True)
    mesaj = models.CharField()

    class Meta:
        managed = False
        db_table = 'test_bulgulari'


class TestCalistirmalari(models.Model):
    calistirma_id = models.AutoField(primary_key=True, blank=True, null=True)
    config = models.ForeignKey(JsonConfigleri, models.DO_NOTHING)
    kullanici = models.ForeignKey(Kullanicilar, models.DO_NOTHING)
    tarih = models.DateTimeField()
    sonuc = models.CharField()
    label_sayisi = models.IntegerField()
    hata_sayisi = models.IntegerField()
    uyari_sayisi = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'test_calistirmalari'
