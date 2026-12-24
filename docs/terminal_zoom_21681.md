# Terminalverbesserungen – ShellDeck 2.16.81

## Befunde der Quellprüfung (Basis 2.16.80)

- `TerminalGridView.wheelEvent`: normales Mausrad scrollt Verlauf oder reicht
  SGR-Mausereignisse/alternatives Scrollen an das Terminalprogramm weiter.
  Die klassische QTextEdit-Ansicht und VT-Ansicht hatten keine gemeinsame
  Zoomsteuerung. Qt kann selbst einzelne Textansichten zoomen.
- `ShellDeckTerminalWidget.set_terminal_font`: Schriftänderung an Ausgabe,
  Eingabe, Prompt und VT-Grid. `TerminalGridView.setFont` aktualisiert
  Fontcache, Zellmetriken und Gridgröße. `sizeChanged` verwendet den bereits
  vorhandenen verzögerten PTY-Resize-Pfad. Keine neue Prozesssteuerung nötig.
- `_apply_theme_to_grid` verwendete stets die globale Host-Schrift; sie muss
  jetzt den tab-lokalen Schriftstand übernehmen. Neu angelegte Grid-Ansichten
  desselben Tabs verwenden ebenfalls dessen aktuellen Zoom.
- `visible_bash_click` unterstützt echte Zeilenumbrüche und belegte Softwraps,
  lehnt aber Nicht-ASCII ausdrücklich ab: Readline-Byteposition, Zeichen und
  Zellen sind dann nicht gleich. Der lokale Bash-Hook bestätigt Puffer und
  Ausgangsposition; Prozessgruppe, Readline-Status, History und Mausmodus
  werden geprüft. ShellDeck/Reedline nutzt separat das Editor-Mausprotokoll.
  Diese Schutzmechanismen bleiben unverändert. Andere Shells sind nicht
  automatisch unterstützt.
- `VtScreen.row_cells` normalisiert leere Zellinhalte zu Leerzeichen. Der
  Renderer `_paint_cells_in_row`
  zeichnet jede Nicht-ASCII-Zelle mit einem Clip von genau einer Zellbreite.
  Das ist ein konkreter Kandidat für abgeschnittene doppelt breite CJK-Glyphen.
  Die zeichenweise Darstellung kann arabische/persische Kontextformen und
  visuelle Schreibrichtung nicht allgemein auflösen. Eine native Reproduktion
  sowie die sichere Erkennung echter Fortsetzungszellen sind erforderlich.
  Kein künstliches Verschieben des Rasters oder Entschärfen der ASCII-Sperre.

## Umsetzung dieser Serie

Gemeinsamer Eventfilter am Terminalwidget, nicht am Hauptfenster: klassische
Ausgabe, Eingabe, Prompt und VT-Grid. Qt-ControlModifier entspricht auf macOS
Cmd. Nur die passenden Kombinationen werden konsumiert, keine globale
QAction oder Shell-Schreiboperation. Alt-/Meta-Kombinationen und unmodifizierte
Mausereignisse bleiben unangetastet. Im VT-Alternativbildschirm, während
Anwendungs-Maussteuerung oder laufender lokaler Markierung kein lokaler Zoom;
ShellDeck-eigenes Reedline ist von der Anwendungsmaus-Ausnahme ausgenommen.
Ctrl+= dient zusätzlich als Alias für Vergrößern. Mausradwinkel werden in
120er-Schritten gesammelt; Richtungswechsel verwirft den bisherigen Rest.
Ein einzelnes Ereignis kann höchstens acht Schritte auslösen. Reine
Pixel-Scroll-Ereignisse ohne Winkel werden nicht als Zoomschritt interpretiert.

Pro Tab temporär ein Punkt pro Stufe (6–48 pt, bei Pixel-Fonts 8–96 px);
ungewöhnlich große/kleine Ausgangsschriften können weiterhin in Richtung
Normalbereich geändert werden. Ctrl+0 stellt die exakte Ausgangsschrift wieder
her. Schriftfamilie und Fontattribute bleiben erhalten. Änderungen an der
globalen Schrift über den vorhandenen Dialog setzen die lokale Abweichung
zurück. Keine dauerhafte Konfigurationsänderung, kein zusätzlicher Prozess,
keine neue Abhängigkeit. Das Einbetten des Widgets erhält denselben Filter.

Vorhandene Resize- und Reflow-Mechanismen werden wiederverwendet; ein
VT-Resize kann einen zurückgescrollten Viewport zum Live-Bild zurückführen.
Erhalt des kompletten realen Verlaufs bei häufigem Zoom, insbesondere bei
CJK, muss lokal nachgewiesen werden. Fest formatierte HTML-Abschnitte können
von der Qt-Standardschrift abweichen; Umfang separat prüfen. Die bestehende
Cursor- und Passwortlogik wurde nicht verändert; Foreground-Anwendungen ohne
Alternativbildschirm oder Mausprotokoll werden nicht umfassend erkannt.
Pixel-only-Touchpads, Einstellungen zum Deaktivieren/Schrittweite/alle Tabs,
optionale Persistenz und kurzzeitige Größenanzeige bleiben offen.

## Praktische Abnahme

1. Zwei Tabs mit gleicher Standardschrift öffnen. Einen klassischen Tab mit
   mehrzeiliger Ausgabe und nicht abgeschicktem Befehl verwenden. Über Ausgabe
   und Eingabe Ctrl+Mausrad auf/ab; Ctrl+Plus, Ctrl+Minus und Ctrl+0 prüfen.
   Normales Mausrad scrollt weiterhin, der zweite Tab bleibt unverändert.
2. In einem PTY-VT-Tab mehrere lange Zeilen und gemischten Unicode ausgeben;
   mehrfach ein-/auszoomen. Inhalte vor/nach Zoom vergleichen, auch im Verlauf.
   `stty size` vor/nach einem Zoomschritt prüfen; Prozess und Eingabe bleiben
   erhalten. Beim Umschalten zwischen klassisch/VT und beim Themenwechsel darf
   der lokale Zoom nicht verloren gehen. Globale Schriftwahl setzt ihn zurück.
3. Ein Vordergrundprogramm mit alternativer Ansicht/Maussteuerung (z.B. vim
   mit eingeschalteter Maus) verwenden. Eingaben bleiben beim Programm; kein
   ungewollter lokaler Zoom. Strg+Linksklick bei Bash/Readline und ShellDeck
   sowie normale Textmarkierung getrennt prüfen. Kein Befehl darf ausgeführt
   werden. Passwortschutz nicht mit realen Zugangsdaten testen.
4. F1, Einstellungen-Menü, nach Terminalschrift suchen; Sprachwechsel und
   Zoomzustand prüfen. Wiederholen unter Windows, macOS und eingebettet in
   VisualEdit, sobald die entsprechenden Umgebungen verfügbar sind.

## Prüfstatus

Entwicklungsumgebung Python 3.13.5 ohne PySide6 und pyte. Zwei gezielte
Testläufe: 215 bestanden/4 übersprungen sowie 282 bestanden/6 übersprungen
(zusätzlich 3 Subtests). Die Qt-Zoomtests sind Bestandteil des lokalen
Manifests, aber hier nicht ausgeführt. Technische Abnahme des neuen Stands
noch offen; keine Änderung am bestätigten 2.16.80-Anwendernachweis.
