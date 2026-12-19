"""
Config testi.

Bir JSON config'ini, simülatöre verilmeden ÖNCE denetler: her label'a girilen değer
doğru tipte mi, izin verilen aralıkta mı, label'ın bit alanına sığıyor mu?
Hiçbir veri üretmez, encode/decode yapmaz: yalnızca girilen değerleri kontrol eder.

Kurallar (seviye):
  BOS_CONFIG     (HATA)  Config'te hiç label yok
  DEGER_YOK      (HATA)  Label'a değer girilmemiş
  SAYI_DEGIL     (HATA)  BNR/BCD label'a sayı yerine harf/karakter girilmiş
  ARALIK         (HATA)  Değer, label'ın min–max aralığı dışında
  SAAT           (HATA)  hr_min label'ında geçersiz saat (SS:DD, 00:00–23:59)
  TARIH          (HATA)  date label'ında geçersiz tarih (GG:AA:YY)
  KARAKTER       (HATA)  CHAR label'ında izin verilmeyen karakter veya bit alanına sığmayan uzunluk
  AYNI_LABEL     (HATA)  Aynı label aynı TX kanalında iki kez var
  COZUNURLUK     (UYARI) BCD değer çözünürlüğün katı değil (simülatör yuvarlar)
  KAPASITE       (UYARI) BNR değer, bit alanının (LSB–MSB × çözünürlük) gösterebileceğinden büyük

Sonuç: hata varsa BASARISIZ, yalnızca uyarı varsa UYARILI, hiçbiri yoksa BASARILI.
`deger_denetle()` ve `denetle()` saf fonksiyonlardır (veritabanına dokunmaz);
aynı kurallar ekranda değer girilirken de anında uygulanır (static/js/config.js).
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date

from django.db import transaction

KARAKTER_BIT = 7                                   # ARINC 429 karakterleri 7 bit (ISO-5)
IZINLI_KARAKTER = re.compile(r"[ -~]*")            # yazdırılabilir ASCII (Türkçe harf yok)

KURAL_ADLARI = {
    "BOS_CONFIG": "Config'te label yok",
    "DEGER_YOK": "Değer girilmemiş",
    "SAYI_DEGIL": "Sayı girilmesi gerekiyor",
    "ARALIK": "Değer izin verilen aralığın dışında",
    "SAAT": "Geçersiz saat",
    "TARIH": "Geçersiz tarih",
    "KARAKTER": "Geçersiz karakter / uzunluk",
    "AYNI_LABEL": "Aynı label iki kez eklenmiş",
    "COZUNURLUK": "Çözünürlüğün katı değil",
    "KAPASITE": "Bit alanına sığmayabilir",
}


@dataclass
class Bulgu:
    seviye: str          # HATA | UYARI
    kural: str
    mesaj: str
    label_oktal: str | None = None
    kayit_id: int | None = None

    @property
    def kural_adi(self):
        return KURAL_ADLARI.get(self.kural, self.kural)


def g(v):
    """Sayıyı sade yazar: 170.0 -> '170', 0.5 -> '0.5'."""
    return f"{v:g}"


def sayi_coz(metin: str):
    """'41,27' veya '41.27' -> 41.27 ; sayı değilse None."""
    try:
        return float(metin.strip().replace(",", "."))
    except (ValueError, AttributeError):
        return None


def saat_coz(metin: str):
    """'14:35' veya '14.35' -> (14, 35) ; geçersizse None."""
    m = re.fullmatch(r"\s*(\d{1,2})[:.](\d{2})\s*", metin or "")
    if not m:
        return None
    s, d = int(m.group(1)), int(m.group(2))
    return (s, d) if s <= 23 and d <= 59 else None


def tarih_coz(metin: str):
    """'19:12:26' (GG:AA:YY; ayırıcı : . / olabilir) -> (19, 12, 26) ; geçersizse None."""
    m = re.fullmatch(r"\s*(\d{2})[:./](\d{2})[:./](\d{2})\s*", metin or "")
    if not m:
        return None
    gun, ay, yil = (int(x) for x in m.groups())
    try:
        date(2000 + yil, ay, gun)
    except ValueError:
        return None
    return gun, ay, yil


def karakter_kapasitesi(k) -> int:
    return (k.msb - k.lsb + 1) // KARAKTER_BIT


def ipucu(k) -> str:
    """Değer kutusunun altındaki açıklama: bu label'a ne girilmeli?"""
    if k.kodlama == "char":
        return f"Metin: en fazla {karakter_kapasitesi(k)} karakter (A–Z, 0–9, işaret)"
    if k.format == "hr_min":
        return "Saat: SS:DD (örn. 14:35)"
    if k.format == "date":
        return "Tarih: GG:AA:YY (örn. 19:12:26)"
    if k.min_deger < k.max_deger:
        return f"Sayı: {g(k.min_deger)} … {g(k.max_deger)} {k.birim}".rstrip()
    return "Sayı"


def deger_denetle(k) -> list[Bulgu]:
    """Tek bir config label'ının değerini denetler (ekranda anında ve testte kullanılır)."""
    def b(sev, kural, mesaj):
        return Bulgu(sev, kural, mesaj, k.label_oktal, getattr(k, "kayit_id", None))

    v = (k.deger or "").strip()
    if not v:
        return [b("HATA", "DEGER_YOK", "Değer girilmedi.")]

    if k.kodlama == "char":
        kap = karakter_kapasitesi(k)
        if not IZINLI_KARAKTER.fullmatch(v):
            return [b("HATA", "KARAKTER", "Yalnızca İngilizce harf, rakam ve işaret kullanılabilir (Türkçe harf yok).")]
        if len(v) > kap:
            return [b("HATA", "KARAKTER", f"En fazla {kap} karakter girilebilir (bit {k.lsb}–{k.msb}); "
                                          f"{len(v)} karakter girildi.")]
        return []

    if k.format == "hr_min":
        if saat_coz(v) is None:
            return [b("HATA", "SAAT", "Saat SS:DD biçiminde ve 00:00–23:59 arasında olmalı (örn. 14:35).")]
        return []

    if k.format == "date":
        if tarih_coz(v) is None:
            return [b("HATA", "TARIH", "Tarih GG:AA:YY biçiminde ve geçerli olmalı (örn. 19:12:26).")]
        return []

    x = sayi_coz(v)
    if x is None:
        return [b("HATA", "SAYI_DEGIL", f"“{v}” bir sayı değil; bu label'a sayı girilmeli.")]
    if k.min_deger < k.max_deger and not k.min_deger <= x <= k.max_deger:
        return [b("HATA", "ARALIK", f"{g(x)} {k.birim} izin verilen aralığın dışında "
                                    f"({g(k.min_deger)} … {g(k.max_deger)} {k.birim}).".replace("  ", " "))]
    sonuc = []
    if k.kodlama == "bcd":
        adim = round(x / k.cozunurluk)
        if abs(adim * k.cozunurluk - x) > k.cozunurluk * 1e-6:
            sonuc.append(b("UYARI", "COZUNURLUK", f"Çözünürlük {g(k.cozunurluk)}; simülatör değeri "
                                                  f"{g(round(adim * k.cozunurluk, 6))} olarak yuvarlar."))
    if k.kodlama == "bnr":
        sinir = k.cozunurluk * 2 ** (k.msb - k.lsb + 1)
        if abs(x) > sinir:
            sonuc.append(b("UYARI", "KAPASITE", f"Bit {k.lsb}–{k.msb} ve çözünürlük {g(k.cozunurluk)} ile en fazla "
                                                f"±{g(sinir)} gösterilebilir."))
    return sonuc


def denetle(labeller) -> list[Bulgu]:
    """Config'in tüm label'larını denetler (saf fonksiyon)."""
    labeller = list(labeller)
    if not labeller:
        return [Bulgu("HATA", "BOS_CONFIG", "Config'e hiç label eklenmemiş.")]
    bulgular = []
    gorulen = {}
    for k in labeller:
        anahtar = (k.label_oktal, k.tx_kanal)
        if anahtar in gorulen:
            bulgular.append(Bulgu("HATA", "AYNI_LABEL", f"Label {k.label_oktal} TX {k.tx_kanal} kanalında iki kez var.",
                                  k.label_oktal, getattr(k, "kayit_id", None)))
        gorulen[anahtar] = True
        bulgular.extend(deger_denetle(k))
    return bulgular


def sonuc_belirle(bulgular) -> str:
    if any(x.seviye == "HATA" for x in bulgular):
        return "BASARISIZ"
    if any(x.seviye == "UYARI" for x in bulgular):
        return "UYARILI"
    return "BASARILI"


def calistir(config, kullanici):
    """Testi çalıştırır, sonucu test_calistirmalari / test_bulgulari tablolarına yazar."""
    from ..models import ConfigLabelleri, TestBulgulari, TestCalistirmalari

    labeller = list(ConfigLabelleri.objects.filter(config=config))
    bulgular = denetle(labeller)
    with transaction.atomic():
        run = TestCalistirmalari.objects.create(
            config=config, kullanici=kullanici, sonuc=sonuc_belirle(bulgular), label_sayisi=len(labeller),
            hata_sayisi=sum(x.seviye == "HATA" for x in bulgular),
            uyari_sayisi=sum(x.seviye == "UYARI" for x in bulgular))
        TestBulgulari.objects.bulk_create([
            TestBulgulari(calistirma=run, seviye=x.seviye, kural=x.kural, label_oktal=x.label_oktal,
                          mesaj=x.mesaj[:300]) for x in bulgular])
    return run, bulgular


def gecerli_test(config):
    """JSON indirmeye izin veren test: config'in son değişikliğinden sonra yapılmış ve hatasız olan."""
    from ..models import TestCalistirmalari

    son = TestCalistirmalari.objects.filter(config=config).order_by("-calistirma_id").first()
    if son and son.tarih >= config.son_degisiklik and son.sonuc != "BASARISIZ":
        return son
    return None
