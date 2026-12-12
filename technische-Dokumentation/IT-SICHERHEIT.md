# IT-Sicherheit und Wartbarkeit

TableDiffGenerator · Version 1.0.4 · 12. Dezember 2026

**Sicherheitskonzept und vorläufige Risikobewertung** für Windows, Docker und Kubernetes. Entscheidungsgrundlage für Fachverantwortung, Entwicklung, IT-Betrieb und Informationssicherheit.

## 1. Entscheidung über den Einsatz

**Windows** — Für den lokalen Vergleich genügen die EXE, die Eingabedateien und ein beschreibbarer Ausgabeordner. Die Anwendung verarbeitet die Daten auf dem Arbeitsplatz. Bei vertraulichen Vergleichen vorab prüfen, ob der gewählte Ordner synchronisiert oder im Netz freigegeben wird. Die lokal gebaute EXE ist unsigniert.

**Webportal** — Für den Betrieb im Firmennetz muss der Betreiber den tatsächlichen Zugangsweg, die Verschlüsselung, die Ressourcenreserven und den Umgang mit temporären Daten nachweisen. Die ausgelieferten Konfigurationen erlauben einen Betrieb ohne Anmeldung.

### Was diese Bewertung abdeckt

Die Bewertung beschreibt die Version 1.0.4 und ihre mitgelieferten Einstellungen. Für die lokale Prüfung wurden eine EXE mit lokal bereitgestellten Paketen gebaut, die Reporttests ausgeführt und die Ergebnisse der Beispieldateien verglichen. Jeder Betreiber prüft für den eigenen Einsatz die verteilte Datei, die Zugriffsrechte und bei Webbetrieb die Netzwerkwege.

| Entscheidung | Verantwortliche Stelle | Benötigter Nachweis |
| --- | --- | --- |
| Welche Daten dürfen verarbeitet werden? | Fachbereich | Datenklassen, zugelassene Quellen, Aufbewahrung und Löschung |
| Wer darf eine Version verteilen? | Anwendungsverantwortung | Rollen, Vertretung, Freigabe und Rücknahmeweg |
| Wie lange darf Wartung ausfallen? | Fachbereich und IT | Wiederanlaufziel, tolerierbarer Datenverlust und erfolgreiche Übung |
| Wer trägt welches Restrisiko? | Risikoverantwortung | Begründung, Frist, Wiedervorlage und Entscheidung |

### Prioritäten

Hohe Priorität kennzeichnet mögliche Fehlfreigaben, Verlust der Wartungsfähigkeit oder unbefugten Zugriff auf sensible Daten. Mittlere Priorität kennzeichnet Fälle, deren Auswirkung stark vom Betriebsprofil abhängt. Der Betreiber bewertet Eintrittshäufigkeit, Schadenshöhe und Restrisiko anhand seines konkreten Einsatzes.

## 2. Schutzbedarf und Datenwege

### Vom Export bis zum Prüfvermerk

Am Arbeitsplatz liest das Programm eine bis vier HTML-Dateien und optional eine Sollwert-CSV. Lokal schreibt es einen interaktiven HTML-Bericht. Im Webbetrieb durchlaufen die Eingaben zusätzlich Browser, Netz, gegebenenfalls Proxy oder Ingress, Flask und temporären Speicher. Die Antwort enthält den Bericht. Der Browser erzeugt PDF, CSV und die separate Prüfvermerk-JSON.

| Schutzobjekt | Möglicher Schaden | Vorgeschlagene Maßnahme |
| --- | --- | --- |
| Codeplug-HTML und Sollwerte | Offenlegung interner Kennungen oder Vergleich gegen falsche Vorgaben | Quellen autorisieren, Sollstand versionieren, Zugriff beschränken |
| HTML, PDF, CSV und JSON | Offenlegung, falsche Freigabe oder Verlust von Kommentaren | Schutzklasse der Eingaben übernehmen, zusammengehörige Dateien dokumentieren |
| Quellcode, Build und EXE | Verfälschte Ergebnisse auf allen Arbeitsplätzen | Reviews, kontrollierte Verteilung und Zuordnung zum Quellstand |
| Konten und Signierzugang | Ausfall der Wartung oder unbefugte Veröffentlichung | Persönliche Konten, Mehrfaktorauthentisierung, geregelte Wiederherstellung |
| Uploads, Logs und Sicherungen | Einsicht in Betriebsdaten oder fortbestehende Kopien | Minimierung, Zugriffskontrolle, Löschfristen und Wiederherstellungstest |

### Vorgaben für die Datenhaltung

Die Vertraulichkeit hängt von den tatsächlich exportierten Feldern ab. Bei betrieblichen Konfigurationsfreigaben hat die Integrität der Daten und Entscheidungen hohe Priorität. Für die Verfügbarkeit sind Ausweichverfahren, tolerierbare Unterbrechung und die Zeit bis zur Bereitstellung eines korrigierten Programms getrennt festzulegen.

Das Programm verwendet für Vergleiche keine Datenbank. Kopien können in Downloadordnern, auf Freigaben, in Druckwarteschlangen und Sicherungen verbleiben. Der Betrieb legt für jede Ablage Berechtigungen, Verschlüsselung, Aufbewahrung und Löschverfahren fest. Für Support und Tests synthetische oder freigegebene anonymisierte Daten verwenden.

## 3. Integrität der Vergleichsergebnisse

### Vorhandene Schutzmaßnahmen

Der Parser liest Tabellen als Text. Die Ausgabe maskiert externe Werte für HTML. Eingabegröße, Tabellenstruktur und Berichtslänge sind begrenzt. Die lokale Ausgabe schützt Eingabepfade und ersetzt den bisherigen Report erst nach dem Schreiben einer temporären Datei. Im Report erscheinen die Dateinamen ohne vollständigen Pfad.

Der Browser prüft beim Import Größe, Version, Vergleichs-ID, eindeutige Zeilen-IDs, Kommentarlänge und Prüfstatus. Die Vergleichs-ID wird aus den geparsten Daten in Eingabereihenfolge gebildet. Dateinamen und Sollwert-CSV gehen dabei nicht ein.

| Risiko | Bewertung | Prüfung und Behandlung |
| --- | --- | --- |
| Prüfvermerk bei anderem Sollstand | Hoch bei Freigaben | Dieselben HTML-Dateien mit geänderter CSV prüfen. Frühere Häkchen fachlich neu bewerten. Freigabe an Hashes aller Eingaben, Bericht, Bearbeiter und Zeitpunkt binden. |
| Mehrdeutige Tabellen oder Schlüssel | Mittel | Spätere gleichnamige Einträge können frühere ersetzen. Duplikate, Leerraum, Schrägstriche, leere und fehlende Werte gegen erwartete Ergebnisse prüfen. Mehrdeutige Exporte zurückweisen. |
| Fremde Inhalte im lokalen Browser | Mittel | Herkunft prüfen, Browser aktuell halten und automatische Öffnung bei ungeklärter Herkunft abwählen. Die HTTP-Schutzheader des Webportals gelten nur für Webantworten. |
| CSV im Tabellenprogramm | Mittel | Der Export entschärft typische Formelpräfixe. Das Ergebnis im vorgesehenen Importmodus auf Textbehandlung prüfen. |

### Nachvollziehbare Freigabe

Die JSON-Datei dokumentiert den Bearbeitungsstand. Sie enthält keine bestätigte Identität oder Signatur. Den tatsächlich gespeicherten Export erneut öffnen und zuordnen. Bei verbindlichen Prüfungen die Freigabe mit Vier-Augen-Prüfung in der vorgesehenen Fachakte festhalten.

## 4. Bibliotheken und Lieferkette

### Windows und Build-Werkzeuge

Die Desktop-Anwendung nutzt die Python-Standardbibliothek. Die gebaute EXE enthält zusätzlich Interpreter, native Module und GUI-Laufzeit. Der Windows-Workflow sieht CPython 3.14.10 vor. Der lokale Testbuild nutzte CPython 3.13.16 x64. Die folgenden Befunde gelten jeweils für den angegebenen Stand.

| Komponente | Funktion und Befund | Sicherheitsbewertung und Pflege |
| --- | --- | --- |
| CPython, html.parser, csv, json | Verarbeitung externer Dateien und Reportdaten | Hohe Relevanz für Eingabeprüfung. Wartung verfolgt Python-Meldungen und baut nach relevanten Patches neu. |
| Tkinter und Tcl/Tk | GUI. Im Testpaket verlangen die Startskripte Tcl und Tk 8.6.15. | Ausfall kann trotz funktionierender CLI unbemerkt bleiben. GUI und Dateidialoge separat prüfen. |
| PyInstaller 6.22.3 | Erstellt das Paket und liefert den Bootloader. Direkte Version festgelegt. | Hohe Relevanz für alle verteilten EXE-Dateien. Indirekte Pakete und Hashes je Build sichern. |
| Native Bibliotheken | Testpaket enthält libcrypto-3.dll, libffi-8.dll und zlib1.dll sowie Erweiterungen für Kompression und Hashes. | Binärversion und Herkunft je Paket bestimmen. Sicherheitsmeldungen gegen enthaltenen Code und Nutzung prüfen. |
| Visual C++ und Browser | Vom Zielsystem bereitgestellte Laufzeit und Anzeige des Reports | Client-Betrieb pflegt Systemkomponenten und testet den freigegebenen Browser. |

### Umfang des Befunds

Das lokale EXE-Archiv wurde auf enthaltene Dateinamen und Tcl/Tk-Startskripte geprüft. Das Skript release_tools/windows_runtime.py kontrolliert beim Build die Dateinamen ausgeschlossener System-DLLs. Für die Wartung zusätzlich die Python-Version, die Ausgabe von pip freeze --all aus der Build-Umgebung und die Prüfsumme der fertigen EXE ablegen. Damit kann die Vertretung den Build einer konkreten Installation zuordnen.

## 5. Komponenten je Release nachweisen

### Webportal und Plattform

| Komponente | Stand im Projekt | Bewertung und Zuständigkeit |
| --- | --- | --- |
| Flask 3.1.3 und Werkzeug | Flask ist direkt festgelegt. Werkzeug wird über Abhängigkeiten installiert und direkt importiert. | Hohe Relevanz für HTTP-Anfragen und Uploads. Webteam prüft die effektiv installierten Versionen und Fehlerpfade. |
| Gunicorn 23.0.0 | HTTP-Server mit Thread-Workern | Plattformteam prüft Sicherheitsmeldungen, Verbindungsgrenzen, Abbrüche und Zeitüberschreitungen. |
| Python-Container | Basis python:3.13-slim mit beweglichem Tag | Plattformteam sichert Basis- und Ergebnis-Digest, OS-Paketliste und Scanbericht. |
| Build-Umgebung | Actions über Commit-IDs, Windows-Runner mit gleitendem Image | Release-Verantwortliche erfassen Runner-Stand und Pakete. Manuelle Image-Tags als Daten übergeben und vor Verwendung validieren. |

### Komponentenliste und Sicherheitsprüfung

Für jede Freigabe ein Softwareinventar (SBOM) an den SHA-256-Wert der EXE oder den Image-Digest binden. Es umfasst direkte und indirekte Pakete, native Bibliotheken und eingebettete Komponenten. Build-Werkzeuge und vom Zielsystem gestellte Voraussetzungen getrennt kennzeichnen.

Pro Eintrag Name, Version, Herkunft, Prüfsumme, Einsatzort und zuständige Rolle festhalten. Bei einem Python-Update anhand des neu erzeugten Pakets prüfen, welche nativen Bibliotheken hinzugekommen oder entfallen sind.

Die Release-Paketierung erstellt third-party/CONTENTS.txt mit nativen Dateinamen und Quellen. Vollständige Hash-Bindung transitiver Pakete und automatisierte Schwachstellenprüfungen sind offen. Python-Pakete, native Bestandteile und Images getrennt prüfen. Fund, betroffene Version, Nutzbarkeit im konkreten Pfad, Entscheidung und Termin protokollieren. Der vorliegende Stand enthält keinen aktuellen CVE-Abgleich.

## 6. Webportal und Infrastruktur

### Vorhandene Maßnahmen

Flask begrenzt Anfragen und Parseraufwand. Die Webantworten verwenden eine Content Security Policy mit Hash für das Report-Skript, Frame-Schutz, nosniff und no-store. Inline-CSS ist zugelassen. Das Container-Image läuft mit einem eingeschränkten Benutzer. Compose und Helm beschränken Rechte und verwenden ein schreibgeschütztes Root-Dateisystem mit beschreibbarem temporärem Bereich.

| Risiko | Priorität | Maßnahmen und Nachweise |
| --- | --- | --- |
| Direkter Zugriff oder unverschlüsselte Übertragung | Hoch | Compose veröffentlicht 8080. Helm startet mit ClusterIP. TLS und individuelle Anmeldung am vorgesehenen Zugang einrichten, direkten Backend-Zugriff sperren und erlaubte sowie gesperrte Netzpfade testen. |
| Erschöpfung von RAM, Worker oder temporärem Speicher | Hoch | Kein globales Rate-Limit in der App. Proxy-Limits, Parallelität und Ressourcen abstimmen. Lasttests mit großen und abgebrochenen Uploads protokollieren. |
| Geteilte Zugangsdaten und Protokolle | Mittel | Basic Auth ist optional. Bei individuellen Nachweispflichten zentrales IAM verwenden. Zugriff auf Logs und den anonym erreichbaren Healthcheck begrenzen. |
| Fremde Uploads und Dateireste | Mittel | Der Anwendung fehlt ein Malware-Scan. Bei entsprechendem Schutzbedarf vorgeschaltete Dateiprüfung vorsehen. Nach Fehlern und Neustarts die Bereinigung kontrollieren. |

### Lastgrenzen belegen

Die Vorgaben erlauben vier HTML-Dateien und eine CSV mit je 72 MiB sowie 363 MiB je Anfrage einschließlich Multipart-Daten. HTML-Uploads können vor der Einzelgrößenprüfung temporär gespeichert werden. Das Chart begrenzt den Pod auf 512 MiB RAM und das temporäre Volume auf 768 MiB. Zusätzliche Kopien und parallele Requests können die Reserven aufbrauchen.

Mit der vorgesehenen Spitzenlast Antwortzeit, Fehlercodes, RAM und temporären Speicher messen. Auch kontrollierte Ablehnung, Wiederanlauf und die Erreichbarkeit von /healthz nach Abbruch belegen.

## 7. Wartung ohne Hauptentwickler

**Abnahmekriterium** — Eine eingewiesene Vertretung kann mit eigenen Zugängen einen bekannten Stand wiederherstellen, einen Fehler beheben, eine Windows-EXE bauen und den geregelten Freigabeweg vollständig durchlaufen. Der Hauptentwickler steht während der Übung für Rückfragen und Freigaben nicht zur Verfügung.

| Ausfallrisiko | Zuständigkeit | Vorsorge und Nachweis |
| --- | --- | --- |
| Einziges administratives Konto | Berechtigungsverwaltung | Institutionelles Eigentum, zwei berechtigte Administrierende, persönliche Konten mit MFA und erprobte Wiederherstellung |
| Wissen über Vergleichsregeln fehlt | Entwicklung und Fachprüfung | Vertretung benennen, Soll-Ergebnisse und Sonderfälle pflegen, Änderungen gemeinsam prüfen |
| Rechner oder Git-Dienst fällt aus | IT-Betrieb | Unabhängige Sicherung von Historie, Tags, Quellarchiven, Python-Installer, Wheels, Anleitungen, Protokollen und Releases. Wiederherstellung praktisch testen. |
| Freigabe oder Signatur hängt an einer Person | Anwendungsverantwortung | Vertretungsrechte, zweites Review und institutionellen Signierdienst erproben. Schlüssel und Wiederherstellungscodes geschützt verwalten. |

### Ablauf der Übernahmeübung

1. Ausfall erklären, Rollen aktivieren und mit der Vertretung den Zugriff auf Sicherung und Verteilkanal prüfen. Bei dauerhaftem Ausscheiden entfallene Rechte entziehen.
2. Auf einem frischen Windows-Rechner das Quellarchiv und die lokalen Build-Pakete wiederherstellen. Mit build-windows.bat die EXE bauen und die Reporttests ausführen. Die Befehle stehen in BUILD-WINDOWS.md.
3. Beide HTML-Beispiele mit parameters.csv vergleichen. Für Parameter 01-001 muss zweimal 8286 erscheinen. Bei Parameter 01-002 muss Datei B abweichen. Eine kleine Korrektur testen, durch eine zweite Person prüfen lassen und die Rücknahme der Testversion erproben.
4. Zugriffszeiten, Hindernisse, Prüfergebnisse und Dauer dokumentieren. Jede Lücke erhält eine zuständige Person und Frist. Die betroffenen Schritte wiederholen.

Als Planungswerte gelten ein Arbeitstag bis zum Referenzbuild und zwei bis zum geprüften Korrekturstand. Zielzeiten und maximalen Datenverlust vereinbaren. Jährlich sowie nach wesentlichen Personal-, Build- oder Signaturänderungen erneut üben.

## 8. Freigabe und Störungsfall

### Freigabeprotokoll je Version

| Prüfschritt | Abnahme und Ablage |
| --- | --- |
| Herkunft | Version, Quellarchiv, Build-Protokoll, Komponentenliste und Prüfsumme der EXE gemeinsam ablegen. Die Zuordnung an einem installierten Exemplar prüfen. |
| Funktion und Integrität | Fachprüfung vergleicht erwartete Ergebnisse für fehlende, abweichende und leere Werte, CSV, Filter und JSON. Fehlerhafte Eingaben müssen einen vorhandenen Report erhalten. |
| Windows-Paket | Client-Betrieb testet GUI und CLI als Standardbenutzer auf sauberen Zielsystemen, einschließlich PDF und CSV. Finale EXE mit institutioneller Authenticode-Signatur und Zeitstempel versehen, Herausgeber prüfen und anschließend das verpackte ZIP hashen. |
| Webbetrieb | Plattformbetrieb dokumentiert Digest, Schwachstellenprüfung, Zugriffstests, Lastgrenzen und Rücknahme auf die bekannte Vorversion. |
| Entscheidung | Verantwortliche halten Prüfer, Datum, Ausnahmen, Restrisiko, Frist, freigegebene Zielgruppe und Verteilweg fest. |

### Störung oder Sicherheitsmeldung

Meldungen im gemeinsamen Ticketsystem erfassen. Bei vermuteter Manipulation die Verteilung stoppen, betroffene Artefakte und Protokolle geschützt sichern und die Versionsliste abgleichen. Informationssicherheit und Fachverantwortung bewerten auch bereits verwendete Berichte. Betroffene Nutzer über den vorgesehenen Kanal informieren. Nur auf eine für den Vorfall geprüfte Version zurückgehen.

Korrekturen anhand der Komponentenliste planen, testen und freigeben. Verteilung und Austausch nachverfolgen. Die Organisation legt Reaktions- und Patchfristen sowie Eskalation vor Inbetriebnahme fest.

### Einordnung ins Informationssicherheitsmanagement

Geltungsbereich, Schutzbedarf und Risiken mit dem Betreiber abstimmen. Für Entwicklung, Änderungen, Tests und Freigaben bieten CON.8, OPS.1.1.3 und OPS.1.1.6 der BSI-Edition 2023 Orientierung. Für Webportal und Plattform zusätzlich APP.3.1, SYS.1.6 und APP.4.4 einbeziehen. Methodik und Edition im ISMS festlegen.

[BSI IT-Grundschutz-Kompendium](https://www.bsi.bund.de/SharedDocs/Downloads/DE/BSI/Grundschutz/IT-GS-Kompendium/IT_Grundschutz_Kompendium_Edition2023.pdf?__blob=publicationFile&v=4) · [NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final) · [Microsoft Signaturprüfung](https://learn.microsoft.com/en-us/windows/win32/seccrypto/using-signtool-to-verify-a-file-signature)
