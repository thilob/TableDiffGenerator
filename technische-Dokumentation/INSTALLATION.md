# Installation und Bedienung

| Einsatz | Benötigt | Verarbeitung |
| --- | --- | --- |
| [Windows](#windows) | x64-Rechner und Browser | Die Anwendung verarbeitet die Dateien auf Ihrem Rechner. |
| [Docker](#docker) | Docker mit Compose und Linux-Containern | Ein Webdienst nimmt Uploads an. |
| [Kubernetes](#kubernetes) | Cluster, kubectl und Helm | Das Webportal läuft hinter einem Cluster-Service. |

Führen Sie die Befehle mit relativen Pfaden im entpackten Projektordner aus. Bei einem Desktop-Release finden Sie diesen Ordner im Archiv `source.tar.gz`. Für einen ersten Vergleich stehen Ihnen unter `testdata/` Beispieldateien zur Verfügung. Bevor Sie mit betrieblichen Daten arbeiten, prüfen Sie bitte die [Freigabekriterien](IT-SICHERHEIT.md).

## Windows

### Startart auswählen

| Was liegt vor? | Vorgehen |
| --- | --- |
| Selbst erstellte EXE | Öffnen Sie im Projektordner das Verzeichnis `dist` und starten Sie `tablediffgenerator.exe` per Doppelklick. Die Datei enthält Python und die grafische Oberfläche. |
| Windows-Paket im ZIP-Format | Sofern eine Prüfsumme vorliegt, vergleichen Sie diese mit der Ausgabe von `Get-FileHash .\tablediffgenerator-windows-v1.0.6.zip -Algorithm SHA256`. Passen Sie den Dateinamen an Ihre Version an. Entpacken Sie anschließend das Archiv und starten Sie `tablediffgenerator.exe`. |
| Quellcode | Führen Sie im Projektordner `python tablediffgenerator.py` aus. Sie benötigen Python ab Version 3.10 mit Tcl/Tk. Die grafische Oberfläche und die Kommandozeile kommen ohne zusätzliche pip-Pakete aus. Wie Sie eine eigene EXE erstellen, beschreibt die [lokale Build-Anleitung](BUILD-WINDOWS.md). |

Sollte Windows eine fehlende Visual-C++-Laufzeit melden, wenden Sie sich bitte an Ihre IT-Abteilung. Sie kann die [x64-Laufzeit von Microsoft](https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist/) bereitstellen.

### Ersten Bericht erzeugen

1. Wählen Sie in der grafischen Oberfläche `testdata\tablediff_ui5_a.html` und `testdata\tablediff_ui5_b.html` aus. Für eigene Vergleiche können Sie bis zu vier HTML-Benutzerberichte aus CPS Plus verwenden.
2. Behalten Sie für die Beispieldateien die Kennung `Codeplug\` bei. Wenn Sie auch die Sollwerte prüfen möchten, wählen Sie zusätzlich `testdata\parameters.csv` aus.
3. Geben Sie einen Dateinamen für den Bericht an, etwa `vergleich.html`. Wählen Sie einen Ordner, in dem Sie Dateien speichern dürfen, und starten Sie den Vergleich. Standardmäßig öffnet sich der fertige Bericht im Browser.
4. Suchen Sie in der Tabelle `Codeplug\General` nach `Parameter 01-002`. Der Wert der zweiten Datei weicht von der Vorgabe ab. Mit **Diff** können Sie die Ansicht auf abweichende und fehlende Werte beschränken. Falls eine Tabelle leer bleibt, prüfen Sie die [Zuordnung im Parser](ARCHITEKTUR.md).

### Vergleich per PowerShell

Wenn Sie die EXE lokal erstellt haben, können Sie denselben Vergleich direkt aus dem Projektordner aufrufen.

```powershell
.\dist\tablediffgenerator.exe testdata\tablediff_ui5_a.html testdata\tablediff_ui5_b.html --parameters testdata\parameters.csv -o vergleich.html
Invoke-Item .\vergleich.html
```

Mit `-m` oder `--table-marker` können Sie eine andere Tabellenkennung festlegen. Fehlt die Option `-o`, speichert das Programm den Bericht unter dem Namen `codeplug_vergleich.html` im aktuellen Ordner. Achten Sie darauf, dass der Zielordner bereits existiert. Für einen Vergleich ohne Sollwerte lassen Sie `--parameters` und den zugehörigen Dateipfad weg.

Prüfen Sie eine neue Version zunächst in einem separaten Ordner, bevor Sie die Verknüpfung auf die neue EXE umstellen. Zur Deinstallation genügt es, die Programmdateien zu entfernen. Für die Aufbewahrung Ihrer Berichte und Prüfvermerke gelten die jeweiligen betrieblichen Vorgaben.

## Docker

Die [Compose-Datei für GHCR](../Docker/docker-compose.ghcr.yaml) lädt das veröffentlichte Image aus der GitHub Container Registry. Falls der Zugriff eine Anmeldung erfordert, melden Sie sich mit `docker login ghcr.io` über ein Konto mit Leseberechtigung für das Paket an.

Die Vorlage gibt Port 8080 auf dem Host frei. Wenn Sie das Portal ausschließlich auf Ihrem Rechner testen möchten, ändern Sie die Portangabe vor dem Start auf `"127.0.0.1:8080:8080"`. Für den Netzwerkbetrieb richten Sie TLS und eine Zugriffskontrolle ein und beschränken den direkten Zugriff auf das Backend. [Hinweise zu Docker-Portfreigaben](https://docs.docker.com/engine/network/port-publishing/)

```bash
docker compose -f Docker/docker-compose.ghcr.yaml config
docker compose -f Docker/docker-compose.ghcr.yaml up -d
docker compose -f Docker/docker-compose.ghcr.yaml ps
```

Rufen Sie die [Statusseite](http://127.0.0.1:8080/healthz) auf. Eine betriebsbereite Anwendung meldet für `status` den Wert `ok` und zeigt die Versionsnummer an. Prüfen Sie diese Angabe und laden Sie anschließend die beiden Beispieldateien im [Webportal](http://127.0.0.1:8080/) hoch. Falls der Bericht ausbleibt, können Sie die Protokolle mit `docker compose -f Docker/docker-compose.ghcr.yaml logs tablediff-web` einsehen.

Für eine Aktualisierung wählen Sie in der Compose-Datei das freigegebene Image und führen erneut `docker compose -f Docker/docker-compose.ghcr.yaml up -d` aus. Die Vorlage verwendet den Tag `latest` mit `pull_policy: always`. Wenn Sie eine bestimmte Version zuverlässig wiederherstellen möchten, hinterlegen Sie den eindeutigen Digest des Images. Für eine Rückkehr zur vorherigen Version setzen Sie deren Digest wieder ein.

Mit `docker compose -f Docker/docker-compose.ghcr.yaml down` entfernen Sie den Dienst. Für den [lokalen Image-Build](BUILDS.md) steht eine eigene Compose-Datei zur Verfügung.

## Kubernetes

Wenn Sie Rancher verwenden, können Sie die Anwendung [direkt in der Oberfläche installieren und aktualisieren](#grenzwerte-in-rancher-ändern). Die folgenden Helm-Befehle sind dafür nicht erforderlich.

Für die Installation aus dem veröffentlichten Helm-Repository benötigen Sie keinen lokalen Checkout. Das Chart 1.0.7 verwendet das GHCR-Image mit dem Tag `1.0.6`. Für Docker können Sie denselben Stand mit `docker pull ghcr.io/thilob/tablediffgenerator-web:1.0.6` beziehen und diesen Tag anstelle von `latest` in Compose eintragen.

```bash
helm repo add tablediff https://raw.githubusercontent.com/thilob/TableDiffGenerator/helm-charts/
helm repo update tablediff
helm upgrade --install tablediffgenerator tablediff/tablediffgenerator --version 1.0.7 --namespace tablediff --create-namespace
```

Übergeben Sie bei einer Aktualisierung Ihre bisherigen Einstellungen mit `-f` und prüfen Sie insbesondere Image, Ingress und Anmeldung. Ältere Image-Tags in eigenen Werten überschreiben die Paketvorgabe.

### Installation aus dem Quellcode

Prüfen Sie mit `kubectl config current-context` und `kubectl cluster-info`, ob Sie mit dem vorgesehenen Cluster verbunden sind. Die folgenden Befehle verwenden das [Image aus GHCR](../Kubernetes/helm/tablediffgenerator/values-ghcr.yaml) und eignen sich auch für Rancher Server. Wenn Sie die Option `-f` samt Dateipfad weglassen, erwartet das Chart das Image `tablediffgenerator-web:local` auf den Knoten des Clusters.

```bash
helm upgrade --install tablediffgenerator Kubernetes/helm/tablediffgenerator --namespace tablediff --create-namespace -f Kubernetes/helm/tablediffgenerator/values-ghcr.yaml
kubectl -n tablediff rollout status deployment/tablediffgenerator
kubectl -n tablediff get pods,service
kubectl -n tablediff port-forward service/tablediffgenerator 8080:80
```

Lassen Sie die Portweiterleitung während des Tests laufen. Prüfen Sie das Portal und die Statusseite wie im Abschnitt [Docker](#docker) beschrieben. Mit Strg+C beenden Sie die Weiterleitung. Bei Startproblemen liefern `kubectl -n tablediff describe pod -l app.kubernetes.io/name=tablediffgenerator` und die Protokolle der Pods Hinweise auf die Ursache.

### Anpassungen und Aktualisierung

Speichern Sie Ihre Anpassungen an den [Chart-Werten](../Kubernetes/helm/tablediffgenerator/values.yaml) in einer zweiten Values-Datei. Geben Sie diese bei jeder Aktualisierung als letzte Datei mit `-f` an.

| Einstellung | Einsatz |
| --- | --- |
| `image.repository`, `image.tag` | Wählen Sie für einen bestimmten Versionsstand den veröffentlichten Tag `kubernetes-<12 Zeichen des Commit-Hashes>` und prüfen Sie den Digest des laufenden Images. Bei `IfNotPresent` kann Kubernetes für `kubernetes-latest` eine lokal gespeicherte Version verwenden. Wenn Sie jeweils das aktuelle Image beziehen möchten, setzen Sie `image.pullPolicy` auf `Always` und starten Sie die Pods neu. |
| `imagePullSecrets[0].name` | Geben Sie hier den Namen des Registry-Secrets im betreffenden Namespace an. |
| `auth.enabled`, `auth.existingSecret` | Für Basic Auth setzen Sie `auth.enabled` auf `true` und geben unter `auth.existingSecret` den Namen eines Secrets mit den Schlüsseln `username` und `password` an. Der Endpunkt `/healthz` bleibt ohne Anmeldung erreichbar. |
| `service.type`, `ingress.enabled` | Standardmäßig verwendet das Chart ClusterIP und deaktiviert den Ingress. Für einen Ingress konfigurieren Sie Controller, Klasse, Host und TLS. Die Traefik-Vorlage verwendet `tablediffgenerator.localhost`. Wählen Sie NodePort nur, wenn der direkte Zugriff über die Knoten vorgesehen ist. |
| `resources`, `tmp.sizeLimit` | Standardmäßig stehen bis zu 512 MiB Arbeitsspeicher und 768 MiB für temporäre Uploads zur Verfügung. Prüfen Sie den tatsächlichen Bedarf vorab mit großen oder parallelen Vergleichen. |

Wenn Sie zu einer früheren Version zurückkehren möchten, ermitteln Sie mit `helm history tablediffgenerator -n tablediff` die zuletzt freigegebene Revision. Setzen Sie deren Nummer im Befehl `helm rollback tablediffgenerator REVISION -n tablediff` ein. Prüfen Sie anschließend den Digest des Images und den Status der Anwendung. Mit `helm uninstall tablediffgenerator -n tablediff` entfernen Sie das Release.

### Grenzwerte in Rancher ändern

**Repository einmalig einbinden**

1. Öffnen Sie in Rancher den gewünschten Cluster und wählen Sie **Apps → Repositories → Create**.
2. Geben Sie als Namen `tablediffgenerator` ein. Wählen Sie ein Helm-Repository über HTTP(S) und tragen Sie `https://raw.githubusercontent.com/thilob/TableDiffGenerator/helm-charts/` ein. Das öffentliche Repository benötigt keine Anmeldung.
3. Speichern Sie mit **Create**. Prüfen Sie unter **Apps → Charts**, ob **tablediffgenerator** in Chart-Version `1.0.7` verfügbar ist. Das Hinzufügen des Repositorys allein ändert keine laufende Installation.

**Installation oder Aktualisierung**

- **Erstinstallation** – Öffnen Sie unter **Apps → Charts** das Chart **tablediffgenerator** und wählen Sie **Install**. Legen Sie den Release-Namen und den Namespace fest.
- **Bestehende Installation** – Öffnen Sie unter **Apps → Installed Apps** im bisherigen Namespace das Menü **⋮ → Edit/Upgrade** des vorhandenen Releases. Wählen Sie die Chart-Version `1.0.7` und prüfen Sie, ob das Image `ghcr.io/thilob/tablediffgenerator-web:1.0.6` verwendet wird. Ein früher gesetzter Image-Tag kann die Vorgabe überschreiben.

Stellen Sie die neun Zahlenfelder in den Gruppen **Upload**, **Tabellenverarbeitung** und **Bericht** ein. Das veröffentlichte Chart enthält dafür die [questions.yaml](../Kubernetes/helm/tablediffgenerator/questions.yaml). Prüfen Sie Ingress und Anmeldung und bestätigen Sie mit **Install** oder **Upgrade**. Prüfen Sie nach dem Rollout die Version unter `/healthz` und die Anzahl der Dateifelder im Webportal.

Bei älteren Releases haben explizit gesetzte Byte-Werte in `container.maxUploadSize` und `container.maxFileSize` Vorrang. Um auf die MiB-Felder umzustellen, übertragen Sie die bisherigen Werte geteilt durch 1.048.576 in die neuen Felder und entfernen Sie die alten Schlüssel einmalig aus den Release-Werten. Behalten Sie für exakte Größen unterhalb eines MiB oder mit gebrochenen MiB die Byte-Werte bei.

#### Skalierung und Ressourcen

Das Chart 1.0.7 verwendet weiterhin das Web-Image 1.0.6. Die Statusseite `/healthz` meldet die Anwendungsversion 1.0.6. Prüfen Sie die Chart-Version separat unter **Apps → Installed Apps**.

| Feld in Rancher | Helm-Wert | Vorgabe |
| --- | --- | --- |
| Replikazahl durch Helm verwalten | `manageReplicas` | `true` |
| Anzahl der Replikate | `replicaCount` | `1` |
| CPU-Limit je Container | `resources.limits.cpu` | `500m` |
| Arbeitsspeicherlimit je Container | `resources.limits.memory` | `512Mi` |
| Temporärer Speicher je Pod | `tmp.sizeLimit` | `768Mi` |

Bei einem fehlgeschlagenen Upgrade mit `conflict with rancher … .spec.replicas` gehen Sie wie folgt vor.

1. Prüfen Sie unter **Workloads → Deployments** im Namespace des Releases die gewünschte Replikazahl und notieren Sie sie. Prüfen Sie auch, ob ein Autoscaler aktiv ist.
2. Aktualisieren Sie den Katalog unter **Apps → Repositories → Refresh**. Öffnen Sie das bestehende Release unter **Installed Apps → Edit/Upgrade** und wählen Sie Chart 1.0.7.
3. Wenn Rancher oder ein Autoscaler die Anzahl steuern soll, deaktivieren Sie unter **Skalierung** die Option **Replikazahl durch Helm verwalten** (`manageReplicas: false`). Das Chart lässt `spec.replicas` dann vollständig weg. Es erstellt keinen Autoscaler. Wenn Helm die Anzahl steuern soll, lassen Sie die Option aktiviert und tragen Sie beim Wechsel die aktuelle gewünschte Anzahl ein. Der Wert 0 stoppt alle Pods.
4. Prüfen Sie vor **Upgrade** die bisherigen Werte für Image, Ingress, Anmeldung und Ressourcen. Kontrollieren Sie anschließend die gewünschte und die verfügbare Pod-Anzahl. Beim erstmaligen Weglassen von `spec.replicas` kann Kubernetes die Anzahl [auf ein Replikat zurücksetzen](https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/#migrating-deployments-and-statefulsets-to-horizontal-autoscaling). Bei manueller Skalierung stellen Sie die gewünschte Anzahl gegebenenfalls im Deployment wieder her.

Unter **Ressourcen** verwenden Sie Kubernetes-Einheiten. `500m` entspricht einem halben CPU-Kern. Speicherwerte benötigen eine passende Einheit wie `Mi` oder `Gi`. Halten Sie die Limits mindestens so hoch wie die Anforderungen unter `resources.requests` (standardmäßig `50m` und `128Mi`). Die Werte gelten pro Pod mit einem Web-Container. Berücksichtigen Sie alle Replikate und parallele Uploads bei der Kapazitätsplanung.

#### Neue Versionen erkennen und automatisch installieren

Öffnen Sie **Apps → Installed Apps** und prüfen Sie die Spalte **Upgradable**. Wenn eine erwartete Version fehlt, wählen Sie unter **Apps → Repositories** den Katalog `tablediffgenerator` aus und klicken Sie auf **Refresh**. Warten Sie auf den Status **Active**. Damit aktualisieren Sie den Katalog. Das installierte Release bleibt bis zum Upgrade unverändert. Prüfen Sie vor der Auswahl die Quelle, da Rancher auch gleichnamige Charts anderer eingebundener Repositorys berücksichtigen kann. [Rancher-Dokumentation zu Helm-Katalogen](https://ranchermanager.docs.rancher.com/how-to-guides/new-user-guides/helm-charts-in-rancher/)

Für automatische Patch-Upgrades können Sie [Fleet HelmOps](https://fleet.rancher.io/how-tos-for-users/helm-ops) einsetzen, sofern Ihre Fleet-Installation die Ressource `HelmOp` unterstützt. Der folgende Ausschnitt zeigt die Einstellungen innerhalb von `spec` eines HelmOp für eine Testinstallation. Legen Sie den Fleet-Arbeitsbereich und die Zielcluster vorab fest.

```yaml
pollingInterval: 1h
namespace: tablediff-test
helm:
  releaseName: tablediffgenerator-test
  repo: https://raw.githubusercontent.com/thilob/TableDiffGenerator/helm-charts/
  chart: tablediffgenerator
  version: "1.0.x"
```

Fleet prüft stündlich, ob eine neuere passende Chart-Version vorliegt, und installiert sie in den ausgewählten Clustern. Der Bereich umfasst beispielsweise 1.0.7, schließt 1.1.0 aber aus. Übernehmen Sie eigene Grenzwerte, Ingress und Anmeldung in `helm.values`. Lassen Sie den Image-Tag offen, damit jedes veröffentlichte Chart sein passendes Image verwendet.

Testen Sie die Umstellung zuerst in einem separaten Namespace. Verwalten Sie ein bestehendes Release erst nach geplanter Übergabe über Fleet. Parallele Änderungen über das Rancher-App-Formular können beim nächsten Abgleich verloren gehen. Für eine manuelle Freigabe im Produktivbetrieb können Sie die Version fest vorgeben und erst nach dem Test anheben.

#### Wenn Rancher das Upgrade nicht anbietet

Prüfen Sie zuerst den Cluster, den Namespace und den Synchronisierungsstatus des Repositorys. Falls Rancher dem bestehenden Helm-Release das Chart nicht zuordnen kann, können Sie es vom Administrationsrechner aus aktualisieren. Verwenden Sie denselben Release-Namen und Namespace, damit keine zweite Installation entsteht.

```bash
kubectl config current-context
helm list --all-namespaces
```

Das Beispiel gilt für das Release `tablediffgenerator` im Namespace `tablediff`. [Helm übernimmt mit `--reset-then-reuse-values`](https://helm.sh/docs/helm/helm_upgrade/) die bisherigen eigenen Einstellungen auf Basis der neuen Chart-Vorgaben. Der Befehl setzt das Image ausdrücklich auf die veröffentlichte Version. Passen Sie die Image-Angaben an, wenn Sie eine eigene Registry verwenden.

```bash
helm upgrade tablediffgenerator tablediffgenerator --repo https://raw.githubusercontent.com/thilob/TableDiffGenerator/helm-charts/ --namespace tablediff --version 1.0.7 --reset-then-reuse-values --set-string image.repository=ghcr.io/thilob/tablediffgenerator-web,image.tag=1.0.6 --wait
helm status tablediffgenerator --namespace tablediff
```

## Grenzen und Betrieb

Die Desktop-Anwendung erlaubt standardmäßig 72 MiB je Eingabedatei (`TABLEDIFF_MAX_INPUT_MIB`) und 62.914.560 Zeichen je Bericht (`TABLEDIFF_MAX_REPORT_CHARS`). Wenn Sie diese Grenzen anpassen möchten, weisen Sie den Umgebungsvariablen vor dem Start positive ganze Zahlen zu. Berücksichtigen Sie bei der Speicherplanung auch die Eingabedateien und die eingelesenen Tabellen.

Ändern Sie für Docker die Werte unter `services.tablediff-web.environment` in der [lokalen Compose-Datei](../Docker/docker-compose.yaml) oder der [GHCR-Variante](../Docker/docker-compose.ghcr.yaml). Bauen Sie das lokale Image nach der Codeänderung einmal mit `docker compose -f Docker/docker-compose.yaml up -d --build` neu. Für spätere Änderungen an den Grenzwerten genügt `up -d` mit der jeweiligen Compose-Datei.

Alle Webgrenzen erfordern positive ganze Zahlen. Compose verwendet Bytes für die Größen, Rancher und Helm verwenden MiB. Das Formular reserviert zwei der 1.000 Multipart-Felder für CSV und Suchbegriff. Daher sind höchstens 998 HTML-Dateifelder möglich. Bei weniger als neun erlaubten Zeichen müssen Sie den Suchbegriff selbst eingeben.

| Web-Variable | Helm unter `container` | Standard |
| --- | --- | --- |
| `MAX_UPLOAD_SIZE` | `maxUploadSizeMiB` | 380633088 Bytes (363 MiB) inkl. Multipart |
| `MAX_FILE_SIZE` | `maxFileSizeMiB` | 75497472 Bytes (72 MiB) je HTML oder CSV |
| `MAX_FILES` | `maxFiles` | 4 HTML-Dateien |
| `MAX_TABLE_MARKER_CHARS` | `maxTableMarkerChars` | 128 Zeichen |
| `MAX_TABLES_PER_FILE` | `maxTablesPerFile` | 25560 |
| `MAX_ROWS_PER_TABLE` | `maxRowsPerTable` | 150000 |
| `MAX_CELLS_PER_TABLE` | `maxCellsPerTable` | 300000 |
| `MAX_CELL_CHARS` | `maxCellChars` | 12288 |
| `MAX_REPORT_CHARS` | `maxReportChars` | 62914560 |

Die Gesamtgrenze bleibt bei Änderungen der Dateianzahl oder Einzelgröße unabhängig. Für fünf HTML-Dateien und eine CSV mit je 72 MiB ergeben sich mit 3 MiB Reserve 435 MiB (456130560 Bytes). Stimmen Sie Proxy, Ingress, temporären Speicher und Arbeitsspeicher auf die erwartete Last ab.

Gunicorn verwendet standardmäßig einen Worker mit vier Threads. Über `GUNICORN_WORKERS`, `GUNICORN_THREADS`, `GUNICORN_TIMEOUT`, `GUNICORN_GRACEFUL_TIMEOUT` und `GUNICORN_KEEP_ALIVE` können Sie die Parallelität und die Zeitlimits anpassen. Wenn Sie Basic Auth verwenden, stellen Sie `WEB_USERNAME` und `WEB_PASSWORD` gemeinsam über die geschützte Betriebsumgebung bereit.

## Parameter prüfen

In der Desktop-Anwendung und im Webportal können Sie eine CSV-Datei mit Sollwerten auswählen. Für die Prüfung über die Kommandozeile führen Sie den folgenden Befehl im Projektordner aus.

```powershell
python tablediffgenerator.py testdata/tablediff_ui5_a.html testdata/tablediff_ui5_b.html --parameters testdata/parameters.csv -o vergleich.html
```

Speichern Sie die CSV-Datei in UTF-8 ohne Kopfzeile. Die drei Spalten enthalten Tabellenname, Feldbezeichnung und Sollwert. Verwenden Sie durchgehend Komma, Semikolon oder Tabulator als Trennzeichen. Schließen Sie Felder, die das Trennzeichen enthalten, in doppelte Anführungszeichen ein.

```csv
General,Parameter 01-001,8286
General,Parameter 01-002,Open 22
```

Die vorangestellte Tabellenkennung `Codeplug\` können Sie weglassen. Leerzeichen am Anfang und Ende der ersten beiden Spalten werden ignoriert. Schrägstriche in Feldbezeichnungen wie `RUA/RUI` bleiben erhalten. Ältere Dateien mit zwei Spalten im Format `Tabellenname/Feldbezeichnung,Sollwert` können Sie weiterhin verwenden.

Findet die Anwendung einen passenden Schlüssel, zeigt sie in der betreffenden Zeile den Sollwert und die Kennzeichnung **Parameter** an. Die Kennzeichnung ist grün, wenn die aufbereiteten Werte aller HTML-Dateien genau mit der Vorgabe übereinstimmen. Dabei berücksichtigt die Anwendung auch die Groß- und Kleinschreibung. Fehlt ein Wert oder weicht er ab, erscheint die Kennzeichnung rot und die betroffenen Zellen erhalten einen Rahmen. Ein vorhandenes, leeres Feld kann mit einem leeren Sollwert übereinstimmen.

**Wiederholte Felder.** Der Bericht nummeriert gleichnamige Felder innerhalb einer Tabelle in Lesereihenfolge, etwa `Modus [1]` und `Modus [2]`. Für einen einheitlichen Sollwert genügt eine CSV-Zeile. Auch mehrere identische Vorgaben gelten gemeinsam für alle Vorkommen.

Wechselt der Sollwert, tragen Sie jedes Vorkommen in derselben Reihenfolge wie in den HTML-Dateien ein. Bei zweimal `Aktivieren` und danach `Deaktivieren` benötigen Sie drei Zeilen. Fehlt ein Eintrag in der Mitte, verschiebt sich die Zuordnung der folgenden Vorkommen dieses Felds. Zusätzliche HTML-Vorkommen über die gemischte Sollwertfolge hinaus bleiben ohne Sollwertprüfung.

**Parameter** allein zeigt alle Zeilen mit einer Sollwertvorgabe. Sind **Diff** und **Parameter** gleichzeitig aktiv, sehen Sie alle abweichenden und fehlenden Zeilen sowie alle Zeilen mit Sollwert. Auch übereinstimmende Werte mit Sollwert bleiben sichtbar. Am Ende des Berichts finden Sie die CSV-Schlüssel, denen die Anwendung kein Feld zuordnen konnte.

## Im Bericht navigieren

Öffnen Sie das zunächst eingeklappte **Inhaltsverzeichnis**. Über die Pfeile klappen Sie einzelne Zweige auf und zu. **Alle Zweige aufklappen** und **Alle Zweige zuklappen** ändern nur die Baumansicht. Die Vergleichstabellen behalten ihren Aufklappzustand.

Geben Sie unter **Tabellen suchen** einen Teil des vollständigen Pfads ein, etwa `Codeplug\Gen`. Die Suche öffnet die passenden Zweige und ignoriert Groß- und Kleinschreibung. Sie grenzt nur das Inhaltsverzeichnis ein. Mit **Suche leeren** stellen Sie den vorherigen Aufklappzustand wieder her.

Klicken Sie auf den Tabellennamen, um die Tabelle zu öffnen und zu ihr zu springen. Hat sie selbst Untereinträge, wählen Sie im Zweig **Zur Tabelle**. Im Tabellenkopf steht der vollständige Pfad in einer eigenen Zeile über den Filtern. Die Abstände im Kopf sind verkleinert, die Wertezeilen behalten ihre bisherige Höhe.

## Tabellen filtern

Beim Aktivieren von **Diff** oder **Parameter** klappen alle Tabellen auf. Das gilt auch für **Diff** in einer einzelnen Tabelle. Sie können die Tabellen danach wieder zuklappen, ohne die Filter zu ändern.

Für jede Tabelle können Sie die Filter **Übereinstimmungen**, **Abweichungen**, **Fehlende** und **Diff** kombinieren. Eine Zeile bleibt sichtbar, wenn sie mindestens einem der ausgewählten Kriterien entspricht. Bei aktivem **Diff** ergänzt **Parameter** die Auswahl um alle Zeilen mit Sollwert. Ohne **Diff** beschränkt **Parameter** die Auswahl auf Zeilen mit Sollwert. Der **Prüfstatus** grenzt das Ergebnis in beiden Fällen weiter ein.

Wenn Sie die Filter im Kopf des Berichts ändern, übernimmt jede Tabelle diese Auswahl. Die Schaltflächen an den einzelnen Tabellen zeigen die jeweils aktiven Filter an.

Die Option **Tabellen ohne sichtbare Wertezeilen ausblenden** ist zunächst ausgeschaltet. Aktivieren Sie sie beispielsweise zusammen mit **Diff**, um nur Tabellen mit abweichenden oder fehlenden Werten zu sehen. Der Hinweis „Tabelle fehlt oder leer“ zählt dabei nicht als Wertezeile. Zugeklappte Tabellen mit Treffern bleiben sichtbar.

Ausgeblendete Tabellen verschwinden auch aus der Pfadsuche und dem Inhaltsverzeichnis. Sobald eine Wertezeile wieder zur Auswahl passt, erscheint die Tabelle erneut. Um den lokalen Filter einer ausgeblendeten Tabelle zu ändern, schalten Sie die Option vorübergehend aus.

## Ergebnis exportieren

Wählen Sie **Als PDF exportieren**, um den Druckdialog des Browsers zu öffnen. Dort können Sie den Bericht als PDF speichern. Mit **Als CSV exportieren** erhalten Sie eine UTF-8-Datei mit Semikolon als Trennzeichen. Sie enthält den Tabellennamen, die Feldbezeichnung, den Vergleichsstatus und die Werte der Eingabedateien. Die Sollwertspalte und die Prüfvermerke sind im CSV-Export nicht enthalten.

Für den PDF- und CSV-Export legen Sie im Kopf des Berichts gesondert fest, welche Zeilen Sie ausgeben möchten. Die Exportfilter gelten für alle Tabellen. In der Voreinstellung umfasst der Export sämtliche Vergleichszeilen. Möchten Sie ausschließlich abweichende und fehlende Werte ausgeben, wählen Sie als einzigen Exportfilter **Diff**.

Mit **Tabellenfilter zusätzlich übernehmen** berücksichtigen Sie beim Export auch die aktuelle Auswahl der Tabellen, den Parameterfilter und den Prüfstatus. Dies gilt ebenso für eingeklappte Tabellen. Ist die Option deaktiviert, bestimmen allein die Exportfilter den Umfang der Ausgabe.

## Prüfvermerke sichern und laden

Das Kommentarfeld nutzt die volle Breite der Spalte **Prüfvermerk**. Rechts darunter können Sie die Zeile als **Geprüft** markieren. Für längere Anmerkungen mit bis zu 256 Zeichen lässt sich das Kommentarfeld nach unten vergrößern. Unter **Tabellenfilter** können Sie über **Prüfstatus** gezielt die bereits geprüften oder die noch offenen Zeilen anzeigen.

Mit **Prüfvermerke exportieren** speichern Sie den Bearbeitungsstand als JSON-Datei. Der Dateiname richtet sich nach dem geöffneten Bericht. So gehört zu `vergleich.html` die Datei `vergleich.json`. Fehlt dem Bericht im Browser ein HTML-Dateiname, lautet der vorgeschlagene Name `pruefvermerke.json`.

Wenn Sie nach dem letzten Export oder Import Änderungen vornehmen, erscheint im Bericht ein Hinweis. Beim Schließen oder Neuladen der Seite kann der Browser Sie zusätzlich vor dem Verlust ungesicherter Änderungen warnen.

Mit **Prüfvermerke importieren** ersetzen Sie die aktuellen Einträge durch den gespeicherten Stand desselben Vergleichs. Wenn Sie den Bericht lokal erstellen, sucht die Anwendung im Ausgabeordner nach einer gleichnamigen JSON-Datei. Gehört diese zum Vergleich, erscheint der Dateiname neben der Schaltfläche **Prüfvermerke importieren**. Wählen Sie die angezeigte Datei im Dateidialog aus, um die Vermerke zu laden.
