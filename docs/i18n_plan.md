# ShellDeck – Internationalisierung als erstes Entwicklungsziel

## Ziel und Abgrenzung

ShellDeck erhält dieselben 22 Sprachkennungen wie VisualEdit:
`ar`, `br` (Portugiesisch/Brasilien), `cs`, `de`, `el`, `en`, `es`, `fa`,
`fr`, `hi`, `it`, `ja`, `ko`, `nl`, `pl`, `ru`, `sv`, `th`, `tr`, `uk`,
`vi`, `zh` (vereinfachtes Chinesisch). Deutsch bleibt die Quellsprache und
Rückfalloption. Es werden nur UI-Texte und die Hilfe übersetzt, niemals
Shellbefehle, Pfade, Terminalausgaben, vom Benutzer gewählte Titel, Profile,
Schnellbefehle, KI-Eingaben oder persistente technische Kennungen.

## Teilserien (Reihenfolge, keine parallelen Funktionsziele)

1. **2.16.28 – Grundlage / Vorschau:** stabile Übersetzungsschlüssel,
   22 Sprachkataloge, sofortige Umschaltung der registrierten Menütitel
   und festen Datei-Menüeinträge, dauerhafte Sprachauswahl, Hilfethema zur
   Sprache, Tests. Andere Texte bleiben ausdrücklich Deutsch.
2. **2.16.29 – Menüausbau:** Pfade, Profile, Workspaces, Einstellungen und
   Hilfe-Menüeinträge einschließlich dynamischer Menütexte.
   Ansichts- und KI-Menüs sind ab **2.16.30** einschließlich dynamischer
   Tab-Verschiebeziele lokalisiert. Ab **2.16.31** folgen die 18 ausführlichen
   Hauptmenü-Tooltips und das Kontextmenü der Terminal-Tabs der UI-Sprache.
   Ab **2.16.32** sind auch die obere Bedienleiste (inklusive dynamischem
   Engine-Tooltip) und das vollständige VT-Terminal-Kontextmenü lokalisiert.
   Ab **2.16.33** folgen die Menüeinträge des klassischen Terminals, der
   letzten Befehle und des globalen Befehlsverlaufs; sieben sicherheits-
   relevante Tooltips sind ebenfalls lokalisiert. Weitere Tooltips dieser
   Menüs und Diagnose-Dialoge bleiben offen. Ab **2.16.34** sind das
   Schnellbefehls-Kontextmenü und die Oberfläche des globalen Befehlsverlaufs
   (Filter, Tabellenkopf, Statusanzeige, CSV-Export) lokalisiert; gespeicherte
   Werte und CSV-Schema bleiben unverändert.
   Hauptfenster einschließlich Dialoge, Statusmeldungen,
   Profile, Workspaces, Einstellungen und Schnellbefehle lokalisieren.
3. Terminal-Widget, Kontextmenüs, Programmhilfe, Diagnose, Historie, KI-UI
   und weitere sichtbare Texte lokalisieren. Einbettung in VisualEdit darf
   keine globale Spracheinstellung und keinen globalen Qt-Translator erzwingen.
4. F1-Hilfe vollständig in allen 22 Sprachen: stabile Kapitel-IDs, Navigation,
   Suchoberfläche, Hilfetexte und Tastenkombinationen synchron halten.
5. Schreibrichtung RTL für Arabisch und Persisch in UI und Hilfe, ohne
   Terminalgitter, Befehle und Pfade zu spiegeln. Qt-Standarddialoge,
   Schrift-Fallback, Textbreiten, Tastenkürzel, Start/Neustart und laufende
   Sitzungen auf Linux, Windows und macOS überprüfen; Quell- und Paketstart.

Teilserien können weiter unterteilt werden. Die Vorschau-Kennzeichnung wird
erst entfernt, wenn die Abnahme vollständig ist. Nicht übersetzte Texte
sind keine fertige Sprachunterstützung. Danach erst Cursorportierung,
Befehlseditor, erweiterte Maus-/Tastaturbedienung und Schnellbefehle fortsetzen.

## Erweiterungsregeln

- Neue sichtbare Texte erhalten stabile fachliche Schlüssel in
  `src/shelldeck_i18n_catalog.py` bzw. in einem eingebundenen Fachkatalog; Übersetzungen werden für alle 22 Sprachen
  gleichzeitig ergänzt. `translate(key, language)` nimmt eine explizite
  Sprache entgegen; keine globale Zustandsänderung am QApplication-Objekt.
- Statische Übersetzungen werden über registrierte Setter aktualisiert;
  dynamische Labels beim Aufbau übersetzen, Daten-IDs unverändert lassen.
- Übersetzungen müssen denselben fachlichen Inhalt und dieselben Format-
  Platzhalter haben. Hilfe in derselben Teilserie synchronisieren, keine
  vorgetäuschten Übersetzungen durch Kopien des deutschen Texts.
- Katalogvollständigkeit, Formatierung, Fallback, Speicherung, Sprachwechsel,
  Sicherheit der Terminaldaten und Hilfezugriff durch Tests absichern.
- Die UI-Vorschau enthält bereits 381 Schlüssel in allen 22 Sprachen.
  Ein Katalogtest bestätigt nur die erfassten Schlüssel, nicht die Vollständigkeit
  aller UI-Pfade oder die sprachliche Qualität. Sprachliche und plattformspezifische
  Sichtprüfung bleibt Teil der Abnahme.

## Abnahme der Qt-Testserie (2.16.29)

Der lokale Manifestlauf meldete 73 erfolgreiche Tests und zwei erfolgreiche
Untertests, endete aber mit SIGSEGV (Prozess-Rückgabecode -11). Die
Testbestätigung bleibt deshalb offen. Die drei beteiligten GUI-Testbereiche
verwenden eine gemeinsam gehaltene QApplication; test-eigene Menüs, Dialoge
und ihre Kinder werden vor Prozessende explizit bereinigt und ihre Zerstörung
geprüft. Eine erneute Ausführung aller sechs ursprünglichen Testdateien ist
notwendig; weder die Prozessprüfung noch die bisherigen Testassertionen werden
umgangen. Der Anwendungsstand 2.16.29 bleibt unverändert. Erst bei Rückgabecode
0, vollständigem JUnit-Nachweis und ohne übersprungene Tests ist diese
Testkorrektur abgenommen. Bei erneutem Absturz ist ein nativer Backtrace nötig.

Die lokale Wiederholung der Qt-Testserie für 2.16.29 wurde laut Anwenderbericht
mit 74 bestandenen Tests, ohne Fehler und ohne übersprungene Tests bestätigt.

Die lokale Abnahme für 2.16.30 meldet 99 bestandene Tests ohne Fehler oder
übersprungene Tests (Anwenderbericht).

Die lokale Abnahme für 2.16.31 meldet 124 bestandene Tests ohne Fehler oder
übersprungene Tests (Anwenderbericht).

Die lokale Abnahme für 2.16.32 meldet 185 bestandene Tests ohne Fehler oder
übersprungene Tests (Anwenderbericht).

Die lokale Abnahme für 2.16.33 meldet 213 bestandene Tests ohne Fehler oder
übersprungene Tests (Anwenderbericht).

Die lokale Abnahme für 2.16.34 meldet 241 bestandene Tests ohne Fehler oder
übersprungene Tests (Anwenderbericht).

2.16.35 lokalisiert Schnellbefehlsleiste, Bearbeitungsdialog, Bestätigungen,
Speicherstatus und Tastenkürzelkonflikte. Bestehende Namen, Befehle, Varianten
und Tastenkürzel werden beim Sprachwechsel nicht umgeschrieben. Noch offen:
restliche Kontextmenü-Tooltips, Shell-Übergabe-Diagnosen, Befehlspalette sowie
weitere Dialoge und vollständige Hilfe.

Die lokale Abnahme für 2.16.35 meldet 284 bestandene Tests ohne Fehler oder
übersprungene Tests (Anwenderbericht).

2.16.36 lokalisiert alle 30 noch fest verdrahteten Tooltips in den klassischen
Terminal- und Letzte-Befehle-Kontextmenüs sowie 31 Meldungen der Schnellbefehls-
und Cursorübergabe. Die Prüfbedingungen, die Befehlsdaten, die Readline-Protokolle
und der unterstützte Shell-Umfang werden nicht verändert. Das Sprachhilfethema
wurde in allen 22 Sprachen ergänzt; die vollständige Hilfe bleibt offen.

Anwenderabnahme 2.16.36: 337 bestandene Manifest-Testfälle, keine Fehler oder
übersprungenen Tests. 2.16.37 übersetzt die ShellDeck-eigenen Texte der Profil-
und Workspace-Dialoge, Auswahlfenster, Status- und Warnmeldungen in 22 Sprachen.
Benutzerdaten, interne Shell-/Engine-/Ansichts-IDs und Speicherlogik bleiben
unverändert. Die Qt-Auswahl-, Warn- und Bestätigungsdialoge verwenden ebenfalls lokalisierte
Schaltflächen. Der native Ordnerdialog kann weiterhin die Systemsprache verwenden. Das Sprachhilfethema wurde ergänzt; die vollständige
Übersetzung der vorhandenen Hilfe bleibt offen.

Anwenderabnahme 2.16.37: 364 bestandene Manifest-Testfälle, keine Fehler oder
übersprungenen Tests. 2.16.38 übersetzt Standardeinstellungen für neue Tabs,
Vorbefehl, Standardordner, Startbefehl, Verlauf und Scrollback-Grenzen sowie den
Titel der Schriftartauswahl. Interne IDs, Befehle und Pfade bleiben unverändert.
Die Systemdialoge für Schriftart und Ordner können weiterhin die Systemsprache
verwenden. Farbschema und Design-Dialog sowie weitere Einstellungen bleiben offen.
Das Sprachhilfethema wurde in 22 Sprachen ergänzt; die vollständige Hilfe bleibt offen.

Anwenderabnahme 2.16.38: 414 bestandene Manifest-Testfälle, keine Fehler oder
übersprungenen Tests. 2.16.39 lokalisiert die Farbschemaauswahl, Design-Dialog,
Terminalfarben, Vorschau, Kontrast, Deckkraft und Bestätigungsschaltflächen.
Angezeigte Namen sind von gespeicherten Schema- und Motivkennungen getrennt.
Die übrigen Qt-eigenen Felder des Farbwählers bleiben bis zur gesonderten
Qt-Standarddialog-Übersetzung unverändert. Das Sprachhilfethema wurde in allen
22 Sprachen ergänzt; die vollständige Hilfe bleibt offen.

Anwenderabnahme 2.16.39: 438 bestandene Manifest-Testfälle, keine Fehler oder
übersprungenen Tests. 2.16.40 lokalisiert die Qt-eigenen Beschriftungen der
Farb- und Schriftartauswahl, die Pfadverwaltung, Tab-Umbenennung sowie Shell-
und Engine-Auswahl. Dialogtexte sind von stabilen IDs und Benutzerdaten
getrennt; es wird kein globaler QTranslator installiert. Schriftfamilien,
Schriftschnittlisten, Schriftsystemwerte und native Dateidialoge können
systemabhängig bleiben. Backend-Installation und Systemintegration sind
weiterhin offen, ebenso die übrigen Statusmeldungen und vollständige Hilfe.

Anwenderabnahme 2.16.40: 465 bestandene Manifest-Testfälle, keine Fehler oder
übersprungenen Tests. Ab 2.16.41 werden mehrere zusammengehörige Bereiche
pro Serie gebündelt. Backend-Installation, Befehlspalette und Systemintegration
sind lokalisiert; Paket-IDs, Argumente, Systemzugriffe und Registry-Namen bleiben
unverändert. Der bereits geöffnete Installationsdialog behält seine Sprache
bis zum Schließen; neue Dialoge verwenden die aktuelle Sprache. Externe
Paketmanager- und Systemausgaben bleiben im Original. Die Hilfe zur Sprache
enthält die zugehörigen Bedienhinweise in allen 22 Sprachen. Die vollständige
Übersetzung der übrigen Hilfe, KI-/Terminaldialoge, Resttexte und RTL bleibt offen.

Anwenderabnahme 2.16.41: 536 bestandene Manifest-Testfälle ohne Fehler oder
übersprungene Tests. 2.16.42 lokalisiert Ollama-Modellwahl, Systemprompt,
Chatstatus, API-Fehler, Markdown-Export, Codeblock-Kopierlink, direkte
Client-Meldungen und die Oberfläche der Programmhilfe. Technische Modell-
IDs, Nutzereingaben, Protokolle und Fremdausgaben bleiben unverändert.
Laufende Ollama-Anfragen behalten die beim Start gewählte Fehlersprache.
Bereits dargestellte Chat-Ausgaben werden nicht umgeschrieben. Die
Detailinhalte der Programmhilfe sowie die restlichen Dateikontext- und
Terminaldialoge bleiben offen; das Hilfethema zur Sprache weist darauf hin.

Anwenderabnahme 2.16.42: 593 bestandene Manifest-Testfälle ohne Fehler oder
übersprungene Tests. 2.16.43 lokalisiert Dateianhang-Auswahl und -Fehler,
Passwortdialoge, Prozessantworten und die Beschriftung der Liste der letzten
Befehle. Dateikontextblöcke, Dateiinhalte und Befehle werden nicht umgeschrieben.
Die Sprachumschaltung darf keine Eingabe senden oder den Passwortpuffer ändern.
Noch offen: weitere Terminalmeldungen, Diagnosefenster, übrige
Oberflächentexte, vollständige Hilfe und RTL.
Terminalsuche und Programmbegleiter sind ebenfalls lokalisiert. Suchtexte,
Programmnamen, Erkennung und Sendeprotokoll bleiben unverändert. Vim-Verwerfen
benötigt weiterhin die ausdrückliche Bestätigung; Nein bleibt Standard.

Anwenderabnahme 2.16.43: 672 bestandene Manifest-Testfälle ohne Fehler oder
übersprungene Tests. 2.16.44 lokalisiert VT-Diagnose, Rohdatenaufzeichnung,
Startdiagnose und die Datenschutz-/Neustartbestätigungen. Nein bleibt Standard.
Dateinamen, Formate, Aufzeichnungslimit und Exportlogik bleiben unverändert.
Die Aufzeichnungsanzeige wird beim Sprachwechsel aktualisiert, ohne die Aufnahme
zu verändern. Die Sprachhilfe ergänzt die Warnungen in 22 Sprachen. Auch Ausgabeexport und mkdir-Rückgängig sind lokalisiert, einschließlich der
Warnung vor dem Löschen nicht leerer Ordner. Weitere Terminalmeldungen,
vollständige Hilfe und RTL bleiben offen.

Anwenderabnahme 2.16.44: 722 bestandene Manifest-Testfälle ohne Fehler oder
übersprungene Tests. 2.16.45 lokalisiert alle direkt hinterlegten statischen
Statusaufrufe der drei Hauptmodule, einschließlich der Engine- und
Ansichtsbezeichnungen, Bash-Neustartbestätigung, Über-Fenster, Tab-Plus-Tooltip
und PTY-Suchfenster. Externe Fehlerdetails und Befehle bleiben unverändert.
Das vollständige Audit (indirekte Statusquellen, interne Terminalmeldungen,
weitere Dialoge, Standard-/Systemtexte), vollständige Hilfe und RTL bleiben
noch offen.

Testabnahme 2.16.45: 789 Testfälle und 15 Untertests bestanden, aber der
Prozess endete mit SIGBUS (-7) nach der Qt-Warnung `shared QObject was
deleted directly`. Der PatchZipEinspieler hat den Fehler korrekt erkannt.
Die Testkorrektur vereinheitlicht die Bereinigung des älteren Hilfe-GUI-Tests
mit der gemeinsamen QApplication. Ausstehende DeferredDelete-Ereignisse
werden vor erneuten Widget-Zugriffen verarbeitet. Test- und Sitzungsfinalizer
räumen Referenzzyklen auf, solange die QApplication noch verfügbar ist;
rein Python-basierte Sitzungen initialisieren dadurch kein Qt. Eine weitere
Regression führt ausgewählte echte GUI-Tests in einem frischen Prozess aus
und verlangt dessen reguläres Ende. Alle bisherigen Tests bleiben zusätzlich
im gemeinsamen Manifest enthalten. Die konkrete Ursache des nativen Fehlers
ist nicht abschließend identifiziert; die Korrektur erfordert Anwenderabnahme.
Keine Änderung an der Anwendung, an Warnfiltern, Prozess-Exitcodes oder
Prüfbestätigung. Version bleibt 2.16.45.

Anwenderabnahme der Qt-Testkorrektur 2.16.45: 793 bestandene Manifest-Testfälle,
keine Fehler oder übersprungenen Tests. Der SIGBUS trat im bestätigten Lauf
nicht mehr auf.

2.16.46: Die Bedienoberfläche der F1-Hilfe (Navigation, Kategorien, Suche,
Status, Fensteranordnung und Schließen) ist in 22 Sprachen verfügbar.
Die Kapitelkennungen bleiben beim Sprachwechsel unverändert. Drei der 32
ursprünglichen Kapitel (Befehlspalette, virtuelle Umgebungen und Restore,
gespeicherte Daten) sind vollständig in den 21 zusätzlichen Sprachen
übersetzt. Die separat bestehende Sprachhilfe bleibt erhalten.
29 ursprüngliche Kapitel je zusätzlicher Sprache (609 Kapitelübersetzungen)
sowie die Detailinhalte der Programmhilfe bleiben offen.

Pflege: `shelldeck_help_locale.py` enthält die Beschriftungen,
`shelldeck_help_translations.py` enthält je Kapitel-ID den SHA-256-Digest
des deutschen Quellkapitels und pro Sprache ein Paar aus Titel und vollständigem
Text im bisherigen Hilfe-Markup. Bei Änderungen des deutschen Kapitels muss
die Übersetzung geprüft und der Digest aktualisiert werden. Fehlende oder
veraltete Übersetzungen werden mit [DE] gekennzeichnet; der deutsche Text
bleibt vollständig erreichbar. Tests prüfen die vorhandenen Übersetzungen
auf die aktuelle Quellrevision, Navigation, Suche, Platzhalter und technische
Literale. Neue Kapitel müssen im Audit ausdrücklich erfasst werden.
Kein globaler Qt-Übersetzer, keine Netzwerkverbindung, keine Terminalbefehle.
RTL und das vollständige Oberflächenaudit bleiben offen.

Anwenderabnahme 2.16.46: 821 bestandene Manifest-Testfälle, keine Fehler
oder übersprungenen Tests.
2.16.47 ergänzt die vollständigen Kapitel Datei-Menü, Pfade-Menü,
Workspaces-Menü und Modulare Dateien in allen 21 zusätzlichen Sprachen
(84 neue Kapitelübersetzungen). Die deutschen Originaltexte bleiben
unverändert. Sieben von 32 ursprünglichen Kapiteln sind nun vollständig
lokalisiert; 25 Kapitel bzw. 525 Kapitelübersetzungen bleiben offen.
Die separate Sprachhilfe ist weiterhin vorhanden. Die Programmhilfe, RTL
und das vollständige Oberflächenaudit bleiben offen.
Die Referenzübersetzungen sind in shelldeck_help_translations_reference.py
mit festen Quell-Digests abgelegt und werden in den bestehenden Katalog
aufgenommen. Keine automatische Übersetzung zur Laufzeit.


Anwenderabnahme 2.16.47: 844 bestandene Manifest-Testfälle, keine Fehler
oder übersprungenen Tests.
2.16.48 ergänzt Übersicht, Grundbedienung, Profile-Menü und Tastenkürzel
mit 84 vollständigen Kapitelübersetzungen. Die deutschen Originaltexte
bleiben unverändert. Damit sind elf von 32 ursprünglichen Kapiteln in allen
22 Sprachen verfügbar (231 von 672 zusätzlichen Kapitelübersetzungen);
21 Kapitel bzw. 441 zusätzliche Übersetzungen bleiben offen.
Die neuen Übersetzungen stehen in shelldeck_help_translations_basics.py;
Quell-Digests, Absatzstruktur, Tastenkürzel, Befehlsbeispiele und technische
Namen werden geprüft. Unabhängige muttersprachliche Prüfung steht noch aus.
Programmhilfe, RTL und das vollständige Oberflächenaudit bleiben offen.


Anwenderabnahme 2.16.48: 867 bestandene Manifest-Testfälle, keine Fehler
oder übersprungenen Tests.
2.16.49 ergänzt Ansicht-Menü, Einstellungen-Menü, Backends und Terminal-Engine
und Hinweise mit 84 vollständigen Kapitelübersetzungen. Deutsche Originaltexte
bleiben unverändert. Damit sind 15 von 32 ursprünglichen Kapiteln in allen
22 Sprachen verfügbar (315 von 672 zusätzlichen Kapitelübersetzungen);
17 Kapitel bzw. 357 zusätzliche Übersetzungen bleiben offen.
Die neuen Übersetzungen stehen in shelldeck_help_translations_settings.py.
Quell-Digests, Absatzstruktur, technische Namen, Befehle und Pfade werden geprüft.
Unabhängige muttersprachliche Prüfung steht noch aus.
Programmhilfe, RTL und vollständiges Oberflächenaudit bleiben offen.


Anwenderabnahme 2.16.49 mit Fallback-Testkorrektur: 891 bestandene
Manifest-Testfälle, keine Fehler oder übersprungenen Tests.
2.16.50 ergänzt Kontextmenüs und Ausgabe, Suche und Export mit 42
vollständigen Kapitelübersetzungen (294 übersetzte Textabschnitte).
Die deutschen Originaltexte bleiben unverändert. Damit sind 17 von 32
ursprünglichen Kapiteln vollständig lokalisiert (357 von 672 zusätzlichen
Übersetzungen); 15 Kapitel bzw. 315 Übersetzungen bleiben offen.
Die neuen Übersetzungen stehen in shelldeck_help_translations_output.py.
Quell-Digests, Absatzstruktur, Tastenkürzel, technische Namen, Grenzwerte
und Fallback bei veralteter Quellrevision werden geprüft. Unabhängige
muttersprachliche Prüfung steht noch aus. Schnellbefehle und Vorbefehl-Leiste
bleiben für die nächste Serie offen. Programmhilfe, RTL und vollständiges
Oberflächenaudit bleiben offen.


Anwenderabnahme 2.16.50: 914 bestandene Manifest-Testfälle, keine Fehler
oder übersprungenen Tests.
2.16.51 ergänzt Schnellbefehle und Vorbefehl-Leiste mit 42 vollständigen
Kapitelübersetzungen (504 übersetzte Textabschnitte). Die deutschen Originale
bleiben unverändert. Damit sind 19 von 32 ursprünglichen Kapiteln vollständig
lokalisiert (399 von 672 zusätzlichen Übersetzungen); 13 Kapitel bzw. 273
Übersetzungen bleiben offen. Die neuen Übersetzungen stehen in
shelldeck_help_translations_commands.py. Quell-Digests, Absatzstruktur,
Tastenkürzel, Befehlsbeispiele, technische Namen, Konfigurationspfad und
Fallback bei veralteter Quellrevision werden geprüft. Unabhängige
muttersprachliche Prüfung steht noch aus. Programmhilfe, RTL und vollständiges
Oberflächenaudit bleiben offen.


Anwenderabnahme 2.16.51: 937 bestandene Manifest-Testfälle, keine Fehler
oder übersprungenen Tests.
2.16.52 ergänzt KI-Menü und Ollama sowie Ollama – Modelle, Kontext und
Systemprompt mit 42 vollständigen Kapitelübersetzungen (420 Textabschnitte
einschließlich Zwischenüberschriften). Die deutschen Originale bleiben
unverändert. 21 von 32 ursprünglichen Kapiteln sind vollständig lokalisiert
(441 von 672 zusätzlichen Übersetzungen); 11 Kapitel bzw. 231 Übersetzungen
bleiben offen. Die drei weiteren Ollama-Kapitel (erster Chat, Dateien und
Code, häufige Fehler) sind noch nicht übersetzt. Die neuen Daten stehen in
shelldeck_help_translations_ai.py; die Menüpfade verwenden die vorhandenen
lokalisierten Aktionsnamen. Quell-Digests, Absatzstruktur, Menüpfade,
Befehle und Fallback bei veralteter Quellrevision werden geprüft. Eine
unabhängige muttersprachliche Prüfung steht aus. Programmhilfe, RTL und
vollständiges Oberflächenaudit bleiben offen.


Anwenderabnahme 2.16.52: 960 bestandene Manifest-Testfälle, keine Fehler
oder übersprungenen Tests.
2.16.53 ergänzt die drei verbleibenden Ollama-Kapitel (erster Chat, Dateien
und Code, häufige Fehler und Lösungen) mit 63 vollständigen zusätzlichen
Kapitelübersetzungen (819 Textabschnitte einschließlich Zwischenüberschriften).
24 von 32 ursprünglichen Kapiteln sind vollständig lokalisiert (504 von 672
zusätzlichen Übersetzungen); 8 Kapitel bzw. 168 Übersetzungen bleiben offen.
Die Daten stehen in shelldeck_help_translations_ollama.py. Menüpfade und
Schaltflächen folgen den vorhandenen lokalisierten Aktionsnamen. Quell-Digests,
Absatzstruktur, Befehle, Dateiformate, API-Adresse, numerische Grenzen, Suche
und Fallback bei veralteter Quellrevision werden geprüft. Die deutschen
Originale bleiben unverändert. Unabhängige muttersprachliche Prüfung,
Programmhilfe, RTL und vollständiges Oberflächenaudit stehen noch aus.


Anwenderabnahme 2.16.53: 983 bestandene Manifest-Testfälle, keine Fehler
oder übersprungenen Tests.
2.16.54 ergänzt Interaktiver Client-Modus, Clients – Python, Node.js und
Datenbanken und Clients – typische Stolperfallen mit 63 vollständigen
zusätzlichen Kapitelübersetzungen (672 Textabschnitte einschließlich
Zwischenüberschriften). 27 von 32 ursprünglichen Kapiteln sind vollständig
lokalisiert (567 von 672 zusätzlichen Übersetzungen); 5 Kapitel bzw. 105
Übersetzungen bleiben offen. Die Daten stehen in
shelldeck_help_translations_clients.py. Quell-Digests, Absatzstruktur,
Befehlsbeispiele, lokalisierte Schaltflächen, Suche und Fallback bei veralteter
Quellrevision werden geprüft. Die deutschen Originaltexte bleiben unverändert.
Unabhängige muttersprachliche Prüfung, Programmhilfe, RTL und vollständiges
Oberflächenaudit stehen noch aus.


Anwenderabnahme 2.16.54: 1006 bestandene Manifest-Testfälle, keine Fehler
oder übersprungenen Tests.
2.16.55 ergänzt ShellDeck Shell – Befehle und Diagnose, Kommandozeile und
Systemintegration mit 63 vollständigen zusätzlichen Kapitelübersetzungen
(462 Textabschnitte). 30 von 32 ursprünglichen Kapiteln sind vollständig
lokalisiert (630 von 672 zusätzlichen Übersetzungen); 2 Kapitel bzw. 42
Übersetzungen bleiben offen. Die Daten stehen in
shelldeck_help_translations_shell.py. Quell-Digests, Absatzstruktur,
Befehle, Pfade, Menübezeichnungen, Suche und Fallback bei veralteter
Quellrevision werden geprüft. Die im Windows-Explorer registrierte
Beschriftung bleibt im Original erhalten. Deutsche Originaltexte und
Programmverhalten bleiben unverändert. Unabhängige muttersprachliche
Prüfung, Programmhilfe, RTL und vollständiges Oberflächenaudit stehen aus.


Anwenderabnahme 2.16.55: 1029 bestandene Manifest-Testfälle, keine Fehler
oder übersprungenen Tests. 2.16.56 ergänzt die letzten zwei ursprünglichen
Handbuchkapitel (Echtes Terminal und Terminaldiagnose/Aufzeichnungen)
mit 42 zusätzlichen Kapitelübersetzungen (525 Textabschnitte).
Damit liegen 32 von 32 ursprünglichen Kapiteln in sämtlichen 22 Sprachen
vor (672 von 672 zusätzlichen Übersetzungen). Die neue statische Datei
shelldeck_help_translations_vt.py enthält die zugehörigen Quell-Digests.
Der separate Diagnose-Hilfedialog nutzt dieselben vollständigen Texte
wie das F1-Handbuch; deutsche Originaltexte bleiben unverändert.
Sicherheitswarnungen, Protokollkennungen, Tastenkürzel, Dateinamen,
Grenzwerte und die weiterhin offenen Cursorbrücken bleiben dokumentiert.
Noch offen: unabhängige sprachliche Qualitätsprüfung, vollständige Hilfe
zu einzelnen Terminalprogrammen, RTL, vollständiges Oberflächenaudit
und plattformübergreifende Abnahme. Keine weiteren Entwicklungsziele
vor Abschluss der Internationalisierung beginnen.


Anwenderabnahme 2.16.56: 1052 bestandene Manifest-Testfälle, keine Fehler
und keine übersprungenen Tests. Alle 32 ursprünglichen Handbuchkapitel
(672 zusätzliche Kapitelübersetzungen) sind lokal installiert und getestet.
2.16.57 beginnt die separate Programmhilfe (13 Programme, 144 Einträge).
Less, More, Man und Watch: 4 Programme, 30 Einträge, 84 zusätzliche
vollständige Programmfassungen. Titel, Beschreibung und Detail werden
übersetzt; Befehlsbeispiele bleiben original. Space/Ctrl sind internationale
Tastenbezeichnungen. Quell-Digest, Struktur und vollständige Details
werden vor dem Anzeigen geprüft; fehlende oder veraltete Übersetzungen
zeigen den deutschen Originaltext mit Sprachhinweis. Benutzer-Guides bleiben
unverändert. Kein Terminalbefehl wird durch Hilfe ausgeführt.
Offen: 9 Programme (114 Einträge), unabhängige Sprachprüfung, restliches
Oberflächenaudit, RTL und plattformübergreifende Abnahme. Chatwechsel erst
nach vollständiger Programmhilfe und Abnahme.


Anwenderabnahme 2.16.57: 1085 bestandene Manifest-Testfälle, keine Fehler
und keine übersprungenen Tests.
2.16.58 ergänzt Vim (29 Einträge) und Nano (16 Einträge) in allen 22 Sprachen,
42 weitere vollständige Programmfassungen bzw. 945 zusätzliche Hilfereinträge.
Damit liegen 6 von 13 Programmhilfen und 1575 von 3024 zusätzlichen Einträgen vor.
Nur fest definierte Tastenbezeichnungen werden international dargestellt;
Befehle, Beispiele und deutsche Quelltexte bleiben unverändert. Warnungen vor
Verlust ungespeicherter Änderungen bleiben vollständig erhalten.
Offen: 7 Programme (69 Einträge, 1449 zusätzliche Übersetzungen), abschließende
Hilfeprüfung, unabhängige Sprachprüfung, restliches Oberflächenaudit, RTL und
plattformübergreifende Abnahme.


Anwenderabnahme 2.16.58: 1110 bestandene Manifest-Testfälle, keine Fehler
und keine übersprungenen Tests.
2.16.59 ergänzt Htop (11 Einträge), Top (9) und Btop (7) in allen 22 Sprachen,
63 vollständige zusätzliche Programmfassungen bzw. 567 zusätzliche Einträge.
Damit liegen 9 von 13 Programmhilfen und 2142 von 3024 zusätzlichen Einträgen vor.
Warnungen zu Datenverlust und Berechtigungen bleiben erhalten. Nur bekannte
Anzeige-Tastenbezeichnungen werden internationalisiert; die deutsche Quelle,
Tastenfolgen und Prozessaktionen bleiben unverändert.
Offen: Micro, Midnight Commander, Tmux und Screen (42 Einträge, 882 zusätzliche
Übersetzungen), abschließende Hilfeprüfung, unabhängige Sprachprüfung,
Oberflächenaudit, RTL und plattformübergreifende Abnahme.


Anwenderabnahme 2.16.59: 1135 bestandene Manifest-Testfälle, keine Fehler
und keine übersprungenen Tests.
2.16.60 ergänzt Micro (10 Einträge) und Midnight Commander (9) in allen 22
Sprachen, 42 vollständige zusätzliche Programmfassungen bzw. 399 Einträge.
Damit liegen 11 von 13 Programmhilfen und 2541 von 3024 zusätzlichen Einträgen vor.
Warnungen zu ungespeicherten Änderungen und zur Kontrolle von Ziel und Auswahl
vor dem Löschen bleiben erhalten. Nur bekannte Anzeige-Tastenbezeichnungen
werden internationalisiert; deutsche Quellen, Befehle und Aktionen sind unverändert.
Offen: Tmux und Screen (23 Einträge, 483 zusätzliche Übersetzungen), abschließende
Hilfeprüfung, unabhängige Sprachprüfung, Oberflächenaudit, RTL und
plattformübergreifende Abnahme.


Anwenderabnahme 2.16.60: 1160 bestandene Manifest-Testfälle, keine Fehler
und keine übersprungenen Tests.
2.16.61 ergänzt Tmux (12 Einträge) und Screen (11) in allen 22 Sprachen:
42 zusätzliche vollständige Programmfassungen bzw. 483 Hilfereinträge.
Damit sind alle 13 integrierten Programmhilfen (144 deutsche Einträge,
3024 zusätzliche Einträge) und alle 32 ursprünglichen Handbuchkapitel
(672 zusätzliche Kapitelübersetzungen) erfasst. Sitzungsbefehle und
Konfigurationspfade bleiben unverändert. Warnungen vor dem endgültigen
Beenden laufender Programme und Hinweise auf abweichende Prefix-Tasten
bleiben erhalten. Die Hilfe bleibt lesend und offline nutzbar.
Automatisierte Abschlussprüfung für alle Sprachen, Kapitel und Programme
im Manifest; Anwenderabnahme und unabhängige sprachliche Prüfung offen.
Die vollständige Internationalisierung bleibt bis zum Oberflächenaudit,
RTL und der plattformübergreifenden Abnahme ausdrücklich offen. Nach
lokaler Hilfeabnahme: Commit und Übergabe an einen neuen Chat.
