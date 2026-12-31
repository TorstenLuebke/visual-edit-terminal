# Farbige Tab-Miniaturvorschau (2.16.115)

1. Ansicht → Tab-Miniaturvorschau aktivieren. Mit Maus über einen inaktiven Tab fahren: Vorschau mit Rahmen, ohne Tabwechsel.
2. Ansicht → Tab-Miniaturvorschau in Farbe aktivieren. In einem Tab `htop` oder `printf '\033[31;47mRot auf Weiß\033[0m\n'` ausführen. Beim Überfahren sollen Vorder- und Hintergrundfarben sichtbar sein. Die Miniatur bleibt eine begrenzte Textansicht, keine pixelgenaue Kopie. Auch klassischen Textmodus prüfen.
3. Farbe ausschalten: Textminiatur ohne Terminalfarben, Rahmen bleibt. Vorschau ganz ausschalten: kein Popup. Neustart: gespeicherte Einstellung wiederherstellen.
4. Schnellbefehl bearbeiten: alle Kontrollfelder mit sichtbarem Rand, aktivierte Felder blau. Direkt unter Ziel die Option „Ausgabe vor Ausführung bereinigen (clear/cls)“ anklicken. Speichern und mit einem harmlosen Befehl wie `pwd` prüfen; alten Vorbefehl für den Vergleich deaktivieren. Bei belegtem Ziel darf keine zusätzliche Ausführung oder Bereinigung stattfinden.
5. Leistungsprüfung bei vielen Tabs mit deaktivierter Vorschau, Text- und Farbmodus getrennt; tatsächliche CPU-/RAM-Messung am Zielsystem erforderlich. Farbmodus verarbeitet keine Inhalte außerhalb der aktiven Mouseover-Vorschau.
