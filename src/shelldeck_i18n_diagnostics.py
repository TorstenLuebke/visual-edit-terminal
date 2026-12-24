"""VT diagnostics, output export, undo and privacy warnings in 22 languages."""

DIAGNOSTIC_KEYS = ('diag.stop',
 'diag.ended',
 'diag.badge_tip',
 'diag.privacy_title',
 'diag.raw_consent',
 'diag.startup_title',
 'diag.save_error',
 'diag.startup_saved',
 'diag.startup_saved_body',
 'diag.raw_save',
 'diag.binary',
 'diag.raw_saved',
 'diag.raw_saved_body',
 'diag.snapshot_privacy',
 'diag.snapshot_consent',
 'diag.snapshot_save',
 'diag.snapshot_saved',
 'diag.snapshot_saved_body',
 'diag.restart_title',
 'diag.restart_consent',
 'diag.tab_missing',
 'diag.restart_error',
 'diag.startup_missing',
 'diag.startup_missing_body',
 'diag.png_error',
 'help.diag_update')

DIAGNOSTIC_ROWS = {'de': ('■ Stopp',
        '● REC beendet',
        'VT-Rohdatenaufzeichnung beenden und speichern (maximal 4 MiB).',
        'VT-Rohdaten – Datenschutz',
        'Es werden die unveränderten Terminal-Ausgabebytes inklusive möglicher vertraulicher Daten im Arbeitsspeicher '
        'aufgezeichnet (maximal 4 MiB). Vor dem Start von htop mit der Aufzeichnung beginnen. Die Aufzeichnung endet am Limit '
        'automatisch. Aufzeichnen?',
        'Startdiagnose',
        'Speichern fehlgeschlagen: {error}',
        'Startdiagnose gespeichert',
        'Die Startaufzeichnung wurde gespeichert unter:\n'
        '{path}\n'
        '\n'
        'Bitte die Dateien vor dem Weitergeben auf vertrauliche Inhalte prüfen.',
        'VT-Rohdaten speichern',
        'Binärdaten',
        'VT-Rohdaten gespeichert',
        'Rohbytes und Startmodell wurden gespeichert. Bitte vor dem Weitergeben auf vertrauliche Informationen prüfen. Ergänzend '
        'die VT-Diagnose (Modell und Ansicht) speichern.',
        'VT-Diagnose – vertrauliche Inhalte',
        'Die Diagnose speichert den sichtbaren Terminalinhalt als Text und Bildschirmfoto. Darin können Pfade, Prozessnamen, '
        'Eingaben oder Zugangsdaten stehen. Dateien vor dem Teilen bitte prüfen. Jetzt speichern?',
        'VT-Diagnose speichern',
        'VT-Diagnose gespeichert',
        'Gespeichert: {text} und {image}\nBitte beide Dateien vor dem Weitergeben auf vertrauliche Inhalte prüfen.',
        'ShellDeck mit Startaufzeichnung neu starten?',
        'ShellDeck wird vollständig neu gestartet. Laufende Programme, nicht gespeicherte Shell-Zustände und Terminal-Sitzungen '
        'werden beendet.\n'
        '\n'
        'Im ursprünglich ausgewählten VT-Terminal werden die PTY-Ausgaben ab dem Start aufgezeichnet (maximal 4 MiB). Die '
        'Aufzeichnung kann über die Stopp-Schaltfläche neben „● REC“ beendet und gespeichert werden. Die Daten können '
        'vertrauliche Inhalte enthalten.\n'
        '\n'
        'Jetzt neu starten?',
        'Aktueller Tab konnte nicht zugeordnet werden.',
        'Neustart fehlgeschlagen: {error}',
        'Startdiagnose nicht gestartet',
        'Die Aufzeichnung konnte im ursprünglich ausgewählten Tab nicht gestartet werden (z. B. weil dieser kein VT-Terminal '
        'mehr ist). In keinem anderen Tab wurde ersatzweise aufgezeichnet. Bitte im PTY-Modus erneut versuchen.',
        'PNG konnte nicht gespeichert werden',
        'Die VT-Diagnose und Startaufzeichnung verwenden die gewählte Sprache für Warnungen und Bedienhinweise. Die Aufzeichnung '
        'benötigt eine ausdrückliche Freigabe, ist auf 4 MiB begrenzt und kann vertrauliche Daten enthalten. Vor dem Teilen alle '
        'Dateien prüfen. Beim Ausgabeexport und beim Rückgängigmachen von mkdir sind Speicherhinweise und Löschbestätigungen '
        'übersetzt. Nicht leere Ordner erfordern weiterhin eine ausdrückliche Bestätigung.'),
 'en': ('■ Stop',
        '● REC ended',
        'Stop and save VT raw data recording (maximum 4 MiB).',
        'VT raw data – privacy',
        'Unmodified terminal output bytes, possibly including confidential data, will be recorded in memory (maximum 4 MiB). '
        'Start recording BEFORE launching htop. Recording stops automatically at the limit. Record?',
        'Startup diagnostics',
        'Saving failed: {error}',
        'Startup diagnostics saved',
        'Startup recording was saved to:\n{path}\n\nCheck the files for confidential contents before sharing.',
        'Save VT raw data',
        'Binary data',
        'VT raw data saved',
        'Raw bytes and the initial model were saved. Check for confidential information before sharing. Also save the VT '
        'diagnostics (model and view).',
        'VT diagnostics – confidential contents',
        'Diagnostics save the visible terminal contents as text and a screenshot. They may contain paths, process names, input '
        'or credentials. Check the files before sharing. Save now?',
        'Save VT diagnostics',
        'VT diagnostics saved',
        'Saved: {text} and {image}\nCheck both files for confidential contents before sharing.',
        'Restart ShellDeck with startup recording?',
        'ShellDeck will restart completely. Running programs, unsaved shell states and terminal sessions will end.\n'
        '\n'
        'In the originally selected VT terminal, PTY output is recorded from startup (maximum 4 MiB). Use the Stop button next '
        'to “● REC” to stop and save the recording. The data may contain confidential contents.\n'
        '\n'
        'Restart now?',
        'Could not identify the current tab.',
        'Restart failed: {error}',
        'Startup diagnostics not started',
        'Recording could not start in the originally selected tab (for example, because it is no longer a VT terminal). No other '
        'tab was recorded instead. Try again in PTY mode.',
        'Could not save PNG',
        'VT diagnostics and startup recording use the selected language for warnings and controls. Recording requires explicit '
        'consent, is limited to 4 MiB and may contain confidential data. Check all files before sharing. Output export and mkdir '
        'undo also use translated save messages and deletion confirmations. Non-empty folders still require explicit '
        'confirmation.'),
 'es': ('■ Detener',
        '● REC finalizada',
        'Detener y guardar la grabación de datos brutos VT (máximo 4 MiB).',
        'Datos brutos VT – privacidad',
        'Se grabarán en memoria los bytes de salida del terminal sin modificar, incluidos posibles datos confidenciales (máximo '
        '4 MiB). Inicie la grabación ANTES de iniciar htop. La grabación termina automáticamente al alcanzar el límite. ¿Grabar?',
        'Diagnóstico de inicio',
        'Error al guardar: {error}',
        'Diagnóstico de inicio guardado',
        'La grabación de inicio se guardó en:\n'
        '{path}\n'
        '\n'
        'Revise los archivos antes de compartirlos por si contienen información confidencial.',
        'Guardar datos brutos VT',
        'Datos binarios',
        'Datos brutos VT guardados',
        'Se guardaron los bytes brutos y el modelo inicial. Compruebe si hay información confidencial antes de compartirlos. '
        'Guarde también el diagnóstico VT (modelo y vista).',
        'Diagnóstico VT – contenido confidencial',
        'El diagnóstico guarda el contenido visible del terminal como texto y captura de pantalla. Puede contener rutas, nombres '
        'de procesos, entradas o credenciales. Revise los archivos antes de compartirlos. ¿Guardar ahora?',
        'Guardar diagnóstico VT',
        'Diagnóstico VT guardado',
        'Guardado: {text} y {image}\nRevise ambos archivos antes de compartirlos por si contienen información confidencial.',
        '¿Reiniciar ShellDeck con grabación de inicio?',
        'ShellDeck se reiniciará por completo. Se cerrarán los programas en ejecución, los estados de shell no guardados y las '
        'sesiones de terminal.\n'
        '\n'
        'En el terminal VT seleccionado originalmente se grabará la salida PTY desde el inicio (máximo 4 MiB). Use el botón '
        'Detener junto a «● REC» para finalizar y guardar la grabación. Los datos pueden contener información confidencial.\n'
        '\n'
        '¿Reiniciar ahora?',
        'No se pudo identificar la pestaña actual.',
        'Error al reiniciar: {error}',
        'No se inició el diagnóstico de inicio',
        'No se pudo iniciar la grabación en la pestaña seleccionada originalmente (por ejemplo, porque ya no es un terminal VT). '
        'No se grabó ninguna otra pestaña en su lugar. Inténtelo de nuevo en modo PTY.',
        'No se pudo guardar PNG',
        'El diagnóstico VT y la grabación de inicio usan el idioma seleccionado para avisos y controles. La grabación requiere '
        'consentimiento explícito, tiene un límite de 4 MiB y puede contener datos confidenciales. Revise todos los archivos '
        'antes de compartirlos. La exportación de salida y la acción de deshacer mkdir usan avisos de guardado y confirmaciones '
        'de eliminación traducidos. Las carpetas no vacías requieren confirmación explícita.'),
 'fr': ('■ Arrêter',
        '● REC terminée',
        'Arrêter et enregistrer les données brutes VT (4 MiB au maximum).',
        'Données brutes VT – confidentialité',
        'Les octets de sortie du terminal seront enregistrés en mémoire sans modification, y compris d’éventuelles données '
        'confidentielles (4 MiB au maximum). Démarrez l’enregistrement AVANT htop. Il s’arrête automatiquement à la limite. '
        'Enregistrer ?',
        'Diagnostic de démarrage',
        'Échec de l’enregistrement : {error}',
        'Diagnostic de démarrage enregistré',
        'L’enregistrement du démarrage a été sauvegardé dans :\n'
        '{path}\n'
        '\n'
        'Vérifiez les fichiers avant de les partager pour repérer les informations confidentielles.',
        'Enregistrer les données brutes VT',
        'Données binaires',
        'Données brutes VT enregistrées',
        'Les octets bruts et le modèle initial ont été enregistrés. Vérifiez les informations confidentielles avant le partage. '
        'Enregistrez aussi le diagnostic VT (modèle et vue).',
        'Diagnostic VT – contenu confidentiel',
        'Le diagnostic enregistre le contenu visible du terminal en texte et en capture d’écran. Il peut contenir des chemins, '
        'des noms de processus, des saisies ou des identifiants. Vérifiez les fichiers avant de les partager. Enregistrer '
        'maintenant ?',
        'Enregistrer le diagnostic VT',
        'Diagnostic VT enregistré',
        'Enregistrés : {text} et {image}\n'
        'Vérifiez les deux fichiers avant de les partager pour repérer les contenus confidentiels.',
        'Redémarrer ShellDeck avec enregistrement du démarrage ?',
        'ShellDeck redémarrera entièrement. Les programmes en cours, les états du shell non enregistrés et les sessions de '
        'terminal seront terminés.\n'
        '\n'
        'La sortie PTY du terminal VT sélectionné à l’origine sera enregistrée dès le démarrage (4 MiB au maximum). Utilisez le '
        'bouton Arrêter à côté de « ● REC » pour terminer et enregistrer. Les données peuvent être confidentielles.\n'
        '\n'
        'Redémarrer maintenant ?',
        'Impossible d’identifier l’onglet actuel.',
        'Échec du redémarrage : {error}',
        'Diagnostic de démarrage non lancé',
        'Impossible de lancer l’enregistrement dans l’onglet sélectionné à l’origine (par exemple, s’il ne s’agit plus d’un '
        'terminal VT). Aucun autre onglet n’a été enregistré à sa place. Réessayez en mode PTY.',
        'Impossible d’enregistrer le PNG',
        'Le diagnostic VT et l’enregistrement du démarrage utilisent la langue choisie pour les avertissements et les commandes. '
        'L’enregistrement exige un consentement explicite, est limité à 4 MiB et peut contenir des données confidentielles. '
        'Vérifiez tous les fichiers avant le partage. L’export de sortie et l’annulation de mkdir utilisent des messages '
        'd’enregistrement et des confirmations de suppression traduits. Les dossiers non vides exigent toujours une confirmation '
        'explicite.'),
 'it': ('■ Interrompi',
        '● REC terminata',
        'Interrompi e salva la registrazione dei dati grezzi VT (massimo 4 MiB).',
        'Dati grezzi VT – riservatezza',
        'I byte di output del terminale non modificati, compresi eventuali dati riservati, saranno registrati in memoria '
        '(massimo 4 MiB). Avviare la registrazione PRIMA di htop. La registrazione si interrompe automaticamente al limite. '
        'Registrare?',
        'Diagnostica di avvio',
        'Salvataggio non riuscito: {error}',
        'Diagnostica di avvio salvata',
        'La registrazione di avvio è stata salvata in:\n'
        '{path}\n'
        '\n'
        'Controllare i file per eventuali contenuti riservati prima di condividerli.',
        'Salva dati grezzi VT',
        'Dati binari',
        'Dati grezzi VT salvati',
        'I byte grezzi e il modello iniziale sono stati salvati. Verificare che non contengano informazioni riservate prima '
        'della condivisione. Salvare anche la diagnostica VT (modello e vista).',
        'Diagnostica VT – contenuto riservato',
        'La diagnostica salva il contenuto visibile del terminale come testo e schermata. Può contenere percorsi, nomi di '
        'processi, input o credenziali. Controllare i file prima di condividerli. Salvare ora?',
        'Salva diagnostica VT',
        'Diagnostica VT salvata',
        'Salvati: {text} e {image}\nVerificare entrambi i file prima della condivisione per eventuali contenuti riservati.',
        'Riavviare ShellDeck con registrazione dell’avvio?',
        'ShellDeck verrà riavviato completamente. I programmi in esecuzione, gli stati della shell non salvati e le sessioni del '
        'terminale termineranno.\n'
        '\n'
        'Nel terminale VT selezionato inizialmente sarà registrato l’output PTY dall’avvio (massimo 4 MiB). Usare il pulsante '
        'Interrompi accanto a «● REC» per terminare e salvare. I dati possono contenere informazioni riservate.\n'
        '\n'
        'Riavviare ora?',
        'Impossibile identificare la scheda corrente.',
        'Riavvio non riuscito: {error}',
        'Diagnostica di avvio non avviata',
        'Impossibile iniziare la registrazione nella scheda selezionata inizialmente (ad esempio perché non è più un terminale '
        'VT). Nessun’altra scheda è stata registrata al suo posto. Riprovare in modalità PTY.',
        'Impossibile salvare il PNG',
        'La diagnostica VT e la registrazione dell’avvio usano la lingua selezionata per avvisi e comandi. La registrazione '
        'richiede consenso esplicito, è limitata a 4 MiB e può contenere dati riservati. Controllare tutti i file prima della '
        'condivisione. L’esportazione dell’output e l’annullamento di mkdir usano messaggi di salvataggio e conferme di '
        'eliminazione tradotti. Le cartelle non vuote richiedono conferma esplicita.'),
 'br': ('■ Parar',
        '● REC encerrada',
        'Parar e salvar a gravação de dados brutos VT (máximo de 4 MiB).',
        'Dados brutos VT – privacidade',
        'Os bytes de saída do terminal sem alterações, incluindo possíveis dados confidenciais, serão gravados na memória '
        '(máximo de 4 MiB). Inicie a gravação ANTES de iniciar o htop. A gravação termina automaticamente no limite. Gravar?',
        'Diagnóstico de inicialização',
        'Falha ao salvar: {error}',
        'Diagnóstico de inicialização salvo',
        'A gravação de inicialização foi salva em:\n'
        '{path}\n'
        '\n'
        'Verifique se os arquivos contêm informações confidenciais antes de compartilhá-los.',
        'Salvar dados brutos VT',
        'Dados binários',
        'Dados brutos VT salvos',
        'Os bytes brutos e o modelo inicial foram salvos. Verifique se há informações confidenciais antes de compartilhar. Salve '
        'também o diagnóstico VT (modelo e visualização).',
        'Diagnóstico VT – conteúdo confidencial',
        'O diagnóstico salva o conteúdo visível do terminal como texto e captura de tela. Pode conter caminhos, nomes de '
        'processos, entradas ou credenciais. Verifique os arquivos antes de compartilhar. Salvar agora?',
        'Salvar diagnóstico VT',
        'Diagnóstico VT salvo',
        'Salvos: {text} e {image}\nVerifique os dois arquivos quanto a conteúdo confidencial antes de compartilhar.',
        'Reiniciar o ShellDeck com gravação de inicialização?',
        'O ShellDeck será completamente reiniciado. Programas em execução, estados não salvos do shell e sessões de terminal '
        'serão encerrados.\n'
        '\n'
        'No terminal VT selecionado originalmente, a saída PTY será gravada desde a inicialização (máximo de 4 MiB). Use o botão '
        'Parar ao lado de “● REC” para encerrar e salvar a gravação. Os dados podem conter informações confidenciais.\n'
        '\n'
        'Reiniciar agora?',
        'Não foi possível identificar a aba atual.',
        'Falha ao reiniciar: {error}',
        'Diagnóstico de inicialização não iniciado',
        'Não foi possível iniciar a gravação na aba selecionada originalmente (por exemplo, porque não é mais um terminal VT). '
        'Nenhuma outra aba foi gravada no lugar dela. Tente novamente no modo PTY.',
        'Não foi possível salvar o PNG',
        'O diagnóstico VT e a gravação de inicialização usam o idioma selecionado nos avisos e controles. A gravação exige '
        'consentimento explícito, é limitada a 4 MiB e pode conter dados confidenciais. Verifique todos os arquivos antes de '
        'compartilhar. A exportação da saída e a ação de desfazer mkdir usam mensagens de salvamento e confirmações de exclusão '
        'traduzidas. Pastas não vazias exigem confirmação explícita.'),
 'nl': ('■ Stoppen',
        '● REC beëindigd',
        'VT-opname van ruwe gegevens stoppen en opslaan (maximaal 4 MiB).',
        'Ruwe VT-gegevens – privacy',
        'Ongewijzigde terminaluitvoerbytes, mogelijk met vertrouwelijke gegevens, worden in het geheugen opgenomen (maximaal 4 '
        'MiB). Start de opname VOOR het starten van htop. De opname stopt automatisch bij de limiet. Opnemen?',
        'Opstartdiagnose',
        'Opslaan mislukt: {error}',
        'Opstartdiagnose opgeslagen',
        'De opstartopname is opgeslagen in:\n{path}\n\nControleer de bestanden op vertrouwelijke inhoud voordat u ze deelt.',
        'Ruwe VT-gegevens opslaan',
        'Binaire gegevens',
        'Ruwe VT-gegevens opgeslagen',
        'Ruwe bytes en het startmodel zijn opgeslagen. Controleer op vertrouwelijke informatie vóór het delen. Sla ook de '
        'VT-diagnose (model en weergave) op.',
        'VT-diagnose – vertrouwelijke inhoud',
        'De diagnose bewaart de zichtbare terminalinhoud als tekst en schermafbeelding. Deze kunnen paden, procesnamen, invoer '
        'of inloggegevens bevatten. Controleer de bestanden vóór het delen. Nu opslaan?',
        'VT-diagnose opslaan',
        'VT-diagnose opgeslagen',
        'Opgeslagen: {text} en {image}\nControleer beide bestanden op vertrouwelijke inhoud vóór het delen.',
        'ShellDeck opnieuw starten met opstartopname?',
        'ShellDeck wordt volledig opnieuw gestart. Actieve programma’s, niet-opgeslagen shellstatus en terminalsessies worden '
        'beëindigd.\n'
        '\n'
        'In de oorspronkelijk gekozen VT-terminal wordt PTY-uitvoer vanaf het begin opgenomen (maximaal 4 MiB). Gebruik de '
        'stopknop naast ‘● REC’ om te stoppen en op te slaan. De gegevens kunnen vertrouwelijk zijn.\n'
        '\n'
        'Nu opnieuw starten?',
        'Het huidige tabblad kon niet worden geïdentificeerd.',
        'Opnieuw starten mislukt: {error}',
        'Opstartdiagnose niet gestart',
        'De opname kon niet in het oorspronkelijk gekozen tabblad worden gestart (bijvoorbeeld omdat dit geen VT-terminal meer '
        'is). Geen ander tabblad is in plaats daarvan opgenomen. Probeer opnieuw in PTY-modus.',
        'PNG kon niet worden opgeslagen',
        'VT-diagnose en opstartopname gebruiken de gekozen taal voor waarschuwingen en bediening. Opname vereist uitdrukkelijke '
        'toestemming, is beperkt tot 4 MiB en kan vertrouwelijke gegevens bevatten. Controleer alle bestanden vóór het delen. '
        'Uitvoerexport en mkdir ongedaan maken gebruiken vertaalde opslagmeldingen en verwijderbevestigingen. Niet-lege mappen '
        'vereisen uitdrukkelijke bevestiging.'),
 'sv': ('■ Stoppa',
        '● REC avslutad',
        'Stoppa och spara VT-inspelningen av rådata (högst 4 MiB).',
        'VT-rådata – integritet',
        'Oförändrade utmatningsbyte från terminalen, eventuellt med konfidentiella uppgifter, spelas in i minnet (högst 4 MiB). '
        'Starta inspelningen INNAN htop startas. Inspelningen avslutas automatiskt vid gränsen. Spela in?',
        'Startdiagnostik',
        'Kunde inte spara: {error}',
        'Startdiagnostik sparad',
        'Startinspelningen sparades i:\n{path}\n\nKontrollera filerna för konfidentiellt innehåll innan de delas.',
        'Spara VT-rådata',
        'Binärdata',
        'VT-rådata sparade',
        'Råbyte och startmodellen sparades. Kontrollera om de innehåller konfidentiell information före delning. Spara även '
        'VT-diagnostiken (modell och vy).',
        'VT-diagnostik – konfidentiellt innehåll',
        'Diagnostiken sparar det synliga terminalinnehållet som text och skärmbild. Det kan innehålla sökvägar, processnamn, '
        'inmatningar eller inloggningsuppgifter. Kontrollera filerna före delning. Spara nu?',
        'Spara VT-diagnostik',
        'VT-diagnostik sparad',
        'Sparat: {text} och {image}\nKontrollera båda filerna för konfidentiellt innehåll före delning.',
        'Starta om ShellDeck med startinspelning?',
        'ShellDeck startas om helt. Program som körs, osparade skaltillstånd och terminalsessioner avslutas.\n'
        '\n'
        'I den ursprungligen valda VT-terminalen spelas PTY-utmatningen in från start (högst 4 MiB). Använd stoppknappen bredvid '
        '”● REC” för att avsluta och spara inspelningen. Uppgifterna kan vara konfidentiella.\n'
        '\n'
        'Starta om nu?',
        'Kunde inte identifiera den aktuella fliken.',
        'Omstart misslyckades: {error}',
        'Startdiagnostiken startades inte',
        'Inspelningen kunde inte starta i den ursprungligen valda fliken (till exempel om den inte längre är en VT-terminal). '
        'Ingen annan flik spelades in i stället. Försök igen i PTY-läge.',
        'Kunde inte spara PNG',
        'VT-diagnostik och startinspelning använder valt språk för varningar och kontroller. Inspelning kräver uttryckligt '
        'samtycke, är begränsad till 4 MiB och kan innehålla konfidentiella uppgifter. Kontrollera alla filer före delning. '
        'Export av utmatning och ångring av mkdir använder översatta sparmeddelanden och borttagningsbekräftelser. Mappar som '
        'inte är tomma kräver uttrycklig bekräftelse.'),
 'pl': ('■ Zatrzymaj',
        '● REC zakończono',
        'Zatrzymaj i zapisz nagranie surowych danych VT (maks. 4 MiB).',
        'Surowe dane VT – prywatność',
        'Niezmienione bajty wyjścia terminala, także potencjalne dane poufne, będą zapisywane w pamięci (maks. 4 MiB). '
        'Rozpocznij nagrywanie PRZED uruchomieniem htop. Nagrywanie zatrzyma się automatycznie po osiągnięciu limitu. Nagrywać?',
        'Diagnostyka startowa',
        'Zapis nie powiódł się: {error}',
        'Zapisano diagnostykę startową',
        'Nagranie startowe zapisano w:\n{path}\n\nPrzed udostępnieniem sprawdź pliki pod kątem poufnych treści.',
        'Zapisz surowe dane VT',
        'Dane binarne',
        'Zapisano surowe dane VT',
        'Zapisano surowe bajty i model początkowy. Przed udostępnieniem sprawdź, czy nie zawierają poufnych informacji. Zapisz '
        'również diagnostykę VT (model i widok).',
        'Diagnostyka VT – poufne treści',
        'Diagnostyka zapisuje widoczną zawartość terminala jako tekst i zrzut ekranu. Mogą zawierać ścieżki, nazwy procesów, '
        'dane wejściowe lub dane logowania. Sprawdź pliki przed udostępnieniem. Zapisać teraz?',
        'Zapisz diagnostykę VT',
        'Zapisano diagnostykę VT',
        'Zapisano: {text} i {image}\nPrzed udostępnieniem sprawdź oba pliki pod kątem poufnych treści.',
        'Uruchomić ponownie ShellDeck z nagrywaniem startu?',
        'ShellDeck zostanie całkowicie uruchomiony ponownie. Działające programy, niezapisane stany powłoki i sesje terminala '
        'zostaną zakończone.\n'
        '\n'
        'W pierwotnie wybranym terminalu VT wyjście PTY będzie nagrywane od startu (maks. 4 MiB). Użyj przycisku zatrzymania '
        'obok „● REC”, aby zakończyć i zapisać nagranie. Dane mogą zawierać poufne treści.\n'
        '\n'
        'Uruchomić ponownie teraz?',
        'Nie udało się rozpoznać bieżącej karty.',
        'Ponowne uruchomienie nie powiodło się: {error}',
        'Nie rozpoczęto diagnostyki startowej',
        'Nie udało się rozpocząć nagrywania w pierwotnie wybranej karcie (np. ponieważ nie jest już terminalem VT). Nie '
        'nagrywano zastępczo żadnej innej karty. Spróbuj ponownie w trybie PTY.',
        'Nie udało się zapisać PNG',
        'Diagnostyka VT i nagrywanie startu używają wybranego języka ostrzeżeń i elementów sterowania. Nagrywanie wymaga '
        'wyraźnej zgody, jest ograniczone do 4 MiB i może zawierać dane poufne. Sprawdź wszystkie pliki przed udostępnieniem. '
        'Eksport wyjścia i cofanie mkdir używają przetłumaczonych komunikatów zapisu i potwierdzeń usuwania. Niepuste foldery '
        'wymagają wyraźnego potwierdzenia.'),
 'cs': ('■ Zastavit',
        '● REC ukončeno',
        'Zastavit a uložit záznam surových dat VT (nejvýše 4 MiB).',
        'Surová data VT – soukromí',
        'Nezměněné bajty výstupu terminálu včetně možných důvěrných dat budou zaznamenány do paměti (nejvýše 4 MiB). Spusťte '
        'záznam PŘED spuštěním htop. Při dosažení limitu se automaticky zastaví. Zaznamenávat?',
        'Diagnostika spuštění',
        'Uložení selhalo: {error}',
        'Diagnostika spuštění uložena',
        'Záznam spuštění byl uložen do:\n{path}\n\nPřed sdílením zkontrolujte důvěrný obsah souborů.',
        'Uložit surová data VT',
        'Binární data',
        'Surová data VT uložena',
        'Surové bajty a počáteční model byly uloženy. Před sdílením ověřte, zda neobsahují důvěrné informace. Uložte také '
        'diagnostiku VT (model a zobrazení).',
        'Diagnostika VT – důvěrný obsah',
        'Diagnostika ukládá viditelný obsah terminálu jako text a snímek obrazovky. Může obsahovat cesty, názvy procesů, vstupy '
        'nebo přihlašovací údaje. Před sdílením soubory zkontrolujte. Uložit nyní?',
        'Uložit diagnostiku VT',
        'Diagnostika VT uložena',
        'Uloženo: {text} a {image}\nPřed sdílením zkontrolujte důvěrný obsah obou souborů.',
        'Restartovat ShellDeck se záznamem spuštění?',
        'ShellDeck bude zcela restartován. Běžící programy, neuložené stavy shellu a relace terminálu budou ukončeny.\n'
        '\n'
        'V původně vybraném terminálu VT se bude zaznamenávat výstup PTY od spuštění (nejvýše 4 MiB). Záznam ukončíte a uložíte '
        'tlačítkem zastavení vedle „● REC“. Data mohou obsahovat důvěrné údaje.\n'
        '\n'
        'Restartovat nyní?',
        'Aktuální kartu nelze identifikovat.',
        'Restart selhal: {error}',
        'Diagnostika spuštění nebyla zahájena',
        'Záznam nelze spustit v původně vybrané kartě (např. protože již není terminálem VT). Žádná jiná karta nebyla '
        'zaznamenána místo ní. Zkuste to znovu v režimu PTY.',
        'PNG nelze uložit',
        'Diagnostika VT a záznam spuštění používají vybraný jazyk varování a ovládacích prvků. Záznam vyžaduje výslovný souhlas, '
        'je omezen na 4 MiB a může obsahovat důvěrná data. Před sdílením zkontrolujte všechny soubory. Export výstupu a vrácení '
        'mkdir používají přeložené zprávy o uložení a potvrzení odstranění. Neprázdné složky vyžadují výslovné potvrzení.'),
 'ru': ('■ Остановить',
        '● REC завершена',
        'Остановить и сохранить запись необработанных данных VT (не более 4 MiB).',
        'Необработанные данные VT — конфиденциальность',
        'Неизменённые байты вывода терминала, включая возможные конфиденциальные данные, записываются в память (не более 4 MiB). '
        'Начните запись ДО запуска htop. При достижении лимита запись автоматически остановится. Записывать?',
        'Диагностика запуска',
        'Не удалось сохранить: {error}',
        'Диагностика запуска сохранена',
        'Запись запуска сохранена в:\n{path}\n\nПеред передачей проверьте файлы на наличие конфиденциальных данных.',
        'Сохранить необработанные данные VT',
        'Двоичные данные',
        'Необработанные данные VT сохранены',
        'Необработанные байты и начальная модель сохранены. Перед передачей проверьте их на наличие конфиденциальной информации. '
        'Также сохраните диагностику VT (модель и вид).',
        'Диагностика VT — конфиденциальные данные',
        'Диагностика сохраняет видимое содержимое терминала как текст и снимок экрана. Они могут содержать пути, имена '
        'процессов, ввод или учётные данные. Проверьте файлы перед передачей. Сохранить сейчас?',
        'Сохранить диагностику VT',
        'Диагностика VT сохранена',
        'Сохранено: {text} и {image}\nПеред передачей проверьте оба файла на наличие конфиденциальных данных.',
        'Перезапустить ShellDeck с записью запуска?',
        'ShellDeck будет полностью перезапущен. Работающие программы, несохранённые состояния оболочки и сеансы терминала будут '
        'завершены.\n'
        '\n'
        'В первоначально выбранном терминале VT вывод PTY будет записываться с запуска (не более 4 MiB). Для остановки и '
        'сохранения нажмите кнопку остановки рядом с «● REC». Данные могут содержать конфиденциальную информацию.\n'
        '\n'
        'Перезапустить сейчас?',
        'Не удалось определить текущую вкладку.',
        'Не удалось перезапустить: {error}',
        'Диагностика запуска не начата',
        'Не удалось начать запись в первоначально выбранной вкладке (например, если она больше не является терминалом VT). '
        'Вместо неё не записывалась ни одна другая вкладка. Повторите попытку в режиме PTY.',
        'Не удалось сохранить PNG',
        'Диагностика VT и запись запуска используют выбранный язык предупреждений и элементов управления. Запись требует явного '
        'согласия, ограничена 4 MiB и может содержать конфиденциальные данные. Проверьте все файлы перед передачей. Экспорт '
        'вывода и отмена mkdir используют переведённые сообщения о сохранении и подтверждения удаления. Непустые папки требуют '
        'явного подтверждения.'),
 'uk': ('■ Зупинити',
        '● REC завершено',
        'Зупинити та зберегти запис необроблених даних VT (не більше 4 MiB).',
        'Необроблені дані VT — конфіденційність',
        'Незмінені байти виводу термінала, включно з можливими конфіденційними даними, записуватимуться в пам’ять (не більше 4 '
        'MiB). Почніть запис ПЕРЕД запуском htop. Запис автоматично припиниться на межі. Записувати?',
        'Діагностика запуску',
        'Не вдалося зберегти: {error}',
        'Діагностику запуску збережено',
        'Запис запуску збережено в:\n{path}\n\nПеревірте файли на конфіденційні дані перед поширенням.',
        'Зберегти необроблені дані VT',
        'Двійкові дані',
        'Необроблені дані VT збережено',
        'Необроблені байти та початкову модель збережено. Перевірте їх на конфіденційну інформацію перед поширенням. Збережіть '
        'також діагностику VT (модель і вигляд).',
        'Діагностика VT — конфіденційний вміст',
        'Діагностика зберігає видимий вміст термінала як текст і знімок екрана. Вони можуть містити шляхи, назви процесів, '
        'введення або облікові дані. Перевірте файли перед поширенням. Зберегти зараз?',
        'Зберегти діагностику VT',
        'Діагностику VT збережено',
        'Збережено: {text} і {image}\nПеревірте обидва файли на конфіденційний вміст перед поширенням.',
        'Перезапустити ShellDeck із записом запуску?',
        'ShellDeck буде повністю перезапущено. Запущені програми, незбережені стани оболонки та сеанси термінала завершаться.\n'
        '\n'
        'У початково вибраному терміналі VT вивід PTY записуватиметься від запуску (не більше 4 MiB). Натисніть кнопку зупинки '
        'поруч із «● REC», щоб завершити й зберегти запис. Дані можуть бути конфіденційними.\n'
        '\n'
        'Перезапустити зараз?',
        'Не вдалося визначити поточну вкладку.',
        'Не вдалося перезапустити: {error}',
        'Діагностику запуску не розпочато',
        'Не вдалося почати запис у початково вибраній вкладці (наприклад, вона більше не є терміналом VT). Замість неї не '
        'записувалася жодна інша вкладка. Спробуйте ще раз у режимі PTY.',
        'Не вдалося зберегти PNG',
        'Діагностика VT і запис запуску використовують вибрану мову попереджень та елементів керування. Запис потребує явної '
        'згоди, обмежений 4 MiB і може містити конфіденційні дані. Перевірте всі файли перед поширенням. Експорт виводу та '
        'скасування mkdir використовують перекладені повідомлення про збереження й підтвердження видалення. Непорожні теки '
        'потребують явного підтвердження.'),
 'tr': ('■ Durdur',
        '● REC sona erdi',
        'VT ham veri kaydını durdur ve kaydet (en fazla 4 MiB).',
        'VT ham verileri – gizlilik',
        'Gizli veriler içerebilecek değiştirilmemiş terminal çıktı baytları belleğe kaydedilir (en fazla 4 MiB). Kaydı htop '
        'başlamadan ÖNCE başlatın. Sınıra ulaşıldığında kayıt otomatik durur. Kaydedilsin mi?',
        'Başlangıç tanılaması',
        'Kaydetme başarısız: {error}',
        'Başlangıç tanılaması kaydedildi',
        'Başlangıç kaydı şuraya kaydedildi:\n{path}\n\nPaylaşmadan önce dosyaları gizli içerik açısından kontrol edin.',
        'VT ham verilerini kaydet',
        'İkili veri',
        'VT ham verileri kaydedildi',
        'Ham baytlar ve başlangıç modeli kaydedildi. Paylaşmadan önce gizli bilgi olup olmadığını kontrol edin. VT tanılamasını '
        '(model ve görünüm) da kaydedin.',
        'VT tanılaması – gizli içerik',
        'Tanılama görünür terminal içeriğini metin ve ekran görüntüsü olarak kaydeder. Bunlar yollar, işlem adları, girdiler '
        'veya kimlik bilgileri içerebilir. Paylaşmadan önce dosyaları kontrol edin. Şimdi kaydedilsin mi?',
        'VT tanılamasını kaydet',
        'VT tanılaması kaydedildi',
        'Kaydedildi: {text} ve {image}\nPaylaşmadan önce iki dosyayı da gizli içerik açısından kontrol edin.',
        'ShellDeck başlangıç kaydıyla yeniden başlatılsın mı?',
        'ShellDeck tamamen yeniden başlatılacaktır. Çalışan programlar, kaydedilmemiş kabuk durumları ve terminal oturumları '
        'sonlandırılır.\n'
        '\n'
        'Başlangıçta seçilen VT terminalinde PTY çıktısı başlangıçtan itibaren kaydedilir (en fazla 4 MiB). Kaydı durdurup '
        'kaydetmek için “● REC” yanındaki durdurma düğmesini kullanın. Veriler gizli içerik barındırabilir.\n'
        '\n'
        'Şimdi yeniden başlatılsın mı?',
        'Geçerli sekme belirlenemedi.',
        'Yeniden başlatma başarısız: {error}',
        'Başlangıç tanılaması başlatılmadı',
        'Kayıt başlangıçta seçilen sekmede başlatılamadı (örneğin artık bir VT terminali olmadığı için). Bunun yerine başka '
        'hiçbir sekme kaydedilmedi. PTY modunda yeniden deneyin.',
        'PNG kaydedilemedi',
        'VT tanılaması ve başlangıç kaydı, uyarılar ve denetimler için seçilen dili kullanır. Kayıt açık onay gerektirir, 4 MiB '
        'ile sınırlıdır ve gizli veri içerebilir. Paylaşmadan önce tüm dosyaları kontrol edin. Çıktı dışa aktarımı ve mkdir geri '
        'alma işlemi çevrilmiş kayıt iletileri ve silme onayları kullanır. Boş olmayan klasörler için açık onay gereklidir.'),
 'el': ('■ Διακοπή',
        '● REC ολοκληρώθηκε',
        'Διακοπή και αποθήκευση καταγραφής ακατέργαστων δεδομένων VT (έως 4 MiB).',
        'Ακατέργαστα δεδομένα VT – απόρρητο',
        'Τα αμετάβλητα byte εξόδου του τερματικού, μαζί με τυχόν εμπιστευτικά δεδομένα, θα καταγραφούν στη μνήμη (έως 4 MiB). '
        'Ξεκινήστε την καταγραφή ΠΡΙΝ από το htop. Η καταγραφή σταματά αυτόματα στο όριο. Να γίνει καταγραφή;',
        'Διαγνωστικά εκκίνησης',
        'Αποτυχία αποθήκευσης: {error}',
        'Τα διαγνωστικά εκκίνησης αποθηκεύτηκαν',
        'Η καταγραφή εκκίνησης αποθηκεύτηκε στο:\n'
        '{path}\n'
        '\n'
        'Ελέγξτε τα αρχεία για εμπιστευτικό περιεχόμενο πριν τα κοινοποιήσετε.',
        'Αποθήκευση ακατέργαστων δεδομένων VT',
        'Δυαδικά δεδομένα',
        'Τα ακατέργαστα δεδομένα VT αποθηκεύτηκαν',
        'Τα ακατέργαστα byte και το αρχικό μοντέλο αποθηκεύτηκαν. Ελέγξτε για εμπιστευτικές πληροφορίες πριν από την '
        'κοινοποίηση. Αποθηκεύστε και τα διαγνωστικά VT (μοντέλο και προβολή).',
        'Διαγνωστικά VT – εμπιστευτικό περιεχόμενο',
        'Τα διαγνωστικά αποθηκεύουν το ορατό περιεχόμενο του τερματικού ως κείμενο και στιγμιότυπο οθόνης. Ενδέχεται να '
        'περιέχουν διαδρομές, ονόματα διεργασιών, εισόδους ή διαπιστευτήρια. Ελέγξτε τα αρχεία πριν τα κοινοποιήσετε. Αποθήκευση '
        'τώρα;',
        'Αποθήκευση διαγνωστικών VT',
        'Τα διαγνωστικά VT αποθηκεύτηκαν',
        'Αποθηκεύτηκαν: {text} και {image}\nΕλέγξτε και τα δύο αρχεία για εμπιστευτικό περιεχόμενο πριν τα κοινοποιήσετε.',
        'Επανεκκίνηση ShellDeck με καταγραφή εκκίνησης;',
        'Το ShellDeck θα επανεκκινηθεί πλήρως. Τα εκτελούμενα προγράμματα, οι μη αποθηκευμένες καταστάσεις κελύφους και οι '
        'συνεδρίες τερματικού θα τερματιστούν.\n'
        '\n'
        'Στο αρχικά επιλεγμένο τερματικό VT, η έξοδος PTY καταγράφεται από την εκκίνηση (έως 4 MiB). Χρησιμοποιήστε το κουμπί '
        'διακοπής δίπλα στο «● REC» για διακοπή και αποθήκευση. Τα δεδομένα μπορεί να είναι εμπιστευτικά.\n'
        '\n'
        'Επανεκκίνηση τώρα;',
        'Δεν ήταν δυνατή η αναγνώριση της τρέχουσας καρτέλας.',
        'Αποτυχία επανεκκίνησης: {error}',
        'Τα διαγνωστικά εκκίνησης δεν ξεκίνησαν',
        'Η καταγραφή δεν ξεκίνησε στην αρχικά επιλεγμένη καρτέλα (π.χ. επειδή δεν είναι πλέον τερματικό VT). Δεν καταγράφηκε '
        'άλλη καρτέλα στη θέση της. Δοκιμάστε ξανά σε λειτουργία PTY.',
        'Δεν ήταν δυνατή η αποθήκευση PNG',
        'Τα διαγνωστικά VT και η καταγραφή εκκίνησης χρησιμοποιούν την επιλεγμένη γλώσσα για προειδοποιήσεις και χειριστήρια. Η '
        'καταγραφή απαιτεί ρητή συγκατάθεση, περιορίζεται στα 4 MiB και μπορεί να περιέχει εμπιστευτικά δεδομένα. Ελέγξτε όλα τα '
        'αρχεία πριν τα κοινοποιήσετε. Η εξαγωγή εξόδου και η αναίρεση mkdir χρησιμοποιούν μεταφρασμένα μηνύματα αποθήκευσης και '
        'επιβεβαιώσεις διαγραφής. Οι μη κενοί φάκελοι απαιτούν ακόμη ρητή επιβεβαίωση.'),
 'ar': ('■ إيقاف',
        '● REC انتهى',
        'إيقاف تسجيل بيانات VT الخام وحفظه (بحد أقصى 4 MiB).',
        'بيانات VT الخام – الخصوصية',
        'ستُسجّل بايتات خرج الطرفية دون تعديل في الذاكرة، بما فيها بيانات سرية محتملة (بحد أقصى 4 MiB). ابدأ التسجيل قبل تشغيل '
        'htop. يتوقف التسجيل تلقائيًا عند بلوغ الحد. هل تريد التسجيل؟',
        'تشخيص بدء التشغيل',
        'فشل الحفظ: {error}',
        'تم حفظ تشخيص بدء التشغيل',
        'تم حفظ تسجيل بدء التشغيل في:\n{path}\n\nافحص الملفات للتأكد من عدم احتوائها على معلومات سرية قبل مشاركتها.',
        'حفظ بيانات VT الخام',
        'بيانات ثنائية',
        'تم حفظ بيانات VT الخام',
        'تم حفظ البايتات الخام والنموذج الأولي. افحصها بحثًا عن معلومات سرية قبل مشاركتها. احفظ أيضًا تشخيص VT (النموذج والعرض).',
        'تشخيص VT – محتوى سري',
        'يحفظ التشخيص محتوى الطرفية المرئي كنص ولقطة شاشة. قد يتضمن مسارات أو أسماء عمليات أو مدخلات أو بيانات اعتماد. افحص '
        'الملفات قبل مشاركتها. هل تريد الحفظ الآن؟',
        'حفظ تشخيص VT',
        'تم حفظ تشخيص VT',
        'تم حفظ: {text} و{image}\nافحص كلا الملفين بحثًا عن محتوى سري قبل مشاركتهما.',
        'إعادة تشغيل ShellDeck مع تسجيل بدء التشغيل؟',
        'ستتم إعادة تشغيل ShellDeck بالكامل. ستنتهي البرامج قيد التشغيل وحالات الصدفة غير المحفوظة وجلسات الطرفية.\n'
        '\n'
        'سيُسجّل خرج PTY منذ بدء طرفية VT المحددة أصلاً (بحد أقصى 4 MiB). استخدم زر الإيقاف بجوار «● REC» لإيقاف التسجيل وحفظه. '
        'قد تحتوي البيانات على محتوى سري.\n'
        '\n'
        'هل تريد إعادة التشغيل الآن؟',
        'تعذر تحديد علامة التبويب الحالية.',
        'فشلت إعادة التشغيل: {error}',
        'لم يبدأ تشخيص بدء التشغيل',
        'تعذر بدء التسجيل في علامة التبويب المحددة أصلاً (مثلاً لأنها لم تعد طرفية VT). لم يُسجّل أي تبويب آخر بدلاً منها. أعد '
        'المحاولة في وضع PTY.',
        'تعذر حفظ PNG',
        'يستخدم تشخيص VT وتسجيل بدء التشغيل اللغة المحددة للتحذيرات وعناصر التحكم. يتطلب التسجيل موافقة صريحة ويقتصر على 4 MiB '
        'وقد يتضمن بيانات سرية. افحص جميع الملفات قبل مشاركتها. يستخدم تصدير الخرج والتراجع عن mkdir رسائل حفظ وتأكيدات حذف '
        'مترجمة. تتطلب المجلدات غير الفارغة تأكيدًا صريحًا.'),
 'fa': ('■ توقف',
        '● REC پایان یافت',
        'توقف و ذخیرهٔ ضبط داده\u200cهای خام VT (حداکثر 4 MiB).',
        'داده\u200cهای خام VT – حریم خصوصی',
        'بایت\u200cهای خروجی پایانه بدون تغییر، از جمله داده\u200cهای محرمانهٔ احتمالی، در حافظه ضبط می\u200cشوند (حداکثر 4 '
        'MiB). ضبط را پیش از اجرای htop آغاز کنید. ضبط با رسیدن به حد مجاز خودکار متوقف می\u200cشود. ضبط شود؟',
        'عیب\u200cیابی راه\u200cاندازی',
        'ذخیره ناموفق بود: {error}',
        'عیب\u200cیابی راه\u200cاندازی ذخیره شد',
        'ضبط راه\u200cاندازی در این مسیر ذخیره شد:\n'
        '{path}\n'
        '\n'
        'پیش از اشتراک\u200cگذاری، فایل\u200cها را از نظر محتوای محرمانه بررسی کنید.',
        'ذخیرهٔ داده\u200cهای خام VT',
        'داده\u200cهای دودویی',
        'داده\u200cهای خام VT ذخیره شد',
        'بایت\u200cهای خام و مدل اولیه ذخیره شدند. پیش از اشتراک\u200cگذاری، آن\u200cها را از نظر اطلاعات محرمانه بررسی کنید. '
        'عیب\u200cیابی VT (مدل و نما) را نیز ذخیره کنید.',
        'عیب\u200cیابی VT – محتوای محرمانه',
        'عیب\u200cیابی محتوای قابل مشاهدهٔ پایانه را به صورت متن و تصویر صفحه ذخیره می\u200cکند. ممکن است شامل مسیرها، نام '
        'فرایندها، ورودی\u200cها یا اطلاعات ورود باشد. پیش از اشتراک\u200cگذاری فایل\u200cها را بررسی کنید. اکنون ذخیره شود؟',
        'ذخیرهٔ عیب\u200cیابی VT',
        'عیب\u200cیابی VT ذخیره شد',
        'ذخیره شد: {text} و {image}\nپیش از اشتراک\u200cگذاری هر دو فایل را از نظر محتوای محرمانه بررسی کنید.',
        'راه\u200cاندازی مجدد ShellDeck همراه با ضبط راه\u200cاندازی؟',
        'ShellDeck به طور کامل دوباره راه\u200cاندازی می\u200cشود. برنامه\u200cهای در حال اجرا، وضعیت\u200cهای ذخیره\u200cنشدهٔ '
        'پوسته و نشست\u200cهای پایانه پایان می\u200cیابند.\n'
        '\n'
        'در پایانهٔ VT که ابتدا انتخاب شده بود، خروجی PTY از زمان شروع ضبط می\u200cشود (حداکثر 4 MiB). برای توقف و ذخیره از '
        'دکمهٔ توقف کنار «● REC» استفاده کنید. داده\u200cها ممکن است محرمانه باشند.\n'
        '\n'
        'اکنون دوباره راه\u200cاندازی شود؟',
        'زبانهٔ فعلی شناسایی نشد.',
        'راه\u200cاندازی مجدد ناموفق بود: {error}',
        'عیب\u200cیابی راه\u200cاندازی آغاز نشد',
        'ضبط در زبانه\u200cای که ابتدا انتخاب شده بود آغاز نشد (مثلاً چون دیگر پایانهٔ VT نیست). هیچ زبانهٔ دیگری به جای آن ضبط '
        'نشد. در حالت PTY دوباره تلاش کنید.',
        'ذخیرهٔ PNG ممکن نبود',
        'عیب\u200cیابی VT و ضبط راه\u200cاندازی از زبان انتخاب\u200cشده برای هشدارها و کنترل\u200cها استفاده می\u200cکنند. ضبط '
        'نیازمند رضایت صریح است، به 4 MiB محدود است و ممکن است شامل داده\u200cهای محرمانه باشد. پیش از اشتراک\u200cگذاری همهٔ '
        'فایل\u200cها را بررسی کنید. صدور خروجی و واگرد mkdir از پیام\u200cهای ذخیره و تأیید حذف ترجمه\u200cشده استفاده '
        'می\u200cکنند. پوشه\u200cهای غیرخالی نیازمند تأیید صریح هستند.'),
 'hi': ('■ रोकें',
        '● REC समाप्त',
        'VT के कच्चे डेटा की रिकॉर्डिंग रोकें और सहेजें (अधिकतम 4 MiB)।',
        'VT का कच्चा डेटा – गोपनीयता',
        'टर्मिनल के अपरिवर्तित आउटपुट बाइट, संभावित गोपनीय डेटा सहित, मेमोरी में रिकॉर्ड होंगे (अधिकतम 4 MiB)। htop शुरू करने से '
        'पहले रिकॉर्डिंग शुरू करें। सीमा पर रिकॉर्डिंग अपने आप रुक जाएगी। रिकॉर्ड करें?',
        'स्टार्टअप निदान',
        'सहेजना विफल: {error}',
        'स्टार्टअप निदान सहेजा गया',
        'स्टार्टअप रिकॉर्डिंग यहाँ सहेजी गई:\n{path}\n\nसाझा करने से पहले फ़ाइलों में गोपनीय सामग्री की जाँच करें।',
        'VT का कच्चा डेटा सहेजें',
        'बाइनरी डेटा',
        'VT का कच्चा डेटा सहेजा गया',
        'कच्चे बाइट और शुरुआती मॉडल सहेजे गए। साझा करने से पहले गोपनीय जानकारी की जाँच करें। VT निदान (मॉडल और दृश्य) भी सहेजें।',
        'VT निदान – गोपनीय सामग्री',
        'निदान टर्मिनल की दिखाई देने वाली सामग्री को टेक्स्ट और स्क्रीनशॉट के रूप में सहेजता है। इसमें पथ, प्रक्रिया के नाम, '
        'इनपुट या लॉगिन जानकारी हो सकती है। साझा करने से पहले फ़ाइलें जाँचें। अभी सहेजें?',
        'VT निदान सहेजें',
        'VT निदान सहेजा गया',
        'सहेजा गया: {text} और {image}\nसाझा करने से पहले दोनों फ़ाइलों में गोपनीय सामग्री की जाँच करें।',
        'स्टार्टअप रिकॉर्डिंग के साथ ShellDeck पुनः शुरू करें?',
        'ShellDeck पूरी तरह पुनः शुरू होगा। चल रहे प्रोग्राम, शेल की न सहेजी गई स्थिति और टर्मिनल सत्र समाप्त होंगे।\n'
        '\n'
        'मूल रूप से चुने गए VT टर्मिनल में PTY आउटपुट शुरू से रिकॉर्ड होगा (अधिकतम 4 MiB)। रिकॉर्डिंग रोकने और सहेजने के लिए «● '
        'REC» के पास रोकें बटन का उपयोग करें। डेटा में गोपनीय सामग्री हो सकती है।\n'
        '\n'
        'अभी पुनः शुरू करें?',
        'वर्तमान टैब की पहचान नहीं हो सकी।',
        'पुनः शुरू करना विफल: {error}',
        'स्टार्टअप निदान शुरू नहीं हुआ',
        'मूल रूप से चुने गए टैब में रिकॉर्डिंग शुरू नहीं हो सकी (उदाहरण के लिए, क्योंकि अब वह VT टर्मिनल नहीं है)। उसकी जगह किसी '
        'अन्य टैब की रिकॉर्डिंग नहीं हुई। PTY मोड में दोबारा प्रयास करें।',
        'PNG सहेजा नहीं जा सका',
        'VT निदान और स्टार्टअप रिकॉर्डिंग चेतावनियों और नियंत्रणों के लिए चुनी गई भाषा का उपयोग करते हैं। रिकॉर्डिंग के लिए '
        'स्पष्ट सहमति आवश्यक है, सीमा 4 MiB है और डेटा गोपनीय हो सकता है। साझा करने से पहले सभी फ़ाइलें जाँचें। आउटपुट निर्यात '
        'और mkdir पूर्ववत करने में अनुवादित सहेजने के संदेश और हटाने की पुष्टि हैं। गैर-खाली फ़ोल्डर के लिए स्पष्ट पुष्टि आवश्यक '
        'है।'),
 'ja': ('■ 停止',
        '● REC 終了',
        'VT 生データの記録を停止して保存します（最大 4 MiB）。',
        'VT 生データ – プライバシー',
        '機密データを含む可能性のある端末出力の未加工バイトをメモリに記録します（最大 4 MiB）。htop の起動前に記録を開始してください。上限に達すると自動停止します。記録しますか？',
        '起動診断',
        '保存に失敗しました: {error}',
        '起動診断を保存しました',
        '起動時の記録を次の場所に保存しました:\n{path}\n\n共有する前にファイルに機密情報が含まれていないか確認してください。',
        'VT 生データを保存',
        'バイナリデータ',
        'VT 生データを保存しました',
        '生バイトと開始時のモデルを保存しました。共有する前に機密情報を確認してください。VT 診断（モデルと表示）も保存してください。',
        'VT 診断 – 機密情報',
        '診断は端末の表示内容をテキストとスクリーンショットとして保存します。パス、プロセス名、入力内容、認証情報が含まれる場合があります。共有する前にファイルを確認してください。今すぐ保存しますか？',
        'VT 診断を保存',
        'VT 診断を保存しました',
        '保存済み: {text} と {image}\n共有する前に両方のファイルに機密情報が含まれていないか確認してください。',
        '起動時の記録付きで ShellDeck を再起動しますか？',
        'ShellDeck を完全に再起動します。実行中のプログラム、未保存のシェル状態、端末セッションは終了します。\n'
        '\n'
        '最初に選択した VT 端末で起動時から PTY 出力を記録します（最大 4 MiB）。「● REC」の隣にある停止ボタンで記録を終了して保存できます。機密情報が含まれる場合があります。\n'
        '\n'
        '今すぐ再起動しますか？',
        '現在のタブを特定できませんでした。',
        '再起動に失敗しました: {error}',
        '起動診断を開始できませんでした',
        '最初に選択したタブで記録を開始できませんでした（VT 端末ではなくなった場合など）。代わりに他のタブを記録することはありませんでした。PTY モードで再試行してください。',
        'PNG を保存できませんでした',
        'VT 診断と起動時の記録では、警告と操作項目に選択した言語を使用します。記録には明示的な同意が必要で、上限は 4 MiB です。機密データが含まれる場合があります。共有前に全ファイルを確認してください。 出力のエクスポートと mkdir '
        'の取り消しでも保存通知と削除確認が翻訳されます。空でないフォルダーの削除には明示的な確認が必要です。'),
 'ko': ('■ 중지',
        '● REC 종료',
        'VT 원시 데이터 기록을 중지하고 저장합니다(최대 4 MiB).',
        'VT 원시 데이터 – 개인정보 보호',
        '기밀 데이터가 포함될 수 있는 변경되지 않은 터미널 출력 바이트를 메모리에 기록합니다(최대 4 MiB). htop을 실행하기 전에 기록을 시작하세요. 한도에 도달하면 자동 중지됩니다. 기록할까요?',
        '시작 진단',
        '저장 실패: {error}',
        '시작 진단 저장됨',
        '시작 기록이 다음 위치에 저장되었습니다:\n{path}\n\n공유하기 전에 파일에 기밀 내용이 있는지 확인하세요.',
        'VT 원시 데이터 저장',
        '바이너리 데이터',
        'VT 원시 데이터 저장됨',
        '원시 바이트와 초기 모델을 저장했습니다. 공유하기 전에 기밀 정보가 있는지 확인하세요. VT 진단(모델 및 보기)도 저장하세요.',
        'VT 진단 – 기밀 내용',
        '진단은 보이는 터미널 내용을 텍스트와 스크린샷으로 저장합니다. 경로, 프로세스 이름, 입력 또는 인증 정보가 포함될 수 있습니다. 공유하기 전에 파일을 확인하세요. 지금 저장할까요?',
        'VT 진단 저장',
        'VT 진단 저장됨',
        '저장됨: {text} 및 {image}\n공유하기 전에 두 파일에 기밀 내용이 있는지 확인하세요.',
        '시작 기록과 함께 ShellDeck을 재시작할까요?',
        'ShellDeck이 완전히 재시작됩니다. 실행 중인 프로그램, 저장하지 않은 셸 상태 및 터미널 세션이 종료됩니다.\n'
        '\n'
        '처음 선택한 VT 터미널에서 시작부터 PTY 출력을 기록합니다(최대 4 MiB). ‘● REC’ 옆의 중지 버튼으로 기록을 중지하고 저장할 수 있습니다. 데이터에 기밀 내용이 포함될 수 있습니다.\n'
        '\n'
        '지금 재시작할까요?',
        '현재 탭을 식별할 수 없습니다.',
        '재시작 실패: {error}',
        '시작 진단이 시작되지 않음',
        '처음 선택한 탭에서 기록을 시작할 수 없습니다(예: 더 이상 VT 터미널이 아닌 경우). 대신 다른 탭을 기록하지 않았습니다. PTY 모드에서 다시 시도하세요.',
        'PNG를 저장할 수 없습니다',
        'VT 진단과 시작 기록은 경고 및 조작 항목에 선택한 언어를 사용합니다. 기록에는 명시적 동의가 필요하고 4 MiB로 제한되며 기밀 데이터가 포함될 수 있습니다. 공유하기 전에 모든 파일을 확인하세요. 출력 '
        '내보내기와 mkdir 실행 취소에도 번역된 저장 메시지와 삭제 확인이 사용됩니다. 비어 있지 않은 폴더에는 명시적 확인이 필요합니다.'),
 'zh': ('■ 停止',
        '● REC 已结束',
        '停止并保存 VT 原始数据记录（最多 4 MiB）。',
        'VT 原始数据 – 隐私',
        '将未经修改的终端输出字节记录到内存中，其中可能含有机密数据（最多 4 MiB）。请在启动 htop 之前开始记录。达到上限时会自动停止。是否记录？',
        '启动诊断',
        '保存失败：{error}',
        '启动诊断已保存',
        '启动记录已保存到：\n{path}\n\n分享前请检查文件是否含有机密内容。',
        '保存 VT 原始数据',
        '二进制数据',
        'VT 原始数据已保存',
        '已保存原始字节和初始模型。分享前请检查是否含有机密信息。另请保存 VT 诊断（模型和视图）。',
        'VT 诊断 – 机密内容',
        '诊断将可见终端内容保存为文本和屏幕截图。可能含有路径、进程名称、输入内容或凭据。分享前请检查文件。现在保存吗？',
        '保存 VT 诊断',
        'VT 诊断已保存',
        '已保存：{text} 和 {image}\n分享前请检查两个文件是否含有机密内容。',
        '重新启动 ShellDeck 并记录启动过程？',
        'ShellDeck 将完全重新启动。正在运行的程序、未保存的 shell 状态和终端会话将结束。\n'
        '\n'
        '在最初选择的 VT 终端中，将从启动时开始记录 PTY 输出（最多 4 MiB）。使用“● REC”旁的停止按钮结束并保存记录。数据可能包含机密内容。\n'
        '\n'
        '现在重新启动吗？',
        '无法识别当前标签页。',
        '重新启动失败：{error}',
        '启动诊断未开始',
        '无法在最初选择的标签页中开始记录（例如该标签页已不是 VT 终端）。没有记录其他标签页作为替代。请在 PTY 模式下重试。',
        '无法保存 PNG',
        'VT 诊断和启动记录的警告及控件使用所选语言。记录需要明确同意，最多 4 MiB，并可能包含机密数据。分享前请检查所有文件。 输出导出和撤销 mkdir 使用翻译后的保存提示和删除确认。删除非空文件夹仍需明确确认。'),
 'vi': ('■ Dừng',
        '● REC đã kết thúc',
        'Dừng và lưu bản ghi dữ liệu thô VT (tối đa 4 MiB).',
        'Dữ liệu thô VT – quyền riêng tư',
        'Các byte đầu ra của thiết bị đầu cuối không bị sửa đổi, có thể chứa dữ liệu bí mật, sẽ được ghi vào bộ nhớ (tối đa 4 '
        'MiB). Bắt đầu ghi TRƯỚC khi chạy htop. Bản ghi tự dừng khi đạt giới hạn. Ghi không?',
        'Chẩn đoán khởi động',
        'Lưu thất bại: {error}',
        'Đã lưu chẩn đoán khởi động',
        'Bản ghi khởi động đã được lưu tại:\n{path}\n\nKiểm tra nội dung bí mật trong các tệp trước khi chia sẻ.',
        'Lưu dữ liệu thô VT',
        'Dữ liệu nhị phân',
        'Đã lưu dữ liệu thô VT',
        'Đã lưu byte thô và mô hình ban đầu. Kiểm tra thông tin bí mật trước khi chia sẻ. Lưu thêm chẩn đoán VT (mô hình và chế '
        'độ xem).',
        'Chẩn đoán VT – nội dung bí mật',
        'Chẩn đoán lưu nội dung hiển thị của thiết bị đầu cuối dưới dạng văn bản và ảnh chụp màn hình. Có thể chứa đường dẫn, '
        'tên tiến trình, dữ liệu nhập hoặc thông tin đăng nhập. Kiểm tra tệp trước khi chia sẻ. Lưu ngay không?',
        'Lưu chẩn đoán VT',
        'Đã lưu chẩn đoán VT',
        'Đã lưu: {text} và {image}\nKiểm tra cả hai tệp để phát hiện nội dung bí mật trước khi chia sẻ.',
        'Khởi động lại ShellDeck kèm ghi quá trình khởi động?',
        'ShellDeck sẽ khởi động lại hoàn toàn. Các chương trình đang chạy, trạng thái shell chưa lưu và phiên thiết bị đầu cuối '
        'sẽ kết thúc.\n'
        '\n'
        'Trong thiết bị đầu cuối VT được chọn ban đầu, đầu ra PTY được ghi từ lúc khởi động (tối đa 4 MiB). Dùng nút Dừng bên '
        'cạnh «● REC» để kết thúc và lưu bản ghi. Dữ liệu có thể chứa nội dung bí mật.\n'
        '\n'
        'Khởi động lại ngay không?',
        'Không xác định được thẻ hiện tại.',
        'Khởi động lại thất bại: {error}',
        'Chưa bắt đầu chẩn đoán khởi động',
        'Không thể bắt đầu ghi trong thẻ đã chọn ban đầu (ví dụ vì không còn là thiết bị đầu cuối VT). Không ghi thẻ nào khác '
        'thay thế. Hãy thử lại trong chế độ PTY.',
        'Không thể lưu PNG',
        'Chẩn đoán VT và ghi quá trình khởi động dùng ngôn ngữ đã chọn cho cảnh báo và điều khiển. Việc ghi cần sự đồng ý rõ '
        'ràng, giới hạn 4 MiB và có thể chứa dữ liệu bí mật. Kiểm tra tất cả tệp trước khi chia sẻ. Xuất đầu ra và hoàn tác '
        'mkdir sử dụng thông báo lưu và xác nhận xóa đã dịch. Thư mục không trống cần xác nhận rõ ràng.'),
 'th': ('■ หยุด',
        '● REC สิ้นสุดแล้ว',
        'หยุดและบันทึกข้อมูลดิบ VT (สูงสุด 4 MiB)',
        'ข้อมูลดิบ VT – ความเป็นส่วนตัว',
        'จะบันทึกไบต์เอาต์พุตของเทอร์มินัลที่ไม่ถูกแก้ไขลงในหน่วยความจำ ซึ่งอาจมีข้อมูลลับ (สูงสุด 4 MiB) เริ่มบันทึกก่อนเปิด '
        'htop การบันทึกจะหยุดอัตโนมัติเมื่อถึงขีดจำกัด ต้องการบันทึกหรือไม่?',
        'การวินิจฉัยการเริ่มต้น',
        'บันทึกไม่สำเร็จ: {error}',
        'บันทึกการวินิจฉัยการเริ่มต้นแล้ว',
        'บันทึกการเริ่มต้นไว้ที่:\n{path}\n\nตรวจสอบไฟล์ว่ามีเนื้อหาลับหรือไม่ก่อนแชร์',
        'บันทึกข้อมูลดิบ VT',
        'ข้อมูลไบนารี',
        'บันทึกข้อมูลดิบ VT แล้ว',
        'บันทึกไบต์ดิบและโมเดลเริ่มต้นแล้ว ตรวจสอบข้อมูลลับก่อนแชร์ และบันทึกการวินิจฉัย VT (โมเดลและมุมมอง) ด้วย',
        'การวินิจฉัย VT – เนื้อหาลับ',
        'การวินิจฉัยบันทึกเนื้อหาเทอร์มินัลที่มองเห็นเป็นข้อความและภาพหน้าจอ อาจมีพาธ ชื่อโปรเซส ข้อมูลที่ป้อน หรือข้อมูลรับรอง '
        'ตรวจสอบไฟล์ก่อนแชร์ ต้องการบันทึกตอนนี้หรือไม่?',
        'บันทึกการวินิจฉัย VT',
        'บันทึกการวินิจฉัย VT แล้ว',
        'บันทึกแล้ว: {text} และ {image}\nตรวจสอบทั้งสองไฟล์ว่ามีเนื้อหาลับหรือไม่ก่อนแชร์',
        'เริ่ม ShellDeck ใหม่พร้อมบันทึกการเริ่มต้นหรือไม่?',
        'ShellDeck จะเริ่มใหม่ทั้งหมด โปรแกรมที่กำลังทำงาน สถานะเชลล์ที่ยังไม่ได้บันทึก และเซสชันเทอร์มินัลจะสิ้นสุด\n'
        '\n'
        'ในเทอร์มินัล VT ที่เลือกไว้เดิม จะบันทึกเอาต์พุต PTY ตั้งแต่เริ่มต้น (สูงสุด 4 MiB) ใช้ปุ่มหยุดข้าง «● REC» '
        'เพื่อหยุดและบันทึก ข้อมูลอาจมีเนื้อหาลับ\n'
        '\n'
        'ต้องการเริ่มใหม่ตอนนี้หรือไม่?',
        'ไม่สามารถระบุแท็บปัจจุบันได้',
        'เริ่มใหม่ไม่สำเร็จ: {error}',
        'ไม่ได้เริ่มการวินิจฉัยการเริ่มต้น',
        'ไม่สามารถเริ่มบันทึกในแท็บที่เลือกไว้เดิม (เช่น ไม่ใช่เทอร์มินัล VT อีกต่อไป) ไม่มีการบันทึกแท็บอื่นแทน ลองใหม่ในโหมด '
        'PTY',
        'ไม่สามารถบันทึก PNG ได้',
        'การวินิจฉัย VT และการบันทึกการเริ่มต้นใช้ภาษาที่เลือกสำหรับคำเตือนและตัวควบคุม ต้องให้ความยินยอมอย่างชัดแจ้งในการบันทึก '
        'จำกัด 4 MiB และอาจมีข้อมูลลับ ตรวจสอบไฟล์ทั้งหมดก่อนแชร์ การส่งออกเอาต์พุตและการเลิกทำ mkdir '
        'ใช้ข้อความบันทึกและการยืนยันการลบที่แปลแล้ว โฟลเดอร์ที่ไม่ว่างต้องได้รับการยืนยันอย่างชัดแจ้ง')}

OUTPUT_UNDO_KEYS = ('output.empty',
 'output.saved',
 'output.save_error',
 'undo.unavailable',
 'undo.unavailable_body',
 'undo.missing',
 'undo.missing_body',
 'undo.inspect_error',
 'undo.title',
 'undo.empty_question',
 'undo.delete_error',
 'undo.deleted',
 'undo.full_title',
 'undo.full_question',
 'undo.full_deleted')

OUTPUT_UNDO_ROWS = {'de': ('Keine Ausgabe zum Speichern vorhanden',
        'Ausgabe gespeichert: {path}',
        'Ausgabe konnte nicht gespeichert werden: {error}',
        'Kein sicheres Rückgängig möglich',
        'Für diesen Befehl kann ShellDeck keinen sicheren Rückgängig-Schritt ermitteln.',
        'Ordner nicht gefunden',
        'Der Ordner existiert nicht mehr oder ist kein Ordner:\n{path}',
        'Ordner kann nicht geprüft werden',
        'mkdir rückgängig machen',
        'Dieser mkdir-Befehl kann rückgängig gemacht werden, indem der leere Ordner gelöscht wird.\n'
        '\n'
        'Ordner:\n'
        '{path}\n'
        '\n'
        'Leeren Ordner löschen?',
        'Ordner konnte nicht gelöscht werden',
        'Ordner gelöscht: {path}',
        'Nicht leeren Ordner löschen?',
        'Der Ordner ist nicht mehr leer. Beim Rückgängig-Machen würden auch alle enthaltenen Dateien und Unterordner gelöscht.\n'
        '\n'
        'Ordner:\n'
        '{path}\n'
        '\n'
        'Wirklich vollständig löschen?',
        'Ordner mit Inhalt gelöscht: {path}'),
 'en': ('No output to save',
        'Output saved: {path}',
        'Could not save output: {error}',
        'No safe undo available',
        'ShellDeck cannot determine a safe undo step for this command.',
        'Folder not found',
        'The folder no longer exists or is not a directory:\n{path}',
        'Cannot inspect folder',
        'Undo mkdir',
        'This mkdir command can be undone by deleting the empty folder.\n\nFolder:\n{path}\n\nDelete empty folder?',
        'Could not delete folder',
        'Folder deleted: {path}',
        'Delete non-empty folder?',
        'The folder is no longer empty. Undoing would also delete all contained files and subfolders.\n'
        '\n'
        'Folder:\n'
        '{path}\n'
        '\n'
        'Really delete everything?',
        'Folder and contents deleted: {path}'),
 'es': ('No hay salida para guardar',
        'Salida guardada: {path}',
        'No se pudo guardar la salida: {error}',
        'No se puede deshacer de forma segura',
        'ShellDeck no puede determinar un paso seguro para deshacer este comando.',
        'Carpeta no encontrada',
        'La carpeta ya no existe o no es un directorio:\n{path}',
        'No se puede inspeccionar la carpeta',
        'Deshacer mkdir',
        'Este comando mkdir se puede deshacer eliminando la carpeta vacía.\n\nCarpeta:\n{path}\n\n¿Eliminar carpeta vacía?',
        'No se pudo eliminar la carpeta',
        'Carpeta eliminada: {path}',
        '¿Eliminar carpeta no vacía?',
        'La carpeta ya no está vacía. Deshacer también eliminaría todos los archivos y subcarpetas que contiene.\n'
        '\n'
        'Carpeta:\n'
        '{path}\n'
        '\n'
        '¿Eliminar todo realmente?',
        'Carpeta y contenido eliminados: {path}'),
 'fr': ('Aucune sortie à enregistrer',
        'Sortie enregistrée : {path}',
        'Impossible d’enregistrer la sortie : {error}',
        'Aucune annulation sûre possible',
        'ShellDeck ne peut pas déterminer une étape d’annulation sûre pour cette commande.',
        'Dossier introuvable',
        'Le dossier n’existe plus ou n’est pas un répertoire :\n{path}',
        'Impossible d’examiner le dossier',
        'Annuler mkdir',
        'Cette commande mkdir peut être annulée en supprimant le dossier vide.\n'
        '\n'
        'Dossier :\n'
        '{path}\n'
        '\n'
        'Supprimer le dossier vide ?',
        'Impossible de supprimer le dossier',
        'Dossier supprimé : {path}',
        'Supprimer le dossier non vide ?',
        'Le dossier n’est plus vide. L’annulation supprimerait aussi tous les fichiers et sous-dossiers qu’il contient.\n'
        '\n'
        'Dossier :\n'
        '{path}\n'
        '\n'
        'Vraiment tout supprimer ?',
        'Dossier et contenu supprimés : {path}'),
 'it': ('Nessun output da salvare',
        'Output salvato: {path}',
        'Impossibile salvare l’output: {error}',
        'Nessun annullamento sicuro possibile',
        'ShellDeck non può individuare un’operazione di annullamento sicura per questo comando.',
        'Cartella non trovata',
        'La cartella non esiste più o non è una directory:\n{path}',
        'Impossibile esaminare la cartella',
        'Annulla mkdir',
        'Questo comando mkdir può essere annullato eliminando la cartella vuota.\n'
        '\n'
        'Cartella:\n'
        '{path}\n'
        '\n'
        'Eliminare la cartella vuota?',
        'Impossibile eliminare la cartella',
        'Cartella eliminata: {path}',
        'Eliminare la cartella non vuota?',
        'La cartella non è più vuota. L’annullamento eliminerebbe anche tutti i file e le sottocartelle contenuti.\n'
        '\n'
        'Cartella:\n'
        '{path}\n'
        '\n'
        'Eliminare davvero tutto?',
        'Cartella e contenuto eliminati: {path}'),
 'br': ('Nenhuma saída para salvar',
        'Saída salva: {path}',
        'Não foi possível salvar a saída: {error}',
        'Não é possível desfazer com segurança',
        'O ShellDeck não consegue determinar uma etapa segura para desfazer este comando.',
        'Pasta não encontrada',
        'A pasta não existe mais ou não é um diretório:\n{path}',
        'Não foi possível verificar a pasta',
        'Desfazer mkdir',
        'Este comando mkdir pode ser desfeito excluindo a pasta vazia.\n\nPasta:\n{path}\n\nExcluir pasta vazia?',
        'Não foi possível excluir a pasta',
        'Pasta excluída: {path}',
        'Excluir pasta não vazia?',
        'A pasta não está mais vazia. Desfazer também excluiria todos os arquivos e subpastas nela contidos.\n'
        '\n'
        'Pasta:\n'
        '{path}\n'
        '\n'
        'Excluir tudo mesmo?',
        'Pasta e conteúdo excluídos: {path}'),
 'nl': ('Geen uitvoer om op te slaan',
        'Uitvoer opgeslagen: {path}',
        'Uitvoer kon niet worden opgeslagen: {error}',
        'Geen veilige ongedaanmaakactie mogelijk',
        'ShellDeck kan geen veilige stap bepalen om deze opdracht ongedaan te maken.',
        'Map niet gevonden',
        'De map bestaat niet meer of is geen directory:\n{path}',
        'Map kan niet worden gecontroleerd',
        'mkdir ongedaan maken',
        'Deze mkdir-opdracht kan ongedaan worden gemaakt door de lege map te verwijderen.\n'
        '\n'
        'Map:\n'
        '{path}\n'
        '\n'
        'Lege map verwijderen?',
        'Map kon niet worden verwijderd',
        'Map verwijderd: {path}',
        'Niet-lege map verwijderen?',
        'De map is niet meer leeg. Ongedaan maken zou ook alle bestanden en submappen verwijderen.\n'
        '\n'
        'Map:\n'
        '{path}\n'
        '\n'
        'Echt alles verwijderen?',
        'Map en inhoud verwijderd: {path}'),
 'sv': ('Ingen utmatning att spara',
        'Utmatning sparad: {path}',
        'Kunde inte spara utmatning: {error}',
        'Ingen säker ångring möjlig',
        'ShellDeck kan inte fastställa ett säkert steg för att ångra detta kommando.',
        'Mappen hittades inte',
        'Mappen finns inte längre eller är inte en katalog:\n{path}',
        'Mappen kan inte kontrolleras',
        'Ångra mkdir',
        'Detta mkdir-kommando kan ångras genom att ta bort den tomma mappen.\n\nMapp:\n{path}\n\nTa bort tom mapp?',
        'Kunde inte ta bort mappen',
        'Mapp borttagen: {path}',
        'Ta bort en mapp som inte är tom?',
        'Mappen är inte längre tom. Om du ångrar tas också alla filer och undermappar bort.\n'
        '\n'
        'Mapp:\n'
        '{path}\n'
        '\n'
        'Verkligen ta bort allt?',
        'Mapp och innehåll borttagna: {path}'),
 'pl': ('Brak wyjścia do zapisania',
        'Zapisano wyjście: {path}',
        'Nie udało się zapisać wyjścia: {error}',
        'Brak bezpiecznej możliwości cofnięcia',
        'ShellDeck nie może określić bezpiecznego kroku cofnięcia tego polecenia.',
        'Nie znaleziono folderu',
        'Folder już nie istnieje lub nie jest katalogiem:\n{path}',
        'Nie można sprawdzić folderu',
        'Cofnij mkdir',
        'To polecenie mkdir można cofnąć, usuwając pusty folder.\n\nFolder:\n{path}\n\nUsunąć pusty folder?',
        'Nie udało się usunąć folderu',
        'Usunięto folder: {path}',
        'Usunąć niepusty folder?',
        'Folder nie jest już pusty. Cofnięcie usunęłoby także wszystkie znajdujące się w nim pliki i podfoldery.\n'
        '\n'
        'Folder:\n'
        '{path}\n'
        '\n'
        'Na pewno usunąć wszystko?',
        'Usunięto folder z zawartością: {path}'),
 'cs': ('Žádný výstup k uložení',
        'Výstup uložen: {path}',
        'Výstup nelze uložit: {error}',
        'Bezpečné vrácení není možné',
        'ShellDeck nemůže určit bezpečný krok pro vrácení tohoto příkazu.',
        'Složka nenalezena',
        'Složka již neexistuje nebo není adresářem:\n{path}',
        'Složku nelze zkontrolovat',
        'Vrátit mkdir',
        'Tento příkaz mkdir lze vrátit odstraněním prázdné složky.\n\nSložka:\n{path}\n\nOdstranit prázdnou složku?',
        'Složku nelze odstranit',
        'Složka odstraněna: {path}',
        'Odstranit neprázdnou složku?',
        'Složka již není prázdná. Vrácením by se odstranily i všechny obsažené soubory a podsložky.\n'
        '\n'
        'Složka:\n'
        '{path}\n'
        '\n'
        'Opravdu odstranit vše?',
        'Složka s obsahem odstraněna: {path}'),
 'ru': ('Нет вывода для сохранения',
        'Вывод сохранён: {path}',
        'Не удалось сохранить вывод: {error}',
        'Безопасная отмена невозможна',
        'ShellDeck не может определить безопасный способ отмены этой команды.',
        'Папка не найдена',
        'Папка больше не существует или не является каталогом:\n{path}',
        'Не удалось проверить папку',
        'Отменить mkdir',
        'Эту команду mkdir можно отменить, удалив пустую папку.\n\nПапка:\n{path}\n\nУдалить пустую папку?',
        'Не удалось удалить папку',
        'Папка удалена: {path}',
        'Удалить непустую папку?',
        'Папка больше не пуста. Отмена приведёт также к удалению всех содержащихся файлов и подпапок.\n'
        '\n'
        'Папка:\n'
        '{path}\n'
        '\n'
        'Действительно удалить всё?',
        'Папка и её содержимое удалены: {path}'),
 'uk': ('Немає виводу для збереження',
        'Вивід збережено: {path}',
        'Не вдалося зберегти вивід: {error}',
        'Безпечне скасування неможливе',
        'ShellDeck не може визначити безпечний крок скасування цієї команди.',
        'Теку не знайдено',
        'Тека більше не існує або не є каталогом:\n{path}',
        'Не вдалося перевірити теку',
        'Скасувати mkdir',
        'Цю команду mkdir можна скасувати, видаливши порожню теку.\n\nТека:\n{path}\n\nВидалити порожню теку?',
        'Не вдалося видалити теку',
        'Теку видалено: {path}',
        'Видалити непорожню теку?',
        'Тека більше не порожня. Скасування також видалить усі файли та підтеки в ній.\n\nТека:\n{path}\n\nСправді видалити все?',
        'Теку та її вміст видалено: {path}'),
 'tr': ('Kaydedilecek çıktı yok',
        'Çıktı kaydedildi: {path}',
        'Çıktı kaydedilemedi: {error}',
        'Güvenli geri alma mümkün değil',
        'ShellDeck bu komut için güvenli bir geri alma adımı belirleyemiyor.',
        'Klasör bulunamadı',
        'Klasör artık yok veya bir dizin değil:\n{path}',
        'Klasör denetlenemiyor',
        'mkdir komutunu geri al',
        'Bu mkdir komutu boş klasör silinerek geri alınabilir.\n\nKlasör:\n{path}\n\nBoş klasör silinsin mi?',
        'Klasör silinemedi',
        'Klasör silindi: {path}',
        'Boş olmayan klasör silinsin mi?',
        'Klasör artık boş değil. Geri alma işlemi içerdiği tüm dosyaları ve alt klasörleri de siler.\n'
        '\n'
        'Klasör:\n'
        '{path}\n'
        '\n'
        'Gerçekten tümü silinsin mi?',
        'Klasör ve içeriği silindi: {path}'),
 'el': ('Δεν υπάρχει έξοδος για αποθήκευση',
        'Η έξοδος αποθηκεύτηκε: {path}',
        'Αδυναμία αποθήκευσης εξόδου: {error}',
        'Δεν είναι δυνατή η ασφαλής αναίρεση',
        'Το ShellDeck δεν μπορεί να προσδιορίσει ασφαλές βήμα αναίρεσης για αυτήν την εντολή.',
        'Ο φάκελος δεν βρέθηκε',
        'Ο φάκελος δεν υπάρχει πλέον ή δεν είναι κατάλογος:\n{path}',
        'Δεν είναι δυνατός ο έλεγχος του φακέλου',
        'Αναίρεση mkdir',
        'Η εντολή mkdir μπορεί να αναιρεθεί διαγράφοντας τον κενό φάκελο.\n\nΦάκελος:\n{path}\n\nΔιαγραφή κενού φακέλου;',
        'Αδυναμία διαγραφής φακέλου',
        'Ο φάκελος διαγράφηκε: {path}',
        'Διαγραφή μη κενού φακέλου;',
        'Ο φάκελος δεν είναι πλέον κενός. Η αναίρεση θα διαγράψει επίσης όλα τα αρχεία και τους υποφακέλους που περιέχει.\n'
        '\n'
        'Φάκελος:\n'
        '{path}\n'
        '\n'
        'Να διαγραφούν πραγματικά όλα;',
        'Ο φάκελος και το περιεχόμενό του διαγράφηκαν: {path}'),
 'ar': ('لا يوجد خرج للحفظ',
        'تم حفظ الخرج: {path}',
        'تعذر حفظ الخرج: {error}',
        'لا يمكن التراجع بأمان',
        'يتعذر على ShellDeck تحديد خطوة تراجع آمنة لهذا الأمر.',
        'لم يتم العثور على المجلد',
        'المجلد لم يعد موجودًا أو ليس دليلاً:\n{path}',
        'تعذر فحص المجلد',
        'التراجع عن mkdir',
        'يمكن التراجع عن أمر mkdir هذا بحذف المجلد الفارغ.\n\nالمجلد:\n{path}\n\nهل تريد حذف المجلد الفارغ؟',
        'تعذر حذف المجلد',
        'تم حذف المجلد: {path}',
        'هل تريد حذف مجلد غير فارغ؟',
        'المجلد لم يعد فارغًا. سيؤدي التراجع أيضًا إلى حذف جميع الملفات والمجلدات الفرعية الموجودة فيه.\n'
        '\n'
        'المجلد:\n'
        '{path}\n'
        '\n'
        'هل تريد حقًا حذف كل شيء؟',
        'تم حذف المجلد ومحتوياته: {path}'),
 'fa': ('خروجی برای ذخیره وجود ندارد',
        'خروجی ذخیره شد: {path}',
        'ذخیرهٔ خروجی ممکن نبود: {error}',
        'واگرد ایمن ممکن نیست',
        'ShellDeck نمی\u200cتواند گام واگرد ایمنی برای این فرمان تعیین کند.',
        'پوشه پیدا نشد',
        'پوشه دیگر وجود ندارد یا یک دایرکتوری نیست:\n{path}',
        'بررسی پوشه ممکن نیست',
        'واگرد mkdir',
        'این فرمان mkdir را می\u200cتوان با حذف پوشهٔ خالی واگرد کرد.\n\nپوشه:\n{path}\n\nپوشهٔ خالی حذف شود؟',
        'حذف پوشه ممکن نبود',
        'پوشه حذف شد: {path}',
        'پوشهٔ غیرخالی حذف شود؟',
        'پوشه دیگر خالی نیست. واگرد همهٔ فایل\u200cها و زیرپوشه\u200cهای درون آن را نیز حذف می\u200cکند.\n'
        '\n'
        'پوشه:\n'
        '{path}\n'
        '\n'
        'واقعاً همه حذف شوند؟',
        'پوشه و محتوای آن حذف شد: {path}'),
 'hi': ('सहेजने के लिए कोई आउटपुट नहीं है',
        'आउटपुट सहेजा गया: {path}',
        'आउटपुट सहेजा नहीं जा सका: {error}',
        'सुरक्षित रूप से पूर्ववत करना संभव नहीं',
        'ShellDeck इस कमांड को पूर्ववत करने का सुरक्षित चरण निर्धारित नहीं कर सकता।',
        'फ़ोल्डर नहीं मिला',
        'फ़ोल्डर अब मौजूद नहीं है या डायरेक्टरी नहीं है:\n{path}',
        'फ़ोल्डर की जाँच नहीं हो सकी',
        'mkdir पूर्ववत करें',
        'इस mkdir कमांड को खाली फ़ोल्डर हटाकर पूर्ववत किया जा सकता है।\n\nफ़ोल्डर:\n{path}\n\nखाली फ़ोल्डर हटाएँ?',
        'फ़ोल्डर हटाया नहीं जा सका',
        'फ़ोल्डर हटाया गया: {path}',
        'गैर-खाली फ़ोल्डर हटाएँ?',
        'फ़ोल्डर अब खाली नहीं है। पूर्ववत करने पर उसके अंदर की सभी फ़ाइलें और उपफ़ोल्डर भी हट जाएँगे।\n'
        '\n'
        'फ़ोल्डर:\n'
        '{path}\n'
        '\n'
        'वास्तव में सब कुछ हटाएँ?',
        'फ़ोल्डर और उसकी सामग्री हटाई गई: {path}'),
 'ja': ('保存する出力がありません',
        '出力を保存しました: {path}',
        '出力を保存できませんでした: {error}',
        '安全に元に戻すことはできません',
        'ShellDeck はこのコマンドを安全に元に戻す手順を特定できません。',
        'フォルダーが見つかりません',
        'フォルダーが存在しないか、ディレクトリではありません:\n{path}',
        'フォルダーを確認できません',
        'mkdir を元に戻す',
        '空のフォルダーを削除することで、この mkdir コマンドを元に戻せます。\n\nフォルダー:\n{path}\n\n空のフォルダーを削除しますか？',
        'フォルダーを削除できませんでした',
        'フォルダーを削除しました: {path}',
        '空でないフォルダーを削除しますか？',
        'フォルダーは空ではありません。元に戻すと、中のファイルとサブフォルダーもすべて削除されます。\n\nフォルダー:\n{path}\n\n本当にすべて削除しますか？',
        'フォルダーとその内容を削除しました: {path}'),
 'ko': ('저장할 출력이 없습니다',
        '출력 저장됨: {path}',
        '출력을 저장할 수 없습니다: {error}',
        '안전하게 실행 취소할 수 없음',
        'ShellDeck이 이 명령을 안전하게 실행 취소할 단계를 확인할 수 없습니다.',
        '폴더를 찾을 수 없음',
        '폴더가 더 이상 존재하지 않거나 디렉터리가 아닙니다:\n{path}',
        '폴더를 확인할 수 없음',
        'mkdir 실행 취소',
        '빈 폴더를 삭제하여 이 mkdir 명령을 실행 취소할 수 있습니다.\n\n폴더:\n{path}\n\n빈 폴더를 삭제할까요?',
        '폴더를 삭제할 수 없음',
        '폴더 삭제됨: {path}',
        '비어 있지 않은 폴더를 삭제할까요?',
        '폴더가 더 이상 비어 있지 않습니다. 실행 취소하면 포함된 모든 파일과 하위 폴더도 삭제됩니다.\n\n폴더:\n{path}\n\n정말 모두 삭제할까요?',
        '폴더 및 내용 삭제됨: {path}'),
 'zh': ('没有可保存的输出',
        '输出已保存：{path}',
        '无法保存输出：{error}',
        '无法安全撤销',
        'ShellDeck 无法确定此命令的安全撤销步骤。',
        '未找到文件夹',
        '文件夹已不存在或不是目录：\n{path}',
        '无法检查文件夹',
        '撤销 mkdir',
        '可以通过删除空文件夹撤销此 mkdir 命令。\n\n文件夹：\n{path}\n\n删除空文件夹吗？',
        '无法删除文件夹',
        '文件夹已删除：{path}',
        '删除非空文件夹吗？',
        '文件夹已不为空。撤销还将删除其中的所有文件和子文件夹。\n\n文件夹：\n{path}\n\n确实要全部删除吗？',
        '文件夹及其内容已删除：{path}'),
 'vi': ('Không có đầu ra để lưu',
        'Đã lưu đầu ra: {path}',
        'Không thể lưu đầu ra: {error}',
        'Không thể hoàn tác an toàn',
        'ShellDeck không thể xác định bước hoàn tác an toàn cho lệnh này.',
        'Không tìm thấy thư mục',
        'Thư mục không còn tồn tại hoặc không phải là thư mục:\n{path}',
        'Không thể kiểm tra thư mục',
        'Hoàn tác mkdir',
        'Có thể hoàn tác lệnh mkdir này bằng cách xóa thư mục trống.\n\nThư mục:\n{path}\n\nXóa thư mục trống không?',
        'Không thể xóa thư mục',
        'Đã xóa thư mục: {path}',
        'Xóa thư mục không trống?',
        'Thư mục không còn trống. Hoàn tác cũng sẽ xóa tất cả tệp và thư mục con bên trong.\n'
        '\n'
        'Thư mục:\n'
        '{path}\n'
        '\n'
        'Thực sự xóa tất cả?',
        'Đã xóa thư mục và nội dung: {path}'),
 'th': ('ไม่มีเอาต์พุตให้บันทึก',
        'บันทึกเอาต์พุตแล้ว: {path}',
        'ไม่สามารถบันทึกเอาต์พุต: {error}',
        'ไม่สามารถเลิกทำอย่างปลอดภัย',
        'ShellDeck ไม่สามารถระบุขั้นตอนที่ปลอดภัยในการเลิกทำคำสั่งนี้',
        'ไม่พบโฟลเดอร์',
        'โฟลเดอร์ไม่มีอยู่อีกต่อไปหรือไม่ใช่ไดเรกทอรี:\n{path}',
        'ไม่สามารถตรวจสอบโฟลเดอร์',
        'เลิกทำ mkdir',
        'สามารถเลิกทำคำสั่ง mkdir นี้ได้โดยลบโฟลเดอร์ว่าง\n\nโฟลเดอร์:\n{path}\n\nลบโฟลเดอร์ว่างหรือไม่?',
        'ไม่สามารถลบโฟลเดอร์',
        'ลบโฟลเดอร์แล้ว: {path}',
        'ลบโฟลเดอร์ที่ไม่ว่างหรือไม่?',
        'โฟลเดอร์ไม่ว่างอีกต่อไป การเลิกทำจะลบไฟล์และโฟลเดอร์ย่อยทั้งหมดภายในด้วย\n'
        '\n'
        'โฟลเดอร์:\n'
        '{path}\n'
        '\n'
        'ต้องการลบทั้งหมดจริงหรือไม่?',
        'ลบโฟลเดอร์และเนื้อหาแล้ว: {path}')}
