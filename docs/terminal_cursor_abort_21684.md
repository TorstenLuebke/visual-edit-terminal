# ShellDeck 2.16.84 – Cursorquittung und Eingabeabbruch

Ausgang: 2.16.83 installiert, 644 Manifesttests bestanden, einer fehlgeschlagen,
keine Testfehler oder übersprungenen Tests, 16,83 s (Anwender-Screenshot).
Der Fehlername ist nicht bekannt. Die Sichtprüfung zeigt ^C und einen neuen
Bash-Prompt, aber die abgebrochene Eingabe bleibt als alte Terminalausgabe
sichtbar. Das ist bei Bash normal; nicht durch Löschen des Scrollbacks ändern.

## Änderung

Klick auf die aktuelle Cursorposition ist ein gültiger Kandidat, kein
unbekannter Eingabepunkt. Auch dieser Kandidat muss die vollständige bestehende
Readline-Prüfung durchlaufen. Die positiven Quittungen beseitigen nur die
noch sichtbare eigene Warnung, nicht andere Statusmeldungen. Unbekannte,
mehrdeutige, geschützte Eingaben bleiben gesperrt. Keine Änderung der
Tastenbytes, des Shell-Prompts, der Shell-Befehle oder der historischen Ausgabe.

Die neue echte Bash-/PTY-Regression prüft den unveränderten Punkt, die
Unicode-Cursorbewegung, Einfügen, Strg+C, einen neuen Prompt und dass eine
vorbereitete Variablenzuweisung nach dem Abbruch nicht ausgeführt wurde.
Die bestehende Tastenencoder-Testdatei wurde dem Manifest hinzugefügt;
alle 27 bisherigen Dateien bleiben enthalten. Die Qt-Statusregression
prüft positive und negative Quittungen sowie den Schutz anderer Meldungen.
Die 22-sprachige Hilfe erläutert den Abbruch. Zwei betroffene i18n-
Quellfingerabdrücke wurden nach Sichtprüfung aktualisiert; keine Tests
entfernt oder abgeschwächt.

## Abnahme

Im lokalen Bash-PTY `echo ÄÖÜ日本語ABCDEF` ohne Enter eingeben. Cursor vor A
positionieren, ein X einfügen, Strg+C drücken. Der neue Prompt muss frei
sein; die alte Zeile mit ^C darf sichtbar bleiben. Anschließend `echo OK`
ausführen. Das Manifest vollständig laufen lassen und bei Fehler den
kompletten JSON-Bericht übergeben. Vollständiges RTL-Layout und weitere
Shells bleiben offen.

Entwicklungsprüfung: 595 bestanden, 70 übersprungen, 11 Subtests bestanden,
0 fehlgeschlagen (23,21 s). Python 3.13.5; Qt und pyte fehlen. Die Qt-
Statusregression ist daher nicht lokal ausgeführt. Kein Nachweis, dass der
unbekannte Anwender-Testfehler behoben ist.
