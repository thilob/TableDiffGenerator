# Weitere Builds und Veröffentlichung

Alle Beispiele starten im Projektstamm. Der [lokale Windows-Build](BUILD-WINDOWS.md) beschreibt auch die Erstellung ohne Netzwerkzugriff. Für die Nutzung fertiger Pakete siehe [Installation](INSTALLATION.md).

## Desktop unter Linux und macOS

Auf dem jeweiligen Zielbetriebssystem Python ab 3.10 mit pip, venv und Tcl/Tk bereitstellen. Unter Debian/Ubuntu sind dafür unter anderem `python3-venv` und `python3-tk` erforderlich. Das Shellskript nutzt eine lokale `.venv` und installiert PyInstaller aus den hinterlegten Requirements. Für einen sauberen Build eine frische Quellkopie verwenden.

```bash
python3 -m tkinter
bash build-pyinstaller.sh
.venv/bin/python -m unittest discover -s tests -p test_report.py -v
./dist/tablediffgenerator --version
./dist/tablediffgenerator testdata/tablediff_ui5_a.html testdata/tablediff_ui5_b.html -o build/vergleich.html
./dist/tablediffgenerator
```

Das Tk-Testfenster vor dem Build schließen. Version und erzeugten Bericht prüfen. Im letzten Schritt die GUI testen. Unter Linux zusätzlich die älteste vorgesehene Zielplattform prüfen. Bei fehlender grafischer Sitzung ist nur der CLI-Test möglich.

## Webportal und Container

Für einen lokalen Funktionstest des Webportals ohne Container eine separate Python-Umgebung verwenden. Unter Windows heißen die Interpreterpfade `python` und `.venv\Scripts\python.exe`.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r Docker/requirements-web.txt
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python Docker/web_app.py
```

Das Entwicklungsportal ist unter `http://127.0.0.1:8080/` erreichbar. Nach dem Test mit Strg+C beenden. Im Container startet Gunicorn die Flask-Anwendung.

### Image lokal erstellen

```bash
docker build -f Docker/Dockerfile -t tablediffgenerator-web:local .
docker run --rm -p 127.0.0.1:8080:8080 tablediffgenerator-web:local
```

Alternativ baut und startet `docker compose -f Docker/docker-compose.yaml up -d --build` den Dienst. Die mitgelieferte Datei veröffentlicht Port 8080 auf dem Host. Für den Einzelplatz die Bindung gemäß [Docker-Installation](INSTALLATION.md#docker) beschränken. Status prüfen und den Dienst mit `docker compose -f Docker/docker-compose.yaml down` entfernen.

Für Rancher Desktop mit containerd kann `nerdctl -n k8s.io build -f Docker/Dockerfile -t tablediffgenerator-web:local .` den lokalen Knoten versorgen. Bei mehreren Knoten das Image über eine erreichbare Registry bereitstellen. Nach dem Push den Digest protokollieren und Repository und Tag im Chart setzen. Ein Helm-Chart lässt sich vor der Installation lokal prüfen.

```bash
helm lint Kubernetes/helm/tablediffgenerator
helm template tablediffgenerator Kubernetes/helm/tablediffgenerator -f Kubernetes/helm/tablediffgenerator/values-ghcr.yaml
```

## Desktop-Release über GitHub Actions

1. Geprüften Commit auswählen. Für eine neue Version `APP_VERSION` in `tablediff/metadata.py` festlegen und Versionsangaben in Workflow, Dokumentation und zugehörigem Chart abgleichen.
2. [Build Release Assets](../.github/workflows/build-release-assets.yml) manuell mit der Versionsnummer ohne `v` starten. `platform: windows` erzeugt die Windows-EXE und das Quell-ZIP. `all` erstellt zusätzlich Linux- und macOS-Pakete.
3. Die Jobs für Linux und Windows prüfen Versionsausgabe, Berichtserzeugung und Reporttests. Der macOS-Job prüft die Versionsausgabe. Die GUI und die Zielsysteme separat abnehmen.
4. Unter **Artifacts** die gewünschten Archive und zugehörigen SHA-256-Dateien herunterladen. Windows liefert `tablediffgenerator-windows-v<VERSION>.zip`, Linux und macOS jeweils `tablediffgenerator-<plattform>-v<VERSION>.tar.gz`. Die Desktop-Pakete enthalten README, Lizenz, technische Dokumentation, `source.tar.gz` sowie `third-party/CONTENTS.txt` und Lizenzhinweise. Das separate `tablediffgenerator-source-v<VERSION>.zip` enthält den Quellcode für den lokalen Build.
5. Paketinhalt, Quellzuordnung und Freigabe nach [IT-Sicherheit](IT-SICHERHEIT.md) prüfen. Für eine genehmigte Veröffentlichung Tag (Schema `v1.0.4`) und Release separat am geprüften Commit anlegen. Quellen und Binärpakete gemeinsam archivieren.

Bei Änderungen an der Windows-Paketierung die [Quellen der Drittanbieterhinweise](../release_tools/windows-notices/ORIGINS.md) mit den verwendeten Build-Komponenten abgleichen.

## Container über GitHub Packages

Der [Container-Workflow](../.github/workflows/publish-container-package.yml) veröffentlicht bei relevanten Änderungen auf `main` oder `Kubernetes` nach `ghcr.io/thilob/tablediffgenerator-web`. Pfadfilter umfassen den Workflow, `Docker/`, `Kubernetes/`, beide Python-Starter und `tablediff/`.

- Beide Branches erzeugen `kubernetes-latest` und `kubernetes-<erste zwölf Zeichen des Commit-Hashes>`. Auf `main` kommt `latest` hinzu.
- Ein manueller Lauf erlaubt einen zusätzlichen `image_tag`. Für die Veröffentlichung den geprüften Versionsstand und das tatsächlich verteilte Image anhand des Digests zuordnen.
