# ShellDeck 2.16.82 – Zoom und Unicode

## Basis und lokale Abnahme
Rekonstruierter Stand 2.16.81 aus vollständigem Git-ZIP 2.16.80 und der
bestätigt installierten Serie 001–003. Anwenderbericht: SHA-256 erfolgreich,
574 bestandene Tests, 0 Fehler/Fehlschläge/Übersprungene, 10,66 s; Zoom und
Ctrl+0 praktisch bestätigt. Kein Nachweis für vollständigen Scrollback-Erhalt.

## Bedienung und Entscheidungen
Einstellungen → Standardeinstellungen → Terminalschriftzoom. Standard:
aktiv, ein Punkt pro Stufe (Pixel bei Pixel-Fonts), nur aktueller Tab,
keine Persistenz, Größenanzeige aktiv (1,5 s). Schrittweite 1–5. Normale
Mausradbedienung und VT-Protokollschutz bleiben erhalten. Die Option alle Tabs
wendet denselben Schritt auf alle derzeit vorhandenen Terminaltabs an, auch
abgedockte, ohne die Host-Standardschrift zu ändern. Ctrl+0 setzt die
jeweilige Basisschrift zurück. Neue Tabs starten mit der Standardschrift.
Bei deaktiviertem Zoom wird der native Ctrl+Mausrad-Zoom der klassischen
Qt-Ausgabe ebenfalls verhindert; normale Scroll- und VT-Eingaben bleiben
unverändert. Reine Pixelereignisse ergeben pro 40 vertikalen Pixeln einen
Schritt. Gespeichert werden die Optionen und optional je wiederhergestelltem
Sitzungstab die Schriftgröße, nicht der Schriftinhalt, nicht der Prozess.
Profile/Workspace-Vorlagen behalten ihr bisheriges Datenmodell. Eingebettete
Hosts können terminal_zoom_preferences setzen, all_terminal_tabs und
save_settings bereitstellen; ohne diese Schnittstellen bleibt Zoom tablokal.

## Unicode und sichere Eingabe
VT behält bisherige Zelltexte und liefert zusätzlich continuation-Metadaten.
Ein tatsächlich zweizelliger Glyphenlauf nutzt beide belegten Zellen;
CJK-Ausgabe überschreibt keine unabhängige Nachbarzelle. Qt zeichnet
arabisch-persische Wortläufe zusammen, begrenzt auf ihre vorhandenen Zellen.
Schriftattribute, Einzelzellen-Hintergrund und Cursor-/Auswahlfarben werden
weiter getrennt angewendet. Vollständiges gemischtes bidirektionales Layout
über Wortgrenzen, ZWNJ-/ZWJ-Fälle, Ligaturen mit besonderen Zellbreiten,
Fallbackfonts, Auswahl und Darstellung nach Reflow benötigen weitere Prüfung.

Für lokale Bash werden eindeutige Zellgrenzen zu Unicode-Zeichenpositionen
abgebildet. Klicks mitten in einer breiten Zelle bzw. zwischen nicht separat
sichtbaren kombinierenden Zeichen sowie unklare RTL-Eingaben werden abgelehnt.
Die private UTF-8-Anforderung enthält jetzt zusätzlich die Zeichenanzahl;
Readline muss Puffer, aktuellen Punkt und Zeichenanzahl exakt bestätigen.
Der Hook wird erst in neu gestarteten Bash-Sitzungen geladen. Keine Änderung
an Benutzerdaten, keine Befehlsausführung durch den Klick; Schutz bei
Vordergrundprozess, Passwort, Scrollback, Mausprotokoll und unklarer Zeile
bleibt erhalten. Pyte-normalisierte Zeichenfolgen werden bei abweichendem
Readline-Puffer sicher abgelehnt. Andere Shells verwenden unverändert ihren
bisherigen Pfad (ShellDeck/Reedline separat). wcwidth ist bereits transitive
VT-Abhängigkeit, keine neue direkte Abhängigkeit.

## Praktische Abnahme
- Anwendung vollständig neu starten. Neue Zoomoptionen öffnen und einzeln
  testen, inklusive Schrittweite 3, zwei Tabs, abgedockter Tab, Deaktivierung,
  Persistenz an/aus, Ctrl+0, Größenanzeige und ggf. Touchpad.
- Im echten VT-Terminal: `printf '%s\n' 'A日本語Z' '你好世界' 'مرحبا بالعالم' 'سلام دنیا'`.
  Schriftgröße mehrfach ändern; Text, Auswahl, Verlauf und Eingabe prüfen.
  Gemischte Zeichen mit `python3 -c 'print("e\u0301 日本語 ABC سلام XYZ")'` ausgeben.
- Ohne Enter einen ungefährlichen Befehl wie `echo Ä日本語ABC` eingeben,
  mit Ctrl+Linksklick an eine eindeutige Zeichengrenze klicken und ein
  Zeichen einfügen. Erwartung: keine Ausführung, nur Cursorbewegung. Mit
  Ctrl+C verwerfen. Klick in eine Fortsetzungszelle oder RTL-Eingabe darf
  keinen ungesicherten Cursorauftrag auslösen. Keine echten Passwörter nutzen.
- Native Windows-/macOS-Abnahme und VisualEdit-Einbettung separat.

## Entwicklungsprüfung
26 Manifestdateien unter Python 3.13.5: 559 bestanden, 69 übersprungen,
11 Subtests bestanden (15,61 s); Qt/PySide6 und pyte fehlen. Die echte
PTY-/Bash-Readline-Prüfung einschließlich falscher Zeichenanzahl und
Unicode-Zielposition lief. Lokale grafische Abnahme ist ausstehend.
