# TableDiffGenerator

TableDiffGenerator vergleicht bis zu vier HTML-Dateien, die Key/Value-Tabellen enthalten, und erzeugt daraus einen HTML-Vergleichsreport.

Das Tool ist für exportierte Tabellenberichte gedacht, bei denen relevante Tabellen an einer gemeinsamen Überschrift erkannt werden. Standardmäßig sucht es nach Tabellenüberschriften mit `Codeplug\`.

Als Vergleichgrundlage für iTM-Codeplugs ist ein Export als Benutzerbericht aus CPS Plus heraus notwendig (Codeplug in CPS Plus öffnen -> Datei -> Export -> Benutzerbericht Strg+J).

Aktuelle Programmversion: `1.0.4`

## Funktionen

- Vergleich von 1 bis 4 HTML-Dateien
- automatische Erkennung relevanter Tabellen per Suchbegriff
- gemeinsame Darstellung gleicher Tabellen nebeneinander
- farbliche Markierung:
  - hellgrün für gleiche Werte
  - orange für abweichende Werte
  - rot für fehlende Tabellen oder Keys
- Tabellenfilter für gleiche, abweichende, fehlende und alle unterschiedlichen (`Diff`) Werte
- PDF-Export über das Drucklayout des Browsers
- CSV-Export für Excel und andere Tabellenprogramme
- einklappbare Tabellen im Report
- Inhaltsverzeichnis mit Suchfunktion
- Schaltflächen zum Auf- und Zuklappen aller Tabellen
- Navigation zurück zum Dateianfang pro Tabelle
- Prüfvermerke pro Vergleichszeile mit bis zu 256 Zeichen und einem Häkchen „Geprüft“
- einfache GUI für Linux, Windows und macOS
- Web-Limits für Uploads und Parser-Komplexität
- Security-Header und optionale Basic-Auth in der Webversion
- keine zusätzlichen Pip-Pakete zur Laufzeit für CLI und GUI. Für die GUI aus
  dem Quellcode wird eine Python-Installation mit Tkinter und Tcl/Tk benötigt.

Im Abschnitt **Tabellenfilter** des HTML-Reports zeigt die Auswahl **Prüfstatus**
geprüfte und ungeprüfte Zeilen gemeinsam oder jeweils einzeln an. Sie lässt sich
mit den Filtern für Übereinstimmungen, Abweichungen, fehlende Werte und Diff
kombinieren. **Prüfvermerke exportieren** speichert den Bearbeitungsstand als
JSON-Datei mit demselben Namen wie der geöffnete HTML-Bericht, etwa
`vergleich.html` und `vergleich.json`. Hat der Bericht im Browser keinen
HTML-Dateinamen, heißt der Export `pruefvermerke.json`.
In jeder Zeile stehen das einzeilige Kommentarfeld und das Häkchen **Geprüft**
nebeneinander. Das Kommentarfeld lässt sich für längere Notizen nach unten
vergrößern. Bei Änderungen seit dem letzten Export oder Import zeigt der Report
einen Hinweis. Beim Schließen oder Neuladen kann der Browser zusätzlich seinen
Standard-Warndialog anzeigen.

**Prüfvermerke importieren** ersetzt die aktuellen Vermerke durch
den gespeicherten Stand desselben Vergleichs.
Beim lokalen Erstellen per Desktop-GUI oder Kommandozeile wird nach einer
gleichnamigen JSON-Datei im Ausgabeordner gesucht. Gehört sie zum selben
Vergleich, nennt der Report die gefundene Datei neben **Prüfvermerke importieren**.
Wähle sie dort im Dateidialog aus. Die Prüfvermerke bleiben in der JSON-Datei.

## Projektstruktur

Die gemeinsame Vergleichs- und Reportlogik liegt im Paket `tablediff/`.
Der bisherige Einstiegspunkt `compare_codeplug_html.py` bleibt für CLI, GUI
und bestehende Build-Skripte erhalten.

- `tablediff/core.py`: HTML-Parsing und Tabellenvergleich
- `tablediff/report.py`: HTML-Report-Erzeugung
- `tablediff/gui.py`: Tkinter-GUI
- `tablediff/cli.py`: Kommandozeilenstart
- `Docker/`: Webportal, Dockerfile und Compose-Konfiguration

## Nutzung

Die Desktop-Anwendung und die CLI lesen standardmäßig bis zu 24 MiB pro
HTML-Eingabedatei und für die optionale Parameter-CSV.
Pro HTML-Eingabedatei verarbeitet der Parser standardmäßig bis zu 8.520 Tabellen.
Der Bericht zeigt die Dateinamen der Eingaben ohne lokale Verzeichnispfade.
Die Anwendung schreibt den Bericht zunächst in eine temporäre Datei und ersetzt
die Zieldatei erst nach erfolgreichem Schreiben. Eine Eingabedatei kann nicht
als Ziel verwendet werden.

Für größere Vergleiche lassen sich die Grenzen beim Start über zwei
Umgebungsvariablen setzen:

- `TABLEDIFF_MAX_INPUT_MIB` gibt die Größe **pro Eingabedatei** in MiB an
  (Standard 24).
- `TABLEDIFF_MAX_REPORT_CHARS` gibt die Größe des **erzeugten HTML-Reports**
  in Zeichen an (Standard 20.971.520).

Beide Werte müssen positive ganze Zahlen sein. Die Begrenzungen für die
Tabellenstruktur und den JSON-Import gelten weiterhin. Die Größenangaben sind
keine RAM-Obergrenze. Eingabedateien, eingelesene Tabellen und der HTML-Report
benötigen beim Vergleich gleichzeitig Arbeitsspeicher.

Unter Linux gelten die Werte in diesem Beispiel für den gestarteten Prozess:

```bash
TABLEDIFF_MAX_INPUT_MIB=128 TABLEDIFF_MAX_REPORT_CHARS=60000000 ./dist/tablediffgenerator
```

In PowerShell gelten die Werte für Programme, die aus dieser Sitzung starten:

```powershell
$env:TABLEDIFF_MAX_INPUT_MIB = '128'
$env:TABLEDIFF_MAX_REPORT_CHARS = '60000000'
.\dist\tablediffgenerator.exe
```

Ohne Kommandozeilenargumente startet die GUI:

```bash
python3 compare_codeplug_html.py
```

In der GUI können eine bis vier HTML-Dateien ausgewählt werden. Die Felder
**Datei 2** bis **Datei 4** sind als optional gekennzeichnet.
Der Tabellen-Suchbegriff ist mit `Codeplug\` vorbelegt und kann angepasst werden. Die Option **Report nach
dem Erzeugen öffnen** ist standardmäßig aktiv. Unter Windows und Linux
orientiert sich die GUI beim Start soweit verfügbar an der hellen oder dunklen
Systemdarstellung.

Die Kommandozeile bleibt weiterhin nutzbar:

```bash
python3 compare_codeplug_html.py file1.html file2.html -o vergleich.html
```

Sobald Kommandozeilenparameter übergeben werden, wird die GUI nicht gestartet.
Fehlerhafte oder unvollständige Parameter geben eine Hilfeseite mit
Fehlermeldung aus.

Bis zu vier Dateien sind möglich:

```bash
python3 compare_codeplug_html.py file1.html file2.html file3.html file4.html -o vergleich.html
```

Der Tabellen-Suchbegriff ist variabel. Standard ist `Codeplug\`.

```bash
python3 compare_codeplug_html.py file1.html file2.html --table-marker "Codeplug\\" -o vergleich.html
```

Kurzform:

```bash
python3 compare_codeplug_html.py file1.html file2.html -m "Codeplug\\" -o vergleich.html
```

### Parameter prüfen

Für den Sollwertvergleich kann in der Desktop- und Weboberfläche eine
optionale Parameter-CSV ausgewählt werden. Auf der Kommandozeile:

```bash
python3 compare_codeplug_html.py file1.html file2.html --parameters parameter.csv -o vergleich.html
```

Die Datei enthält zwei kommagetrennte Spalten in UTF-8 ohne Kopfzeile.
Verwende den im Report angezeigten Tabellennamen und die Wertebezeichnung,
verbunden durch `/`. Werte mit Kommas stehen in Anführungszeichen.

```csv
Codeplug\General/Parameter 01-001,8286
Codeplug\General/Parameter 01-002,Open 22
```

Bei einem passenden Schlüssel zeigt der Report den Sollwert und die
Kennzeichnung **Parameter** an. Sie ist grün, wenn der bereits für den Report
aufbereitete Wert in jeder HTML-Datei exakt dem CSV-Sollwert entspricht.
Groß- und Kleinschreibung zählen. Bei fehlenden oder abweichenden Werten ist
die Kennzeichnung rot und die betroffenen Dateizellen sind umrandet. Ein
leerer CSV-Sollwert kann mit einem vorhandenen leeren HTML-Wert übereinstimmen.

Der globale Schalter **Parameter** beschränkt die Ansicht auf alle markierten
Zeilen. Mit aktivem **Diff** und gewähltem **Prüfstatus** gelten diese Filter
zusätzlich. Am Ende des Reports stehen die CSV-Schlüssel ohne Treffer.

### Ergebnis exportieren

Der erzeugte HTML-Report enthält Schaltflächen für den PDF- und CSV-Export.
Der PDF-Export öffnet das Druckfenster des Browsers, in dem der Report als PDF
gespeichert werden kann. Der CSV-Export erzeugt eine UTF-8-Datei mit
Semikolon-Trennung, die sich unter anderem mit Excel öffnen lässt.

Die vier Tabellenfilter `Übereinstimmungen`, `Abweichungen`, `Fehlende` und
`Diff` können pro Tabelle einzeln oder gleichzeitig aktiviert werden. Bei
mehreren aktiven Filtern wird eine Zeile angezeigt, sobald sie zu mindestens
einem Filter passt. Ohne aktive Statusfilter gelten nur die Einschränkungen
durch den gewählten Prüfstatus.

Dieselben Tabellenfilter stehen zusätzlich zentral im Kopf des Reports zur
Verfügung. Eine dort gewählte Kombination wird auf alle Einzeltabellen
übertragen; die lokalen Schaltflächen zeigen die globale Auswahl ebenfalls an.
Das Inhaltsverzeichnis ist beim Öffnen des Reports zunächst zugeklappt.

Für PDF und CSV stehen dieselben vier Filter zusätzlich zentral im Kopf des
Reports zur Verfügung. Sie können einzeln oder als ODER-Kombination ausgewählt
werden und gelten für alle Tabellen. Standardmäßig sind Übereinstimmungen,
Abweichungen und Fehlende ausgewählt, sodass der vollständige Report exportiert
wird. `Diff` umfasst Abweichungen und fehlende Werte.

Die Option `Tabellenfilter zusätzlich übernehmen` schränkt die zentrale
Exportauswahl auf die Zeilen ein, die den Tabellenfiltern und dem Prüfstatus
entsprechen. Eingeklappte Tabellen werden dabei berücksichtigt. Ohne diese
Option bestimmen allein die Exportfilter, welche Zeilen exportiert werden.
Prüfvermerke mit Häkchen werden über den separaten JSON-Export gespeichert.

Versionsausgabe:

```bash
python3 compare_codeplug_html.py --version
```

## Webportal

Die Webversion stellt ein Upload-Portal bereit, in dem 1 bis 4 HTML-Dateien
ausgewählt und direkt im Browser verglichen werden können.

```bash
python3 -m venv .venv
.venv/bin/pip install -r Docker/requirements-web.txt
.venv/bin/python Docker/web_app.py
```

Danach ist das Portal unter `http://127.0.0.1:8080` erreichbar.

Für eine geschützte Webinstanz können Benutzername und Passwort per
Umgebungsvariablen gesetzt werden:

```bash
WEB_USERNAME=tablediff WEB_PASSWORD='ein-langes-passwort' .venv/bin/python Docker/web_app.py
```

Die Webversion begrenzt Uploads und Parser-Komplexität. Die Desktop- und
CLI-Grenzen werden separat eingestellt. Die Web-Standardwerte stehen in
`tablediff/web_limits.py` und `Docker/web_app.py` und lassen sich per
Umgebungsvariablen ändern:

```text
MAX_UPLOAD_SIZE      gesamter Request einschließlich Multipart-Daten, 121 MiB (126877696 Bytes)
MAX_FILE_SIZE        einzelne HTML-Datei oder Parameter-CSV, 24 MiB (25165824 Bytes)
MAX_TABLES_PER_FILE  Tabellen pro HTML-Datei, 8520
MAX_ROWS_PER_TABLE   Zeilen pro Tabelle, Standard, Docker Compose und Helm 50000
MAX_CELLS_PER_TABLE  Zellen pro Tabelle, Standard, Docker Compose und Helm 100000
MAX_CELL_CHARS       Zeichen pro Tabellenzelle, Standard, Docker Compose und Helm 4096
MAX_REPORT_CHARS     Zeichen im erzeugten HTML-Report, Standard, Docker Compose und Helm 20971520
```

Die Standardwerte für die Dateigrößen gelten auch für Docker Compose und Helm.
Der Request bietet Platz für vier HTML-Dateien und die optionale Parameter-CSV
mit jeweils bis zu 24 MiB.

Setze `MAX_REPORT_CHARS` für die Webversion auf eine positive ganze Zahl.
In Docker Compose steht der Wert unter `environment`. Nach einer Änderung
muss der Container neu erstellt werden. In Helm setzt du
`container.maxReportChars` und führst ein Helm-Upgrade aus. Der höhere Wert
erhöht den möglichen RAM-Verbrauch. Bei Kubernetes müssen die Upload-Grenzen
außerdem zur Größe von `/tmp` und zum RAM-Limit des Pods passen.
Details stehen in der [Kubernetes-Anleitung](Kubernetes/README.md#wichtige-chart-werte).

### Docker

Die Webversion ist für den Betrieb im Container vorbereitet:

```bash
docker build -f Docker/Dockerfile -t tablediffgenerator-web .
docker run --rm -p 8080:8080 tablediffgenerator-web
```

Für öffentlich erreichbare Installationen sollte die Webversion nur hinter TLS
und mit Authentifizierung betrieben werden.

Alternativ mit Docker Compose:

```bash
docker compose -f Docker/docker-compose.yaml up --build
```

Für Dockhand oder andere Deployment-Werkzeuge, die ein bereits veröffentlichtes
Image aus GHCR ziehen sollen, ist eine separate Compose-Datei vorbereitet:

```bash
docker compose -f Docker/docker-compose.ghcr.yaml up
```

Diese Variante nutzt `ghcr.io/thilob/tablediffgenerator-web:latest`. Der Tag
wird bei erfolgreichen Builds von `main` aktualisiert, damit Docker- und
Dockhand-Installationen neue Image-Digests erkennen können.

Die GHCR-Compose-Datei setzt `pull_policy: always`. Ein erneutes Deployment in
Dockhand zieht dadurch den aktuellen Digest und erzeugt den Container mit dem
neuen Image. Der Container meldet seinen Zustand über den HTTP-Healthcheck
`/healthz`.

Ein reiner Container-Neustart lädt einen geänderten Image-Tag nicht zwingend
erneut herunter. Das veröffentlichte Image wird mit folgenden Befehlen
aktualisiert und der Container anschließend neu erzeugt:

```bash
docker compose -f Docker/docker-compose.ghcr.yaml pull
docker compose -f Docker/docker-compose.ghcr.yaml up -d --force-recreate
```

Für reproduzierbare Installationen kann der `image`-Eintrag der Compose-Datei
auf einen veröffentlichten Commit-Tag `kubernetes-<sha>` oder einen Image-Digest
gesetzt werden. Ein Versions-Tag kann beim manuellen Container-Build vergeben
werden.

Gunicorn verwendet den Thread-Worker `gthread`, damit unvollständige oder
langsame Verbindungen nicht den einzigen synchronen Worker blockieren. Die
Vorgaben können bei Bedarf über `GUNICORN_WORKERS`, `GUNICORN_THREADS`,
`GUNICORN_TIMEOUT`, `GUNICORN_GRACEFUL_TIMEOUT` und `GUNICORN_KEEP_ALIVE`
überschrieben werden.

In Dockhand sollte für den Dienst kein eigener `command` oder `entrypoint`
hinterlegt sein, da dieser den gehärteten Startbefehl aus dem Docker-Image
überschreiben würde. Nach einem Redeploy können Image-Version, Healthcheck und
Worker-Typ so geprüft werden:

```bash
curl http://127.0.0.1:8080/healthz
docker compose -f Docker/docker-compose.ghcr.yaml ps
docker compose -f Docker/docker-compose.ghcr.yaml logs tablediff-web
```

Die Statusantwort muss die aktuelle Programmversion enthalten. Im Startlog muss
`Using worker: gthread` statt `Using worker: sync` erscheinen.

Für private GHCR-Images muss der Docker-Host vorher angemeldet sein:

```bash
echo "DEIN_TOKEN" | docker login ghcr.io -u thilob --password-stdin
```

### Kubernetes

Ein Helm Chart und eine Schritt-für-Schritt-Anleitung für Rancher Desktop und
Rancher Server liegen unter [Kubernetes](Kubernetes/README.md).

## Release-Builds

Die Release-Builds werden mit PyInstaller als einzelne `--onefile`-Programme gebaut.

### Linux

```bash
./build-pyinstaller.sh
./dist/tablediffgenerator --version
```

### Windows

```bat
build-windows.bat
dist\tablediffgenerator.exe --version
```

### GitHub Actions

Der Workflow `.github/workflows/build-release-assets.yml` wird manuell gestartet.
Mit `platform: all` baut er Linux, Windows und macOS, mit `platform: windows`
nur Windows. Er lädt die Archive und SHA-256-Prüfsummen als Actions-Artefakte
hoch. Für Windows gibt es zusätzlich ein Quell-ZIP. Die EXE ist ein
unsignierter Testbuild. Details stehen in der [Build-Anleitung](BUILD.md#windows).

Neue Releases sollen die Versionsnummer in `tablediff/metadata.py` erhöhen:

```python
APP_VERSION = "1.0.4"
```

Weitere Details stehen in `RELEASE.md`.

Eine ausführliche Anleitung für lokale Builds unter Linux und Windows steht
in `BUILD.md`.

## Hinweise

Eigene Eingabedateien, Reports und Build-Artefakte gehören nicht ins
Repository. Die `.gitignore` schließt HTML-Dateien aus und lässt die
Testdateien in `testdata/` ausdrücklich zu.

Eine kompakte Sicherheitsbewertung für die Kundenauslieferung steht in
`SECURITY_REVIEW.md`.

## Lizenz

Der Projektcode steht unter der **GNU General Public License, Version 3 oder
jeder späteren Version** (`GPL-3.0-or-later`). Details stehen in `LICENSE`.
Die Lizenz erlaubt private und kommerzielle Nutzung. Wer eine geänderte
Version weitergibt, stellt den zugehörigen Quellcode unter denselben Freiheiten
bereit. Frühere Veröffentlichungen unter CC0 bleiben unter ihren damaligen
Bedingungen nutzbar.

Die Desktop-Archive enthalten den passenden Quellstand mit Build-Skripten
als `source.tar.gz` und Hinweise zu den mitgelieferten Komponenten unter
`third-party/`. Drittkomponenten behalten ihre jeweiligen Lizenzen.
