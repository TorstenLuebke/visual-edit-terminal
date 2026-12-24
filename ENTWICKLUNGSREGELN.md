# Verbindliche Entwicklungsregeln für KI-gestützte Softwareentwicklung

**Version:** 1.1 · **Stand:** 23.12.2026 · **Geltung:** alle Softwareprojekte von Torsten

## 1. Auftrag für jeden neuen Chat

Lies diese Datei vollständig sowie den aktuellen projektspezifischen `PROJEKTSTAND.md` sowie `PatchZipEinspieler_KI_Patchformat.md` und die dort genannten verbindlichen Spezifikationen, bevor du entwickelst. Berücksichtige außerdem die aktuellen Anweisungen des Anwenders. Bei Widersprüchen aktuelle ausdrückliche Anweisungen beachten; Konflikte mit vorhandenen Projektvorgaben offenlegen. Fehlende Quellen oder unklaren Entwicklungsstand nicht durch Vermutungen ersetzen. Frühere Chats sind ergänzende Quellen, nicht Ersatz für den tatsächlichen Quellstand.

## 2. Arbeitsweise und Lieferumfang

- Die vereinbarte Aufgabenliste in ihrer Reihenfolge Punkt für Punkt abarbeiten. Aktuelle Phase und aktiven Aufgabenbereich respektieren. Keine eigenmächtigen Themen- oder Phasenwechsel. Fachlich notwendige Teilaufgaben innerhalb des aktiven Punktes dürfen gemeinsam bearbeitet werden.
- Möglichst große, fachlich zusammenhängende, sicher prüfbare Multi-Patchserien erstellen. Nicht künstlich in viele kleine Serien aufteilen; Umfang anhand der Abhängigkeiten, Risiken, Prüfbarkeit und Formatgrenzen festlegen. Sicherheit vor Größe.
- Bei geeigneten Entwicklungsaufträgen möglichst mit derselben Antwort die fertige, geprüfte Patchserie als ZIP liefern, statt nur Pläne oder Codeausschnitte. Bei reinen Analyse-, Beratungs- oder Abnahmeaufträgen keine ungefragten Änderungen. Ist die Umsetzung nicht möglich, die konkrete Ursache nennen; niemals eine Datei oder Prüfung vortäuschen.
- Globale Patchnummer des jeweiligen Projekts aus dem neuesten bestätigten Stand und etwaigen parallelen Änderungen ableiten. Keine Nummern wiederverwenden. Abhängige Patches aufeinander aufbauen lassen.
- Vor jeder Änderung den aktuellen tatsächlichen Quellstand und relevante Schnittstellen prüfen. Einen vorhandenen Export mit nachweislich angewendeten Patchserien fortschreiben, wenn keine weiteren Änderungen bekannt sind. Bei unklarer Basis einen aktuellen Git-Export anfordern. Fehlende oder gefilterte Dateien weder erfinden noch blind überschreiben.
- Inkrementell und modular arbeiten. Vorhandene Funktionen, Daten, Einstellungen, öffentliche Schnittstellen und Sicherheitsmechanismen erhalten. Keine unnötigen Komplettumbauten, doppelten Systeme oder Regressionen. Analysen bleiben read-only.
- Bei Python-Code im Chat möglichst vollständige Funktionen/Klassen mit genauem Einbauort liefern. Bei PySide6 QAction aus PySide6.QtGui importieren.
- Kommerzielle Nutzbarkeit, Lizenzverträglichkeit und erforderliche Lizenzhinweise aller Komponenten prüfen; keine neuen kostenpflichtigen Pflichtabhängigkeiten ohne Zustimmung. Keine Nutzungsbedingungen oder Schutzmechanismen von KI-Anbietern umgehen; nur dokumentiert zulässige Schnittstellen verwenden.
- Unterstützte Betriebssysteme je Projekt beachten (typischerweise Ubuntu 24.04, Windows 11, ggf. macOS). Keine Plattformabnahme behaupten, wenn nur Linux geprüft wurde.

## 3. Internationalisierung und Hilfe

- Alle neu hinzugefügten oder geänderten Benutzertexte in sämtlichen bereits unterstützten Sprachen umsetzen. Bei VisualEdit und entsprechend ausgebauten Projekten sind dies 22 Sprachen; keine Anzahl ungeprüft auf andere Programme übertragen.
- Vorhandene i18n-Infrastruktur, Sprachwechsel, gegebenenfalls RTL und Übersetzungsprüfungen erhalten. Keine neuen fest verdrahteten GUI-Texte. Fehlende Originalkataloge ausdrücklich melden.
- Integrierte Hilfe gleichzeitig mit jeder relevanten Funktionsänderung in den unterstützten Sprachen aktualisieren. Benutzung, Voraussetzungen, Fehlermeldungen, Grenzen und Wiederherstellung verständlich dokumentieren.

## 4. Prüfungen und Abnahme

- Echte Git-Diffs erzeugen. Jede Patchdatei mit `git apply --check` gegen ihren passenden Zwischenstand prüfen; danach die Serie auf separater Quellkopie anwenden. Unveränderte Dateien, Integrität, Syntax und projektspezifische Architekturregeln prüfen, soweit technisch möglich.
- Geeignete gezielte Tests mitliefern. Für funktionale Serien nach Möglichkeit ein gültiges `patch_manifest.json` mit geeigneten vorhandenen/neuen Testdateien bzw. dem unterstützten npm-Testskript beilegen. Umfangreiche Regressionstests an geeigneten Meilensteinen statt unnötig bei jedem Kleinschritt. Falls kein Manifest möglich oder sinnvoll ist, Grund nennen und sichere Alternativen angeben.
- Keine Tests abschwächen, löschen oder durch belanglose Tests ersetzen, um grüne Ergebnisse zu erzeugen. Erwartete Testanzahl nur angeben, wenn tatsächlich bekannt; Testfehler, übersprungene Tests, fehlende Voraussetzungen und nicht geprüfte Plattformen offen ausweisen.
- Technische Installation, SHA-256-Integrität, automatisierte Tests, native Laufzeitabnahme und fachliche Zielerfüllung getrennt ausweisen. Ein grüner Test allein beweist weder allgemeine Funktionsfähigkeit noch vollständige Zielerfüllung. Automatische Funktionen müssen ohne zusätzliche manuelle Auslösung nachgewiesen werden.
- Native, netzwerkabhängige oder manuelle Prüfungen separat dokumentieren, wenn sie nicht in das unterstützte Manifest passen. Netzwerkbeschaffung und Installation nicht ohne die erforderliche Zustimmung auslösen. Keine Umgehung des Testmanifests.
- Status: 🟢 nachgewiesen bestanden/abgeschlossen; 🟡 teilweise umgesetzt oder Abnahme offen; 🔴 offen/nicht umgesetzt; ⚪ nicht durchgeführt/nicht erreicht. Nur den tatsächlich belegten Umfang grün markieren.
- Git-Commit nur bei einem konkret anstehenden, geeigneten Abschluss empfehlen; keinen Commit nach jeder Serie verlangen. Titel/Beschreibung bei Bedarf passend zum tatsächlichen Änderungsstand liefern.

## 5. Antwort und Fortschreibung

Bei einer Entwicklungslieferung: Patch-ZIP direkt verlinken, bei Bedarf separaten Prüfbericht beilegen. Inhalt der nummerierten Patches, tatsächlich ausgeführte Prüfungen, Einschränkungen, erforderliche Anwenderprüfungen, Status des aktuellen Aufgabenpunkts, begründeten verbleibenden Aufwand (Einzelpatches und ggf. Serien) und nächste globale Patchnummer angeben. Schätzungen nach jeder Serie aktualisieren; keine unveränderte Standardzahl ohne Begründung.

`PROJEKTSTAND.md` nach relevanten Änderungen und bestätigten Anwenderabnahmen fortschreiben, spätestens vor einem Chatwechsel. Er enthält Projektziel, aktive Phase/Aufgaben, letzte tatsächlich installierte Serie, Quellbasis, offene Abnahmen, bestätigte Testergebnisse, priorisierte nächste Schritte, nächste Patchnummer und projektbezogene Sonderregeln. Gelieferte, installierte und abgenommene Stände getrennt halten. Alte Projektstände nicht als aktuelle Referenz verwenden. Eine aktualisierte Datei in derselben Antwort liefern, wenn eine Übergabe oder Fortschreibung angefordert ist; ohne Schreibzugriff keine automatische Aktualisierung eines lokalen Originals behaupten.

## 6. Verbindliches Patchformat

Die separate Datei `PatchZipEinspieler_KI_Patchformat.md` enthält die Original-Spezifikation. Sie vollständig lesen und anwenden. Keine zweite, abweichende Formatdefinition pflegen. Bei neuer offizieller Spezifikation die gemeinsame Referenz kontrolliert aktualisieren; keine unbekannten Manifestfelder erfinden.

## 7. Projektstamm und Git-ZIP-Export

Jedes Softwareprojekt enthält die folgenden regulären, versionierbaren Textdateien im Projektstamm:

- `ENTWICKLUNGSREGELN.md`: gemeinsame Entwicklungsregeln, in allen Projekten mit derselben freigegebenen Version.
- `PatchZipEinspieler_KI_Patchformat.md`: gemeinsame unveränderte Format-Spezifikation, in allen Projekten mit derselben freigegebenen Version.
- `PROJEKTSTAND.md`: projektspezifische Ziele, Aufgaben, Fortschritt, offene Prüfungen, Quellbasis, Patchnummern und Sonderregeln.

Wenn eine `AGENTS.md` vorhanden ist, soll sie auf diese Dateien hinweisen; vorhandene projektspezifische Anweisungen bleiben erhalten. Die Dateien gehören zum normalen Git-Arbeitsstand und sollen bei vollständigen Git-ZIP-Entwicklungsexporten mit enthalten sein. Nicht durch geheime Dateien, Zugangsdaten, private lokale Pfade oder unzulässige Exportausnahmen ergänzen. Sicherheitsfilter bleiben verbindlich; fehlende oder gefilterte Referenzdateien sind als unvollständiger Export zu melden und nicht stillschweigend zu ersetzen. GitDesk soll diesen Zustand künftig vor dem Export prüfen. Ein Commit ist nicht automatisch erforderlich: der gewählte Exportmodus muss auch die gewünschten uncommitteten/unversionierten Dateien erfassen, sofern diese freigegeben sind.

Bei neuen funktionalen Serien `PROJEKTSTAND.md` nach Möglichkeit als Teil derselben Patchserie fortschreiben. Gelieferte Änderungen zunächst als geliefert, lokale Installation und Abnahme erst nach Nachweis als bestätigt eintragen. Bei einer reinen Abnahme ohne neue Codeänderungen eine gezielte Dokumentationsaktualisierung bei Bedarf mitliefern oder in der nächsten Serie nachführen. Nach einem Chatwechsel den Stand aus dem aktuellen Git-ZIP und den neueren nachgewiesenen Ergebnissen abgleichen; keine alten Standdateien als Beweis für neuere lokale Änderungen verwenden. Die letzte freigegebene gemeinsame Regel- und Formatversion bei projektübergreifenden Aktualisierungen bewusst synchronisieren, nicht ungefragt ältere oder lokal abweichende Dateien überschreiben.

Ziel für GitDesk: vollständiger aktueller Quellstand, diese drei Referenzdateien, Quellcommit/Exportmodus, dokumentierte Patchnummer und Abnahmen, SHA-256-Manifest sowie nachvollziehbare Auslassungen. Bestehende Export- und Sicherheitsfunktionen zuerst prüfen, neue Felder nur kompatibel und nachgewiesen einführen. Keine automatische Übertragung an externe KI-Dienste durch den Export.
