@echo off
setlocal enabledelayedexpansion
where py >nul 2>nul
if errorlevel 1 (
    echo Python launcher 'py' not found. Install Python from python.org.
    exit /b 1
)
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
rem Build one-file, windowed exe
py -m PyInstaller --noconfirm --onefile --windowed --name QRCodeGenerator qr_gui.py
if errorlevel 1 exit /b 1
echo Built dist\QRCodeGenerator.exe
