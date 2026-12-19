"""
Config'i simülatörün okuduğu JSON biçimine dönüştürür.

Biçim, simülatörün örnek dosyasıyla aynıdır (database/ornek/test_maint.json):
  {"_comment": "...", "labels": [ {name, unit, [format], bitmap[{label, lsb_msb_pair}], min, max,
                                   resulotion, encoding, rx_channel, tx_channel, bus_speed, value} ]}
Not: "resulotion" yazımı simülatörün beklediği anahtar adıdır, bilerek korunmuştur.
"value" alanı kullanıcının girdiği değerdir. Değerin ARINC 429 word'üne kodlanması
(encode) ve gönderimi (TX) simülatörün görevidir; bu sistem kodlama yapmaz.
"""
import hashlib
import json
import re

from .config_test import saat_coz, sayi_coz, tarih_coz

_TR = str.maketrans("çğıöşüâîÇĞİÖŞÜ", "cgiosuaiCGIOSU")


def _sayi(v):
    """170.0 -> 170 (tam sayıysa int), diğerleri float."""
    v = float(v)
    return int(v) if v.is_integer() else v


def json_degeri(k):
    """Girilen metni JSON'daki "value" alanına çevirir (geçersizse önizlemede metin olarak kalır)."""
    v = (k.deger or "").strip()
    if not v:
        return None
    if k.kodlama == "char":
        return v
    try:
        if k.format == "hr_min":
            s, d = saat_coz(v)
            return float(f"{s}.{d:02d}")             # 14:35 -> 14.35 (örnek dosyadaki SS.DD biçimi)
        if k.format == "date":
            gun, ay, yil = tarih_coz(v)
            return f"{gun:02d}:{ay:02d}:{yil:02d}"   # GG:AA:YY
        return _sayi(sayi_coz(v))
    except (TypeError, ValueError):
        return v


def label_sozlugu(k) -> dict:
    d = {"name": k.ad, "unit": k.birim or ""}
    if k.format:
        d["format"] = k.format
    d.update({
        "bitmap": [{"label": k.label_oktal, "lsb_msb_pair": [k.lsb, k.msb]}],
        "min": _sayi(k.min_deger),
        "max": _sayi(k.max_deger),
        "resulotion": float(k.cozunurluk),
        "encoding": k.kodlama,
        "rx_channel": k.rx_kanal,
        "tx_channel": k.tx_kanal,
        "bus_speed": k.bus_hizi,
        "value": json_degeri(k),
    })
    return d


def belge(config, labeller, test=None) -> dict:
    """config + label'ları (+ dayandığı test) -> JSON'a çevrilecek sözlük."""
    aciklama = f"{config.config_adi} — ARINC 429 JSON Config Arayüzü ile oluşturuldu"
    if test is not None:
        aciklama += f"; test #{test.calistirma_id} {test.sonuc} ({test.tarih:%d.%m.%Y %H:%M})"
    return {"_comment": aciklama, "labels": [label_sozlugu(k) for k in labeller]}


def metin(d: dict) -> str:
    return json.dumps(d, ensure_ascii=False, indent=2)


def sha256(icerik: str) -> str:
    return hashlib.sha256(icerik.encode("utf-8")).hexdigest()


def dosya_adi(config) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", config.config_adi.translate(_TR).lower()).strip("_")[:40]
    return f"config_{config.config_id}_{slug or 'config'}.json"
