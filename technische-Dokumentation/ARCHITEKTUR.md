# Programmprinzip und Architektur

## Vom Benutzerbericht zum Vergleich

Ein Beispiel aus den mitgelieferten Testdaten macht den Ablauf nachvollziehbar. Aus dem Projektordner in PowerShell ausführen und anschließend `vergleich.html` im Browser öffnen.

```powershell
python tablediffgenerator.py testdata/tablediff_ui5_a.html testdata/tablediff_ui5_b.html --parameters testdata/parameters.csv -o vergleich.html
```

### Warum erscheint eine Zeile als Abweichung?

1. [cli.py](../tablediff/cli.py) liest in `main` die beiden Dateipfade, den CSV-Pfad und das Ausgabeziel. Beim Start ohne Argumente übernimmt [gui.py](../tablediff/gui.py) mit `run_gui`. Der Klick auf die Vergleichsschaltfläche ruft `TableDiffGui._run_compare` auf. Beide Wege führen zu `build_report`.
2. [core.py](../tablediff/core.py) erkennt in `parse_codeplug_tables` die Überschrift `Codeplug\General` am Suchbegriff `Codeplug\`. `extract_key_value_rows` liest in der folgenden Tabelle den Schlüssel `Parameter 01-002` aus Spalte zwei und den Wert aus Spalte drei.
3. [report.py](../tablediff/report.py) führt in `build_report_html` beide Quellen nach Tabelle und Feld zusammen. Die Zeile enthält `Open 22` und `B-01-002-G491AK`. `row_status` in `core.py` ergibt `different`, weil beide Werte vorhanden sind und voneinander abweichen.
4. `read_parameters` liest aus [parameters.csv](../testdata/parameters.csv) für `Codeplug\General/Parameter 01-002` den Sollwert `Open 22`. `render_row` markiert die zweite Zelle. Die beiden Quelldateien werden auch ohne CSV miteinander verglichen.
5. `build_report` schreibt den fertigen Bericht als UTF-8-Datei. Der Browser führt das in [assets.py](../tablediff/assets.py) definierte JavaScript aus. `filterAllTables` und `applyStatusesToTable` blenden beim Klick auf **Diff** die übereinstimmenden Zeilen aus. Dafür werden die Eingabedateien kein zweites Mal gelesen.

### Wo setzt die Fehlersuche an?

| Beobachtung | Erste Prüfstelle |
| --- | --- |
| Eine Tabelle fehlt | `TableParser` und `parse_codeplug_tables` in `core.py`. Steht die Kennung in einer eigenen Tabelle unmittelbar vor den Daten? |
| Ein Feld fehlt | `extract_key_value_rows` in `core.py`. Hat die Zeile mindestens drei Spalten und einen gültigen Schlüssel? |
| Die Sollwertprüfung fehlt | `read_parameters` und `render_row` in `report.py`. Stimmen Tabellenname, Schrägstrich und Feldname genau? |
| Ausgabe lässt sich nicht speichern | `build_report` in `report.py` prüft Pfade und schreibt im Zielverzeichnis. Die GUI legt fehlende Zielordner an. Für die CLI den Ordner vorher anlegen. |
| Prüfvermerk lässt sich nicht laden | `review_id` in `report.py` und `setupReviewNotes` in `assets.py`. Reihenfolge der Quellen, Vergleichs-ID und Zeilen-IDs prüfen. |
| Nur der Webvergleich schlägt fehl | `compare` in [web_app.py](../Docker/web_app.py) und die [Uploadgrenzen](INSTALLATION.md) prüfen. |

## Datenfluss

```mermaid
flowchart LR
    A["Desktop-GUI / CLI"] --> L["Lokale Report-Erzeugung"]
    W["Webformular / POST /compare"] --> T["Temporäre Uploads"]
    T --> R["Gemeinsame Report-Erzeugung"]
    L --> R
    R --> P["HTML-Parser und Tabellenmodell"]
    P --> R
    C["Optionale Parameter-CSV"] --> R
    R --> B["HTML-Report im Browser"]
    B --> E["PDF-Druck / CSV-Export"]
    B <-->|"Manuell"| J["Prüfvermerk-JSON"]
```

## Verarbeitungsablauf

1. **Eingabe entgegennehmen.** [Der Starter](../tablediffgenerator.py) ruft `cli.main` auf. Ohne Argumente startet Tkinter. Mit Argumenten prüft die CLI die Eingabepfade und ruft `build_report` auf. Das Webformular sendet Multipart-Daten an `POST /compare`. Flask prüft Anzahl, Erweiterung und Marker, legt pro Anfrage ein temporäres Verzeichnis an und ruft `build_report_html` auf. Das Webportal nimmt die Parameter-CSV separat entgegen.
2. **HTML lesen und in Tabellen umsetzen.** [core.py](../tablediff/core.py) liest Eingaben unter konfigurierten Grenzen und probiert UTF-8 mit BOM-Unterstützung, UTF-16, CP1252 und Latin-1. Der Standardbibliotheksparser extrahiert Text aus Tabellen. Enthält der normalisierte Text einer Tabelle den Suchbegriff, gilt er als Tabellenname. Die unmittelbar folgende Tabelle liefert Wertebezeichnungen aus der zweiten und Werte aus der dritten Spalte. Leere Bezeichnungen und die Kopfbezeichnung `Field` werden ausgelassen. Die Normalisierung fasst Leerraum zusammen. Wiederholte Tabellennamen oder Wertebezeichnungen innerhalb derselben Datei werden durch den später gelesenen Eintrag ersetzt.
3. **Vergleich ausrichten.** [report.py](../tablediff/report.py) bildet geordnete Vereinigungen der Tabellennamen und Werteschlüssel. Jede Zeile enthält einen Wert pro Quelle. `None` bedeutet fehlend. Eine leere Zeichenfolge bedeutet vorhandener leerer Wert. Der Status ist `missing`, sobald ein Eintrag fehlt, `same` bei vollständiger Übereinstimmung und sonst `different`. **Diff** umfasst `missing` und `different`. Die Farbklasse einer einzelnen Zelle kann zusätzlich den eindeutigen Mehrheitswert markieren.
4. **Parameter prüfen.** Die Datei verwendet UTF-8 mit optionaler BOM und zwei kommagetrennte Spalten ohne Kopfzeile. Der Schlüssel ist `Tabellenname/Wertebezeichnung`. Die Zuordnung vergleicht den vollständigen zusammengesetzten Schlüssel mit der CSV. Der Sollwert bleibt unverändert und wird exakt mit den normalisierten HTML-Werten verglichen. Grün setzt Gleichheit in allen Quellen voraus. Rot bezeichnet Abweichungen und fehlende Werte. Doppelte CSV-Schlüssel und fehlerhafte Datensätze führen zu einer Fehlermeldung. Schlüssel ohne Treffer werden im Report aufgeführt.
5. **Report ausgeben.** Python erzeugt HTML und bettet [CSS und JavaScript](../tablediff/assets.py) direkt ein. Externe Eingabewerte werden für ihren HTML-Kontext maskiert. `ReportParts` begrenzt die Zeichenanzahl des erzeugten Dokuments. Lokal entsteht zunächst eine temporäre Datei im Zielverzeichnis, die anschließend atomar an den Zielpfad verschoben wird. Der Webpfad liefert den Report in der Antwort und räumt das temporäre Uploadverzeichnis bei regulärem Verlassen des Verarbeitungskontexts auf.
6. **Report bedienen.** JavaScript filtert anhand der erzeugten Zeilenattribute. Vergleichsstatus werden innerhalb ihrer Gruppe per Oder verknüpft. Parameterfilter und Prüfstatus schränken die Ergebnismenge zusätzlich ein. Der PDF-Export nutzt die Browser-Druckfunktion. Der CSV-Export erzeugt eine semikolongetrennte Datei, deren Inhalt dem gewählten Exportfilter folgt. Die Reportdatei benötigt für diese Aktionen keine Anwendungs-API.

## Vergleichs-ID und Prüfvermerke

- Die Vergleichs-ID ist ein SHA-256-Hash über die deterministisch serialisierten, geparsten Tabellen in Eingabereihenfolge. Dateinamen und Parameter-CSV gehen nicht in diese ID ein. Die Zeilen-ID entsteht aus Tabellenname und Wertebezeichnung. Eine Änderung der Dateireihenfolge oder der geparsten Werte kann frühere Prüfvermerke inkompatibel machen.
- Eine exportierte JSON-Datei enthält `version`, `comparisonId` und `notes`. Eine Notiz umfasst `id`, `comment` und `checked`. Der Browser prüft Dateigröße, Formatversion, Vergleichs-ID, gültige und eindeutige Zeilen-IDs, Kommentarlänge und booleschen Prüfstatus. Der Import ersetzt den aktuellen Bearbeitungsstand.
- Bei der lokalen Erstellung prüft Python eine gleichnamige JSON-Datei neben dem Report auf Format und Vergleichs-ID. Gegebenenfalls nennt der Report die Datei beim Import. Die Auswahl erfolgt im Dateidialog, und der Browser prüft die einzelnen Vermerke beim Laden.
- Änderungen an Kommentaren und Häkchen liegen zunächst im DOM. JavaScript überwacht Abweichungen vom zuletzt importierten oder exportierten Stand. Der Downloadstart setzt diesen Referenzstand. Ob die Datei anschließend erfolgreich am gewünschten Ziel gespeichert wurde, kann der Report nicht feststellen.

## Betriebsmodi und Schnittstellen

| Modus | Einstieg | Eingaben und Ausgaben |
| --- | --- | --- |
| Desktop | `python tablediffgenerator.py` oder unter Windows die EXE ohne Argumente | Tkinter-Dateiauswahl, lokale Ausgabe, optionales Öffnen im Browser |
| CLI | `python tablediffgenerator.py testdata/tablediff_ui5_a.html testdata/tablediff_ui5_b.html --parameters testdata/parameters.csv -o vergleich.html` | Dateipfade und Argumente, HTML-Ausgabe und Status über die Konsole |
| Web | Gunicorn mit Flask `web_app:app` | `GET /` liefert das Formular, `POST /compare` liefert den Report, `GET /healthz` liefert Status und Version |
| Container | Docker Compose oder Kubernetes mit Helm | Konfiguriert Image, Port, temporären Speicher, Ressourcen und optionalen Zugangsschutz |

Die Anwendung nutzt im Dateivergleich keine Datenbank. Im Webbetrieb entstehen temporäre Uploadkopien. HTML, PDF, CSV und Prüfvermerk-JSON können im Browser, in Downloadverzeichnissen, auf Dateifreigaben und in Sicherungen fortbestehen.

## Quellcodeverzeichnis

Die Links öffnen die gepflegten Dateien im Projekt. Wer ein Desktop-Release verwendet, entpackt `source.tar.gz` und öffnet dieses Kapitel aus dem entpackten Projektordner.

### Laufzeit

| Datei | Aufgabe und wichtigste Verbindungen |
| --- | --- |
| [tablediffgenerator.py](../tablediffgenerator.py) | Startet `tablediff.cli.main` und exportiert die Report-API. |
| [compare_codeplug_html.py](../compare_codeplug_html.py) | Weiterleitung für ältere Aufrufe und Importe. |
| [tablediff/__init__.py](../tablediff/__init__.py) | Stellt Metadaten und Report-API für Nutzer des Pakets bereit. |
| [tablediff/metadata.py](../tablediff/metadata.py) | Name, Version und Standard-Suchbegriff. |
| [tablediff/cli.py](../tablediff/cli.py) | Argumente, Dateiprüfung, Start der GUI oder Aufruf von `build_report`. |
| [tablediff/gui.py](../tablediff/gui.py) | Tkinter-Oberfläche, Dateiauswahl, Aufruf der Report-API und Browseröffnung. |
| [tablediff/core.py](../tablediff/core.py) | Parser, Datenmodelle, Limits, Schlüsselvereinigung und Vergleichsregeln. |
| [tablediff/report.py](../tablediff/report.py) | Report-Orchestrierung, Parameter-CSV, Prüfvermerk-Zuordnung, Rendering und lokale Ausgabe. |
| [tablediff/assets.py](../tablediff/assets.py) | Eingebettetes CSS und JavaScript für Filter, Prüfvermerke und Exporte. |
| [tablediff/web_limits.py](../tablediff/web_limits.py) | Web-Standardgrenzen für den HTML-Parser. |
| [Docker/web_app.py](../Docker/web_app.py) | Flask-Routen, Uploadverarbeitung, Basic-Auth, Fehlerantworten und HTTP-Header. Bindet den Hash des Report-Skripts in die CSP ein. |

### Build, Auslieferung und Betrieb

| Datei oder Verzeichnis | Aufgabe |
| --- | --- |
| [requirements.txt](../requirements.txt), [requirements-build.txt](../requirements-build.txt), [tablediffgenerator.spec](../tablediffgenerator.spec) | Laufzeit- und Buildabhängigkeiten sowie PyInstaller-Konfiguration. |
| [build-pyinstaller.sh](../build-pyinstaller.sh), [build-windows.bat](../build-windows.bat), [release_tools/](../release_tools/) | Desktop-Paketierung, Windows-Runtime-Prüfung und Lizenzhinweise. |
| [Dockerfile](../Docker/Dockerfile), [Dockerfile.dockerignore](../Docker/Dockerfile.dockerignore), [requirements-web.txt](../Docker/requirements-web.txt) | Container-Build, Build-Kontext und direkte Web-Abhängigkeiten. |
| [docker-compose.yaml](../Docker/docker-compose.yaml), [docker-compose.ghcr.yaml](../Docker/docker-compose.ghcr.yaml) | Lokaler Build oder Start eines veröffentlichten Container-Images. |
| [Helm-Chart](../Kubernetes/helm/tablediffgenerator/) | Kubernetes-Deployment, Service, optionaler Ingress, Sicherheitskontext, Ressourcen und Werte für GHCR. |
| [Desktop-Release-Workflow](../.github/workflows/build-release-assets.yml), [Container-Workflow](../.github/workflows/publish-container-package.yml) | Automatisierte Builds und Veröffentlichung. |
| [LICENSE](../LICENSE) | Lizenztext des Projekts. |

### Tests und Beispieldaten

- [test_report.py](../tests/test_report.py) prüft unter anderem die Report-Ausgabe, die 72-MiB-Eingabegrenze und das Reportlimit, Parameterprüfung, Prüfvermerk-Zuordnung und den Skripthash für die Web-CSP.
- [test_web_app.py](../tests/test_web_app.py) prüft das Webformular und per Flask-Testclient den gemeinsamen Upload von vier 72 MiB großen HTML-Dateien mit optionaler Parameter-CSV.
- [Testdaten](../testdata/) enthalten zwei HTML-Dateien und die Parameter-CSV. Die vollständige Testsuite lässt sich im Projektstamm mit `python -m unittest discover -s tests` ausführen, wenn die Web-Abhängigkeiten installiert sind.
