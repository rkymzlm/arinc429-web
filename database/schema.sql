-- =====================================================================
--  ARINC 429 Veri İzleme ve Test Yönetim Sistemi — JSON Config Arayüzü
--  Veritabanı şeması (DATABASE FIRST)
--
--  Bu sistem harici ARINC 429 simülatörünün okuduğu JSON config dosyasını
--  hazırlar: label'lar seçilir, her label'ın parametreleri (bitmap, aralık,
--  çözünürlük, kodlama, kanal, hız) ve değeri girilir, config TEST edilir
--  (değerler doğru tipte ve aralıkta mı?) ve JSON olarak indirilir.
--  Sistem ENCODE / DECODE yapmaz, TX / RX yapmaz, donanıma erişmez.
--  Bunlar harici simülatörün (dönem projesi) görevidir.
--
--  Bu dosya sistemin TEK şema kaynağıdır. Uygulama modelleri
--  (monitor/models.py) bu şemadan `python manage.py inspectdb` ile
--  üretilmiştir. Django migration KULLANILMAZ (managed = False).
--  Veritabanı motoru: SQLite 3
-- =====================================================================

PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS json_indirmeleri;
DROP TABLE IF EXISTS test_bulgulari;
DROP TABLE IF EXISTS test_calistirmalari;
DROP TABLE IF EXISTS config_labelleri;
DROP TABLE IF EXISTS json_configleri;
DROP TABLE IF EXISTS label_tanimlari;
DROP TABLE IF EXISTS kullanicilar;
DROP TABLE IF EXISTS roller;

-- ---------------------------------------------------------------------
-- 1) KULLANICI YÖNETİMİ
-- ---------------------------------------------------------------------

-- Sistem rolleri: Admin, Muhendis, Izleyici
CREATE TABLE roller (
    rol_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    rol_adi     VARCHAR(30)  NOT NULL UNIQUE,
    aciklama    VARCHAR(200)
);

CREATE TABLE kullanicilar (
    kullanici_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    ad             VARCHAR(50)  NOT NULL,
    soyad          VARCHAR(50)  NOT NULL,
    kullanici_adi  VARCHAR(30)  NOT NULL UNIQUE,
    eposta         VARCHAR(100) NOT NULL UNIQUE,
    parola_hash    VARCHAR(255) NOT NULL,          -- PBKDF2-SHA256 özeti, düz parola saklanmaz
    rol_id         INTEGER      NOT NULL REFERENCES roller (rol_id),
    aktif          BOOLEAN      NOT NULL DEFAULT 1,
    kayit_tarihi   DATETIME     NOT NULL DEFAULT (datetime('now', 'localtime')),
    son_giris      DATETIME
);

-- ---------------------------------------------------------------------
-- 2) LABEL KÜTÜPHANESİ (simülatörün tanıdığı label'lar)
--    Sütunlar simülatör JSON'undaki alanlara karşılık gelir:
--    name, unit, format, bitmap[label, lsb_msb_pair], min, max,
--    resulotion, encoding, rx_channel, tx_channel, bus_speed
-- ---------------------------------------------------------------------
CREATE TABLE label_tanimlari (
    label_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    label_oktal  VARCHAR(3)  NOT NULL CHECK (length(label_oktal) = 3),
    ad           VARCHAR(80) NOT NULL,                               -- name
    birim        VARCHAR(20) NOT NULL DEFAULT '',                    -- unit
    format       VARCHAR(10) CHECK (format IN ('hr_min', 'date')),   -- yalnızca saat/tarih label'larında
    lsb          INTEGER     NOT NULL CHECK (lsb BETWEEN 9 AND 31),  -- bitmap.lsb_msb_pair[0]
    msb          INTEGER     NOT NULL CHECK (msb BETWEEN 9 AND 31),  -- bitmap.lsb_msb_pair[1]
    min_deger    REAL        NOT NULL DEFAULT 0,
    max_deger    REAL        NOT NULL DEFAULT 0,
    cozunurluk   REAL        NOT NULL DEFAULT 1 CHECK (cozunurluk > 0),   -- resulotion
    kodlama      VARCHAR(4)  NOT NULL CHECK (kodlama IN ('bnr', 'bcd', 'char')),
    rx_kanal     INTEGER     NOT NULL DEFAULT 0 CHECK (rx_kanal BETWEEN 0 AND 15),
    tx_kanal     INTEGER     NOT NULL DEFAULT 0 CHECK (tx_kanal BETWEEN 0 AND 15),
    bus_hizi     VARCHAR(4)  NOT NULL DEFAULT 'HS' CHECK (bus_hizi IN ('HS', 'LS', 'Auto')),
    aktif        BOOLEAN     NOT NULL DEFAULT 1,
    CHECK (lsb <= msb),
    CHECK (min_deger <= max_deger),
    UNIQUE (label_oktal, tx_kanal)
);

-- ---------------------------------------------------------------------
-- 3) JSON CONFIG'LERİ
-- ---------------------------------------------------------------------

-- Simülatöre verilecek bir JSON dosyası
CREATE TABLE json_configleri (
    config_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    config_adi        VARCHAR(80)  NOT NULL UNIQUE,
    aciklama          VARCHAR(300),
    olusturan_id      INTEGER      NOT NULL REFERENCES kullanicilar (kullanici_id),
    olusturma_tarihi  DATETIME     NOT NULL DEFAULT (datetime('now', 'localtime')),
    son_degisiklik    DATETIME     NOT NULL DEFAULT (datetime('now', 'localtime'))  -- testin güncelliği için
);

-- Config'teki label'lar. Kütüphaneden eklenince parametreleri buraya KOPYALANIR;
-- Admin bu kopyada her alanı değiştirebilir, Mühendis yalnızca değeri (deger) girer.
CREATE TABLE config_labelleri (
    kayit_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    config_id        INTEGER     NOT NULL REFERENCES json_configleri (config_id) ON DELETE CASCADE,
    kaynak_label_id  INTEGER     REFERENCES label_tanimlari (label_id) ON DELETE SET NULL,  -- boş = Admin'in elle eklediği label
    sira             INTEGER     NOT NULL DEFAULT 0,
    label_oktal      VARCHAR(3)  NOT NULL CHECK (length(label_oktal) = 3),
    ad               VARCHAR(80) NOT NULL,
    birim            VARCHAR(20) NOT NULL DEFAULT '',
    format           VARCHAR(10) CHECK (format IN ('hr_min', 'date')),
    lsb              INTEGER     NOT NULL CHECK (lsb BETWEEN 9 AND 31),
    msb              INTEGER     NOT NULL CHECK (msb BETWEEN 9 AND 31),
    min_deger        REAL        NOT NULL DEFAULT 0,
    max_deger        REAL        NOT NULL DEFAULT 0,
    cozunurluk       REAL        NOT NULL DEFAULT 1 CHECK (cozunurluk > 0),
    kodlama          VARCHAR(4)  NOT NULL CHECK (kodlama IN ('bnr', 'bcd', 'char')),
    rx_kanal         INTEGER     NOT NULL DEFAULT 0 CHECK (rx_kanal BETWEEN 0 AND 15),
    tx_kanal         INTEGER     NOT NULL DEFAULT 0 CHECK (tx_kanal BETWEEN 0 AND 15),
    bus_hizi         VARCHAR(4)  NOT NULL DEFAULT 'HS' CHECK (bus_hizi IN ('HS', 'LS', 'Auto')),
    deger            VARCHAR(40),   -- kullanıcının girdiği değer (metin olarak; testte tip/aralık denetlenir)
    CHECK (lsb <= msb),
    CHECK (min_deger <= max_deger)
);

-- ---------------------------------------------------------------------
-- 4) TEST VE İNDİRME GEÇMİŞİ
-- ---------------------------------------------------------------------

-- Bir config'in her test çalıştırması
CREATE TABLE test_calistirmalari (
    calistirma_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    config_id      INTEGER     NOT NULL REFERENCES json_configleri (config_id) ON DELETE CASCADE,
    kullanici_id   INTEGER     NOT NULL REFERENCES kullanicilar (kullanici_id),
    tarih          DATETIME    NOT NULL DEFAULT (datetime('now', 'localtime')),
    sonuc          VARCHAR(10) NOT NULL CHECK (sonuc IN ('BASARILI', 'UYARILI', 'BASARISIZ')),
    label_sayisi   INTEGER     NOT NULL DEFAULT 0,
    hata_sayisi    INTEGER     NOT NULL DEFAULT 0,
    uyari_sayisi   INTEGER     NOT NULL DEFAULT 0
);

-- Testin bulguları (her biri bir kural ihlali veya bilgi)
CREATE TABLE test_bulgulari (
    bulgu_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    calistirma_id  INTEGER      NOT NULL REFERENCES test_calistirmalari (calistirma_id) ON DELETE CASCADE,
    seviye         VARCHAR(5)   NOT NULL CHECK (seviye IN ('HATA', 'UYARI')),
    kural          VARCHAR(20)  NOT NULL,
    label_oktal    VARCHAR(3),
    mesaj          VARCHAR(300) NOT NULL
);

-- İndirilen JSON dosyaları (hangi config, hangi teste dayanarak, kim, ne zaman)
CREATE TABLE json_indirmeleri (
    indirme_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    config_id      INTEGER      NOT NULL REFERENCES json_configleri (config_id) ON DELETE CASCADE,
    calistirma_id  INTEGER      NOT NULL REFERENCES test_calistirmalari (calistirma_id),
    kullanici_id   INTEGER      NOT NULL REFERENCES kullanicilar (kullanici_id),
    tarih          DATETIME     NOT NULL DEFAULT (datetime('now', 'localtime')),
    dosya_adi      VARCHAR(120) NOT NULL,
    label_sayisi   INTEGER      NOT NULL,
    sha256         CHAR(64)     NOT NULL      -- dosyanın sonradan değişmediğini doğrulamak için
);

-- ---------------------------------------------------------------------
-- 5) İNDEKSLER
-- ---------------------------------------------------------------------
CREATE INDEX ix_config_label   ON config_labelleri (config_id, sira);
CREATE INDEX ix_test_config    ON test_calistirmalari (config_id, tarih);
CREATE INDEX ix_bulgu_test     ON test_bulgulari (calistirma_id);
CREATE INDEX ix_indirme_config ON json_indirmeleri (config_id, tarih);
