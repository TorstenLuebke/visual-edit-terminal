# Tab-Aktivitätsanzeige und Vorschau: lokale Leistungsmessung (Linux)

Das optionale externe Diagnosewerkzeug `tools/measure_tab_monitor_216106.py`
liest ausschließlich `/proc/<PID>/stat`. Es verändert keine Einstellungen,
startet keine Shell-Befehle, liest keine Terminalinhalte und schreibt keine
Dateien. Es benötigt keine zusätzliche Bibliothek und läuft nicht automatisch
mit ShellDeck. Ausgabe als JSON auf stdout; Fehler auf stderr mit Exitcode 1.
Windows/macOS werden von diesem Linux-Diagnosewerkzeug nicht unterstützt.

## Vergleich unter gleichen Bedingungen

1. ShellDeck starten, mehrere Tabs (z. B. acht) geöffnet lassen. In einem
   Hintergrundtab einen stillen Befehl wie `sleep 300` starten; für alle
   Messungen dieselben Tabs, denselben Vordergrundtab, Fenstergröße, Zoom und
   dieselbe Systemlast beibehalten. Keine Ausgabe-intensiven Builds parallel.
   Die Aktivitätsanzeige aller Tabs und die Miniaturvorschau ausschalten.
2. In einem **separaten Terminal außerhalb von ShellDeck** den Projektordner
   öffnen und den GUI-Prozess ermitteln:

   ```bash
   pgrep -af 'src/main.py'
   ```

   Bei mehreren Treffern die PID der richtigen ShellDeck-Instanz aus der
   Prozessliste wählen, nicht die PID von Bash oder eines Kindprozesses.
   `SD_PID=12345` mit der ermittelten PID setzen (Beispielwert ersetzen).
3. Vier Messungen durchführen. Nach dem Start jeweils innerhalb der
   fünfsekündigen Verzögerung zum selben ShellDeck-Fenster wechseln. Die
   Resultate im separaten Terminal ablesen, nachdem die Messung endet:

   ```bash
   .venv/bin/python tools/measure_tab_monitor_216106.py "$SD_PID" baseline
   .venv/bin/python tools/measure_tab_monitor_216106.py "$SD_PID" activity
   .venv/bin/python tools/measure_tab_monitor_216106.py "$SD_PID" preview
   .venv/bin/python tools/measure_tab_monitor_216106.py "$SD_PID" baseline_repeat
   ```

   Befehle **einzeln** ausführen, mit der passenden Einstellung vor dem Start:

   - `baseline`: alle Aktivitätsanzeigen und Vorschau aus, Maus im Terminal.
   - `activity`: nur den Hintergrundtab mit `sleep` im Kontextmenü aktivieren,
     Vorschau aus, Maus im Terminal.
   - `preview`: dieselbe Aktivitätsanzeige anlassen; Vorschau unter Ansicht
     aktivieren, Maus nach Start über dem laufenden Hintergrundtab halten.
   - `baseline_repeat`: beide Funktionen wieder aus, Maus im Terminal.

   Sicherstellen, dass `sleep` während aller Messungen läuft; falls nötig
   Messreihe unter gleichen Bedingungen wiederholen. Optional `--seconds 30`
   für längere Stichproben, `--delay 10` für mehr Zeit zum Fokuswechsel.
   Standard: 20 Sekunden Messfenster, 0,25 Sekunden zwischen Stichproben.
   Die Phasenbezeichnung ist eine manuelle Angabe und kein Beweis, dass die
   entsprechenden Einstellungen tatsächlich gesetzt wurden.

## Auswertung und Grenzen

- `cpu_percent_one_core`: 100 % entsprechen einem voll genutzten logischen
  Prozessorkern. Differenzen in Prozentpunkten zwischen den Phasen vergleichen.
- `cpu_seconds`: CPU-Zeit des GUI-Prozesses im tatsächlichen Messfenster.
- `rss_*_mib`: residenter Speicher (MiB), Anfang/Ende, Stichprobenmittel und
  höchster gemessener Wert. RSS ist kein exklusiver Speicherverbrauch; kurze
  Spitzen zwischen Stichproben werden nicht erfasst.
- Es wird nur der ausgewählte Prozess einschließlich seiner Threads gemessen,
  nicht seine Kindprozesse (Bash, Builds usw.) oder GPU-/Compositor-Aufwand.
  Der Aufwand der Bash-Statusintegration ist daher nicht separat nachgewiesen.
- Baseline wiederholen, bei schwankender Systemlast mehrere Messreihen nutzen.
  Keine pauschale Garantie für unveränderten Ressourcenbedarf oder Latenz.
- Bei beendetem Prozess, PID-Wechsel oder unplausiblen Zählern wird die Messung
  abgebrochen, nicht als Erfolg ausgegeben.

Die vorherigen Funktionen und deren integrierte Hilfe in 22 Sprachen werden
nicht verändert. Diese technische Prüfanleitung ergänzt die vorhandene Hilfe,
führt aber keine neue GUI-Funktion ein.

Weitere lokale Restabnahme: Live-Aktualisierung mit wiederholter Ausgabe,
Vorschau verschwindet beim Verlassen, Einzelauswahl nach Neustart/Workspace,
abgedockte Tabs. Native weitere Shells und Windows/macOS bleiben getrennt offen.

## Abnahmestand und zurückgestellte Messung (25.12.2026)

Die lokale Manifestprüfung von Version 2.16.106 mit Patch 068–069 ist
bestanden: 1054 bestandene Tests, 0 Fehlschläge, 0 Testfehler und
0 übersprungen, 27,73 Sekunden, 48 Testdateien; Installation und SHA-256
Integrität bestanden. Die eigentliche GUI-Leistungsmessung wird auf
ausdrücklichen Anwenderwunsch später durchgeführt. Die Messanleitung
und die oben genannten praktischen Restabnahmen bleiben offen. Die
Bestätigung der automatisierten Tests ersetzt diese Nachweise nicht.
