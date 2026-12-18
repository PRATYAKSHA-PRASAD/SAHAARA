@echo off
setlocal
cd /d "%~dp0"
wsl -d Ubuntu-20.04 -u root -- service docker start
if errorlevel 1 (
 echo Docker could not start. Run Sahaara.cmd for Python mode.
 pause
 exit /b 1
)
set "SAHAARA_SAM=wsl"
python -B app.py --fresh --port 8766 --window
if errorlevel 1 pause
