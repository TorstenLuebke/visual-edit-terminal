# Direkte zentrale Einstellungen – ShellDeck 2.16.117

## Bedienung

- Hauptmenü Einstellungen öffnet das Einstellungsfenster unmittelbar; auf einer nativen macOS-Menüleiste bleibt aus technischen Gründen ein einziger Öffnungseintrag im Menü.
- Linke Navigation: Allgemein, Erscheinungsbild, Standardeinstellungen, aktueller Tab, Registerkarten, Schnellbefehle, Tastenkürzel, Profile, Workspaces, KI und Systemintegration. Rechts stehen die tatsächlichen Formulare. Die Suche filtert Kategorien und Gruppenüberschriften; noch nicht geöffnete Seiten werden erst bei Bedarf erstellt.
- Anwenden oder OK übernimmt geänderte Formularwerte auf allen geöffneten Seiten; Abbrechen verwirft nicht angewandte Formularänderungen. Designänderungen verwenden einen getrennten Entwurf. Die bestehende Schnellbefehls-/Gruppenverwaltung sowie einzelne Verwaltungs-, System- und Tabaktionen sind bewusst unmittelbar wirksam. Gezielte Auswahl- und Bestätigungsdialoge bleiben für einzelne Operationen erhalten. Die unterschiedlichen Speicher bilden keine gemeinsame atomare Transaktion; bereits angewandte Änderungen können bei späterem Fehler bestehen bleiben.
- Die Schnellbefehlsverwaltung ist auch über die Schaltfläche in der Leiste erreichbar. Sie verwendet denselben Speicher und führt keine Befehle aus.

## Praktische Abnahme

1. Auf Einstellungen klicken, alle Kategorien öffnen; keine weiteren Einstellungsübersichten oder doppelten Standarddialoge für die eingebetteten Formulare. Suche testen (Treffer/kein Treffer).
2. In Allgemein Startbefehl ändern, in Erscheinungsbild Zoom ändern; zwischen Kategorien wechseln. Abbrechen: beide alten Werte erhalten. Neu öffnen, erneut ändern und Anwenden: beide übernommen, Fenster bleibt offen; Neustart prüfen.
3. Designfarbe ändern, Farbdialog abbrechen, anschließend zentrale Einstellungen abbrechen: ursprüngliches Design erhalten. Farbänderung anwenden und Neustart prüfen. Rücksetzen zunächst ohne Anwenden ausprobieren.
4. Sprachwechsel mit Anwenden; Deutsch, Persisch/Arabisch und eine weitere Sprache prüfen. Technische Pfade und Befehle bleiben LTR. Suche und Navigation bleiben bedienbar.
5. Schnellbefehle: Gruppe erstellen, mehrere Befehle zuweisen, Gruppe auflösen, bestehenden Befehl bearbeiten, Leiste ein-/ausblenden, Seitenwechsel. Keine Ausführung durch Verwaltung; Daten nach Neustart erhalten.
6. Tastenkürzel ändern, Konflikt ablehnen und Neustart prüfen. Tab-Vorschau und Farboption testen; bestehende Tab-Überwachung pro Tab unverändert.
7. Terminal-Standards, History-/Scrollback-Grenzen, Vorbefehl, Profile und Workspace-Optionen kontrollieren. Aktuellen Shell-/Enginewechsel nur in einem freien Testtab ausführen.
8. Hilfe (F1): neue Pfade für Einstellungen, Zoom und KI sowie Gruppenverwaltung prüfen.

## Prüfung und Grenzen

Die bisherige 68-Dateien-Manifest-Auswahl bleibt vollständig erhalten; drei Prüfdateien zu Hilfe/Design ergänzt. Container: kein PySide6/pyte, keine native GUI-Abnahme. Der unveränderte Bash-Abbruchtest scheitert sowohl auf 2.16.116 als auch auf 2.16.117 im Container; die vorherige Anwenderabnahme hatte keinen solchen Fehler. Nicht durch Abschwächen des Tests umgehen. Vollständige lokale Manifest- und Praxisabnahme erforderlich.
