# Release-Checkliste

Aktuelle Version: `1.0.4`

Version `1.0.4` verarbeitet standardmäßig bis zu vier HTML-Dateien mit jeweils
72 MiB in der Webanwendung, auf der Kommandozeile und in der Tk-Anwendung. Das
Weblimit von 363 MiB umfasst auch die optionale Parameter-CSV und die
Multipart-Daten. Für Kubernetes liefert Chart `1.0.4` die passenden Upload- und
Speichergrenzen.
Die Standardgrenze für den Parser beträgt 25.560 Tabellen je HTML-Datei.

## Versionsnummer erhöhen

Vor einem neuen Release die zentrale Versionsnummer in `tablediff/metadata.py`
erhöhen:

```python
APP_VERSION = "1.0.4"
```

Anschließend beide Helm-Versionsfelder aus `APP_VERSION` aktualisieren und
`Chart.yaml` zusammen mit `tablediff/metadata.py` committen.

```bash
python3 release_tools/release_version.py --write
python3 release_tools/release_version.py
```

Beide Workflows prüfen vor dem Build, ob die Helm-Metadaten übereinstimmen.
Der Container erhält die Version im OCI-Label `org.opencontainers.image.version`.
Bei einem Lauf auf einem Git-Tag muss auch dessen Version übereinstimmen.
Ein laufendes Helm-Release aktualisiert sich erst durch ein Helm-Upgrade.

Empfohlenes Tag-Schema: `v1.0.4`.

## Lokaler Linux-Build

Eine ausführliche Anleitung für ungeübte Nutzer steht in `BUILD.md`.

```bash
./build-pyinstaller.sh
./dist/tablediffgenerator --version
```

Der Start ohne Kommandozeilenparameter öffnet die GUI:

```bash
./dist/tablediffgenerator
```

## Lokaler Windows-Build

```bat
build-windows.bat
dist\tablediffgenerator.exe --version
```

## GitHub Actions

Workflow: `.github/workflows/build-release-assets.yml`

Der manuell gestartete Workflow übernimmt `APP_VERSION` für alle Plattformen.
Eine optionale Eingabe ohne führendes `v` prüft die erwartete Version. Für Linux und Windows prüft er, ob diese Version mit
`--version` übereinstimmt und ob das Paket einen HTML-Bericht erzeugt.
Wähle auch den gewünschten Branch. `platform: all` baut alle Plattformen,
`platform: windows` führt nur den Windows-Job aus.

Mit `platform: all` entstehen:

- `tablediffgenerator-linux-v<VERSION>.tar.gz`
- `tablediffgenerator-linux-v<VERSION>.tar.gz.sha256`
- `tablediffgenerator-windows-v<VERSION>.zip`
- `tablediffgenerator-windows-v<VERSION>.zip.sha256`
- `tablediffgenerator-macos-v<VERSION>.tar.gz`
- `tablediffgenerator-macos-v<VERSION>.tar.gz.sha256`

Der Windows-Job erzeugt zusätzlich `tablediffgenerator-source-v<VERSION>.zip`
als separates Artefakt `windows-source-assets`. Die Workflow-Ausgabe besteht
aus Actions-Artefakten. Ein GitHub-Release und ein Git-Tag müssen separat
angelegt werden.

Eigene HTML-Eingabedateien und erzeugte Reports werden nicht in Releases
mitverpackt.

Die Desktop-Archive enthalten zusätzlich `source.tar.gz` mit dem für
den Build ausgecheckten Projektquellcode und den Build-Skripten sowie
`third-party/` mit Lizenzhinweisen und einem Verzeichnis der mitgelieferten
nativen Dateien. Die Beispieldateien im Quellcode dienen den Build-Tests.
Bewahre Quell- und Binärstand gemeinsam auf und liefere beide zusammen aus.

Der Projektcode steht unter GPL-3.0-or-later. Die Windows-EXE ist unsigniert
und bleibt ein Testbuild, bis die Bedingungen für den in den
CPython-Windows-Binärdateien eingebetteten Microsoft-Code geklärt sind.
Für die Weitergabe ohne diese Windows-Binärdateien ist das separate Quell-ZIP
vorgesehen. Die [Build-Anleitung](BUILD.md#windows) nennt die Voraussetzungen
und den GUI-Test auf einem sauberen Windows-Zielsystem.

## Container Package / GHCR

Die Webversion wird als Container-Image über GitHub Packages / GHCR
veröffentlicht.

Workflow: `.github/workflows/publish-container-package.yml`

Image:

```text
ghcr.io/thilob/tablediffgenerator-web
```

Der Workflow läuft automatisch bei Pushes auf `main` und `Kubernetes`, wenn
sich relevante Dateien ändern:

- `.github/workflows/publish-container-package.yml`
- `release_tools/release_version.py`
- `Docker/**`
- `Kubernetes/**`
- `compare_codeplug_html.py`
- `tablediff/**`

Ein Push nach `main` veröffentlicht folgende fortlaufend aktualisierte Tags:

```text
latest
kubernetes-latest
```

Der Workflow veröffentlicht außerdem einen Commit-bezogenen Tag:

```text
kubernetes-<kurzer-commit-sha>
```

Der Commit-Tag verwendet die ersten zwölf Zeichen des Commit-Hashes. Builds
auf dem Branch `Kubernetes` veröffentlichen die Kubernetes-Tags. Der Tag
`latest` wird von Builds auf `main` aktualisiert.

Beim manuellen Start kann über die Eingabe `image_tag` zusätzlich ein fester
Versions-Tag wie `1.0.4` veröffentlicht werden. Ein Push nach `main` erzeugt
`latest`, `kubernetes-latest` und den Commit-bezogenen Tag. Für ein Release wird
der Container-Workflow zusätzlich manuell mit derselben Versionsnummer wie der
GitHub-Release gestartet.

Für Kubernetes/Rancher ist die GHCR-Variante vorbereitet in:

```text
Kubernetes/helm/tablediffgenerator/values-ghcr.yaml
```

Beispiel:

```bash
helm upgrade --install tablediffgenerator Kubernetes/helm/tablediffgenerator \
  --namespace tablediff \
  --create-namespace \
  -f Kubernetes/helm/tablediffgenerator/values-ghcr.yaml
```
