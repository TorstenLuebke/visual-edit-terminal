# Schnellbefehlsgruppen (ShellDeck 2.16.109, Serie 081–085)

## Bedienung

- Bestehende Schnellbefehle bleiben unverändert und zunächst ungruppiert.
  Rechtsklick auf einen Button → Bearbeiten: im neuen Feld **Gruppe** einen
  vorhandenen oder neuen Namen wählen. Ein leeres Feld entfernt nur die
  Gruppenzuordnung. Die Gruppe entsteht mit ihrem ersten Befehl und verschwindet
  aus der Auswahl, wenn sie keinen Befehl mehr enthält.
- Die Lupe neben der Stecknadel öffnet den Filterdialog. Gruppe und Suchtext
  kombinierbar (Name, Befehl, Plattformvarianten und Gruppenname). „Alle Gruppen“
  und leere Suche stellen die bisherige Ansicht wieder her. Der Filter ist
  sitzungsbezogen; die Gruppenzuordnung der Befehle wird dauerhaft gespeichert.
  Der Filter ist keine Zugriffs- oder Ausführungssperre: vorhandene Tastenkürzel
  und die Befehlspalette bleiben auch für ausgeblendete Befehle wirksam.
- Ziehen sortiert sichtbare Einträge in ihren bisherigen Positionen; die
  ausgeblendeten Einträge und deren Nummern bleiben unverändert. Plus übernimmt
  eine gewählte Gruppe als Vorschlag; Minus ohne Auswahl betrifft nur einen
  sichtbaren Eintrag (bei leerer Liste keine Aktion).
- Im Filterdialog eine konkrete Gruppe (oder „Ohne Gruppe“) auswählen und
  **Gruppe exportieren…** wählen. Export umfasst die ganze Gruppe unabhängig
  vom Suchtext. JSON enthält Befehle/Varianten und Einstellungen, keine IDs
  oder Hotkeys. Nur vertrauenswürdige Empfänger wählen: Befehle können private
  Pfade oder Geheimnisse enthalten. Keine automatische Übertragung.
- **Gruppe importieren…** fügt nach Dateiwahl und Bestätigung eine Gruppe hinzu.
  Identische Gruppennamen werden zusammengeführt; vorhandene Einträge bleiben.
  Neue IDs, keine übernommenen Tastenkürzel, Bestätigung vor Ausführung aktiv,
  Vorbefehl und neuer Tab zunächst aus. Keine automatische Befehlsausführung.
  Ungültige Dateien, Steuerzeichen in Befehlen, zu große Dateien (256 KiB) oder
  Überschreitung der 250 Einträge werden abgelehnt; kein Teilimport.
- Rechtsklick → **In Befehlseditor übernehmen** lädt die für den aktuellen
  Shell-Typ aufgelöste Befehlsvorlage in den leeren Befehlseditor des aktiven
  Tabs. Der Vorbefehl-Haken wird aus der Vorlage übernommen. Keine Ausführung,
  kein neuer Tab; die normale bestätigte Editor-Ausführung bleibt zuständig.
  Bestehende Entwürfe, laufende Editor-Übergaben und aktive automatische
  Speicherung blockieren die Übernahme. Vorherigen Entwurf bei Bedarf speichern
  und verwerfen; automatische Speicherung dabei ausdrücklich deaktivieren.

## Praktische Abnahme unter Ubuntu/Bash

1. Zwei vorhandene Befehle einer neuen Gruppe „Projekt A“ zuordnen und einen
   anderen „Projekt B“. Vorhandene Befehle, Varianten und Hotkeys prüfen.
2. Mit der Lupe nach „Projekt A“ filtern, einen Suchbegriff eingeben und wieder
   auf „Alle Gruppen“ zurückwechseln. Nur sichtbare Einträge umsortieren; nach
   Rückkehr die ausgeblendeten Einträge kontrollieren. Minus bei leerem Filter
   darf keinen Befehl entfernen. Neustart: Gruppen bleiben, Filter startet frei.
3. Gruppe in eine neue JSON-Testdatei exportieren und importieren; Originale
   bleiben, Kopien verlangen Bestätigung und haben keine Tastenkürzel. Ein
   beschädigter JSON-Import muss ohne Änderung abgelehnt werden.
4. Einen ungefährlichen mehrzeiligen Schnellbefehl in den Befehlseditor laden
   (z. B. `printf 'A\\n'` und `printf 'B\\n'` auf getrennten Zeilen). Vor der
   manuellen Bestätigung darf das Terminal keine Ausgabe erzeugen. Einen
   vorhandenen Entwurf oder aktive automatische Speicherung nicht überschreiben.
5. Den normalen Schnellbefehlsaufruf im aktiven Tab und bei einem laufenden
   `sleep 30` prüfen. Bestehende Prozess-/Eingabeschutzmechanismen unverändert.
6. Sprachwechsel und Hilfecenter → Schnellbefehle prüfen; vor allem RTL und
   schmale Leiste. Keine GUI-/Windows-/macOS-Abnahme vorwegnehmen.

## Grenzen und nächste Arbeiten

Gruppen sind globale, manuell auswählbare Organisationsmerkmale. Eine automatische
Projekt-/Workspace-Zuordnung (einschließlich Gültigkeitsbereich der Hotkeys),
mehrere gleichzeitig ein-/ausklappbare Gruppen, Gruppen-Massenbearbeitung und
Rückübernahme eines Editorentwurfs als Schnellbefehl sind noch nicht umgesetzt.
Bereits vorhandene plattformspezifische Ausführungsmechanismen wurden bewusst
nicht umgebaut. Die Vorlagen bleiben auf der bestehenden sicheren Ausführungsroute.
