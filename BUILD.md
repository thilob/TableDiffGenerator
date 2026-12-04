# Build-Anleitung

Diese Anleitung beschreibt, wie TableDiffGenerator aus dem Quellcode als
startbares Programm gebaut werden kann. Die Schritte sind bewusst ausführlich
gehalten.

## Was wird gebaut?

Der Build erzeugt ein PyInstaller-`onefile`-Programm. Das bedeutet:

- Es entsteht eine einzelne startbare Datei im Ordner `dist/`.
- Diese Datei kann ohne `_internal`-Ordner in ein anderes Verzeichnis kopiert werden.
- Python muss auf dem Zielrechner danach nicht mehr separat installiert sein.

Die Build-Skripte verwenden die in `requirements-build.txt` festgelegte
PyInstaller-Version. GitHub Actions prüft für Linux und Windows die Version
des erzeugten Programms und lässt es einen HTML-Vergleich erstellen. Der
Linux-Runner verwendet Ubuntu 24.04. Prüfe das Paket zusätzlich auf der
ältesten Linux-Distribution, die du unterstützen willst.

Kommandozeile und Tk-Anwendung verwenden dieselben Desktop-Grenzen. Sie
verarbeiten standardmäßig bis zu vier HTML-Dateien mit jeweils 24 MiB und
eine optionale Parameter-CSV mit bis zu 24 MiB.

Vor der Kundenauslieferung steht der GUI-Test auf sauberen Zielsystemen aus.
Der Workflow erzeugt SHA-256-Prüfsummen. Eine Herausgebersignatur und ein
GitHub-Herkunftsnachweis werden derzeit nicht erzeugt.

## Allgemeine Voraussetzungen

Du brauchst:

- den Quellcode von TableDiffGenerator
- Internetzugang beim ersten Build, damit PyInstaller installiert werden kann
- ausreichend freien Speicherplatz für `.venv/`, `build/` und `dist/`

Die Ordner `.venv/`, `build/` und `dist/` werden automatisch erzeugt und sind
nicht für Git gedacht.

## Linux

### 1. Python prüfen

Öffne ein Terminal im Projektordner und prüfe Python:

```bash
python3 --version
```

Empfohlen ist Python 3.10 oder neuer.

Die GUI benötigt Tcl/Tk. Ob die Python-Installation das Tk-Testfenster öffnen
kann, zeigt `python3 -m tkinter`. Fehlende Pakete installierst du über deine
Linux-Distribution.

```bash
sudo apt install python3 python3-venv python3-tk
```

oder auf Arch/Manjaro:

```bash
sudo pacman -S python tk
```

### 2. Build starten

Im Projektordner:

```bash
./build-pyinstaller.sh
```

Das Skript erledigt automatisch:

- virtuelle Umgebung `.venv/` anlegen, falls sie fehlt
- die festgelegte PyInstaller-Version installieren
- Programm bauen

### 3. Fertiges Programm starten

Nach erfolgreichem Build:

```bash
./dist/tablediffgenerator
```

Ohne Kommandozeilenparameter startet die GUI.

Versionsprüfung:

```bash
./dist/tablediffgenerator --version
```

## Windows

Die x64-EXE für Windows 10 und 11 nutzt die Microsoft-C/C++-Runtime des
Zielsystems. Bei fehlender Visual-C++-Runtime installiere das aktuelle
[Microsoft Visual C++ Redistributable für x64](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/).
Die Build-Prüfung liest den Inhalt der fertigen EXE und schlägt fehl, wenn
sie die ausgeschlossenen Microsoft-Runtime-DLLs im Paket findet.

Die gebündelten Windows-Binärdateien von CPython haben eigene Bedingungen
für eingebetteten Microsoft-Code. Die Prüfung der DLL-Dateinamen deckt
diesen Code nicht ab. Der Windows-Build bleibt bis zur Klärung dieser
Bedingungen ein Testpaket. Für die Weitergabe ohne gebündelte
Windows-Binärdateien stellt der Workflow ein separates Quellarchiv bereit.
Damit kann der Empfänger die Anwendung mit einer separat installierten
Python-Version starten:

```powershell
python compare_codeplug_html.py
```

Prüfe den Release-Kandidaten vor der Freigabe auf einem sauberen Windows
10- oder 11-x64-System. Starte die GUI, erzeuge mit zwei Beispieldateien
einen Bericht und exportiere und importiere einen Prüfvermerk.

### 1. Python installieren

Installiere Python von:

<https://www.python.org/downloads/windows/>

Wichtig im Installer:

- bei Verwendung des klassischen Installers `Add python.exe to PATH` aktivieren
- Tcl/Tk für die GUI mitinstallieren

Öffne danach `cmd.exe` oder PowerShell und prüfe:

```bat
python --version
```

Empfohlen ist Python 3.10 oder neuer. Der Windows-Workflow verwendet
Python 3.14.10 x64. Mit `python -m tkinter` lässt sich die GUI-Voraussetzung prüfen.

### 2. Projektordner öffnen

Wechsle in der Eingabeaufforderung in den Projektordner. Beispiel:

```bat
cd %USERPROFILE%\Downloads\TableDiffGenerator
```

Der genaue Pfad hängt davon ab, wohin du den Quellcode entpackt hast.

### 3. Build starten

In `cmd.exe`:

```bat
build-windows.bat
```

Das Skript erledigt automatisch:

- virtuelle Umgebung `.venv` anlegen, falls sie fehlt
- die festgelegte PyInstaller-Version installieren
- Programm bauen
- die EXE auf die ausgeschlossenen Runtime-DLLs prüfen

### 4. Fertiges Programm starten

Nach erfolgreichem Build:

```bat
dist\tablediffgenerator.exe
```

Ohne Kommandozeilenparameter startet die GUI.

Versionsprüfung:

```bat
dist\tablediffgenerator.exe --version
```

## macOS

Auf macOS wird dasselbe Buildskript wie unter Linux verwendet. Voraussetzung
ist eine Python-Installation mit Tk-Unterstützung, wenn auch die GUI genutzt
werden soll.

```bash
python3 --version
./build-pyinstaller.sh
./dist/tablediffgenerator --version
```

PyInstaller erzeugt immer ein Programm für das Betriebssystem, auf dem der
Build ausgeführt wird. Ein Linux- oder Windows-Build kann daher kein
macOS-Programm ersetzen.

## Tests

Die Report-Tests verwenden ausschließlich `unittest` aus der Standardbibliothek:

```bash
python3 -m unittest discover -s tests -p test_report.py -v
```

Für die vollständige Suite mit Webtests installiere die Web-Abhängigkeiten
in der virtuellen Umgebung und führe alle Tests darin aus:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r Docker/requirements-web.txt
.venv/bin/python -m unittest discover -s tests -v
```

Unter Windows kann entsprechend `python` anstelle von `python3` verwendet
werden. Der Interpreter in der virtuellen Umgebung liegt unter
`.venv\Scripts\python.exe`.

## Typische Probleme

### Python wird nicht gefunden

Linux:

```bash
python3 --version
```

Windows:

```bat
python --version
```

Falls der Befehl nicht funktioniert, Python installieren oder unter Windows
den PATH-Haken im Installer aktivieren.

### PyInstaller kann nicht installiert werden

Prüfe die Internetverbindung. PyInstaller wird beim Build mit `pip` aus PyPI
installiert.

### Das Programm startet mit GUI nicht

Auf Linux muss eine grafische Desktop-Sitzung laufen. Auf Servern ohne Desktop
kann die GUI nicht angezeigt werden. Die Kommandozeile funktioniert trotzdem:

```bash
./dist/tablediffgenerator input1.html input2.html -o vergleich.html
```

### Windows meldet Sicherheitswarnung

Selbst gebaute Programme sind nicht digital signiert. Windows SmartScreen kann
daher beim ersten Start warnen. Das ist bei lokal gebauten Programmen normal.

## Aufräumen

Wenn du neu bauen willst, kannst du diese Ordner löschen:

- `.venv/`
- `build/`
- `dist/`

Danach das Buildskript erneut starten.

## Release-Assets

Für GitHub-Releases gibt es zusätzlich den Workflow:

```text
.github/workflows/build-release-assets.yml
```

Der Workflow wird manuell gestartet. `platform: all` baut Linux, Windows und
macOS. `platform: windows` erstellt den Windows-Testbuild und das separate
Quell-ZIP. Die Ausgabe findest du unter **Artifacts** im jeweiligen
Actions-Lauf. Die [Release-Checkliste](RELEASE.md) beschreibt die Weitergabe.
