# Oberflächenaudit – erster Durchgang (2.16.66)

## Reproduzierbare Bestandsaufnahme

`python tools/audit_i18n_surface.py` liest die Python-Dateien im produktiven
`src/`-Baum ausschließlich statisch und gibt Fundstellen als JSON auf stdout
aus. `--kind literal`, `--kind expression` und `--kind translated` filtern
nach der Art des Ausdrucks; `--root` erlaubt einen anderen Quellbaum.
Keine GUI, kein Netzwerk, keine Ausführung der analysierten Quellen.

Stand 2.16.66 (vor der Versionsanhebung): 99 analysierte Python-Dateien,
972 Textargumente an erkannten GUI-/Status-Aufrufen: 89 direkte Literale,
465 direkte `translate`-/`help_label`-Aufrufe und 418 andere Ausdrücke.
Die Zahlen zählen Fundstellen, nicht eindeutige Texte oder fehlende
Übersetzungen. Tests und Smoke-Tests sind nicht Bestandteil dieses Inventars.

### Erster Befund: direkte Literale

- `main.py`: 80 Fundstellen. Die Menü-/Aktionsinitialisierung in `__init__`
  verwendet deutsche Startwerte, die über `_language_targets` und
  `refresh_language_labels()` vor Anzeige lokalisiert werden. Die Toolbar
  wird nach ihrer Erstellung über `refresh_toolbar_language()` lokalisiert.
  Weitere direkte Werte sind das Pluszeichen und technische Engine-Namen
  (`QProcess`, `PTY/ConPTY`). Nicht blind ersetzen; die vorhandenen
  Bindungs- und Sprachwechseltests müssen erhalten bleiben.
- `shelldeck_quick_commands_ui.py`: vier Bedienzeichen (`❯`, `📌`, `+`, `−`),
  keine natürliche Sprache; lokalisierte Beschreibungen separat prüfen.
- `shelldeck_terminal_grid.py`: drei Fundstellen – festes, dokumentiertes
  Aufzeichnungskennzeichen `● REC` und zwei technische Dateivorschläge.
  Status der Aufzeichnung und ihre Hinweise sind eigene Übersetzungsschlüssel.
- `shelldeck_command_history.py`: Dateivorschlag `befehlsverlauf.csv`, kein
  GUI-Label; bestehender Vorschlag wird für diese Serie nicht geändert.
- `shelldeck_terminal_widget.py`: `Return/Enter` als dokumentierte technische
  Tastenbezeichnung, keine Änderung der gesendeten Zeichen.

### Außerhalb der GUI-Aufrufe bestätigter Befund

Windows-Explorer: `WINDOWS_MENU_LABEL` war unabhängig von der Sprache deutsch.
Die App registriert jetzt bei ausdrücklicher Installationsaktion den
lokalisierten Text (22 Sprachen); Registry-Pfade, Icon und Befehlsargumente
bleiben gleich. Der Status prüft auf Wunsch die Beschriftung der vorhandenen
Einträge, ausschließlich lesend. Bei Abweichung kann der Benutzer die
Installation ausdrücklich wiederholen. Statusmeldungen benennen das Produkt,
nicht mehr fälschlich ein unveränderliches deutsches Menülabel. Vollständiges
Handbuchkapitel einschließlich Quell-Digest und Sprachkapitel aktualisiert.
Der separate Inno-Setup-Include ist weiterhin deutsch; dessen Übersetzung und
Auslieferung sind ein eigener offener Paketierungsbefund. Eine Windows-Registry
wurde bei der Entwicklung nicht verändert.

### Weitere technische Prüfung

755 Katalogschlüssel × 22 Sprachen: gleiche Anzahl und Namen der
Formatplatzhalter, einschließlich der neuen Einträge. Der neue Test prüft
alle Katalogwerte gegen die deutsche Fassung. Die vorhandenen strengen
Katalog-/Hilferevisionstests bleiben erhalten.

## Nicht abgeschlossen

Die 418 dynamischen Ausdrücke sind noch einzeln zu verfolgen (u. a.
Statusmeldungen, zusammengesetzte Labels, Daten aus Modulen und technische
Inhalte); ein direkter Übersetzungsaufruf beweist keine sprachliche Qualität.
Auch über andere APIs erzeugte Texte, Standarddialoge, Accessibility,
Plattform-/Paketierungsdateien, externe Ausgaben, native Rust-/Shell-Komponenten
und alle tatsächlichen Dialogpfade müssen separat betrachtet werden. Das
Inventar ist eine Suchhilfe und weder vollständige Datenflussanalyse noch
Nachweis vollständiger Internationalisierung. Keine globalen Ersetzungen
von Kommandos, Pfaden, Nutzertexten oder technischen Kennungen.

Offen bleiben insbesondere unabhängige sprachliche Qualitätsprüfung, native
Plattformabnahmen, RTL-Dialoge und gemischte technische Eingaben sowie
VisualEdit-Einbettung. Vorschauhinweis bleibt unverändert.


## Zweiter Durchgang – 2.16.67: Prozess- und Wiederherstellungshinweise

Erweitertes Inventar: `output_area.append`, Antwortmodus-Aufrufe und deren
`status_message`-/`prompt_text`-Argumente werden erfasst; gewöhnliche
Listen-`append`-Aufrufe nicht. 100 produktive Python-Dateien, 1.015 Fundstellen:
89 Literale, 474 direkte Übersetzungsaufrufe und 452 weitere Ausdrücke.
Die höhere Zahl ist durch den erweiterten Suchumfang bedingt und kein
Nachweis zusätzlicher Übersetzungsfehler. Keine vollständige Datenflussanalyse.

Konkrete Korrekturen in `shelldeck_terminal_widget.py`: Fortsetzungshinweis
und Status mehrzeiliger Eingaben, generische Prozess-/Befehlsrückfragen,
Verlassen des Antwortmodus mit Esc, inaktive Shell, fehlender unterbrechbarer
Prozess, PTY-/ConPTY-Aktivierungsanzeige und drei Wiederherstellungsmeldungen.
11 zusätzliche Schlüssel in 22 Sprachen; bestehender Schlüssel für den Status
des laufenden Prozesses wiederverwendet. Das Sprachhilfekapitel enthält in
allen Sprachen einen ergänzenden Hinweis. Bereits ausgegebene Hinweise werden
nicht nachträglich umgeschrieben. Tatsächliche Shell-Rückfragen, Befehle,
Passworterkennung, Prozesssteuerung und Bytes zur Shell unverändert.
Der technische Marker `[Restore]` bleibt erhalten. Der feste SUDO_PROMPT
bleibt als Teil der Erkennung absichtlich unangetastet.

Neue Tests führen die echten extrahierten Methoden mit simulierten Prozessen
in allen 22 Sprachen aus, einschließlich abgewiesener Wiederherstellung,
inaktiver Shell, unveränderter UTF-8-Befehle, leerer Antwort und PTY-Anzeige.
Älterer Prompt-Wiederholungstest: fehlende `translate`-Abhängigkeit im
AST-Testaufbau ergänzt, alle bisherigen Erwartungen unverändert.

Offen: weitere dynamische Quellen (u. a. Startargumentfehler, Backend-Details,
Diagnose-/Systemtexte), Qt-Standarddialoge, Accessibility, Installer, native
Plattformabnahmen und unabhängige sprachliche Qualitätsprüfung. Synthetische
Hinweise in einem bereits aktiven Antwortmodus werden bei Sprachwechsel nicht
gezielt nachlokalisiert; externe Rückfragen dürfen dabei nie verändert werden.

## Dritter Durchgang – 2.16.68: Startargumente und Backend-Diagnosen

Erweitert um `queue_terminal_output`: 101 produktive Dateien, 1.032
Fundstellen (90 direkte Literale, 475 direkte Übersetzungsaufrufe, 467
weitere Ausdrücke). Der neue Katalog enthält 14 Schlüssel je Sprache,
insgesamt jetzt 780 Schlüssel je Sprache (17.160 Werte). Inventar zählt
Fundstellen, nicht Übersetzungsfehler. Das zusätzliche direkte Literal ist
in der neu erfassten Ausgabe-API zu beurteilen, nicht blind zu ersetzen.

Die CLI-Auswertung behält das Format `LaunchOptions.errors` und akzeptiert
optional die Sprache (Standard Deutsch). Die App sichert die ursprüngliche
Argumentliste vor Qt und wertet sie mit der geladenen Fenstersprache aus.
Keine Änderung an Argumentgrenzen, unbekannten Optionen, Verzeichnisauflösung
oder dem verzögerten, sitzungsgebundenen Befehlsstart. PTY-Verfügbarkeit,
fehlende Startbefehle, Reader-/Eingabefehler, Puffergrenzen, Shell-Startfehler,
Prozessende und die vollständige Batch-Bash-Datenverlustwarnung sind lokalisiert.
Die Prozessinstanz liest die aktuelle Sprache ihres Hosts. Native Fehlerdetails,
Pfade, Paketinstallationsbefehl, Exitcodes, interne Statuskennungen, Signale,
Fehler-Rückgabewerte und tatsächliche Shell-Eingaben bleiben unverändert.
Keine Neuinstallation oder Backend-Umschaltung durch Sprachwechsel.
Sprachhilfekapitel in 22 Sprachen ergänzt.

Noch offen: Vor-Qt-Startdiagnose in `shelldeck_startup_session.py` (separater
Startpfad vor GUI), weitere dynamische Quellen, Standard-/native Dialoge,
Paketierung, Sprachqualität und Plattformabnahmen. Die bereits ausgegebenen
Prozessmeldungen werden nicht nachträglich umgeschrieben.


## Vierter Durchgang – 2.16.70: Startdiagnosen und Standardmeldungsdialoge

102 produktive Python-Dateien, 1.032 Fundstellen (90 direkte Literale,
475 direkte Übersetzungsaufrufe und 467 weitere Ausdrücke), 782 Schlüssel
je Sprache (17.204 Katalogwerte). Inventar unverändert im Umfang der
Fundstellen, weil die bisherigen direkten QMessageBox-Aufrufe durch
bereits erfasste lokalisierte Helfer ersetzt wurden; der Selbststart-Hinweis
bleibt als zusammengesetzter Ausdruck klassifiziert. Die Vor-Qt-Ausgabe
über stderr wurde separat manuell untersucht und ist kein vom bisherigen
Inventar erfasster GUI-Aufruf.

`language_store_path()` nutzt weiterhin APPDATA bzw. das Heimatverzeichnis
und den bisherigen Dateinamen. Die Vor-Qt-Fehlerbehandlung liest nur auf
Fehlerpfad und benötigt kein Qt. Fehlende/defekte Spracheinstellung fällt
auf Deutsch zurück; keine Änderung von Prozessargumenten, Exitcode,
Sitzungsisolation oder nativen Fehlerdetails. Selbststart-Schutz bleibt
unverändert: unzulässiger automatischer Startbefehl wird nicht ausgeführt.
Sechs direkte QMessageBox-Aufrufe (Schnellbefehle, Tastenkürzel, abgelehnte
Ausführung, Sprachspeicherfehler) verwenden jetzt lokalisierte OK-Taste,
Klartext und RTL/LTR entsprechend der Fenstersprache. Die Sicherheits-
und Bestätigungsregeln bleiben bestehen. Native Dateiauswahldialoge nicht
ersetzt. Sprachhilfe in allen 22 Sprachen ergänzt, bestehende Kapitel
nicht gekürzt. Statische Schlüsselprüfung um tatsächliches Startmodul
erweitert, Assertions unverändert. Die verbleibenden dynamischen Quellen,
Paketierung, sprachliche Qualität und native Plattform-/RTL-Abnahmen
bleiben zu prüfen; Vorschauhinweis bleibt erhalten.


## Fünfter Durchgang – 2.16.71: Paketierung und Batch-Eingabe

103 produktive Python-Dateien, 1.032 Fundstellen (89 direkte Literale,
475 direkte Übersetzungsaufrufe und 468 weitere Ausdrücke), 782 Schlüssel
je Sprache (17.204 Katalogwerte). Der bisher direkt hinterlegte Hinweis
beim abgewiesenen Schreiben in eine beendete Batch-Sitzung verwendet den
bestehenden lokalisierten Datenverlusthinweis. Der Frühreturn bleibt vor
jeder Änderung von Arbeitskontext oder Shell-Eingabe. 22 neue Tests für
alle Sprachen sichern den unveränderten Sperrpfad.

Separates Paketierungsinventar: 4 Desktop-Felder, 4 Setup-/Explorer-Felder
und 1 Startermeldung je Sprache (198 Sprachfassungen einschließlich der
bereits vorhandenen Explorer-Labels); zusätzlich 22 Sprachhilfe-Ergänzungen.
Linux: Standardwerte, Programmname, Befehle, Icons, Kategorien, Aktions-ID
und Maintainer-Skripte unverändert. POSIX-Locale statt Anwendungspräferenz,
`pt_BR` statt interner Kennung `br`; vereinfachtes Chinesisch `zh_CN`/`zh_SG`.
Windows: aktive Setup-Sprache über explizite interne IDs/Aliasse, unbekannte
IDs Deutsch. Optionalität, HKCU-Pfade, Registry-Argumente und Flags erhalten.
Keine Drittanbieter-Sprachdateien. Keine neue Laufzeitabhängigkeit.

Die Tests vergleichen die statischen Paketierungstexte mit den Katalogdaten
und führen den POSIX-Starter in umgeleiteten temporären Installationspfaden
aus. Der eigentliche Inno-Compiler, das externe Setup-Hauptskript und die
Auslieferungspakete (Kompiler Pro) sind nicht verfügbar. Native Assistenten-
sprachen, Paketressourcen, Lizenzhinweise, Upgrade/Deinstallation mit
Benutzerdaten und macOS-Paketierung bleiben zu prüfen. Das Python-Inventar
allein beweist keine vollständige Übersetzung; dynamische Ausdrücke,
Accessibility, Plattformdialoge und sprachliche Qualität bleiben offen.


## Sechster Durchgang – 2.16.72: Sprachqualität und dynamische Hinweise

Die bisherige Sprachhilfe-Einleitung bezeichnete auch Handbuchkapitel noch
als schrittweise übersetzt. In allen 22 Sprachen an den belegten Bestand
angepasst. Der Vorschauhinweis bleibt erhalten; fehlende, veraltete oder
strukturell beschädigte Hilfeübersetzungen fallen auf das vollständige
gekennzeichnete Original zurück. Keine Kapitel oder Programmhilfen gekürzt.

Die vertiefte Prüfung umfasst je Sprache 782 UI-Katalogwerte und 25
Hilfe-UI-Werte (17.754 Werte insgesamt). Platzhalter einschließlich
Formatangaben und Konversionen stimmen überein, keine NUL- oder
Unicode-Ersatzzeichen. In sieben Handbuchkapiteln wurden 120 Inline-Spannen
untersucht: 98 technische Beispiele (unverändert, inklusive Häufigkeit),
17 konkrete Menü-/Bedienbeschriftungen (mit aktuellen Katalogwerten
abgeglichen), fünf ausdrücklich als Prosa bzw. dynamische Clientbeschriftung
klassifizierte Spannen. Alle 22 Sprachfassungen bestehen diese Prüfungen.
Die bestehende Gesamtprüfung für alle 32 Kapitel und 13 Programmhilfen
bleibt erhalten und ist erneut im Manifest enthalten. Keine unabhängige
muttersprachliche Vollprüfung durch diese technischen Checks behaupten.

`tools/audit_i18n_surface.py` ergänzt je Fundstelle `translation_keys` und
`literal_fragments`. Die bisherigen Klassifikationen bleiben unverändert:
103 Quelldateien, 1.032 Fundstellen, 89 Literale, 475 direkte Übersetzungen,
468 Ausdrücke. Von den 468 Ausdrücken enthalten 137 erkennbare verschachtelte
Übersetzungsschlüssel und 48 direkt erkennbare Textfragmente; 34 enthalten
beides. Das sind überlappende Hinweise, keine Fehlerzahlen. Formatargumente,
Variablen, aufgerufene Hilfsfunktionen und technische/benutzerdefinierte
Inhalte erfordern weiterhin Kontextprüfung. Kein Qt-Import oder Ausführen
der untersuchten Quellen für das Audit. Die verbleibende Einzelbewertung,
sprachliche Qualitätsprüfung, native Abnahmen und externe Installer bleiben
offen. Gezielte Tests: 506 bestanden, 2 Qt-Tests übersprungen.


## Siebter Durchgang – 2.16.73: indirekte Befehlsdetails

Die bisherige Erfassung direkter Textfragmente zeigt vor allem technische
Beispiele, Satzzeichen, Produktnamen, Prozentwerte und Übersetzungsaufrufe
mit technischen Daten. Bei der Kontextprüfung indirekter Ausdrücke wie
`setToolTip(tooltip)` und `setText(self.command_task_details_text(task))`
wurde eine tatsächliche Lücke gefunden: `command_task_tooltip_text`,
`command_task_details_text` und `command_task_table_values` erzeugten
noch deutsche Feldnamen, Statuswerte und den Vorbefehlsmarker.
Diese drei Pfade sind lokalisiert, mit gemeinsamer Feldformatierung für
die Detailansichten und Live-Aktualisierung bestehender Zeilen. Die Status-
Schlüssel des globalen Verlaufs werden nur für die Darstellung verwendet.
Die Datenstruktur, Ausgabeinhalte, Befehle und gespeicherten Werte werden
nicht übersetzt; die bisherige Ausgabeauswahl bleibt erhalten.

104 produktive Python-Dateien, weiterhin 1.032 Fundstellen (89 Literale,
475 direkte Übersetzungsaufrufe, 468 Ausdrücke, davon 48 mit direkt
sichtbaren Fragmenten). Die Zahl der Fundstellen bleibt unverändert, weil
hier die indirekte Erzeugung von Texten korrigiert wird. Sieben neue
UI-Schlüssel (789 je Sprache, 17.358 Werte) und 22 Hilfeergänzungen.
Die vollständige Einzelbewertung aller dynamischen Fundstellen ist noch
nicht abgeschlossen. Keine pauschale Klassifizierung als Fehler oder
als vollständig geprüft. Weitere Priorität: indirekte Textquellen,
sprachliche Qualitätsprüfung, native Abnahmen und externe Installer.


## Achter Durchgang – 2.16.74: gezeichnete und stderr-Texte

Das Inventar berücksichtigt zusätzlich häufige QPainter.drawText-Aufrufe
und print-Aufrufe mit explizitem sys.stderr. Die sechs zusätzlich erfassten
Stellen sind zwei korrigierte Meldungen (pyte-Fallback und Fehler der
optionalen Startdiagnose), zwei RTL-Menü-Zeichenoperationen (Text und
Tastenkürzel), ein technisches VT-Zeichen sowie die bereits übersetzte
Startmeldung mit dem Produktpräfix ShellDeck. Keine automatische
Einstufung der technischen Daten als Übersetzungslücke. Andere Overloads,
indirekte Ausgabekanäle und die vollständige Einzelbewertung sind nicht
durch die statische Erfassung nachgewiesen.

105 produktive Python-Dateien, 1.038 Fundstellen (89 Literale, 476 direkte
Übersetzungsaufrufe, 473 Ausdrücke), 791 UI-Schlüssel je Sprache, 17.402
Werte. Hilfe in allen 22 Sprachen ergänzt. 407 gezielte Tests bestanden,
6 Qt-abhängige Tests übersprungen.


## Neunter Durchgang – 2.16.75: einbettbare API und direkte Literale

Die bislang nicht inventarisierten Ausgabepfade append_system_message,
append_output und append_error sind jetzt erfasst. Vier zusätzliche
Fundstellen: drei korrigierte Meldungen der einbettbaren Komponente und
ein bereits übersetzter Selbststart-Schutzhinweis. Keine Änderung der
öffentlichen Methoden oder der Behandlung von Ausgaben externer Hosts.
106 produktive Dateien, 1.042 Fundstellen (89 direkte Literale, 477
direkte Übersetzungsaufrufe, 476 Ausdrücke). 794 UI-Schlüssel je Sprache,
17.468 Katalogwerte; drei neue Schlüssel und Hilfe in 22 Sprachen.

Die 89 direkt erfassten Literale sind nun einzeln über einen Regressionstest
klassifiziert: 71 Konstruktor-Initialtexte mit nachgewiesenem Katalog-Setter
und übereinstimmendem deutschem Text; sechs Werkzeugleisten-Initialtexte,
deren Sprachwechsel/Signalblockierung die bestehende Toolbar-Regression
prüft; zwölf technische Namen, Symbole, die in der Diagnosehilfe
dokumentierte REC-Markierung, Tastennamen und stabile Vorgabe-Dateinamen.
Der Test meldet zusätzliche oder veränderte direkte Literale, statt sie
pauschal als übersetzt zu bewerten. Die dynamischen Fundstellen und nicht
erfassten APIs benötigen weiterhin Kontextprüfung. Native Host-Integration,
Plattformtests und unabhängige sprachliche Qualitätsprüfung bleiben offen.


## 2.16.76 – Nachverfolgbares dynamisches Inventar und Programmhilfe

`python tools/audit_i18n_surface.py --review-dynamic` vergleicht den aktuellen
Quellbaum mit `docs/i18n_dynamic_review.json`. Jeder Datensatz enthält Datei,
Funktions-/Klassenkontext, Aufruf, Argument, Ausdruck, strukturellen Fingerabdruck,
Bewertungsstatus und Begründung. Zeilenverschiebungen ändern die Identität nicht;
neue/geänderte Ausdrücke und entfernte Fundstellen werden separat gemeldet.
Doppelte Vorkommen werden nicht zusammengefasst. Das Werkzeug bleibt rein lesend.
Es prüft **keine** vollständige Datenflussanalyse; Änderungen an vorgeschalteten
Textlieferanten können bei unverändertem Aufruf weitere Nachprüfung erfordern.

Die Suche erfasst jetzt auch mehrargumentige Formularzeilen (addRow) und
Einargument-setFormat-Aufrufe, jedoch nicht die Formatierung des Syntaxhighlighters.
107 produktive Python-Dateien, 1.076 Fundstellen: 89 direkte Literale,
507 direkte Übersetzungsaufrufe und 480 dynamische Ausdrücke. 34 zusätzliche
Fundstellen aufgrund des erweiterten Suchumfangs. Keine neue direkte Textlücke
bei den zusätzlichen Formular-/Fortschrittsaufrufen festgestellt.

| Status | Anzahl | Bedeutung |
|---|---:|---|
| fragment_reviewed | 52 | Fest erkennbare Fragmente einzeln bewertet; keine pauschale Aussage über interpolierte Werte |
| data_reviewed | 55 | Technische bzw. Nutzer-/Prozessdaten, keine Übersetzung an dieser Stelle |
| nontext_parent | 22 | Elternobjekte statt Textargumenten |
| traced_helper | 17 | Konkrete Textlieferanten/Renderer nachvollzogen |
| translation_reference | 108 | Katalogreferenzen erkannt; verbleibende Alternativpfade und Argumente nicht pauschal abgenommen |
| action_reference | 140 | QAction-Übergaben; Erzeugung und Aktualisierung separat nachweisen |
| pending_trace | 86 | Weitere Einzelprüfung der Herkunft notwendig |

Die Zahlen sind **keine** Anzahl fehlender Übersetzungen. Insbesondere die
140 Aktionsreferenzen und 108 Katalogreferenzen werden nicht automatisch als
vollständig übersetzt markiert. Neue und veränderte Fundstellen erfordern
explizite Aktualisierung des Inventars; der Regressionstest meldet Abweichungen.
Außerhalb der erfassten Aufrufarten sind weitere Textquellen möglich.

Programmhilfe: Beschädigte äußere Übersetzungsdatensätze (auch bei korrekt
passendem Quell-Digest, aber ungültiger Sprachzuordnung) fallen vollständig
auf das deutsche Original zurück. Die automatisch erzeugte Überschrift für
eigene unstrukturierte Programmhilfen verwendet einen neuen Schlüssel in
22 Sprachen; eigene Kapitelüberschriften, Befehle und Hilfetexte bleiben
unverändert. Die Sprachhilfe ist in 22 Sprachen ergänzt. Die 32 Handbuchkapitel
und 13 integrierten Programmhilfen bleiben vollständig erhalten.


## 2.16.77 – Nachweis vorgelagerter Textquellen

55 der 86 zuvor offenen Herkunftsprüfungen wurden im Quellcode einzeln
bewertet: 30 Textlieferanten bzw. Darstellungswege und 25 bewusst
unveränderte technische oder benutzerdefinierte Werte. Die geprüften
Bereiche umfassen Menüpositionen, Backend-Namen, Profile/Workspaces,
gespeicherte Pfade, Befehlsauswahl, Installationsrückmeldungen, Farb-
dialogtitel, Startdiagnosen, Systemintegration, Hilfe, Schnellbefehle
und Terminal-/Befehlsdetails. 124 explizite Quellreferenzen auf 63
unterschiedliche Funktionsbereiche dokumentieren die geprüften Quellen.

| Status | Anzahl |
|---|---:|
| fragment_reviewed | 52 |
| data_reviewed | 80 |
| nontext_parent | 22 |
| traced_helper | 47 |
| translation_reference | 108 |
| action_reference | 140 |
| pending_trace | 31 |
| Gesamt | 480 |

Die Option `--review-dynamic` meldet zusätzlich `changed_sources`.
Für die 55 mit Quellenreferenzen versehenen Einträge werden die
angegebenen AST-Funktionsbereiche (einschließlich verschachtelter
Funktionen) auf Änderungen oder Wegfall geprüft. Kommentare und reine
Zeilenverschiebungen bleiben ohne Auswirkung. Auch bei unverändertem
Anzeigeausdruck kann eine geänderte vorgelagerte Funktion eine neue
Prüfung erfordern. Der Test weist Änderungen, fehlende Funktionen und
fehlende Dateien nach. Ein unveränderter Fingerabdruck bedeutet nur, dass
die ausdrücklich überprüfte Quelle unverändert geblieben ist; weder
transitive Datenflussanalyse noch sprachliche Qualität werden damit
automatisch bewiesen. Bei `changed_sources` darf die bisherige Bewertung
nicht ungeprüft weiterverwendet werden. Auch die 31 offenen Quellen und
140 Aktions-/108 Katalogreferenzen bleiben getrennt zu prüfen.

Keine neuen Oberflächentexte, Übersetzungen oder Hilfeinhalte. Kein
Eingriff in Laufzeitlogik, Benutzerdaten oder Sicherheitsmechanismen.
107 produktive Dateien, 1.076 Fundstellen, 795 Schlüssel je Sprache
unverändert.


## 2.16.78 – Aktionskonstruktionen und weitere Textlieferanten

140 bisher offene Aktionsreferenzen sind anhand der QAction-Konstruktoren
und gegebenenfalls _language_targets, update_labels, Menü-Neuaufbau und
vorgelagerten Lieferanten bewertet. Mehrfachverwendung einer Aktion und
alternative Konstruktionen bleiben getrennt im Inventar; bei gemeinsamem
Ausdruck sind alle zugehörigen Konstruktoren dokumentiert. Technische
Backendnamen, Sprach-Eigenbezeichnungen und gespeicherte Daten werden
bewusst nicht übersetzt. Die Aktionsnachweise speichern action_labels,
catalog_keys und sources und werden im Auditbericht mit ausgegeben.
Sieben weitere offene Quellen sind bewertet (Produkt-/Versionsname,
Sprachnamen, Tab-Standardname, Ablehnungsgrund und zwei Promptquellen).

| Status | Anzahl |
|---|---:|
| fragment_reviewed | 52 |
| data_reviewed | 84 |
| nontext_parent | 22 |
| traced_helper | 50 |
| translation_reference | 108 |
| action_reviewed | 140 |
| pending_trace | 24 |
| Gesamt | 480 |

446 Quellreferenzen auf 85 Funktionsbereiche, 202 Einträge mit Quellen.
Tests überprüfen die tatsächlichen Konstruktoren und Katalogschlüssel,
die registrierten Textsetter in 22 Sprachen, unveränderte technische
Produktnamen und Erkennung geänderter Quellen auch bei gleichem addAction.
Statische Prüfung bedeutet keine vollständige native GUI-Abnahme.
24 allgemeine Textquellen sowie 108 Katalogreferenzen/Alternativpfade
bleiben zu untersuchen. Keine Änderung der Anwendungstexte, Hilfe oder
Shell-Funktionen.


## 2.16.79 – Abschluss des erfassten dynamischen Inventars

Alle 132 bisher offenen Einträge im vorhandenen Inventar sind bewertet.
108 Katalogreferenzen enthalten 110 verschiedene Schlüssel und 83 direkt
formatierte Aufrufe; tatsächliche Formatargumente werden gegen alle 22
Kataloge geprüft. Zusammengesetzte Anzeigen berücksichtigen zusätzlich
technische Daten, übersetzte Lieferanten und Alternativpfade. 24 allgemeine
Weiterleitungsstellen wurden über ihre lokalen Aufrufer und bekannten
Textlieferanten untersucht. Fremde Hosttexte, Nutzereingaben und native
Fehlerdetails bleiben absichtlich unverändert.

| Status | Anzahl |
|---|---:|
| fragment_reviewed | 52 |
| data_reviewed | 84 |
| nontext_parent | 22 |
| traced_helper | 50 |
| catalog_reviewed | 108 |
| action_reviewed | 140 |
| forwarding_reviewed | 24 |
| pending_trace / translation_reference / action_reference | 0 |
| Gesamt | 480 |

334 Einträge mit 946 Quellreferenzen auf 250 Funktionsbereiche. Die separate
Datei `docs/i18n_forwarding_callers.json` inventarisiert 204 lokale Aufrufe in
14 Gruppen einschließlich bekannter Weiterleitungshilfen. Das Audit meldet
`changed_caller_groups` zusätzlich zu `changed_sources`, `new`, `stale`.
Neue/geänderte/doppelte Aufrufe werden erfasst; reine Kommentare und
Zeilenverschiebungen ändern die strukturelle Identität nicht. Die ASTs werden
je Prüfdurchlauf wiederverwendet, nicht über mehrere Prüfungen gecacht.
Die neuen Statuswerte verlangen konkrete Evidenz, keine bloße Umbenennung.
Die bisherige strenge Inventar- und Katalogprüfung bleibt erhalten.

Keine neue Übersetzungslücke in den 132 untersuchten Fundstellen. Keine
Änderung an UI-Katalogen (795 Schlüssel je Sprache, 17.490 Werte), Hilfe oder
Anwendungslaufzeit. Der Abschluss bezieht sich ausschließlich auf das
vorhandene Inventar (89 Literale, 507 direkte Katalogaufrufe, 480 dynamische
Ausdrücke), nicht auf unbekannte Textquellen, externe Aufrufer, beliebige
indirekte Aliase oder vollständige Datenflussanalyse. Sprachliche Qualität,
GUI-/Plattform-/Paketabnahmen und Einbettung sind gesondert nachzuweisen.
