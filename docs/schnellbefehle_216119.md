# Praktische Abnahme – ShellDeck 2.16.119

1. Neustart. Gruppen- und Befehlsfarben über Kontextmenü und Verwaltung einstellen. Hintergrund und Text getrennt prüfen; ohne Textfarbe automatischer Kontrast. In der Leiste und Verwaltung auf sichtbare Übereinstimmung achten, auch bei Auswahl und Hover. Symbole, Rücksetzen und Neustart prüfen.
2. Automatische Farben: nur Gruppen, nur Befehle, beide; alle drei Paletten; mit und ohne Überschreiben. Abbrechen darf nichts speichern, OK aktualisiert die Leiste. Vorhandene Befehlsdaten und Zielprofile bleiben erhalten. Alle vier Dockpositionen, helle/dunkle Designs und RTL prüfen.
3. Einstellungen → Tastenkürzel: etwa Hilfe von F1 auf F6 legen, F8 für Leiste freigeben, F1 dem Befehlseditor zuweisen. Bekannte Systemkonflikte (Alt+Tab, Alt+F4, unter Linux Ctrl+Alt+F3) und doppelte Belegungen ablehnen. Alt+Tab wird ggf. schon vom Desktop abgefangen. Keine absichtliche Ausführung eines Systemkürzels nötig. Nach Neustart erneut prüfen.
4. F1/F8 und weitere zugeordnete Funktionstasten bei htop oder einem anderen VT-Vollbildprogramm prüfen: Terminalprogramm hat Vorrang. Strg+C und normale Shell-Eingabe unverändert. Hilfe in allen 22 Sprachen aktualisiert; native Sprach- und Übersetzungsqualität separat prüfen.
5. Automatische Gruppierung ist für die nächste Serie vorgesehen, nicht Bestandteil dieser Lieferung.

Containergrenzen: PySide6 und pyte fehlen. Breite Regression 1482 bestanden, 11 Untertests bestanden, 208 übersprungen, 1 bekannter Bash-Abbruchfehler, auch auf unveränderter Vorbasis reproduziert. Lokale Manifestprüfung erforderlich; keine native Plattformfreigabe.
