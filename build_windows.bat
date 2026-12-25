@echo off
setlocal
cd /d "%~dp0"
echo ==========================================
echo   GOLD AI 12,000 AGENTS - BUILD WINDOWS
echo ==========================================
py -3.11 -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
python -m pytest
if errorlevel 1 (
  echo TESTS FAILED.
  pause
  exit /b 1
)
powershell -NoProfile -ExecutionPolicy Bypass -File "scripts\make_icon.ps1"
pyinstaller --noconfirm --clean GOLD_AI_12000.spec
if errorlevel 1 (
  echo BUILD FAILED.
  pause
  exit /b 1
)
echo.
echo BUILD OK. Application: dist\GOLD_AI_12000\GOLD_AI_12000.exe
pause
