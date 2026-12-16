# Programmprinzip und Architektur

## Vom Benutzerbericht zum Vergleich

Anhand der mitgelieferten Beispieldateien lässt sich nachvollziehen, wie die Anwendung aus zwei Benutzerberichten und einer Sollwertdatei einen Vergleich erstellt. Führen Sie dazu den folgenden Befehl in PowerShell im Projektordner aus und öffnen Sie anschließend `vergleich.html` im Browser.

```powershell
python tablediffgenerator.py testdata/tablediff_ui5_a.html testdata/tablediff_ui5_b.html --parameters testdata/parameters.csv -o vergleich.html
```

### Warum erscheint eine Zeile als Abweichung?

1. Die Funktion `main` in [cli.py](../tablediff/cli.py) liest die Pfade der beiden HTML-Dateien, der CSV-Datei und des Ausgabeziels aus den Kommandozeilenargumenten. Wenn Sie die Anwendung ohne Argumente starten, öffnet `run_gui` in [gui.py](../tablediff/gui.py) die grafische Oberfläche. Dort löst die Schaltfläche für den Vergleich den Aufruf von `TableDiffGui._run_compare` aus. Beide Wege führen zu `build_report`.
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
| Der Bericht lässt sich nicht speichern. | `build_report` in `report.py` prüft die Pfade und schreibt die Datei im Zielverzeichnis. Die grafische Oberfläche legt fehlende Zielordner an. Wenn Sie die Kommandozeile verwenden, legen Sie den Ordner vorab an. |
| Ein Prüfvermerk lässt sich nicht laden. | Prüfen Sie die Reihenfolge der Quellen sowie die Vergleichs- und Zeilen-IDs. Maßgeblich sind `review_id` in `report.py` und `setupReviewNotes` in `assets.py`. |
| Der Vergleich schlägt nur im Webportal fehl. | Prüfen Sie die Funktion `compare` in [web_app.py](../Docker/web_app.py) und die [Uploadgrenzen](INSTALLATION.md). |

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

1. **Eingaben entgegennehmen.** [Die Startdatei](../tablediffgenerator.py) ruft `cli.main` auf. Ohne Argumente öffnet sich die grafische Oberfläche. Bei einem Vergleich über die Kommandozeile prüft die Anwendung zunächst die Eingabepfade und ruft anschließend `build_report` auf. Das Webformular übermittelt die Dateien als Multipart-Daten an `POST /compare`. Die optionale CSV-Datei erhält ein eigenes Formularfeld. Flask prüft die Anzahl der Dateien, ihre Erweiterungen und die Tabellenkennung, legt für jede Anfrage ein temporäres Verzeichnis an und ruft `build_report_html` auf.
2. **HTML lesen und in Tabellen umsetzen.** [core.py](../tablediff/core.py) liest Eingaben unter konfigurierten Grenzen und probiert UTF-8 mit BOM-Unterstützung, UTF-16, CP1252 und Latin-1. Der Standardbibliotheksparser extrahiert Text aus Tabellen. Enthält der normalisierte Text einer Tabelle den Suchbegriff, gilt er als Tabellenname. Die unmittelbar folgende Tabelle liefert Wertebezeichnungen aus der zweiten und Werte aus der dritten Spalte. Leere Bezeichnungen und die Kopfbezeichnung `Field` werden ausgelassen. Die Normalisierung fasst Leerraum zusammen. Gleichnamige Tabellen werden in Lesereihenfolge zusammengeführt. Pro Datei und Tabellenname erhält jedes Feld eine fortlaufende Vorkommensnummer. Der Vergleich ordnet einander jeweils gleiche Feldnamen mit gleicher Nummer zu.
3. **Werte einander zuordnen.** [report.py](../tablediff/report.py) führt die Tabellennamen und Feldbezeichnungen aller Quellen in der Reihenfolge ihres ersten Auftretens zusammen. Jede Zeile enthält einen Wert je Quelle. `None` kennzeichnet ein fehlendes Feld, eine leere Zeichenfolge ein vorhandenes Feld ohne Inhalt. Fehlt mindestens ein Eintrag, erhält die Zeile den Status `missing`. Stimmen alle Werte überein, lautet der Status `same`, andernfalls `different`. Der Filter **Diff** umfasst `missing` und `different`. Kommt ein Wert häufiger vor als jeder andere, kann die Anwendung ihn innerhalb der Zeile farblich hervorheben.
4. **Parameter prüfen.** Die UTF-8-Datei mit optionaler BOM enthält Tabellenname, Feldbezeichnung und Sollwert ohne Kopfzeile. Die erste Datenzeile bestimmt Trennzeichen (Komma, Semikolon oder Tabulator) und Spaltenzahl. Bei drei Spalten entfernt der Import äußere Leerzeichen der ersten beiden Felder und bildet den Schlüssel `Tabellenname/Feldbezeichnung`. Ältere zweispaltige Dateien enthalten diesen Schlüssel direkt. Der Vergleich sucht zuerst mit vollständigem Tabellennamen und danach ohne vorangestellte Tabellenkennung. Der Sollwert bleibt unverändert und wird exakt mit den normalisierten HTML-Werten verglichen. Grün setzt Gleichheit in allen Quellen voraus. Rot bezeichnet Abweichungen und fehlende Werte. Für jeden Schlüssel fasst der Import durchgehend gleiche Sollwerte zu einer Vorgabe für alle Vorkommen zusammen. Bei verschiedenen Sollwerten bleibt die vollständige Folge einschließlich Wiederholungen erhalten. Überzählige Vorgaben erscheinen am Reportende, zusätzliche HTML-Vorkommen ohne zugehörigen Sollwert bleiben ungeprüft.
5. **Bericht ausgeben.** Python erzeugt das HTML-Dokument und bettet [CSS und JavaScript](../tablediff/assets.py) direkt ein. Die Anwendung maskiert externe Werte für den jeweiligen HTML-Kontext. `ReportParts` begrenzt die Länge des Dokuments. Bei der lokalen Ausgabe schreibt das Programm den Bericht zunächst in eine temporäre Datei im Zielordner. Erst nach erfolgreichem Schreiben ersetzt es die Zieldatei in einem einzigen Dateisystemvorgang. Im Webbetrieb liefert Flask den fertigen Bericht als Antwort aus. Beim regulären Abschluss der Verarbeitung wird das temporäre Uploadverzeichnis entfernt.
6. **Bericht bedienen.** Das eingebettete JavaScript verknüpft die aktiven Vergleichsstatus je Tabelle mit ODER. Ist **Diff** aktiv, wird **Parameter** ebenfalls mit ODER verknüpft, sonst mit UND. Der Prüfstatus schränkt das Ergebnis anschließend ein. Der PDF-Export nutzt die Druckfunktion des Browsers. Beim CSV-Export erstellt der Browser anhand der gewählten Exportfilter eine Datei mit Semikolon als Trennzeichen. Diese Funktionen stehen auch offline zur Verfügung.

## Inhaltsverzeichnis und Tabellenfilter

`render_toc` zerlegt Tabellenpfade am Zeichen `\` und fasst gemeinsame Pfadabschnitte in einem Baum aus `TocNode`-Objekten zusammen. Jeder Tabellenlink verweist über `data-jump` auf die eindeutige ID des Tabellenblocks. Hat ein Knoten sowohl eine eigene Tabelle als auch Untereinträge, erhält die Tabelle einen eigenen Link im Zweig.

`filterToc` durchsucht den vollständigen Pfad aus dem Tabellenkopf. Die Funktion blendet Zweige ohne sichtbare Treffer aus und öffnet bei einer Suche die Zweige mit Treffern. Beim Leeren des Suchfelds stellt sie den zuvor gespeicherten Aufklappzustand wieder her.

`applyStatusesToTable` ermittelt die passenden Wertezeilen unabhängig davon, ob die Tabelle aufgeklappt ist. Bei aktivierter Option **Tabellen ohne sichtbare Wertezeilen ausblenden** zählt die Hinweiszeile einer leeren Tabelle ohne Prüfvermerk nicht als Treffer. Ändert sich die Sichtbarkeit einer Tabelle, aktualisiert `refreshFilters` das Inhaltsverzeichnis und den Hinweis für eine leere Ergebnismenge.

Für den Export gelten eigene Statusfilter. Nur bei **Tabellenfilter zusätzlich übernehmen** berücksichtigen CSV und PDF auch die Sichtbarkeit der Zeilen. `preparePrint` sichert vor dem Druck die Anzeige der Tabellen und Zeilen sowie den Aufklappzustand. `restoreAfterPrint` stellt diese Ansicht wieder her.

## Vergleichs-ID und Prüfvermerke

- Die Vergleichs-ID ist ein SHA-256-Hash über die deterministisch serialisierten, geparsten Tabellen in Eingabereihenfolge. Dateinamen und Parameter-CSV gehen nicht in diese ID ein. Die Zeilen-ID entsteht aus Tabellenname und Wertebezeichnung, ab dem zweiten Vorkommen zusätzlich aus der Vorkommensnummer. Für Tabellen ohne Wiederholungen bleibt die bisherige Serialisierung erhalten. Eine Änderung der Dateireihenfolge oder der geparsten Werte kann frühere Prüfvermerke inkompatibel machen.
- Eine exportierte JSON-Datei enthält `version`, `comparisonId` und `notes`. Eine Notiz umfasst `id`, `comment` und `checked`. Der Browser prüft Dateigröße, Formatversion, Vergleichs-ID, gültige und eindeutige Zeilen-IDs, Kommentarlänge und booleschen Prüfstatus. Der Import ersetzt den aktuellen Bearbeitungsstand.
- Bei der lokalen Erstellung prüft Python eine gleichnamige JSON-Datei neben dem Report auf Format und Vergleichs-ID. Gegebenenfalls nennt der Report die Datei beim Import. Die Auswahl erfolgt im Dateidialog, und der Browser prüft die einzelnen Vermerke beim Laden.
- Der Browser hält Änderungen an Kommentaren und Prüfmarkierungen zunächst im geöffneten Bericht fest. JavaScript vergleicht den aktuellen Bearbeitungsstand mit dem letzten Import oder Export. Sobald der Download beginnt, gilt der exportierte Stand als neuer Bezugspunkt. Ob die Datei tatsächlich am gewünschten Ort gespeichert wurde, kann der Bericht nicht feststellen.

## Betriebsmodi und Schnittstellen

| Modus | Einstieg | Eingaben und Ausgaben |
| --- | --- | --- |
| Desktop | `python tablediffgenerator.py` oder unter Windows die EXE ohne Argumente | Tkinter-Dateiauswahl, lokale Ausgabe, optionales Öffnen im Browser |
| CLI | `python tablediffgenerator.py testdata/tablediff_ui5_a.html testdata/tablediff_ui5_b.html --parameters testdata/parameters.csv -o vergleich.html` | Dateipfade und Argumente, HTML-Ausgabe und Status über die Konsole |
| Web | Gunicorn mit Flask `web_app:app` | `GET /` liefert das Formular, `POST /compare` liefert den Report, `GET /healthz` liefert Status und Version |
| Container | Docker Compose oder Kubernetes mit Helm | Konfiguriert Image, Port, temporären Speicher, Ressourcen und optionalen Zugangsschutz |

Die Anwendung nutzt im Dateivergleich keine Datenbank. Im Webbetrieb entstehen temporäre Uploadkopien. HTML, PDF, CSV und Prüfvermerk-JSON können im Browser, in Downloadverzeichnissen, auf Dateifreigaben und in Sicherungen fortbestehen.

## Quellcodeverzeichnis

Die folgenden Links führen zu den jeweiligen Dateien im Projekt. Wenn Sie ein Desktop-Release verwenden, entpacken Sie zunächst `source.tar.gz` und öffnen Sie dieses Kapitel im entpackten Projektordner.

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
| [tablediff/report.py](../tablediff/report.py) | Führt die Vergleichsdaten zusammen, liest die Sollwerte ein, ordnet Prüfvermerke zu und erstellt den HTML-Bericht. |
| [tablediff/assets.py](../tablediff/assets.py) | Eingebettetes CSS und JavaScript für Baumnavigation, Pfadsuche, Tabellenfilter, Prüfvermerke und Exporte. |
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
