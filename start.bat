@echo off
setlocal
title ZEDD
cd /d "%~dp0backend"

python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python was not found. Install Python 3.10 or newer first.
    pause
    exit /b 1
)

rem FFmpeg joins video and audio. Skip the download if it is already installed.
where ffmpeg >nul 2>&1
if not errorlevel 1 goto ffmpeg_ready
if exist "bin\ffmpeg.exe" goto ffmpeg_ready
echo [*] Downloading FFmpeg, about 100 MB, first run only...
powershell -NoProfile -Command "$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; Invoke-WebRequest 'https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip' -OutFile ffmpeg.zip; Expand-Archive ffmpeg.zip temp_ffmpeg -Force; New-Item -ItemType Directory -Force bin | Out-Null; Copy-Item temp_ffmpeg\*\bin\ff*.exe bin"
if errorlevel 1 echo [!] FFmpeg could not be downloaded. ZEDD still works, at lower quality.
if exist ffmpeg.zip del /q ffmpeg.zip
if exist temp_ffmpeg rmdir /s /q temp_ffmpeg
:ffmpeg_ready

if not exist ".venv" python -m venv .venv
echo [*] Checking packages...
".venv\Scripts\python.exe" -m pip install -q --upgrade -r requirements.txt
if errorlevel 1 (
    echo [ERROR] The packages could not be installed. Check your internet connection.
    pause
    exit /b 1
)
if not exist ".env" copy .env.example .env >nul

".venv\Scripts\python.exe" run.py
pause
