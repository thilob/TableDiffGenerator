# IT-Sicherheit und Wartbarkeit

TableDiffGenerator · Version 1.0.4 · 12. Dezember 2026

Das **Sicherheitskonzept mit vorläufiger Risikobewertung** unterstützt den Fachbereich, die Entwicklung, den IT-Betrieb und die Informationssicherheit bei der Entscheidung über den Einsatz unter Windows, mit Docker oder in Kubernetes.

## 1. Entscheidung über den Einsatz

**Windows** — Für den lokalen Vergleich benötigen Sie die EXE, die Eingabedateien und einen Ordner mit Schreibberechtigung. Die Anwendung verarbeitet die Daten auf Ihrem Rechner. Prüfen Sie bei vertraulichen Daten vorab, ob der Ausgabeordner mit anderen Geräten synchronisiert oder im Netzwerk freigegeben wird. Die lokal erstellte EXE ist unsigniert.

**Webportal** — Für den Einsatz im Firmennetz weist der Betreiber nach, wie der Zugriff geregelt ist, wie die Datenübertragung verschlüsselt wird und wie er temporäre Dateien schützt. Er prüft außerdem, ob ausreichend Ressourcen für die erwartete Auslastung bereitstehen. Die mitgelieferten Konfigurationen erlauben den Zugriff ohne Anmeldung.

### Umfang der Bewertung

Die Bewertung bezieht sich auf Version 1.0.4 mit den mitgelieferten Einstellungen. Die lokale Prüfung umfasste die Erstellung der EXE aus lokal verfügbaren Paketen, die automatisierten Berichtstests und den Vergleich der Beispieldateien. Für den jeweiligen Einsatz prüft der Betreiber die tatsächlich verteilte Datei, die Zugriffsrechte und im Webbetrieb die Netzwerkverbindungen.

| Entscheidung | Verantwortliche Stelle | Benötigter Nachweis |
| --- | --- | --- |
| Welche Daten dürfen verarbeitet werden? | Fachbereich | Datenklassen, zugelassene Quellen, Aufbewahrung und Löschung |
| Wer darf eine Version verteilen? | Anwendungsverantwortung | Rollen, Vertretung, Freigabe und Rücknahmeweg |
| Wie lange darf die Wartung unterbrochen sein? | Fachbereich und IT | Vereinbarte Wiederanlaufzeit, tolerierbarer Datenverlust und Ergebnis der Übernahmeübung |
| Wer trägt welches Restrisiko? | Risikoverantwortung | Begründung, Frist, Wiedervorlage und Entscheidung |

### Prioritäten

Hohe Priorität haben Risiken, die zu einer fehlerhaften Freigabe, zum Ausfall der Wartung oder zum unbefugten Zugriff auf sensible Daten führen können. Bei Risiken mittlerer Priorität hängt das mögliche Schadensausmaß wesentlich von den Einsatzbedingungen ab. Der Betreiber bewertet für seinen Anwendungsfall die Eintrittshäufigkeit, die Schadenshöhe und das verbleibende Risiko.

## 2. Schutzbedarf und Datenwege

### Vom Export bis zum Prüfvermerk

Die Desktop-Anwendung liest bis zu vier HTML-Dateien und auf Wunsch eine CSV-Datei mit Sollwerten ein. Den interaktiven HTML-Bericht speichert sie im gewählten Ausgabeordner. Im Webbetrieb überträgt der Browser die Dateien über das Netzwerk an Flask, gegebenenfalls über einen Proxy oder Ingress. Die Anwendung speichert die Eingaben vorübergehend und sendet den fertigen Bericht an den Browser zurück. In beiden Betriebsarten erstellt der Browser die PDF- und CSV-Ausgaben sowie die separate JSON-Datei mit den Prüfvermerken.

| Schutzobjekt | Möglicher Schaden | Vorgeschlagene Maßnahme |
| --- | --- | --- |
| HTML-Berichte und Sollwerte | Interne Kennungen werden bekannt oder falsche Vorgaben verfälschen das Ergebnis. | Der Fachbereich legt zulässige Quellen fest, versioniert die Sollwerte und beschränkt den Zugriff. |
| HTML, PDF, CSV und JSON | Vertrauliche Inhalte gelangen an Dritte oder Prüfvermerke gehen verloren. | Für die Ausgaben gilt die Schutzklasse der Eingaben. Die Zuordnung der Dateien wird dokumentiert. |
| Quellcode, Build und EXE | Ein Fehler verfälscht Ergebnisse auf mehreren Arbeitsplätzen. | Eine zweite Person prüft Änderungen. Jede verteilte EXE lässt sich ihrem Quellstand zuordnen. |
| Konten und Signierzugang | Die Wartung fällt aus oder Unbefugte veröffentlichen eine Version. | Die IT richtet persönliche Konten mit Mehrfaktorauthentisierung ein und erprobt die Wiederherstellung. |
| Uploads, Protokolle und Sicherungen | Kopien bleiben über die vorgesehene Frist hinaus zugänglich. | Der Betrieb begrenzt Zugriff und Speicherdauer und prüft die Wiederherstellung. |

### Vorgaben für die Datenhaltung

Welche Daten vertraulich zu behandeln sind, hängt von den exportierten Feldern ab. Dient der Vergleich der Freigabe einer Konfiguration, sind die Richtigkeit der Ergebnisse und die Nachvollziehbarkeit der Entscheidung besonders wichtig. Für den Ausfall der Anwendung vereinbaren Fachbereich und IT ein Ersatzverfahren, die maximal zulässige Unterbrechung und die Frist für eine korrigierte Version.

Die Anwendung verwendet für den Vergleich keine Datenbank. Kopien können in Downloadordnern, auf Netzlaufwerken, in Druckwarteschlangen und in Sicherungen verbleiben. Der Betrieb regelt für jeden Speicherort Zugriff, Verschlüsselung, Aufbewahrung und Löschung. Für Support und Tests eignen sich synthetische oder ausdrücklich freigegebene anonymisierte Daten.

## 3. Integrität der Vergleichsergebnisse

### Vorhandene Schutzmaßnahmen

Der Parser extrahiert den Text aus den Tabellen. Bei der Ausgabe maskiert die Anwendung Sonderzeichen für die Darstellung in HTML. Sie begrenzt die Eingabegröße, den Umfang der Tabellen und die Länge des Berichts. Die lokale Anwendung schützt die Quelldateien vor dem Überschreiben und ersetzt einen vorhandenen Bericht erst, wenn die neue Datei vollständig geschrieben ist. Der Bericht zeigt nur die Dateinamen der Quellen an.

Beim Import der Prüfvermerke kontrolliert der Browser Dateigröße, Formatversion, Vergleichs-ID, Eindeutigkeit der Zeilen-IDs, Kommentarlänge und Prüfstatus. Die Vergleichs-ID beruht auf den eingelesenen Tabellen in der Reihenfolge der Eingaben. Dateinamen und Sollwerte aus der CSV-Datei bleiben dabei unberücksichtigt.

| Risiko | Bewertung | Prüfung und Behandlung |
| --- | --- | --- |
| Geänderte Sollwerte | Hoch bei Freigaben | Prüfen Sie nach einer Änderung der Sollwerte die bisherigen Vermerke erneut. Dokumentieren Sie für die Freigabe die Prüfsummen aller Eingaben, den Bericht, die prüfende Person und den Zeitpunkt. |
| Mehrdeutige Tabellen oder Schlüssel | Mittel | Spätere Einträge können gleichnamige Werte ersetzen. Prüfen Sie Duplikate, Leerzeichen, Schrägstriche sowie leere und fehlende Werte. Weisen Sie mehrdeutige Exporte zurück. |
| Fremde Inhalte im Browser | Mittel | Halten Sie den Browser aktuell und deaktivieren Sie bei ungeklärter Herkunft das automatische Öffnen. Die HTTP-Schutzheader des Portals gelten nur für Webantworten. |
| CSV im Tabellenprogramm | Mittel | Der Export entschärft typische Formelpräfixe. Prüfen Sie, ob das vorgesehene Tabellenprogramm die betreffenden Zellen beim Import als Text behandelt. |

### Nachvollziehbare Freigabe

Die JSON-Datei hält den Bearbeitungsstand fest. Sie enthält weder eine bestätigte Identität noch eine Signatur. Öffnen Sie die gespeicherte Datei erneut und prüfen Sie die Zuordnung zum Vergleich. Bei verbindlichen Prüfungen dokumentieren Sie die Freigabe nach dem Vier-Augen-Prinzip in der zuständigen Fachakte.

## 4. Bibliotheken und Lieferkette

### Windows und Build-Werkzeuge

Die Desktop-Anwendung verwendet die Python-Standardbibliothek. Die EXE enthält außerdem den Interpreter, native Module und die Laufzeit für die grafische Oberfläche. Der Windows-Workflow sieht CPython 3.14.10 vor. Für die lokal geprüfte EXE kam CPython 3.13.16 x64 zum Einsatz. Die folgenden Angaben beziehen sich jeweils auf den genannten Stand.

| Komponente | Funktion und Befund | Sicherheitsbewertung und Pflege |
| --- | --- | --- |
| CPython, html.parser, csv, json | Die Module verarbeiten externe Dateien und Berichtsdaten. | Das Wartungsteam bewertet Sicherheitsmeldungen zu Python und erstellt die EXE nach relevanten Updates neu. |
| Tkinter und Tcl/Tk | Die Startskripte der geprüften Oberfläche setzen Tcl und Tk 8.6.15 voraus. | Die Kommandozeile kann auch bei einem Ausfall der Oberfläche funktionieren. Prüfen Sie daher die Oberfläche und die Dateidialoge gesondert. |
| PyInstaller 6.22.3 | PyInstaller erstellt das Paket und stellt den Bootloader bereit. Die Version ist festgelegt. | Änderungen können alle verteilten EXE-Dateien betreffen. Sichern Sie auch die indirekten Abhängigkeiten und ihre Prüfsummen für jeden Build. |
| Native Bibliotheken | Die geprüfte EXE enthält libcrypto-3.dll, libffi-8.dll und zlib1.dll sowie Module für Kompression und Prüfsummen. | Ermitteln Sie Version und Herkunft der Bibliotheken. Prüfen Sie bei Sicherheitsmeldungen, ob die Anwendung die betroffene Funktion nutzt. |
| Visual C++ und Browser | Das Zielsystem stellt die Laufzeit und den Browser für die Anzeige bereit. | Der IT-Betrieb aktualisiert die Systemkomponenten und prüft die Darstellung im freigegebenen Browser. |

### Nachweise zum lokalen Build

Die Prüfung der lokalen EXE umfasste die enthaltenen Dateinamen und die Startskripte für Tcl/Tk. Das Skript release_tools/windows_runtime.py prüft beim Build, ob das Paket ausgeschlossene System-DLLs enthält. Halten Sie zusätzlich die Python-Version, die Ausgabe von pip freeze --all aus der Build-Umgebung und die Prüfsumme der EXE fest. Anhand dieser Angaben kann eine Vertretung die installierte Anwendung dem jeweiligen Build zuordnen.

## 5. Komponenten einer Version

### Webportal und Plattform

| Komponente | Stand im Projekt | Bewertung und Zuständigkeit |
| --- | --- | --- |
| Flask 3.1.3 und Werkzeug | Flask ist fest vorgegeben. Die Anwendung importiert die indirekt installierte Bibliothek Werkzeug direkt. | Das Webteam prüft die installierten Versionen und das Verhalten bei fehlerhaften Anfragen und Uploads. |
| Gunicorn 23.0.0 | Der HTTP-Server verarbeitet Anfragen in mehreren Threads. | Der Plattformbetrieb bewertet Sicherheitsmeldungen und prüft Verbindungsgrenzen, Abbrüche und Zeitüberschreitungen. |
| Python-Container | Der Tag python:3.13-slim kann im Laufe der Zeit auf andere Basisimages verweisen. | Der Plattformbetrieb archiviert die Digests beider Images, die Liste der Betriebssystempakete und den Prüfbericht. |
| Build-Umgebung | Die Actions sind über Commit-IDs festgelegt. Das Image des Windows-Runners kann sich ändern. | Die Release-Verantwortlichen erfassen die verwendete Umgebung und die Pakete. Manuell angegebene Image-Tags sind vor der Verwendung zu prüfen. |

### Komponentenliste und Sicherheitsprüfung

Für jede Freigabe sollte die Komponentenliste (Software Bill of Materials, SBOM) der Prüfsumme der EXE oder dem Digest des Images zugeordnet sein. Die Liste umfasst direkte und indirekte Abhängigkeiten sowie native und eingebettete Komponenten. Kennzeichnen Sie gesondert, welche Werkzeuge für die Erstellung erforderlich sind und welche Voraussetzungen das Zielsystem erfüllt.

Halten Sie für jede Komponente den Namen, die Version, die Herkunft, die Prüfsumme, den Einsatzort und die Zuständigkeit fest. Vergleichen Sie nach einer Aktualisierung von Python die enthaltenen Bibliotheken mit denen des vorherigen Pakets.

Bei der Paketierung entsteht die Datei third-party/CONTENTS.txt mit den Namen und Quellen der nativen Dateien. Die vollständige Absicherung indirekter Pakete durch Prüfsummen und automatisierte Schwachstellenprüfungen stehen noch aus. Prüfen Sie Python-Pakete, native Komponenten und Images jeweils gesondert. Dokumentieren Sie zu jedem Befund die betroffene Version, die Auswirkungen auf die Anwendung, die Entscheidung und den Termin. Ein aktueller Abgleich mit den CVE-Einträgen steht aus.

## 6. Webportal und Infrastruktur

### Vorhandene Maßnahmen

Flask begrenzt die Größe der Anfragen und den Aufwand für die Tabellenverarbeitung. Die Content Security Policy des Webportals erlaubt das Berichtsskript anhand seiner Prüfsumme und lässt eingebettete CSS-Stile zu. Weitere HTTP-Header schützen vor der Einbettung in Frames und setzen nosniff und no-store. Der Container läuft mit eingeschränkten Benutzerrechten. Compose und Helm sehen ein schreibgeschütztes Root-Dateisystem und einen beschreibbaren Bereich für temporäre Dateien vor.

| Risiko | Priorität | Maßnahmen und Nachweise |
| --- | --- | --- |
| Direkter Zugriff oder unverschlüsselte Übertragung | Hoch | Compose gibt Port 8080 frei. Helm verwendet zunächst ClusterIP. Richten Sie TLS und eine persönliche Anmeldung ein. Sperren Sie den direkten Zugriff auf das Backend und prüfen Sie die Zugangsregeln. |
| Überlastung des Dienstes | Hoch | Die Anwendung begrenzt die Anfragerate nicht global. Stimmen Sie die Proxy-Grenzen, die Zahl paralleler Anfragen und die Ressourcen aufeinander ab. Dokumentieren Sie Lasttests mit großen und abgebrochenen Uploads. |
| Gemeinsam genutzte Konten | Mittel | Basic Auth ist optional. Für personenbezogene Zugriffsnachweise empfiehlt sich eine zentrale Identitätsverwaltung. Begrenzen Sie den Zugriff auf Protokolle und die ohne Anmeldung erreichbare Statusseite. |
| Fremde Uploads und Dateireste | Mittel | Die Anwendung prüft Uploads nicht auf Schadsoftware. Sehen Sie bei Bedarf eine vorgelagerte Prüfung vor. Kontrollieren Sie nach Fehlern und Neustarts, ob temporäre Dateien entfernt wurden. |

### Belastbarkeit prüfen

Die Standardeinstellungen erlauben vier HTML-Dateien und eine CSV-Datei mit jeweils bis zu 72 MiB. Einschließlich der Multipart-Daten darf eine Anfrage 363 MiB umfassen. HTML-Dateien können bereits vor der Einzelprüfung temporär gespeichert werden. Das Chart begrenzt den Arbeitsspeicher auf 512 MiB und das temporäre Volume auf 768 MiB. Zusätzliche Kopien und parallele Anfragen können diese Reserven aufbrauchen.

Messen Sie unter der erwarteten Spitzenlast die Antwortzeiten und den Speicherbedarf. Erfassen Sie die Fehlercodes und prüfen Sie, wie der Dienst übergroße Anfragen ablehnt und ob /healthz nach einem Abbruch wieder erreichbar ist.

## 7. Übernahme der Wartung

**Ziel der Übung** — Eine eingewiesene Vertretung soll mit eigenen Zugängen einen bekannten Stand wiederherstellen, einen Fehler beheben, eine Windows-EXE erstellen und die Freigabe durchführen können. Während der Übung steht der Hauptentwickler für Rückfragen und Freigaben nicht zur Verfügung.

| Ausfallrisiko | Zuständigkeit | Vorsorge und Nachweis |
| --- | --- | --- |
| Nur ein Administratorkonto ist verfügbar. | Berechtigungsverwaltung | Die Organisation verwaltet die Zugänge. Zwei Personen verfügen über eigene Administratorkonten mit Mehrfaktorauthentisierung und erproben die Wiederherstellung. |
| Wissen über die Vergleichsregeln geht verloren. | Entwicklung und Fachprüfung | Die Vertretung pflegt erwartete Ergebnisse und Sonderfälle und prüft Änderungen mit einer zweiten Person. |
| Rechner oder Git-Dienst fällt aus. | IT-Betrieb | Der Betrieb sichert Historie, Tags, Quellarchive, Python-Installer, Wheels, Anleitungen, Protokolle und Releases unabhängig vom Git-Dienst und erprobt die Wiederherstellung. |
| Nur eine Person kann die Freigabe erteilen. | Anwendungsverantwortung | Die zuständige Stelle prüft Vertretungsrechte und Signierdienst. Sie verwahrt Schlüssel und Wiederherstellungscodes geschützt. |

### Ablauf der Übernahmeübung

1. Die Vertretung übernimmt die Wartung und prüft, ob sie auf die Datensicherung und den Verteilkanal zugreifen kann. Scheidet der Hauptentwickler dauerhaft aus, entzieht ihm die IT die bisherigen Zugriffsrechte.
2. Die Vertretung stellt das Quellarchiv und die Build-Pakete auf einem frisch eingerichteten Windows-Rechner wieder her. Sie erstellt die EXE mit build-windows.bat und führt die in BUILD-WINDOWS.md beschriebenen Tests aus.
3. Beim Vergleich beider HTML-Beispiele mit parameters.csv muss für Parameter 01-001 zweimal 8286 erscheinen. Bei Parameter 01-002 muss Datei B abweichen. Die Vertretung lässt eine kleine Korrektur gegenprüfen und erprobt die Rücknahme der Testversion.
4. Die Beteiligten dokumentieren Dauer, Zugriffszeiten, Hindernisse und Ergebnisse. Für jede offene Aufgabe vereinbaren sie Zuständigkeit und Frist. Danach wiederholen sie die betroffenen Schritte.

Als Richtwerte dienen ein Arbeitstag bis zum ersten Referenzbuild und zwei Arbeitstage bis zur geprüften Korrektur. Vereinbaren Sie Zielzeiten und maximalen Datenverlust. Wiederholen Sie die Übung jährlich und nach wesentlichen Änderungen im Team, beim Build oder beim Signieren.

## 8. Freigabe und Störungsfall

### Freigabeprotokoll je Version

| Prüfschritt | Abnahme und Ablage |
| --- | --- |
| Herkunft | Archivieren Sie Version, Quellcode, Build-Protokoll, Komponentenliste und Prüfsumme der EXE gemeinsam. Prüfen Sie die Zuordnung an einem installierten Exemplar. |
| Funktion und Integrität | Die Fachprüfung vergleicht die Ergebnisse für fehlende, abweichende und leere Werte mit den Vorgaben. Sie prüft CSV-Dateien, Filter und JSON-Import. Bei einer fehlerhaften Eingabe muss der bisherige Bericht erhalten bleiben. |
| Windows-Paket | Der IT-Betrieb prüft die Oberfläche, die Kommandozeile und beide Exportformate auf frisch eingerichteten Zielsystemen mit Standardrechten. Für die Freigabe signiert er die EXE mit Authenticode und Zeitstempel, prüft den Herausgeber und berechnet die Prüfsumme des fertigen ZIP-Archivs. |
| Webbetrieb | Der Plattformbetrieb dokumentiert den Digest, die Sicherheitsprüfung, die Zugriffstests und die Lastgrenzen. Er erprobt die Rückkehr zur vorherigen Version. |
| Entscheidung | Die Verantwortlichen halten fest, wer die Prüfung wann durchgeführt hat, welche Ausnahmen und Fristen gelten und welche Risiken verbleiben. Sie legen fest, wer die Version erhält und wie sie verteilt wird. |

### Störung oder Sicherheitsmeldung

Erfassen Sie Meldungen im gemeinsamen Ticketsystem. Bei Verdacht auf Manipulation stoppen Sie die Verteilung und sichern die betroffenen Dateien und Protokolle. Der Fachbereich und die Informationssicherheit prüfen, ob bereits verwendete Berichte betroffen sind. Informieren Sie die betroffenen Personen und kehren Sie nur zu einer für den Vorfall geprüften Version zurück.

Planen und prüfen Sie Korrekturen anhand der Komponentenliste. Verfolgen Sie nach der Freigabe, welche Installationen aktualisiert wurden. Die Organisation legt vor der Inbetriebnahme Fristen und Eskalationswege fest.

### Einordnung ins Informationssicherheitsmanagement

Stimmen Sie den Geltungsbereich, den Schutzbedarf und die Risiken mit dem Betreiber ab. Die BSI-Bausteine CON.8, OPS.1.1.3 und OPS.1.1.6 der Edition 2023 behandeln Entwicklung, Änderungen, Tests und Freigaben. Beziehen Sie für das Webportal und die Plattform auch APP.3.1, SYS.1.6 und APP.4.4 ein. Halten Sie die gewählte Methodik und Edition im Informationssicherheitsmanagementsystem fest.

[BSI IT-Grundschutz-Kompendium](https://www.bsi.bund.de/SharedDocs/Downloads/DE/BSI/Grundschutz/IT-GS-Kompendium/IT_Grundschutz_Kompendium_Edition2023.pdf?__blob=publicationFile&v=4) · [NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final) · [Microsoft Signaturprüfung](https://learn.microsoft.com/en-us/windows/win32/seccrypto/using-signtool-to-verify-a-file-signature)
