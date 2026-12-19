@echo off
REM ARINC 429 Test Config Arayuzu - Windows baslatici
cd /d %~dp0
set PY=python
where py >nul 2>nul && set PY=py
%PY% -m pip install -r requirements.txt
if not exist database\arinc429.db %PY% manage.py initdb
start "" http://127.0.0.1:8000/
%PY% manage.py runserver 127.0.0.1:8000
