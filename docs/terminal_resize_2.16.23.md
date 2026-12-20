# Terminal-Größenänderungen – 2.16.23

Die gemeinsame VT-/PTY-Korrektur aus VisualEdit 1025–1026 wird auf den ShellDeck-Quellstand 2.16.22 übertragen. Keine VisualEdit-Projektverwaltung und keine Änderungen an der optionalen Rust-Shell.

Im normalen VT-Bildschirm werden bei reinen Höhenänderungen die tatsächlich benötigten Zeilen in den begrenzten Verlauf verschoben bzw. zurückgeholt. Zellobjekte, Styles, Softwrap-Markierungen und die Cursorposition bleiben dabei erhalten. Sonderfälle mit eigenen Scrollregionen behalten ihre bisherige VT-Behandlung. Bei zurückgeblättertem Verlauf kehrt die Ansicht vor dem Resize zur Live-Ausgabe zurück.

Grid- und Host-Größenmeldungen verwenden denselben Single-Shot-Timer. Der finale tatsächliche Grid-Zustand wird übertragen; ein Fehler wird nicht als zuletzt erfolgreiche PTY-Größe gespeichert. Der Startgeometrieschutz bleibt erhalten. Echte doppelte Ausgaben werden nicht gefiltert.

## Praktische Abnahme

Nach dem Neuaufbau des Programms im PTY-Modus (Bash) `for i in {1..100}; do echo "Testzeile $i"; done` ausführen. Fenster mehrfach in Höhe und Breite verändern; Verlauf, Prompt und Cursor prüfen. Zusätzlich bei teilweise eingegebenem Befehl und in einem Vollbild-Terminalprogramm testen. Die Befehlsausgabe darf sich nicht vervielfachen. Auch mehrere Tabs und native Windows-/macOS-Backends bei Verfügbarkeit prüfen.

Die Tests `src/test_shelldeck_resize_height_21623.py`, `src/test_shelldeck_resize_pty_21623.py` und `src/test_shelldeck_resize_native_21623.py` bilden die Kernregression ab. Letztere benötigt PySide6 und pyte. Die Änderung an den älteren Start- und Widget-Tests prüft ausdrücklich die verzögerte Weiterleitung statt einer sofortigen Größenmeldung.
