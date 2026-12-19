#!/usr/bin/env bash
# ARINC 429 Veri İzleme ve Test Yönetim Sistemi — Linux/macOS başlatıcı
cd "$(dirname "$0")"
python3 -m pip install -r requirements.txt
[ -f database/arinc429.db ] || python3 manage.py initdb
python3 manage.py runserver 127.0.0.1:8000
