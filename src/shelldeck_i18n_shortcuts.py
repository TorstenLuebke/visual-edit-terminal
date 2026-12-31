"""Keyboard settings and offline help in all supported languages."""
SHORTCUT_KEYS = ('keys.title', 'keys.previous', 'keys.next', 'keys.reset', 'keys.conflict', 'keys.save_error', 'keys.help')
SHORTCUT_ROWS = {'de': ('Tastenkürzel…|Vorheriger Tab|Nächster Tab|Standardbelegung wiederherstellen|Tastenkürzel doppelt oder reserviert. Bitte eine '
        'andere Belegung wählen.|Speichern fehlgeschlagen; bisherige Belegung bleibt erhalten.',
        'Unter Einstellungen → Tastenkürzel direkt die gewünschte Taste drücken. F1–F12 mit oder ohne Strg, Alt oder Umschalt sowie '
        'Strg+Bild auf/ab sind belegbar, soweit nicht reserviert. Hilfe (Standard F1) und Schnellbefehlsleiste (Standard F8) sind '
        'ebenfalls konfigurierbar. Löschen deaktiviert ein Kürzel. Bekannte Systemkürzel (z. B. Alt+Tab), Terminalkürzel und doppelte '
        'Belegungen werden abgelehnt; fremde Desktopbelegungen sind nicht vollständig ermittelbar. Erkannte Passwort-/Interaktionsprompts '
        'und VT-Vollbildprogramme haben Vorrang. Anwenden oder OK speichert, Abbrechen verwirft nicht angewandte Änderungen. '
        'Vorheriger/Nächster Tab wechselt zyklisch im aktiven Bereich. Keine globalen Systemkürzel.'),
 'en': ('Keyboard shortcuts…|Previous tab|Next tab|Restore defaults|Shortcut duplicated or reserved. Choose another assignment.|Save '
        'failed; previous assignments retained.',
        'In Settings → Keyboard shortcuts press the desired keys directly. F1–F12 with or without Ctrl, Alt or Shift and Ctrl+PgUp/PgDown '
        'can be assigned unless reserved. Help (default F1) and the quick-command bar (default F8) are configurable too. Clear disables a '
        'shortcut. Known system shortcuts (e.g. Alt+Tab), terminal shortcuts and duplicates are rejected; external desktop bindings cannot '
        'be fully detected. Detected password/interaction prompts and VT full-screen programs take priority. Apply or OK saves; Cancel '
        'discards unapplied changes. Previous/Next tab cycles within the active pane. No global shortcuts.'),
 'ar': ('اختصارات لوحة المفاتيح…|التبويب السابق|التبويب التالي|استعادة الاختصارات الافتراضية|الاختصار مكرر أو محجوز. اختر اختصارًا '
        'آخر.|فشل الحفظ؛ بقيت الاختصارات السابقة.',
        'في الإعدادات ← اختصارات لوحة المفاتيح اضغط المفاتيح المطلوبة مباشرة. يمكن تعيين F1–F12 مع أو بدون Ctrl أو Alt أو Shift '
        'وCtrl+PgUp/PgDown ما لم تكن محجوزة. يمكن أيضًا تعديل اختصاري المساعدة (افتراضي F1) وشريط الأوامر السريعة (افتراضي F8). مسح يعطل '
        'الاختصار. تُرفض اختصارات النظام المعروفة (مثل Alt+Tab) والطرفية والتكرارات؛ لا يمكن اكتشاف كل اختصارات سطح المكتب الأخرى. '
        'الأولوية للمطالبات المكتشفة بكلمة المرور أو التفاعل وبرامج VT بملء الشاشة. تطبيق أو موافق يحفظ؛ إلغاء يتجاهل التغييرات غير '
        'المطبقة. التبويب السابق/التالي يتنقل دوريًا في الجزء النشط. لا اختصارات عامة.'),
 'br': ('Atalhos de teclado…|Aba anterior|Próxima aba|Restaurar padrões|Atalho duplicado ou reservado. Escolha outro.|Falha ao salvar; '
        'atribuições anteriores mantidas.',
        'Em Configurações → Atalhos de teclado, pressione as teclas desejadas diretamente. F1–F12 com ou sem Ctrl, Alt ou Shift e '
        'Ctrl+PgUp/PgDown podem ser atribuídos se não reservados. Ajuda (padrão F1) e barra de comandos rápidos (padrão F8) também são '
        'configuráveis. Limpar desativa o atalho. Atalhos conhecidos do sistema (como Alt+Tab), do terminal e duplicados são rejeitados; '
        'não é possível detectar todos os atalhos externos. Solicitações de senha/interação detectadas e programas VT em tela cheia têm '
        'prioridade. Aplicar ou OK salva; Cancelar descarta alterações não aplicadas. Aba anterior/próxima percorre o painel ativo. Sem '
        'atalhos globais.'),
 'cs': ('Klávesové zkratky…|Předchozí karta|Další karta|Obnovit výchozí zkratky|Zkratka je duplicitní nebo vyhrazená. Vyberte '
        'jinou.|Uložení selhalo; původní zkratky zůstaly.',
        'V Nastavení → Klávesové zkratky stiskněte přímo požadované klávesy. F1–F12 s Ctrl, Alt či Shift nebo bez nich a Ctrl+PgUp/PgDown '
        'lze přiřadit, nejsou-li vyhrazeny. Nápovědu (výchozí F1) a lištu rychlých příkazů (výchozí F8) lze také nastavit. Vymazat zkratku '
        'vypne. Známé systémové zkratky (např. Alt+Tab), terminálové a duplicity jsou odmítnuty; všechny cizí zkratky nelze zjistit. '
        'Rozpoznané výzvy k heslu/interakci a celoobrazovkové VT programy mají přednost. Použít nebo OK uloží; Zrušit zahodí nepoužité '
        'změny. Předchozí/další karta cyklicky přepíná aktivní panel. Žádné globální zkratky.'),
 'el': ('Συντομεύσεις πληκτρολογίου…|Προηγούμενη καρτέλα|Επόμενη καρτέλα|Επαναφορά προεπιλογών|Διπλή ή δεσμευμένη συντόμευση. Επιλέξτε '
        'άλλη.|Αποτυχία αποθήκευσης· διατηρούνται οι προηγούμενες αντιστοιχίσεις.',
        'Στις Ρυθμίσεις → Συντομεύσεις πληκτρολογίου πατήστε απευθείας τα πλήκτρα. Τα F1–F12 με ή χωρίς Ctrl, Alt ή Shift και '
        'Ctrl+PgUp/PgDown αντιστοιχίζονται εφόσον δεν είναι δεσμευμένα. Ρυθμίζονται επίσης η Βοήθεια (προεπιλογή F1) και η γραμμή γρήγορων '
        'εντολών (F8). Η εκκαθάριση απενεργοποιεί τη συντόμευση. Γνωστές συντομεύσεις συστήματος (π.χ. Alt+Tab), τερματικού και διπλές '
        'απορρίπτονται· δεν ανιχνεύονται όλες οι εξωτερικές. Προτεραιότητα έχουν οι ανιχνευμένες προτροπές κωδικού/αλληλεπίδρασης και τα '
        'προγράμματα VT πλήρους οθόνης. Εφαρμογή ή OK αποθηκεύει· Ακύρωση απορρίπτει μη εφαρμοσμένες αλλαγές. Προηγούμενη/επόμενη καρτέλα '
        'εναλλάσσεται κυκλικά στο ενεργό τμήμα. Χωρίς καθολικές συντομεύσεις.'),
 'es': ('Atajos de teclado…|Pestaña anterior|Pestaña siguiente|Restaurar valores predeterminados|Atajo duplicado o reservado. Elige '
        'otro.|Error al guardar; se conservan las asignaciones anteriores.',
        'En Ajustes → Atajos de teclado, pulsa directamente las teclas deseadas. F1–F12 con o sin Ctrl, Alt o Mayús y Ctrl+PgUp/PgDown se '
        'pueden asignar si no están reservadas. También se configuran Ayuda (F1 por defecto) y la barra de comandos rápidos (F8). Borrar '
        'desactiva el atajo. Se rechazan atajos conocidos del sistema (p. ej. Alt+Tab), del terminal y duplicados; no se pueden detectar '
        'todos los externos. Las solicitudes detectadas de contraseña/interacción y programas VT a pantalla completa tienen prioridad. '
        'Aplicar u OK guarda; Cancelar descarta cambios no aplicados. Pestaña anterior/siguiente recorre el panel activo. Sin atajos '
        'globales.'),
 'fa': ('میانبرهای صفحه\u200cکلید…|زبانهٔ قبلی|زبانهٔ بعدی|بازگرداندن پیش\u200cفرض\u200cها|میانبر تکراری یا رزروشده است. میانبر دیگری '
        'انتخاب کنید.|ذخیره ناموفق بود؛ تنظیمات قبلی حفظ شد.',
        'در تنظیمات ← میانبرهای صفحه\u200cکلید، کلیدهای مورد نظر را مستقیم فشار دهید. F1–F12 با یا بدون Ctrl، Alt یا Shift و '
        'Ctrl+PgUp/PgDown در صورت رزرو نبودن قابل تخصیص هستند. راهنما (پیش\u200cفرض F1) و نوار فرمان\u200cهای سریع (پیش\u200cفرض F8) نیز '
        'قابل تنظیم\u200cاند. پاک کردن میانبر را غیرفعال می\u200cکند. میانبرهای شناخته\u200cشدهٔ سیستم (مانند Alt+Tab)، ترمینال و موارد '
        'تکراری رد می\u200cشوند؛ همهٔ میانبرهای خارجی قابل شناسایی نیستند. درخواست\u200cهای شناسایی\u200cشدهٔ رمز/تعامل و برنامه\u200cهای '
        'تمام\u200cصفحهٔ VT اولویت دارند. اعمال یا تأیید ذخیره می\u200cکند؛ لغو تغییرات اعمال\u200cنشده را کنار می\u200cگذارد. زبانهٔ '
        'قبلی/بعدی در بخش فعال به\u200cصورت چرخه\u200cای جابه\u200cجا می\u200cشود. بدون میانبر سراسری.'),
 'fr': ('Raccourcis clavier…|Onglet précédent|Onglet suivant|Rétablir les valeurs par défaut|Raccourci en double ou réservé. Choisissez-en '
        'un autre.|Échec de l’enregistrement ; les affectations précédentes sont conservées.',
        'Dans Paramètres → Raccourcis clavier, appuyez directement sur les touches souhaitées. F1–F12 avec ou sans Ctrl, Alt ou Maj et '
        'Ctrl+PgUp/PgDown sont attribuables si non réservés. L’aide (F1 par défaut) et la barre de commandes rapides (F8) sont aussi '
        'configurables. Effacer désactive un raccourci. Les raccourcis système connus (p. ex. Alt+Tab), du terminal et les doublons sont '
        'refusés ; tous les raccourcis externes ne peuvent être détectés. Les demandes de mot de passe/d’interaction détectées et les '
        'programmes VT plein écran ont priorité. Appliquer ou OK enregistre ; Annuler écarte les changements non appliqués. Onglet '
        'précédent/suivant parcourt le volet actif. Aucun raccourci global.'),
 'hi': ('कीबोर्ड शॉर्टकट…|पिछला टैब|अगला टैब|डिफ़ॉल्ट बहाल करें|शॉर्टकट दोहराया गया या आरक्षित है। दूसरा चुनें।|सहेजना विफल; पुराने '
        'शॉर्टकट सुरक्षित हैं।',
        'सेटिंग्स → कीबोर्ड शॉर्टकट में इच्छित कुंजियाँ सीधे दबाएँ। F1–F12 को Ctrl, Alt या Shift के साथ या बिना तथा Ctrl+PgUp/PgDown को '
        'आरक्षित न होने पर निर्धारित कर सकते हैं। सहायता (डिफ़ॉल्ट F1) और त्वरित कमांड बार (डिफ़ॉल्ट F8) भी कॉन्फ़िगर किए जा सकते हैं। '
        'साफ़ करें शॉर्टकट बंद करता है। ज्ञात सिस्टम (जैसे Alt+Tab), टर्मिनल और दोहरे शॉर्टकट अस्वीकार होते हैं; सभी बाहरी शॉर्टकट का पता '
        'नहीं लगाया जा सकता। पहचाने गए पासवर्ड/इंटरैक्शन प्रॉम्प्ट और पूर्ण-स्क्रीन VT प्रोग्राम को प्राथमिकता है। लागू करें या OK सहेजता '
        'है; रद्द करने पर लागू न किए बदलाव हटते हैं। पिछला/अगला टैब सक्रिय पैनल में चक्रीय रूप से बदलता है। कोई वैश्विक शॉर्टकट नहीं।'),
 'it': ('Scorciatoie da tastiera…|Scheda precedente|Scheda successiva|Ripristina predefiniti|Scorciatoia duplicata o riservata. Scegline '
        'un’altra.|Salvataggio non riuscito; assegnazioni precedenti mantenute.',
        'In Impostazioni → Scorciatoie da tastiera premi direttamente i tasti desiderati. F1–F12 con o senza Ctrl, Alt o Maiusc e '
        'Ctrl+PgUp/PgDown sono assegnabili se non riservati. Anche Guida (predefinito F1) e barra dei comandi rapidi (F8) sono '
        'configurabili. Cancella disabilita la scorciatoia. Le scorciatoie di sistema note (es. Alt+Tab), del terminale e duplicate sono '
        'rifiutate; non tutte quelle esterne sono rilevabili. Le richieste di password/interazione rilevate e i programmi VT a schermo '
        'intero hanno priorità. Applica o OK salva; Annulla scarta modifiche non applicate. Scheda precedente/successiva scorre il '
        'pannello attivo. Nessuna scorciatoia globale.'),
 'ja': ('キーボードショートカット…|前のタブ|次のタブ|既定の割り当てに戻す|ショートカットが重複または予約済みです。別の割り当てを選択してください。|保存に失敗しました。以前の割り当てを保持します。',
        '設定 → キーボードショートカットで希望のキーを直接押します。予約されていなければ F1–F12（Ctrl、Alt、Shift の有無を問わず）と Ctrl+PgUp/PgDown を割り当てられます。ヘルプ（既定 F1）とクイックコマンドバー（既定 '
        'F8）も設定できます。クリアで無効になります。既知のシステムキー（Alt+Tab など）、端末キー、重複は拒否されます。外部デスクトップのすべての割り当ては検出できません。検出されたパスワード・対話プロンプトと全画面 VT '
        'プログラムが優先されます。適用または OK で保存し、キャンセルで未適用の変更を破棄します。前/次のタブはアクティブペインを循環します。グローバルショートカットは登録しません。'),
 'ko': ('키보드 단축키…|이전 탭|다음 탭|기본값 복원|중복되거나 예약된 단축키입니다. 다른 조합을 선택하세요.|저장 실패; 이전 설정을 유지합니다.',
        '설정 → 키보드 단축키에서 원하는 키를 직접 누릅니다. 예약되지 않은 F1–F12(Ctrl, Alt, Shift 포함 또는 미포함)와 Ctrl+PgUp/PgDown을 지정할 수 있습니다. 도움말(기본 F1)과 빠른 명령 막대(기본 '
        'F8)도 설정 가능합니다. 지우기는 단축키를 비활성화합니다. 알려진 시스템 단축키(예: Alt+Tab), 터미널 단축키 및 중복은 거부되며 외부 데스크톱 단축키는 모두 감지할 수 없습니다. 감지된 암호/상호작용 프롬프트와 전체 화면 '
        'VT 프로그램이 우선합니다. 적용 또는 OK로 저장하며 취소는 미적용 변경을 버립니다. 이전/다음 탭은 활성 패널에서 순환합니다. 전역 단축키는 없습니다.'),
 'nl': ('Sneltoetsen…|Vorig tabblad|Volgend tabblad|Standaardwaarden herstellen|Sneltoets dubbel of gereserveerd. Kies een andere.|Opslaan '
        'mislukt; vorige toewijzingen behouden.',
        'Druk in Instellingen → Sneltoetsen rechtstreeks op de gewenste toetsen. F1–F12 met of zonder Ctrl, Alt of Shift en '
        'Ctrl+PgUp/PgDown zijn toewijsbaar indien niet gereserveerd. Help (standaard F1) en de snelopdrachtbalk (F8) zijn ook instelbaar. '
        'Wissen schakelt een sneltoets uit. Bekende systeemsneltoetsen (zoals Alt+Tab), terminalsneltoetsen en duplicaten worden '
        'geweigerd; niet alle externe sneltoetsen zijn detecteerbaar. Gedetecteerde wachtwoord-/interactieprompts en VT-programma’s op '
        'volledig scherm krijgen voorrang. Toepassen of OK slaat op; Annuleren verwerpt niet-toegepaste wijzigingen. Vorige/volgende tab '
        'doorloopt het actieve paneel. Geen globale sneltoetsen.'),
 'pl': ('Skróty klawiaturowe…|Poprzednia karta|Następna karta|Przywróć ustawienia domyślne|Skrót zduplikowany lub zarezerwowany. Wybierz '
        'inny.|Zapis nie powiódł się; zachowano poprzednie przypisania.',
        'W Ustawienia → Skróty klawiaturowe naciśnij bezpośrednio wybrane klawisze. F1–F12 z Ctrl, Alt lub Shift albo bez nich oraz '
        'Ctrl+PgUp/PgDown można przypisać, jeśli nie są zarezerwowane. Pomoc (domyślnie F1) i pasek szybkich poleceń (F8) też są '
        'konfigurowalne. Wyczyść wyłącza skrót. Znane skróty systemowe (np. Alt+Tab), terminalowe i duplikaty są odrzucane; nie można '
        'wykryć wszystkich zewnętrznych. Wykryte monity hasła/interakcji i pełnoekranowe programy VT mają pierwszeństwo. Zastosuj lub OK '
        'zapisuje; Anuluj odrzuca niezastosowane zmiany. Poprzednia/następna karta przełącza cyklicznie aktywny panel. Bez globalnych '
        'skrótów.'),
 'ru': ('Сочетания клавиш…|Предыдущая вкладка|Следующая вкладка|Восстановить значения по умолчанию|Сочетание повторяется или '
        'зарезервировано. Выберите другое.|Не удалось сохранить; прежние назначения сохранены.',
        'В Настройки → Сочетания клавиш нажмите нужные клавиши напрямую. F1–F12 с Ctrl, Alt или Shift либо без них и Ctrl+PgUp/PgDown '
        'назначаются, если не зарезервированы. Справка (по умолчанию F1) и панель быстрых команд (F8) тоже настраиваются. Очистка '
        'отключает сочетание. Известные системные сочетания (например Alt+Tab), терминальные и дубликаты отклоняются; все внешние '
        'сочетания определить невозможно. Обнаруженные запросы пароля/взаимодействия и полноэкранные VT-программы имеют приоритет. '
        'Применить или OK сохраняет; Отмена отбрасывает неприменённые изменения. Предыдущая/следующая вкладка циклически переключает '
        'активную панель. Глобальных сочетаний нет.'),
 'sv': ('Kortkommandon…|Föregående flik|Nästa flik|Återställ standardinställningar|Kortkommandot är dubbelt eller reserverat. Välj ett '
        'annat.|Det gick inte att spara; tidigare tilldelningar behålls.',
        'Tryck direkt på önskade tangenter under Inställningar → Kortkommandon. F1–F12 med eller utan Ctrl, Alt eller Skift samt '
        'Ctrl+PgUp/PgDown kan tilldelas om de inte är reserverade. Hjälp (standard F1) och snabbkommandofältet (F8) kan också '
        'konfigureras. Rensa inaktiverar kortkommandot. Kända systemkortkommandon (t.ex. Alt+Tab), terminalkortkommandon och dubbletter '
        'avvisas; alla externa tilldelningar kan inte upptäckas. Upptäckta lösenords-/interaktionsfrågor och VT-program i helskärm har '
        'företräde. Verkställ eller OK sparar; Avbryt förkastar ej tillämpade ändringar. Föregående/nästa flik växlar cykliskt i aktiv '
        'panel. Inga globala kortkommandon.'),
 'th': ('แป้นพิมพ์ลัด…|แท็บก่อนหน้า|แท็บถัดไป|คืนค่าเริ่มต้น|แป้นลัดซ้ำหรือถูกสงวนไว้ โปรดเลือกใหม่|บันทึกไม่สำเร็จ คงการกำหนดเดิมไว้',
        'ในการตั้งค่า → แป้นพิมพ์ลัด ให้กดแป้นที่ต้องการโดยตรง สามารถกำหนด F1–F12 โดยมีหรือไม่มี Ctrl, Alt หรือ Shift และ Ctrl+PgUp/PgDown '
        'หากไม่ถูกสงวนไว้ ตั้งค่าความช่วยเหลือ (ค่าเริ่มต้น F1) และแถบคำสั่งด่วน (F8) ได้ด้วย ล้างเพื่อปิดแป้นลัด ปฏิเสธแป้นลัดระบบที่ทราบ '
        '(เช่น Alt+Tab) แป้นลัดเทอร์มินัล และรายการซ้ำ ไม่สามารถตรวจพบแป้นลัดภายนอกทั้งหมด พรอมต์รหัสผ่าน/โต้ตอบที่ตรวจพบและโปรแกรม VT '
        'เต็มจอมีสิทธิ์ก่อน นำไปใช้หรือ OK เพื่อบันทึก ยกเลิกจะละทิ้งการเปลี่ยนแปลงที่ยังไม่ใช้ แท็บก่อนหน้า/ถัดไปสลับวนในแผงที่ใช้งาน '
        'ไม่มีแป้นลัดทั่วระบบ'),
 'tr': ('Klavye kısayolları…|Önceki sekme|Sonraki sekme|Varsayılanları geri yükle|Kısayol yinelenmiş veya ayrılmış. Başka bir atama '
        'seçin.|Kaydedilemedi; önceki atamalar korundu.',
        'Ayarlar → Klavye kısayolları altında istediğiniz tuşlara doğrudan basın. Ayrılmamışsa Ctrl, Alt veya Shift ile ya da bunlar '
        'olmadan F1–F12 ve Ctrl+PgUp/PgDown atanabilir. Yardım (varsayılan F1) ve hızlı komut çubuğu (F8) da yapılandırılabilir. Temizle '
        'kısayolu devre dışı bırakır. Bilinen sistem kısayolları (örn. Alt+Tab), terminal kısayolları ve yinelenenler reddedilir; tüm '
        'harici kısayollar algılanamaz. Algılanan parola/etkileşim istemleri ve tam ekran VT programları önceliklidir. Uygula veya OK '
        'kaydeder; İptal uygulanmamış değişiklikleri atar. Önceki/sonraki sekme etkin panelde döngüsel geçiş yapar. Genel kısayol yoktur.'),
 'uk': ('Клавіатурні скорочення…|Попередня вкладка|Наступна вкладка|Відновити типові значення|Скорочення дублюється або зарезервоване. '
        'Виберіть інше.|Не вдалося зберегти; попередні призначення збережено.',
        'У Налаштування → Клавіатурні скорочення натисніть потрібні клавіші безпосередньо. F1–F12 з Ctrl, Alt чи Shift або без них та '
        'Ctrl+PgUp/PgDown можна призначати, якщо вони не зарезервовані. Довідка (типово F1) і панель швидких команд (F8) також '
        'налаштовуються. Очищення вимикає скорочення. Відомі системні скорочення (наприклад Alt+Tab), термінальні та дублікати '
        'відхиляються; усі зовнішні неможливо виявити. Виявлені запити пароля/взаємодії й повноекранні VT-програми мають пріоритет. '
        'Застосувати або OK зберігає; Скасувати відкидає незастосовані зміни. Попередня/наступна вкладка циклічно перемикає активну '
        'панель. Глобальних скорочень немає.'),
 'vi': ('Phím tắt…|Tab trước|Tab tiếp theo|Khôi phục mặc định|Phím tắt trùng hoặc đã được dành riêng. Chọn phím khác.|Lưu thất bại; giữ '
        'nguyên thiết lập trước.',
        'Trong Cài đặt → Phím tắt, nhấn trực tiếp tổ hợp mong muốn. F1–F12 có hoặc không có Ctrl, Alt hay Shift và Ctrl+PgUp/PgDown có thể '
        'gán nếu không được dành riêng. Trợ giúp (mặc định F1) và thanh lệnh nhanh (F8) cũng có thể cấu hình. Xóa sẽ tắt phím tắt. Phím '
        'tắt hệ thống đã biết (ví dụ Alt+Tab), terminal và trùng lặp bị từ chối; không thể phát hiện mọi phím tắt bên ngoài. Lời nhắc mật '
        'khẩu/tương tác được phát hiện và chương trình VT toàn màn hình được ưu tiên. Áp dụng hoặc OK lưu; Hủy bỏ thay đổi chưa áp dụng. '
        'Tab trước/tiếp theo chuyển tuần hoàn trong khung đang hoạt động. Không có phím tắt toàn cục.'),
 'zh': ('键盘快捷键…|上一个标签页|下一个标签页|恢复默认设置|快捷键重复或已保留。请选择其他组合。|保存失败；保留原有分配。',
        '在设置 → 键盘快捷键中直接按下所需按键。未被保留的 F1–F12（可带 Ctrl、Alt 或 Shift）和 Ctrl+PgUp/PgDown 均可分配。帮助（默认 F1）和快捷命令栏（默认 F8）也可配置。清除可禁用快捷键。已知系统快捷键（如 '
        'Alt+Tab）、终端快捷键和重复分配会被拒绝；无法检测所有外部桌面快捷键。检测到的密码/交互提示和 VT 全屏程序优先。应用或 OK 保存，取消丢弃未应用的更改。上一/下一标签页在当前活动窗格内循环切换。不注册全局快捷键。')}
