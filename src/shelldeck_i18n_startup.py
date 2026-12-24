"""Startup diagnostics and language help, all supported locales."""

STARTUP_ROWS = {'de': ('Start in separater Terminalsitzung fehlgeschlagen: {error}',
        'Automatischer Startbefehl übersprungen (zeigt auf ShellDeck selbst): {command}',
        'Auch bei einem fehlgeschlagenen Start in einer separaten Terminalsitzung wird die zuletzt gespeicherte '
        'Sprache verwendet. Die ursprünglichen Betriebssystemdetails bleiben erhalten. Meldungsdialoge für '
        'Schnellbefehle und Sprachspeicherung verwenden lokalisierte Schaltflächen; native Dateiauswahldialoge '
        'können weiterhin die Systemsprache verwenden. Automatische Startbefehle, die auf ShellDeck selbst '
        'zeigen, werden weiterhin übersprungen.'),
 'en': ('Startup in a separate terminal session failed: {error}',
        'Automatic startup command skipped (targets ShellDeck itself): {command}',
        'If startup in a separate terminal session fails, the last saved language is used. Original operating '
        'system details are preserved. Quick command and language-saving message dialogs use localized buttons; '
        'native file selection dialogs may still use the system language. Automatic startup commands targeting '
        'ShellDeck itself are still skipped.'),
 'ar': ('فشل بدء التشغيل في جلسة طرفية منفصلة: {error}',
        'تم تخطي أمر بدء التشغيل التلقائي (يشير إلى ShellDeck نفسه): {command}',
        'عند فشل بدء التشغيل في جلسة طرفية منفصلة، تُستخدم آخر لغة محفوظة. تبقى تفاصيل نظام التشغيل الأصلية دون '
        'تغيير. تستخدم نوافذ رسائل الأوامر السريعة وحفظ اللغة أزرارًا مترجمة، بينما قد تستخدم نوافذ اختيار '
        'الملفات الأصلية لغة النظام. لا تزال أوامر بدء التشغيل التلقائي التي تشير إلى ShellDeck نفسه تُتخطى.'),
 'br': ('Falha ao iniciar em uma sessão de terminal separada: {error}',
        'Comando de inicialização automática ignorado (aponta para o próprio ShellDeck): {command}',
        'Se a inicialização em uma sessão de terminal separada falhar, será usado o último idioma salvo. Os '
        'detalhes originais do sistema operacional são preservados. Os diálogos de mensagens dos comandos rápidos '
        'e do salvamento do idioma usam botões traduzidos; os diálogos nativos de seleção de arquivos ainda podem '
        'usar o idioma do sistema. Comandos de inicialização automática que apontam para o próprio ShellDeck '
        'continuam sendo ignorados.'),
 'cs': ('Spuštění v samostatné terminálové relaci se nezdařilo: {error}',
        'Automatický spouštěcí příkaz přeskočen (odkazuje na samotný ShellDeck): {command}',
        'Při neúspěšném spuštění v samostatné terminálové relaci se použije naposledy uložený jazyk. Původní '
        'podrobnosti operačního systému zůstanou zachovány. Dialogy rychlých příkazů a ukládání jazyka mají '
        'lokalizovaná tlačítka; nativní dialogy výběru souborů mohou nadále používat systémový jazyk. Automatické '
        'spouštěcí příkazy odkazující na samotný ShellDeck se nadále přeskakují.'),
 'el': ('Η εκκίνηση σε ξεχωριστή συνεδρία τερματικού απέτυχε: {error}',
        'Η αυτόματη εντολή εκκίνησης παραλείφθηκε (στοχεύει στο ίδιο το ShellDeck): {command}',
        'Αν αποτύχει η εκκίνηση σε ξεχωριστή συνεδρία τερματικού, χρησιμοποιείται η τελευταία αποθηκευμένη '
        'γλώσσα. Οι αρχικές λεπτομέρειες του λειτουργικού συστήματος διατηρούνται. Τα παράθυρα μηνυμάτων για '
        'γρήγορες εντολές και αποθήκευση γλώσσας χρησιμοποιούν μεταφρασμένα κουμπιά· τα εγγενή παράθυρα επιλογής '
        'αρχείων ενδέχεται να χρησιμοποιούν τη γλώσσα του συστήματος. Οι αυτόματες εντολές εκκίνησης που '
        'στοχεύουν στο ίδιο το ShellDeck εξακολουθούν να παραλείπονται.'),
 'es': ('Error al iniciar en una sesión de terminal separada: {error}',
        'Comando de inicio automático omitido (apunta al propio ShellDeck): {command}',
        'Si falla el inicio en una sesión de terminal separada, se usa el último idioma guardado. Se conservan '
        'los detalles originales del sistema operativo. Los diálogos de mensajes de comandos rápidos y guardado '
        'del idioma usan botones traducidos; los diálogos nativos de selección de archivos pueden seguir usando '
        'el idioma del sistema. Los comandos de inicio automático que apuntan al propio ShellDeck se siguen '
        'omitiendo.'),
 'fa': ('راه\u200cاندازی در یک نشست جداگانهٔ پایانه ناموفق بود: {error}',
        'فرمان راه\u200cاندازی خودکار رد شد (به خود ShellDeck اشاره دارد): {command}',
        'اگر راه\u200cاندازی در یک نشست جداگانهٔ پایانه ناموفق باشد، آخرین زبان ذخیره\u200cشده به کار '
        'می\u200cرود. جزئیات اصلی سیستم\u200cعامل حفظ می\u200cشوند. پنجره\u200cهای پیام فرمان\u200cهای سریع و '
        'ذخیرهٔ زبان از دکمه\u200cهای ترجمه\u200cشده استفاده می\u200cکنند؛ پنجره\u200cهای بومی انتخاب فایل ممکن '
        'است همچنان از زبان سیستم استفاده کنند. فرمان\u200cهای راه\u200cاندازی خودکار که به خود ShellDeck اشاره '
        'دارند همچنان نادیده گرفته می\u200cشوند.'),
 'fr': ('Échec du démarrage dans une session de terminal distincte : {error}',
        'Commande de démarrage automatique ignorée (cible ShellDeck lui-même) : {command}',
        'Si le démarrage dans une session de terminal distincte échoue, la dernière langue enregistrée est '
        'utilisée. Les détails d’origine du système d’exploitation sont conservés. Les boîtes de message des '
        'commandes rapides et de l’enregistrement de la langue utilisent des boutons traduits ; les sélecteurs de '
        'fichiers natifs peuvent toujours utiliser la langue du système. Les commandes de démarrage automatique '
        'qui ciblent ShellDeck lui-même restent ignorées.'),
 'hi': ('अलग टर्मिनल सत्र में शुरू करना विफल रहा: {error}',
        'स्वचालित प्रारंभ आदेश छोड़ा गया (यह स्वयं ShellDeck को लक्षित करता है): {command}',
        'अलग टर्मिनल सत्र में शुरू करना विफल होने पर पिछली सहेजी गई भाषा का उपयोग होता है। ऑपरेटिंग सिस्टम के मूल '
        'विवरण सुरक्षित रहते हैं। त्वरित आदेशों और भाषा सहेजने के संदेश संवादों में अनूदित बटन होते हैं; मूल '
        'फ़ाइल चयन संवाद अब भी सिस्टम की भाषा का उपयोग कर सकते हैं। स्वयं ShellDeck को लक्षित करने वाले स्वचालित '
        'प्रारंभ आदेश अब भी छोड़े जाते हैं।'),
 'it': ('Avvio in una sessione di terminale separata non riuscito: {error}',
        'Comando di avvio automatico ignorato (punta a ShellDeck stesso): {command}',
        'Se l’avvio in una sessione di terminale separata non riesce, viene usata l’ultima lingua salvata. I '
        'dettagli originali del sistema operativo sono conservati. Le finestre dei messaggi dei comandi rapidi e '
        'del salvataggio della lingua usano pulsanti tradotti; le finestre native di selezione file possono '
        'continuare a usare la lingua di sistema. I comandi di avvio automatico che puntano a ShellDeck stesso '
        'continuano a essere ignorati.'),
 'ja': ('別の端末セッションでの起動に失敗しました: {error}',
        '自動起動コマンドをスキップしました（ShellDeck 自体を対象としています）: {command}',
        '別の端末セッションでの起動に失敗した場合も、最後に保存した言語が使用されます。OS '
        'の元のエラー詳細は保持されます。クイックコマンドと言語保存のメッセージダイアログには翻訳済みのボタンが表示されます。ネイティブのファイル選択ダイアログでは引き続きシステム言語が使用される場合があります。 '
        'ShellDeck 自体を対象とする自動起動コマンドは引き続きスキップされます。'),
 'ko': ('별도의 터미널 세션에서 시작하지 못했습니다: {error}',
        '자동 시작 명령을 건너뛰었습니다(ShellDeck 자체를 대상으로 함): {command}',
        '별도의 터미널 세션에서 시작하지 못한 경우에도 마지막으로 저장한 언어가 사용됩니다. 운영 체제의 원래 오류 세부 정보는 그대로 유지됩니다. 빠른 명령 및 언어 저장 메시지 대화 상자에는 '
        '번역된 버튼이 표시되며, 기본 파일 선택 대화 상자는 시스템 언어를 계속 사용할 수 있습니다. ShellDeck 자체를 대상으로 하는 자동 시작 명령은 계속 건너뜁니다.'),
 'nl': ('Starten in een afzonderlijke terminalsessie mislukt: {error}',
        'Automatisch startcommando overgeslagen (verwijst naar ShellDeck zelf): {command}',
        'Als starten in een afzonderlijke terminalsessie mislukt, wordt de laatst opgeslagen taal gebruikt. De '
        'oorspronkelijke gegevens van het besturingssysteem blijven behouden. Meldingsvensters voor '
        'snelcommando’s en het opslaan van de taal gebruiken vertaalde knoppen; systeemeigen '
        'bestandskeuzevensters kunnen nog de systeemtaal gebruiken. Automatische startcommando’s die naar '
        'ShellDeck zelf verwijzen, worden nog steeds overgeslagen.'),
 'pl': ('Nie udało się uruchomić programu w osobnej sesji terminala: {error}',
        'Pominięto automatyczne polecenie startowe (wskazuje na sam ShellDeck): {command}',
        'Jeśli uruchomienie w osobnej sesji terminala się nie powiedzie, używany jest ostatnio zapisany język. '
        'Oryginalne szczegóły systemu operacyjnego zostają zachowane. Okna komunikatów szybkich poleceń i '
        'zapisywania języka mają przetłumaczone przyciski; natywne okna wyboru plików mogą nadal używać języka '
        'systemowego. Automatyczne polecenia startowe wskazujące na sam ShellDeck są nadal pomijane.'),
 'ru': ('Не удалось запустить программу в отдельном сеансе терминала: {error}',
        'Автоматическая команда запуска пропущена (направлена на сам ShellDeck): {command}',
        'Если запуск в отдельном сеансе терминала не удался, используется последний сохранённый язык. Исходные '
        'сведения операционной системы сохраняются. В диалогах сообщений быстрых команд и сохранения языка '
        'используются переведённые кнопки; системные диалоги выбора файлов могут по-прежнему использовать язык '
        'системы. Автоматические команды запуска, направленные на сам ShellDeck, по-прежнему пропускаются.'),
 'sv': ('Det gick inte att starta i en separat terminalsession: {error}',
        'Automatiskt startkommando hoppades över (pekar på ShellDeck självt): {command}',
        'Om starten i en separat terminalsession misslyckas används det senast sparade språket. Operativsystemets '
        'ursprungliga detaljer bevaras. Meddelandedialoger för snabbkommandon och språksparning använder '
        'översatta knappar; systemets egna filvalsdialoger kan fortfarande använda systemspråket. Automatiska '
        'startkommandon som pekar på ShellDeck självt hoppas fortfarande över.'),
 'th': ('ไม่สามารถเริ่มในเซสชันเทอร์มินัลแยกต่างหากได้: {error}',
        'ข้ามคำสั่งเริ่มต้นอัตโนมัติ (ชี้ไปยัง ShellDeck เอง): {command}',
        'หากเริ่มในเซสชันเทอร์มินัลแยกต่างหากไม่สำเร็จ จะใช้ภาษาที่บันทึกไว้ล่าสุด '
        'โดยคงรายละเอียดเดิมของระบบปฏิบัติการไว้ กล่องข้อความสำหรับคำสั่งด่วนและการบันทึกภาษาใช้ปุ่มที่แปลแล้ว '
        'ส่วนกล่องเลือกไฟล์ของระบบอาจยังใช้ภาษาของระบบ คำสั่งเริ่มต้นอัตโนมัติที่ชี้ไปยัง ShellDeck '
        'เองยังคงถูกข้าม'),
 'tr': ('Ayrı bir terminal oturumunda başlatma başarısız oldu: {error}',
        'Otomatik başlangıç komutu atlandı (ShellDeck uygulamasının kendisini hedefliyor): {command}',
        'Ayrı bir terminal oturumunda başlatma başarısız olursa en son kaydedilen dil kullanılır. İşletim '
        'sisteminin özgün ayrıntıları korunur. Hızlı komut ve dil kaydetme mesaj pencerelerinde çevrilmiş '
        'düğmeler kullanılır; yerel dosya seçme pencereleri sistem dilini kullanmaya devam edebilir. ShellDeck '
        'uygulamasının kendisini hedefleyen otomatik başlangıç komutları atlanmaya devam eder.'),
 'uk': ('Не вдалося запустити програму в окремому сеансі термінала: {error}',
        'Автоматичну команду запуску пропущено (спрямована на сам ShellDeck): {command}',
        'Якщо запуск в окремому сеансі термінала не вдався, використовується остання збережена мова. Початкові '
        'відомості операційної системи зберігаються. Діалоги повідомлень швидких команд і збереження мови мають '
        'перекладені кнопки; системні діалоги вибору файлів можуть і надалі використовувати мову системи. '
        'Автоматичні команди запуску, спрямовані на сам ShellDeck, і надалі пропускаються.'),
 'vi': ('Không thể khởi động trong phiên terminal riêng: {error}',
        'Đã bỏ qua lệnh khởi động tự động (trỏ đến chính ShellDeck): {command}',
        'Nếu khởi động trong phiên terminal riêng không thành công, ngôn ngữ được lưu gần nhất sẽ được sử dụng. '
        'Chi tiết gốc của hệ điều hành được giữ nguyên. Hộp thoại thông báo lệnh nhanh và lưu ngôn ngữ sử dụng '
        'các nút đã dịch; hộp thoại chọn tệp gốc vẫn có thể sử dụng ngôn ngữ hệ thống. Các lệnh khởi động tự động '
        'trỏ đến chính ShellDeck vẫn bị bỏ qua.'),
 'zh': ('无法在独立终端会话中启动：{error}',
        '已跳过自动启动命令（指向 ShellDeck 本身）：{command}',
        '在独立终端会话中启动失败时，也会使用上次保存的语言。操作系统的原始错误详情保持不变。快捷命令和保存语言的消息对话框使用已翻译的按钮；系统原生文件选择对话框仍可能使用系统语言。 指向 ShellDeck '
        '本身的自动启动命令仍会被跳过。')}
