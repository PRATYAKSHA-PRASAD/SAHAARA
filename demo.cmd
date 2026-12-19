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
set "PORT=8766"
if /i "%~1"=="community" set "PORT=8774"
if /i "%~1"=="winter" set "PORT=8772"
if /i "%~1"=="india" set "PORT=8770"
if /i "%~1"=="preview" set "PORT=8768"
python -B app.py --fresh --port %PORT% --window
if errorlevel 1 pause
