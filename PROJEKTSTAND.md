# ShellDeck – aktueller Projektstand vom 24.12.2026

Quellbasis: `visual-edit-terminal_GIT_ZIP_20261224-074525.zip`,
HEAD `565ac759adb4564bfc684f76793499e791028a3c`, worktree mit untracked,
386 SHA-256-Dateinachweise korrekt, keine dokumentierten Ausschlüsse.
Fortgeschrieben durch die lokal bestätigt installierten Serien 2.16.62 bis
2.16.79 (jeweils 001–002). Keine weiteren lokalen Änderungen bekannt;
aktueller lokaler Git-HEAD nicht geprüft.

Letzte bestätigte Anwenderabnahme: 2.16.79, 62 Manifest-Testdateien,
1867 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 87,05 s.
Patchinstallation und SHA-256-Integrität bestanden.
Vorherige Anwenderabnahme: 2.16.78, 61 Manifest-Testdateien,
1818 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 88,71 s.
Patchinstallation und SHA-256-Integrität bestanden.
Vorherige Anwenderabnahme: 2.16.77, 59 Manifest-Testdateien,
1768 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 79,02 s.
Patchinstallation und SHA-256-Integrität bestanden.
Vorherige Anwenderabnahme: 2.16.76, 57 Manifest-Testdateien,
1738 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 78,19 s.
Patchinstallation und SHA-256-Integrität bestanden.
Vorherige Anwenderabnahme: 2.16.75, 54 Manifest-Testdateien,
1576 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 91,83 s.
Patchinstallation und SHA-256-Integrität bestanden.
Vorherige Anwenderabnahme: 2.16.74, 53 Manifest-Testdateien,
1530 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 75,96 s.
Patchinstallation und SHA-256-Integrität bestanden.
Vorherige Anwenderabnahme: 2.16.73, 50 Manifest-Testdateien,
1460 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 66,76 s.
Patchinstallation und SHA-256-Integrität bestanden.
Vorherige Anwenderabnahme: 2.16.72, 48 Manifest-Testdateien,
1387 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 65,64 s.
Patchinstallation und SHA-256-Integrität bestanden.
Vorherige Anwenderabnahme: 2.16.71, 37 Manifest-Testdateien,
1098 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 61,69 s.
Patchinstallation und SHA-256-Integrität bestanden.
Vorherige Anwenderabnahme: 2.16.70, 36 Manifest-Testdateien,
997 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 61,87 s.
Patchinstallation und SHA-256-Integrität bestanden.
Vorherige Anwenderabnahme: 2.16.69, 31 Manifest-Testdateien,
809 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 53,30 s.
Patchinstallation und SHA-256-Integrität bestanden.
Vorherige Anwenderabnahme: 2.16.67, 22 Manifest-Testdateien,
633 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 29,65 s.
Patchinstallation und SHA-256-Integrität bestanden.
Vorherige Anwenderabnahme: 2.16.66, 16 Manifest-Testdateien,
435 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 17,07 s.
Patchinstallation und SHA-256-Integrität bestanden. Native Windows-Abnahme
weiterhin offen. Vorherige Anwenderabnahme: 2.16.65, 12 Manifest-Testdateien,
271 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 15,86 s.
Patchinstallation und SHA-256-Integrität bestanden. Sichtprüfung: arabische
und persische Terminal-Kontextmenüs sind rechtsbündig, technische Tastenkürzel
und sichtbare Terminalausrichtung bleiben erhalten. Frühere Abnahmen:
2.16.63: 258 bestanden, 15,55 s; 2.16.62: 322 bestanden, 11,93 s;
2.16.61: 1185 bestanden, 66,44 s; jeweils 0 Fehler/Skip.
2.16.64 war installiert, aber zwei RTL-Bildtests scheiterten am freigegebenen
QFont (267 bestanden, 2 fehlgeschlagen, 14,51 s). 2.16.65 korrigierte die
Objektlebensdauer und bestand anschließend die Anwenderprüfung.

Bestätigt installierter Stand 2.16.66: erster Oberflächenaudit-Durchgang (99 produktive
Python-Dateien, 972 erkannte Textargumente, 89 direkte Literale, 465 direkte
Übersetzungsaufrufe, 418 weitere Ausdrücke). Dokumentation und reproduzierbares
Inventar: `docs/i18n_surface_audit.md`, `tools/audit_i18n_surface.py`.
Windows-Explorer-Beschriftung bei ausdrücklicher Installation in ShellDeck in
allen 22 Sprachen; lesende Statusprüfung, keine Registry-Schreibzugriffe bei
Sprachwechsel. Registry-Schlüssel, Icons, Befehle unverändert. Vollständiges
Systemintegrationskapitel und Sprachkapitel in 22 Sprachen aktualisiert,
Quell-Digest nachgeführt. Keine neuen Abhängigkeiten. Installations- und
Windows-Laufzeitabnahme noch offen. Inno-Setup-Include weiterhin deutsch.

Bestätigt installierter und per Manifest geprüfter Stand 2.16.67: 11 zusätzliche Prozess-/Restore-Schlüssel in
allen 22 Sprachen, Wiederverwendung des vorhandenen Prozessstatus, ergänzter
Sprachhilfetext; keine Änderung der Shell-Befehle oder Erkennungsregeln.
Audit um Ausgaben und indirekte Antwortmodus-Texte erweitert (100 Dateien,
1.015 Fundstellen). Vorhandene Tests beibehalten, fehlende translate-Abhängigkeit
im älteren AST-Prompt-Test ergänzt. Lokale Installation und Manifest-Abnahme bestätigt.

Bestätigt installierter Stand 2.16.68 (Regression anschließend mit 2.16.69 bestanden): 14 zusätzliche Start-/Backend-/Shell-
Diagnoseschlüssel in 22 Sprachen, Sprachhilfe erweitert. CLI-Argumente,
Prozesssteuerung, Exitcodes und native Fehlerdetails unverändert. Audit
erfasst gepufferte Terminalmeldungen; 101 Dateien, 1.032 Fundstellen.
Gezielte Entwicklungstests: 239 bestanden und 10 Untertests bestanden.
Zusätzlicher Lauf mit PTY-Lebensdauertests nicht abgeschlossen (Zeitlimit),
PySide6/pyte fehlen in der Entwicklungsprüfumgebung. Anwenderprüfung: Patchinstallation bestätigt, 31 Manifest-Testdateien,
808 bestanden, 1 fehlgeschlagen, 10 Untertests bestanden, keine Testfehler
oder übersprungenen Tests, 48,80 s. Der fehlgeschlagene statische Test
erfasst shelldeck_cli.py nicht; beide CLI-Schlüssel werden dort tatsächlich
übersetzt. Die funktionalen CLI-Tests für alle 22 Sprachen bestanden.

Bestätigt installierter und per Manifest geprüfter Korrekturstand 2.16.69: CLI-Modul in die bestehende strenge
Schlüsselverwendungsprüfung aufgenommen, keine Änderung der Assertions,
Produktionslogik oder Übersetzungen. Fehler auf 2.16.68 reproduziert;
170 gezielte Tests bestanden. Negativkontrolle: vorübergehend entfernter
CLI-Übersetzungsaufruf wurde weiterhin erkannt und anschließend wiederhergestellt.
Vollständige lokale Manifest-Abnahme (31 Testdateien) für 2.16.69 bestätigt.

Gelieferter Stand 2.16.70: Vor-Qt-Startfehler liest dieselbe gespeicherte
Sprache wie das Hauptfenster, ohne das Sprachprofil zu verändern. Meldung
beim Überspringen eines auf ShellDeck selbst gerichteten Startbefehls
lokalisiert; Schutzlogik und originale Befehle unverändert. Zwei neue
Schlüssel je Sprache (782 insgesamt, 17.204 Katalogwerte); Sprachhilfe in
allen 22 Sprachen ergänzt. Sechs bisher direkte QMessageBox-Aufrufe auf
vorhandene lokalisierte Warn-/Informationsdialoge umgestellt, mit expliziter
RTL-Ausrichtung und Klartextdarstellung. Native Dateiauswahl bleibt beim
Betriebssystem. Gezielte Entwicklungstests: 394 bestanden, 5 Qt-abhängige
Tests übersprungen (PySide6 fehlt). Vollständige lokale Manifest-Abnahme durch Anwender bestätigt (siehe oben).
Native Laufzeit-/Paketierungsabnahmen noch offen.

Bestätigt installierter und per Manifest geprüfter Stand 2.16.71: 22 Sprachfassungen für Linux-Desktop-Metadaten,
Starterfehler und ShellDeck-eigene Windows-Setup-/Explorer-Texte. Externe
Setup-Hauptskripte, Assistenten-Sprachdateien, Kompiler-Pro-Konfiguration
und tatsächliche Pakete nicht im Export. Inno-Include verwendet aktive
Setup-Sprache (6.3+); Linux verwendet Systemlocale. Unveränderte technischen
Pfade, Argumente, Registry-Aufgaben und Maintainer-Skripte. Keine neuen
Drittkomponenten. Weitere direkte Batch-Warnung lokalisiert (bestehender
Schlüssel, Sperre unverändert). Sprachhilfe vollständig ergänzt. Gezielte
Entwicklungstests 417 bestanden, 2 Qt-Tests übersprungen; keine native
Installer-Kompilierung. Lokale Manifest-Abnahme bestätigt (siehe oben).

Bestätigt installierter und per Manifest geprüfter Stand 2.16.72: aktueller Einleitungstext der Sprachhilfe in allen
22 Sprachen; bisherige Folgeabschnitte unverändert. Strukturfehler bei
Handbuchübersetzungen führen wie fehlende/veraltete Übersetzungen zum
vollständigen gekennzeichneten Original. Neue Tests vergleichen 782 UI- und
25 Hilfe-UI-Schlüssel je Sprache einschließlich Formatangaben und Konversionen,
98 technische Inline-Beispiele und 17 explizite Menü-/Bedienbeschriftungen
pro Sprache. 32 Handbuchkapitel und 13 Programmhilfen weiterhin vollständig.
Audit ergänzt Hinweise auf verschachtelte Übersetzungsaufrufe und direkte
Textfragmente in Ausdrücken; keine pauschale Klassifikation als Fehler.
Gezielte Tests: 506 bestanden, 2 Qt-Tests übersprungen. Lokale Manifest-Abnahme bestätigt (siehe oben).

Bestätigt installierter und per Manifest geprüfter Stand 2.16.73: sieben neue Schlüssel je Sprache für die
Befehlsdetails, Tooltips und den Vorbefehlsmarker (789 Schlüssel, 17.358
UI-Katalogwerte). Statusanzeige verwendet bestehende Verlaufsschlüssel;
unbekannte Statuswerte, gespeicherte Kennungen, Befehle, Pfade, Exitcodes
und Prozessausgaben bleiben unverändert. Gemeinsame Detailformatierung
für Tooltip und kopierte Details; bestehende Fehlerpriorität des Tooltips
bleibt erhalten. Bestehende Tabellenzeilen werden beim Sprachwechsel
aktualisiert. Sprachhilfe in allen 22 Sprachen ergänzt. 109 gezielte Tests
bestanden, einschließlich der strengen Katalogprüfung und Versionstests;
breiterer Lauf erreichte Zeitlimit, keine GUI-Abnahme hier (PySide6 fehlt).
Lokale Manifest-Abnahme bestätigt (siehe oben).

Bestätigt installierter und per Manifest geprüfter Stand 2.16.74: zwei weitere Schlüssel je Sprache für den direkt
gezeichneten VT-Fallback bei fehlendem pyte und die Fehlerausgabe beim
Fehlschlag der optionalen Startaufzeichnung. Originale Fehlerdetails,
Aufzeichnungszustand und Terminalmodell unverändert; Fallback wird beim
Sprachwechsel neu gezeichnet. Sprachhilfe in allen 22 Sprachen ergänzt.
Audit erfasst nun auch häufige drawText-Aufrufe und print mit explizitem
sys.stderr. 105 produktive Python-Dateien, 1.038 Fundstellen, 791 UI-Schlüssel
je Sprache (17.402 Werte). Gezielte Tests: 407 bestanden, 6 Qt-abhängige
Tests übersprungen. Lokale Manifest-Abnahme bestätigt (siehe oben);
native Plattformabnahmen bleiben offen.

Bestätigt installierter und per Manifest geprüfter Stand 2.16.75: drei weitere UI-Schlüssel je Sprache für die
öffentliche einbettbare Terminal-API (fehlender/ungültiger Arbeitsordner,
inaktive Shell bei send_text). Sprachhilfe in allen 22 Sprachen ergänzt.
Keine Änderung an Pfadauflösung, Sperrpfaden, Prozesssteuerung oder gesendeten
Bytes. Audit erfasst append_system_message, append_output und append_error.
106 produktive Python-Dateien, 1.042 Fundstellen (89 Literale, 477 direkte
Übersetzungsaufrufe, 476 dynamische Ausdrücke), 794 UI-Schlüssel je Sprache
(17.468 Werte). Neuer Regressionstest für direkte Literale: 71 an Katalog-
Setter gebundene Initialtexte, sechs Werkzeugleisten-Initialtexte (bereits
getrennt geprüft), zwölf bewusst erhaltene technische Namen, Symbole,
REC-Markierung und Vorgabedateinamen. Neue ungeprüfte direkte Literale
werden erkannt. Keine Aussage über die Vollständigkeit dynamischer Texte.
Gezielte Tests: 272 bestanden, 2 Qt-Tests übersprungen. Vollständige lokale
Manifest-Abnahme bestätigt (siehe oben); native Abnahmen offen.

Bestätigt installierter und per Manifest geprüfter Stand 2.16.76: robuste Rückfallprüfung äußerer Programmhilfe-
Übersetzungsdatensätze (kein Absturz bei ungültiger Sprachzuordnung).
Ein neuer UI-Schlüssel je Sprache für die automatisch generierte Überschrift
unstrukturierter eigener Programmhilfen (795 UI-Schlüssel, 17.490 Werte).
Eigene Texte und Kapitelüberschriften unverändert; integrierte Hilfe und
Sprachhilfe in 22 Sprachen erhalten/ergänzt. Audit um Formularbeschriftungen
und Fortschrittsanzeigen erweitert; 107 produktive Python-Dateien,
1.076 Fundstellen (89 Literale, 507 direkte Katalogaufrufe, 480 dynamische).
Versioniertes dynamisches Inventar (52 Fragmentbewertungen, 55 technische/
Nutzerdaten, 22 Elternobjekte, 17 nachvollzogene Helfer, 108 Katalogreferenzen,
140 Aktionsreferenzen, 86 explizit offene Herkunftsprüfungen). Kein Nachweis
vollständiger Datenflussabdeckung. 381 gezielte Tests bestanden, zwei Qt-Tests
übersprungen (PySide6 fehlt); lokale Manifest-Abnahme bestätigt (siehe oben),
native Plattformabnahmen offen.

Bestätigt installierter und per Manifest geprüfter Stand 2.16.77: 55 der 86 offenen dynamischen Textargumente
einzeln bewertet: 30 anhand der Textlieferanten und 25 als technische bzw.
Nutzerdaten. 124 Quellreferenzen auf 63 eindeutige Funktionsbereiche mit
strukturellem Fingerabdruck; Änderungen und fehlende Quellen werden
separat gemeldet. Keine Änderung der Anwendungstexte, Hilfe,
Shell-Funktionen oder Kataloge. 349 gezielte Tests bestanden, sechs Qt-Tests
übersprungen. Lokale Manifest-Abnahme bestätigt (siehe oben); native Abnahmen offen.

Bestätigt installierter und per Manifest geprüfter Stand 2.16.78: 140 Aktionsreferenzen anhand der tatsächlichen
QAction-Konstruktionen, Katalogbindungen, Menüaktualisierung und technischen
Datenquellen bewertet; sieben weitere der 31 offenen Herkunftsprüfungen
(4 Datenwerte, 3 Textlieferanten) nachvollzogen. 446 Quellreferenzen auf
85 Funktionsbereiche für 202 Inventareinträge. 24 allgemeine Herkunfts-
prüfungen und 108 Katalogreferenzen bleiben offen. 207 gezielte Tests
bestanden, zwei Qt-Tests übersprungen; erweiterter Lauf erreichte Zeitlimit.
Keine neuen Texte, Kataloge oder Änderungen der Anwendungslaufzeit.
Lokale Manifest-Abnahme für 2.16.78 bestätigt (siehe oben).

Bestätigt installierter und per Manifest geprüfter Stand 2.16.79: alle verbleibenden 108 Katalogreferenzen und
24 allgemeinen Herkunftsprüfungen im erfassten dynamischen Inventar bewertet.
110 unterschiedliche direkt referenzierte UI-Schlüssel und 83 Format-Aufrufe
anhand der tatsächlichen Argumente in 22 Sprachen geprüft. 204 direkte lokale
Aufrufstellen und bekannte Weiterleitungshilfen in 14 Gruppen dokumentiert.
334 Inventareinträge mit 946 Quellreferenzen auf 250 Funktionsbereiche.
Neue, geänderte oder entfernte Aufrufe werden separat erkannt; keine neue
Übersetzungslücke im geprüften Bestand festgestellt. Alle 480 erfassten
Ausdrücke klassifiziert, keine offene Inventarkategorie. Kein Nachweis einer
vollständigen Datenflussanalyse; externe Aufrufer, indirekte Aliase und weitere
nicht erfasste Textquellen bleiben außerhalb dieses Nachweises. Keine Änderung
der Laufzeit, Kataloge, Hilfe, Sicherheitsfunktionen oder Benutzerinhalte.
Gezielte Regression: 390 bestanden, zwei Qt-Tests übersprungen (PySide6 fehlt).
Lokale Manifest-Abnahme 2.16.79 vollständig bestätigt (siehe oben).

Gelieferter Stand 2.16.80: technische Schlussprüfung des erfassten Inventars,
507 direkte Übersetzungsargumente (515 Aufrufe) auf Katalogschlüssel und
Formatparameter in allen 22 Sprachen geprüft, einschließlich dreier dynamischer
Schlüsselstellen. Ergänzte Regression für zuvor nicht enthaltene Sprach-/Hilfe-
Testmodule und Qt-Prozesslebensdauer; 77 Manifest-Dateien. Keine Änderungen
an Anwendungslaufzeit, Katalogen oder Hilfe. 279 + 409 + 7 bestandene Tests in
drei getrennten Läufen, insgesamt 17 übersprungen; PySide6 und pyte fehlen.
Vollständige lokale Regression 2.16.80 und Qt-Smoke-Test offen. Abnahmematrix
und konkrete Prüfschritte: `docs/i18n_acceptance.md`.

Aktiver Punkt 1: Internationalisierung einschließlich RTL, Oberflächenaudit,
Sprachqualität und Abnahmen. Keine weiteren kleinteiligen Inventarserien ohne
konkreten Befund. Der Vorschauhinweis bleibt bis Erfüllung der verbindlichen
Kriterien erhalten. Unabhängige Sprachqualität, visuelle Nachprüfung der
Hilfefarben, RTL-Dialoge und gemischte technische Texte, Einbettung, native
Plattform-/Paketabnahmen und externe Installer bleiben offen. Nach der lokalen
Schlussregression die offenen Abnahmen bündeln. Nächste Versionsnummer
2.16.81 für erforderliche Nachbesserungen bzw. dokumentierte Freigabe erst
nach tatsächlicher Abnahme. Restaufwand am aktuellen Quellstand: voraussichtlich
1 Abschluss-/Freigabepatch, zusätzliche Korrekturen nur bei konkreten Befunden;
Umfang externer Installer und unabhängiger Sprach-/Plattformprüfung unbekannt.
Reihenfolge danach: 2. Cursorpositionierung; 3. Befehlseditor;
4. erweiterte Maus-/Tastaturbedienung; 5. Schnellbefehle; 6. Gesamtprüfung.


# Historischer Einrichtungsstand (23.12.2026)

- **Stand der Einrichtung:** 23.12.2026
- **Projektkennung (PatchZipEinspieler):** `visual-edit-terminal`
- **Quellbasis für diese Dokumentationsserie:** `visual-edit-terminal_GIT_ZIP_20261223-065442.zip`
- **Versionsnachweis der Quellbasis:** 2.16.24 (version.txt im Export vom 23.12.2026); spätere Lieferungen bis 2.16.46 in der Dateibibliothek gefunden, lokale Installation nicht aus diesem Export beweisbar

### 1. Projektziel

Eigenständiges plattformübergreifendes Terminal und wiederverwendbares Terminal-Widget für VisualEdit. Vorhandene Terminal-Backends, Profile, Workspaces, Schnellbefehle und Hilfe erhalten.

### 2. Verbindliche Referenzen und projektspezifische Regeln

Die gemeinsamen Dateien `ENTWICKLUNGSREGELN.md` (Version 1.1) und
`PatchZipEinspieler_KI_Patchformat.md` (unverändertes Original vom 23.12.2026)
sowie die vorhandenen Projektanweisungen und diese Datei vollständig lesen.

- PySide6; `QAction` aus `PySide6.QtGui`. Terminal-Widget und eigenständige Anwendung getrennt halten; `src/main.py`, `src/shelldeck_terminal_widget.py` und bestehende AGENTS-Regeln beachten.
- Aktuelle Anwenderpriorität: zuerst vollständige Internationalisierung auf dieselben 22 Sprachen wie VisualEdit einschließlich integrierter Hilfe. Neue Texte und Hilfe danach immer in allen unterstützten Sprachen.
- Danach die vereinbarten Ziele in Reihenfolge fortsetzen (plattformübergreifende Cursorpositionierung, Befehlseditor, erweiterte Maus-/Terminalfunktionen; vollständige Reihenfolge aus aktueller Aufgabenliste abgleichen). Keine Rückkehr zu bereits abgenommenen Punkten ohne Anlass.
- Schnellbefehle, Profile und bestehende Terminalintegration nicht verschlechtern.

### 3. Nachweise und Grenzen des Ausgangsstands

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

### 4. Nächster Schritt im bisherigen Entwicklungsplan

Neueste lokale Version, zuletzt bestätigte Übersetzungs-/Hilfetests und vollständige Aufgabenliste abgleichen. I18n-Abschluss und praktische Hilfeabnahme vor weiteren Zielpunkten sichern.

### 5. Fortschreibung und Export

Diese Datei bei relevanten neuen Patchserien und bestätigten Abnahmen aktualisieren:
aktive Aufgabe, Quellbasis/Commit soweit bekannt, gelieferte und installierte
Patchnummern getrennt, echte Test-/Abnahmeergebnisse, verbleibende Punkte und
begründete Restaufwandsschätzung. Vor Chatwechsel auf Vollständigkeit prüfen.
Alle vier Referenzdateien sollen im vollständigen Git-ZIP enthalten sein; vorhandene
Sicherheitsfilter nicht umgehen. Falls Dateien fehlen, den Exportmodus, Git-Status
und Ausschlussgrund prüfen. Keine vertraulichen Daten oder lokalen Zugangsdaten aufnehmen.
