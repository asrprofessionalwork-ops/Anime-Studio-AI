@echo off
setlocal
cd /d "%~dp0"
title Anime Studio AI V17 - Infinity Local
set "PY="
where py >nul 2>nul
if not errorlevel 1 set "PY=py -3"
if not defined PY (
  where python >nul 2>nul
  if not errorlevel 1 set "PY=python"
)
if not defined PY (
  echo Python 3.10 or newer is required.
  echo Install it from https://www.python.org/downloads/windows/
  echo During setup, enable the Python Launcher or Add Python to PATH.
  pause
  exit /b 1
)
%PY% -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" >nul 2>nul
if errorlevel 1 (
  echo Python 3.10 or newer is required. Update Python and retry.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  echo [1/3] Creating an isolated Python environment...
  %PY% -m venv .venv
  if errorlevel 1 goto failed
)
echo [2/3] Installing app dependencies into this app only...
.venv\Scripts\python.exe -m pip install --disable-pip-version-check -r engine\requirements.txt
if errorlevel 1 goto failed
.venv\Scripts\python.exe -m pip install --disable-pip-version-check edge-tts
if errorlevel 1 echo Optional Edge TTS could not be installed. Offline voice may still be available if eSpeak is installed.
echo [3/3] Starting Anime Studio AI V17...
echo Keep this window open while using the app.
echo Open http://127.0.0.1:8765
.venv\Scripts\python.exe -m uvicorn engine.server:app --host 127.0.0.1 --port 8765
if errorlevel 1 goto failed
exit /b 0
:failed
echo.
echo Setup failed. Check your internet connection and Python installation, then run this file again.
pause
exit /b 1
