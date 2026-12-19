# ARINC 429 Veri İzleme ve Test Yönetim Sistemi — JSON Config Arayüzü

BLM5227 Web Programlama dönem ödevi. Django (MVC) + SQLite (**Database First**) + Bootstrap 5 + jQuery/AJAX.

## Ne yapar, ne yapmaz?

Bu web uygulaması, ARINC 429 simülatörünün okuduğu **JSON config dosyasını** hazırlar:

1. **Label ekle, değer gir:** Label kütüphanesinden label seçilir, değeri girilir. Değer yazılırken anında kontrol edilir (sayı mı, aralıkta mı, saat/tarih/karakter geçerli mi).
2. **Test et:** Config'teki tüm değerler kontrol edilir; hatalar listelenir.
3. **JSON indir:** Test hatasız geçtiyse dosya simülatörün biçiminde indirilir; her indirme SHA-256 özetiyle kayda geçer.

Uygulama ARINC 429 verisini **encode/decode etmez**, **TX/RX yapmaz**, donanıma erişmez. Bunlar ayrı bir proje olan simülatörün görevidir; iki sistem arasındaki tek bağlantı indirilen JSON dosyasıdır. İnternet bağlantısı gerekmez.

## Hızlı başlangıç

Gereksinim: Python 3.10+

```bash
pip install -r requirements.txt
python manage.py initdb        # database/schema.sql + seed.sql -> database/arinc429.db
python manage.py runserver     # http://127.0.0.1:8000
```

Windows'ta `python` yerine `py` yazın; `calistir.bat` dosyasına çift tıklayarak da başlatabilirsiniz.
`initdb` veritabanını her çalıştırmada sıfırdan kurar.

## Roller

| Kullanıcı / parola | Rol | Yapabildikleri |
|---|---|---|
| admin / admin | Admin | Kullanıcı tanımlar; config oluşturur; label ekler (kütüphaneden veya sıfırdan); label'ın **tüm alanlarını** (bitmap, aralık, çözünürlük, kodlama, RX/TX kanalı, H/L hız, değer) düzenler; label kütüphanesini yönetir; test eder; JSON indirir |
| muhendis / muhendis | Mühendis | Config oluşturur; kütüphaneden label ekler; **yalnızca değer** girer; test eder; JSON indirir |
| izleyici / izleyici | İzleyici | Config'leri görür; **test eder ve JSON indirir** |

Yeni kayıt olan kullanıcılar İzleyici olarak başlar; rolü Admin değiştirir.

## JSON biçimi

Simülatörün örnek dosyasıyla (`database/ornek/test_maint.json`) aynı yapı; her label'a girilen değer `value` alanındadır:

```json
{
  "_comment": "Seyir Testi — ARINC 429 JSON Config Arayüzü ile oluşturuldu; test #1 BASARILI (19.12.2026 18:40)",
  "labels": [
    {
      "name": "Latitude",
      "unit": "deg",
      "bitmap": [ { "label": "310", "lsb_msb_pair": [ 9, 28 ] } ],
      "min": -180,
      "max": 170,
      "resulotion": 0.000171661376953125,
      "encoding": "bnr",
      "rx_channel": 0,
      "tx_channel": 15,
      "bus_speed": "HS",
      "value": 41.2753
    }
  ]
}
```

`resulotion` yazımı simülatörün beklediği anahtar adı olduğu için korunmuştur. Saat label'larında (`format: hr_min`) değer `14.35`, tarih label'larında (`format: date`) `"19:12:26"`, karakter label'larında metin olarak yazılır.

## Test kuralları (`monitor/services/config_test.py`)

| Kural | Seviye | Ne zaman |
|---|---|---|
| BOS_CONFIG | HATA | Config'te hiç label yok |
| DEGER_YOK | HATA | Label'a değer girilmemiş |
| SAYI_DEGIL | HATA | BNR/BCD label'a sayı yerine harf/karakter girilmiş |
| ARALIK | HATA | Değer min–max aralığı dışında |
| SAAT | HATA | `hr_min` label'ında geçersiz saat (SS:DD, 00:00–23:59) |
| TARIH | HATA | `date` label'ında geçersiz tarih (GG:AA:YY) |
| KARAKTER | HATA | CHAR label'ında Türkçe/geçersiz karakter veya bit alanına sığmayan uzunluk (7 bit/karakter) |
| AYNI_LABEL | HATA | Aynı label aynı TX kanalında iki kez |
| COZUNURLUK | UYARI | BCD değer çözünürlüğün katı değil (simülatör yuvarlar) |
| KAPASITE | UYARI | BNR değer, LSB–MSB bit alanı × çözünürlük ile gösterilemeyecek kadar büyük |

Hata varsa **BAŞARISIZ** (JSON indirilemez), yalnızca uyarı varsa **UYARILI**, hiçbiri yoksa **BAŞARILI**.
Config değişince önceki test geçersiz olur; JSON indirmek için tekrar test edilmelidir.
Aynı kurallar değer yazılırken tarayıcıda da (`static/js/config.js`) anında uygulanır.

Admin'in düzenlediği alanlar kaydedilmeden önce kontrol edilir (`monitor/forms.py`): LSB/MSB 9–31 arası tam sayı ve LSB ≤ MSB, Min ≤ Max, çözünürlük > 0, RX/TX 0–15, label 3 haneli oktal. Hatalı alan kaydedilmez, altında kırmızı mesaj çıkar.

## Database First

1. Veritabanı önce SQL ile tasarlandı: `database/schema.sql` (8 tablo, ilişkiler, CHECK/UNIQUE kısıtları, indeksler) ve `database/seed.sql` (örnek veri; label kütüphanesi simülatörün örnek dosyasından).
2. `python manage.py initdb` bu betikleri çalıştırıp `database/arinc429.db` dosyasını oluşturur.
3. Modeller araçla üretildi: `python manage.py inspectdb > database/models_inspectdb_output.py`, ardından `monitor/models.py` içine alındı.
4. Tüm modeller `managed = False`; Django migration kullanılmaz.

| Tablo | Açıklama |
|---|---|
| `roller` | Admin / Muhendis / Izleyici |
| `kullanicilar` | Kullanıcılar (PBKDF2 parola özeti) → `roller` |
| `label_tanimlari` | Label kütüphanesi: simülatörün tanıdığı label'lar ve varsayılan parametreleri |
| `json_configleri` | Simülatöre verilecek JSON dosyaları → `kullanicilar` |
| `config_labelleri` | Config'teki label'lar: kütüphaneden kopyalanan parametreler + girilen değer → `json_configleri`, `label_tanimlari` |
| `test_calistirmalari` | Test çalıştırmaları ve sonucu → `json_configleri`, `kullanicilar` |
| `test_bulgulari` | Testin bulguları (HATA/UYARI) → `test_calistirmalari` |
| `json_indirmeleri` | İndirilen JSON dosyaları (SHA-256) → config, test, kullanıcı |

## Klasör yapısı (MVC)

```
arinc_portal/              Django proje ayarları
database/                  schema.sql, seed.sql, inspectdb çıktısı, ornek/test_maint.json
monitor/
  models.py                Model   (inspectdb ile üretilen, managed = False)
  controllers/             Controller
    auth_controller.py       giriş, kayıt, çıkış, profil
    json_controller.py       config'ler, label ekleme/kaydetme, test, JSON indirme
    ontest_controller.py     test raporu, indirme geçmişi
    label_controller.py      label kütüphanesi
    admin_controller.py      kullanıcı tanımlama ve rol yönetimi
  services/                config_test.py (test kuralları), config_json.py (JSON üretimi)
  templates/               View    (base.html = ortak layout ve menü)
    configler/_label_kart.html   config ekranındaki her label kartı
  static/css/app.css       renkler ve stiller
  static/js/app.js         ortak jQuery/AJAX yardımcıları (bildirim, silme, CSRF)
  static/js/config.js      config ekranı: anında doğrulama, AJAX kaydetme, test
  security.py              oturum, @giris_gerekli, @rol_gerekli
  forms.py                 form ve alan doğrulama kuralları
```

## Testler

```bash
python manage.py test monitor
```
