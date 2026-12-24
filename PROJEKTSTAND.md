# ShellDeck – aktueller Projektstand vom 24.12.2026

Quellbasis: `visual-edit-terminal_GIT_ZIP_20261224-173247.zip`,
HEAD `8c82badb990043d33c205983ac2d9eb8a089f0ca`, Worktree mit untracked,
420 SHA-256-Dateinachweise korrekt, keine dokumentierten Ausschlüsse.
Version im Export: 2.16.80. Der Export enthält keine Git-Historie.

Letzte bestätigte Anwenderabnahme: 2.16.80, 77 Manifest-Testdateien,
2186 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 126,88 s.
Patchinstallation und SHA-256-Integrität bestanden (Anwenderbericht).
Vorherige Anwenderabnahme: 2.16.79, 62 Manifest-Testdateien,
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

Bestätigt installierter und per Manifest geprüfter Stand 2.16.80: technische Schlussprüfung des erfassten Inventars,
507 direkte Übersetzungsargumente (515 Aufrufe) auf Katalogschlüssel und
Formatparameter in allen 22 Sprachen geprüft, einschließlich dreier dynamischer
Schlüsselstellen. Ergänzte Regression für zuvor nicht enthaltene Sprach-/Hilfe-
Testmodule und Qt-Prozesslebensdauer; 77 Manifest-Dateien. Keine Änderungen
an Anwendungslaufzeit, Katalogen oder Hilfe. 279 + 409 + 7 bestandene Tests in
drei getrennten Läufen, insgesamt 17 übersprungen; PySide6 und pyte fehlen.
Vollständige lokale Regression 2.16.80 bestätigt; ein separater Qt-Smoke-Test
ist nicht ausdrücklich bestätigt. Abnahmematrix: `docs/i18n_acceptance.md`.

Aktiver Entwicklungspunkt 2 (Anwenderfreigabe): Cursorpositionierung,
Unicode-Darstellung und Terminalschriftzoom gemeinsam weiterentwickeln.
Ziel 1: technische Schlussregression bestanden; praktische Linux-Abnahme,
unabhängige Sprachqualität, native Plattform-/Paketabnahmen, externe Installer
und VisualEdit-Einbettung bleiben offen. Vorschauhinweis bleibt erhalten.
Keine weiteren Inventarserien ohne konkrete neue Befunde.
Praktisch bestätigt: Deutsch/Arabisch/Persisch umgeschaltet; Tabs, Schnellbefehle
und sichtbare Ausgaben erhalten, Oberfläche gespiegelt, Terminalraster links.
Unicode-Test am Prozess: `UNICODE: OK`. Darstellung noch fehlerhaft:
Arabisch/Persisch teilweise unverbunden bzw. ungewohnte Reihenfolge,
Japanisch teilweise abgeschnitten. Ursache noch nicht vollständig nachgewiesen.
Gelieferte Serie 2.16.81 (001–003): Abnahmestand, tab-lokaler temporärer
Schriftzoom (Ctrl+Mausrad, Ctrl+Plus/Minus/0, Cmd auf macOS), lokaler
Zoom bleibt bei Themen-/VT-Wechsel erhalten; globale Schriftwahl setzt ihn
zurück. Deutsche Hilfe und 21 vollständige Ergänzungen der übersetzten
Einstellungen-Kapitel. Keine neuen UI-Katalogschlüssel. Zwei geänderte
Textlieferanten-Fingerprints nach unveränderter Aufrufprüfung aktualisiert.
Entwicklungsprüfung: 497 Tests bestanden, 10 übersprungen, 3 Subtests bestanden
(zwei Läufe; Python 3.13.5, Qt/pyte fehlen); native Abnahme nicht ausgeführt.
Anwenderabnahme 2.16.81 (24.12.2026): Patchinstallation und SHA-256-
Integritätsprüfung bestanden; 574 bestandene Manifesttests, 0 Fehler,
0 fehlgeschlagene, 0 übersprungene, 10,66 s. Praktisch bestätigt: sichtbarer
Schriftzoom und Ctrl+0. Vorhandene dir-Ausgabe bleibt sichtbar, bricht beim
Vergrößern teilweise innerhalb von Dateinamen um; vollständiger Reflow und
Erhalt des gesamten Scrollbacks sind noch praktisch zu prüfen.
Details: `docs/terminal_zoom_21681.md`.

Gelieferter Zielstand 2.16.82 (004–006): Zoomoptionen einschließlich
Aktivierung, Schrittweite, alle Tabs, optionaler Wiederherstellung je Tab,
kurzzeitiger Größenanzeige und Pixel-Mausrad. VT-Zellmetadaten und Renderer
für belegte doppelt breite Zeichen und zusammenhängende arabisch-persische
Wortformen erweitert. Lokale Bash-Readline-Cursorzuordnung für eindeutig
abbildbare Unicode-Eingaben mit Puffer-, Punkt- und Zeichenanzahlprüfung.
RTL-Cursorzuordnung, komplexe Grapheme, vollständiger bidirektionaler
Zeilenlayout-Nachweis und weitere Shell-/Plattformabnahmen offen. Die
bestehenden Passwort-, Vordergrundprozess-, History- und Mausmodusgrenzen
bleiben bestehen. Keine neue direkte Laufzeitabhängigkeit.
Entwicklungsprüfung 2.16.82: 559 bestanden, 69 übersprungen (fehlendes Qt/pyte),
11 Subtests bestanden, keine Fehler; Python 3.13.5 statt Ziel-Python 3.12.
Die echte Bash-PTY-Prüfung mit japanischen und lateinischen Zeichen bestand;
falsche Zeichenanzahl wird abgelehnt. Neue Grafikfunktionen und native
Plattformen nicht abgenommen. 26 Testdateien im lokalen Manifest.
7 neue UI-Schlüssel je 22 Sprachen, Hilfe in allen 22 Sprachen ergänzt;
Oberflächeninventar und Quellnachweise fortgeschrieben. Installierter Stand
bleibt 2.16.81 bis zur Bestätigung. Siehe `docs/terminal_zoom_unicode_21682.md`.
Anwenderabnahme 2.16.82 (24.12.2026): Patchinstallation bestätigt,
Programm gestartet; 627 bestandene, 1 fehlgeschlagener, 0 Testfehler,
0 übersprungene Manifesttests, 16,82 s. Name und Traceback des fehlgeschlagenen
Tests fehlen; die Abnahme bleibt offen. Screenshots zeigen CJK und kombinierte
Zeichen lesbar; arabische/persische Wortformung verbessert, Wortreihenfolge
weiterhin fehlerhaft. Unicode-Cursorbewegung nicht eindeutig nachgewiesen.

Gelieferter Zielstand 2.16.83 (007–008): gleich formatierte arabisch-persische
Wörter mit einzelnen Leerzeichen als zusammenhängende Phrase an Qt übergeben;
explizite Stilgrenzen, Satzzeichen, Spaltentrennung und CJK-Zellen erhalten.
VT-Puffer, Kopierdaten, Shell- und Cursor-Sicherheitslogik unverändert.
Ergänzung der Hilfe in allen 22 Sprachen. Keine neue Laufzeitabhängigkeit.
RTL-Phrasenrendering lokal grafisch und fehlgeschlagener Test aus 2.16.82
weiterhin nachzuweisen. Vollständiges gemischtes bidirektionales Layout,
visuelle RTL-Auswahl und RTL-Cursorzuordnung sind nicht abgeschlossen.
Entwicklungsprüfung 2.16.83: 576 bestanden, 69 übersprungen, 11 Subtests
bestanden, keine Fehlschläge (18,36 s; Python 3.13.5, Qt/pyte fehlen).
27 Manifestdateien; native Abnahme nicht ausgeführt.
Anwenderabnahme 2.16.83 (007–008): Patch angewendet und rückwärts als installiert
bestätigt; 27 Manifestdateien, 644 bestanden, 1 fehlgeschlagen, 0 Testfehler,
0 übersprungen, 16,83 s. Der exakte Testname ist ohne JSON-Bericht unbekannt.
Sichtprüfung: arabische/persische Phrasen, CJK-Ausgabe und Einfügen nach
Cursorbewegung verbessert. Exakte Position nicht vollständig nachgewiesen;
Statusmeldung meldete zeitweise eine uneindeutige Eingabe. Strg+C wurde als
Problem gemeldet; Screenshot zeigt ^C und einen neuen Prompt, also einen
starken Hinweis auf erfolgreichen Abbruch mit sichtbarer alter Eingabezeile.
Gelieferter Zielstand 2.16.84 (009–010): auch ein Klick auf den aktuellen
Punkt wird als Kandidat vollständig gegen Readline geprüft. Nach positiver
Quittung wird nur die noch sichtbare eigene Warnung entfernt. Strg+C-
Semantik und historische Terminalausgabe unverändert; echte Bash-/PTY-
Regression weist Nichtausführung einer abgebrochenen Unicode-Zuweisung nach.
Hilfe in 22 Sprachen ergänzt, zwei betroffene i18n-Quellnachweise überprüft.
28 Manifestdateien: 595 bestanden, 70 übersprungen, 11 Subtests bestanden,
0 fehlgeschlagen (23,21 s, Python 3.13.5, Qt/pyte fehlen). Kein Nachweis der
Behebung des unbekannten lokalen Fehlers; JSON-Bericht weiter erforderlich.
Nächste Version 2.16.85, nächste globale Patchnummer 011. Restaufwand Ziel 2
vorläufig 3–6 Einzelpatches in 1–3 Serien, abhängig von Fehlerbericht,
Zoomoptionen-Abnahme, RTL-Auswahl und sicherer Zuordnung sowie weiteren
Shells. Native Plattformabnahmen zusätzlich.
Danach: 3. Befehlseditor; 4. erweiterte Maus-/Tastaturbedienung;
5. Schnellbefehle; 6. Gesamtprüfung.


Anwendernachweis nach 009–010: Installation 2.16.84 rückwärts bestätigt,
28 Manifestdateien, 663 bestanden, 2 fehlgeschlagen, 0 Testfehler,
0 übersprungen, 22,37 s (Screenshot). Ein weiterer Screenshot zeigt
Fenstertitel 2.16.23; gestartete Installation ungeklärt, kein Versionsrückgang
im gelieferten Patch nachgewiesen. Die inzwischen übermittelten JSON-Berichte
zu 2.16.82 und 2.16.83 identifizieren jeweils denselben Testfehler:
`GridBashPrecommands.test_click_pasted_multiline_moves_actual_point_without_accept`.
Die Readline-Quittung war `moved`, Bash 5.3 zeichnete den neuen Buchstaben mit
CSI Insert Character (`ESC[1@X`) statt der erwarteten Bytefolge `XDEF`.
Das belegt eine zu enge Testannahme, nicht allein einen fehlerhaften Renderer.
Der vollständige Bericht der 2.16.84-Prüfung mit zwei Fehlschlägen fehlt.

Gelieferter Zielstand 2.16.85 (011–012): Testkorrektur für echte Bash-PTY-
Mehrzeileneingaben und Unicode-Abbruch. Frische Quittungen überprüfen
vollständigen Puffer, Zeichenanzahl und exakten Readline-Punkt, einschließlich
Ablehnung veralteter Eingaben und falscher Punkte; explizite Enter-Freigabe
über Marker und eindeutige Ausgabe geprüft. Strg+C-Test überprüft exakten
editierten Puffer, danach leeren Readline-Puffer und nicht gesetzte Variable.
Keine Änderung an Laufzeitlogik, Benutzertexten, Hilfe oder Sicherheit.
Entwicklungsprüfung: 595 bestanden, 70 übersprungen, 11 Subtests bestanden,
0 fehlgeschlagen (23,96 s, Python 3.13.5, Bash 5.2.37, Qt/pyte fehlen).
Ziel 2 bleibt offen; weitere lokale Manifestabnahme und Klärung des zweiten
Fehlschlags erforderlich. Alle 28 Manifestdateien bleiben erhalten.
Restaufwand vorläufig 3–6 Einzelpatches in 1–3 Serien für noch offene RTL-
Darstellung/Auswahl, sichere Cursorzuordnung und weitere Shells; zusätzlich
native Abnahmen. Nächste globale Patchnummer 013, nächste Version 2.16.86.


## Anwenderabnahme 2.16.85 und gelieferter Zielstand 2.16.86

Anwendernachweis nach 011–012: Patchinstallation und SHA-256-Integrität
bestanden, 28 Manifestdateien, 665 bestanden, 0 fehlgeschlagen, 0 Testfehler,
0 übersprungen, 12,01 s (Screenshot). `version.txt` und neu gestartetes Fenster
bestätigen 2.16.85. Ein anderes Fenster zeigt weiterhin 2.16.23; kein
Versionsrückgang im Entwicklungsordner nachgewiesen. Die beiden bisherigen
lokalen Fehlschläge treten in der neuen Manifestprüfung nicht mehr auf.
2.16.85 ist ein bestätigter stabiler Zwischenstand, keine vollständige Zielabnahme.

Gelieferter Zielstand 2.16.86 (013–014): gemeinsame Zellgrenzen für VT-
Darstellung und Textauswahl. Ein breites CJK-Zeichen wird einschließlich seiner
Fortsetzungszelle markiert. Geformte arabische/persische RTL-Phrasen werden
als Einheit ausgewählt und in logischer Originalreihenfolge kopiert; keine
Umsortierung des gespeicherten Textes. Markierung über mehrere Zeilen und
Scrollback nutzt dieselben Grenzen. Doppelklick auf eine solche Einheit
markiert sie vollständig. Normale Textauswahl, Mausprotokolle, Eingabepuffer
und Cursor-Sicherheitsprüfung bleiben unverändert. Buchstabengenaue visuelle
RTL-Auswahl und RTL-Cursorzuordnung bleiben offen. Hilfe in 22 Sprachen ergänzt.
Entwicklungsprüfung mit 32 Manifestdateien: 611 bestanden, 103 übersprungen,
11 Subtests bestanden, 0 fehlgeschlagen, 18,40 s (Python 3.13.5, Bash 5.2.37,
Qt/pyte fehlen). Grafische Auswahl-/Scrollbacktests nicht ausgeführt; lokale
Installation und praktische Abnahme von 2.16.86 stehen aus.
Nächste globale Patchnummer 015, nächste Version 2.16.87. Restaufwand Ziel 2
vorläufig 3–5 Einzelpatches in 1–3 Serien: genauere RTL-Zuordnung, weitere
Shells und Abschluss der Zoom-/Cursorabnahme; abhängig von lokalen Befunden.
Native Plattformabnahmen zusätzlich. Ziel 3 erst nach vereinbarter Ziel-2-Abnahme.



## Anwenderabnahme 2.16.86 und gelieferter Zielstand 2.16.87

Anwendernachweis nach 013–014: Patchinstallation und SHA-256-Integrität
bestanden, 32 Manifestdateien, 714 bestanden, 0 fehlgeschlagen, 0 Testfehler,
0 übersprungen, 12,02 s (Screenshot). Praktisches Markieren, Kopieren und
Einfügen einschließlich Arabisch/Persisch vom Anwender bestätigt. Die
zunächst betrachtete falsche Dokumentseite war Anlass für eine Fehlinterpretation;
kein Kopierfehler gemeldet. Dies bestätigt den getesteten Auswahlumfang,
nicht die buchstabengenaue visuelle Zuordnung innerhalb geformter Phrasen.

Gelieferter Zielstand 2.16.87 (015–016): Die Bash-Readline-Zuordnung akzeptiert
in gemischten Eingaben auch eindeutig zuordenbare Klickziele außerhalb
geformter arabischer/persischer Bereiche. Die vollständige logische Eingabe
und aktuelle Cursorposition werden weiterhin exakt durch Bash verifiziert.
Klicks innerhalb geformter RTL-Phrasen (auch deren Leerzeichen), unsichere
Zeichenbreiten, komplexe RTL-Zeichen und unsichtbare Steuerzeichen bleiben
abgelehnt. Kein Eingriff in die Darstellung, Auswahl, Zwischenablage,
Prozessschutz oder Ausführungsmechanismen. Hilfe in 22 Sprachen ergänzt.
Ein echter Bash-/PTY-Test weist Ablehnung veralteter Eingabe, Cursorbewegung,
exakte Einfügung und Ausführung erst nach Enter nach. Zusätzlicher Test mit
realem VT-Raster und CJK/RTL benötigt pyte und bleibt lokal auszuführen.
Entwicklungsprüfung mit 33 Manifestdateien: 623 bestanden, 104 übersprungen,
11 Subtests bestanden, 0 fehlgeschlagen, 18,78 s (Python 3.13.5, Bash 5.2.37,
Qt/pyte fehlen). Lokale Manifestprüfung und praktische Abnahme offen.
Nächste globale Patchnummer 017, nächste Version 2.16.88. Restaufwand Ziel 2
vorläufig 3–6 Einzelpatches in 1–3 Serien: genaue visuelle RTL-Zuordnung,
weitere Shells und Abschluss der Zoom-/Cursorabnahmen. Die vollständige
bidirektionale Darstellung erfordert noch Qt-Schriftlayoutprüfung; Schätzung
unsicher. Native Plattformabnahmen zusätzlich. Ziel 3 bleibt nachgeordnet.


## Terminalentwicklung 2.16.88 – Serie 017–018 (geliefert, lokale Abnahme offen)

Bestätigter Ausgangsstand: 2.16.87, Serie 015–016 installiert, SHA-256-
Integrität bestanden, 33 Manifestdateien, 727 Tests bestanden, 0 Fehler,
0 fehlgeschlagen, 0 übersprungen, 12,66 s (Anwenderbericht 24.12.2026).
Praktischer gemischter Bash-Cursortest mit japanischer und persischer Eingabe:
X erfolgreich zwischen C und D eingefügt. Vorherige Unicode-Kopierabnahme gilt.

017: Gleich formatierte RTL-Wörter mit einem zwischen einzelnen Leerzeichen
stehenden Dezimalzahl-Token (einschließlich arabisch-indischer und persischer
Ziffern und nativer Dezimal-/Gruppentrennzeichen) können gemeinsam geformt
werden. Arabisches Komma, Semikolon und Fragezeichen mit genau einem folgenden
Leerzeichen und RTL-Buchstaben werden ebenfalls eingeschlossen. Keine Änderung
an gespeicherten Zeichen, Zeilen, Shell-Syntax, Mehrfachleerzeichen oder
expliziten Formatgrenzen. Auswahl übernimmt vollständigen Schriftlauf in
logischer Reihenfolge. Mausklicks innerhalb der erweiterten Phrase bleiben
blockiert, auch auf ASCII-Ziffern; bestehende Beschränkung für nicht eindeutig
zuordenbare Readline-Zeichen (z. B. arabisch-indische Ziffern) bleibt bestehen.
018: Hilfe in 22 Sprachen, Anwenderabnahme und Versionsanhebung.
Entwicklungsprüfung 34 Manifestdateien: 653 bestanden, 105 übersprungen,
11 Subtests bestanden, 0 fehlgeschlagen, 20,43 s, Python 3.13.5/Bash 5.2.37,
Qt/pyte fehlen. 30 neue unabhängige Tests bestanden, ein neuer lokaler
Qt/VT-Clipboard-Test übersprungen. Keine native visuelle Abnahme behauptet.
Nächste globale Patchnummer 019, Version 2.16.89. Ziel 2 verbleibt aktiv:
Qt-Schriftlayoutbasierte visuelle Zuordnung innerhalb geformter Phrasen,
allgemeine bidirektionale Darstellung, weitere Shells, praktische Abnahme
aller Zoomoptionen, native Plattformabnahmen. Schätzung 3–6 weitere Patches
in 1–3 Serien vor nativer Abnahme, unsicher wegen Layout- und Shell-Risiken.
Keine Sicherheitsfreigabe für nicht geprüfte Mausziele. Ziel 3 bleibt nachgeordnet.


## Terminalentwicklung 2.16.89 – Serie 019–020 (lokale Manifest- und Beispielabnahme bestätigt)

Bestätigter Ausgangsstand: 2.16.88, Serie 017–018 installiert, SHA-256-
Integrität bestanden, 34 Manifestdateien, 758 Tests bestanden, 0 fehlgeschlagen,
0 Testfehler, 0 übersprungen, 12,26 s (Anwenderbericht 24.12.2026).
Praktische Darstellung und Kopieren nach Kate für arabische und persische
Phrasen mit westlichen, arabisch-indischen und persischen Ziffern,
Dezimaltrennzeichen, Satzzeichen und gemischten CJK-/Latein-Zeilen bestätigt.
Keine bytegenaue externe Clipboard-Messung oder vollständige BiDi-Abnahme.

019: Logische Readline-Kandidaten dürfen arabisch-indische Ziffern und native
Dezimal-/Gruppentrennzeichen enthalten, wenn sie in einem bereits unterstützten,
gleich formatierten RTL-Schriftlauf liegen. Die Bildschirm- und Protokollprüfung
bleiben getrennt; die exakte Eingabe und Cursorposition werden weiterhin von
Bash bestätigt. Mausklicks im Schriftlauf, mehrdeutige Zeichen, Formatgrenzen
und unsichere Kontexte bleiben gesperrt. Kein Eingriff in Renderer oder Clipboard.
Neue Tests für positive und negative Kandidaten, Formatgrenzen, kombinierende
Zeichen und echten Bash-/PTY-Editiernachweis; neuer VT-Test lokal abzunehmen.
020: Anwenderabnahme, Hilfe in 22 Sprachen, Projektstand, Version 2.16.89.
Entwicklungsprüfung 35 Manifestdateien: 679 bestanden, 106 übersprungen,
11 Subtests bestanden, 0 fehlgeschlagen, 18,05 s; Python 3.13.5, Qt/pyte fehlen.
Gezielter Testlauf: 94 bestanden, 5 übersprungen, 1,58 s.
11 forkpty-Deprecation-Warnungen, keine Unterdrückung.
Anwenderabnahme 24.12.2026: Serie 019–020 erfolgreich installiert, SHA-256-
Integrität der betroffenen Zieldateien bestanden. 35 Manifestdateien, 785 Tests
bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 12,57 s.
Praktischer Bash-/VT-Test mit japanischen Zeichen, persischer Zahlenphrase
und lateinischem ABCDEF bestätigt: X wurde vor D eingefügt (ABCXDEF).
Nachweis durch Anwender-Screenshots; kein vollständiger nativer GUI-, BiDi-
oder plattformübergreifender Abnahmenachweis. Stabiler Commit-Zwischenstand.
021: Dokumentarische Übernahme der Anwenderabnahme ohne Funktionsänderung
oder Versionsanhebung. Ziel 2 bleibt aktiv: Layoutbasierte
buchstabengenaue RTL-Textauswahl und Cursorzuordnung, allgemeine BiDi-Darstellung,
weitere Shells, praktische Abnahme der Zoomoptionen sowie native Plattformen.
Nächste globale Patchnummer 022, nächste Version 2.16.90. Restaufwand für Ziel 2
vor nativer Abnahme grob 4–8 Patches in 2–4 Serien; unsicher, weil Schriftlayout,
visuelle Auswahl und shellabhängige Protokolle nicht vollständig geprüft sind.
Ziel 3 bleibt nachgeordnet.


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
