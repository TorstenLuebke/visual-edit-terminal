# PatchZipEinspieler – Patchformat für KI-Systeme (Manifest-Schema 1 und 2)

## Auftrag an die KI
Erzeuge einen tatsächlich anwendbaren Git-Unified-Diff auf Grundlage des
bereitgestellten aktuellen Quellstands. Liefere eine ZIP-Datei mit echten
`.patch`- oder `.diff`-Dateien, keine vollständige Projektkopie. Alternativ
ist eine einzelne `.patch`/`.diff` zulässig. Keine Markdown-Codezäune in
Patchdateien, keine Platzhalter, keine erfundenen Ausgangszeilen.

## Verbindlicher Aufbau
- UTF-8-Text, vollständige Diff-Hunks mit korrekten Zeilenzahlen und Kontext.
- Git-Pfade `a/relativer/pfad` und `b/relativer/pfad`, relativ zur Patch-Basis
  (bevorzugt Projektroot). Keine absoluten Pfade, Laufwerksbuchstaben,
  `..`, Symlinks oder Ziele außerhalb des Projekts.
- Neue Dateien: `new file mode 100644`, `--- /dev/null`, `+++ b/pfad`.
  Gelöschte Dateien: `deleted file mode 100644`, `--- a/pfad`, `+++ /dev/null`.
  Neue Dateien dürfen vorher nicht existieren. Nur Textänderungen liefern.
- Nummerierte Namen, z. B. `001_Korrektur.patch`, `002_Tests.patch`.
  Die App sortiert natürlich nach Dateinamen; abhängige Patches müssen
  in dieser Reihenfolge aufeinander aufbauen.
- ZIP bevorzugt ausschließlich nummerierte `.patch`/`.diff` und optional
  `patch_manifest.json` im Hauptverzeichnis; Prüfberichte separat liefern.
- Keine losen Ersatzdateien, Installationsskripte oder verschachtelten ZIPs.
  Neue Projektdateien sind durch Diff-Hunks anzulegen.
- Empfohlene Grenzen des Quellimports: ZIP höchstens 16 MiB,
  einzelner Patch 4 MiB, Patchdaten insgesamt 16 MiB,
  höchstens 40 Patches, höchstens 160 ZIP-Dateieinträge.

## Beispiel: vorhandene Datei ändern
```diff
diff --git a/src/value.py b/src/value.py
--- a/src/value.py
+++ b/src/value.py
@@ -1 +1 @@
-value = 1
+value = 2
```

## Beispiel: neue Datei erstellen
```diff
diff --git a/src/new.py b/src/new.py
new file mode 100644
--- /dev/null
+++ b/src/new.py
@@ -0,0 +1 @@
+value = 2
```

## Optional: nach dem Einspielen gezielt testen
Im ZIP-Stamm kann genau eine UTF-8-Datei `patch_manifest.json` liegen.
Sie ist NICHT erforderlich. `tests` darf vollständig fehlen. Alte ZIPs ohne Manifest bleiben nutzbar, erfordern aber eine ausdrückliche
Zielprojektbestätigung. Manifest-Schema 1 unterstützt gezielte pytest-Läufe
nach der Übernahme einer vollständig ausgewählten einzelnen ZIP-Serie.

```json
{
  "schema_version": 1,
  "project": "Beispielprojekt",
  "patch_series": "001-002",
  "tests": {
    "runner": "pytest",
    "environment": ".venv",
    "qt_offscreen": true,
    "timeout_seconds": 120,
    "expected_passed": 1,
    "files": ["tests/test_value.py"]
  }
}
```

- Pflicht: `schema_version` (1); falls `tests` vorhanden: `runner` (`pytest`)
  und `files` (1–100 eindeutige relative `.py`-Dateipfade ohne Leerzeichen,
  keine Optionen, Globs, absoluten oder verlinkten Pfade).
- `project` ist eine verbindliche optionale Zielprojektkennung: Ohne `project_id`
  muss sie dem Ordnernamen entsprechen (Groß-/Kleinschreibung und Trennzeichen
  werden normalisiert, z. B. VisualEdit = visual_edit). Bei Abweichung keine Installation.
- `project_id` ist eine optionale kanonische UUID aus der Projektdatei
  `.patchzip-project-id` (Werkzeuge → Projekt-ID anzeigen / anlegen). Bei Angabe
  muss diese ID exakt übereinstimmen, auch wenn der Projektordner umbenannt wurde.
  Niemals eine ID erfinden. Ältere PatchZipEinspieler-Versionen kennen dieses Feld nicht.
  Die ID ist keine Signatur und darf nicht durch Patches geändert werden.
- `patch_series` ist weiterhin eine optionale Bezeichnung. Für neue ZIPs möglichst
  `project` angeben, insbesondere bei reinen Dateineuanlagen. Gemischte Zielprojekte
  werden beim Zusammenfassen blockiert; Testpläne werden dabei nicht übernommen.
- `environment`: `.venv` (Standard) oder `venv`; muss bereits existieren.
- `qt_offscreen`: Boolean, Standard false. true setzt QT_QPA_PLATFORM=offscreen.
- `timeout_seconds`: Gesamtlaufzeit 1–3600 Sekunden, Standard 120.
- `expected_passed`: optional, nur wenn Anzahl wirklich bekannt ist;
  positive Ganzzahl, verglichen mit eindeutigen erfolgreichen JUnit-Testfällen
  (nicht zwingend identisch mit der Zahl der Haupttests bei Untertests).
- Keine unbekannten oder doppelten Schlüssel; Manifest maximal 64 KiB.
- Keine Shell-Befehle, frei wählbaren Executables, Argumentlisten, beliebigen
  Umgebungsvariablen oder automatischen Installationen im Manifest.
- Kein `source` nötig: die App verwendet `.venv/bin/python` unter Linux/macOS
  bzw. `.venv/Scripts/python.exe` unter Windows (oder entsprechend `venv`).
- Testdateien dürfen im Patch neu angelegt werden; sie müssen nach Anwendung
  vorhanden sein. Das Testprogramm läuft nur nach ausdrücklicher Bestätigung
  mit Benutzerrechten im Originalprojekt, ohne OS-Sandbox. Plugin-Autoload
  und geerbte PYTEST_ADDOPTS sind deaktiviert; HOME/XDG/Temp werden umgeleitet.
- Bei fehlenden/übersprungenen Tests, nicht eindeutigem JUnit-Bericht,
  falscher erwarteter Anzahl, Fehlern oder Timeout keine Testbestätigung.
- Bei Teilwahl oder zusammengefassten mehreren Quellen wird der Manifest-Test
  nicht ausgeführt. Stattdessen eine einzelne vollständige ZIP laden.
- Testfehler bedeuten nicht automatisch, dass der Patch nicht angewendet wurde.
  Die App protokolliert den Test getrennt; Rücknahme über vorhandene Sicherung.

## Manifest-Schema 2: Node.js/npm-Tests und Produktions-Build
Für Blockufer und andere Projekte mit Node-Test-Runner in `npm test`:

```json
{
  "schema_version": 2,
  "project": "Blockufer",
  "patch_series": "174",
  "tests": {"runner": "npm", "script": "test", "timeout_seconds": 180},
  "build": {"runner": "npm", "script": "build", "timeout_seconds": 180}
}
```

- Schema 1 bleibt unverändert für pytest. Schema 2 verlangt `tests` mit
  `runner: npm`, `script: test`; `build` ist optional mit `runner: npm`, `script: build`.
- `expected_passed` ist optional in `tests`, nur bei tatsächlich bekannter Anzahl.
  Die App erkennt eindeutige Node-Test-Runner-Zusammenfassungen (TAP/spec).
  Unbekannte, mehrdeutige oder unvollständige Ausgaben ergeben keine Bestätigung.
- `timeout_seconds` gilt je Schritt (1–3600 s). Build nur nach bestätigten Tests.
  Kein Build bei Fehler, Abbruch, übersprungenen Tests oder falscher Testanzahl.
- npm und vorhandene Projektabhängigkeiten müssen bereits installiert sein.
  Die App installiert nichts. npm-Skripte inklusive pre/post können beliebigen
  Code ausführen; Zustimmung gilt für beide angezeigten Schritte im Originalprojekt.
- Keine benutzerdefinierten Befehle, Argumente, Skriptnamen oder Umgebungsvariablen.
  Ergebnis und Dauer von Test und Build werden getrennt protokolliert.
- Automatische Angebote akzeptieren Patcharchive mit echten Diffs, optionalem
  Stamm-Manifest und README/CHANGELOG. Vollständige Git-/Quellarchive mit
  eingebetteten historischen Diffs werden nicht als Patch angeboten.

## Prüfung vor Lieferung
Erzeuge den Diff möglichst aus einem echten Git-Arbeitsstand, z. B. mit
`git diff --binary` (nur Textdateien; neue Dateien vorher mit `git add -N`
für den Diff sichtbar machen). Prüfe jede Patchdatei mit `git apply --check`
gegen den jeweils passenden Zwischenstand; anschließend in einer separaten
Kopie anwenden und die gesamte Serie prüfen. Keine Prüfergebnisse erfinden.
Nicht durch abgeschwächte Tests, leere Tests oder pauschale Dateiersetzung
scheinbaren Erfolg herstellen. Dokumentiere Voraussetzungen und offene Tests.
Die App prüft Patchpfade, Simulation, Transaktionssicherung und Zieldateien
unabhängig von den optionalen Tests. Ein grüner Test allein beweist nicht
alle Anwenderanforderungen.
