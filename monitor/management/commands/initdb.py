"""
`python manage.py initdb` — veritabanını SQL betiklerinden (database first) sıfırdan oluşturur.

  1. database/schema.sql  -> tabloları, anahtarları, kısıtları oluşturur
  2. database/seed.sql    -> roller, demo kullanıcıları, label kütüphanesi, demo config'leri

Django migration kullanılmaz; modeller bu şemadan `inspectdb` ile üretilmiştir.
"""
import sqlite3
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import connection


class Command(BaseCommand):
    help = "SQL şemasından veritabanını sıfırdan oluşturur ve demo verilerini yükler."

    def add_arguments(self, parser):
        parser.add_argument("--bos", action="store_true", help="Sadece şemayı oluştur, demo verisi yükleme")

    def handle(self, *args, **opts):
        db_path = Path(settings.DATABASES["default"]["NAME"])
        connection.close()
        db_path.unlink(missing_ok=True)                       # her zaman temiz bir veritabanı
        scripts = ["schema.sql"] + ([] if opts["bos"] else ["seed.sql"])
        with sqlite3.connect(db_path) as conn:
            for name in scripts:
                conn.executescript((Path(settings.BASE_DIR) / "database" / name).read_text(encoding="utf-8"))
                self.stdout.write(f"  ✓ {name} çalıştırıldı")
            tables = [r[0] for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
        self.stdout.write(self.style.SUCCESS(f"Veritabanı hazır: {db_path.name} ({len(tables)} tablo)"))
        for t in tables:
            self.stdout.write(f"    - {t}")
