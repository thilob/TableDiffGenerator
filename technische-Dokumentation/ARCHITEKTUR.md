# Programmprinzip und Architektur

Der TableDiffGenerator erstellt einen interaktiven HTML-Report aus einer bis vier Codeplug-HTML-Dateien. Er vergleicht Feldwerte je Tabelle und kann sie zusätzlich gegen Sollwerte aus einer Parameter-CSV prüfen. Die Prüfvermerke zur manuellen Kontrolle werden im Browser bearbeitet und separat als JSON gespeichert. Desktop, CLI und Web erlauben standardmäßig 72 MiB je HTML-Datei und für die optionale Parameter-CSV. Das Weblimit für den gesamten Multipart-Request beträgt 363 MiB. Der Parser verarbeitet standardmäßig bis zu 25.560 Tabellen je HTML-Datei. Pro Tabelle gelten 150.000 Zeilen und 300.000 Zellen, pro Zelle 12.288 Zeichen. Das Programm verarbeitet Dateien und erzeugt Auswertungen. Es schreibt keine Konfiguration auf Funkgeräte.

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

1. **Eingabe entgegennehmen.** [Der Starter](quellstand/compare_codeplug_html.py) ruft `cli.main` auf. Ohne Argumente startet Tkinter. Mit Argumenten prüft die CLI die Eingabepfade und ruft `build_report` auf. Das Webformular sendet Multipart-Daten an `POST /compare`. Flask prüft Anzahl, Erweiterung und Marker, legt pro Anfrage ein temporäres Verzeichnis an und ruft `build_report_html` auf. Der Webport nimmt Parameter-CSV separat entgegen.
2. **HTML lesen und in Tabellen umsetzen.** [core.py](quellstand/tablediff/core.py) liest Eingaben unter konfigurierten Grenzen und probiert UTF-8 mit BOM-Unterstützung, UTF-16, CP1252 und Latin-1. Der Standardbibliotheksparser extrahiert Text aus Tabellen. Enthält der normalisierte Text einer Tabelle den Suchbegriff, gilt er als Tabellenname. Die unmittelbar folgende Tabelle liefert Wertebezeichnungen aus der zweiten und Werte aus der dritten Spalte. Leere Bezeichnungen und die Kopfbezeichnung `Field` werden ausgelassen. Die Normalisierung fasst Leerraum zusammen. Wiederholte Tabellennamen oder Wertebezeichnungen innerhalb derselben Datei werden durch den später gelesenen Eintrag ersetzt.
3. **Vergleich ausrichten.** [report.py](quellstand/tablediff/report.py) bildet geordnete Vereinigungen der Tabellennamen und Werteschlüssel. Jede Zeile enthält einen Wert pro Quelle. `None` bedeutet fehlend. Eine leere Zeichenfolge bedeutet vorhandener leerer Wert. Der Status ist `missing`, sobald ein Eintrag fehlt, `same` bei vollständiger Übereinstimmung und sonst `different`. **Diff** umfasst `missing` und `different`. Die Farbklasse einer einzelnen Zelle kann zusätzlich den eindeutigen Mehrheitswert markieren.
4. **Parameter prüfen.** Die Datei verwendet UTF-8 mit optionaler BOM und zwei kommagetrennte Spalten ohne Kopfzeile. Der Schlüssel ist `Tabellenname/Wertebezeichnung`. Die Zuordnung vergleicht den vollständigen zusammengesetzten Schlüssel mit der CSV. Der Sollwert bleibt unverändert und wird exakt mit den normalisierten HTML-Werten verglichen. Grün setzt Gleichheit in allen Quellen voraus. Rot bezeichnet Abweichungen und fehlende Werte. Doppelte CSV-Schlüssel und fehlerhafte Datensätze führen zu einer Fehlermeldung. Schlüssel ohne Treffer werden im Report aufgeführt.
5. **Report ausgeben.** Python erzeugt HTML und bettet [CSS und JavaScript](quellstand/tablediff/assets.py) direkt ein. Externe Eingabewerte werden für ihren HTML-Kontext maskiert. `ReportParts` begrenzt die Zeichenanzahl des erzeugten Dokuments. Lokal entsteht zunächst eine temporäre Datei im Zielverzeichnis, die anschließend atomar an den Zielpfad verschoben wird. Der Webpfad liefert den Report in der Antwort und räumt das temporäre Uploadverzeichnis bei regulärem Verlassen des Verarbeitungskontexts auf.
6. **Report bedienen.** JavaScript filtert anhand der erzeugten Zeilenattribute. Vergleichsstatus werden innerhalb ihrer Gruppe per Oder verknüpft. Parameterfilter und Prüfstatus schränken die Ergebnismenge zusätzlich ein. Der PDF-Export nutzt die Browser-Druckfunktion. Der CSV-Export erzeugt eine semikolongetrennte Datei, deren Inhalt dem gewählten Exportfilter folgt. Die Reportdatei benötigt für diese Aktionen keine Anwendungs-API.

## Vergleichs-ID und Prüfvermerke

- Die Vergleichs-ID ist ein SHA-256-Hash über die deterministisch serialisierten, geparsten Tabellen in Eingabereihenfolge. Dateinamen und Parameter-CSV gehen nicht in diese ID ein. Die Zeilen-ID entsteht aus Tabellenname und Wertebezeichnung. Eine Änderung der Dateireihenfolge oder der geparsten Werte kann frühere Prüfvermerke inkompatibel machen.
- Eine exportierte JSON-Datei enthält `version`, `comparisonId` und `notes`. Eine Notiz umfasst `id`, `comment` und `checked`. Der Browser prüft Dateigröße, Formatversion, Vergleichs-ID, gültige und eindeutige Zeilen-IDs, Kommentarlänge und booleschen Prüfstatus. Der Import ersetzt den aktuellen Bearbeitungsstand.
- Bei der lokalen Erstellung prüft Python eine gleichnamige JSON-Datei neben dem Report auf Format und Vergleichs-ID. Gegebenenfalls nennt der Report die Datei beim Import. Die Auswahl erfolgt im Dateidialog, und der Browser prüft die einzelnen Vermerke beim Laden.
- Änderungen an Kommentaren und Häkchen liegen zunächst im DOM. JavaScript überwacht Abweichungen vom zuletzt importierten oder exportierten Stand. Der Downloadstart setzt diesen Referenzstand. Ob die Datei anschließend erfolgreich am gewünschten Ziel gespeichert wurde, kann der Report nicht feststellen.

## Betriebsmodi und Schnittstellen

| Modus | Einstieg | Eingaben und Ausgaben |
| --- | --- | --- |
| Desktop | `python3 compare_codeplug_html.py` | Tkinter-Dateiauswahl, lokale Ausgabe, optionales Öffnen im Browser |
| CLI | `python3 compare_codeplug_html.py a.html b.html --parameters parameter.csv -o vergleich.html` | Dateipfade und Argumente, HTML-Ausgabe und Status über die Konsole |
| Web | Gunicorn mit Flask `web_app:app` | `GET /` liefert das Formular, `POST /compare` liefert den Report, `GET /healthz` liefert Status und Version |
| Container | Docker Compose oder Kubernetes mit Helm | Konfiguriert Image, Port, temporären Speicher, Ressourcen und optionalen Zugangsschutz |

Die Anwendung nutzt im Dateivergleich keine Datenbank. Im Webbetrieb entstehen temporäre Uploadkopien. HTML, PDF, CSV und Prüfvermerk-JSON können im Browser, in Downloadverzeichnissen, auf Dateifreigaben und in Sicherungen fortbestehen.
