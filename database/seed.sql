-- =====================================================================
--  Başlangıç verileri (demo / sunum için)
--  Label kütüphanesi simülatörün örnek dosyasından (database/ornek/test_maint.json) alınmıştır.
--  Parolalar PBKDF2-SHA256 ile özetlenmiştir:
--     admin    / admin
--     muhendis / muhendis
--     izleyici / izleyici
-- =====================================================================
PRAGMA foreign_keys = ON;

INSERT INTO roller (rol_id, rol_adi, aciklama) VALUES
 (1, 'Admin',    'Tüm yetkiler: kullanıcılar, label kütüphanesi, config label''larının tüm alanları'),
 (2, 'Muhendis', 'Config oluşturma, kütüphaneden label ekleme, değer girme, test, JSON indirme'),
 (3, 'Izleyici', 'Config''leri test etme ve JSON indirme');

INSERT INTO kullanicilar (kullanici_id, ad, soyad, kullanici_adi, eposta, parola_hash, rol_id, aktif) VALUES
 (1, 'Sistem',  'Yöneticisi', 'admin',    'admin@arinc.local',
  'pbkdf2_sha256$1000000$admintuz2026$OdQ4HrUX72XBVrf7xw6bgo9Py0/GH1Hf6kR/aryNr54=', 1, 1),
 (2, 'Test',    'Mühendisi',  'muhendis', 'muhendis@arinc.local',
  'pbkdf2_sha256$1000000$muhendistuz2026$E7xakQ5UEEbt7L/5nUevlVTC1B2TLAZIkHrptQnVi4M=', 2, 1),
 (3, 'Gözlem',  'Kullanıcısı','izleyici', 'izleyici@arinc.local',
  'pbkdf2_sha256$1000000$izleyicituz2026$q6fXKkn38jmAIzFdyWbk+IuD1H7kpdzRxJ9dCmN5tug=', 3, 1);

-- Label kütüphanesi
INSERT INTO label_tanimlari
 (label_id, label_oktal, ad, birim, format, lsb, msb, min_deger, max_deger, cozunurluk, kodlama, rx_kanal, tx_kanal, bus_hizi) VALUES
 (1, '310', 'Latitude', 'deg', NULL, 9, 28, -180, 170, 0.000171661376953125, 'bnr', 0, 15, 'HS'),
 (2, '311', 'Longitude', 'deg', NULL, 9, 28, -180, 170, 0.000171661376953125, 'bnr', 0, 15, 'HS'),
 (3, '312', 'Ground Speed', 'knots', NULL, 14, 28, 0, 4000, 0.125, 'bnr', 1, 15, 'HS'),
 (4, '313', 'Track Angle', 'deg', NULL, 17, 28, -180, 170, 0.0439453125, 'bnr', 1, 15, 'HS'),
 (5, '314', 'True Heading', 'deg', NULL, 14, 28, -180, 170, 0.0054931640625, 'bnr', 2, 15, 'HS'),
 (6, '324', 'Pitch Angle', 'deg', NULL, 15, 28, -180, 170, 0.010986, 'bnr', 3, 15, 'HS'),
 (7, '325', 'Roll Angle', 'deg', NULL, 15, 28, -180, 170, 0.010986328125, 'bnr', 4, 15, 'HS'),
 (8, '326', 'Body Pitch Rate', 'deg/sec', NULL, 16, 28, 0, 100, 0.015625, 'bnr', 5, 15, 'HS'),
 (9, '327', 'Body Roll Rate', 'deg/sec', NULL, 16, 28, 0, 100, 0.015625, 'bnr', 6, 15, 'HS'),
 (10, '330', 'Body Yaw Rate', 'deg/sec', NULL, 16, 28, 0, 100, 0.015625, 'bnr', 7, 15, 'HS'),
 (11, '361', 'Altitude (Inertial)', 'feet', NULL, 10, 29, 0, 130000, 0.125, 'bnr', 0, 15, 'HS'),
 (12, '365', 'Inertial Vertical Velocity', 'feet/min', NULL, 14, 28, 0, 32000, 1, 'bnr', 1, 15, 'HS'),
 (13, '210', 'True Airspeed', 'knots', NULL, 14, 28, 0, 2000, 0.0625, 'bnr', 3, 12, 'LS'),
 (14, '206', 'Computed Airspeed', 'knots', NULL, 16, 29, 0, 1000, 0.0625, 'bnr', 4, 12, 'LS'),
 (15, '211', 'Total Air Temperature', 'deg C', NULL, 18, 28, 0, 500, 0.25, 'bnr', 5, 12, 'LS'),
 (16, '213', 'Static Air Temperature', 'deg C', NULL, 18, 28, 0, 500, 0.25, 'bnr', 6, 12, 'LS'),
 (17, '264', 'Time to Touchdown', 'min', NULL, 18, 28, 0, 2000, 1, 'bnr', 7, 13, 'LS'),
 (18, '177', 'Distance to LTP/FTP', 'NM', NULL, 13, 28, -512, 500, 0.007812, 'bnr', 0, 13, 'LS'),
 (19, '203', 'Altitude', 'feet', NULL, 13, 29, 0, 130000, 1, 'bnr', 1, 12, 'LS'),
 (20, '205', 'Mach', 'mach', NULL, 13, 28, 0, 3, 6.25e-05, 'bnr', 2, 15, 'HS'),
 (21, '320', 'Magnetic Heading', 'deg', NULL, 14, 28, -180, 170, 0.0054931640625, 'bnr', 3, 15, 'HS'),
 (22, '002', 'Time to Go', 'min', NULL, 15, 29, 0, 300.9, 0.1, 'bcd', 4, 13, 'LS'),
 (23, '001', 'Distance to Go', 'NM', NULL, 12, 30, 0, 3900.9, 0.1, 'bcd', 2, 13, 'LS'),
 (24, '056', 'Estimated Time of Arrival', 'Hr:Min', 'hr_min', 11, 29, 0, 23.599, 1, 'bcd', 2, 13, 'LS'),
 (25, '125', 'UTC', 'Hr:Min', 'hr_min', 11, 29, 0, 23.599, 1, 'bcd', 1, 14, 'LS'),
 (26, '260', 'Date', 'DD:MM:YY', 'date', 11, 29, 0, 0, 1, 'bcd', 3, 14, 'LS'),
 (27, '233', 'ACMS Information', '', NULL, 11, 26, 0, 0, 1, 'char', 2, 14, 'LS'),
 (28, '234', 'ACMS Information', '', NULL, 11, 26, 0, 0, 1, 'char', 3, 14, 'LS'),
 (29, '235', 'ACMS Information', '', NULL, 11, 26, 0, 0, 1, 'char', 4, 14, 'LS'),
 (30, '236', 'ACMS Information', '', NULL, 11, 26, 0, 0, 1, 'char', 5, 14, 'LS'),
 (31, '237', 'ACMS Information', '', NULL, 11, 26, 0, 0, 1, 'char', 6, 14, 'LS'),
 (32, '040', 'Origin', '', NULL, 9, 29, 0, 0, 1, 'char', 6, 14, 'LS'),
 (33, '041', 'Origin Destination', '', NULL, 9, 29, 0, 0, 1, 'char', 7, 14, 'LS'),
 (34, '042', 'Destination', '', NULL, 9, 29, 0, 0, 1, 'char', 0, 14, 'LS'),
 (35, '301', 'Aircraft ID', '', NULL, 9, 29, 0, 0, 1, 'char', 4, 15, 'Auto'),
 (36, '302', 'Aircraft ID', '', NULL, 9, 29, 0, 0, 1, 'char', 5, 12, 'Auto'),
 (37, '303', 'Aircraft ID', '', NULL, 9, 29, 0, 0, 1, 'char', 6, 15, 'Auto');

-- Demo config'leri
INSERT INTO json_configleri (config_id, config_adi, aciklama, olusturan_id) VALUES
 (1, 'Seyir Testi', '33000 ft seyir: konum, hız, irtifa, yönelim, saat/tarih ve uçak kimliği.', 2),
 (2, 'Yaklaşma Testi', 'İnişe yaklaşma: düşük irtifa, düşük hız, iniş noktasına mesafe.', 2),
 (3, 'Hatalı Örnek Config', 'Testin yakaladığı hataları göstermek için bilinçli hatalar içerir.', 1);

-- Config label'ları (kütüphaneden kopyalanmış parametreler + girilen değer)
INSERT INTO config_labelleri
 (config_id, kaynak_label_id, sira, label_oktal, ad, birim, format, lsb, msb, min_deger, max_deger, cozunurluk, kodlama, rx_kanal, tx_kanal, bus_hizi, deger) VALUES
 (1, 1, 1, '310', 'Latitude', 'deg', NULL, 9, 28, -180, 170, 0.000171661376953125, 'bnr', 0, 15, 'HS', '41.2753'),
 (1, 2, 2, '311', 'Longitude', 'deg', NULL, 9, 28, -180, 170, 0.000171661376953125, 'bnr', 0, 15, 'HS', '28.7519'),
 (1, 3, 3, '312', 'Ground Speed', 'knots', NULL, 14, 28, 0, 4000, 0.125, 'bnr', 1, 15, 'HS', '450'),
 (1, 5, 4, '314', 'True Heading', 'deg', NULL, 14, 28, -180, 170, 0.0054931640625, 'bnr', 2, 15, 'HS', '92.5'),
 (1, 6, 5, '324', 'Pitch Angle', 'deg', NULL, 15, 28, -180, 170, 0.010986, 'bnr', 3, 15, 'HS', '2.5'),
 (1, 7, 6, '325', 'Roll Angle', 'deg', NULL, 15, 28, -180, 170, 0.010986328125, 'bnr', 4, 15, 'HS', '0'),
 (1, 11, 7, '361', 'Altitude (Inertial)', 'feet', NULL, 10, 29, 0, 130000, 0.125, 'bnr', 0, 15, 'HS', '33000'),
 (1, 14, 8, '206', 'Computed Airspeed', 'knots', NULL, 16, 29, 0, 1000, 0.0625, 'bnr', 4, 12, 'LS', '280'),
 (1, 13, 9, '210', 'True Airspeed', 'knots', NULL, 14, 28, 0, 2000, 0.0625, 'bnr', 3, 12, 'LS', '460'),
 (1, 22, 10, '002', 'Time to Go', 'min', NULL, 15, 29, 0, 300.9, 0.1, 'bcd', 4, 13, 'LS', '45.5'),
 (1, 25, 11, '125', 'UTC', 'Hr:Min', 'hr_min', 11, 29, 0, 23.599, 1, 'bcd', 1, 14, 'LS', '14.35'),
 (1, 26, 12, '260', 'Date', 'DD:MM:YY', 'date', 11, 29, 0, 0, 1, 'bcd', 3, 14, 'LS', '19:12:26'),
 (1, 35, 13, '301', 'Aircraft ID', '', NULL, 9, 29, 0, 0, 1, 'char', 4, 15, 'Auto', 'TCJ'),
 (2, 19, 1, '203', 'Altitude', 'feet', NULL, 13, 29, 0, 130000, 1, 'bnr', 1, 12, 'LS', '2500'),
 (2, 14, 2, '206', 'Computed Airspeed', 'knots', NULL, 16, 29, 0, 1000, 0.0625, 'bnr', 4, 12, 'LS', '140'),
 (2, 18, 3, '177', 'Distance to LTP/FTP', 'NM', NULL, 13, 28, -512, 500, 0.007812, 'bnr', 0, 13, 'LS', '8.5'),
 (2, 17, 4, '264', 'Time to Touchdown', 'min', NULL, 18, 28, 0, 2000, 1, 'bnr', 7, 13, 'LS', '4'),
 (2, 23, 5, '001', 'Distance to Go', 'NM', NULL, 12, 30, 0, 3900.9, 0.1, 'bcd', 2, 13, 'LS', '12.34'),
 (2, 21, 6, '320', 'Magnetic Heading', 'deg', NULL, 14, 28, -180, 170, 0.0054931640625, 'bnr', 3, 15, 'HS', '-85'),
 (3, 19, 1, '203', 'Altitude', 'feet', NULL, 13, 29, 0, 130000, 1, 'bnr', 1, 12, 'LS', 'abc'),
 (3, 14, 2, '206', 'Computed Airspeed', 'knots', NULL, 16, 29, 0, 1000, 0.0625, 'bnr', 4, 12, 'LS', '1500'),
 (3, 3, 3, '312', 'Ground Speed', 'knots', NULL, 14, 28, 0, 4000, 0.125, 'bnr', 1, 15, 'HS', NULL),
 (3, 25, 4, '125', 'UTC', 'Hr:Min', 'hr_min', 11, 29, 0, 23.599, 1, 'bcd', 1, 14, 'LS', '25.70'),
 (3, 26, 5, '260', 'Date', 'DD:MM:YY', 'date', 11, 29, 0, 0, 1, 'bcd', 3, 14, 'LS', '32:13:26'),
 (3, 32, 6, '040', 'Origin', '', NULL, 9, 29, 0, 0, 1, 'char', 6, 14, 'LS', 'ISTANBUL'),
 (3, 1, 7, '310', 'Latitude', 'deg', NULL, 9, 28, -180, 170, 0.000171661376953125, 'bnr', 0, 15, 'HS', '41.2'),
 (3, 1, 8, '310', 'Latitude', 'deg', NULL, 9, 28, -180, 170, 0.000171661376953125, 'bnr', 0, 15, 'HS', '41.3');
