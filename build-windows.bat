@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" py -3.12 -m venv .venv
set "PY=.venv\Scripts\python.exe"
"%PY%" -m pip install -r requirements.txt pyinstaller==6.17.0 || goto fail
"%PY%" -m PyInstaller --clean --noconfirm --onefile --windowed --name HyvaaJoulua --icon assets\icon.ico --add-data "assets;assets" --collect-all glcontext --collect-all pyglm main.py || goto fail
echo OK - dist\HyvaaJoulua.exe
pause
exit /b 0
:fail
echo Build failed. Install Python 3.12 x64 with the py launcher.
pause
exit /b 1
