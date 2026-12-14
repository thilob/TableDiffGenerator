# Anweisungen für Codeagenten

Gilt für das gesamte Repository. Begrenze Änderungen auf den Auftrag und
erhalte vorhandene Änderungen im Arbeitsbaum.

## Codepfade und Kompatibilität

- Halte den deutschen Kommentarblock am Dateianfang bei Änderungen aktuell.
  Nenne die Aufgabe der Datei und liste ihre Klassen, Funktionen und Methoden
  auf. Bei Skripten und Vorlagen ohne eigene Funktionen nenne die Schritte
  oder Abschnitte. Shebang und SPDX-Hinweis stehen vor dem Block.
  Verwende bei Kommentaren, auch bei Github-Commits, immer die deutsche sprache.
- `tablediffgenerator.py` ist der Desktop-Einstiegspunkt und wird von
  PyInstaller gebündelt.
  Ohne Argumente startet die Tk-GUI aus `tablediff/gui.py`, mit Argumenten
  übernimmt `tablediff/cli.py`. Erhalte bestehende Aufrufe und öffentliche
  Importe über `compare_codeplug_html.py`. Die Versionsquelle ist
  `tablediff/metadata.py`.
- GUI, CLI und Flask-Portal nutzen gemeinsame Logik aus `tablediff/core.py`
  und `tablediff/report.py`. `tablediff/assets.py` enthält JavaScript und CSS
  für den erzeugten Report. Prüfe bei Änderungen an diesen Dateien die
  betroffenen Desktop- und Webpfade.
- Desktop- und Webgrenzen werden teilweise separat gesetzt. Prüfe bei
  Grenzwertänderungen `tablediff/core.py`, `tablediff/report.py`,
  `tablediff/web_limits.py` und `Docker/web_app.py` sowie betroffene
  Compose- und Helm-Werte.
- Prüfe bei Änderungen an Einstiegspunkten oder Dateipfaden die betroffenen
  Verweise in `tablediffgenerator.spec`, `Docker/Dockerfile` und
  `.github/workflows/`.
- Pflege die Fachkapitel unter `technische-Dokumentation/`. Gleiche bei
  Änderungen am Sicherheitskapitel Markdown und ODT inhaltlich ab.

## Relevante Prüfungen

- Führe für Änderungen an Parser, Vergleich oder Report die Reporttests ab
  Projektstamm aus. Sie benötigen nur die Python-Standardbibliothek.

  ```text
  python -m unittest discover -s tests -p test_report.py -v
  ```

- Führe bei Änderungen am gemeinsam genutzten Code oder am Webportal die
  vollständige Testsuite mit einem Interpreter aus, der die Abhängigkeiten
  aus `Docker/requirements-web.txt` installiert hat. Verwende eine vorhandene
  Projektumgebung, wenn sie die Abhängigkeiten enthält.

  ```text
  python -m unittest discover -s tests -v
  ```

- Prüfe bei Änderungen am Einstiegspunkt beide CLI-Aufrufe. Prüfe bei
  Änderungen an der GUI oder den Browser-Assets den betroffenen Bedienablauf,
  wenn eine geeignete Testumgebung verfügbar ist. Für auftragsbezogene
  Paketprüfungen stehen die Build-Befehle in [Windows-Build](technische-Dokumentation/BUILD-WINDOWS.md)
  und [weitere Builds](technische-Dokumentation/BUILDS.md).
- Prüfe bei Änderungen an Dateiverarbeitung oder Ausgabe die jeweils
  berührten Schutzmechanismen. Dazu zählen Eingabe- und Reportlimits,
  Escaping, atomarer Reportaustausch, Schutz vor Überschreiben der Eingabe,
  Prüfvermerkvalidierung und Schutz vor CSV-Formelauswertung. Beziehe bei
  Änderungen am eingebetteten Report-JavaScript den Web-CSP-Test ein.
- Nutze `testdata/` oder synthetische Testfälle. Halte produktive
  Codeplug-Dateien, Reports, Prüfvermerke und Geheimnisse aus Repository
  und CI-Artefakten heraus. Gib im Abschluss an, welche Prüfungen du
  ausgeführt hast und welche blockiert waren.
