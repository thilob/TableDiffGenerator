# Windows-EXE auf dem eigenen PC bauen

Ausgangspunkt ist der entpackte Quellcode. Das Ergebnis ist eine einzelne Datei, `dist\tablediffgenerator.exe`. Die Anwendung läuft lokal. Git, GitHub, Docker, Kubernetes, eine Entwicklungsumgebung und ein separater Compiler sind für diesen Weg entbehrlich.

Beim ersten Durchlauf lädt pip die Build-Pakete aus dem konfigurierten Paketindex. Für einen Rechner ohne Internetzugang nach Schritt 1 zum [Offline-Build](#offline-build) springen.

## 1. Python und Projektordner prüfen

[Python für Windows](https://www.python.org/downloads/windows/) als 64-Bit-Version ab 3.10 mit pip, venv und Tcl/Tk installieren. Lokal wurde Python 3.13.16 x64 verwendet. Bei der Installation den Befehl `python` im Suchpfad verfügbar machen und danach eine neue PowerShell öffnen.

Das Quellpaket in einen beschreibbaren Ordner entpacken. Den Beispielpfad unten anpassen. Im richtigen Ordner liegen `tablediffgenerator.py` und `build-windows.bat` direkt neben dem Unterordner `tablediff`. Bei einem Desktop-Release zuerst das enthaltene `source.tar.gz` entpacken. Für den ersten Build eine frische Kopie ohne alte `.venv`-, `build`- oder `dist`-Ordner verwenden.

```powershell
Set-Location 'C:\Build\TableDiffGenerator'
Get-Item .\build-windows.bat, .\tablediffgenerator.py, .\tablediffgenerator.spec
python -c "import sys,struct; print(sys.executable,sys.version,struct.calcsize('P')*8)"
python -m pip --version
python -m tkinter
```

Die Ausgabe muss den gewünschten Interpreter und 64 Bit zeigen. Das kleine Tk-Fenster nach der Kontrolle schließen. Mit `python tablediffgenerator.py` lässt sich die Oberfläche bereits vor dem Build testen. Auch dieses Fenster wieder schließen.

## 2. EXE bauen

```powershell
.\build-windows.bat
if ($LASTEXITCODE) { throw 'Windows-Build fehlgeschlagen' }
.\dist\tablediffgenerator.exe --version
```

Das Skript meldet am Ende `Fertig.`. Für den hier dokumentierten Stand lautet die Versionsausgabe `TableDiffGenerator 1.0.4`. Die Versionsnummer steht in [metadata.py](../tablediff/metadata.py).

| Was passiert? | Wo geschieht es? |
| --- | --- |
| Python suchen und bei Bedarf eine isolierte Umgebung in `.venv` anlegen | [build-windows.bat](../build-windows.bat) verwendet `python -m venv`. Eine Aktivierung von Hand entfällt. |
| Build-Werkzeug installieren | Das Skript ruft pip aus `.venv` mit [requirements.txt](../requirements.txt) und [requirements-build.txt](../requirements-build.txt) auf. Letztere legt PyInstaller fest. |
| Anwendung bündeln | [tablediffgenerator.spec](../tablediffgenerator.spec) beginnt bei [tablediffgenerator.py](../tablediffgenerator.py). PyInstaller sammelt die importierten Module und Laufzeitdateien. Zwischenstände und Warnungen liegen in `build\tablediffgenerator`. |
| Ergebnis kontrollieren | Das Skript prüft, ob die EXE existiert. [windows_runtime.py](../release_tools/windows_runtime.py) durchsucht das Paket nach ausgeschlossenen System-DLLs. |

## 3. Vergleich mit bekannten Ergebnissen ausführen

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_report.py -v
if ($LASTEXITCODE) { throw 'Reporttests fehlgeschlagen' }
.\dist\tablediffgenerator.exe testdata\tablediff_ui5_a.html testdata\tablediff_ui5_b.html --parameters testdata\parameters.csv -o build\vergleich.html
if ($LASTEXITCODE) { throw 'Vergleich fehlgeschlagen' }
Invoke-Item .\build\vergleich.html
```

Die Tests müssen mit `OK` enden. Im Browser die Tabelle `Codeplug\General` öffnen und die folgenden Zeilen kontrollieren.

| Feld | Datei A | Datei B | Sollwert | Anzeige |
| --- | --- | --- | --- | --- |
| Parameter 01-001 | 8286 | 8286 | 8286 | stimmt überein |
| Parameter 01-002 | Open 22 | B-01-002-G491AK | Open 22 | Abweichung in Datei B |

Jetzt `.\dist\tablediffgenerator.exe` ohne Argumente starten. In der GUI denselben Vergleich mit anderem Ausgabepfad wiederholen. **Diff** muss die zweite Zeile zeigen und die erste ausblenden. Einen Kommentar eingeben, Prüfvermerke exportieren und die JSON-Datei nach erneutem Öffnen importieren. Zum Einsatz auf einem weiteren Rechner genügt die EXE zusammen mit der dort benötigten Systemlaufzeit. Siehe [Windows-Installation](INSTALLATION.md#windows).

## Offline-Build

Für wiederholbare Builds ohne Paketserver den Python-Installer, eine vollständige Projektkopie und die zugehörigen Installationspakete im Wheel-Format aufbewahren. Der folgende Ablauf verwendet das gleiche Batchskript wie Schritt 2.

### Einmalige Vorbereitung, falls der Paketordner fehlt

Mit Internetzugang auf einem Windows-x64-Rechner mit derselben Python-Version aus dem Quellverzeichnis die Pakete in einen leeren Ordner herunterladen. Das kann vor der Trennung vom Netz auf derselben Maschine geschehen. Bei vorhandenem Paketordner direkt mit der Prüfung der Dateien beginnen.

```powershell
python -m pip download --only-binary=:all: --dest .\wheels -r requirements.txt -r requirements-build.txt
if ($LASTEXITCODE) { throw 'Download fehlgeschlagen' }
Get-ChildItem .\wheels\*.whl | Get-FileHash -Algorithm SHA256 |
    Select-Object @{Name='Datei';Expression={Split-Path $_.Path -Leaf}},Hash |
    Export-Csv .\wheels.csv -NoTypeInformation -Encoding UTF8
```

Herkunft und Versionen prüfen. Die Prüfliste getrennt geschützt im Freigabearchiv hinterlegen. Ihre Erstellung dokumentiert die heruntergeladenen Dateien. Für spätere Builds genau diesen Satz übernehmen. [Lokale Pakete mit pip](https://pip.pypa.io/en/stable/user_guide/#installing-from-local-packages)

### Dateien auf dem Zielrechner prüfen

Auf dem Zielrechner Python und eine frische Projektkopie wie in Schritt 1 vorbereiten. `wheels` und die zugehörige `wheels.csv` in den Projektordner kopieren. In PowerShell aus diesem Verzeichnis die Dateien mit der gesicherten Prüfliste abgleichen.

```powershell
$pakete = @(Import-Csv .\wheels.csv)
$dateien = @(Get-ChildItem .\wheels -File)
if (!$pakete.Count -or $dateien.Count -ne $pakete.Count) { throw 'Paketbestand prüfen' }
foreach ($datei in $dateien) {
    $soll = @($pakete | Where-Object Datei -eq $datei.Name)
    if ($datei.Extension -ne '.whl' -or $soll.Count -ne 1 -or
        (Get-FileHash -LiteralPath $datei.FullName -Algorithm SHA256).Hash -ne $soll[0].Hash) {
        throw "Unbekanntes oder verändertes Paket $($datei.Name)"
    }
}
```

### Pakete ausschließlich aus dem lokalen Ordner beziehen

```powershell
$env:PIP_NO_INDEX = '1'
$env:PIP_FIND_LINKS = ([uri](Resolve-Path .\wheels).Path).AbsoluteUri
$env:PIP_NO_CACHE_DIR = '1'
.\build-windows.bat
if ($LASTEXITCODE) { throw 'Windows-Build fehlgeschlagen' }
.\.venv\Scripts\python.exe -m pip check
.\dist\tablediffgenerator.exe --version
```

In der Ausgabe von pip muss der lokale Paketordner erscheinen. Danach Schritt 3 ausführen. Die Variablen gelten für die aktuelle PowerShell und ihre Kindprozesse. Zum Abschluss die Sitzung schließen.

## Fehler eingrenzen

| Symptom | Nächster Schritt |
| --- | --- |
| `python` wird nicht gefunden oder die falsche Version startet | Mit `Get-Command python` den Pfad prüfen. In einer frischen Projektkopie die virtuelle Umgebung mit dem gewünschten Python erstellen lassen. |
| `No matching distribution` | Für den Standardbuild Zugriff auf den Paketindex prüfen. Offline die Python-Version, x64-Architektur und Vollständigkeit des Paketordners abgleichen. |
| `--version` funktioniert, aber die GUI fehlt | EXE in PowerShell starten und die Fehlermeldung lesen. Bei `init.tcl` die Tcl/Tk-Installation und den Zugriff auf das temporäre Verzeichnis prüfen. Bei einer Tkinter-Warnung im Build zuerst `python -m tkinter` zum Laufen bringen und anschließend neu bauen. |
| EXE lässt sich beim Neubau nicht ersetzen | Laufendes Programm schließen und Schreibrechte für `dist` prüfen. |
| Bericht enthält keine erwarteten Tabellen | Suchbegriff, Dateireihenfolge und Exportformat mit dem [Beispiel zur Vergleichslogik](ARCHITEKTUR.md) abgleichen. |

Für die Übergabe `Get-FileHash .\dist\tablediffgenerator.exe -Algorithm SHA256` und `.\.venv\Scripts\python.exe -m pip freeze --all` ausführen. Die Ausgaben mit Python-Version, Quellarchiv, Build-Paketen und Testergebnis ablegen.
