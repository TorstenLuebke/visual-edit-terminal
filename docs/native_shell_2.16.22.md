# ShellDeck 2.16.22 – Shell, Textauswahl und Download-Prüfung

## Befund und Änderung

Quellbasis: ShellDeck_GIT_ZIP_20261128-054108.zip, version.txt = 2.16.21.

1. Rust `lib.rs`: Der Parser behandelte `NAME=WERT` als Programmname. Lexikalisch erkennbare Zuweisungen werden nun getrennt und pro `ProcessCommand` an beide Startpfade in `main.rs` übergeben. Der dauerhafte Shell-Zustand bleibt bei externen Befehlen unverändert. Anführungszeichen und mehrere Zuweisungen werden unterstützt. Zuweisungsähnliche Argumente nach dem Programmnamen werden nicht entfernt. Alleinstehende Zuweisungen verwenden ShellDecks vorhandenes Variablenmodell. Zustandsändernde Builtins und Funktionen mit Präfix sind ausdrücklich nicht unterstützt; die bisherige Expansion kompletter Befehlszeilen bleibt bestehen und ist nicht vollständig Bash-kompatibel.
2. Rust `main.rs` / VT-Modell / Qt-Gitter: Der bisherige Reedline-Mausmodus leitete normale Linksklicks an den Editor. Ein eigener GUI-interner VT-Modus 9696 unterscheidet nun den Editor von Programmen mit allgemeinem Bracketed-Paste-Modus. Linkes Ziehen markiert, Strg+Linksklick setzt am Eingabeprompt den Cursor. Wörter per Doppelklick, sichtbare Zeilen per Dreifachklick, Auto-Blättern außerhalb des Gitters und Auswahl des vorhandenen Verlaufs wurden ergänzt. Umschalt erzwingt weiterhin lokale Auswahl in Anwendungen mit Mausberichten. Bereits abgeschlossene Auswahl speichert ihren Text. Bekannte weiche Umbrüche werden zusammengefügt (ältere Umbrüche können aufgrund der begrenzten Modell-Metadaten als Zeilenwechsel erscheinen).
3. VT-Renderer: Der bisherige Sonderpfad zeichnete bei jeder erkannten CSI-K-Sequenz das gesamte Gitter neu. Für normale externe ShellDeck-Prozesse wird der vorhandene Dirty-Row-Pfad genutzt; die Sonderbehandlung für Reedline, andere Shells und Vollbild-TUIs bleibt erhalten. Die venv-Prompt-Prüfung liest nur die Cursorzeile. CR, LF, Backspace, ANSI und fragmentierte UTF-8-Daten bleiben in der bestehenden VT-Emulation; es wird kein Text dedupliziert. Die klassische Textansicht hat weiterhin eingeschränkte VT-Semantik (CR kann dort zu Zeilenumbrüchen werden). Der konkrete Grund der gemeldeten Git-Abbrüche ist nicht bewiesen.
4. PTY und Status: Echte POSIX-Lesefehler werden nicht mehr allgemein zu EOF umgedeutet. Ein Transportfehler wird nicht durch einen späteren Kind-Exitcode 0 überschrieben. Unix-Signalstatus wird in der Rust-Shell als 128+Signal erhalten. Fehlerstatus bleibt bei Shell-EOF erhalten. Dies ist eine Korrektur konkreter Fehlklassifikationen, kein Nachweis eines Netzwerk- oder Git-Fehlers.

## Einspielen und neu bauen (Ubuntu)

Alle Patches in der ZIP in Reihenfolge einspielen; vorhandene Profile und Einstellungen werden nicht verändert. ShellDeck vollständig schließen. Im Projektstamm (Pfad gegebenenfalls anpassen):

```bash
cargo build --release --locked --manifest-path rust/shelldeck-shell/Cargo.toml
source .venv/bin/activate
python -m py_compile src/main.py src/shelldeck_terminal_widget.py src/shelldeck_terminal_grid.py src/shelldeck_vt_screen.py
cd src
QT_QPA_PLATFORM=offscreen python -m pytest -q test_shelldeck_native_assignments_297.py test_shelldeck_native_vt_298.py test_shelldeck_pty_download_299.py test_shelldeck_terminal_grid.py test_shelldeck_selection_227.py test_shelldeck_vt_screen.py test_shelldeck_pty_lifecycle.py test_shelldeck_pty_backpressure.py test_shelldeck_mouse_pty.py test_shelldeck_render_230.py test_shelldeck_mouse_docs.py test_shelldeck_version.py
QT_QPA_PLATFORM=offscreen python smoke_test_terminal_widget.py
python main.py
```

Falls Cargo, pytest oder pyte fehlen, zunächst die vorhandene Projektumgebung vervollständigen; keine systemweite Python-Installation erforderlich. Bei Windows Cargo mit demselben Manifest bauen, `\.venv\Scripts\Activate.ps1` in PowerShell verwenden, Qt-Tests analog mit `$env:QT_QPA_PLATFORM='offscreen'` starten. Linux-PTY-spezifische Tests überspringen Windows absichtlich; ConPTY separat prüfen. Wenn ShellDeck eine andere Rust-Binärdatei nutzt, diese ebenfalls durch die neu gebaute Version ersetzen bzw. `SHELLDECK_TEST_BINARY` auf die tatsächlich getestete Datei setzen.

## Praktische Abnahme

- Im Tab Backend **ShellDeck Shell**, Engine PTY/ConPTY und Ansicht **Echtes Terminal** kontrollieren. Unter Ubuntu im Projekt 3d-Welten-mit-KI `.venv` aktivieren und den ursprünglich fehlgeschlagenen Befehl `WELTKI_TEST_BLENDER=1 python -m pytest -q` ausführen. Danach `echo $WELTKI_TEST_BLENDER` und `echo $?` auf getrennten Befehlszeilen prüfen; für den Status direkt nach dem zu prüfenden Befehl `echo $?` eingeben. Alternative `env` und `/bin/bash -c` weiterhin prüfen.
- Text bei ruhendem Prompt und laufendem Prozess auswählen, kopieren, Doppelklick/Dreifachklick, Scrollback, Strg+Linksklick im Prompt. Bei vim/htop (sofern installiert) Mausberichte und Umschalt-Auswahl testen. Ausgewählten Text nach neuer Ausgabe nochmals kopieren.
- Reproduzierbare Fortschrittsausgabe im eigenen Shell-Tab (Python muss im PATH sein): `python -u -c 'import time; [(print("\rProgress: "+str(n)+"%",end="",flush=True),time.sleep(0.04)) for n in range(101)]; print()'`. Erwartet: eine aktualisierte Fortschrittszeile mit 100 %, keine 101 Zeilen; danach zwei identische echte Zeilen ausgeben und sicherstellen, dass beide erhalten bleiben.
- Betroffenen Git-Download in einem neuen Testordner erneut ausführen, vollständigen Befehl, echte Fehlermeldung, `echo $?` direkt nach dem Befehl und gegebenenfalls `git fsck --full` notieren. Keine Zugangsdaten weitergeben. Währenddessen Text auswählen, andere Tabs nutzen, einmal einen Download abbrechen. Danach dieselbe Operation in einem Bash-Tab vergleichen.
- Git fetch/pull/Submodule/LFS, pip/npm/apt und Authentifizierung sind noch nicht end-to-end geprüft. Falls der Fehler bleibt, Backend/Engine, Repository (soweit ohne Geheimnisse teilbar), Ausgabe und VT-Diagnose benötigt. Die VT-Rohdatenaufzeichnung kann sensible Daten enthalten; nur bewusst einschalten und vor Weitergabe prüfen.

## Offene Grenzen

Rust-Build, Qt/pyte-Tests, vollständige GUI-Sitzung und Windows-ConPTY müssen auf einem ausgestatteten System verifiziert werden. Keine vollständige Bash-Kompatibilität; komplexe Zuweisungs-/Expansionsreihenfolgen und Präfixe vor zustandsändernden Builtins/Funktionen sind nicht Teil dieser Lieferung. Das pyte-Verhalten bei eingehender Ausgabe während man ältere Seiten betrachtet ist nicht durchgehend auf einen festgehaltenen Scrollback-Viewport umgestellt. Diese Lieferung löst nicht die vollständige unabhängige fachliche Abnahme aller Download-Arten. Es wurden keine neuen Laufzeitabhängigkeiten eingeführt. Die neue Menüaktion verwendet Qt tr(); die bestehenden Hilfetexte dieses Quellstands sind deutsch, ein vollständiges Übersetzungsmanagement wurde nicht neu eingeführt.

## Prüfprotokoll der Patch-Erstellung

Python-Syntaxprüfung für geänderte Module und neue Tests erfolgreich. Die oben genannte gezielte Python-Testsuite ergab in der Erstellungsumgebung: **30 bestanden, 61 übersprungen, 8 Subtests bestanden**. Die Übersprünge betreffen fehlende Cargo/Rust-Binärdatei bzw. PySide6/pyte. Ein bestehendes Test-Double wurde um die bereits vorhandene `_clear_posix_input`-Methode ergänzt und der bestehende VT-Trace-Test mit der fehlenden pyte-Verfügbarkeitsprüfung versehen. Der neue Linux-PTY-Test hat ein lokal erzeugtes Repository mit 180 Dateien (180 × 32768 Byte) geklont und `git fsck --full` bestanden. Ein weiterer Test hat 2 MiB kombinierte stdout/stderr-Daten vollständig erhalten; ein echter PTY-Ctrl+C-Test und zwei Fehlerklassifikationstests bestanden. Das sind keine Netzwerk-, Rust-CLI- oder vollständigen GUI-End-to-End-Abnahmen.
