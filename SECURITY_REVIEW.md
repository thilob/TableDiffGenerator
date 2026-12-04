# Sicherheitsbewertung

Dokumentationsstand: 3. Dezember 2026

Der Schwerpunkt der Kundenauslieferung liegt auf Windows und Linux. Der
Web- und Kubernetes-Betrieb bleibt optional. Die folgenden Punkte beschreiben
den Stand im Repository und die offenen Prüfungen vor einer Freigabe.

Diese Bewertung nutzt CVSS-v3.1-Schweregrade als Orientierung:

- Kritisch: 9.0-10.0
- Hoch: 7.0-8.9
- Mittel: 4.0-6.9
- Niedrig: 0.1-3.9

## Umgesetzte Härtungen

- Web-Upload- und Parser-Limits für Dateigröße, Tabellen, Zeilen, Zellen und Zelllänge.
- Begrenzung der Reportgröße während der HTML-Erzeugung. Desktop und CLI
  begrenzen HTML-Eingaben pro Datei. Beide Desktop-Größengrenzen können
  beim Start angepasst werden.
- Desktop-Reports werden atomar gespeichert. Die Anwendung schützt
  Eingabedateien vor Überschreiben und zeigt im Report nur ihre Dateinamen.
- Importierte Prüfvermerke werden auf Dateigröße, Format, Vergleichs-ID und
  Zugehörigkeit zu vorhandenen Zeilen geprüft.
- Kontrollierte Fehlerantworten für zu große oder zu komplexe Eingaben.
- Security-Header für HTML-Antworten, inklusive CSP, `nosniff`, Frame-Schutz und `no-store`.
- Report-Interaktion ohne Inline-Eventhandler; Web-CSP erlaubt nur das bekannte Report-Skript per SHA-256-Hash.
- CSV-Export entschärft Werte mit typischen Formelpräfixen, bevor sie von Tabellenprogrammen geöffnet werden.
- Optionale Basic-Auth über `WEB_USERNAME` und `WEB_PASSWORD`.
- Docker-Image läuft als nicht privilegierter Benutzer.
- Gunicorn nutzt einen Thread-Worker, konfigurierbare Timeouts und protokolliert HTTP-Zugriffe.
- Das Docker-Image enthält einen HTTP-Healthcheck auf `/healthz`.
- Docker Compose nutzt schreibgeschütztes Root-Dateisystem, `tmpfs`, `no-new-privileges` und entfernt Linux-Capabilities.
- Kubernetes nutzt schreibgeschütztes Root-Dateisystem mit explizitem `/tmp`-`emptyDir`.
- Helm-Ingress und Basic-Auth sind standardmäßig deaktiviert.
- Direkte Web-Abhängigkeiten sind gepinnt.
- Der Desktop-Workflow prüft Linux- und Windows-Pakete mit einem
  HTML-Vergleich. Er prüft die Windows-EXE außerdem auf separat eingebundene
  Microsoft-Runtime-DLLs und verpackt den zugehörigen Quellstand.

## Rest-Risiken

| Risiko | Bewertung | Begründung | Aufwand |
| --- | --- | --- | --- |
| Öffentlicher Betrieb ohne TLS | Hoch, CVSS ca. 7.4 | Basic-Auth-Credentials und hochgeladene Inhalte können ohne TLS auf dem Transportweg mitgelesen werden. | Niedrig bis mittel: Ingress-TLS via cert-manager oder vorgeschaltetem Reverse Proxy konfigurieren. |
| Fehlendes globales Rate-Limiting | Mittel, CVSS ca. 5.3 | Ein Angreifer kann viele kleine, gültige Requests senden und CPU/RAM binden, auch wenn Einzelrequests begrenzt sind. | Niedrig: Traefik/Nginx Rate-Limit-Middleware oder `Flask-Limiter` mit Redis/Memory-Backend ergänzen. |
| Kubernetes-Ressourcenlimits | Hoch bei großen oder parallelen Uploads | Der Helm-Standard erlaubt 121 MiB pro Multipart-Anfrage und 24 MiB pro Datei. `/tmp` ist auf 256 MiB begrenzt und der Pod auf 512 MiB RAM. Uploads werden vor der Prüfung des Dateilimits vollständig zwischengespeichert. | Upload-, Temp- und RAM-Grenzen abstimmen und Lasttests durchführen. |
| Manuelle Container-Veröffentlichung | Mittel | Der Workflow interpoliert den Eingabewert `image_tag` direkt im Shell-Skript. Der Job besitzt Schreibrechte für GHCR. | Eingabe als Umgebungsvariable übergeben und als Docker-Tag validieren. |
| Keine Malware-/Content-Prüfung hochgeladener HTML-Dateien | Mittel, CVSS ca. 5.0 | Die App führt HTML nicht aus, verarbeitet aber fremde Dateien. In Umgebungen mit Compliance-Anforderungen kann eine AV-Prüfung verlangt sein. | Mittel: ClamAV/ICAP-Gateway oder vorgelagerte Upload-Prüfung integrieren. |
| Inline-CSS bleibt in CSP erlaubt | Niedrig bis mittel, CVSS ca. 3.7 | Script-Ausführung ist deutlich eingeschränkt, Inline-Styles bleiben für Standalone-Reports erlaubt. Reines CSS ist üblicherweise kein Systemkompromiss, aber CSP ist nicht maximal strikt. | Mittel: CSS in statische Assets auslagern oder CSS-Hash pro Antwort setzen. |
| Keine vollständige Supply-Chain-Verifikation mit Hashes | Mittel, CVSS ca. 5.1 | Direkte Dependencies sind gepinnt, transitive Pakete werden aber noch nicht mit Hashes fixiert. | Niedrig bis mittel: `pip-tools --generate-hashes`, `uv lock` oder Poetry-Lockfile einführen. |
| Keine automatisierte Security-CI | Mittel, CVSS ca. 5.0 | Sicherheitsregressionen oder verwundbare Dependencies werden nicht automatisch erkannt. | Niedrig: `pip-audit`, `bandit`, Container-Scan und Helm-Lint in CI aufnehmen. |
| Auth ist Basic-Auth statt zentralem IAM/OIDC | Mittel, CVSS ca. 4.8 | Für einzelne interne Instanzen ausreichend, für Kundenbetrieb mit mehreren Nutzern aber schlechter administrierbar und ohne MFA. | Mittel: OIDC über OAuth2-Proxy, Traefik ForwardAuth oder Kundensso anbinden. |
| Lokale GUI öffnet erzeugte HTML-Dateien im Browser | Niedrig, CVSS ca. 2.8 | Reportwerte werden escaped, aber lokale Browserausführung bleibt ein sensibler Kontext. | Niedrig: Standardmäßig nicht automatisch öffnen oder Sicherheitsdialog ergänzen. |
| Desktop-Signatur und GUI-Freigabe | Offen | Der Workflow erstellt SHA-256-Prüfsummen. Eine Herausgebersignatur und ein GitHub-Herkunftsnachweis fehlen. Die Prüfung per CLI ersetzt den GUI-Test auf sauberen Windows- und Linux-Zielsystemen nicht. | GUI einschließlich Vergleich und Prüfvermerk-Import auf den Zielsystemen testen und Herkunftsnachweis ergänzen. |
| Windows-Binärlizenz | Offen | Die EXE enthält keine der ausgeschlossenen Runtime-DLLs. Die CPython-Windows-Binärdateien unterliegen zusätzlichen Bedingungen für eingebetteten Microsoft-Code. | Das separate Quellarchiv verwenden. Die EXE bleibt ein Testbuild, bis die Bedingungen für die Weitergabe geklärt sind. |

## Vor produktiver Kundennutzung

Für Desktop zuerst den GUI-Ablauf mit den fertigen Paketen auf Windows und
auf der ältesten unterstützten Linux-Distribution prüfen. Die Voraussetzungen
und der Status des Windows-Testbuilds stehen in [BUILD.md](BUILD.md#windows).

Für einen öffentlich erreichbaren Webbetrieb:

1. TLS am Ingress oder Reverse Proxy erzwingen.
2. Authentifizierung aktivieren; bei mehreren Nutzern OIDC/SSO bevorzugen.
3. Rate-Limiting am Ingress aktivieren.
4. Lockfile mit Hashes erzeugen und Dependency-Audit in CI aufnehmen.
5. Container-Image regelmäßig scannen und Basisimage aktuell halten.
