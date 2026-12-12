# Installation und Bedienung

| Einsatz | Benötigt | Verarbeitung |
| --- | --- | --- |
| [Windows](#windows) | x64-Rechner und Browser | Dateien bleiben im gewählten lokalen Arbeitsablauf. |
| [Docker](#docker) | Docker mit Compose und Linux-Containern | Ein Webdienst nimmt Uploads an. |
| [Kubernetes](#kubernetes) | Cluster, kubectl und Helm | Das Webportal läuft hinter einem Cluster-Service. |

Die Befehle mit Projektpfaden beginnen im entpackten Quellverzeichnis. Bei einem Desktop-Release enthält `source.tar.gz` dieses Verzeichnis. Verwende für den ersten Test die Beispieldateien unter `testdata/`. Vor dem Einsatz mit Betriebsdaten die [Freigabekriterien](IT-SICHERHEIT.md) prüfen.

## Windows

### Startart auswählen

| Was liegt vor? | Vorgehen |
| --- | --- |
| Eine selbst gebaute EXE | Im Projektordner `dist\tablediffgenerator.exe` doppelt anklicken. Die Datei enthält Python und die Tk-Oberfläche. |
| Ein Windows-ZIP mit EXE | Falls eine Prüfsumme mitgeliefert wurde, `Get-FileHash .\tablediffgenerator-windows-v1.0.4.zip -Algorithm SHA256` mit dem erwarteten Wert vergleichen. Den Dateinamen an die Version anpassen. ZIP entpacken und `tablediffgenerator.exe` starten. |
| Der Quellcode | Mit Python ab 3.10 und Tcl/Tk im Projektverzeichnis `python tablediffgenerator.py` aufrufen. Für GUI und CLI sind keine zusätzlichen pip-Pakete nötig. Die [lokale Build-Anleitung](BUILD-WINDOWS.md) zeigt den Weg zur eigenen EXE. |

Falls Windows eine fehlende Visual-C++-Laufzeit meldet, die [x64-Runtime von Microsoft](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/) über die IT bereitstellen.

### Ersten Bericht erzeugen

1. In der GUI `testdata\tablediff_ui5_a.html` und `testdata\tablediff_ui5_b.html` auswählen. Für einen eigenen Vergleich einen bis vier HTML-Benutzerberichte aus CPS Plus verwenden.
2. Die Kennung `Codeplug\` für die Beispiele übernehmen. Optional `testdata\parameters.csv` als Sollwerte laden.
3. Einen beschreibbaren Ausgabepfad wie `vergleich.html` wählen und den Vergleich starten. Standardmäßig öffnet sich die Datei im Browser.
4. Unter `Codeplug\General` nach `Parameter 01-002` suchen. Die zweite Datei weicht vom Sollwert ab. **Diff** zeigt alle abweichenden und fehlenden Werte. Bei leeren Tabellen die [Zuordnung im Parser](ARCHITEKTUR.md) prüfen.

### Vergleich per PowerShell

Aus dem Projektverzeichnis mit der lokal gebauten EXE ausführen.

```powershell
.\dist\tablediffgenerator.exe testdata\tablediff_ui5_a.html testdata\tablediff_ui5_b.html --parameters testdata\parameters.csv -o vergleich.html
Invoke-Item .\vergleich.html
```

Mit `-m` oder `--table-marker` lässt sich eine andere Tabellenkennung angeben. Ohne `-o` schreibt die CLI `codeplug_vergleich.html` in den aktuellen Ordner. Der Zielordner muss existieren. Für einen Vergleich ohne Sollwerte den Schalter `--parameters` und den CSV-Pfad weglassen.

Für ein Update die neue Version separat prüfen und danach die Verknüpfung umstellen. Zur Deinstallation die Programmdateien entfernen. Eigene Berichte und Prüfvermerke nach den geltenden Ablageregeln behandeln.

## Docker

Die [Compose-Datei für GHCR](../Docker/docker-compose.ghcr.yaml) lädt das veröffentlichte Image. Für einen privaten Registry-Zugang zuerst `docker login ghcr.io` mit Leserecht für das Paket verwenden. Die Vorlage veröffentlicht Port 8080 auf dem Host. Für einen reinen Einzelplatztest die Portangabe vor dem Start auf `"127.0.0.1:8080:8080"` begrenzen. Für Netzwerkzugriffe TLS, Zugriffsschutz und Backend-Abschirmung einrichten. [Docker-Portfreigaben](https://docs.docker.com/engine/network/port-publishing/)

```bash
docker compose -f Docker/docker-compose.ghcr.yaml config
docker compose -f Docker/docker-compose.ghcr.yaml up -d
docker compose -f Docker/docker-compose.ghcr.yaml ps
```

[Status](http://127.0.0.1:8080/healthz) muss `status` mit Wert `ok` und die erwartete Version melden. Im [Webportal](http://127.0.0.1:8080/) beide Beispieldateien hochladen und den Bericht prüfen. Bei Problemen `docker compose -f Docker/docker-compose.ghcr.yaml logs tablediff-web` auswerten.

Für ein Update den freigegebenen Image-Stand in der Compose-Datei wählen und erneut `up -d` ausführen. Die Vorlage folgt `latest` mit `pull_policy: always`. Für einen festen Stand das Image per Digest referenzieren. Für die Rückkehr zum vorherigen Stand dessen Digest erneut einsetzen. Zum Entfernen `docker compose -f Docker/docker-compose.ghcr.yaml down` verwenden. Ein [lokaler Image-Build](BUILDS.md) verwendet die zweite Compose-Datei.

## Kubernetes

Mit `kubectl config current-context` und `kubectl cluster-info` zuerst den Zielcluster prüfen. Der folgende Aufruf nutzt [GHCR](../Kubernetes/helm/tablediffgenerator/values-ghcr.yaml) und eignet sich auch für Rancher Server. Ohne `-f` erwartet das Chart `tablediffgenerator-web:local` im Image-Speicher der Knoten.

```bash
helm upgrade --install tablediffgenerator Kubernetes/helm/tablediffgenerator --namespace tablediff --create-namespace -f Kubernetes/helm/tablediffgenerator/values-ghcr.yaml
kubectl -n tablediff rollout status deployment/tablediffgenerator
kubectl -n tablediff get pods,service
kubectl -n tablediff port-forward service/tablediffgenerator 8080:80
```

Das letzte Kommando während des Tests geöffnet lassen. Portal und Status wie bei Docker prüfen. Strg+C beendet die lokale Weiterleitung. Bei Startproblemen `kubectl -n tablediff describe pod -l app.kubernetes.io/name=tablediffgenerator` und die Pod-Logs prüfen.

### Anpassungen und Aktualisierung

Eigene [Chart-Werte](../Kubernetes/helm/tablediffgenerator/values.yaml) in einer zweiten Values-Datei verwalten und bei jedem Upgrade als letztes `-f` angeben.

| Einstellung | Einsatz |
| --- | --- |
| `image.repository`, `image.tag` | Für einen stabilen Rollout den veröffentlichten Tag `kubernetes-<12 Zeichen des Commit-Hashes>` auswählen und den tatsächlich laufenden Digest prüfen. `kubernetes-latest` kann bei `IfNotPresent` aus dem Cache stammen. Bei gleitendem Tag `image.pullPolicy: Always` setzen und Pods gezielt neu starten. |
| `imagePullSecrets[0].name` | Auf ein vorhandenes Registry-Secret im Namespace verweisen. |
| `auth.enabled`, `auth.existingSecret` | Für Basic Auth auf `true` setzen und ein Secret mit `username` und `password` referenzieren. `/healthz` bleibt ohne Anmeldung erreichbar. |
| `service.type`, `ingress.enabled` | Standard ist ClusterIP mit deaktiviertem Ingress. Für Ingress Controller, Klasse, Host und TLS konfigurieren. Die Traefik-Vorlage nutzt `tablediffgenerator.localhost`. NodePort nur bei absichtlich erlaubtem Zugriff einsetzen. |
| `resources`, `tmp.sizeLimit` | Standardmäßig 512 MiB RAM-Limit und 768 MiB für temporäre Uploads. Vor großen oder parallelen Vergleichen messen. |

Für eine Rücknahme mit `helm history tablediffgenerator -n tablediff` die vorherige freigegebene Revision ermitteln und `helm rollback tablediffgenerator REVISION -n tablediff` mit deren Nummer ausführen. Den Image-Digest und Status erneut prüfen. `helm uninstall tablediffgenerator -n tablediff` entfernt das Release.

## Grenzen und Betrieb

Desktop-Prozesse lesen `TABLEDIFF_MAX_INPUT_MIB` (72 MiB je Datei) und `TABLEDIFF_MAX_REPORT_CHARS` (62.914.560 Zeichen). Abweichende positive Ganzzahlen vor dem Start setzen. Die Größe des Reports begrenzt die Zeichenanzahl. Der Arbeitsspeicher muss zusätzlich Eingaben und Tabellen aufnehmen.

| Web-Variable | Helm unter `container` | Standard |
| --- | --- | --- |
| `MAX_UPLOAD_SIZE` | `maxUploadSize` | 380633088 Bytes inkl. Multipart |
| `MAX_FILE_SIZE` | `maxFileSize` | 75497472 Bytes je HTML oder CSV |
| `MAX_TABLES_PER_FILE` | `maxTablesPerFile` | 25560 |
| `MAX_ROWS_PER_TABLE` | `maxRowsPerTable` | 150000 |
| `MAX_CELLS_PER_TABLE` | `maxCellsPerTable` | 300000 |
| `MAX_CELL_CHARS` | `maxCellChars` | 12288 |
| `MAX_REPORT_CHARS` | `maxReportChars` | 62914560 |

Proxy- und Ingress-Grenzen mit dem Uploadlimit abstimmen. Bei Änderungen Container neu erstellen bzw. das Helm-Release aktualisieren. Gunicorn verwendet standardmäßig einen Worker mit vier Threads. `GUNICORN_WORKERS`, `GUNICORN_THREADS`, `GUNICORN_TIMEOUT`, `GUNICORN_GRACEFUL_TIMEOUT` und `GUNICORN_KEEP_ALIVE` steuern die Verarbeitung. Für Basic Auth im Container `WEB_USERNAME` und `WEB_PASSWORD` gemeinsam über die geschützte Betriebsumgebung setzen.

## Parameter prüfen

Für den Sollwertvergleich kann in der Desktop- und Weboberfläche eine
optionale Parameter-CSV ausgewählt werden. Der entsprechende Aufruf mit den
mitgelieferten Beispielen läuft im Projektordner.

```powershell
python tablediffgenerator.py testdata/tablediff_ui5_a.html testdata/tablediff_ui5_b.html --parameters testdata/parameters.csv -o vergleich.html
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

## Ergebnis exportieren

Der erzeugte HTML-Report enthält Schaltflächen für den PDF- und CSV-Export.
Der PDF-Export öffnet das Druckfenster des Browsers, in dem der Report als PDF
gespeichert werden kann. Der CSV-Export erzeugt eine UTF-8-Datei mit
Semikolon-Trennung. Sie enthält Tabellenname, Feldbezeichnung, Vergleichsstatus
und die Werte der Eingabedateien. Sollwertspalte und Prüfvermerke bleiben beim
CSV-Export außen vor.

Die vier Tabellenfilter `Übereinstimmungen`, `Abweichungen`, `Fehlende` und
`Diff` können pro Tabelle einzeln oder gleichzeitig aktiviert werden. Bei
mehreren aktiven Filtern wird eine Zeile angezeigt, sobald sie zu mindestens
einem Filter passt. Die Auswahl **Prüfstatus** und der Schalter **Parameter**
schränken die Ansicht unabhängig von diesen vier Filtern ein.

Dieselben Tabellenfilter stehen zusätzlich zentral im Kopf des Reports zur
Verfügung. Eine dort gewählte Kombination wird auf alle Einzeltabellen
übertragen. Die lokalen Schaltflächen zeigen die globale Auswahl ebenfalls an.
Das Inhaltsverzeichnis ist beim Öffnen des Reports zunächst zugeklappt.

Für PDF und CSV stehen dieselben vier Filter zusätzlich zentral im Kopf des
Reports zur Verfügung. Sie können einzeln oder als ODER-Kombination ausgewählt
werden und gelten für alle Tabellen. Standardmäßig sind Übereinstimmungen,
Abweichungen und Fehlende ausgewählt, sodass alle Vergleichszeilen exportiert
werden. `Diff` umfasst Abweichungen und fehlende Werte.

Die Option `Tabellenfilter zusätzlich übernehmen` schränkt die zentrale
Exportauswahl auf die Zeilen ein, die den aktiven Tabellenfiltern, dem
Parameterfilter und dem Prüfstatus entsprechen. Eingeklappte Tabellen werden
dabei berücksichtigt. Ohne diese
Option bestimmen allein die Exportfilter, welche Zeilen exportiert werden.
Prüfvermerke mit Häkchen werden über den separaten JSON-Export gespeichert.

## Prüfvermerke sichern und laden

Ein Kommentar kann bis zu 256 Zeichen umfassen.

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
