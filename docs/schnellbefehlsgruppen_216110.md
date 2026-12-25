# Schnellbefehlsgruppen – ShellDeck 2.16.110 (086–090)

## Bedienung

- Bestehende und neue Befehle ohne Zuordnung erscheinen automatisch in der festen
  Sammelgruppe **Ungruppiert**. Die interne Kennung bleibt leer, unabhängig von der
  Oberflächensprache. Bestehende IDs, Befehlsdaten und Hotkeys bleiben erhalten.
  Die Gruppenansicht ist standardmäßig aktiv (wenn noch keine Einstellung vorliegt).
  Die flache Liste kann weiterhin über die Lupe gewählt werden; diese Wahl bleibt
  nach einem Neustart erhalten. Gruppenüberschriften ein-/ausklappen durch Klick.
- Im Bearbeitungsdialog eine vorhandene Gruppe, Ungruppiert oder einen neuen
  Gruppennamen wählen. Ungruppiert bleibt global und ist nicht umbenennbar,
  auflösbar oder an einen Projektordner bindbar. Sie erscheint bei vorhandenen
  unzugeordneten Befehlen. Keine automatische Löschung solcher Befehle.
- Rechtsklick auf eine benannte Gruppenüberschrift oder Lupe → Gruppe verwalten:
  Name ändern, Projektordner wählen/lösen, Gruppe auflösen. Auflösen verschiebt
  alle Befehle nach Ungruppiert, statt sie zu löschen; IDs und Hotkeys bleiben.
  Namenskonflikte werden abgelehnt. Leere benannte Gruppen verschwinden.
- Die automatische Projektfilterung ist unabhängig und zunächst ausgeschaltet.
  Nach Aktivierung bleiben globale Gruppen sichtbar; gebundene Gruppen erscheinen
  im passenden Projektordner und dessen Unterordnern. Es werden nur ausdrücklich
  gewählte lokale Projektpfade verwendet. Unter Linux wird der lokale Shell-cwd
  ermittelt, bei anderen Plattformen der erfasste Tab-Ordner. Unbekannte Ordner
  werden bei Projektbindungen nicht als passend gewertet. Projektgebundene
  Schnellbefehle und ihre Hotkeys werden auch bei deaktiviertem Filter im falschen
  Ordner abgelehnt; kein neuer Tab für solche Befehle. Dies ist ein Bedienungsschutz,
  keine Sicherheits-Sandbox und keine Fernrechner-/SSH-Kontexterkennung.
- Projektordnerbindungen bleiben in den lokalen Einstellungen; Gruppenexport
  überträgt keine Ordnerbindung oder Hotkeys. Nur vertrauenswürdige Befehle
  importieren. Ausblenden/Einklappen ist keine Hotkey-Deaktivierung.
- Seit 2.16.112 ist Drag-and-drop auch in der Gruppenansicht verfügbar.
  Befehl auf obere/untere Hälfte eines anderen Befehls ziehen, um ihn davor/dahinter
  einzufügen. Auf eine Gruppenüberschrift ziehen, um ihn ans Ende zu verschieben,
  auch bei eingeklappter Zielgruppe. Bei einer Suche werden innerhalb der Gruppe
  nur sichtbare Plätze umsortiert. Gruppenwechsel nur bei identischer Projektbindung
  (auch zwei globale Gruppen); andernfalls die Gruppe im Bearbeitungsdialog ändern.
  Ein Ziehvorgang führt keinen Befehl aus, auch bei Abbruch. Die flache Liste bleibt
  weiterhin sortierbar. IDs, Hotkeys und Befehlsinhalte bleiben erhalten.
- Im Befehlseditor **Als Schnellbefehl speichern…** anklicken. Den Namen, die
  Gruppe und die Einstellungen bestätigen. Der Entwurf wird kopiert, nicht
  ausgeführt und nicht verändert. Eine vorhandene Entwurfsdatei bleibt unverändert.
  Bestätigung vor Ausführung ist beim neuen Schnellbefehl vorgeschlagen.
  Aktive automatische Entwurfsspeicherung wird dadurch nicht umgeschaltet.

## Praktische Abnahme

1. Nach Upgrade ohne Gruppeneinstellung: alle bislang unzugeordneten Befehle
   stehen unter Ungruppiert. Überschrift ein-/ausklappen; nichts ausführen.
   Einen neuen Befehl ohne Gruppenzuweisung anlegen. Gruppe nach Sprachwechsel
   und Neustart kontrollieren; explizit flache Ansicht wählen und neu starten.
2. Eine Testgruppe umbenennen, dabei Konfliktnamen prüfen. Gruppe auflösen;
   Befehle müssen in Ungruppiert erscheinen, Hotkeys unverändert. Auch Export
   und Import von Ungruppiert prüfen.
3. Zwei Testgruppen an zwei ausdrücklich gewählte Ordner binden. Mit der Lupe
   automatische Projektfilterung aktivieren. Tabs bzw. `cd` zwischen Ordnern
   und Unterordnern wechseln. Globale Befehle bleiben sichtbar. Ein gebundener
   harmloser Testbefehl bzw. sein Hotkey im falschen Ordner muss abgelehnt werden,
   auch bei ausgeschaltetem Filter. Projektbindung wieder lösen.
4. Mehrzeiligen Entwurf mit Unicode und Einrückungen als Schnellbefehl speichern.
   Entwurf unverändert, keine Ausführung, kein neuer Tab. Den neuen Befehl über
   die Bearbeitungsmaske prüfen. Abbrechen darf keine Kopie erzeugen.
5. Nach Neustart Gruppenzuordnungen, Projektbindungen, eingeklappte Gruppen und
   Ansicht prüfen. Sprachwechsel und F1-Hilfe (Schnellbefehle) kontrollieren.

Native Plattformabnahmen Windows/macOS und tatsächliche Leistungsprüfung sind
nicht Bestandteil der lokalen containerbasierten Tests. Die Gruppenansicht
und automatische Kontextabfrage brauchen keine zusätzlichen Bibliotheken.

## Erweiterung 2.16.111 (091–092): verstellbare Leistenbreite

- Am inneren Rand der geöffneten Schnellbefehlsleiste die schmale Griffkante
  mit der linken Maustaste ziehen. Der Mauszeiger wird zum horizontalen
  Größenänderungszeiger. Breiter und schmaler ziehen; loslassen speichert die
  Breite (84–600 logische Pixel) in den bestehenden Schnellbefehlseinstellungen.
- Normal- und Kompaktansicht speichern ihre Breite unabhängig voneinander.
  Die bisherigen Standardbreiten 150/94 bleiben ohne gespeicherte Werte erhalten.
  Auto-Hide klappt weiterhin auf 27 Pixel ein und stellt die gewählte Breite
  beim Öffnen wieder her. Kein Speichern bei bloßen Fenstergrößenänderungen.
- Die horizontale Scrollleiste entfällt; lange Namen werden bei Platzmangel
  gekürzt. Gruppenüberschriften behalten den vollständigen Namen im Tooltip.
  Hover-Kontrast nutzt die passende Highlight-Vorder- und Hintergrundfarbe.
- Abnahme: Leiste links/rechts breiter und schmaler ziehen; mit langen Namen,
  ein- und ausgeklappten Gruppen, Kompaktmodus, Auto-Hide und Neustart prüfen.
  Während einer laufenden Terminalaufgabe ziehen, danach Ausgabe/Scrollback
  prüfen. In einer RTL-Sprache die innere Griffkante und den Tooltip prüfen.
  Es dürfen weder Schnellbefehle ausgeführt noch Einstellungen für Befehle
  und Gruppen verändert werden.
- Die GUI-Regression verwendet das tatsächliche Dock mit Qt-Mausereignissen
  und einem QTextEdit als Kontrollwidget; sie ersetzt nicht die native
  PTY-/ConPTY-/Window-System-Abnahme.

## Erweiterung 2.16.112 (093–094): Drag-and-drop in der Gruppenansicht

- Harmlosen Testbefehl innerhalb von Ungruppiert nach oben und unten ziehen.
  Danach auf eine eingeklappte globale Testgruppe ziehen und die Gruppe öffnen.
  Zurück nach Ungruppiert ziehen, sofern die Überschrift vorhanden ist.
- Bei aktiver Suche prüfen, dass ausgeblendete Befehle nicht verloren gehen.
  Bei unterschiedlicher Projektbindung wird das Ziehen abgelehnt; Zuordnung
  bei Bedarf bewusst im Bearbeitungsdialog ändern. Leere benannte Gruppen
  verschwinden wie bisher; die feste Sammelgruppe erscheint bei unzugeordneten
  Befehlen. Die Überschriftenreihenfolge ergibt sich weiterhin aus dem ersten
  Vorkommen der Befehle in der gespeicherten Liste.
- Ziehen abbrechen oder außerhalb der Liste loslassen: keine Ausführung und
  keine Änderung an den Befehlsdaten. Erst ein neuer normaler Klick führt den
  Testbefehl aus. Auch die flache Ansicht und die eingestellte Breite prüfen.
- Neustart: Reihenfolge, Zuordnung, Tastenkürzel und Breite kontrollieren.
  Qt-Tests simulieren die Drag-Ereignisse; den echten nativen Maus-Ziehvorgang
  auf dem Zielsystem zusätzlich prüfen.
