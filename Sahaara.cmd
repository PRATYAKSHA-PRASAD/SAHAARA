@echo off
setlocal
cd /d "%~dp0"
set "SAHAARA_SAM="
python -B app.py --port 8767 --window
if errorlevel 1 pause
