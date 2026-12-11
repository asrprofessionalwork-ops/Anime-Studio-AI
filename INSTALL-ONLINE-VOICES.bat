@echo off
cd /d "%~dp0"
where py >nul 2>nul
if %errorlevel%==0 (set PY=py) else (set PY=python)
echo Installing Edge TTS neural voice support...
%PY% -m pip install edge-tts
if errorlevel 1 echo Installation failed. Check Python and your internet connection.
echo Restart Anime Studio AI after installation.
pause
