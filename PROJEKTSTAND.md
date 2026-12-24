# ShellDeck – Projektstand und Entwicklungsübergabe

- **Stand der Einrichtung:** 23.12.2026
- **Projektkennung (PatchZipEinspieler):** `visual-edit-terminal`
- **Quellbasis für diese Dokumentationsserie:** `visual-edit-terminal_GIT_ZIP_20261223-065442.zip`
- **Versionsnachweis der Quellbasis:** 2.16.24 (version.txt im Export vom 23.12.2026); spätere Lieferungen bis 2.16.46 in der Dateibibliothek gefunden, lokale Installation nicht aus diesem Export beweisbar

## 1. Projektziel

Eigenständiges plattformübergreifendes Terminal und wiederverwendbares Terminal-Widget für VisualEdit. Vorhandene Terminal-Backends, Profile, Workspaces, Schnellbefehle und Hilfe erhalten.

## 2. Verbindliche Referenzen und projektspezifische Regeln

Die gemeinsamen Dateien `ENTWICKLUNGSREGELN.md` (Version 1.1) und
`PatchZipEinspieler_KI_Patchformat.md` (unverändertes Original vom 23.12.2026)
sowie die vorhandenen Projektanweisungen und diese Datei vollständig lesen.

- PySide6; `QAction` aus `PySide6.QtGui`. Terminal-Widget und eigenständige Anwendung getrennt halten; `src/main.py`, `src/shelldeck_terminal_widget.py` und bestehende AGENTS-Regeln beachten.
- Aktuelle Anwenderpriorität: zuerst vollständige Internationalisierung auf dieselben 22 Sprachen wie VisualEdit einschließlich integrierter Hilfe. Neue Texte und Hilfe danach immer in allen unterstützten Sprachen.
- Danach die vereinbarten Ziele in Reihenfolge fortsetzen (plattformübergreifende Cursorpositionierung, Befehlseditor, erweiterte Maus-/Terminalfunktionen; vollständige Reihenfolge aus aktueller Aufgabenliste abgleichen). Keine Rückkehr zu bereits abgenommenen Punkten ohne Anlass.
- Schnellbefehle, Profile und bestehende Terminalintegration nicht verschlechtern.

## 3. Nachweise und Grenzen des Ausgangsstands

Exportmanifest: HEAD `2ac7d97b46903f8f38946c4fe80539d048005d15`, Modus `worktree`, untracked eingeschlossen. `README.md`, `AGENTS.md`, `ENGINE_*`-Dokumente und `version.txt` als Quellreferenzen. Spätere 2.16.46-Lieferung ist keine Installationsbestätigung.

| Bereich | Status |
|---|---|
| Gemeinsame Entwicklungsreferenzen | 🟡 Mit Dokumentationsserie geliefert; lokale Installation erst nach Bestätigung |
| Funktionale Änderungen dieser Serie | Keine |
| Laufzeit-/Funktionsabnahme dieser Serie | ⚪ Nicht vorgesehen; reine Textdokumentation |
| Vollständiger Git-ZIP mit den neuen Referenzen | ⚪ Nach Installation und Export zu prüfen |
| Aktuell installierte globale Patchnummer / vollständige Aufgabenliste | Nicht verlässlich aus der vorliegenden Basis ableitbar; vor weiterer Funktionsserie abgleichen |

Die vorliegende Dokumentation ist eine initiale Übergabe, keine Bestätigung
sämtlicher Entwicklungsziele. Neuere bestätigte Anwenderergebnisse haben Vorrang.
Vorhandene detaillierte Ziele und Historien nicht ersetzen oder neu nummerieren.
Keine neue globale Patchnummer für diese organisatorische Einrichtung erfinden;
`001` im ZIP bezeichnet nur die interne Reihenfolge der Einrichtung.

## 4. Nächster Schritt im bisherigen Entwicklungsplan

Neueste lokale Version, zuletzt bestätigte Übersetzungs-/Hilfetests und vollständige Aufgabenliste abgleichen. I18n-Abschluss und praktische Hilfeabnahme vor weiteren Zielpunkten sichern.

## 5. Fortschreibung und Export

Diese Datei bei relevanten neuen Patchserien und bestätigten Abnahmen aktualisieren:
aktive Aufgabe, Quellbasis/Commit soweit bekannt, gelieferte und installierte
Patchnummern getrennt, echte Test-/Abnahmeergebnisse, verbleibende Punkte und
begründete Restaufwandsschätzung. Vor Chatwechsel auf Vollständigkeit prüfen.
Alle vier Referenzdateien sollen im vollständigen Git-ZIP enthalten sein; vorhandene
Sicherheitsfilter nicht umgehen. Falls Dateien fehlen, den Exportmodus, Git-Status
und Ausschlussgrund prüfen. Keine vertraulichen Daten oder lokalen Zugangsdaten aufnehmen.
