# Quellcode und Konfiguration

Die Links öffnen die vollständigen Dateien des eingefrorenen Quellstands. Der Dateibaum unter [quellstand](quellstand/) entspricht den jeweiligen Originalpfaden. [SHA256SUMS](SHA256SUMS) listet alle enthaltenen Dateien einzeln auf.

## Laufzeit

| Datei | Aufgabe und wichtigste Verbindungen |
| --- | --- |
| [compare_codeplug_html.py](quellstand/compare_codeplug_html.py) | Einstiegspunkt. Übergibt an `tablediff.cli.main`. |
| [tablediff/__init__.py](quellstand/tablediff/__init__.py) | Stellt Metadaten und Report-API für Nutzer des Pakets bereit. |
| [tablediff/metadata.py](quellstand/tablediff/metadata.py) | Name, Version und Standard-Suchbegriff. |
| [tablediff/cli.py](quellstand/tablediff/cli.py) | Argumente, Dateiprüfung, Start der GUI oder Aufruf von `build_report`. |
| [tablediff/gui.py](quellstand/tablediff/gui.py) | Tkinter-Oberfläche, Dateiauswahl, Aufruf der Report-API und Browseröffnung. |
| [tablediff/core.py](quellstand/tablediff/core.py) | Parser, Datenmodelle, Limits, Schlüsselvereinigung und Vergleichsregeln. |
| [tablediff/report.py](quellstand/tablediff/report.py) | Report-Orchestrierung, Parameter-CSV, Prüfvermerk-Zuordnung, Rendering und lokale Ausgabe. |
| [tablediff/assets.py](quellstand/tablediff/assets.py) | Eingebettetes CSS und JavaScript für Filter, Prüfvermerke und Exporte. |
| [tablediff/web_limits.py](quellstand/tablediff/web_limits.py) | Web-Standardgrenzen für den HTML-Parser. |
| [Docker/web_app.py](quellstand/Docker/web_app.py) | Flask-Routen, Uploadverarbeitung, Basic-Auth, Fehlerantworten und HTTP-Header. Bindet den Hash des Report-Skripts in die CSP ein. |

## Build, Auslieferung und Betrieb

| Datei oder Verzeichnis | Aufgabe |
| --- | --- |
| [requirements.txt](quellstand/requirements.txt), [requirements-build.txt](quellstand/requirements-build.txt), [tablediffgenerator.spec](quellstand/tablediffgenerator.spec) | Laufzeit- und Buildabhängigkeiten sowie PyInstaller-Konfiguration. |
| [build-pyinstaller.sh](quellstand/build-pyinstaller.sh), [build-windows.bat](quellstand/build-windows.bat), [release_tools/](quellstand/release_tools/) | Desktop-Paketierung, Windows-Runtime-Prüfung und Lizenzhinweise. |
| [Dockerfile](quellstand/Docker/Dockerfile), [Dockerfile.dockerignore](quellstand/Docker/Dockerfile.dockerignore), [requirements-web.txt](quellstand/Docker/requirements-web.txt) | Container-Build, Build-Kontext und direkte Web-Abhängigkeiten. |
| [docker-compose.yaml](quellstand/Docker/docker-compose.yaml), [docker-compose.ghcr.yaml](quellstand/Docker/docker-compose.ghcr.yaml) | Lokaler Build oder Start eines veröffentlichten Container-Images. |
| [Helm-Chart](quellstand/Kubernetes/helm/tablediffgenerator/) | Kubernetes-Deployment, Service, optionaler Ingress, Sicherheitskontext, Ressourcen und Werte für GHCR. |
| [Desktop-Release-Workflow](quellstand/.github/workflows/build-release-assets.yml), [Container-Workflow](quellstand/.github/workflows/publish-container-package.yml) | Automatisierte Builds und Veröffentlichung. |
| [LICENSE](quellstand/LICENSE) | Lizenztext des Projekts. |

## Tests und Beispieldaten

- [test_report.py](quellstand/tests/test_report.py) prüft unter anderem die Report-Ausgabe, die 24-MiB-Eingabegrenze und das Reportlimit, Parameterprüfung, Prüfvermerk-Zuordnung und den Skripthash für die Web-CSP.
- [test_web_app.py](quellstand/tests/test_web_app.py) prüft das Webformular und per Flask-Testclient den gemeinsamen Upload von vier 24 MiB großen HTML-Dateien mit optionaler Parameter-CSV.
- [Testdaten](quellstand/testdata/) enthalten zwei HTML-Dateien und die Parameter-CSV. Die vollständige Testsuite lässt sich aus `quellstand/` mit `python -m unittest discover -s tests` ausführen, wenn die Web-Abhängigkeiten installiert sind.
