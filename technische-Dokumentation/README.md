# Technische Dokumentation zum TableDiffGenerator

| Merkmal | Stand |
| --- | --- |
| Anwendungsversion | 1.0.3 |
| Dokumentationsstand | 4. Dezember 2026 |
| Dokumentierter Git-Commit | `0a316bd7c863e40d97aeab704ef84e1c4c125747` |
| Herkunft | Branch `Parameter-Prüfung` |
| Zielgruppe | Entwicklung, Betrieb und Informationssicherheitsbeauftragte |

- [Programmprinzip und funktionale Zusammenhänge](ARCHITEKTUR.md) beschreibt Eingaben, Datenfluss, Vergleichsregeln, Prüfvermerke und Schnittstellen.
- [Quellcodeverzeichnis](QUELLCODE.md) führt zu den vollständigen Quelldateien, Build- und Deploymentkonfigurationen sowie Tests des dokumentierten Stands.
- [Informationssicherheit im Firmennetz](INFORMATIONSSICHERHEIT.md) enthält Schutzobjekte, IT-Grundschutz-Bezug, Risikoszenarien, Freigabekriterien und erforderliche Betriebsnachweise.
- [Sicherheitsprüfung von Code und Abhängigkeiten](SICHERHEITSPRUEFUNG.md) dokumentiert priorisierte Befunde, Versionsabgleiche und Grenzen der Prüfung.
- [SHA-256-Prüfsummen](SHA256SUMS) ermöglichen den Abgleich der beigefügten Dateien. Aus diesem Ordner lässt sich unter Linux `sha256sum -c SHA256SUMS` ausführen.

Die Dateien unter `quellstand/` sind eine unveränderte Kopie aus dem genannten Commit. Für die Weiterentwicklung gelten die Originalpfade im Repository. Bei einer Aktualisierung der Dokumentation sind Quellstand, Prüfsummen, Versionsangaben und fachliche Aussagen gemeinsam abzugleichen.

## ODT-Ausgabe

Die [formatierte Gesamtausgabe für LibreOffice Writer](TableDiffGenerator-Technische-Dokumentation.odt) enthält die vier ursprünglichen Markdown-Kapitel mit Deckblatt, Kapitelverweisen, Tabellen, Seitenzahlen und einer Datenflussgrafik. Der ergänzende Sicherheitsprüfbericht ist separat als Markdown verfügbar. Die Quellcodedateien bleiben unter `quellstand/`. Für die relativen Verweise muss die ODT-Datei im selben Verzeichnis wie die Markdown-Übersicht und der Ordner `quellstand/` liegen.
