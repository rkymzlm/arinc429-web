"""
Birim testleri — config test kuralları ve JSON üretici (veritabanı gerektirmez).
Çalıştırma:  python manage.py test monitor
"""
import json
from datetime import datetime
from types import SimpleNamespace as NS

from django.test import SimpleTestCase

from .services import config_json, config_test


def lbl(oktal="203", deger="1000", **k):
    """Örnek config label'ı (varsayılan: BNR Altitude, 0…130000 feet)."""
    d = dict(kayit_id=1, label_oktal=oktal, ad="Altitude", birim="feet", format=None, lsb=13, msb=29,
             min_deger=0, max_deger=130000, cozunurluk=1.0, kodlama="bnr", rx_kanal=1, tx_kanal=12,
             bus_hizi="LS", deger=deger)
    d.update(k)
    return NS(**d)


def kurallar(*labeller):
    return [b.kural for b in config_test.denetle(labeller)]


class DegerKurallariTest(SimpleTestCase):
    def test_gecerli_deger(self):
        self.assertEqual(kurallar(lbl(deger="33000")), [])
        self.assertEqual(kurallar(lbl(deger="33000,5")), [])            # virgül de kabul edilir

    def test_bos_config_ve_bos_deger(self):
        self.assertEqual(kurallar(), ["BOS_CONFIG"])
        self.assertEqual(kurallar(lbl(deger="")), ["DEGER_YOK"])

    def test_sayi_yerine_karakter(self):
        self.assertEqual(kurallar(lbl(deger="abc")), ["SAYI_DEGIL"])
        self.assertEqual(kurallar(lbl(deger="12a")), ["SAYI_DEGIL"])

    def test_aralik_disi(self):
        self.assertEqual(kurallar(lbl(deger="140000")), ["ARALIK"])
        self.assertEqual(kurallar(lbl(deger="-1")), ["ARALIK"])

    def test_saat_ve_tarih(self):
        saat = dict(kodlama="bcd", format="hr_min", min_deger=0, max_deger=23.599)
        self.assertEqual(kurallar(lbl(deger="14:35", **saat)), [])
        self.assertEqual(kurallar(lbl(deger="25:10", **saat)), ["SAAT"])
        tarih = dict(kodlama="bcd", format="date", min_deger=0, max_deger=0)
        self.assertEqual(kurallar(lbl(deger="19:12:26", **tarih)), [])
        self.assertEqual(kurallar(lbl(deger="31:02:26", **tarih)), ["TARIH"])

    def test_karakter(self):
        ch = dict(kodlama="char", lsb=9, msb=29, min_deger=0, max_deger=0)   # 21 bit -> 3 karakter
        self.assertEqual(kurallar(lbl(deger="TCJ", **ch)), [])
        self.assertEqual(kurallar(lbl(deger="ISTANBUL", **ch)), ["KARAKTER"])
        self.assertEqual(kurallar(lbl(deger="ŞÇ", **ch)), ["KARAKTER"])

    def test_bcd_cozunurluk_uyarisi(self):
        b = config_test.denetle([lbl(deger="12.34", kodlama="bcd", cozunurluk=0.1, max_deger=3900.9)])
        self.assertEqual([(x.seviye, x.kural) for x in b], [("UYARI", "COZUNURLUK")])
        self.assertEqual(config_test.sonuc_belirle(b), "UYARILI")

    def test_ayni_label(self):
        self.assertIn("AYNI_LABEL", kurallar(lbl(kayit_id=1), lbl(kayit_id=2)))
        self.assertEqual(kurallar(lbl(kayit_id=1), lbl(kayit_id=2, tx_kanal=13)), [])   # farklı kanal sorun değil

    def test_sonuc(self):
        self.assertEqual(config_test.sonuc_belirle([]), "BASARILI")
        self.assertEqual(config_test.sonuc_belirle(config_test.denetle([lbl(deger="x")])), "BASARISIZ")


class ConfigJsonTest(SimpleTestCase):
    def test_simulator_bicimi(self):
        c = NS(config_id=7, config_adi="Seyir Testi", aciklama="")
        test = NS(calistirma_id=3, sonuc="BASARILI", tarih=datetime(2026, 12, 19, 18, 0))
        labeller = [lbl(deger="33000"),
                    lbl(oktal="125", ad="UTC", birim="Hr:Min", kodlama="bcd", format="hr_min", deger="14:35"),
                    lbl(oktal="301", ad="Aircraft ID", birim="", kodlama="char", lsb=9, msb=29, deger="TCJ")]
        d = json.loads(config_json.metin(config_json.belge(c, labeller, test)))
        self.assertEqual(list(d), ["_comment", "labels"])
        a = d["labels"][0]
        self.assertEqual(list(a), ["name", "unit", "bitmap", "min", "max", "resulotion", "encoding",
                                   "rx_channel", "tx_channel", "bus_speed", "value"])
        self.assertEqual(a["bitmap"], [{"label": "203", "lsb_msb_pair": [13, 29]}])
        self.assertEqual((a["value"], a["max"], a["resulotion"]), (33000, 130000, 1.0))
        self.assertEqual(d["labels"][1]["format"], "hr_min")
        self.assertEqual(d["labels"][1]["value"], 14.35)
        self.assertEqual(d["labels"][2]["value"], "TCJ")
        self.assertEqual(config_json.dosya_adi(c), "config_7_seyir_testi.json")
