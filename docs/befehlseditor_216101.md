# Befehlseditor – ShellDeck 2.16.101

## Benutzung

- Ansicht → Befehlseditor… oder Kontextmenü im Terminal / auf dem Tab.
- Jeder Tab hat einen eigenen, erst bei Bedarf erzeugten Editor. Schließen des
  Editorbereichs blendet ihn aus; beim erneuten Öffnen ist der Entwurf erhalten.
- Enter fügt eine neue Zeile ein, Tab bleibt Teil des Textes. Rückgängig,
  Wiederholen, Ausschneiden, Kopieren und Einfügen entsprechen einem Texteditor.
  Kopieren ohne Auswahl kopiert den gesamten Entwurf.
- Ab 2.16.102 folgt das Kontextmenü im Entwurf der gewählten ShellDeck-Sprache.
  Es verwendet Standardtastenkürzel; Kopieren im Kontextmenü setzt eine Auswahl
  voraus, Auswahl löschen entfernt nur den markierten Text.
- Entwurf laden und Speichern verwenden explizit gewählte UTF-8-Dateien (LF,
  maximal 256 KiB). Ab 2.16.103 steht direkt neben Speichern die standardmäßig
  ausgeschaltete Checkbox Automatisch speichern. Aktivieren öffnet die
  Dateiauswahl und speichert den aktuellen Entwurf in die ausdrücklich gewählte
  Datei. Änderungen werden nach 750 ms Ruhe atomar gespeichert; beim regulären
  Tab-/Workspace-/Programmabschluss erfolgt eine letzte Speicherung. Ausschalten
  beendet die automatische Speicherung ohne Löschung der Datei. Laden oder
  Verwerfen schaltet sie ebenfalls aus. Bei Schreibfehlern oder erkannten externen
  Dateiänderungen wird sie deaktiviert; der Entwurf bleibt im Editor und kann
  manuell gespeichert werden. Die Konfliktprüfung ist kein Prozess-Dateilock;
  nicht mehrere Editoren gleichzeitig auf dieselbe Datei richten. Nach einem
  Neustart die Datei manuell laden und bei Bedarf neu aktivieren. Keine
  Speicherung in Profilen, Workspaces oder Sitzungsdaten, keine automatische
  Wiederherstellung. Keine Passwörter in Entwürfe schreiben.
  Tab schließen, Workspace wechseln oder App verlassen: ungespeicherte
  Entwürfe müssen vor dem Verwerfen bestätigt werden.
- Ins Terminal übernehmen bereitet die Eingabe vor, führt sie nicht aus.
  Manuelles Enter im Terminal behält dessen normale Vorbefehlseinstellung.
- Ausführen erfordert eine Bestätigung; die optionale Checkbox übernimmt den
  aktuell aktivierten Vorbefehl als ersten Teil desselben Befehlsblocks. Der
  Vorbefehl läuft nicht zusätzlich über das normale Enter-Makro. Ohne Checkbox
  wird auch ein global aktivierter Vorbefehl für diese direkte Ausführung nicht
  verwendet. Der Befehlsentwurf bleibt nach Übergabe erhalten.

## Sicherheitsgrenzen und unterstützte Backends

Direkte VT-Übergabe und bestätigte Ausführung verwenden die neue, private
Readline-Brücke einer lokal laufenden, freien ShellDeck-Bash mit POSIX-PTY und
VT-Modell. Voraussetzung sind das erkannte ShellDeck-Prompt, das
Bereitschaftsmerkmal der neuen Bash-Startdatei, leere Eingabe, kein laufender
Vordergrundprozess, keine anderen ausstehenden Eingaben, kein Scrollback oder
alternativer Bildschirm. Bestehende Bash nach dem Update neu starten.

Der vorbereitete Text wird aus einer privaten Anforderungsdatei unverändert in
Readline eingesetzt. LF, Einrückungen und Unicode werden beibehalten, außer
explizit normalisierten Zeilenenden. Eine Übernahme ist kein Ausführungsbefehl.
Direktes Ausführen prüft danach noch einmal den tatsächlichen vollständigen
Readline-Puffer und dessen Endposition. Nur auf die passende Bestätigung und
erneute Leerlaufprüfung folgt die private Accept-Line-Taste. Ein fehlender oder
falscher ACK, ein Prozesswechsel, eine weitere Terminalsendeaktion oder ein
Timeout verhindert das weitere automatische Bestätigen. Strg+C im Terminal
bricht eine ausstehende Übergabe ab. Vorbereitetes, nicht ausgeführtes Material
kann dabei noch im Terminal stehen; vor manuellem Enter prüfen bzw. verwerfen.
Während des kurzen Übergabevorgangs keine weiteren Terminaleingaben vornehmen.

Der klassische Eingabebereich unterstützt ausschließlich die sichtbare
Übernahme ohne Schreiben an stdin, sofern er verfügbar, frei und leer ist.
Die direkte Ausführung wird dort nicht unterstützt. Bei weiteren Shells/Backends
stehen Editor, Kopieren und Dateiübertragung als Benutzeraktion zur Verfügung;
keine ungesicherte automatische Mehrzeilen-Einspeisung in fremde Shells. Die
Übergabe in ein klassisches Eingabefeld und dessen normale spätere Ausführung
sind nicht mit der exakten Bash-Readline-Blockübertragung gleichzusetzen.
Windows-ConPTY, weitere Shells, macOS und weitere Native-Adapter separat abnehmen.

Datei- und Übergabegrößen: 256 KiB bzw. 64 KiB UTF-8. Nicht zugelassene
Steuerzeichen werden abgewiesen. Die Anzeige »Ausführungsanforderung gesendet«
ist keine Aussage über den Exitcode des Befehls. Öffnen des Editors kann wie
jede Layoutänderung die verfügbare Terminalhöhe und PTY-Größe verändern.

## Praktische Abnahme

1. Zwei Bash-VT-Tabs öffnen. Im ersten Editor einen mehrzeiligen Entwurf mit
   Unicode, Leerzeilen und Einrückungen vorbereiten; Enter darf nicht ausführen.
2. Zwischen Tabs wechseln, Editor schließen und wieder öffnen. Entwürfe müssen
   getrennt und erhalten bleiben. Rückgängig/Wiederholen, Zwischenablage und
   explizites Speichern/Laden prüfen.
3. Vorbefehl im Editor abwählen. Übernehmen wählen, Terminalinhalt prüfen;
   der Block darf nicht ausgeführt werden. Mit Strg+C im Terminal verwerfen.
4. Ausführen wählen, Bestätigung zuerst ablehnen und danach bestätigen;
   nur im zugehörigen Tab darf eine Ausgabe entstehen. Optionalen Vorbefehl
   separat mit einem harmlosen Export testen.
5. In einem Tab `sleep 30` starten und währenddessen direkte Ausführung aus
   dessen Editor anfordern: sie muss abgelehnt werden. Anschließend wie gewohnt
   mit Strg+C abbrechen. Entwurf muss erhalten bleiben.
6. In einem anderen Tab ungespeicherten Entwurf anlegen und Schließen ablehnen.
   Tab und Entwurf müssen erhalten bleiben. Bei laufender Übergabe dürfen
   neue Eingaben nicht mit dem bestätigten Block vermischt werden.
7. Hilfe unter Ansicht-Menü, Sprachwechsel und Layouts prüfen. Weitere Shells
   nur im dokumentierten Umfang prüfen; keine produktiven Prozesse verwenden.

8. Automatisch speichern neben Speichern aktivieren, eine neue Testdatei wählen,
   Entwurf ändern und eine Sekunde warten. Inhalt in externem Editor prüfen.
   In einem zweiten Tab darf ohne Aktivierung keine Datei entstehen. Deaktivieren,
   erneut ändern, prüfen dass die Datei unverändert ist. Erneut aktivieren und
   Datei extern ändern: nächster automatischer Speicherversuch muss stoppen,
   externe Datei und aktuellen Entwurf erhalten. Nach Neustart Datei manuell laden.
9. Prozessschutz mit `sleep 30` (kein produktiver Prozess) in einem Bash-Tab:
   Übernehmen und Ausführen müssen beide ablehnen; anschließend Strg+C.
   Weitere native Shells ohne verifizierte Brücke: kein automatisches Senden;
   Kopieren/Datei und klassisches sichtbares Vorbereiten bleiben möglich.

## Bestätigte Abschlussabnahme (2.16.103, 25.12.2026)

- Lokale Manifestprüfung: 46 Testdateien, 1013 bestanden, 0 fehlgeschlagen,
  0 Testfehler, 0 übersprungen, 23,89 s; Installation und SHA-256 bestanden.
- Anwender bestätigt automatische Speicherung, Abschalten ohne weitere
  Dateiänderung, unabhängige Tab-Einstellungen und Ablehnung der Ausführung
  während `sleep 30` bei erhaltenem Entwurf. Die früheren praktischen
  Editor- und Kontextmenüabnahmen bleiben gültig.
- Ziel 3 ist im vereinbarten Ubuntu-/Bash-Umfang abgeschlossen. Weitere native
  Shell-Adapter und Plattformabnahmen bleiben gesondert offen. Die oben
  genannten zusätzlichen manuellen Sonderfallprüfungen sind nicht pauschal
  als ausgeführt zu werten. Patch 059 ändert nur die Dokumentation.
