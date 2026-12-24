# ShellDeck 2.16.83 – RTL-Phrasen und offene Abnahme

## Ausgangslage
Stand 2.16.82 (004–006) laut Anwenderbericht installiert und gestartet.
627 Manifesttests bestanden, einer fehlgeschlagen, 0 Testfehler, 0 übersprungen,
16,82 Sekunden. Der Testname und die Fehlerdetails sind noch nicht bekannt.
Nicht durch Änderungen an bestehenden Tests umgehen. Das unveränderte
26-Dateien-Manifest wird erweitert um die neuen RTL-Regressionen.

Screenshots: Deutsch, CJK und kombinierende Zeichen lesbar; Arabisch/Persisch
mit verbesserter Wortformung, aber noch falscher Wortreihenfolge. Die sichtbare
Meldung zur uneindeutigen Bash-Eingabe beweist keinen Fehler des CJK-Cursorpfads,
weil der Screenshot eine bereits ausgeführte Befehlszeile zeigt.

## Änderung
Der bisherige Renderer formte einzelne Wörter. Die neue Span-Erkennung fügt
aufeinanderfolgende arabische/persische Wörter bei identischen Zellattributen
und genau einem normalen Leerzeichen zu einem logischen Qt-Zeichenlauf zusammen.
Zwei Leerzeichen, explizite Stilwechsel, Satzzeichen, Zahlen, andere Schrift-
systeme und Zeilenenden bleiben Grenzen. Die logischen Zellinhalte werden nicht
umgeordnet. Kopierinhalt, Shell-Eingabe, Mausprotokolle und Cursor-Prüfungen
bleiben unverändert. Visuelle Auswahl in RTL-Läufen bleibt eingeschränkt;
vollständiges bidirektionales Layout ist nicht Gegenstand dieser Korrektur.
Keine zusätzliche Abhängigkeit. Hilfe in allen 22 Sprachen ergänzt.

## Praktische Abnahme
- Terminal neu starten und `printf '%s\n' 'مرحبا بالعالم' 'سلام دنیا'` ausführen.
  Die erste logische Wortgruppe muss rechts von der zweiten stehen. Bei
  gemischter Ausgabe bleiben lateinische und CJK-Teile an ihren Zellen.
- Ohne Enter `echo ÄÖÜ日本語ABCDEF` eingeben, Strg+Linksklick an einer eindeutigen
  lateinischen Zeichengrenze (z. B. vor A), ein X einfügen, danach Strg+C.
  Keine Cursorbewegung in bereits ausgegebenem Text erzwingen.
- Manifest ausführen. Falls der frühere Fehler wieder auftritt, den vollständigen
  JSON-Prüfbericht bereitstellen; nicht allein anhand der Testanzahl korrigieren.
- Noch offene Zoomoptionen, Reflow, Auswahl, RTL-Cursor und Plattformabnahmen
  bleiben im Projektstand offen.

## Entwicklungsprüfung
27 Manifestdateien: 576 bestanden, 69 übersprungen, 11 Subtests bestanden,
keine Fehlschläge (18,36 s). Python 3.13.5; Qt und pyte fehlen.
Keine Aussage über den noch nicht identifizierten lokalen Testfehler.
