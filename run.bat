@echo off
cd /d "%~dp0"
set PY=python
set PYW=pythonw
python --version >nul 2>nul || (set PY=py& set PYW=pyw)
%PY% -c "import pyperclip, pystray, PIL" 2>nul || %PY% -m pip install -r requirements.txt
if errorlevel 1 (
  echo Installation failed. Please copy the text above.
  pause
  exit /b 1
)
start "" %PYW% main.py
