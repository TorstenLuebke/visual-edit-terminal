"""Explorer label and explicit-update guidance for all supported locales."""

EXPLORER_ROWS = {'de': ('In ShellDeck öffnen',
        'Die Beschriftung des Explorer-Eintrags entspricht nicht der gewählten Sprache. Installiere den Eintrag '
        'erneut, um sie zu aktualisieren.',
        'Bei ausdrücklicher Installation des Explorer-Eintrags in ShellDeck wird dessen Beschriftung in der '
        'gewählten Oberflächensprache gespeichert. Für ältere oder vom Installer angelegte Einträge installiere '
        'den Eintrag in ShellDeck erneut und wähle dabei den gewünschten Laufwerksumfang. Ein Sprachwechsel '
        'allein ändert die Registry nicht.'),
 'en': ('Open in ShellDeck',
        'The Explorer entry label does not match the selected language. Reinstall the entry to update it.',
        'When you explicitly install the Explorer entry in ShellDeck, its label is stored in the selected '
        'interface language. For older entries or entries created by the installer, reinstall the entry in '
        'ShellDeck and select the desired drive option. Changing language alone does not modify the registry.'),
 'ar': ('فتح في ShellDeck',
        'لا تتطابق تسمية عنصر المستكشف مع اللغة المختارة. أعد تثبيت العنصر لتحديثها.',
        'عند تثبيت عنصر المستكشف صراحةً من ShellDeck، تُحفظ تسميته بلغة الواجهة المختارة. للعناصر القديمة أو التي '
        'أنشأها برنامج التثبيت، أعد تثبيت العنصر من ShellDeck واختر خيار محركات الأقراص المطلوب. تغيير اللغة وحده '
        'لا يعدّل سجل النظام.'),
 'br': ('Abrir no ShellDeck',
        'O rótulo da entrada do Explorador não corresponde ao idioma selecionado. Reinstale a entrada para '
        'atualizá-lo.',
        'Ao instalar explicitamente a entrada do Explorador no ShellDeck, seu rótulo é salvo no idioma '
        'selecionado da interface. Para entradas antigas ou criadas pelo instalador, reinstale a entrada no '
        'ShellDeck e selecione a opção de unidades desejada. Alterar apenas o idioma não modifica o Registro.'),
 'cs': ('Otevřít v ShellDecku',
        'Popisek položky Průzkumníka neodpovídá zvolenému jazyku. Aktualizujte jej opětovnou instalací položky.',
        'Při výslovné instalaci položky Průzkumníka v ShellDecku se její popisek uloží ve zvoleném jazyce '
        'rozhraní. U starších položek nebo položek vytvořených instalačním programem položku znovu nainstalujte v '
        'ShellDecku a zvolte požadovanou možnost jednotek. Samotná změna jazyka registr nemění.'),
 'el': ('Άνοιγμα στο ShellDeck',
        'Η ετικέτα της καταχώρισης της Εξερεύνησης δεν αντιστοιχεί στην επιλεγμένη γλώσσα. Επανεγκαταστήστε την '
        'καταχώριση για να την ενημερώσετε.',
        'Κατά τη ρητή εγκατάσταση της καταχώρισης της Εξερεύνησης στο ShellDeck, η ετικέτα αποθηκεύεται στην '
        'επιλεγμένη γλώσσα διεπαφής. Για παλιές καταχωρίσεις ή καταχωρίσεις του προγράμματος εγκατάστασης, '
        'επανεγκαταστήστε την καταχώριση στο ShellDeck και επιλέξτε την επιθυμητή επιλογή μονάδων δίσκου. Η '
        'αλλαγή γλώσσας από μόνη της δεν τροποποιεί το μητρώο.'),
 'es': ('Abrir en ShellDeck',
        'La etiqueta de la entrada del Explorador no coincide con el idioma seleccionado. Vuelve a instalar la '
        'entrada para actualizarla.',
        'Al instalar explícitamente la entrada del Explorador en ShellDeck, su etiqueta se guarda en el idioma '
        'seleccionado de la interfaz. Para entradas antiguas o creadas por el instalador, vuelve a instalar la '
        'entrada en ShellDeck y selecciona la opción de unidades deseada. Cambiar solo el idioma no modifica el '
        'Registro.'),
 'fa': ('باز کردن در ShellDeck',
        'عنوان ورودی کاوشگر با زبان انتخاب\u200cشده مطابقت ندارد. برای به\u200cروزرسانی آن، ورودی را دوباره نصب '
        'کنید.',
        'هنگام نصب صریح ورودی کاوشگر در ShellDeck، عنوان آن به زبان انتخاب\u200cشدهٔ رابط ذخیره می\u200cشود. برای '
        'ورودی\u200cهای قدیمی یا ایجادشده توسط نصب\u200cکننده، ورودی را دوباره در ShellDeck نصب کنید و گزینهٔ '
        'درایوهای موردنظر را انتخاب کنید. تغییر زبان به\u200cتنهایی رجیستری را تغییر نمی\u200cدهد.'),
 'fr': ('Ouvrir dans ShellDeck',
        'Le libellé de l’entrée de l’Explorateur ne correspond pas à la langue choisie. Réinstallez l’entrée pour '
        'le mettre à jour.',
        'Lorsque vous installez explicitement l’entrée de l’Explorateur dans ShellDeck, son libellé est '
        'enregistré dans la langue choisie de l’interface. Pour les anciennes entrées ou celles créées par '
        'l’installeur, réinstallez l’entrée dans ShellDeck et sélectionnez l’option souhaitée pour les lecteurs. '
        'Un simple changement de langue ne modifie pas le registre.'),
 'hi': ('ShellDeck में खोलें',
        'Explorer प्रविष्टि का लेबल चुनी गई भाषा से मेल नहीं खाता। इसे अपडेट करने के लिए प्रविष्टि दोबारा इंस्टॉल '
        'करें।',
        'ShellDeck में Explorer प्रविष्टि को स्पष्ट रूप से इंस्टॉल करने पर उसका लेबल चुनी गई इंटरफ़ेस भाषा में '
        'सहेजा जाता है। पुरानी या इंस्टॉलर द्वारा बनाई गई प्रविष्टियों के लिए ShellDeck में प्रविष्टि दोबारा '
        'इंस्टॉल करें और ड्राइव का इच्छित विकल्प चुनें। केवल भाषा बदलने से रजिस्ट्री नहीं बदलती।'),
 'it': ('Apri in ShellDeck',
        'L’etichetta della voce di Esplora file non corrisponde alla lingua selezionata. Reinstalla la voce per '
        'aggiornarla.',
        'Quando installi esplicitamente la voce di Esplora file in ShellDeck, la sua etichetta viene salvata '
        'nella lingua selezionata dell’interfaccia. Per le voci precedenti o create dal programma di '
        'installazione, reinstalla la voce in ShellDeck e seleziona l’opzione desiderata per le unità. Il solo '
        'cambio di lingua non modifica il registro.'),
 'ja': ('ShellDeck で開く',
        'エクスプローラー項目のラベルが選択した言語と一致しません。項目を再インストールして更新してください。',
        'ShellDeck でエクスプローラー項目を明示的にインストールすると、ラベルは選択した表示言語で保存されます。以前の項目やインストーラーが作成した項目は、ShellDeck '
        'で再インストールし、必要なドライブのオプションを選択してください。言語を変更するだけではレジストリは変更されません。'),
 'ko': ('ShellDeck에서 열기',
        '탐색기 항목의 레이블이 선택한 언어와 일치하지 않습니다. 항목을 다시 설치하여 업데이트하세요.',
        'ShellDeck에서 탐색기 항목을 명시적으로 설치하면 레이블이 선택한 인터페이스 언어로 저장됩니다. 이전 항목이나 설치 프로그램에서 만든 항목은 ShellDeck에서 다시 설치하고 '
        '원하는 드라이브 옵션을 선택하세요. 언어 변경만으로는 레지스트리가 변경되지 않습니다.'),
 'nl': ('Openen in ShellDeck',
        'Het label van de Verkenner-vermelding komt niet overeen met de gekozen taal. Installeer de vermelding '
        'opnieuw om het bij te werken.',
        'Wanneer je de Verkenner-vermelding expliciet in ShellDeck installeert, wordt het label in de gekozen '
        'interfacetaal opgeslagen. Installeer oudere vermeldingen of vermeldingen van het installatieprogramma '
        'opnieuw in ShellDeck en selecteer de gewenste stationsoptie. Alleen de taal wijzigen verandert het '
        'register niet.'),
 'pl': ('Otwórz w ShellDeck',
        'Etykieta wpisu Eksploratora nie odpowiada wybranemu językowi. Zainstaluj wpis ponownie, aby ją '
        'zaktualizować.',
        'Przy jawnej instalacji wpisu Eksploratora w ShellDeck jego etykieta jest zapisywana w wybranym języku '
        'interfejsu. Starsze wpisy lub wpisy utworzone przez instalator zainstaluj ponownie w ShellDeck i wybierz '
        'odpowiednią opcję dysków. Sama zmiana języka nie modyfikuje rejestru.'),
 'ru': ('Открыть в ShellDeck',
        'Название пункта Проводника не соответствует выбранному языку. Переустановите пункт, чтобы обновить его.',
        'При явной установке пункта Проводника в ShellDeck его название сохраняется на выбранном языке '
        'интерфейса. Старые пункты или пункты, созданные установщиком, переустановите в ShellDeck и выберите '
        'нужный параметр дисков. Смена языка сама по себе не изменяет реестр.'),
 'sv': ('Öppna i ShellDeck',
        'Utforskarpostens etikett motsvarar inte det valda språket. Installera om posten för att uppdatera den.',
        'När du uttryckligen installerar Utforskarposten i ShellDeck sparas dess etikett på det valda '
        'gränssnittsspråket. Installera om äldre poster eller poster som skapats av installationsprogrammet i '
        'ShellDeck och välj önskat alternativ för enheter. Enbart språkbyte ändrar inte registret.'),
 'th': ('เปิดใน ShellDeck',
        'ป้ายชื่อรายการ Explorer ไม่ตรงกับภาษาที่เลือก ให้ติดตั้งรายการอีกครั้งเพื่ออัปเดต',
        'เมื่อติดตั้งรายการ Explorer อย่างชัดเจนจาก ShellDeck ป้ายชื่อจะถูกบันทึกในภาษาของส่วนติดต่อที่เลือก '
        'สำหรับรายการเก่าหรือรายการที่สร้างโดยโปรแกรมติดตั้ง ให้ติดตั้งรายการอีกครั้งใน ShellDeck '
        'และเลือกตัวเลือกไดรฟ์ที่ต้องการ การเปลี่ยนภาษาเพียงอย่างเดียวไม่แก้ไขรีจิสทรี'),
 'tr': ('ShellDeck ile aç',
        'Dosya Gezgini girdisinin etiketi seçilen dille eşleşmiyor. Güncellemek için girdiyi yeniden yükleyin.',
        'Dosya Gezgini girdisini ShellDeck içinde açıkça yüklediğinizde etiketi seçilen arayüz dilinde '
        'kaydedilir. Eski girdiler veya yükleyicinin oluşturduğu girdiler için girdiyi ShellDeck içinde yeniden '
        'yükleyin ve istediğiniz sürücü seçeneğini belirleyin. Yalnızca dili değiştirmek kayıt defterini '
        'değiştirmez.'),
 'uk': ('Відкрити в ShellDeck',
        'Назва пункту Провідника не відповідає вибраній мові. Перевстановіть пункт, щоб оновити її.',
        'Під час явного встановлення пункту Провідника в ShellDeck його назва зберігається вибраною мовою '
        'інтерфейсу. Старі пункти або пункти, створені інсталятором, перевстановіть у ShellDeck і виберіть '
        'потрібний параметр дисків. Сама зміна мови не змінює реєстр.'),
 'vi': ('Mở trong ShellDeck',
        'Nhãn mục Explorer không khớp với ngôn ngữ đã chọn. Hãy cài đặt lại mục để cập nhật nhãn.',
        'Khi chủ động cài đặt mục Explorer trong ShellDeck, nhãn được lưu bằng ngôn ngữ giao diện đã chọn. Với '
        'các mục cũ hoặc do trình cài đặt tạo, hãy cài đặt lại mục trong ShellDeck và chọn tùy chọn ổ đĩa mong '
        'muốn. Chỉ đổi ngôn ngữ sẽ không sửa đổi Registry.'),
 'zh': ('在 ShellDeck 中打开',
        '资源管理器条目的标签与所选语言不一致。请重新安装该条目以更新标签。',
        '在 ShellDeck 中明确安装资源管理器条目时，标签将以所选界面语言保存。对于旧条目或安装程序创建的条目，请在 ShellDeck 中重新安装该条目并选择所需的驱动器选项。仅切换语言不会修改注册表。')}
