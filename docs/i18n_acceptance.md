# ShellDeck – Abnahme der Internationalisierung (2.16.80)

## Abgrenzung des Standes

Quellbasis: `visual-edit-terminal_GIT_ZIP_20261224-173247.zip`, Worktree,
HEAD `8c82badb990043d33c205983ac2d9eb8a089f0ca`, 420 geprüfte Dateihashes.
Version 2.16.80 installiert. Anwenderabnahme am 24.12.2026: 77 Manifest-Dateien,
2.186 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 126,88 s;
Installation und SHA-256-Integrität bestanden. Ein separater Qt-Smoke-Test
ist nicht ausdrücklich bestätigt.

## Technischer Abschluss des erfassten Bestands

- 22 UI-Sprachkataloge mit je 795 Schlüsseln (17.490 Werte), 25 Hilfe-UI-Schlüssel
  je Sprache, 32 Handbuchkapitel plus Sprachkapitel, 13 Programmhilfen mit
  144 Einträgen (672 zusätzliche Kapitel- und 3.024 zusätzliche Eintragsübersetzungen).
- 89 direkte Textargumente und 480 dynamische Ausdrücke bewertet. 507 direkte
  Übersetzungsargumente mit 515 `translate`-/`help_label`-Aufrufen geprüft,
  einschließlich der drei dynamischen Schlüsselstellen (Hilfenavigation,
  Dialogschaltflächen, Bash-Cursorstatus). Die konkreten Schlüssel werden aus
  den tatsächlichen Zuordnungen bzw. Aufrufern ermittelt. Katalogexistenz und
  tatsächliche Formatparameter werden für alle 22 Sprachen geprüft.
- 88 mit Deutsch identische nichtdeutsche UI-Werte (25 verschiedene Schlüssel)
  gesichtet. Gemeinsame Begriffe, technische Bezeichnungen und übereinstimmende
  Wörter sind kein automatischer Übersetzungsfehler. Beispiele: Shell, HTML, OK,
  Status, Position, Datum, Start. Keine eindeutige neue Übersetzungslücke
  festgestellt. Das ist keine unabhängige sprachliche Freigabe.
- Dynamische Herkunfts- und Aufrufprüfung bleibt aktiv; kein Nachweis einer
  vollständigen Datenflussanalyse, unbekannter Textquellen oder externer Aufrufer.
- Keine Änderung am Anwendungscode, den Sprachkatalogen, Hilfeinhalten,
  Terminaldaten oder Sicherheitsfunktionen durch 2.16.80.

## Regression der Schlussserie

Die bisherige 62-Dateien-Regression wird um alle bisher fehlenden i18n- und
Programmhilfe-Testmodule, Qt-Lebensdauer, Terminal-Painter-Bereinigung,
VT-Diagnosehilfe und die neue direkte Schlüsselprüfung erweitert (77 Dateien).
Die bereits vorhandenen Prüfungen bleiben unverändert. Das Manifest enthält
auch den vorhandenen Test auf reguläres Ende eines separaten Qt-Testprozesses.
Keine erwartete Gesamtzahl fest verdrahtet; keine übersprungenen Tests als
bestanden behandeln. Das Manifest ist für die vorhandene Linux-Entwicklungs-
umgebung mit Qt/pyte vorgesehen; POSIX-spezifische Tests sind nicht pauschal
als native Windows-Abnahme geeignet.

Entwicklungsprüfung (Python 3.13.5, ohne PySide6 und pyte):

- Ergänzte 14 Testmodule: 279 bestanden, 16 übersprungen.
- Gezielter Kernlauf einschließlich neuer Tests: 409 bestanden, 1 übersprungen.
- Versionstests nach Versionsanhebung: 7 bestanden.
- Zusammen: 695 bestandene Tests in diesen drei getrennten, nicht überlappenden
  Läufen; 17 übersprungen (fehlende Qt-Voraussetzungen). Vollständiger lokaler
  77-Dateien-Manifestlauf und Qt-Smoke-Test nicht in dieser Umgebung ausführbar.
- Syntaxprüfung nach Python-3.12-Grammatik und Shell-Starter `sh -n`;
  Python-3.12-Laufzeit wird dadurch nicht ersetzt.

## Noch erforderliche Abnahmen (kein automatischer Phasenwechsel)

| Kriterium | Bisheriger Nachweis | Rest |
|---|---|---|
| Linux-Quellstand, i18n-Regression | 2.16.80: 2.186 bestanden | technische Schlussregression bestätigt |
| Arabisch/Persisch, Hauptfenster und Kontextmenü | Sprachwechsel Deutsch/Arabisch/Persisch; Spiegelung korrekt | zusätzliche Dialog-/Mischtextprüfung; Terminalglyphen teilweise unverbunden |
| Hilfezentrum | RTL-Übersicht sichtbar; Kontrastalgorithmus getestet | Hilfelinks im hellen/dunklen Design praktisch prüfen |
| Sprachwechsel und Nutzerdaten | Tabs, Schnellbefehle, sichtbare Ausgabe beim Wechsel erhalten; Unicode-Prozessübertragung OK | vollständige Linux-Abnahme, Profile und Neustart |
| Einbettung in VisualEdit | Widget- und Host-Tests | echte Einbettung mit Sprachwechsel, Hostrichtung unverändert |
| Linux-Auslieferung | Starter isoliert getestet | Paket bauen, installieren, Update und Ausführungsrechte prüfen |
| Windows 11 | simulierte Registry, Setup-Textbaustein | native Anwendung/ConPTY, Installer, Registry, Update |
| macOS | Quellcode-/plattformbezogene Tests, soweit vorhanden | native Anwendung, PTY, Schriften, Tastenkürzel, Paket/Update |
| Externe Installer | ShellDeck-eigene Bausteine vorhanden | Kompiler-Pro-Hauptskripte/Sprachdateien und tatsächliche Pakete prüfen |
| Sprachliche Qualität | technische Konsistenz und Stichproben | unabhängige Prüfung aller Sprachfassungen, besonders Warnungen und Hilfe |

## Praktische Abnahme – konkrete Prüfschritte

Pro verfügbarer nativer Plattform in einem Testprofil (Benutzerdaten vorher
sichern), Ergebnis mit Version, OS, Python/Qt, Backend und Pakettyp dokumentieren:

1. Deutsch, Englisch, Arabisch, Persisch und eine CJK-Sprache im laufenden
   Programm durchschalten; alle 22 Sprachen stichprobenfrei auf Anzeige und
   Start nach gespeichertem Sprachwechsel prüfen. Kein Tab darf verschwinden.
2. Arabisch/Persisch: Einstellungen, Profil-/Workspace-Dialog, Schnellbefehle,
   Terminal-Kontextmenü, F1 und Programmhilfe öffnen; Rechtsausrichtung,
   Tastenkürzel, Zahlen und Dateipfade kontrollieren. Zurück zu Deutsch.
3. In einem Testtab `printf '%s\n' 'abc 123 /tmp/test فارسی العربية 日本語'`
   in einer POSIX-Shell verwenden (unter Windows passende harmlose Shell-Ausgabe).
   Vorhandene Ausgabe und einen noch nicht abgeschickten Befehl beim Sprachwechsel
   beobachten. Nichts darf allein durch den Wechsel ausgeführt werden. Kopierten
   Text mit Original vergleichen; Cursor-/Rasterpositionen kontrollieren.
4. F1: Links in heller und dunkler Darstellung, Suchanfrage, Vor/Zurück,
   Nebeneinander und Offline-Hilfe prüfen. Integrierte Programmhilfe bleibt
   rein lesend. Bei Sprachprüfung vollständige Kapitel gegen Original lesen.
5. Mit Testprofil Installation/Update und Neustart prüfen: Sprache, Profile,
   Workspaces, Schnellbefehle, Pfade, Einstellungen und Lizenzhinweise bleiben
   erhalten. Linux-Starter muss ausführbar sein; Windows-Explorer-Integration
   darf nur auf ausdrückliche Installation/Entfernung Registry-Schlüssel ändern.
6. Terminal-Widget in VisualEdit testen: Host-Layoutrichtung, Befehlsdaten,
   Sitzung und Benutzereinstellungen bleiben beim Sprachwechsel erhalten.

Ergebnisse mit konkreten Befunden festhalten (bestanden / fehlgeschlagen /
nicht durchgeführt). Eine nicht verfügbare Plattform nicht als bestanden markieren.
Der Vorschauhinweis bleibt bis zur Erfüllung der verbindlichen Kriterien erhalten.
Der Anwender hat Ziel 2 ausdrücklich zur parallelen Weiterentwicklung freigegeben.
Offene Abnahmen von Ziel 1 bleiben verbindlich und der Vorschauhinweis bleibt.

## Weiteres Vorgehen

Kein weiterer kleinteiliger Quellcode-Audit ohne konkreten Befund vorgesehen.
Technische Schlussregression bestätigt. Offene Abnahmen gebündelt nachholen.
Terminaldarstellung: arabische/persische Schriftformung und japanische
Glyphenbreite sind unabhängig von der UI-Sprache zu untersuchen (Ziel 2).
Externe Installer-Anpassungen sind ohne deren Quellen nicht seriös planbar.
