# TableDiffGenerator

Mit TableDiffGenerator können Sie die Feldwerte aus standardmäßig bis zu vier HTML-Berichten miteinander vergleichen und anhand einer CSV-Datei auf vorgegebene Sollwerte prüfen. Der interaktive Vergleichsbericht kennzeichnet Übereinstimmungen, Abweichungen und fehlende Werte. Sie können die Ergebnisse als PDF oder CSV ausgeben und Ihre Prüfvermerke separat als JSON-Datei speichern.

Wenn Sie iTM-Codeplugs vergleichen möchten, öffnen Sie jeden Codeplug in CPS Plus und wählen Sie **Datei → Export → Benutzerbericht** (Strg+J). TableDiffGenerator erkennt die zugehörigen Tabellen standardmäßig an der Kennung `Codeplug\`.

## Schnellstart unter Windows

Wenn Sie das Windows-Paket verwenden, entpacken Sie das Archiv und starten Sie `tablediffgenerator.exe` per Doppelklick.

Für den Start aus dem Quellcode benötigen Sie Python ab Version 3.10 mit Tcl/Tk. Öffnen Sie im entpackten Projektordner eine PowerShell und führen Sie den folgenden Befehl aus.

```powershell
python tablediffgenerator.py
```

Eine eigene Windows-Version erstellen Sie mit `.\build-windows.bat`. Beim ersten Durchlauf lädt pip die erforderlichen Werkzeuge herunter. Anschließend können Sie die Anwendung mit `.\dist\tablediffgenerator.exe` starten. Wie Sie die EXE auch ohne Internetzugang erstellen, erfahren Sie in der [Anleitung zum lokalen Windows-Build](technische-Dokumentation/BUILD-WINDOWS.md).

Für einen ersten Vergleich wählen Sie im Ordner `testdata` die beiden HTML-Dateien und `parameters.csv` aus. In der Tabelle `Codeplug\General` können Sie das Ergebnis an zwei Feldern nachvollziehen. Bei `Parameter 01-001` stimmen beide Werte mit der Vorgabe überein. Bei `Parameter 01-002` weicht der Wert der zweiten Datei davon ab.

## Webportal 1.0.6

Das Helm-Chart 1.0.7 ergänzt das Rancher-Formular um Skalierung, CPU, Arbeitsspeicher und temporären Speicher. Bei einem Konflikt um `spec.replicas` können Sie die [Replikazahl extern verwalten](technische-Dokumentation/INSTALLATION.md#skalierung-und-ressourcen). Das Web-Image bleibt auf 1.0.6.

Version 1.0.6 ordnet wiederholte Feldnamen nach ihrem Vorkommen zu. Die Parameter-CSV kann Tabellenname, Feldbezeichnung und Sollwert in drei Spalten enthalten. Zweispaltige Dateien bleiben lesbar. Wenn Sie **Diff** und **Parameter** gemeinsam aktivieren, sehen Sie sowohl Unterschiede als auch Zeilen mit Sollwerten.

Die Webversion bietet neun einstellbare Grenzen für Uploads, Tabellen und Berichte. In Rancher bearbeiten Sie die Werte über das App-Formular. Bei Docker Compose stehen sie unter `environment`. Die [Installationsanleitung](technische-Dokumentation/INSTALLATION.md#kubernetes) beschreibt die Aktualisierung und den Umgang mit älteren Byte-Werten.

```bash
docker pull ghcr.io/thilob/tablediffgenerator-web:1.0.6
helm repo add tablediff https://raw.githubusercontent.com/thilob/TableDiffGenerator/helm-charts/
helm repo update tablediff
helm pull tablediff/tablediffgenerator --version 1.0.7
```

## Dokumentation

- [Installation und Bedienung](technische-Dokumentation/INSTALLATION.md) für Windows, Docker und Kubernetes
- [Architektur und Quellcodeverzeichnis](technische-Dokumentation/ARCHITEKTUR.md)
- [Windows-EXE vollständig lokal bauen](technische-Dokumentation/BUILD-WINDOWS.md)
- [Weitere Builds und Veröffentlichung](technische-Dokumentation/BUILDS.md) für Desktop und Container
- IT-Sicherheit, Risikobewertung und Wartungsübernahme als [Markdown](technische-Dokumentation/IT-SICHERHEIT.md) und [ODT](technische-Dokumentation/IT-SICHERHEIT.odt)

Der Projektcode steht unter [GPL-3.0-or-later](LICENSE). Die Desktop-Release-Pakete enthalten den zugehörigen Quellcode in `source.tar.gz` und Drittanbieterhinweise unter `third-party/`.
