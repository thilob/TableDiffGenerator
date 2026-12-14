# Weitere Builds und Veröffentlichung

Führen Sie die folgenden Befehle im Projektordner aus. Wenn Sie eine Windows-EXE erstellen möchten, finden Sie die einzelnen Schritte einschließlich der Vorbereitung für den Offline-Betrieb in der [Anleitung zum lokalen Windows-Build](BUILD-WINDOWS.md). Für bereits erstellte Pakete folgen Sie der [Installationsanleitung](INSTALLATION.md).

## Desktop unter Linux und macOS

Installieren Sie auf dem jeweiligen Zielsystem Python ab Version 3.10 mit pip, venv und Tcl/Tk. Unter Debian und Ubuntu benötigen Sie dafür unter anderem die Pakete `python3-venv` und `python3-tk`. Verwenden Sie eine frische Projektkopie. Das Shellskript richtet bei Bedarf die virtuelle Umgebung `.venv` ein und installiert die im Projekt festgelegte Version von PyInstaller.

```bash
python3 -m tkinter
bash build-pyinstaller.sh
.venv/bin/python -m unittest discover -s tests -p test_report.py -v
./dist/tablediffgenerator --version
./dist/tablediffgenerator testdata/tablediff_ui5_a.html testdata/tablediff_ui5_b.html -o build/vergleich.html
./dist/tablediffgenerator
```

Schließen Sie das Tk-Testfenster, bevor Sie das Build-Skript ausführen. Prüfen Sie anschließend die Versionsausgabe und den erzeugten Bericht. Der letzte Befehl startet die grafische Oberfläche. Auf einem System ohne grafische Sitzung können Sie die Kommandozeilenfunktionen prüfen. Unter Linux empfiehlt sich ein zusätzlicher Test auf der ältesten Distribution, die Sie unterstützen möchten.

## Webportal und Container

Für einen lokalen Funktionstest des Webportals ohne Container richten Sie eine eigene Python-Umgebung ein. Unter Windows ersetzen Sie in den folgenden Befehlen `python3` durch `python` und `.venv/bin/python` durch `.venv\Scripts\python.exe`.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r Docker/requirements-web.txt
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python Docker/web_app.py
```

Das Entwicklungsportal erreichen Sie unter `http://127.0.0.1:8080/`. Beenden Sie den Server nach dem Test mit Strg+C. Im Container übernimmt Gunicorn den Start der Flask-Anwendung.

### Image lokal erstellen

```bash
docker build -f Docker/Dockerfile -t tablediffgenerator-web:local .
docker run --rm -p 127.0.0.1:8080:8080 tablediffgenerator-web:local
```

Alternativ können Sie das Image mit `docker compose -f Docker/docker-compose.yaml up -d --build` erstellen und den Dienst gleichzeitig starten. Die mitgelieferte Konfiguration gibt Port 8080 auf dem Host frei. Beschränken Sie den Zugriff bei einem Einzelplatztest wie in der [Docker-Installation](INSTALLATION.md#docker) beschrieben. Prüfen Sie den Status des Dienstes. Mit `docker compose -f Docker/docker-compose.yaml down` können Sie ihn anschließend entfernen.

Wenn Sie Rancher Desktop mit containerd verwenden, können Sie das Image mit `nerdctl -n k8s.io build -f Docker/Dockerfile -t tablediffgenerator-web:local .` für den lokalen Knoten erstellen. Für einen Cluster mit mehreren Knoten stellen Sie das Image in einer Registry bereit, auf die alle Knoten zugreifen können. Halten Sie nach dem Hochladen den Digest fest und tragen Sie das Repository und den Tag im Helm-Chart ein.

Mit den folgenden Befehlen prüfen Sie das Chart vor der Installation und sehen, welche Kubernetes-Ressourcen Helm mit den angegebenen Werten erzeugen würde.

```bash
helm lint Kubernetes/helm/tablediffgenerator
helm template tablediffgenerator Kubernetes/helm/tablediffgenerator -f Kubernetes/helm/tablediffgenerator/values-ghcr.yaml
```

## Desktop-Release über GitHub Actions

1. Legen Sie für eine neue Version `APP_VERSION` in `tablediff/metadata.py` fest. Gleichen Sie die Versionsangaben im Workflow, in der Dokumentation und im zugehörigen Chart ab. Wählen Sie anschließend den geprüften Commit für die Veröffentlichung aus.
2. Starten Sie den Workflow [Build Release Assets](../.github/workflows/build-release-assets.yml) manuell und geben Sie die Versionsnummer ohne vorangestelltes `v` ein. Mit `platform: windows` erhalten Sie die Windows-EXE und das Quellarchiv. Mit `all` erstellen Sie zusätzlich die Pakete für Linux und macOS.
3. Die Jobs für Linux und Windows prüfen die Versionsausgabe und die Berichtserstellung und führen die Reporttests aus. Der macOS-Job prüft die Versionsausgabe. Testen Sie die grafische Oberfläche zusätzlich auf den vorgesehenen Zielsystemen.
4. Laden Sie unter **Artifacts** die gewünschten Archive und die zugehörigen SHA-256-Dateien herunter. Das Windows-Paket trägt den Namen `tablediffgenerator-windows-v<VERSION>.zip`. Für Linux und macOS lautet das Namensschema `tablediffgenerator-<plattform>-v<VERSION>.tar.gz`. Die Desktop-Pakete enthalten die README, die Lizenz, die technische Dokumentation, `source.tar.gz` sowie `third-party/CONTENTS.txt` und die Lizenzhinweise. Das separate Archiv `tablediffgenerator-source-v<VERSION>.zip` enthält den Quellcode für den lokalen Build.
5. Prüfen Sie den Paketinhalt und die Zuordnung zum Quellcode anhand der [Freigabekriterien](IT-SICHERHEIT.md). Legen Sie nach der Freigabe den Git-Tag (z. B. `v1.0.6`) und das Release für den geprüften Commit separat an. Archivieren Sie die Quellen und Binärpakete gemeinsam.

Wenn Sie die Windows-Paketierung ändern, gleichen Sie die [Quellen der Drittanbieterhinweise](../release_tools/windows-notices/ORIGINS.md) mit den tatsächlich verwendeten Komponenten ab.

## Container über GitHub Packages

Der [Container-Workflow](../.github/workflows/publish-container-package.yml) veröffentlicht das Image unter `ghcr.io/thilob/tablediffgenerator-web`. Er startet bei Änderungen auf den Branches `main` und `Kubernetes`, sofern sie den Workflow selbst, die Verzeichnisse `Docker/`, `Kubernetes/` oder `tablediff/` oder eine der beiden Python-Startdateien betreffen.

- Auf beiden Branches vergibt der Workflow die Tags `kubernetes-latest` und `kubernetes-<erste zwölf Zeichen des Commit-Hashes>`. Auf `main` erhält das Image zusätzlich den Tag `latest`.
- Bei einem manuellen Start können Sie über `image_tag` einen weiteren Tag angeben. Dokumentieren Sie für die Veröffentlichung anhand des Digests, welches Image zum geprüften Versionsstand gehört.

## Webversion für Docker und Rancher veröffentlichen

1. Prüfen Sie die Übereinstimmung von `APP_VERSION`, Chart-Version und `appVersion`. Führen Sie die Tests und `helm lint` aus. Pushen Sie den geprüften Commit auf `main`.
2. Starten Sie nach dem automatischen Image-Build den Container-Workflow auf demselben Commit manuell mit der Versionsnummer als `image_tag`. Prüfen Sie die Revision und den Digest in GHCR.
3. Kopieren Sie das Chart in ein leeres Arbeitsverzeichnis. Setzen Sie in der Kopie unter `image` das Repository `ghcr.io/thilob/tablediffgenerator-web` und die Versionsnummer als Tag. Das Chart im Quellbaum behält seine lokalen Build-Vorgaben.
4. Checken Sie den Branch `helm-charts` separat aus. Erstellen Sie das Paket mit `helm package CHARTKOPIE --destination KATALOG` im ausgecheckten Katalog und aktualisieren Sie dort mit `helm repo index KATALOG` den Index. Behalten Sie frühere Pakete bei und verwenden Sie für jede Veröffentlichung eine neue Version.
5. Prüfen Sie das gerenderte Deployment und die enthaltene `questions.yaml`. Committen und pushen Sie das Paket und den Index auf `helm-charts`. Prüfen Sie den Abruf wie in der [README](../README.md#webportal-106) beschrieben.
