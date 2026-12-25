# Tastenkürzel und Mausbedienung – 2.16.107

## Benutzung und Abnahme

- Unter **Einstellungen → Tastenkürzel…** stehen sieben Fensteraktionen zur
  individuellen Auswahl: Neuer Tab, Tab schließen, Tab umbenennen,
  Befehlsverlauf durchsuchen, Befehlseditor, vorheriger und nächster Tab.
- Die bisher vorhandenen vier Standardbelegungen dieser Aktionen bleiben
  erhalten. Die drei neu belegbaren Aktionen sind zunächst ohne Kürzel.
  Wählbare neue Belegungen: Ctrl+PgUp, Ctrl+PgDown, Ctrl+Shift+F1 bis F12.
  Der Gedankenstrich deaktiviert eine Belegung; Menüaktionen bleiben bedienbar.
- Unter Ansicht stehen die beiden Tab-Wechselaktionen unabhängig von einer
  Tastenzuweisung zur Verfügung. Sie navigieren zyklisch im aktiven Bereich des
  Hauptfensters; für abgedockte Fenster gibt es noch keine neuen Kürzel.
- Bei OK wird die gesamte Auswahl auf Konflikte mit Fensteraktionen,
  QShortcuts, gespeicherten Schnellbefehlen und bekannten Systembelegungen
  geprüft. Es gibt keine globale Registrierung. Unbekannte Desktopkürzel sind
  weiterhin möglich. Bei Fehler bleibt der Dialog geöffnet; bei einem
  Schreibfehler wird die vorherige Auswahl wiederhergestellt.
- Standardbelegung wiederherstellen und OK speichert die Standardwerte;
  Abbrechen verwirft Änderungen. Das Profil speichert die Belegung in
  settings.json (window_shortcuts). Fehlerhafte gespeicherte Zuordnungen
  fallen auf die Standardbelegung zurück. Bestehende Schnellbefehle bleiben
  gespeichert; kollidierende Registrierungen werden nicht aktiviert.
- F1, F8, Ctrl+C und die weiteren festen bisherigen Kürzel bleiben unverändert.
  Bei erkannten Passwort-/Interaktionsprompts, Client-Modus sowie VT-
  Alternativbildschirm bzw. aktiver Anwendungsmaussteuerung werden die
  verwalteten Kürzel nicht vom Fenster abgefangen. Dies ist keine Garantie für
  alle unentdeckten Vordergrundprogramme oder für bereits vorhandene feste
  Tastenkürzel. In anderen Shells und auf anderen Plattformen separat prüfen.
- Vorhandene Wortmarkierung per Doppelklick, Zeilenmarkierung per Dreifachklick
  und automatisches Scrollen beim Markieren bleiben erhalten. Bei Fokusverlust,
  Verlust des Mausgriffs oder Ausblenden endet die lokale Ziehauswahl und der
  Scrolltimer stoppt; vorhandene markierte Zeichen bleiben kopierbar.
- Die Oberfläche und die Hilfe zu Einstellungen und Tastenkürzeln wurden in
  allen 22 Sprachen ergänzt. Keine neue Laufzeitabhängigkeit.

## Praktische Prüfung

**Wichtig:** Die drei neuen Aktionen haben absichtlich keine voreingestellte
Tastenbelegung. Erst unter Einstellungen → Tastenkürzel zuweisen und mit OK
bestätigen. Empfohlener Abnahmesatz: Vorheriger Tab = Ctrl+PgUp, Nächster Tab
= Ctrl+PgDown, Befehlseditor = Ctrl+Shift+F10. Danach das Terminal fokussieren.
Solange die Kürzel unbelegt sind, gehen sie regulär an die Shell; Bash kann
Teile der xterm-Sequenzen als Text anzeigen. Eine unbelegte Kombination ist
kein Nachweis eines Fehlers der Fensteraktion. Bei bereits gespeicherter
Zuordnung und dennoch sichtbaren Sequenzresten ist die Tastaturweiterleitung
zu untersuchen. Nicht abgeschickte Testeingaben mit Ctrl+C verwerfen.


1. Unter Einstellungen → Tastenkürzel die vorherige/nächste Registerkarte
   beispielsweise Ctrl+PgUp/PgDown zuweisen; mit OK bestätigen. Falls Qt oder
   der Desktop diese Kombination abfängt, Ctrl+Shift+F9/F10 versuchen.
2. In einem Hauptfensterbereich zwischen drei Tabs wechseln, auch vom letzten
   zum ersten und zurück. Keine Befehle sollen dadurch ausgeführt werden.
3. Dieselbe Belegung zwei Aktionen zuweisen: OK muss ablehnen. Bei bestehendem
   Schnellbefehl mit derselben Kombination muss ebenfalls abgelehnt werden.
4. Einzelnes Kürzel deaktivieren, gespeicherte Einstellung nach Neustart
   prüfen, Standardbelegung wiederherstellen und Abbrechen prüfen.
5. In einem VT-Vollbildprogramm (z. B. nano) und in einem erkannten
   Eingabeprompt darf ein verwaltetes Kürzel nicht die Fensteraktion auslösen.
   F1/F8 und die übrigen festen Kürzel sind nicht Bestandteil dieser Änderung.
6. Ausgabe mit `seq 1 200` erzeugen, Wort doppelt und Zeile dreifach anklicken,
   über den oberen Fensterrand ziehen, Maus loslassen und Tab wechseln. Die
   Auswahl darf nicht ungewollt weiterscrollen; kopierten Inhalt prüfen.
7. Hilfe und Einstellungen in z. B. Deutsch und Persisch prüfen.

## Nachweis und offene Punkte

Ausgangsexport: 458/458 SHA-256-Prüfsummen, 2.16.106, HEAD
`f501fbc8fe692cfd2e13bd39d97f295fc33a1461`. Patch 070 enthalten.
Gesamtlauf vor abschließender Versionsanhebung: 51 Manifestdateien,
957 Tests und 11 Untertests bestanden, 0 fehlgeschlagen, 150 übersprungen,
33,00 s. Python 3.13; Python-3.12-Grammatikprüfung für 376 Python-Dateien.
PySide6/pyte fehlen hier, daher insbesondere keine echte grafische Abnahme
oder neue Messung von CPU/RAM. Die 37 Warnungen betrafen Python-3.13-forkpty.
Der erste Gesamtversuch wurde durch das Werkzeug-Zeitlimit beendet; der
wiederholte Lauf wurde vollständig abgeschlossen.

## Serie 077–078: produktiver Terminal-Ereignisweg

Patch 076 lokal: 1113 bestandene Tests, 0 Fehlschläge/Testfehler/Übersprünge,
30,69 s. Im anschließenden Anwenderbild sind weiterhin Sequenzreste sichtbar;
die aktuelle Zuordnung ist aus dem Bild nicht ersichtlich.

- In Einstellungen → Tastenkürzel müssen die drei gewünschten Kürzel
  zugewiesen sein. Nach OK im Menü Ansicht neben den Aktionen kontrollieren.
  Ein Gedankenstrich bedeutet weiterhin unbelegt. Die Standardwerte werden
  nicht geändert.
- Der Terminal-Ereignisfilter beansprucht ShortcutOverride für tatsächlich
  belegte, sichtbare und aktivierte Aktionen im Hauptfenster. KeyPress löst
  die Aktion genau einmal aus; dadurch wird die Tastensequenz nicht an den
  PTY gesendet. Erkannte Passwort-/Interaktionszustände, Client-Modus,
  alternativer Bildschirm und Anwendungsmausmodus behalten Vorrang.
- Nach vollständigem Neustart den Test mit fokussiertem VT-Terminal wiederholen.
  Falls das Verhalten trotz sichtbarer Belegung abweicht, Zuordnungsdialog
  und Ansicht-Menü dokumentieren. Unbelegte Kürzel dürfen weiterhin an Bash
  gehen. Bereits vorhandene Sequenzreste mit Strg+C verwerfen.
- 24 zusätzliche grafische Testfälle nutzen den produktiven Tab-Ereignisfilter
  mit VT-Grid, ohne echte Shell. Gezielte Prüfung hier: 294 bestanden,
  31 übersprungen. Neue Qt-Fälle mangels PySide6/pyte nicht ausgeführt.
  Keine vollständige native Abnahme oder Fehlerursache behauptet.


## Patch 079: gespeicherte Zuordnung diagnostizieren

Lokaler Lauf 077–078: 1137 bestanden, 0 Fehler/Übersprünge, 34,62 s.
Die praktische Zuordnung bleibt unbestätigt. Keine weitere Veränderung der
Tastaturweiterleitung auf Verdacht.

Unter Einstellungen → Tastenkürzel kontrollieren, dass Vorheriger Tab,
Nächster Tab und Befehlseditor tatsächlich belegt sind. Mit OK bestätigen
und im Menü Ansicht die sichtbaren Belegungen kontrollieren. Optional vom
Projektstamm aus ausführen (liest nur die gespeicherten Fensterkürzel):

```bash
.venv/bin/python tools/diagnose_window_shortcuts_216108.py
```

`matches` bedeutet die erwartete gespeicherte Testbelegung, `unassigned`
unbelegt, `different` eine andere zulässige Belegung. `settings_status`
kennzeichnet fehlende, nicht lesbare oder ungültige Zuordnungen. Die Ausgabe
enthält nur zulässige Fensterkürzel und technische Statuswerte, keine weiteren
Einstellungen oder Terminalinhalte. Sie ist kein Nachweis der live wirksamen
Qt-Zuordnung; insbesondere die Laufzeit-Konfliktprüfung ist nicht enthalten.
Bei `matches` und weiterhin sichtbaren Sequenzresten das Einstellungen- und
Ansicht-Menü dokumentieren, um einen Rückfall oder Eingabeschutz zu prüfen.


## Patch 080: bestätigte Tastaturabnahme (25.12.2026)

Patch 079 wurde lokal erfolgreich installiert; SHA-256-Integrität bestanden.
52 Manifestdateien, 1147 bestandene Tests, 0 Fehlschläge, 0 Testfehler,
0 übersprungen, 34,13 Sekunden. Der Anwender zeigte im Zuordnungsdialog die
zunächst unbelegten Aktionen Befehlseditor, Vorheriger Tab und Nächster Tab.
Nach individueller Zuweisung funktionieren die Kürzel laut Anwender auch
nach Neustart. Das bisherige Weiterreichen unbelegter Kürzel ist erwartetes
Verhalten; die Standardbelegung bleibt unverändert. Das Diagnosewerkzeug
bleibt für spätere Fälle verfügbar, seine Ausgabe war für diese Abnahme
nicht erforderlich.

Der bestätigte Ubuntu-/Bash-Hauptfensterumfang kann abgeschlossen und
committet werden. Noch nicht ausdrücklich manuell bestätigte Sonderfälle
(Konfliktdialoge, Deaktivierung/Standardwiederherstellung, interaktive
Eingabeschutzfälle, Mausmarkierung/Scrollen bei Fokusverlust), abgedockte
Fenster und weitere Plattformen bleiben als Restprüfungen für Ziel 6 offen.
Die automatisierte Regression ersetzt diese Prüfungen nicht. Keine
Änderung an Code, integrierter Hilfe oder Version durch Patch 080.
