# Windows-Anwendung auf dem eigenen Rechner erstellen

Diese Anleitung führt Sie vom entpackten Quellcode bis zur ausführbaren Datei `dist\tablediffgenerator.exe`. Sie können alle Schritte auf einem Windows-Rechner durchführen. Dafür benötigen Sie weder Git oder GitHub noch Docker, Kubernetes, eine Entwicklungsumgebung oder einen separaten Compiler.

Beim ersten Durchlauf lädt pip die benötigten Pakete aus dem konfigurierten Paketverzeichnis herunter. Wenn Sie auf einem Rechner ohne Internetzugang arbeiten, fahren Sie nach Schritt 1 mit dem Abschnitt [Offline-Build](#offline-build) fort.

## 1. Python und Projektordner prüfen

Installieren Sie die 64-Bit-Ausgabe von [Python für Windows](https://www.python.org/downloads/windows/) ab Version 3.10 einschließlich pip, venv und Tcl/Tk. Für die lokale Prüfung kam Python 3.13.16 x64 zum Einsatz. Achten Sie bei der Installation darauf, dass `python` über den Suchpfad erreichbar ist. Öffnen Sie anschließend eine neue PowerShell.

Entpacken Sie das Quellpaket in einen Ordner, für den Sie Schreibrechte besitzen. Bei einem Desktop-Release finden Sie die Quellen im mitgelieferten Archiv `source.tar.gz`. Verwenden Sie für den ersten Build eine frische Projektkopie ohne die Verzeichnisse `.venv`, `build` und `dist` aus früheren Durchläufen.

Passen Sie den Beispielpfad an Ihren Speicherort an. Sie erkennen den Projektordner daran, dass er die Dateien `tablediffgenerator.py` und `build-windows.bat` sowie das Unterverzeichnis `tablediff` enthält.

```powershell
Set-Location 'C:\Build\TableDiffGenerator'
Get-Item .\build-windows.bat, .\tablediffgenerator.py, .\tablediffgenerator.spec
python -c "import sys,struct; print(sys.executable,sys.version,struct.calcsize('P')*8)"
python -m pip --version
python -m tkinter
```

Prüfen Sie anhand der Ausgabe, ob der gewünschte Python-Interpreter in der 64-Bit-Version verwendet wird. Schließen Sie das Tk-Testfenster, sobald es erscheint. Mit `python tablediffgenerator.py` können Sie die grafische Oberfläche bereits vor dem Build ausprobieren. Beenden Sie die Anwendung anschließend wieder.

## 2. Ausführbare Datei erstellen

```powershell
.\build-windows.bat
if ($LASTEXITCODE) { throw 'Windows-Build fehlgeschlagen' }
.\dist\tablediffgenerator.exe --version
```

Nach einem erfolgreichen Durchlauf meldet das Skript `Fertig.` Die anschließende Versionsabfrage sollte für den hier beschriebenen Stand `TableDiffGenerator 1.0.6` ergeben. Die maßgebliche Versionsnummer finden Sie in [metadata.py](../tablediff/metadata.py).

| Arbeitsschritt | Ausführung im Projekt |
| --- | --- |
| Python-Umgebung vorbereiten | [build-windows.bat](../build-windows.bat) sucht den Python-Interpreter und legt bei Bedarf mit `python -m venv` die virtuelle Umgebung `.venv` an. Das Skript ruft die Programme in dieser Umgebung direkt auf. |
| Build-Werkzeuge installieren | Das Skript ruft pip aus `.venv` auf und liest die Paketvorgaben aus [requirements.txt](../requirements.txt) und [requirements-build.txt](../requirements-build.txt). Die zweite Datei legt die Version von PyInstaller fest. |
| Anwendung zusammenstellen | Gemäß [tablediffgenerator.spec](../tablediffgenerator.spec) ermittelt PyInstaller ausgehend von [tablediffgenerator.py](../tablediffgenerator.py) die benötigten Module und Laufzeitdateien. Zwischenergebnisse und Warnungen finden Sie unter `build\tablediffgenerator`. |
| Ergebnis kontrollieren | Das Skript prüft, ob die EXE existiert. [windows_runtime.py](../release_tools/windows_runtime.py) durchsucht das Paket nach ausgeschlossenen System-DLLs. |

## 3. Vergleich mit bekannten Ergebnissen ausführen

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p test_report.py -v
if ($LASTEXITCODE) { throw 'Reporttests fehlgeschlagen' }
.\dist\tablediffgenerator.exe testdata\tablediff_ui5_a.html testdata\tablediff_ui5_b.html --parameters testdata\parameters.csv -o build\vergleich.html
if ($LASTEXITCODE) { throw 'Vergleich fehlgeschlagen' }
Invoke-Item .\build\vergleich.html
```

Sind alle Tests erfolgreich, endet die Ausgabe der Tests mit `OK`. Öffnen Sie im anschließend angezeigten Bericht die Tabelle `Codeplug\General` und vergleichen Sie die beiden folgenden Zeilen mit den erwarteten Werten.

| Feld | Datei A | Datei B | Sollwert | Anzeige |
| --- | --- | --- | --- | --- |
| Parameter 01-001 | 8286 | 8286 | 8286 | stimmt überein |
| Parameter 01-002 | Open 22 | B-01-002-G491AK | Open 22 | Abweichung in Datei B |

Starten Sie nun `.\dist\tablediffgenerator.exe` ohne Argumente. Wiederholen Sie den Vergleich in der grafischen Oberfläche und wählen Sie dafür eine andere Ausgabedatei. Wenn Sie **Diff** aktivieren, sollte die zweite Beispielzeile sichtbar bleiben und die erste ausgeblendet werden.

Geben Sie einen Kommentar ein und exportieren Sie die Prüfvermerke. Öffnen Sie den Bericht erneut und importieren Sie die gespeicherte JSON-Datei. Prüfen Sie, ob der Kommentar wieder in der richtigen Zeile erscheint. Die Voraussetzungen für den Einsatz auf einem weiteren Rechner finden Sie unter [Windows-Installation](INSTALLATION.md#windows).

## Offline-Build

Für einen späteren Build ohne Zugriff auf einen Paketserver bewahren Sie das Python-Installationsprogramm, eine vollständige Projektkopie und die zugehörigen Pakete im Wheel-Format auf. Das Batchskript aus Schritt 2 kann diese Pakete direkt aus einem lokalen Ordner beziehen.

### Paketordner einmalig vorbereiten

Verwenden Sie für den Download einen Windows-x64-Rechner mit Internetzugang und derselben Python-Version wie auf dem Zielrechner. Führen Sie die folgenden Befehle im Projektordner aus. Der Unterordner `wheels` sollte bei diesem Schritt leer sein. Sie können die Pakete auch auf demselben Rechner herunterladen, bevor Sie die Netzwerkverbindung trennen. Liegt Ihnen bereits ein vollständiger Paketordner vor, fahren Sie mit der Prüfung der Dateien fort.

```powershell
python -m pip download --only-binary=:all: --dest .\wheels -r requirements.txt -r requirements-build.txt
if ($LASTEXITCODE) { throw 'Download fehlgeschlagen' }
Get-ChildItem .\wheels\*.whl | Get-FileHash -Algorithm SHA256 |
    Select-Object @{Name='Datei';Expression={Split-Path $_.Path -Leaf}},Hash |
    Export-Csv .\wheels.csv -NoTypeInformation -Encoding UTF8
```

Prüfen Sie die Herkunft und die Versionen der heruntergeladenen Pakete. Bewahren Sie die Prüfliste an einem geschützten Ort getrennt von den Installationsdateien auf. So können Sie bei späteren Builds überprüfen, ob Ihnen dieselben Pakete vorliegen. [Dokumentation zur lokalen Installation mit pip](https://pip.pypa.io/en/stable/user_guide/#installing-from-local-packages)

### Dateien auf dem Zielrechner prüfen

Bereiten Sie auf dem Zielrechner Python und eine frische Projektkopie wie in Schritt 1 beschrieben vor. Kopieren Sie den Ordner `wheels` und die zugehörige Datei `wheels.csv` in den Projektordner. Führen Sie dort die folgenden Befehle aus, um den Paketbestand und die Prüfsummen abzugleichen.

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

Die Ausgabe von pip sollte den lokalen Paketordner als Quelle ausweisen. Überprüfen Sie die erstellte Anwendung anschließend wie in Schritt 3 beschrieben. Die Umgebungsvariablen gelten für die aktuelle PowerShell und die darin gestarteten Prozesse. Schließen Sie die Sitzung, sobald Sie die Prüfung abgeschlossen haben.

## Fehler eingrenzen

| Symptom | Nächster Schritt |
| --- | --- |
| Windows findet `python` nicht oder startet eine andere Version. | Prüfen Sie den Pfad mit `Get-Command python`. Lassen Sie das Skript die virtuelle Umgebung in einer frischen Projektkopie mit der gewünschten Python-Version anlegen. |
| pip meldet `No matching distribution`. | Prüfen Sie beim regulären Build den Zugriff auf den Paketindex. Vergewissern Sie sich beim Offline-Build, dass alle Pakete vorliegen und zur Python-Version und zur x64-Architektur passen. |
| Die Versionsabfrage funktioniert, aber die grafische Oberfläche öffnet sich nicht. | Starten Sie die EXE in PowerShell, um die Fehlermeldung zu lesen. Bei einem Hinweis auf `init.tcl` prüfen Sie die Tcl/Tk-Installation und die Zugriffsrechte für den temporären Ordner. Falls PyInstaller eine Tkinter-Warnung ausgibt, beheben Sie die Ursache und wiederholen Sie den Build, sobald `python -m tkinter` das Testfenster öffnet. |
| Beim erneuten Build lässt sich die EXE nicht ersetzen. | Schließen Sie die laufende Anwendung und prüfen Sie Ihre Schreibrechte für `dist`. |
| Die erwarteten Tabellen fehlen im Bericht. | Vergleichen Sie Suchbegriff, Dateireihenfolge und Exportformat mit dem [Beispiel zur Vergleichslogik](ARCHITEKTUR.md). |

Für die Übergabe an eine Vertretung können Sie die Prüfsumme mit `Get-FileHash .\dist\tablediffgenerator.exe -Algorithm SHA256` ermitteln. Eine Liste der installierten Pakete erhalten Sie mit `.\.venv\Scripts\python.exe -m pip freeze --all`. Bewahren Sie beide Ausgaben zusammen mit der Python-Version, dem Quellarchiv, den Build-Paketen und dem Testergebnis auf.
