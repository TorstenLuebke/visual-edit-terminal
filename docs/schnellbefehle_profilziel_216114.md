# Schnellbefehle mit Profilziel und Ausgabebereinigung (2.16.114)

Im Schnellbefehl-Bearbeitungsdialog unter **Ziel** den aktuellen Tab, einen neuen Tab oder ein gespeichertes Profil auswählen. Die Zuordnung erfolgt nach dem ursprünglichen Profilnamen und nicht nach dem sichtbaren Tabtitel. Bei mehreren passenden Tabs hat der aktuelle passende Tab Vorrang, sonst der erste bekannte passende Tab (auch in einem abgekoppelten Fenster). Ein lediglich gleich benannter Tab ohne Profilherkunft wird nicht verwendet. Nach Löschen/Umbenennen des Profils das Ziel neu auswählen.

Bei fehlendem Profil-Tab wird das gespeicherte Profil geöffnet. Ohne eigene Startaktion wartet ShellDeck kurz auf die freie Shell und übergibt den Schnellbefehl. Mit eigener Startaktion oder Ollama-Client öffnet ShellDeck nur das Profil; bei freier Shell muss der Schnellbefehl erneut bewusst angeklickt werden. Bei belegtem Ziel, unbekanntem Zustand oder nicht leerer Eingabe keine ungeprüfte Übertragung und keine Ersatzausführung in anderen Tabs. Projektgebundene Gruppen unterliegen weiterhin der bestehenden Ordnerprüfung und können nicht automatisch einen neuen Tab erzeugen.

**Ausgabe vor Ausführung bereinigen (clear/cls)** ist pro Befehl freiwillig und zunächst aus. Die native Shell-Anweisung (`clear` unter Bash/Zsh, `cls` unter CMD/PowerShell) wird dem eigentlichen Befehl vorangestellt und durch denselben geprüften Ausführungspfad geschickt. Sie ist unabhängig von der vorhandenen Vorbefehl-Option. Sie löscht keine Dateien oder Shell-Historie; Behandlung des Scrollbacks hängt vom Backend ab. Lokale Profilziele und die neue Bereinigungsoption werden beim Gruppenexport nicht übertragen, importierte Befehle erfordern weiterhin Bestätigung.

## Praktische Abnahme

1. Profil ohne Startbefehl für VisualEdit erstellen oder wählen; als Schnellbefehl zunächst `pwd` bzw. `echo Profiltest` speichern. Zielprofil auswählen, aus einem anderen Tab auslösen: vorhandener Profil-Tab wird aktiviert und erhält den Befehl.
2. Profil-Tab umbenennen und erneut auslösen; anschließend schließen und erneut auslösen: neues Profil mit dessen Verzeichnis/Shell, dann genau eine Übertragung. Ein nur gleich benannter fremder Tab wird nicht benutzt.
3. Bei laufendem `sleep 30` im Zieltab auslösen; kein neuer Tab, keine Befehlsübertragung oder Bereinigung. Nach Abschluss erneut bewusst auslösen. Bei einem Profil mit eigener Startaktion erfolgt die Übertragung erst nach erneutem Klick bei freier Shell.
4. Bereinigung an/aus testen, Vorbefehl separat prüfen; Einstellungen nach Neustart kontrollieren. CMD und PowerShell sowie klassischer Modus auf den jeweiligen Zielplattformen gesondert prüfen.
5. Fehlendes Profil, Projektbindung, Bestätigung abbrechen, vorbereitete Eingabe und schnelles mehrfaches Auslösen prüfen; kein Ausweichziel und keine ungewollte Ausführung.
