@echo off
rem Erstellt und kontrolliert die Windows-EXE.
rem Schritte: Python suchen, virtuelle Umgebung anlegen, Pakete installieren,
rem           PyInstaller starten, EXE und enthaltene Laufzeit-DLLs pruefen.
setlocal

cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo Fehler: python wurde nicht gefunden.
    echo Bitte Python 3.10 oder neuer installieren und "Add python.exe to PATH" aktivieren.
    exit /b 1
)

if not exist .venv (
    echo Erzeuge virtuelle Umgebung .venv ...
    python -m venv .venv
    if errorlevel 1 exit /b 1
)

echo Installiere Build-Werkzeuge ...
.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-build.txt
if errorlevel 1 exit /b 1

echo Erzeuge Windows-Bundle ...
.venv\Scripts\pyinstaller.exe --noconfirm --clean tablediffgenerator.spec
if errorlevel 1 exit /b 1

if not exist dist\tablediffgenerator.exe (
    echo Fehler: Windows-Bundle wurde nicht erzeugt.
    exit /b 1
)

.venv\Scripts\python.exe release_tools\windows_runtime.py dist\tablediffgenerator.exe
if errorlevel 1 exit /b 1

echo.
echo Fertig.
echo Startdatei: dist\tablediffgenerator.exe
