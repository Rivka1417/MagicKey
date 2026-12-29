@echo off
cd /d "%~dp0"
set PY=python
python --version >nul 2>nul || set PY=py
%PY% -m pip install -r requirements.txt pyinstaller || goto failed
%PY% -m magickey.logo || goto failed
%PY% -m PyInstaller --noconfirm --onefile --windowed --icon icon.ico --add-data "acronyms.txt;." --add-data "hebrew.json;." --add-data "window_text.json;." --add-data "assets;assets" --hidden-import pystray._win32 --name MagicKey main.py || goto failed
echo.
echo Done. The file is dist\MagicKey.exe
start "" explorer dist
pause
exit /b 0

:failed
echo.
echo Failed. If MagicKey.exe is running, quit it and try again. Otherwise, copy the text above.
pause
exit /b 1
