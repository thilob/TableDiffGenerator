# TableDiffGenerator

TableDiffGenerator vergleicht eine bis vier HTML-Dateien mit Schlüssel-Wert-Tabellen. Der interaktive Report zeigt gleiche, abweichende und fehlende Werte. Optional prüft er Sollwerte aus einer CSV-Datei. Prüfvermerke lassen sich als JSON sichern, Ergebnisse als PDF oder CSV ausgeben.

Für iTM-Codeplugs in CPS Plus unter **Datei → Export → Benutzerbericht** exportieren (Strg+J). Die Standardkennung für Tabellen ist `Codeplug\`.

## Schnellstart unter Windows

Wer das Windows-Paket heruntergeladen hat, kann nach dem Entpacken `tablediffgenerator.exe` direkt starten. Die folgenden Befehle gelten für den Quellcode. Dazu im Projektordner eine PowerShell öffnen und Python ab 3.10 mit Tcl/Tk verwenden.

```powershell
python tablediffgenerator.py
```

Für eine eigene EXE `.\build-windows.bat` ausführen. Beim ersten Build lädt pip die Build-Werkzeuge herunter. Danach startet `.\dist\tablediffgenerator.exe` die Oberfläche. Der [lokale Windows-Build](technische-Dokumentation/BUILD-WINDOWS.md) beschreibt auch den Weg ohne Internetzugang.

Zum Ausprobieren die beiden HTML-Dateien und `parameters.csv` aus `testdata` auswählen. Im Bericht unter `Codeplug\General` stimmt `Parameter 01-001` in beiden Dateien mit dem Sollwert überein. Bei `Parameter 01-002` weicht die zweite Datei ab.

## Dokumentation

- [Installation und Bedienung](technische-Dokumentation/INSTALLATION.md) für Windows, Docker und Kubernetes
- [Architektur und Quellcodeverzeichnis](technische-Dokumentation/ARCHITEKTUR.md)
- [Windows-EXE vollständig lokal bauen](technische-Dokumentation/BUILD-WINDOWS.md)
- [Weitere Builds und Veröffentlichung](technische-Dokumentation/BUILDS.md) für Desktop und Container
- IT-Sicherheit, Risikobewertung und Wartungsübernahme als [Markdown](technische-Dokumentation/IT-SICHERHEIT.md) und [ODT](technische-Dokumentation/IT-SICHERHEIT.odt)

Der Projektcode steht unter [GPL-3.0-or-later](LICENSE). Die Desktop-Release-Pakete enthalten den zugehörigen Quellcode in `source.tar.gz` und Drittanbieterhinweise unter `third-party/`.
