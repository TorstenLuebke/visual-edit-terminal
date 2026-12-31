# ShellDeck – aktueller Projektstand vom 31.12.2026


## Aktueller Arbeitsauftrag – Automatische Schnellbefehlsgruppierung (112–114)

- Basis: Git-Export `visual-edit-terminal_GIT_ZIP_20261231-110642.zip`, HEAD `fb005336c5d59943219581558d1698ec31459b3e`, 493/493 SHA-256- und Größenprüfungen bestanden, Version 2.16.119. Nutzer bestätigt Installation 109–111, Integrität bestanden, 1691 lokale Manifesttests bestanden, keine Fehler/Übersprünge, 82,60 s. Gesonderte grafische Farbabnahme nicht aus dem Testbericht ableiten.
- Neue Lieferung 2.16.120: 112 regelbasierte Gruppierung mit fünf Analysemodi, Vorschau, manueller Korrektur, optionaler neuer Gruppen/Farben, Schutz von Projektbindungen, bedingter Rücknahme innerhalb derselben Sitzung; 113 statische Offline-Hilfe, Übersetzungsinventur, Regressionstests; 114 Projektstand, Anleitung und Version. 22 Sprachen für UI und Hilfe. Kein KI-Aufruf, keine Befehlsausführung, keine neuen Laufzeitabhängigkeiten/Timer. Grenzen und praktische Abnahme in `docs/schnellbefehle_216120.md`.
- Container: 53 neue Tests bestanden, 2 Qt-abhängige übersprungen. Zusätzliche explorative breite Regression über 87 Dateien: 2421 bestanden, 75 fehlgeschlagen, 117 übersprungen, 4 Setupfehler, 15 Untertests bestanden. 74 Fehlschläge auf unveränderter Basis anhand identischer Testidentitäten reproduziert; der im breiten Lauf fehlgeschlagene Bash-Abbruchtest bestand beim isolierten Basisvergleich (frühere Basisbefunde dokumentiert). Vier Setupfehler und Smoke-Test wegen fehlendem PySide6; Python 3.13, pyte fehlt. Gezieltes Liefermanifest 50 fachlich betroffene und benachbarte Dateien, exakte frühere 74-Dateien-Liste nicht verfügbar. Abschließender gezielter Lauf: 1216 bestanden, 0 Fehlschläge, 72 übersprungen, 4 Setupfehler (fehlendes PySide6), 13 Untertests bestanden, 65,69 s. Keine Altprüfung entfernt oder abgeschwächt; keine Gesamtfreigabe. Breite und native Produktabnahme vor Meilensteinabschluss erforderlich.
- Nächste globale Patchnummer **115** nach Installation. Lokale Manifest- und praktische GUI-Abnahme offen. Je nach Befund 0–2 Korrekturpatches; danach breite Regression, offene Leistungs-/Plattformprüfung und Abschluss des Entwicklungsabschnitts. Keine Abschlussfreigabe vor den erforderlichen Nachweisen.


## Aktueller Arbeitsauftrag – Sichtbare Schnellbefehlsfarben und erweiterte Tastenkürzel (109–111)

- Basis: 2.16.118 / 107–108 lokal installiert, SHA-256 bestätigt, 1611 Manifesttests bestanden, keine Fehler/Übersprünge, 81,66 s. Bericht `manifest_test_04e0d90740024461a1d510add4d0b114.json`. Praxisbefund: Gruppen-/Befehlsfarben in Verwaltung sichtbar, nicht in Schnellbefehlsleiste; Anwender fordert getrennte Text-/Hintergrundfarben, Symbole, automatische Farbzuweisung und frei belegbare Funktionstasten mit Systemkonfliktprüfung.
- Lieferung 2.16.119 / 109–111, lokale Abnahme offen: eigene Item-Zeichenroutine für farbige Listeneinträge, getrennte Hintergrund-/Textfarben, Gruppen- und Befehlssymbole, Kontextmenü, automatische Farbzuweisung mit Vorschau (Gruppen/Befehle/beide, drei Paletten, vorhandene Farben optional überschreiben), sofortige Speicherung und Aktualisierung. Direkte Tastenerfassung für Fensteraktionen, Funktionstasten mit zugelassenen Modifikatoren sowie Strg+Bild auf/ab; Hilfe und Schnellbefehlsleiste konfigurierbar, bekannte System-/interne Konflikte und reservierte Terminalkombinationen prüfen. Keine globalen Systemkürzel. Unbekannte fremde Desktopbelegungen nicht vollständig ermittelbar. Kataloge und Hilfe für 22 Sprachen angepasst.
- Container: neuer gezielter Testlauf 48 bestanden, 2 übersprungen (fehlendes Qt); Audit-/Hilferegression 134 bestanden. Breite Regression vor reiner Versions-/Dokumentationsänderung: 1482 bestanden, 11 Untertests bestanden, 208 übersprungen, 1 Fehlschlag, 86,05 s. `test_real_bash_interrupt_and_precommand`: identischer Statusfehler auf unveränderter 2.16.117-Basis zuvor reproduziert; keine neue Ursache nachgewiesen. Python 3.13, PySide6 und pyte fehlen; keine native GUI-, Windows-/macOS- oder Leistungsmessung. Lokale Manifestabnahme erforderlich. Keine Änderungen an der Bash-Prozessengine. Keine vollständige Produktfreigabe.
- Nächste globale Patchnummer **112**. Neuer Anwenderwunsch: automatische Gruppierung nach Namen, Befehl, Name mit Befehls-Fallback oder Befehl mit Namens-Fallback. Vorschau mit manueller Korrektur, fehlende Gruppen nach Bestätigung erstellen, standardmäßig nur Ungruppiert bearbeiten; unklare Fälle dort belassen. Keine Befehlsausführung, keine KI-/Netzwerkpflicht; bestehende IDs, Befehle, Zielprofile, Tastenkürzel und projektbezogene Sichtbarkeit erhalten. Konflikte mit projektgebundenen Gruppen explizit anzeigen, nicht stillschweigend umsortieren. UI und Hilfe in allen 22 Sprachen, Tests für Gruppierung, Mehrdeutigkeit, Migration, Abbruch, Datenintegrität und Projektbindung. Noch nicht implementiert; als separate Serie nach lokaler Abnahme 109–111. Grobe Schätzung 3–5 funktionale Einzelpatches, abhängig von der vorhandenen Gruppenstruktur und nativer Abnahme.


## Aktueller Arbeitsauftrag – Schnellbefehlsleiste: Position und Individualisierung (107–108)

- Basis: lokal bestätigte Serie 104–106 / 2.16.117, 1573 Manifesttests bestanden, keine Fehlschläge/Testfehler/Übersprünge, 77,42 s, SHA-256-Integrität bestanden. Bericht `manifest_test_bb4ba00917f943c584e9b96379cc229b.json`. Quellstand aus dem geprüften Git-Export vom 31.12.2026 (2.16.113) und bestätigten Folgeserien fortgeschrieben. Anwender meldet schlecht sichtbare Kontrollkästchen in den zentralen Einstellungen.
- Lieferung 2.16.118 / 107–108 (lokale Abnahme offen): vier feste Dockpositionen über Einstellungen → Schnellbefehle bzw. bestehendes Ansichtsmenü, horizontale einzeilige Anordnung mit seitlichem Scrollen, vertikale Breiten und Auto-Hide erhalten, kein freies schwebendes Dock. Individuelle Leisten-, Gruppen- und Befehlsfarben, validierte RGB-Hexwerte mit kontrastierendem Text, Befehlsfarbe hat Vorrang vor Gruppenfarbe, optionales Symbol aus fester Auswahl. Entfernen eigener Farben möglich; Gruppenfarben bleiben lokal, beim Umbenennen erhalten und beim Auflösen entfernt; einzelne Befehlsfarben und Symbole bleiben auch im Gruppen-Export/Import erhalten. Befehlsinhalt, Zielprofil, Tastenkürzel, Ausführung und Projektbindung bleiben unabhängig von der Darstellung. Kontrastreiche Rahmen und unterschiedliche Füllung der Kontrollkästchen im Anwendungsdesign. Keine zusätzlichen Pflichtabhängigkeiten oder Timer.
- Verbindliche Anwenderpräzisierung: sämtliche neuen und geänderten Benutzertexte sowie die integrierte Hilfe weiterhin in allen 22 unterstützten Sprachen aktualisieren; auch neue Farbauswahl und Rücksetzfunktion, Andockpositionen, Symbole und Bedienhinweise berücksichtigen. Keine nur deutsch/englischen Erweiterungen. Sprachkatalog, Hilfekapitel und Übersetzungsinventur im selben Patchzyklus geprüft. Fachliche Muttersprachlerprüfung aller Übersetzungen sowie native RTL-/GUI-Abnahme bleiben offen.
- Container: gezielte Prüfung 287 bestanden, 4 übersprungen (fehlendes Qt), 10,95 s. Breiter Lauf über 72 Manifestdateien: 1405 bestanden, 11 Untertests bestanden, 205 übersprungen, 1 Fehlschlag, 91,69 s. `test_real_bash_interrupt_and_precommand`: derselbe Fehler (Status bleibt running statt failure/130 nach Strg+C) auf unveränderter 2.16.117-Quellbasis separat reproduziert; Test und Terminalengine unverändert, keine grüne Gesamtregression behaupten. Python 3.13 im Container, Syntax für Python 3.12 geprüft, PySide6 und pyte fehlen. Native GUI-/Plattformprüfung und zurückgestellte Leistungsmessung bleiben offen. Manifest enthält alle bisherigen 71 Dateien plus neue Prüfdatei.
- Praktische Prüfung gemäß `docs/schnellbefehle_216118.md`, insbesondere Kontrollkästchen, vier Dockpositionen, horizontales Verschieben der Befehle, Farben, Neustart, Sprachwechsel. Nächste globale Patchnummer **109**. Restaufwand je nach nativem Befund 0–2 Korrekturen, danach geeignete Abschluss-/Commit-Entscheidung und Ziel 6; keine vollständige Produktfreigabe.


## Aktueller Arbeitsauftrag – Direkt eingebettete zentrale Einstellungen (104–106)

- Basis: 2.16.116 / 101–103, lokal installiert und SHA-256 bestätigt. Manifest lokal 1501 bestanden, 1 fehlgeschlagen, 0 Testfehler/Übersprünge, 75,73 s; Bericht `manifest_test_890e8448f70c4558b3bab639b95b9ef6.json`. Fehler `test_real_dock_language_and_editor_preserve_commands`: alter Tooltip-Sollwert ohne vollständigen Befehlsnamen; beide Tooltip-Sollwerte an die neue Darstellung angepasst, ursprüngliche Daten-/Sprachwechselprüfungen erhalten. Schnellbefehlsverwaltung praktisch bestätigt.
- Anwenderpräzisierung: ein Einstellungsmenü, Kategorien links, direkte Formulare rechts, Anwenden/Abbrechen/OK nach VisualEdit-Vorbild. Lieferung 2.16.117 / 104–106: zentraler Zugang ohne bisherigen Einstellungs-Untermenübaum (macOS native Menüleiste: ein Öffnungseintrag); Lazy-Erzeugung der Kategorien, Suche, direkt eingebettete Formulare einschließlich Sprache, Startordner/-befehl, Schrift und Design mit Entwurf, Zoom, Terminal-Standards, Vorbefehl, History/Scrollback, Tab-Vorschau, Schnellbefehlsverwaltung und Darstellung, Tastenkürzel, Profile, Workspaces, KI und Systemintegration. Einzeloperationen (Profil-/Workspace-/Gruppenverwaltung, aktueller Tab mit Shell-/Enginewechsel, Systemaktionen, Datei-/Farbauswahl) behalten ihre bisherigen gezielten Dialoge bzw. unmittelbare Wirkung. Gemeinsames Anwenden für geänderte geöffnete Formulare; keine globale Transaktion über die verschiedenen persistenten Speicher, bereits angewandte Änderungen bleiben bei einem Fehler erhalten. Bestehende Terminaltechnik und Befehlsausführung unverändert. Hilfe und UI-Kataloge für 22 Sprachen angepasst; native GUI und Übersetzungsdarstellung müssen lokal geprüft werden.
- Container: erster breiter Lauf 1348 bestanden, 23 fehlgeschlagen, 201 übersprungen, 11 Untertests bestanden, 75,65 s. Davon 21 Alt-Sollwerte für geänderten KI-Hilfepfad und 1 Alt-Sollwert der Kataloginventur, anschließend korrigiert; 1 Bash-Abbruchtest (`test_real_bash_interrupt_and_precommand`) unverändert, auch auf unveränderter 2.16.116-Basis isoliert reproduziert. Gezielte Wiederholung nach Anpassungen und Versionsanhebung: 280 bestanden, 6 übersprungen, 1 fehlgeschlagen (derselbe Bash-Abbruchtest). Keine vollständige Wiederholung nach Korrekturen; Manifest mit 71 Dateien. Python-3.13-Container ohne PySide6 und pyte, daher native GUI-Abnahme ausstehend. Kein Commit des Anwenderprojekts bis bestätigter Abnahme. Nächste globale Patchnummer **107**.
- Praktische Abnahme gemäß `docs/einstellungen_216117.md`. Weitere Individualisierung von Schnellbefehlsfarben/-symbolen, vollständige Zentralisierung verbleibender Einzeloperationen und Leistungsmessung bleiben offen.

## Aktueller Arbeitsauftrag – Zentrale Einstellungen und Schnellbefehlsverwaltung (101–103)

- Basis: GitDesk-Export `visual-edit-terminal_GIT_ZIP_20261231-075020.zip`, 474/474 SHA-256- und Größenprüfungen, Version 2.16.113. Bestätigte Serien 096–098 und 099–100 erfolgreich nachgespielt; Basis 2.16.115. Lokale Abnahme 099–100: 1397 Manifesttests bestanden, keine Fehlschläge/Testfehler/Übersprünge, 62,02 s, Integrität bestanden; farbige Tabvorschau und Rahmen sichtbar. Bericht `manifest_test_b689d3480bae47779dec71c75957c6a3.json`.
- Anwenderauftrag: Einstellungsverwaltung zentralisieren und Schnellbefehlsgruppen sowie Leiste komfortabler gestalten. Lieferung 2.16.116 / 101–103: zentraler Navigator mit Kategorien, Suche über alle Kategorien, wiederverwendeten Originalaktionen und zuletzt gewählter Kategorie pro Sitzung. Schnellbefehlsverwaltung unabhängig vom Leistenfilter über Ansicht → Schnellbefehle → Buttons verwalten bzw. Zahnrad. Gruppen erstellen (einschließlich leerer), Reihenfolge speichern, bestehende Gruppenverwaltung mit Projektbindung/Umbenennen/Auflösen, Mehrfachzuordnung, Import/Export und vorhandene Befehlsbearbeitung. Keine Befehlsausführung in der Verwaltung; Gruppenzuordnung ändert bewusst die geltende Projektbindung. Bestehende Schnellbefehlsdatei, IDs, Befehlstexte, Tastenkürzel, Profile, Clear/Vorbefehl, Ausführung und Drag-and-drop erhalten. Gruppenüberschriften fett mit Palettenfarben, Befehle richtungsabhängig ausgerichtet, Name im Tooltip. 22 Sprachen und Hilfe aktualisiert, keine neuen Laufzeitabhängigkeiten/Timer.
- Gezielter Containerlauf vor Abschluss: 454 bestanden, 13 übersprungen (fehlendes Qt). Breiter Lauf über 68 Manifestdateien vor Korrektur des Testadapters: 1301 bestanden, 11 Untertests bestanden, 199 übersprungen, zwei Fehlschläge, 71,83 s. Ein bereits in der Basis dokumentierter gruppenabhängiger Bash-Abbruchfehler, ein durch neue Bedienelemente notwendiger Testadapter (`test_dock_retranslation_only_changes_labels`). Letzterer aktualisiert und um Zahnrad/Tooltip-Verträge erweitert, bisherige Datenintegritätsprüfungen erhalten. Anschließende Wiederholung inklusive Bash-Abbruch, neuer Modell-/Sprachtests und Versionsprüfung: 70 bestanden, 3 übersprungen. Gesamtregression nach dieser Korrektur nicht erneut ausgeführt; lokale Manifestabnahme erforderlich. Python 3.13, PySide6 und pyte im Container fehlen. Keine native GUI- oder plattformübergreifende Abnahme behaupten.
- Praktische Prüfung gemäß `docs/einstellungen_216116.md`; ausstehend: vollständig eingebettete Einstellungsseiten, anwendungseinheitliches Übernehmen/Abbrechen soweit fachlich sinnvoll, dauerhafte Kategorieauswahl über Neustarts, individuelle Gruppen-/Befehlsfarben und Symbole, Dichte/Schriftoptionen, weitere Vereinfachung der Hauptmenüs, native Leistungsmessung und plattformübergreifende Gesamtprüfung. Bestehende Terminaltechnik unangetastet. Nächste globale Patchnummer **104**. Kein weiterer Commit vor bestätigter geeigneter Teilabnahme. Restumfang nach praktischer Abnahme der ersten Integrationsstufe festlegen; Ziel 6 bleibt offen.

## Aktueller Arbeitsauftrag – Farbige Tabvorschau und Kontrollkästchen (099–100)

- 096–098 lokal installiert: 1387 bestandene Manifesttests, keine Fehlschläge, Testfehler oder Übersprünge, 61,84 s, SHA-256-Integrität bestanden (Bericht `manifest_test_854314f90ef8462cbf51e9a5169c8785.json`). Profilziel und Beschriftung der Bereinigung im Dialog sichtbar; tatsächliche Ausführung und plattformübergreifende Abnahme nicht allein daraus ableitbar.
- Neue Lieferung 2.16.115: Ansicht → Tab-Miniaturvorschau in Farbe separat, standardmäßig aus und lokal gespeichert. Vorschau mit dauerhaftem Rahmen; optional Text-/Hintergrundfarben einschließlich inverser VT-Zellen aus vorhandenen Daten, klassischer Textmodus aus vorhandenen Dokumentformaten. Weiterhin eine Vorschau, 500 ms Verzögerung, höchstens vier Prüfungen pro Sekunde, maximal 24 Zeilen/100 Zellen bzw. Zeichen; kein Bildschirmfoto, kein Tabwechsel, keine Speicherung von Terminalinhalten. Farbige Textminiatur, keine pixelidentische Abbildung des Terminals. Kontrollfelder im Schnellbefehldialog mit kontrastreichen Zuständen; bisherige Bereinigungslogik unverändert. Hilfe in allen 22 Sprachen ergänzt.
- Gezielter Regressionslauf mit Versionstests: 420 bestanden, 10 übersprungen (fehlendes Qt), 1 Fehler beim bestehenden nativen Bash-Abbruchtest im gemeinsamen Lauf; unveränderter Ausgangsstand reproduziert denselben Fehler (24 bestanden, 4 übersprungen, 1 Fehler im Tabmonitor-Testmodul). Einzeltest jeweils auf Ausgangs- und Zielstand bestanden. Ursache des Gruppeneffekts nicht abschließend geklärt; keine Änderung/Abschwächung des Abbruchtests. Python 3.13 im Container, PySide6 und pyte fehlen. Native GUI, Leistung und Windows/macOS weiterhin offen. Übersetzungsinventur der geänderten UI-Quellen neu geprüft, zwei zusätzliche direkt lokalisierte Aufrufe; vorhandene Sollbedingungen bleiben bestehen. Die frühere Manifest-Auswahl bleibt vollständig erhalten, neue Vorschautests ergänzt.
- Praktisch prüfen: beide Vorschauoptionen, htop-Farben einschließlich Hintergründe, Rahmen bei hellem/dunklem Design, Verlassen des Tabs, sichtbare Kontrollfelder und clear/cls an/aus, Neustart. Keine vollständige Produktfreigabe. Nächste globale Patchnummer **101**, Restaufwand 0–2 Korrekturen je nach nativer Abnahme, danach Ziel 6 (Gesamtprüfung inklusive Leistungsmessung).

## Aktueller Arbeitsauftrag – Profilziel und Ausgabebereinigung (096–098)

- Basis: vollständiger GitDesk-Export `visual-edit-terminal_GIT_ZIP_20261231-075020.zip`, Version 2.16.113, HEAD `fb005336c5d59943219581558d1698ec31459b3e`, 474/474 SHA-256- und Größenprüfungen bestanden; organisatorische Lieferung 095 in der Quellbasis vorhanden. Letzter bestätigter funktionaler Stand 2.16.112 / 093–094: 1288 Manifesttests bestanden, keine Fehlschläge, Testfehler oder Übersprünge, 40,07 s, Integrität bestanden und praktische Drag-and-drop-Abnahme positiv. Ziel 5 in diesem Umfang abgeschlossen; Commit/Push nicht unabhängig geprüft.
- Neue Lieferung 2.16.114: pro Schnellbefehl Profilziel oder bisheriges aktuelles/neues Tab-Ziel, Wiederverwendung nach Profilherkunft (aktueller passender Tab bevorzugt), bei Fehlen Öffnung des gespeicherten Profils. Bei einem Profil mit eigener Startaktion oder Ollama-Client erst nach erneutem bewussten Klick bei freier Shell ausführen; kein ungeprüftes Hinterherschicken. Bestehende Projektordnerbindung und Eingabeschutz bleiben erhalten, kein automatisches Ausweichziel. Optionale Shell-Ausgabebereinigung clear/cls pro Befehl, unabhängig vom Vorbefehl. Einstellungen lokal persistent, nicht im Gruppenexport. 22 Sprachen und Hilfe aktualisiert; keine neue Laufzeitabhängigkeit.
- Prüfung im Container: 396 gezielte Tests bestanden, 9 Qt-abhängige übersprungen (15,15 s). Breiter Lauf über 63 Manifestdateien vor Korrektur eines Alt-Testobjekts: 1150 bestanden, 11 Untertests bestanden, 191 übersprungen, 22 Fehlschläge (60,98 s). Alle 22 Fehlschläge in unveränderter Exportbasis reproduziert: Kontextmenü-Testobjekt berücksichtigt den vorhandenen Befehlseditor nicht. Testadapter und erwartete Aktionspositionen korrigiert, vorhandene Kriterien beibehalten, zusätzliche Prüfung des Editor-Callbacks. Wiederholung beider Kontextmenü-Testdateien: 68 bestanden, 1 übersprungen (31,55 s). Gesamtlauf danach nicht erneut durchgeführt; Manifest enthält beide Dateien (64 insgesamt). Versionstests nach Versionsanhebung 7/7. Python-3.12-Grammatikprüfung, Python-3.13-Testumgebung. PySide6 und pyte fehlen; keine native GUI-Abnahme behaupten. Keine vollständige Produktfreigabe.
- Praktische Abnahme gemäß `docs/schnellbefehle_profilziel_216114.md`, insbesondere Profil-Neuanlage, belegter Tab, Bereinigung, Neustart und native Windows-Shells. Leistungsmessung und plattformspezifische Gesamtprüfung weiterhin offen. Nächste Patchnummer **099**, Restaufwand bei Befunden gezielte Korrekturen (geschätzt 0–2). Danach Ziel 6 gemäß Regelkern 1.2 fortsetzen.

## Projektübergreifende Regelaktualisierung 1.2 – 29.12.2026

Aktuelle organisatorische Lieferung: gemeinsamer Regelkern 1.2 in `ENTWICKLUNGSREGELN.md`. Die bestehende Projektstrategie und alle projektspezifischen Vorgaben bleiben gültig; ältere Versionsangaben zum gemeinsamen Regelkern sind historische Angaben. Die vorhandene `AGENTS.md` verweist bereits auf die verbindlichen Referenzen. Dauerhafte Vorgaben gehören in diese Dateien, nicht ausschließlich in die KI-Erinnerung.

- Dokumentationslieferung 095 gemäß der im vorliegenden Projektstand genannten nächsten Nummer; nach bestätigter Installation nächste globale Patchnummer 096. Frühere Nummernangaben in historischen Abschnitten bleiben unverändert und sind keine neueren Lieferstände.
- Basis: aktueller projektbezogener Regeldateien-Export `Alle_Projekte_Entwicklungsregeln_20261229-195925.zip`; vier Referenzen bytegenau gegen Bestandsmanifest geprüft. Kein vollständiger Programmquellstand übergeben; keine funktionale Änderung, keine Versionsanhebung, keine neuen Abnahmen. Installation dieser Dokumentationslieferung ist bis zur Anwenderbestätigung offen. Bestehende bestätigte und offene Funktionsstände bleiben unverändert.
- Verbindliche Prüftermine: bei jeder funktionalen Serie betroffene und benachbarte Verträge prüfen; bei zentralen Änderungen sofort breit prüfen; spätestens nach fünf bestätigten funktionalen Serien seit dem letzten bestätigten breiten Lauf sowie vor fachlichen Meilensteinen vollständig im jeweils erforderlichen Umfang prüfen. Falls der letzte breite Lauf oder dessen Revision/Umfang nicht belegt ist, vor der nächsten funktionalen Serie auf aktueller vollständiger Quellbasis den Ausgangsstand ermitteln und die breite Regression einplanen bzw. ausführen. Die Dokumentationslieferung zählt nicht als funktionale Serie.
- Projektbezogener Prüfrahmen: gesamte anwendbare automatisierte Testsammlung, Architektur-/Integritäts-/Sicherheitsprüfungen sowie Terminal-/PTY-/ConPTY-Verträge, Schnellbefehle, Cursor/Unicode, Projektbindung, eingebettetes Widget, native GUI-, Ressourcen- und Plattformprüfungen. Konkrete Testliste, Plattformen, Sollzahlen, letzte breite/vollständige Nachweise und noch offene Meilensteinbedingungen anhand des nächsten vollständigen Quellstands prüfen und hier fortschreiben; keine neue Freigabe aus diesem Dokument ableiten.
- Keine Testlöschung, stillschweigende Auslassung oder Absenkung der unabhängigen Kriterien. Historische Nachweise erhalten, Fehler nach Regelkern 1.2 klassifizieren. Bereits offene Aufgaben und Abnahmegrenzen nicht umpriorisieren. Keine zusätzliche Infrastruktur nur für diese Regel.


## Aktueller Arbeitsauftrag – Drag-and-drop in Schnellbefehlsgruppen (Ziel 5, 093–094)

- Lokal bestätigt: 2.16.111 / 091–092, Installation und SHA-256-Integrität bestanden, 59 Manifestdateien, 1271 bestandene Tests, 0 Fehlschläge/Testfehler/Übersprünge, 42,32 s. Anwender bestätigt Breitenverstellung im bisherigen Umfang; Screenshot zeigt die breitere Leiste. Drag-and-drop in der Gruppenansicht funktioniert nicht; Ursache im Quellcode: `NoDragDrop` und expliziter Ausschluss der Gruppenansicht im bisherigen Reorder-Pfad, nicht der neue Breitenziehgriff.
- Lieferung 2.16.112 / 093–094: eigener gruppierter Drag-and-drop-Pfad auf der bestehenden QListWidget-Liste. Befehle innerhalb einer Gruppe vor/hinter sichtbaren Einträgen sortieren oder auf Gruppenüberschrift ans Ende ziehen. Gruppenwechsel bei gleicher Projektbindung (auch global), unterschiedliche Bindung bewusst im Bearbeitungsdialog ändern. Keine Ausführung durch Ziehen/Abbruch; IDs, Befehlsinhalte, Hotkeys und nicht betroffene Einträge bleiben erhalten. Persistenz erst nach erfolgreichem Ablagevorgang. Flache Ansicht, Breite, Terminalengine und Auto-Hide bleiben erhalten; während gruppiertem Drag kein Auto-Hide oder periodischer Projektfilter-Neuaufbau. Integrierte Hilfe in 22 Sprachen aktualisiert.
- Quellbasis: Export 2.16.108 (465/465 SHA-256) plus bestätigte Serien 081–092. Gezielte Prüfung 306 bestanden, 8 übersprungen (Qt fehlt); native Mausabnahme und vollständige lokale Manifestprüfung offen. Keine neue Laufzeitabhängigkeit. Hilfe und i18n-Inventur geprüft; Anleitung in `docs/schnellbefehlsgruppen_216110.md`.
- Nächste Schritte: praktische Abnahme der gruppierten Sortierung, Gruppenwechsel, Abbruch ohne Ausführung und Neustart; nach positivem Ergebnis ein Abschlusspatch für Ziel 5, dann Commit und Ziel 6. Restaufwand 0–2 mögliche Funktionskorrekturen (nur bei Befund) und ein Abschlusspatch. Nächste Patchnummer **095**. Leistungsmessung und native Plattformabnahmen weiterhin offen.

## Historischer Arbeitsauftrag – verstellbare Schnellbefehlsleiste (Ziel 5, 091–092)

- Anwenderbestätigung 086–090 / 2.16.110: Installation und SHA-256-Integrität bestanden, 58 Manifestdateien, 1262 bestandene Tests, 0 Fehlschläge/Testfehler/Übersprünge, 39,83 s. Sammelgruppe und Ein-/Ausklappen in den Screenshots sichtbar und allgemeine praktische Rückmeldung positiv. Keine gesonderte manuelle Bestätigung sämtlicher Projektbindungs-/Import-/Editor-Sonderfälle ableiten.
- Neue ausdrückliche Anforderung: Schnellbefehlsbereich mit der Maus breiter/schmaler ziehen. 2.16.111 / 091–092 geliefert, lokale Installation/Abnahme offen. Ziehgriff am inneren Rand, 84–600 logische Pixel, getrennte gespeicherte Breiten für Normal-/Kompaktansicht, Speichern beim Loslassen; Auto-Hide bleibt bei 27 Pixeln, bisherige Standardwerte bleiben 150/94. Keine Terminalrenderer-/PTY-Änderung. Horizontale Scrollleiste entfällt, lange Beschriftungen werden gekürzt, Gruppen-Tooltip und Hover-Kontrast. Tooltip und integrierte Hilfe in 22 Sprachen ergänzt.
- Quellbasis: geprüfter Export 2.16.108, fortgeschrieben mit den lokal bestätigten Serien 081–090. Gezielte Prüfung: 384 bestanden, 8 übersprungen (Qt nicht verfügbar); GUI-Mausereignisse und native Terminal-/Plattformprüfung daher offen. Vollständiges Manifest mit 59 Testdateien beigelegt; keine neue Laufzeitabhängigkeit. Anleitung ergänzt in `docs/schnellbefehlsgruppen_216110.md`.
- Restaufwand Ziel 5: nach praktischer Abnahme der Breite voraussichtlich keine weitere Funktionsänderung, ggf. 1–2 Korrekturen bei Befund und ein Abschlusspatch; nächste Patchnummer 093. Kein Commit vor Abnahme. Zurückgestellte Leistungsmessung und native Plattformabnahmen bleiben offen.

## Historischer Arbeitsauftrag – Schnellbefehlsverwaltung, Serie 086–090 (Ziel 5)

- Basis: vollständiger Git-Export `visual-edit-terminal_GIT_ZIP_20261225-115205.zip` (Version 2.16.108, HEAD `6be3b264a5501d23027d76d720f7538cc6587142`), fortgeschrieben mit den lokal bestätigten Patches 081–085. Lokale Installation 2.16.109 bestätigt: 57 Manifestdateien, 1237 bestandene Tests, 0 Fehlschläge/Testfehler/Übersprünge, 42,53 s, SHA-256-Integrität bestanden. Gruppenfilter praktisch bestätigt; weitere Sonderfälle werden in der neuen Abnahme geprüft.
- Lieferung **2.16.110 / 086–090**, noch nicht lokal installiert: persistente, einzeln ein-/ausklappbare Gruppen, feste sprachunabhängige Sammelgruppe Ungruppiert für alle nicht zugewiesenen Befehle (Gruppenansicht standardmäßig aktiv; explizite flache Ansicht bleibt erhalten), Umbenennen/Auflösen ohne Befehlsverlust, optionale Projektordnerbindung und automatische Filterung, Editorentwurf als Schnellbefehl kopieren ohne Ausführung. Bestehende Daten/Hotkeys bleiben erhalten. Keine ungefragte Suche auf der Festplatte; Projektbindungen bleiben lokal. Ordnerkontext ist ein Bedienungsschutz, kein Sicherheits-Sandboxing. Drag-and-drop in flacher Ansicht. 22 Sprachen und integrierte Hilfe aktualisiert.
- Prüfungen im Container: gezielt 348 bestanden, 7 übersprungen; Gesamtregression vor Versionsanhebung mit 58 Manifestdateien: 1078 bestanden, 11 Untertests bestanden, 1 Fehlschlag im bestehenden Bash-Interrupt-Statustest, 183 übersprungen, 40,36 s. Separate Wiederholung des betroffenen Tests gemeinsam mit Hilfe und Gruppenregression: 46 bestanden, 3 übersprungen. PySide6/pyte fehlen; keine native GUI-Abnahme behaupten. Python 3.13 Testlauf, Syntax zusätzlich für 3.12 prüfen. Keine neuen Laufzeitabhängigkeiten. Die nicht vollständig grüne Gesamtregression bleibt dokumentiert.
- Praktische Abnahme gemäß `docs/schnellbefehlsgruppen_216110.md`: Sammelgruppe, Gruppenklicks, Neustart/Persistenz, Umbenennen/Auflösen, Projektfilter/Hotkeys und Editor-Kopie; Leistungsmessung der Tabfunktionen und native Windows/macOS-Abnahmen weiterhin zurückgestellt/offen. Kein Commit vor erfolgreicher Abnahme. Restaufwand Ziel 5: 0–2 mögliche funktionale Korrekturen und ein Abschlusspatch; nächste Patchnummer 091. Danach Ziel 6 Gesamtprüfung.

## Historischer Arbeitsauftrag – Schnellbefehlsverwaltung, Serie 081–085 (Ziel 5)

- Quellbasis: `visual-edit-terminal_GIT_ZIP_20261225-115205.zip`, HEAD `6be3b264a5501d23027d76d720f7538cc6587142`, 465/465 SHA-256-Prüfsummen, Version 2.16.108 und Patch 080 enthalten. Der Export weist HEAD und Arbeitsdateien nach, nicht einen Push. Letzte bestätigte lokale Manifestabnahme: Patch 079, 1147 Tests, keine Fehler/Übersprünge; Patch 080 ist reine Abschlussdokumentation.
- Lieferung **2.16.109 / 081–085**: Gruppenfeld kompatibel zum bestehenden Schnellbefehlsformat, Filter/Suche über Lupe, Sortierung sichtbarer Einträge ohne Veränderung ausgeblendeter Positionen, sicherer JSON-Gruppenimport/-export, geschützte Übernahme in den Befehlseditor ohne Ausführung. Bestehende Befehle, plattformspezifische Varianten, Hotkeys, Ausführungswege, Vorbefehle und Bestätigung bleiben erhalten. Import erhält neue IDs, keine Hotkeys, Bestätigung ein, Vorbefehl/neuer Tab aus; kein Teilimport. Gruppen global, Filter nur in der laufenden Sitzung; kein Zugriffsschutz. Maximal 250 Befehle.
- UI-Texte und bestehendes Schnellbefehls-Hilfekapitel in 22 Sprachen ergänzt, Quellinventar fortgeschrieben. Anleitung und Grenzen: `docs/schnellbefehlsgruppen_216109.md`.
- Gezielter Lauf: 292 bestanden, 2 übersprungen (Qt). Erster gezielter Lauf hatte einen Fehler wegen des statischen Hilfekatalogvertrags; behoben, unveränderter Test bestanden. Gesamtregression vor Versionsanhebung: 57 Manifestdateien, 1056 bestandene Tests, 11 bestandene Untertests, 1 Fehlschlag im bestehenden Bash-Interrupt-Statustest, 180 übersprungen, 38,00 s; Einzelwiederholung des fehlgeschlagenen Tests erfolgreich. Kein Test geändert, um diesen Fehlschlag zu umgehen. Python-3.12-Grammatikprüfung 382 Dateien, Versionstests 7 bestanden. Laufzeit hier Python 3.13, kein PySide6/pyte. Keine lokale Installation, GUI-Abnahme oder vollständige grüne Regression behaupten.
- Restaufgaben: praktische Abnahme der Gruppen/Filter, Import/Export und Editorübernahme; automatische Projekt-/Workspace-Zuordnung einschließlich Shortcut-Gültigkeit, paralleles Ein-/Ausklappen und Massenbearbeitung der Gruppen, Rückübernahme aus dem Editor. Geschätzt weitere 3–6 funktionale Einzelpatches plus Abschlussdokumentation, abhängig von Abnahme und Gruppenkonzept. Nächste globale Patchnummer **086**. Kein weiterer Commit vor bestätigtem Abschluss. Zurückgestellte Messungen, Sonderfall- und Plattformabnahmen aus früheren Zielen bleiben offen.

## Historischer Arbeitsauftrag – Abschluss Patch 080 (Ziel 4)

- Lokale Installation von Patch 079 / Version 2.16.108 am 25.12.2026 bestätigt: SHA-256-Integrität bestanden, 52 Manifestdateien, 1147 bestandene Tests einschließlich erfasster Untertests, 0 Fehlschläge, 0 Testfehler, 0 übersprungen, 34,13 s. Grundlage: Anwender-Screenshot des PatchZipEinspielers.
- Ursache der zuvor sichtbaren xterm-Sequenzreste geklärt: Der Zuordnungsdialog zeigte Befehlseditor, Vorheriger Tab und Nächster Tab standardmäßig unbelegt. Nach individueller Zuweisung bestätigt der Anwender die Funktion einschließlich Neustart. Keine weiteren Korrekturen der Tastaturweiterleitung erforderlich; die drei Standardbelegungen bleiben absichtlich leer. Kein Nachweis, dass Patch 077 für die Behebung ursächlich erforderlich war; die zusätzlichen Absicherungen und Tests bleiben erhalten.
- Ziel 4 im bestätigten Ubuntu-/Bash-Hauptfensterumfang abgeschlossen; Ziel 4a/4b zuvor funktional abgeschlossen. Noch nicht ausdrücklich manuell bestätigte Sonderfälle (Konfliktdialoge, Deaktivierung und Standardwiederherstellung, interaktive Eingabeschutzfälle, Mausmarkierung/Scrollen bei Fokusverlust), abgedockte Fenster, weitere native Shells und Windows/macOS bleiben für die Gesamtprüfung dokumentiert. Auch die zurückgestellte CPU-/RAM-Messung, Live-Vorschau-Sonderfälle und Tab-Einstellungswiederherstellung aus Ziel 4a/4b bleiben offen. Keine vollständige native Abnahme behaupten.
- Patch 080 ändert ausschließlich diese Projektstanddatei und die technische Abnahmeanleitung `docs/tastenkuerzel_216107.md`; keine Funktionsänderung, keine Versionsanhebung und keine erneute Manifestprüfung vorgesehen. Nach Einspielen Commit und Push in GitDesk durchführen und vollständigen aktuellen Git-ZIP-Export mit Referenzdateien sichern. Commit/Push nicht als bereits ausgeführt behandeln.
- Nächster aktiver Abschnitt nach Sicherung: Ziel 5, erweiterte Schnellbefehlsverwaltung. Vorhandene Schnellbefehle, Profile, Vorbefehle, Tastenzuweisungen und Konfliktschutz inventarisieren; Erweiterungen auf Basis des neuen Exports, mit Erhalt der Ausführung im aktiven Tab und der bestehenden Sicherheitsmechanismen, 22 Sprachen, Hilfe und Regressionstests. Anschließend Ziel 6 (Gesamtprüfung). Restaufwand Ziel 4 im bestätigten Umfang: 0 funktionale Patches; offene Restprüfungen bleiben bestehen. Nächste globale Patchnummer **081**, nächste funktionale Zielversion **2.16.109**.

## Historischer Arbeitsauftrag – Patch 079 (Ziel 4)

- Lokale Installation 077–078 / 2.16.108 bestätigt: SHA-256-Integrität bestanden, 51 Manifestdateien, 1137 bestandene Tests, 0 Fehlschläge/Testfehler/Übersprünge, 34,62 s. Bericht `manifest_test_1acc9406731c48e0bb1eca989314f10a.json`.
- Im Anwenderbild weiterhin Sequenzreste im Bash-Puffer. Keine sichtbare Bestätigung der gespeicherten oder aktuell wirksamen Tastenzuweisungen. Unbelegte Kürzel werden absichtlich weitergegeben; keine weitere Änderung der Eingabelogik auf Verdacht.
- Patch 079: separates, manuell aufrufbares, schreibgeschütztes Diagnosewerkzeug für die gespeicherten Fensterkürzel; keine Terminalinhalte, keine übrigen Einstellungswerte. Die Normalisierung verwendet die produktive Richtlinie, nicht jedoch die erst zur Laufzeit verfügbare Konfliktprüfung des Qt-Managers. Zehn zusätzliche Testfälle; gezielter Lauf 35 bestanden, 31 Qt-/pyte-abhängige Fälle übersprungen. Keine Änderung der Oberfläche, Hilfe oder Version.
- Nächste Schritte: tatsächliche Zuweisung im Dialog und Ansicht-Menü kontrollieren, Diagnoseausgabe abgleichen; bei gespeicherter, sichtbarer Zuordnung und fortbestehendem Fehler den echten Ereignisweg bzw. aktiven Schutzstatus untersuchen. Restaufwand 0–2 mögliche Funktionspatches plus Abschlusspatch; nächste Patchnummer 080. Kein Commit vor praktischer Abnahme.

## Historischer Arbeitsauftrag – Serie 077–078 (Ziel 4)

- Patch 076 lokal installiert, SHA-256-Integrität bestanden: 1113 bestandene Tests einschließlich erfasster Untertests, 0 Fehlschläge, 0 Testfehler, 0 übersprungen, 30,69 s; 51 Manifestdateien. Bericht `manifest_test_ce256633afa647508a401940f3a147a0.json`.
- Praktisch weiterhin sichtbare xterm-Sequenzreste im Bash-Puffer. Konkrete gespeicherte Zuordnung nicht im Screenshot nachgewiesen; daher keine bestätigte Ursache behaupten. Die bisherige Qt-Regression mit isoliertem Grid ist bestanden, umfasst aber nicht den produktiven Tab-Ereignisfilter.
- Lieferung 2.16.108 / 077–078: zugewiesene, aktive Fensteraktionen im Hauptfenster direkt im produktiven Terminal-Ereignisfilter behandeln (ShortcutOverride beanspruchen, KeyPress einmal auslösen); unbelegte/deaktivierte Kürzel sowie geschützte Eingaben weiter an regulären Terminalpfad. Kein Wechsel der Standardbelegung, kein globaler Hook, keine neue Abhängigkeit. Abgedockte Fenster bleiben separat offen.
- 24 neue Qt-Regressionsfälle mit produktivem Ereignisfilter, VT-Grid und kontrollierten Eingabezuständen. Gezielter Lauf: 294 bestanden, 31 übersprungen (fehlendes Qt/pyte). Neue Qt-Fälle hier nicht ausgeführt; keine praktische Fehlerbehebung behaupten. Bestehende lokalisierte Hilfe in 22 Sprachen weiterhin gültig (Bedienung unverändert); deutschsprachige technische Abnahmeanleitung ergänzt.
- Nächste Schritte: Belegung explizit setzen und nach OK im Ansicht-Menü prüfen; fokussiertes Terminal mit neuen Tasten testen, Schutz bei interaktiven Programmen prüfen. Kein Commit vor praktischer Abnahme. Restaufwand 0–2 mögliche Funktionskorrekturen plus Abschlusspatch; nächste Patchnummer 079.

## Historischer Arbeitsauftrag – Patch 076 (Ziel 4)

- Lokale Installation 071–075 / Version 2.16.107 bestätigt: 51 Manifestdateien, 1107 bestandene Tests einschließlich erfasster Untertests, 0 Fehlschläge, 0 Testfehler, 0 übersprungen, 28,77 s, SHA-256-Integrität bestanden.
- Praktischer Befund: Ctrl+PgUp/PgDown und Ctrl+Shift+F10 hinterlassen Steuersequenzreste im Bash-Eingabepuffer. Ob die drei standardmäßig unbelegten Aktionen vorher ausdrücklich zugewiesen und gespeichert wurden, ist nicht nachgewiesen. Keine voreilige Fehlerursache oder Funktionsabnahme behaupten.
- Patch 076 ergänzt echte Qt-Tastaturereignis-Regressionen mit fokussiertem VT-Widget (unbelegt: erwartete PTY-Bytes; belegt: Fensteraktion, keine PTY-Bytes), Qt-freie Codierungsprüfungen und präzisierte Abnahmeanleitung. Keine produktive Änderung, keine Änderung der Standardbelegung oder integrierten Hilfe (die Zuordnung ist dort bereits beschrieben), keine Versionsanhebung.
- Nächste Schritte: Belegung unter Einstellungen → Tastenkürzel explizit setzen, mit OK speichern, Menü und Tastatur vergleichen. Bei verbleibendem Fehler die konkrete Zuordnung und Ereignisweiterleitung prüfen. Qt6-Abnahme der neuen Tests offen. Restaufwand 0–3 funktionale Korrekturen und ein Abschlusspatch, abhängig vom Befund. Nächste Patchnummer 077; kein Commit vor praktischer Abnahme.

## Historischer Arbeitsauftrag – Serie 071–075 (Ziel 4)

- Quellbasis: aktueller vollständiger Git-Export `visual-edit-terminal_GIT_ZIP_20261225-102536.zip`, HEAD `f501fbc8fe692cfd2e13bd39d97f295fc33a1461`, 458/458 SHA-256-Dateiprüfsummen, Version 2.16.106, Patch 070 enthalten.
- Letzte bestätigte lokale Abnahme: 068–069 mit 1054 Tests, 0 Fehlern/Übersprüngen; 070 ist reine Abschlussdokumentation. Tab-Aktivität und Vorschau im bestätigten Umfang abgeschlossen, Leistungsmessung ausdrücklich zurückgestellt.
- Neue Lieferung **2.16.107 / 071–075** (Installation/Abnahme noch offen): zentrale fensterlokale Tastenkürzelverwaltung für sieben Aktionen, zyklische Navigation im aktiven Hauptfensterbereich, individuelle Belegung/Deaktivierung, Rücksetzen, Konfliktschutz einschließlich Schnellbefehlen und bekannter Systembelegungen. Neue Kürzel zunächst nicht zugewiesen. Bewusst begrenzte Auswahl neuer Kombinationen; feste bisherige Kürzel unverändert. Erkannte sensible Eingaben und VT-Anwendungen erhalten Vorrang gegenüber verwalteten Kürzeln.
- Bestehende Mausfunktionen (Wort-/Zeilenmarkierung, Scrollen bei Ziehauswahl, Unicode-Auswahl) wiederverwendet; Auswahl-Scrolltimer bei Fokusverlust/Mausgriffverlust/Ausblenden abgesichert. Terminal-Widget bleibt eigenständig und der neue Manager ist optional für eingebettete Hosts.
- UI und Hilfe in allen 22 Sprachen ergänzt, Inventur/Nachweise und Regressionstests fortgeschrieben. Keine neue Pflichtabhängigkeit. Anleitung: `docs/tastenkuerzel_216107.md`.
- Gesamtregression vor Versionsanhebung: 51 Manifestdateien, 957 bestandene Tests und 11 Untertests, 0 Fehlschläge, 150 übersprungen, 33,00 s; PySide6/pyte fehlen in der Prüfumgebung. Python-3.12-Grammatik: 376 Dateien. Erster Lauf vom Werkzeugzeitlimit beendet, vollständiger Wiederholungslauf bestanden. Keine lokale GUI-/Plattformabnahme oder CPU/RAM-Messung behauptet.
- Nächste Schritte: praktische Abnahme der sieben Zuordnungen, Konfliktschutz, Neustart, Rücksetzung, Maus und Terminal-Eingabepriorität; gegebenenfalls 1–3 funktionale Korrekturen und ein Abschlusspatch. Weitere frei belegbare/feste Kürzel und abgedockte Fenster nicht als vollständig umgesetzt betrachten. Danach Ziel 5 (Schnellbefehle) und Ziel 6 (Gesamtprüfung). Kein neuer Commit vor bestätigter Abnahme. Nächste Patchnummer **076**.

## Historischer Arbeitsauftrag zur Serie 070

- Bestätigte lokale Abnahme **2.16.106 / 068–069**, 25.12.2026:
  Patchinstallation und SHA-256-Integrität bestanden, 48 Manifestdateien,
  1054 bestandene Tests einschließlich erfasster Untertests, 0 Fehlschläge,
  0 Testfehler, 0 übersprungen, 27,73 s. Screenshot-Prüfbericht:
  `manifest_test_d9a1182712ac4eed98a3ff8afe163589.json`.
- Anwenderauftrag: Leistungsmessung ausdrücklich auf später verschieben,
  jetzt committen und nächsten Punkt bearbeiten. Ziel 4a/4b im bisher
  bestätigten Ubuntu-/Bash-Funktionsumfang abschließen. Individuelle,
  standardmäßig inaktive Tab-Aktivitätsanzeige, laufende Aufgaben und
  Fehlerstatus sowie Hover-Vorschau sind praktisch bestätigt. Keine vollständige
  manuelle Abnahme der Live-Aktualisierung, Einstellungswiederherstellung,
  abgedockten Tabs oder weiterer Shells behaupten. Diese Restprüfungen bleiben
  offen; auch kein Nachweis unveränderter CPU-/RAM-Last. Die Messanleitung
  `docs/tab_monitor_leistungsmessung_216106.md` bleibt gültig.
- Patch 070 ist reine Abschlussdokumentation, Version 2.16.106 unverändert.
  Nach Anwendung Commit und Push vorgesehen; danach aktuellen vollständigen
  Git-ZIP-Export mit Referenzdateien sichern. Kein Commit/Push als ausgeführt
  behauptet. Kein neuer Funktionscode, keine Änderung an Hilfe oder Tests.
- Nächster aktiver Abschnitt nach Sicherung: verbleibende erweiterte
  Tastatur- und Mausbedienung (Ziel 4, ohne erneute Entwicklung abgenommener
  Tab-Funktionen). Vorhandene Tastenkürzel, Mausaktionen, Einstellungen und
  Konflikte inventarisieren, sichere Erweiterungen im bestehenden Widget
  und Hauptfenster bündeln; Shell-Eingabe, Passwort- und Prozessschutz,
  Terminal-Mausprotokolle und VisualEdit-Einbettung erhalten. UI und Hilfe
  in allen 22 Sprachen fortschreiben. Danach Ziel 5 (Schnellbefehlsverwaltung)
  und Ziel 6 (Gesamtprüfung). Nächste globale Patchnummer **071**,
  nächste funktionale Zielversion **2.16.107**. Ziel 4a/4b: derzeit kein
  weiterer Funktionspatch erforderlich, sofern spätere Restprüfungen keine
  Befunde ergeben.

## Historischer Arbeitsauftrag zur Serie 068–069

- Bestätigte lokale Abnahme **2.16.105 / 065–067**, 25.12.2026:
  Installation und SHA-256-Integrität bestanden, 47 Manifestdateien,
  1042 bestandene Tests einschließlich Untertests, 0 Fehlschläge,
  0 Testfehler, 0 übersprungen, 28,61 s. Screenshot und Anwenderbestätigung
  zeigen einen animierten Bash-Tab bei ansonsten ausgeblendeten Statussymbolen.
  Einzelauswahl im gewünschten Umfang bestätigt; Wiederherstellung und
  abgedockte Fenster nicht ausdrücklich praktisch abgenommen.
- Lieferung **2.16.106 / 068–069**: optionales, separates Linux-Diagnosewerkzeug
  für CPU-Zeit und residenten Speicher des ShellDeck-GUI-Prozesses (keine
  Änderung der Terminal-/Tablogik, keine automatische Ausführung, kein
  Erfassen von Terminalinhalten, keine neue Pflichtabhängigkeit).
  Vergleich mit ausgeschalteten Funktionen, individueller Aktivitätsanzeige,
  zusätzlicher Hover-Vorschau und wiederholter Baseline. Anleitung:
  `docs/tab_monitor_leistungsmessung_216106.md`. Lokale Messung steht aus;
  Kindprozesse, GPU und Latenz sind nicht Teil dieses Messwerkzeugs.
- Gezielter Prüflauf: 37 bestanden, 4 Qt-abhängige Tests übersprungen;
  darin 12 neue Diagnosetests. Linux-Livemessung an einem Testprozess
  erfolgreich; kein Nachweis der realen ShellDeck-GUI-Leistung.
  Integrierte Hilfe und GUI unverändert, technische Prüfanleitung ergänzt.
- Ziel 4a/4b: praktische Bestätigung der Einzelauswahl übernommen, Restabnahmen
  und GUI-Ressourcenvergleich offen. Danach Abschluss dokumentieren; weitere
  Tastatur-/Mausfunktionen und native Plattformabnahmen separat. Geschätzt
  1 Abschlusspatch, bei Befunden zusätzliche Korrekturen. Nächste Patchnummer 070.
  Kein Commit empfohlen, bis die vereinbarte Restabnahme erfolgt ist.

## Historischer Arbeitsauftrag zur Serie 065–067

- Anwenderabnahme 2.16.104 / 060–064: Installation und SHA-256-Integrität
  bestanden, 47 Manifestdateien, 1035 erfolgreiche Tests einschließlich
  Untertests, 0 Fehlschläge/Fehler/Übersprünge, 28,44 s. Screenshots zeigen
  animierten laufenden Blockufer-Tab, Textvorschau und Fehlerstatus (1).
  Anwender wünscht ausdrücklich Einzelauswahl: alle Tabs zunächst inaktiv,
  Aktivierung im Kontextmenü des jeweiligen Tabs statt globaler Aktivierung.
- Lieferung 2.16.105 / 065–067: Tab-Aktivitätsanzeige pro Tab (Opt-in),
  unabhängig von der globalen Miniaturvorschau. Altes globales Aktivitäts-Flag
  aktiviert keine Tabs. Neue und duplizierte Tabs sind standardmäßig aus;
  ausdrücklich gespeicherte Einzelauswahl wird beim Wiederherstellen von
  Tabs und Workspaces übernommen. Keine Statusabfragen für deaktivierte Tabs
  durch den gemeinsamen Anzeigetimer; Timer stoppt ohne ausgewählte Tabs.
  Lokale Bash-Statusintegration und Vorschau-Statusabfrage bleiben unverändert.
  Integrierte Hilfe in 22 Sprachen aktualisiert, sieben zusätzliche Testfälle.
- Gezielter Prüflauf: 206 bestanden, 5 übersprungen (10,47 s). Vollständiger
  Manifestlauf: 895 bestanden, 146 übersprungen, 11 Untertests bestanden,
  ein Fehler im unveränderten PTY-Maustest beim Warten auf Prozessende
  (44,06 s); isolierte Wiederholung dieses Tests bestanden (2,88 s).
  Keine vollständige grüne Gesamtregression behauptet. PySide6 und pyte
  fehlen im Container, praktische Qt6-Abnahme und Leistungsmessung offen.
- 4a/4b weiterhin aktiv, nächste Patchnummer 068. Restaufwand geschätzt
  1–3 Patches für etwaige Abnahmekorrekturen und Leistungsmessung/Abschluss;
  weitere Tastatur-/Mausfunktionen und native Plattformabnahmen separat.
  Kein Commit vor bestätigter praktischer Abnahme.

## Historischer Arbeitsauftrag zur Serie 060–064

- Neuer Git-Export vom 25.12.2026, 09:33:28: Version 2.16.103, Patch 059
  enthalten, 451/451 SHA-256-Dateiprüfsummen korrekt. Export-HEAD
  `55a780730a26e1d8d4716c3e486eee10355f9c89`; kein unabhängiger Remote-Abgleich.
- Ziel 3 bleibt im vereinbarten Ubuntu-/Bash-Umfang abgeschlossen. Aktiver
  Abschnitt: Ziel 4, zunächst 4a/4b. Lieferung 2.16.104, Patches 060–064:
  lokale Bash-Aktivitätsmeldungen mit Rückgabecode, animierte Tab-Symbole,
  ungelesene Ausgabe und Quittierung beim Betrachten, optionale Live-Textminiatur
  per Mouseover; separat aktivierbar im Ansicht-Menü, standardmäßig aus.
  22 Sprachen einschließlich integrierter Hilfe. Keine neue Pflichtabhängigkeit.
- Bash 4.4+ mit ShellDeck-eigener Prompt-Integration: PS0 signalisiert einen
  angenommenen Befehl, PROMPT_COMMAND erfasst dessen Rückgabecode. Statusdatei
  enthält keine Befehlsinhalte. Andere Backends melden nur belegbare Zustände;
  unbekannte Zustände bleiben unbekannt. Hintergrundjobs nach Rückkehr zum
  Prompt und externe Shells ohne Integration werden nicht vollständig erfasst.
- Ein gemeinsamer Status-/Animationstimer (250 ms) nur bei aktiver Anzeige;
  eine Vorschau nach 500 ms Hover, Prüfung höchstens viermal/s, nur bei
  Änderungen neuer Inhalt. Textminiatur max. 24 Zeilen à 100 Zeichen statt
  Bildschirmfoto, kein dauerhaftes Mitschneiden, kein Tabwechsel. Die lokale
  Bash-Statusintegration bleibt auch bei abgeschalteter Anzeige geladen.
- Prüfung im Entwicklungscontainer mit Python 3.13: 47 Manifestdateien,
  891 bestanden, 144 übersprungen, 11 Untertests bestanden, keine Fehlschläge
  (40,08 s). Neue Testdatei: 20 bestanden, 2 Qt-Tests übersprungen (2,85 s).
  Echte Bash-PTY-Prüfungen für stille Prozesse, Rückgabecode, Abbruch,
  Vorbefehl und Editorübergabe bestanden. PySide6/pyte fehlen; Qt6-Smoke-Test,
  Mausinteraktion, abgedockte Fenster und reale CPU-/RAM-Vergleiche vor Ort
  erforderlich. Statusdatei-Mikrobenchmark (20 Tabs × 500 Runden) ca. 0,127 s
  CPU insgesamt; kein GUI-Leistungsnachweis.
- 4a/4b zur lokalen Abnahme geliefert, nicht abgeschlossen. Weitere Tastatur-
  und Mausbedienung sowie native Plattform-/Shell-Abnahmen bleiben offen.
  Kein Anwendercommit vor bestätigter Abnahme. Nächste Patchnummer 065,
  nächste funktionale Version 2.16.105.

## Historischer Arbeitsauftrag zur Serie 059

- Bestätigte lokale Abschlussabnahme: **2.16.103 / 055–058**, 25.12.2026.
  Patchinstallation und SHA-256-Integrität bestanden. 46 Manifest-Testdateien,
  1013 bestandene Tests einschließlich erfasster Untertests, 0 fehlgeschlagen,
  0 Testfehler, 0 übersprungen; 23,89 s. Prüfbericht:
  `manifest_test_2ba87e1304284d72bcf6bb668fe27be7.json` (Screenshot-Nachweis).
- Anwender bestätigt ausdrücklich: automatische Speicherung nach Dateiauswahl
  und Änderungen, Deaktivierung ohne weitere Dateiänderungen, getrennte
  Einstellungen je Tab sowie Ablehnung der Editor-Ausführung während `sleep 30`.
  Screenshot zeigt erhaltenen Entwurf und Ablehnungsmeldung. Hilfe-Suche nach
  Befehlseditor liefert zwei Themen; keine vollständige manuelle Sprach-/Hilfe-
  abnahme behauptet. Frühere bestätigte Editor- und Kontextmenüabnahmen gelten.
- **Entwicklungsziel 3 im vereinbarten Ubuntu-/Bash-Umfang abgeschlossen.**
  Weitere native Shell-Adapter (Zsh, Fish, PowerShell, CMD), Windows-/macOS-
  Abnahmen und nicht ausdrücklich manuell bestätigte Sonderfälle verbleiben
  in der späteren Restabnahme. Keine ungesicherte direkte Ausführung freigeben.
- Patch 059 dokumentiert ausschließlich diese Abnahme und den Übergang;
  Version 2.16.103 bleibt unverändert. Kein neuer Funktionscode, keine Änderung
  an Tests oder integrierter Hilfe. Commit und Push nach Anwendung ausdrücklich
  vorgesehen, danach vollständigen aktuellen Git-ZIP-Export mit Referenzdateien
  sichern. Commit/Push und Anwendung von 059 sind noch nicht bestätigt.
- Nächster aktiver Abschnitt nach Sicherung: **Ziel 4 – erweiterte Tastatur- und
  Mausbedienung**, einschließlich 4a Tab-Aktivitätsanzeige und 4b Mouseover-
  Live-Miniaturansicht gemäß dem weiter unten dokumentierten Anwenderauftrag.
  Status zuverlässig aus Shell-/Prozessinformationen ableiten, unbekannte
  Zustände kennzeichnen, keine dauernden Aufnahmen inaktiver Tabs, beide
  Funktionen separat deaktivierbar; keine neuen Pflichtabhängigkeiten.
  Bestehende Eingabe-, Prozess- und Datenschutzsicherungen erhalten; UI und
  Hilfe in 22 Sprachen, Leistungsmessung und geeignete Regressionen einplanen.
  Ziel 5 und 6 folgen danach. Nächste globale Patchnummer **060**,
  nächste funktionale Zielversion 2.16.104. Ziel 3: keine weiteren Patches im
  bestätigten Umfang erforderlich; gesonderte native Restaufgaben bleiben offen.

## Historischer Arbeitsauftrag zur Serie 055–058

- Lokal bestätigt: 2.16.102, Serie 053–054, 46 Testdateien, 989 bestanden,
  0 fehlgeschlagen, 0 Testfehler, 0 übersprungen (23,24 s), Patchinstallation
  und SHA-256-Integrität bestanden. Kontextmenü auf Deutsch, Persisch und
  Koreanisch einschließlich RTL-Ausrichtung in Screenshots bestätigt.
- Anwenderauftrag: verbleibende Editorarbeiten in einer Serie bündeln,
  automatische Entwurfsspeicherung direkt neben Speichern aktivierbar,
  anschließend erst bei bestätigter Abnahme committen und zu Ziel 4 wechseln.
- Lieferung 2.16.103 / 055–058: je Tab freiwillige, standardmäßig deaktivierte
  automatische Speicherung in ausdrücklich ausgewählte UTF-8-Datei, 750 ms
  Entprellung, letzte Speicherung vor regulärem Schließen, Konflikt-/Fehlerstopp,
  Abschalten bei Laden/Verwerfen; kein automatisches Schreiben in Sitzungsdaten,
  kein Wiederladen beim Neustart. Speichern/Laden und Editorübergabe bleiben
  unabhängig. Hilfe und Oberfläche in 22 Sprachen; erweiterte Regressionen.
- Sichere direkte Ausführung in weiteren nativen Shells ist nicht implementiert:
  hier fehlen Zsh, Fish, PowerShell und native Windows/macOS-Umgebungen. Keine
  Freigabe ohne nachgewiesene Shell-spezifische Eingabepufferprüfung. Negative
  Tests sichern ab, dass unbestätigte Backends keine automatischen Befehle
  erhalten. Klassisches Vorbereiten, Kopieren und Datei stehen wie bisher zur
  Verfügung. Native Adapter bleiben als offene Restaufgabe; der Anwender kann
  nach Abnahme den Ubuntu-/Bash-Umfang abschließen und diese separat einplanen.
- Manifestregression auf Python 3.13: 46 Testdateien, 871 bestanden, 11
  bestandene Untertests, 0 fehlgeschlagen, 142 übersprungen (25,44 s).
  Python-3.12-Grammatikprüfung für 367 Dateien und Python-Syntaxcheck bestanden.
  24 zusätzliche Testfälle, davon 20 ausgeführt, vier Qt-abhängig.
- Keine neue Pflichtabhängigkeit. PySide6 und pyte fehlen im Prüfhost; die
  GUI- und Native-Abnahmen sind lokal erforderlich. Ziel 3 bleibt bis zur
  bestätigten Abnahme aktiv, kein Commit vor der Bestätigung. Siehe
  docs/befehlseditor_216101.md für Prüfablauf und Grenzen. Nächste Patchnummer 059.

## Historischer Arbeitsauftrag zur Serie 053–054

- Bestätigte lokale Abnahme der Serie 045–052, Version 2.16.101:
  46 Testdateien, 985 bestandene Tests, 0 fehlgeschlagen, 0 Testfehler,
  0 übersprungen, 21,87 s; Patchinstallation und SHA-256-Integrität bestanden.
  Anwender bestätigt Enter ohne Ausführung, Tabwechsel und Wiederöffnen mit
  erhaltenem Entwurf, Übernahme ohne Ausführung, Strg+C, bestätigte Ausführung
  sowie Speichern/Laden einschließlich Einrückungen. Der Prozessschutz bei
  laufendem Vordergrundprozess wurde nicht ausdrücklich praktisch bestätigt.
- Befund: englisches Qt-Standardkontextmenü im Befehlseditor trotz deutscher
  ShellDeck-Sprache. 053 ersetzt dieses durch die sieben explizit übersetzten
  Aktionen, mit Sprachwechsel beim nächsten Öffnen, RTL-Menüausrichtung,
  zustandsabhängiger Aktivierung und Plattform-Standardtastenkürzeln.
  Löschen betrifft ausschließlich die Auswahl im Entwurf. Keine Änderungen
  an Readline, PTY, Ausführungs- oder Entwurfsspeicherlogik. Hilfe und
  i18n-Quellnachweise in allen 22 Sprachen fortgeschrieben. Vier weitere
  Testfälle in vorhandener GUI-Testdatei, bisherige Prüfungen beibehalten.
- Gezielter Prüflauf der Korrektur: 280 bestanden, 8 übersprungen, 0 fehlgeschlagen
  (16,70 s); Qt-/GUI-Abnahme auf Anwenderseite erforderlich. Kein neuer
  Laufzeitbedarf. Zielversion **2.16.102, Serie 053–054**; noch nicht installiert.
- Ziel 3 bleibt aktiv: Kontextmenü, Prozessschutz praktisch abnehmen; sichere
  weitere Shell-Adapter gesondert beurteilen, automatische Entwurfsspeicherung
  nicht ungefragt einführen. Danach Ziel 4 einschließlich animierter
  Tab-Aktivitätsanzeige und Mouseover-Live-Miniaturansicht. Nächste Patchnummer 055.

## Historischer Arbeitsauftrag zur Serie 045–052

- Gesicherter Ausgangsstand: `visual-edit-terminal_GIT_ZIP_20261225-082237.zip`,
  HEAD `a5dad508fbc713eba5bbb4793f9f73643db56f78`, 442/442 Dateiprüfsummen korrekt,
  Version 2.16.100 mit Abschluss-Patch 044. Anwenderabnahme: 936 bestandene
  Tests, 0 Fehler, 0 übersprungen (41 Testdateien, 19,23 s). Ziel 2 im
  bestätigten Ubuntu-/Bash-Umfang abgeschlossen. Restprüfungen bleiben offen.
- Neue Lieferung: **2.16.101, Patchserie 045–052** als ein zusammenhängendes
  Paket für Ziel 3 (integrierter mehrzeiliger Befehlseditor). Der Anwender hat
  ausdrücklich eine einzige Serie gewünscht. Installation und praktische
  Abnahme dieser neuen Version stehen noch aus; kein neuer Commit empfohlen,
  bevor die lokale Prüfung bestätigt ist.
- 045: Entwurfsformat, UTF-8-Dateien und Limits; 046: mehrzeilige Bash-
  Readline-Brücke; 047: überprüfte Übergabe/Ausführung; 048: Editor-Oberfläche;
  049: Tab-Integration und Schutz; 050: 22 Sprachen, Hilfe und überprüfte
  i18n-Inventur; 051: zusätzliche Integrations-/Regressionstests;
  052: Dokumentation und Version.
- Eigener Editor pro Tab, Enter fügt Zeilenumbruch ein; Entwurf bleibt beim
  Tabwechsel und Ausblenden erhalten. Undo/Redo, Zwischenablage, explizite
  UTF-8-Entwurfsdateien, Bestätigung vor Verwerfen, Übernahme ohne Ausführung,
  gesondert bestätigte Ausführung mit optionalem aktivem Vorbefehl.
- Direkte automatische Ausführung nur für lokal verifizierte POSIX-PTY-Bash
  mit VT und neuer Readline-Brücke; klassische Eingabe nur vorbereiten, andere
  Shells/Backends nur sichere verfügbare Optionen (Entwurf/Kopieren/Datei).
  Keine automatische Entwurfsspeicherung in Sitzungen. Keine neuen Abhängigkeiten.
  Keine behauptete vollständige Windows-/macOS- oder Mehrshell-Abnahme.
  Siehe `docs/befehlseditor_216101.md` für Grenzen und praktische Prüfschritte.
- Entwicklungsregression vor Versionsanhebung: 46 Testdateien, 849 Tests und
  11 Subtests bestanden, keine Fehlschläge, 135 übersprungen (34,95 s).
  Anschließend ergänzter durchgängiger Bash-Dispatch-Test bestanden (erneuter
  gezielter PTY-Lauf 5/5); nach Versionsanhebung 7/7 Versionstests.
  Python-3.12-Grammatikprüfung für 367 Dateien bestanden. Prüfhost Python 3.13,
  Bash/PTY verfügbar; PySide6 und pyte fehlen. Qt-Smoke-/GUI-Abnahme offen.
- Ziel 3 bleibt aktiv bis zur lokalen Qt-/Manifest- und Bedienungsabnahme.
  Weitere native Shell-Adapter und zurückgestellte Sonderfälle werden separat
  beurteilt. Ziel 4 einschließlich animierter Tab-Aktivitätsanzeige und
  Mouseover-Miniaturansicht folgt danach, ebenso Ziel 5 und Ziel 6.
- Neue Zielversion 2.16.101, nächste globale Patchnummer 053.

## Historischer Arbeitsauftrag vor Serie 045–052


- Bestätigt installiert: ShellDeck 2.16.100, Serie 042–043. Lokale
  Manifestabnahme vom 25.12.2026: 41 Testdateien, 936 bestanden,
  0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 19,23 s. Patchinstallation
  und SHA-256-Integrität bestanden. Screenshot-Nachweis und Anwenderfreigabe
  liegen vor. Mehrfachleerzeichen-Beispiele mit sichtbarem Cursor geprüft;
  keine lückenlose Prüfung beliebiger Einfügepositionen behaupten.
- Der Anwender hat die RTL-/Unicode-Cursorarbeiten ausdrücklich beendet und
  die Fortsetzung mit den weiteren Aufgaben freigegeben. Ziel 2 im
  abgenommenen Ubuntu-/Bash-Umfang abgeschlossen; Restabnahmen und noch
  nicht implementierte Sonderfälle werden zurückgestellt, nicht als bestanden
  gewertet. Keine weiteren RTL-Sonderfallserien ohne konkreten neuen Befund
  oder ausdrückliche Priorisierung.
- Patch 044 ist eine reine Dokumentationslieferung, Version bleibt 2.16.100.
  Installation und Git-Commit/Push von 044 stehen bis zur Rückmeldung offen.
  Gesicherter Zwischenstand vor dem nächsten Funktionsblock; kein vorgezogener
  Versionswechsel. Die nächste globale Patchnummer nach 044 ist 045;
  nächste funktionale Zielversion voraussichtlich 2.16.101.
- Nächster aktiver Funktionsblock: Ziel 3, integrierter mehrzeiliger
  Befehlseditor. Ziel 4 einschließlich animierter Tab-Aktivitätsanzeige und
  Mouseover-Miniaturansicht bleibt nachgeordnet, ebenso Ziel 5 und Ziel 6.

Aktuelle gesicherte Quellbasis: `visual-edit-terminal_GIT_ZIP_20261224-195200.zip`,
HEAD `fb699e2f9a2a66882d2aa86e25f6fded2c3712f3`, Worktree mit untracked,
435/435 SHA-256-Dateinachweise korrekt, keine dokumentierten Ausschlüsse.
Version 2.16.89 einschließlich Patch 021. GitDesk-Anwenderanzeige: keine
lokalen Änderungen, Ahead/Behind 0/0. Letzte bestätigte Manifestabnahme:
35 Testdateien, 785 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen,
12,57 s; gemischte Unicode-Cursorpositionierung außerhalb der RTL-Zahlenphrase
praktisch bestätigt. Der Export enthält keine Git-Historie.

Historische Quellbasis: `visual-edit-terminal_GIT_ZIP_20261224-173247.zip`,
HEAD `8c82badb990043d33c205983ac2d9eb8a089f0ca`, Worktree mit untracked,
420 SHA-256-Dateinachweise korrekt, keine dokumentierten Ausschlüsse.
Version im Export: 2.16.80. Der Export enthält keine Git-Historie.

Historische i18n-Schlussabnahme: 2.16.80, 77 Manifest-Testdateien,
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


## Terminalentwicklung 2.16.90 – Serie 022–023 (geliefert, lokale Abnahme offen)

Gesicherter Ausgangsstand: neuer Git-ZIP vom 24.12.2026, HEAD
`fb699e2f9a2a66882d2aa86e25f6fded2c3712f3`, Version 2.16.89, Patch 021
enthalten, 435/435 SHA-256-Dateinachweise korrekt. Anwenderbestätigung:
785/785 Manifesttests (35 Dateien), 12,57 s, gemischte Unicode-Eingabe mit
persischer Zahlenphrase und Cursorbewegung außerhalb der Phrase erfolgreich.

022: Qt-Schriftlayout mit UTF-16-/Python-Indexzuordnung für einzelne
zusammenhängende RTL-Schriftläufe. Nur vollständig und eindeutig
zuordenbare, visuell zusammenhängende Graphemgruppen dürfen beim normalen
Mausziehen innerhalb eines einzelnen Laufs teilweise ausgewählt werden.
Zeichen mit kombinierenden Marken bleiben zusammen. Bei nicht eindeutigen
Grenzen, nicht zusammenhängenden logischen Teilstücken oder einem Zug über
die Phrase hinaus gilt die bisherige Ganzphrasenauswahl. Doppelklick und
Mehrzeilenauswahl bleiben unverändert. Zeichenlayout und Auswahl verwenden
für zuordenbare Läufe dieselbe Qt-Geometrie. Bei nicht zuordenbarem Layout
wird der bisherige Zeichenpfad verwendet. Textpuffer, Clipboard-Reihenfolge,
Bash-Protokoll, Prozessdaten und Sicherheitsgrenzen bleiben erhalten.
Maus-Cursorbewegung innerhalb geformter RTL-Phrasen weiterhin gesperrt.
Bei späterer Änderung des Schriftlayouts kann eine bereits eingefrorene
Kopierauswahl erhalten bleiben, auch wenn sie nicht erneut visualisierbar ist.
023: Hilfe in allen 22 Sprachen, zwei betroffene i18n-Quellnachweise nach
Prüfung aktualisiert, Projektstand, Version 2.16.90.

Entwicklungsprüfung mit 36 Manifestdateien, Python 3.13.5 ohne Qt/pyte:
695 bestanden, 107 übersprungen, 11 zusätzliche Subtests bestanden,
0 fehlgeschlagen, 16,41 s. 11 forkpty-Deprecation-Warnungen. Neue Tests:
16 reine Index-/Geometrieprüfungen, 1 Qt-/VT-Integrationstest (hier nicht
ausführbar). Keine zusätzliche Laufzeitabhängigkeit. Native Qt-Prüfung,
PySide6-Bindings, tatsächliche Schriftformen, Teilauswahl und Highlight
unter der Anwenderinstallation ausdrücklich noch nicht bestätigt.
Praktische Prüfung: normale Maus-Teilauswahl innerhalb `بتثن`, kopieren und
mit Ausgangstext vergleichen; auch umgekehrte Zugrichtung, kombinierte
Zeichen, Zahlenphrasen, Doppelklick und Auswahl über Phrasengrenzen prüfen.

Ziel 2 bleibt aktiv. Offene Aufgaben: Qt-Layoutabnahme, genaue RTL-Auswahl
bei weiteren Schriftformen/über mehrere Läufe, sichere visuelle RTL-
Cursorpositionierung, weitere Shells, praktische Abnahme aller Zoomoptionen,
abschließende Regression und native Plattformabnahmen. Schätzung vor nativer
Abnahme 3–7 Patches in 2–3 Serien; abhängig von Qt-Layout-Nachweis und
Shell-Protokollen. Nächste globale Patchnummer 024, nächste Version 2.16.91.
Ziel 3 bleibt nachgeordnet.



## Terminalentwicklung 2.16.91 – Serie 024–025 (geliefert, lokale Abnahme offen)

Bestätigter Ausgangsstand 2.16.90 (022–023), aus gesichertem Export 2.16.89
und angewendeter Serie rekonstruiert. Lokale Anwenderprüfung: 36 Manifestdateien,
802 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 13,21 s,
Patchinstallation und SHA-256-Integrität bestanden. Praktische Einzelzeichen-
Auswahl ausdrücklich nicht bestanden: selbst in lateinischer Schrift wurden
mindestens zwei Zeichen markiert. RTL-Teilauswahl damit ebenfalls nicht abgenommen.

024: Normaler Mauszug innerhalb einer Terminalzelle wird jetzt durch eine
kleine horizontale Bewegungsdistanz vom einfachen Klick unterschieden.
Zugrichtung, Zeilenidentität und genaue QPointF-Koordinaten werden berücksichtigt;
auch die endgültige Position beim Loslassen wird ausgewertet. Rückkehr zum
Ausgangspunkt hebt den Zug auf; Doppelklick, Dreifachklick, Mehrzeilenauswahl,
CJK-Spans, logische Kopierreihenfolge und bisherige RTL-Fallbacks bleiben erhalten.
Strg-Mauscursor, Shell-Protokolle, Eingabepuffer und Sicherheitsgrenzen bleiben
unverändert. Neue Tests: 9 reine Bewegungsprüfungen, 15 Qt-/VT-Mausereignistests
(Einzelzeichen in beiden Richtungen, Release-Endpunkt, Umlaute, CJK, arabische
Teilauswahl und Clipboard, einfacher Klick und Rückkehr). Kein neuer Runtime-
Import außerhalb der Standardbibliothek und vorhandenen Komponenten.
025: Hilfe in allen 22 Sprachen ergänzt, betroffenen i18n-Quellnachweis nach
Prüfung aktualisiert, Projektstand, Version 2.16.91.

Manifestprüfung mit 37 Dateien hier: Python 3.13.5, 704 bestanden, 122 übersprungen,
0 fehlgeschlagen, 11 zusätzliche Subtests, 24,94 s, 11 forkpty-Warnungen. Qt/pyte
fehlen; alle 15 neuen Qt-/VT-Mausereignistests sind hier nicht ausgeführt.
Praktische Prüfung: normale Auswahl innerhalb eines lateinischen Zeichens
(z. B. r in printf), dann Umlaute, CJK, einfache RTL-Zeile `بتثن`, beide
Ziehrichtungen und Kopieren nach Kate. Ein Klick ohne Zug markiert nichts.
Bei komplexen RTL-Läufen bleibt die sichere Ganzphrasenauswahl möglich.

Ziel 2 bleibt aktiv. Vor weiterer RTL-Cursorimplementierung muss die
Einzelzeichenauswahl lokal bestätigt werden. Offene Aufgaben: genauere
RTL-Auswahl und -Cursorzuordnung, vollständige bidirektionale Darstellung,
weitere Shells, praktische Abnahme der Zoomoptionen, Abschlussregression und
native Plattformabnahmen. Schätzung nach erfolgreicher Korrekturabnahme:
3–7 funktionale Patches in 2–3 Serien vor nativen Plattformabnahmen;
zusätzliche Korrektur bei erneutem Auswahlfehler nicht ausgeschlossen.
Nächste globale Patchnummer 026, nächste Version 2.16.92.


## Terminalentwicklung 2.16.92 – Serie 026–027 (geliefert, lokale Abnahme offen)

Bestätigter Ausgangsstand 2.16.91 (024–025): 37 Manifestdateien, 826 bestandene
Tests, 0 Fehler/Fehlschläge/Skip, 15,62 s; Patchinstallation und SHA-256-Integrität
bestanden. Screenshot bestätigt Einzelmarkierung des lateinischen D. Die
buchstabengenaue RTL-Teilauswahl ist automatisiert lokal geprüft, aber noch nicht
separat praktisch bestätigt. Quellbasis aus gesichertem Export 2.16.89 (021) und
Serien 022–025 rekonstruiert.

026: Erste interne RTL-Cursorzuordnung für einzelne arabische/persische Wörter
mit monoton umgekehrten, vollständig validierten Qt-Schriftintervallen. Nur
interne Graphem- und Zellgrenzen, keine Außenkanten, mehrdeutigen Positionen,
Zahlenphrasen oder mehrteiligen Läufe. Visualisierung einer validierbaren
internen Einfügestelle durch schmalen Cursor. Keine Änderung des Shell-Hooks,
der Prozess-/Vordergrundprüfungen, der exakten Readline-Pufferprüfung oder
der Mausprotokolle. Bestehende Standardpfade für Klicks außerhalb der RTL-Läufe
bleiben erhalten. 21 zusätzliche Tests, darunter 1 echte Bash-/PTY-Prüfung
mit exakter Einfügeposition und 1 Qt-/VT-Integrationstest.
027: Ergänzte Hilfe in 22 Sprachen, drei betroffene i18n-Quellnachweise
nachgeführt; keine neuen oder entfallenen erfassten Oberflächenfundstellen.
Projektstand und Version 2.16.92.

Entwicklungsprüfung: 38 Manifestdateien, 724 bestanden, 123 übersprungen,
0 fehlgeschlagen, 11 zusätzliche Untertests, 18,55 s; 12 forkpty-Warnungen.
Python 3.13, Qt/pyte fehlen; die neue grafische Integration ist nicht lokal
in der Entwicklungsumgebung ausgeführt. Praktische Prüfung unter Linux:
bei einer nicht abgeschickten Eingabe `echo "بتثن"` zwischen zwei Zeichen
im Wort per Strg+Klick positionieren und ein arabisches Zeichen einfügen;
Einfügepunkt und tatsächliche Ausgabe überprüfen. Mehrdeutige Schriftformen
weiterhin ablehnen. Keine native Windows-/macOS-Abnahme.

Ziel 2 bleibt aktiv: weitere RTL-Läufe, praktische RTL-Einzelzeichenauswahl,
weitere Shells, Zoomoptionen und Abschlussregression offen. Schätzung: etwa
3–7 funktionale Patches in 2–3 Serien vor nativen Plattformabnahmen; abhängig
von den grafischen Ergebnissen. Nächste Patchnummer 028, Version 2.16.93.


## Terminalentwicklung 2.16.93 – Serie 028–029 (lokale Abnahme offen)

Anwendernachweis für 2.16.92: Patches 026–027 installiert, 38 Manifestdateien,
846 bestanden, 1 fehlgeschlagen, 0 Testfehler/Skip, 17,70 s. Programmstart
2.16.92 und sichtbare Markierung im arabischen Wort bestätigt; exakte
Einfügeposition innerhalb des Wortes noch nicht separat nachgewiesen.
Der Screenshot enthält keine Fehlerdetails. Der vollständige lokale
JSON-Prüfbericht bleibt zur eindeutigen Zuordnung erforderlich.

028: Korrektur eines konkreten Testaufbauproblems im neuen Qt-/VT-Cursortest:
Kindwidget nach Schriftwechsel ausdrücklich anhand der Zellmetriken auf
mindestens 80 Spalten und 5 Zeilen dimensionieren; Raster, Prompt-Zeile und
Endposition vor der eigentlichen Prüfung verifizieren. Alle bisherigen
fachlichen Assertions bleiben erhalten. Keine Änderung der Programmlogik,
Shell-Sicherheitsprüfungen, Benutzertexte oder Hilfe.
029: Projektstand und Versionsdatei aktualisiert.

Entwicklungsprüfung der 38 unveränderten Manifestdateipfade unter Python 3.13:
724 bestanden, 123 übersprungen, 0 fehlgeschlagen, 11 zusätzliche Subtests,
20,19 s, 12 forkpty-Warnungen. PySide6 und pyte fehlen; die geänderte
Qt-Integration ist daher hier nicht ausführbar. Der gefundene Testaufbaufehler
ist eine plausible, aber nicht bestätigte Ursache des lokalen Fehlschlags.
Keine lokale Gesamtfreigabe behaupten; neuen Bericht bei erneutem Fehlschlag
prüfen. Ziel 2 bleibt aktiv. Weitere RTL-Läufe, weitere Shells, Zoomoptionen,
praktische RTL-Auswahl und -Cursorabnahme sowie Abschlussregression offen.
Vor nativen Plattformabnahmen grob 3–7 funktionale Patches in 2–3 Serien,
zuzüglich gegebenenfalls nötiger Fehlerkorrektur nach dem Prüfbericht.
Nächste globale Patchnummer 030, nächste Version 2.16.94.


## Terminalentwicklung 2.16.94 – Serie 030–031 (geliefert, lokale Abnahme offen)

Bestätigte Anwenderabnahme 2.16.93: Patches 028–029 installiert,
SHA-256-Integritätsprüfung bestanden; 38 Manifestdateien, 847 bestanden,
0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 15,95 s. Der frühere
Fehlschlag ist im aktuellen Lauf nicht wieder aufgetreten. Die lokale
Qt-Integration ist automatisch bestanden; die praktische Einfügeposition
in RTL-Wörtern wurde nicht erneut separat bestätigt.

Quellbasis: geprüfter Git-ZIP vom 24.12.2026 (435/435 SHA-256-Nachweise)
plus erfolgreich angewendete Serien 022–029; rekonstruiert 2.16.93.
030: einfache arabische/persische Phrasen mit einzelnen Leerzeichen für
visuelle Cursorziele innerhalb der Wörter unterstützen. Nur lückenlos
zugeordnete, streng umgekehrte Qt-Schriftintervalle und überprüfbare
logische Zellgrenzen sind zulässig; Wortgrenzen, Leerzeichen, numerische
und interpunktierte Phrasen, Mehrdeutigkeiten, Schutz laufender Programme
und die vollständige Readline-Buffer-/Punktprüfung bleiben unverändert
gesperrt bzw. erhalten. Nicht zulässige Grenzen nehmen am Abstandstest
teil, damit ein Klick auf sie nicht zu einer anderen erlaubten Grenze springt.
Bestehende Tests der Wortgrenzen und neuen Phrasenanforderungen präzisiert;
zusätzliche Layout-, Zell-, Qt- und echte Bash-/PTY-Prüfung. Hilfe in allen
22 Sprachen ergänzt, keine neuen Oberflächenschlüssel oder Abhängigkeiten.
031: Projektstand und Version 2.16.94.

Entwicklungsprüfung: 39 Manifestdateien, 752 bestanden, 124 übersprungen,
0 fehlgeschlagen, 11 zusätzliche Untertests, 20,86 s, 13 forkpty-Warnungen.
Python 3.13.5, 357 Python-Dateien mit 3.12-Grammatik geprüft. Qt/pyte fehlen;
insbesondere der neue grafische Phrasentest ist hier nicht ausgeführt.
Echter Bash-/PTY-Phrasentest bestanden. Native Windows-/macOS-Abnahme offen.
Praktische Prüfung: `echo "بتثن بتثن"` ohne Enter eingeben und Strg+Klick
zwischen zwei Buchstaben eines Wortes; schmaler Cursor, exakte Einfügung
und anschließend ausdrücklich gewünschte Ausgabe prüfen. Zwischen den
Wörtern darf kein falscher Cursorpunkt angenommen werden.

Ziel 2 bleibt aktiv. Weitere komplexe RTL-Zuordnung (Zahlen, Satzzeichen),
praktische RTL-Teilauswahl, weitere Shells, Zoomoptionen und Abschlussregression
offen. Grob 4–8 funktionale Patches in 2–4 Serien vor nativen Plattformabnahmen;
abhängig von der Qt-Phrasenabnahme und der Machbarkeit weiterer Shell-Adapter.
Nächste globale Patchnummer 032, nächste Version 2.16.95.


## Terminalentwicklung 2.16.95 – Serie 032–033 (geliefert, lokale Abnahme offen)

Bestätigte Anwenderabnahme 2.16.94: Patches 030–031 installiert,
SHA-256-Integritätsprüfung bestanden; 39 Manifestdateien, 876 bestanden,
0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 16,59 s.
Praktisch bestätigt: Cursor innerhalb beider Wörter einer einfachen
RTL-Phrase positionierbar. Der Klick zwischen den Wörtern wurde bisher
absichtlich abgelehnt; Anwender wünscht auch dort die Cursorpositionierung.

Quellbasis: Git-ZIP vom 24.12.2026 (435/435 SHA-256-Nachweise korrekt),
mit den nachweislich installierten Serien 022–031 unabhängig rekonstruiert;
440 Projektdateien plus Exportmanifest. Ausgangsversion 2.16.94.
032: In vollständig validierten, streng umgekehrt angeordneten einfachen
arabischen/persischen Phrasen sind jetzt beide logischen Grenzen eines
inneren einzelnen Leerzeichens als visuelle Cursorziele zugelassen.
Die jeweils nächstgelegene eindeutige Schriftgrenze gewinnt. Gleichabstand
(z. B. exakte Leerzeichenmitte), äußere Phrasengrenzen, uneindeutige Layouts,
Zahlen-/Satzzeichenphrasen und nicht verifizierte Klicks bleiben gesperrt.
Vollständige Readline-Buffer-/Punktprüfung bleibt unverändert. Zwei neue
echte Bash-/PTY-Tests prüfen exakte Einfügung vor/nach Leerzeichen und
Ablehnung falscher Punkte; zwei zusätzliche Qt-Parameterfälle prüfen
beide Seiten, Halbflächen und Mittelpunkt sowie die visuelle Cursoranzeige.
Bestehende Tests an die ausdrücklich erweiterte Anforderung angepasst;
Negativprüfungen bleiben erhalten. Hilfe in allen 22 Sprachen aktualisiert,
keine neuen Bibliotheken. 033: Projektstand und Version 2.16.95.

Entwicklungsprüfung: 39 Manifestdateien, 754 bestanden, 126 übersprungen,
0 fehlgeschlagen, 11 zusätzliche Untertests, 24,27 s, 15 forkpty-Warnungen.
Python 3.13.5, 357 Python-Dateien mit 3.12-Grammatik geprüft. Qt/pyte fehlen;
beide neuen Bash-/PTY-Tests bestanden, die zusätzlichen grafischen Fälle
sind nicht ausgeführt. Native Windows-/macOS-Abnahme offen.
Praktische Prüfung: `echo "بتثن بتثن"` ohne Enter eingeben, Schrift vergrößern,
Strg+Klick leicht links bzw. rechts von der Mitte des sichtbaren Leerzeichens;
schmalen Cursor und exakte Einfügung kontrollieren. Exakter Gleichabstand
wird weiterhin nicht geraten. Keine Befehlsausführung durch Mausklick.

Ziel 2 bleibt aktiv. Weitere komplexe RTL-Zuordnung (Zahlen, Satzzeichen),
praktische RTL-Teilauswahl, weitere Shells, Zoomoptionen und Abschlussregression
offen. Grob 3–7 funktionale Patches in 2–3 Serien vor nativen Plattformabnahmen;
abhängig von der lokalen Qt-Abnahme und den weiteren Shell-Adaptern.
Nächste globale Patchnummer 034, nächste Version 2.16.96.


## Terminalentwicklung 2.16.96 – Serie 034–035 (geliefert, lokale Abnahme offen)

Bestätigte Anwenderabnahme 2.16.95 / 032–033 am 25.12.2026:
39 Testdateien, 880 bestanden, 0 fehlgeschlagen, 0 Testfehler,
0 übersprungen, 16,67 s; Patchinstallation und SHA-256-Integrität bestanden.
Anwenderbilder bestätigen sichtbare Einfügegrenzen zwischen und innerhalb
zweier arabischer Wörter sowie den Blockcursor in lateinischem Text.
Anwender meldet mehrfache Klickversuche, fehlendes Blinken des schmalen
RTL-Cursors und umgekehrt erscheinende Pfeiltasten innerhalb von RTL-Text.

034: Der Blinktimer invalidierte nur die logische Terminalzelle, obwohl der
geformte RTL-Cursor an einer anderen visuellen Position liegt. Beide
Blinkphasen invalidieren jetzt die betroffene Zeile, falls die logische
Position in einem RTL-Schriftlauf liegt. Der normale Zellpfad bleibt erhalten.
Nach angenommenem Bash-Mauscursorauftrag beginnt die sichtbare Phase erneut,
sofern Fokus und aktiviertes Blinken vorliegen. Für das exakte Zentrum eines
nachweislich einfachen Leerzeichens wird nun die visuell rechte Grenze
gewählt; alle anderen Gleichstände, äußeren und unklaren Grenzen bleiben
wie bisher gesperrt. Der vollständige Bash-Puffer-/Positionsabgleich,
Vordergrundprozessschutz und das Tastaturprotokoll bleiben unverändert.
Pfeiltasten folgen weiterhin der logischen Bash-Zeichenreihenfolge, die
innerhalb eines RTL-Laufs visuell umgekehrt erscheint. Der schmale Cursor
markiert die Einfügegrenze, der Blockcursor bleibt außerhalb erhalten.
Hilfe in 22 Sprachen aktualisiert, keine neuen Laufzeitabhängigkeiten.

Lokale Entwicklungsprüfung (Python 3.13, ohne PySide6/pyte): alle 40
Manifestdateien auf dem funktionalen Zwischenstand: 769 bestanden,
127 übersprungen, 11 zusätzliche Untertests bestanden, keine Fehlschläge,
23,57 s. Neue Tests prüfen beide Blinkphasen, den unveränderten ASCII-Pfad,
Fokus/Blinkeinstellung, weiterhin abgewiesene komplexe Phrasen und (lokal
noch ausstehend) die tatsächliche grafische Invalidierungsregion. Zwei
bisherige Testfälle prüfen jetzt die ausdrücklich geänderte Mittelpunktsregel.
035: Projektstand und Version 2.16.96. Praktische Qt-Abnahme erforderlich.

Praktische Prüfung: `echo "بتثن بتثن"` ohne Enter eingeben. Bei verschiedenen
Schriftgrößen per Strg+Klick beide Seiten und die Mitte des Zwischenraums
anwählen. Der schmale Cursor soll sichtbar blinken; auch innerhalb der Wörter
prüfen. Bei `echo` bleibt der normale Blockcursor. Die Pfeiltastenbelegung
wird nicht umgekehrt; die sichere logische Einfügeposition ist zu prüfen.

Ziel 2 bleibt aktiv: komplexe RTL-Zahlenphrasen und vollständige Bidi-Zuordnung,
praktische RTL-Teilauswahl, weitere Shells, Zoomoptionen, Abschlussregression
und native Plattformabnahmen offen. Grobe Restschätzung 3–7 funktionale
Patches in 2–3 Serien vor nativen Plattformabnahmen, abhängig von der
praktischen Qt-Abnahme und den weiteren Shell-Adaptern.
Nächste globale Patchnummer 036, nächste Version 2.16.97.


## Terminalentwicklung 2.16.97 – Serie 036–037 (geliefert, lokale Abnahme offen)

Bestätigte Anwenderabnahme 2.16.96 / 034–035 (25.12.2026):
40 Manifestdateien, 896 bestanden, 0 fehlgeschlagen, 0 Testfehler,
0 übersprungen, 19,87 s; Patchinstallation und SHA-256-Integrität bestanden.
Anwender bestätigt die praktische Prüfung auf ganzer Linie: RTL-Blinken,
Mauspositionierung innerhalb und zwischen einfachen RTL-Wörtern. Die
logische Bash-Pfeiltastensteuerung bleibt unverändert.

036: Für bereits vom Renderer unterstützte, begrenzte RTL-Zahlenphrasen
und Phrasen mit arabischen Satzzeichen werden interne Grenzen innerhalb
von Wörtern und Zahlen als Kandidaten zugelassen. Die tatsächliche
Qt-Glyphgeometrie muss lückenlos und eindeutig sein; die numerischen
Teilabschnitte müssen visuell vorwärts, die RTL-Abschnitte rückwärts
angeordnet sein. An allen übrigen Grenzen (einschließlich Richtungswechsel,
Satzzeichen außerhalb von Zahlen und Leerzeichen in komplexen Phrasen),
bei nicht eindeutiger Geometrie und Gleichständen bleibt die Sperre erhalten.
Das Treffen einer gesperrten Grenze wird nicht auf eine andere legale
Grenze umgedeutet. Einfache RTL-Phrasen behalten die vorhandene Regel
für Leerzeichen. Das exakte Readline-Puffer-/Positionsprotokoll und
Vordergrundprozessschutz bleiben unverändert. Kein neuer Laufzeitbedarf.
Hilfe in 22 Sprachen aktualisiert. Der ältere Negativtest unterscheidet
nun verifizierbare Wortgrenzen von weiterhin gesperrten Übergängen.
Zwei echte Bash-/PTY-Tests prüfen exakte Wort- und Zifferneinfügung,
einschließlich Ablehnung veralteter Cursorpositionen vor der Ausführung.
Neue Tests für synthetische visuelle Geometrie sowie vier Qt-Varianten
(westliche, persische, arabisch-indische Ziffern und native Dezimaltrennung).

037: Versionsanhebung und Fortschreibung. Ausgangsstand aus 435 SHA-256-
geprüften Exportdateien vom 24.12.2026 und Patches 022–035 rekonstruiert.
Die lokale Prüfumgebung hat Python 3.13.5, Bash 5.2.37, kein PySide6 und
kein pyte; die Qt-Tests und native Plattformabnahmen bleiben offen.
Prüfergebnis der finalen Manifestserie: 41 Testdateien, 788 bestanden, 131 übersprungen,
0 fehlgeschlagen, 11 zusätzliche Untertests bestanden, 23,26 s.

Praktische Abnahme: `echo "بتثن ۱۲۳ بتثن"` ohne Enter eingeben, mit
Strg+Klick innerhalb eines Wortes und zwischen den Ziffern positionieren,
gezielt ein Zeichen bzw. eine Ziffer einsetzen. Zahlenrichtung beachten,
mit Enter und Vergleich der logischen Ausgabe die tatsächliche Position
prüfen. Richtungsübergänge bleiben blockiert. Mit westlichen und
arabisch-indischen Ziffern sowie persischen Dezimalzahlen wiederholen.
Ziel 2 bleibt aktiv: vollständige Bidi-Zuordnung einschließlich komplexer
Übergänge, praktische RTL-Teilauswahl, weitere Shells, Zoomoptionen,
Abschlussregression und native Plattformabnahmen offen. Grob 3–7 weitere
funktionale Patches in 2–3 Serien vor nativen Plattformabnahmen; abhängig
von Qt-Abnahme, sicheren Übergängen und Aufwand der Shell-Adapter.
Nächste globale Patchnummer 038, nächste Version 2.16.98.


## Terminalentwicklung 2.16.98 – Serie 038–039 (geliefert, lokale Abnahme offen)

Bestätigter Anwenderbericht 2.16.97 / 036–037 vom 25.12.2026: Patch
installiert; 41 Manifestdateien, 915 bestanden, 4 fehlgeschlagen,
0 Testfehler, 0 übersprungen, 18,19 s. Alle vier Fehlschläge betreffen
`test_qt_numeric_and_word_cursor_same_visual_edge` (westliche,
persische, arabisch-indische Ziffern und persische Dezimaltrennung).
Der Fehler tritt vor der tatsächlichen Klickprüfung auf: Mindestens
eine erwartete visuelle Einfügegrenze ist nicht verfügbar (None).
Die genaue Qt6-Geometrie der Anwenderinstallation ist noch unbekannt.

038: Bei fehlender eindeutiger Zuordnung durch die bisherigen
Qt-Edge-Paare wird für die bereits begrenzte RTL-Phrasengrammatik ein
zusätzlicher, bedarfsgesteuerter Prüfweg genutzt. CursorOnCharacter
misst die visuellen Zeichenintervalle; die bisherige Richtungsfolge,
vollständige Abdeckung und eine von Qt gemeldete Einfügegrenze müssen
für jede zulässige Position bestätigt sein. Richtungsübergänge und
mehrdeutige Positionen bleiben gesperrt. Kein Überspringen der
Readline-Puffer-/Positionsprüfung, kein neuer Laufzeitbedarf. Die
Textauswahl und Zeichenzeichnung bleiben unverändert. Vier zusätzliche
Regressionsfälle prüfen ungleich breite Zeichen, fehlende/mehrdeutige
Edge-Paare, falsche Ziffernrichtung und fehlende unabhängige Bestätigung.
Die bisherigen vier Qt-Tests behalten ihre fachlichen Anforderungen;
bei erneutem Fehlschlag liefern sie die konkrete Schriftgeometrie.
Die bereits in allen 22 Sprachen dokumentierte Bedienung und ihre
Sicherheitsgrenzen ändern sich nicht; keine neuen Oberflächentexte.

039: Abnahmestand, späteren Erweiterungsvorschlag und Version fortschreiben.
Ausgangsstand aus 435 SHA-256-geprüften Exportdateien und Patches
022–037 rekonstruiert, alle 443 Projektdateien stimmen mit der
Arbeitsbasis überein. Prüfung hier mit Python 3.13.5/Bash 5.2.37:
41 Manifestdateien, 792 bestanden, 131 übersprungen, 0 fehlgeschlagen,
11 zusätzliche Untertests bestanden, 23,03 s. PySide6 und pyte fehlen;
keine bestätigte Qt6-Abnahme der vier beim Anwender fehlgeschlagenen
Tests. Separater Diagnoseversuch mit installierter nativer Qt5-Bibliothek:
visuelle Wiederherstellung für vier Zahlenschreibweisen bestanden;
kein Ersatz für die PySide6-/Qt6-Integrationstests. Bei erneutem Fehler
vollständigen Manifestbericht mit neuer Geometriediagnose auswerten.
Ziel 2 bleibt aktiv. Geschätzt weitere 3–7 funktionale Einzelpatches in
2–3 Serien vor nativen Plattformabnahmen, abhängig von Qt6-Abnahme,
komplexen Bidi-Übergängen, weiteren Shells und Abschlussregression.
Nächste globale Patchnummer 040, nächste Version 2.16.99.

## Terminalentwicklung 2.16.99 – Serie 040–041 (geliefert, lokale Abnahme offen)

Bestätigter Anwenderstand 2.16.98 / 038–039 vom 25.12.2026:
Patchinstallation und SHA-256-Integrität bestanden, 41 Manifestdateien,
923 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 17,95 s.
Die vier zuvor fehlgeschlagenen Qt6-Tests sind damit bestanden. Praktisch
gezeigt: Cursor innerhalb der Zahlen; Anwender meldet aber weiterhin
nicht erreichbare Leerzeichen in komplexen RTL-Zahlenphrasen. Weitere
nicht getestete Positionen nicht als abgenommen bewerten.

040: Die beiden Grenzen eines einzelnen Leerzeichens zwischen sicheren
Wort-/Zahlengruppen werden als getrennte logische Einfügepunkte mit
expliziter RTL-Affinität auf die rechte bzw. linke sichtbare Leerzeichengrenze
abgebildet. Bei exakt mittigem Klick wird die rechte Grenze gewählt.
Die vollständige geometrische Abdeckung und erwartete Richtungsfolge
bleiben Voraussetzung; bei der Qt-Wiederherstellung werden die visuellen
Leerzeichenintervalle durch CursorOnCharacter bestätigt. Die unabhängige
cursorToX-Bestätigung an bisherigen Nicht-Leerzeichen-Grenzen bleibt
unverändert erforderlich. Direkte Richtungswechsel, Satzzeichengrenzen
außerhalb von Zahlen, unklare Geometrien und äußere Grenzen bleiben
weiterhin geschützt. Readline-Puffer-/Positionsprüfung unverändert.
Keine Änderung an Rendering, Kopieren oder Tastaturbelegung. Vier neue
Bash-/PTY-Tests prüfen die Einfügung auf beiden Seiten beider Leerzeichen,
drei weitere Tests prüfen einzelne Ziffern. Bestehende Tests prüfen jetzt
auch die erweiterten zulässigen Positionen, beide Zieh-/Klickseiten,
Mittelpunkte, exakte Einfügepositionen und weiterhin gesperrte Positionen.
Hilfe in 22 Sprachen nachgeführt, keine neuen Oberflächentexte.

041: Abnahme dokumentiert und version.txt auf 2.16.99 angehoben. Ausgangsstand
unabhängig aus 435 SHA-256-geprüften Exportdateien und Patches 022–039
rekonstruiert; alle 443 Dateien entsprechen der Arbeitsbasis. Manifestlauf
mit Python 3.13.5/Bash 5.2.37: 41 Dateien, 799 bestanden, 131 übersprungen,
0 fehlgeschlagen, 11 zusätzliche Untertests, 23,08 s. Alle vier neuen
Bash-Tests bestanden. Native Qt5-Diagnose für vier Zahlenschreibweisen
prüft beide Seiten und Mittelpunkte; PySide6 und pyte fehlen hier weiterhin,
Qt6-Integration und praktische Bedienung sind nicht abgenommen.
Python-3.12-Grammatikprüfung: 359 Python-Dateien bestanden.
Ziel 2 bleibt aktiv. Weitere 3–6 funktionale Einzelpatches in 2–3 Serien
vor nativen Plattformabnahmen geschätzt: komplexe Restgrenzen, weitere
Shells, praktische RTL-Teilauswahl und Zoomoptionen, Abschlussregression.
Die tatsächliche Abnahme kann weitere Korrekturen erfordern. Der spätere
Tab-Aktivitäts-/Vorschaublock bleibt unverändert offen.
Nächste globale Patchnummer 042; nächste Version voraussichtlich 2.16.100.

## Terminalentwicklung 2.16.100 – Serie 042–043 (geliefert, lokale Abnahme offen)

Bestätigter Anwenderstand 2.16.99 / 040–041 vom 25.12.2026:
Patchinstallation und SHA-256-Integrität bestanden, 41 Manifestdateien,
930 bestanden, 0 fehlgeschlagen, 0 Testfehler, 0 übersprungen, 19,14 s.
Anwender bestätigt links und rechts erreichbare Leerzeichengrenzen und
präzisiert anschließend: Auch ein mittiger Klick wählt eine der beiden
Einfügepositionen korrekt. Bei einem einzelnen Leerzeichen existiert kein
zusätzlicher logischer Einfügepunkt in der Mitte. Kein weiterer Fehler an
dieser Stelle nachgewiesen; keine Änderung an der Cursor- oder Zeichenlogik.

042: Bestehende Qt-Integrationstests zusätzlich mit ganzzahlig gerundeten
Mauskoordinaten beiderseits des Leerzeichenmittelpunkts prüfen; vier neue
reine Geometrietests mit unterschiedlichen Zahlenschreibweisen, Skalierungen
und gerundeten Koordinaten. Zwei neue echte Bash-/PTY-Tests prüfen die
Pfeiltastenbewegung durch ein bzw. zwei aufeinanderfolgende Leerzeichen
zwischen RTL-Wörtern, anhand des vollständigen Readline-Puffers und seiner
exakten logischen Position. Bei zwei Leerzeichen ist die Position zwischen
beiden im Bash-Puffer nachgewiesen; die grafische Zuordnung mehrerer
Leerzeichen in einer RTL-Phrase bleibt separat zu prüfen (Tabellenschutz).
Keine bestehenden Tests entfernt oder abgeschwächt. Keine funktionalen
Änderungen, keine neuen Benutzertexte oder Änderungen der Hilfe erforderlich.

043: bestätigte Abnahme dokumentiert, version.txt auf 2.16.100 angehoben.
Manifestlauf (41 Dateien, Python 3.13): 805 bestanden, 131 übersprungen,
0 fehlgeschlagen, 11 zusätzliche Untertests, 20,44 s. Alle sechs neuen
Testfälle bestanden; die erweiterten Qt6-Testvarianten sind mangels PySide6
und pyte nicht ausgeführt. Lokale Qt6-Abnahme und praktische Prüfung von
Mehrfachleerzeichen offen. Ziel 2 bleibt aktiv. Noch etwa 3–6 funktionale
Einzelpatches in 2–3 Serien vor nativen Plattformabnahmen: übrige komplexe
RTL-Grenzen, Shell-Adapter, praktische RTL-Teilauswahl und Zoomoptionen,
Abschlussregression. Die aktuelle Serie sichert das bestätigte Verhalten,
verändert aber den funktionalen Restumfang nicht. Spätere Tab-Aktivitäts-
und Vorschaufunktionen unverändert eingeplant.
Nächste globale Patchnummer 044; nächste Version voraussichtlich 2.16.101.

## Abschluss Ziel 2 und Übergang zu Ziel 3 – Patch 044

Anwenderabnahme 2.16.100 / 042–043 (25.12.2026): 936 von 936
Manifesttests bestanden, keine Fehler/Skips, 19,23 s. Integritätsprüfung
bestanden. Die Bildschirmfotos zeigen die Version 2.16.100 und einen
positionierten Cursor in den Abständen vor bzw. nach der Zahl bei den
Beispielen mit zwei und vier Leerzeichen. Der Anwender erklärt den erreichten
Stand für ausreichend und möchte jetzt zu den weiteren Aufgaben übergehen.
Die frühere Restaufwandsschätzung für die laufenden RTL-Arbeiten entfällt.

Abgrenzung des Abschlusses:

| Teilbereich | Status |
|---|---|
| Terminalzoom-Grundfunktion, CJK-/Unicode-Beispiele, Kopieren und Einfügen | 🟢 Bestätigt |
| Bash-Cursor für die getesteten gemischten Eingaben, RTL-Wörter und Zahlen, einzelne Leerzeichen, Cursorblinken | 🟢 Bestätigt im getesteten Umfang |
| Mehrfachleerzeichen | 🟢 Gezeigte Beispiele; keine vollständige Abnahme aller Layoutvarianten |
| Regression der 41 Manifestdateien | 🟢 936 bestanden, 0 Fehler/Skips |
| Erweiterte Zoomoptionen und RTL-Einzelzeichenwahl | 🟡 Implementiert; nicht alle praktischen Abnahmen dokumentiert |
| Beliebige komplexe bidirektionale Schriftläufe, mehrdeutige Einfügegrenzen, vollständige visuelle RTL-Zuordnung | 🟡 Begrenzte Unterstützung; bekannte Sicherheitsgrenzen bleiben erhalten |
| Maus-Cursoradapter für weitere Shells | 🔴 Ausstehend, auf spätere plattformspezifische Arbeiten verschoben |
| Native Windows-/macOS-Abnahmen und vollständige Gesamtregression | ⚪ Ausstehend; in Ziel 6 berücksichtigen |

Die verbleibenden Punkte sind keine Voraussetzungen für den Beginn von Ziel 3.
Ziel 1 behält seine bereits dokumentierten Restabnahmen. Keine pauschale
Behauptung vollständiger Unicode-, Shell- oder Plattformunterstützung.

### Ziel 3 – integrierter mehrzeiliger Befehlseditor (nächster Funktionsblock)

Die nachstehenden Details sind ein Entwicklungsvorschlag für Ziel 3, keine
bereits implementierten oder separat bestätigten Funktionsanforderungen.
Vor Umsetzung die vorhandenen Eingabe- und Ausführungswege erneut prüfen.
`src/shelldeck_terminal_widget.py` stellt bereits `execute_saved_shell_command`
mit Schutz für laufende Prozesse, Passworteingabe und ungesendete Eingaben
bereit. Die Bash-Readline-Brücke und der native VT-Ausführungsweg müssen für
mehrzeilige Befehle gesondert beurteilt werden; der Schnellbefehlsweg ist kein
pauschaler Nachweis für sichere Editorausführung auf allen Shells.

1. Einen integrierten, ausreichend großen mehrzeiligen Texteditor mit
   Rückgängig/Wiederholen, Auswahl, Kopieren/Einfügen und normaler
   Cursorsteuerung anbieten. Enter fügt eine neue Zeile ein, startet keinen
   Prozess. Mehrzeilige Entwürfe unabhängig vom VT-Ausgabepuffer bearbeiten.
2. Entwürfe pro Terminaltab isolieren, beim Wechsel erhalten und erst nach
   ausdrücklichem Verwerfen löschen. Nicht automatisch ausführen. Eine
   etwaige dauerhafte Speicherung ist optional und unter Datenschutzaspekten
   gesondert zu prüfen (keine ungefragte Speicherung von Befehlsgeheimnissen).
3. Vorbereitung und Ausführung trennen: Zieltab eindeutig, bestehende
   Befehlswege wiederverwenden, Shell-/Backend-Unterstützung nachweisen,
   laufende Programme und ungesendete Eingaben nicht überschreiben, keine
   implizite Enter-Ausführung beim Übertragen. Ausführung nur ausdrücklich
   freigegeben; Zeilenumbrüche, Einrückungen und Shell-Syntax erhalten.
   Vorbefehle nur über die bestehende Steuerung und eine klare Benutzerwahl.
4. Hilfe und UI in allen 22 Sprachen, Qt-/PTY-Tests, echte Mehrzeiler mit
   Quoting, Zeilenfortsetzungen und Unicode, Tabwechsel, Abbruch, keine
   Ausführung bei leerem oder verworfenem Entwurf. Keine Regression bei
   Schnellbefehlen, Tastatursteuerung und Einbettung in VisualEdit.

Vorläufige Schätzung für Ziel 3: 4–8 funktionale Einzelpatches in 2–3
zusammenhängenden Serien. Die genaue Restzahl nach erster Quellcode- und
Schnittstellenprüfung der Editorintegration aktualisieren. Native
Plattformabnahmen zusätzlich; keine bereits erfüllten Ziele vortäuschen.

### Späterer Entwicklungsblock: Tab-Aktivitätsanzeige und Live-Vorschau

Historischer Anwendervorschlag vom 25.12.2026. Erste Umsetzung in
2.16.104 / 060–064 geliefert; aktueller Stand und offene Abnahmen siehe oben.

- Aktivitätsanzeige in jeder Registerkarte, auch bei inaktiven Tabs:
  laufende Aufgabe animiert; Eingabebereitschaft, erfolgreich/fehlerhaft
  abgeschlossene Aufgabe, neue Ausgabe und beendeter Prozess unterscheidbar.
  Unbekannter Zustand explizit kennzeichnen, keine Erfolgsmeldung ohne
  verlässlichen Rückgabecode. Nicht ausschließlich anhand von Ausgabe oder
  CPU-Aktivität entscheiden; stille Aufgaben und wartende Programme
  berücksichtigen. Keine Behauptung, alle Hintergrundjobs einer Shell
  erkennen zu können. Abschlussstatus beim Tabwechsel optional quittieren.
- Optionaler Mouseover: nach kurzer Verzögerung eine lesbare Miniatur des
  aktuellen Terminalinhalts des betreffenden Tabs (kein Tabwechsel, keine
  Fokus- oder Größenänderung der laufenden Sitzung); nur während Mouseover
  und bei Änderungen aktualisieren. Laufzeit/Status/Rückgabecode nur bei
  zuverlässigen Daten anzeigen. Keine Speicherung oder externe Übertragung
  von Vorschauinhalten, Passwortschutz und Datenschutz berücksichtigen.
- Ressourcenschonend: gemeinsame Animation statt Timer pro Tab, kleine
  Aktualisierungsbereiche, ereignisgesteuerte Zustände soweit verfügbar;
  höchstens eine aktive Vorschau, gedrosselt (z. B. 2–4 Aktualisierungen/s),
  keine permanente Erfassung inaktiver Tabs, sofortiger Stopp beim Verlassen.
  Funktionen separat deaktivierbar, reduzierte Animation berücksichtigen.
- Plattform-/Backendgrenzen von PTY, ConPTY, QProcess und Shell-Integration
  prüfen; eingebettetes Terminal-Widget in VisualEdit berücksichtigen.
  Keine zusätzlichen Pflichtabhängigkeiten ohne Freigabe. Hilfe und UI in
  allen 22 Sprachen. Tests für stumme Prozesse, Statuswechsel, schnelle
  Tabwechsel, abgedockte Tabs, Beendigung, Fensterfokus und deaktivierte
  Funktionen; Leistung mit und ohne Vorschau bei vielen Tabs vergleichen.
  Kein messbarer Mehrbedarf im deaktivierten Zustand als Entwicklungsziel;
  tatsächliche CPU-/Speicher-/Antwortzeitmessungen statt pauschaler Garantie.
- Grobe Aufwandsschätzung: 4–7 Einzelpatches in 2–3 Serien, abhängig von
  der vorhandenen verlässlichen Prozessstatusinformation und der nativen
  plattformübergreifenden Abnahme; nicht Teil der Restschätzung von Ziel 2.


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
