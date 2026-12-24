"""Complete chapter translations bound to German source digests.

Entries contain a title and an entire body in the original help markup.
"""
CHAPTERS = {'befehlspalette': ('864170b66e3a36c9329eb1d08075db6f5f2ac82c7fd618f954d949eb604a76b8',
                    {'en': ('Command palette',
                            '- Ctrl+Shift+P opens the command palette.\n'
                            '- Filter actions by search text, for example tab, backend, path, profile, workspace, '
                            'Ollama, system prompt, output or search.\n'
                            '- Saved paths, profiles and workspaces appear automatically as actions.'),
                     'ar': ('لوحة الأوامر',
                            '- يفتح Ctrl+Shift+P لوحة الأوامر.\n'
                            '- يمكن تصفية الإجراءات بنص البحث، مثل علامة تبويب أو خلفية تشغيل أو مسار أو ملف تعريف أو '
                            'مساحة عمل أو Ollama أو موجه النظام أو المخرجات أو البحث.\n'
                            '- تظهر المسارات وملفات التعريف ومساحات العمل المحفوظة تلقائيًا كإجراءات.'),
                     'br': ('Paleta de comandos',
                            '- Ctrl+Shift+P abre a paleta de comandos.\n'
                            '- Filtre as ações por texto de pesquisa, por exemplo aba, backend, caminho, perfil, '
                            'espaço de trabalho, Ollama, prompt do sistema, saída ou pesquisa.\n'
                            '- Caminhos, perfis e espaços de trabalho salvos aparecem automaticamente como ações.'),
                     'cs': ('Paleta příkazů',
                            '- Ctrl+Shift+P otevře paletu příkazů.\n'
                            '- Akce lze filtrovat hledaným textem, například karta, backend, cesta, profil, pracovní '
                            'prostor, Ollama, systémový prompt, výstup nebo hledání.\n'
                            '- Uložené cesty, profily a pracovní prostory se automaticky zobrazují jako akce.'),
                     'el': ('Παλέτα εντολών',
                            '- Το Ctrl+Shift+P ανοίγει την παλέτα εντολών.\n'
                            '- Οι ενέργειες φιλτράρονται με κείμενο αναζήτησης, π.χ. καρτέλα, backend, διαδρομή, '
                            'προφίλ, χώρος εργασίας, Ollama, προτροπή συστήματος, έξοδος ή αναζήτηση.\n'
                            '- Οι αποθηκευμένες διαδρομές, τα προφίλ και οι χώροι εργασίας εμφανίζονται αυτόματα ως '
                            'ενέργειες.'),
                     'es': ('Paleta de comandos',
                            '- Ctrl+Shift+P abre la paleta de comandos.\n'
                            '- Filtra las acciones mediante texto de búsqueda, por ejemplo pestaña, backend, ruta, '
                            'perfil, espacio de trabajo, Ollama, prompt del sistema, salida o búsqueda.\n'
                            '- Las rutas, los perfiles y los espacios de trabajo guardados aparecen automáticamente '
                            'como acciones.'),
                     'fa': ('پالت فرمان\u200cها',
                            '- کلیدهای Ctrl+Shift+P پالت فرمان\u200cها را باز می\u200cکنند.\n'
                            '- عملیات را با متن جستجو فیلتر کنید؛ برای نمونه زبانه، بک\u200cاند، مسیر، نمایه، فضای '
                            'کاری، Ollama، پرامپت سیستم، خروجی یا جستجو.\n'
                            '- مسیرها، نمایه\u200cها و فضاهای کاری ذخیره\u200cشده به\u200cطور خودکار به صورت عملیات '
                            'ظاهر می\u200cشوند.'),
                     'fr': ('Palette de commandes',
                            '- Ctrl+Shift+P ouvre la palette de commandes.\n'
                            '- Filtrez les actions par un texte de recherche, par exemple onglet, backend, chemin, '
                            'profil, espace de travail, Ollama, prompt système, sortie ou recherche.\n'
                            '- Les chemins, profils et espaces de travail enregistrés apparaissent automatiquement '
                            'comme actions.'),
                     'hi': ('कमांड पैलेट',
                            '- Ctrl+Shift+P कमांड पैलेट खोलता है।\n'
                            '- खोज पाठ से क्रियाएँ फ़िल्टर करें, जैसे टैब, बैकएंड, पथ, प्रोफ़ाइल, कार्यक्षेत्र, '
                            'Ollama, सिस्टम प्रॉम्प्ट, आउटपुट या खोज।\n'
                            '- सहेजे गए पथ, प्रोफ़ाइल और कार्यक्षेत्र स्वचालित रूप से क्रियाओं के रूप में दिखाई देते '
                            'हैं।'),
                     'it': ('Tavolozza dei comandi',
                            '- Ctrl+Shift+P apre la tavolozza dei comandi.\n'
                            '- Filtra le azioni tramite il testo di ricerca, ad esempio scheda, backend, percorso, '
                            'profilo, spazio di lavoro, Ollama, prompt di sistema, output o ricerca.\n'
                            '- Percorsi, profili e spazi di lavoro salvati appaiono automaticamente come azioni.'),
                     'ja': ('コマンドパレット',
                            '- Ctrl+Shift+P でコマンドパレットを開きます。\n'
                            '- 検索文字列で操作を絞り込めます。例：タブ、バックエンド、パス、プロファイル、ワークスペース、Ollama、システムプロンプト、出力、検索。\n'
                            '- 保存済みのパス、プロファイル、ワークスペースは自動的に操作として表示されます。'),
                     'ko': ('명령 팔레트',
                            '- Ctrl+Shift+P로 명령 팔레트를 엽니다.\n'
                            '- 검색어로 작업을 필터링할 수 있습니다. 예: 탭, 백엔드, 경로, 프로필, 작업 공간, Ollama, 시스템 프롬프트, 출력 또는 검색.\n'
                            '- 저장한 경로, 프로필, 작업 공간은 자동으로 작업으로 표시됩니다.'),
                     'nl': ('Opdrachtenpalet',
                            '- Ctrl+Shift+P opent het opdrachtenpalet.\n'
                            '- Filter acties met een zoektekst, bijvoorbeeld tabblad, backend, pad, profiel, '
                            'werkruimte, Ollama, systeemprompt, uitvoer of zoeken.\n'
                            '- Opgeslagen paden, profielen en werkruimten verschijnen automatisch als acties.'),
                     'pl': ('Paleta poleceń',
                            '- Ctrl+Shift+P otwiera paletę poleceń.\n'
                            '- Filtruj akcje według tekstu wyszukiwania, np. karta, backend, ścieżka, profil, obszar '
                            'roboczy, Ollama, prompt systemowy, wyjście lub wyszukiwanie.\n'
                            '- Zapisane ścieżki, profile i obszary robocze automatycznie pojawiają się jako akcje.'),
                     'ru': ('Палитра команд',
                            '- Ctrl+Shift+P открывает палитру команд.\n'
                            '- Действия можно фильтровать по поисковому тексту, например вкладка, бэкенд, путь, '
                            'профиль, рабочее пространство, Ollama, системный промпт, вывод или поиск.\n'
                            '- Сохранённые пути, профили и рабочие пространства автоматически отображаются как '
                            'действия.'),
                     'sv': ('Kommandopalett',
                            '- Ctrl+Shift+P öppnar kommandopaletten.\n'
                            '- Filtrera åtgärder med söktext, till exempel flik, backend, sökväg, profil, arbetsyta, '
                            'Ollama, systemprompt, utdata eller sökning.\n'
                            '- Sparade sökvägar, profiler och arbetsytor visas automatiskt som åtgärder.'),
                     'th': ('ชุดคำสั่ง',
                            '- Ctrl+Shift+P เปิดชุดคำสั่ง\n'
                            '- กรองการดำเนินการด้วยข้อความค้นหา เช่น แท็บ แบ็กเอนด์ พาธ โปรไฟล์ พื้นที่ทำงาน Ollama '
                            'พรอมต์ระบบ เอาต์พุต หรือการค้นหา\n'
                            '- พาธ โปรไฟล์ และพื้นที่ทำงานที่บันทึกไว้จะปรากฏเป็นการดำเนินการโดยอัตโนมัติ'),
                     'tr': ('Komut paleti',
                            '- Ctrl+Shift+P komut paletini açar.\n'
                            '- Sekme, arka uç, yol, profil, çalışma alanı, Ollama, sistem istemi, çıktı veya arama '
                            'gibi metinlerle eylemleri filtreleyin.\n'
                            '- Kaydedilen yollar, profiller ve çalışma alanları otomatik olarak eylemler şeklinde '
                            'görünür.'),
                     'uk': ('Палітра команд',
                            '- Ctrl+Shift+P відкриває палітру команд.\n'
                            '- Дії можна фільтрувати за пошуковим текстом, наприклад вкладка, бекенд, шлях, профіль, '
                            'робочий простір, Ollama, системний промпт, виведення або пошук.\n'
                            '- Збережені шляхи, профілі й робочі простори автоматично відображаються як дії.'),
                     'vi': ('Bảng lệnh',
                            '- Ctrl+Shift+P mở bảng lệnh.\n'
                            '- Lọc các thao tác bằng văn bản tìm kiếm, chẳng hạn thẻ, backend, đường dẫn, hồ sơ, không '
                            'gian làm việc, Ollama, lời nhắc hệ thống, đầu ra hoặc tìm kiếm.\n'
                            '- Các đường dẫn, hồ sơ và không gian làm việc đã lưu tự động xuất hiện dưới dạng thao '
                            'tác.'),
                     'zh': ('命令面板',
                            '- Ctrl+Shift+P 打开命令面板。\n'
                            '- 可按搜索文本筛选操作，例如标签页、后端、路径、配置文件、工作区、Ollama、系统提示词、输出或搜索。\n'
                            '- 已保存的路径、配置文件和工作区会自动显示为操作。')}),
 'virtuelle-umgebungen-und-restore': ('477b07034b22da69115f09cc53104d6356906d31b915d393cfc868a75cf4c73e',
                                      {'en': ('Virtual environments and restore',
                                              '- ShellDeck attempts to remember working directories and Python virtual '
                                              'environments.\n'
                                              '- Workspaces store restore commands and venv paths for each tab.\n'
                                              '- When loading a workspace, a recognized activation command can be '
                                              'executed again.\n'
                                              '- The feature is deliberately general and depends on the backend and '
                                              'the visible shell prompt.'),
                                       'ar': ('البيئات الافتراضية والاستعادة',
                                              '- يحاول ShellDeck تذكر مجلدات العمل وبيئات Python الافتراضية.\n'
                                              '- تُحفظ أوامر الاستعادة ومسارات venv لكل علامة تبويب في مساحات العمل.\n'
                                              '- عند تحميل مساحة عمل يمكن تنفيذ أمر تنشيط تم التعرف عليه مرة أخرى.\n'
                                              '- صُممت الميزة لتكون عامة وتعتمد على خلفية التشغيل وموجه الصدفة '
                                              'الظاهر.'),
                                       'br': ('Ambientes virtuais e restauração',
                                              '- O ShellDeck tenta lembrar os diretórios de trabalho e os ambientes '
                                              'virtuais do Python.\n'
                                              '- Os espaços de trabalho armazenam os comandos de restauração e os '
                                              'caminhos de venv por aba.\n'
                                              '- Ao carregar um espaço de trabalho, um comando de ativação reconhecido '
                                              'pode ser executado novamente.\n'
                                              '- A função é deliberadamente genérica e depende do backend e do prompt '
                                              'visível do shell.'),
                                       'cs': ('Virtuální prostředí a obnovení',
                                              '- ShellDeck se snaží zapamatovat pracovní adresáře a virtuální '
                                              'prostředí Pythonu.\n'
                                              '- Pracovní prostory ukládají příkazy pro obnovení a cesty venv pro '
                                              'každou kartu.\n'
                                              '- Při načtení pracovního prostoru lze rozpoznaný aktivační příkaz znovu '
                                              'spustit.\n'
                                              '- Funkce je záměrně obecná a závisí na backendu a viditelném promptu '
                                              'shellu.'),
                                       'el': ('Εικονικά περιβάλλοντα και επαναφορά',
                                              '- Το ShellDeck προσπαθεί να θυμάται τους καταλόγους εργασίας και τα '
                                              'εικονικά περιβάλλοντα Python.\n'
                                              '- Οι χώροι εργασίας αποθηκεύουν εντολές επαναφοράς και διαδρομές venv '
                                              'ανά καρτέλα.\n'
                                              '- Κατά τη φόρτωση χώρου εργασίας μπορεί να εκτελεστεί ξανά μια '
                                              'αναγνωρισμένη εντολή ενεργοποίησης.\n'
                                              '- Η λειτουργία είναι σκόπιμα γενική και εξαρτάται από το backend και '
                                              'την ορατή προτροπή του κελύφους.'),
                                       'es': ('Entornos virtuales y restauración',
                                              '- ShellDeck intenta recordar los directorios de trabajo y los entornos '
                                              'virtuales de Python.\n'
                                              '- Los espacios de trabajo guardan los comandos de restauración y las '
                                              'rutas de venv por pestaña.\n'
                                              '- Al cargar un espacio de trabajo se puede volver a ejecutar un comando '
                                              'de activación reconocido.\n'
                                              '- La función es deliberadamente general y depende del backend y del '
                                              'prompt visible de la shell.'),
                                       'fa': ('محیط\u200cهای مجازی و بازیابی',
                                              '- ShellDeck تلاش می\u200cکند پوشه\u200cهای کاری و محیط\u200cهای مجازی '
                                              'Python را به خاطر بسپارد.\n'
                                              '- فضاهای کاری فرمان\u200cهای بازیابی و مسیرهای venv را برای هر زبانه '
                                              'ذخیره می\u200cکنند.\n'
                                              '- هنگام بارگذاری فضای کاری، فرمان فعال\u200cسازی شناسایی\u200cشده '
                                              'می\u200cتواند دوباره اجرا شود.\n'
                                              '- این قابلیت عمداً عمومی است و به بک\u200cاند و اعلان قابل مشاهده پوسته '
                                              'بستگی دارد.'),
                                       'fr': ('Environnements virtuels et restauration',
                                              '- ShellDeck tente de mémoriser les répertoires de travail et les '
                                              'environnements virtuels Python.\n'
                                              '- Les espaces de travail enregistrent les commandes de restauration et '
                                              'les chemins venv pour chaque onglet.\n'
                                              '- Lors du chargement d’un espace de travail, une commande d’activation '
                                              'reconnue peut être exécutée à nouveau.\n'
                                              '- La fonction est volontairement générale et dépend du backend et de '
                                              'l’invite visible du shell.'),
                                       'hi': ('वर्चुअल वातावरण और पुनर्स्थापना',
                                              '- ShellDeck कार्य निर्देशिकाएँ और Python के वर्चुअल वातावरण याद रखने का '
                                              'प्रयास करता है।\n'
                                              '- कार्यस्थानों में हर टैब के पुनर्स्थापना कमांड और venv पथ सहेजे जाते '
                                              'हैं।\n'
                                              '- कार्यस्थान लोड करते समय पहचाना गया सक्रियण कमांड फिर चलाया जा सकता '
                                              'है।\n'
                                              '- यह सुविधा जानबूझकर सामान्य रखी गई है और बैकएंड तथा दिखाई देने वाले '
                                              'शेल प्रॉम्प्ट पर निर्भर करती है।'),
                                       'it': ('Ambienti virtuali e ripristino',
                                              '- ShellDeck tenta di ricordare le directory di lavoro e gli ambienti '
                                              'virtuali Python.\n'
                                              '- Gli spazi di lavoro salvano i comandi di ripristino e i percorsi venv '
                                              'per ogni scheda.\n'
                                              '- Caricando uno spazio di lavoro, un comando di attivazione '
                                              'riconosciuto può essere eseguito nuovamente.\n'
                                              '- La funzione è volutamente generale e dipende dal backend e dal prompt '
                                              'visibile della shell.'),
                                       'ja': ('仮想環境と復元',
                                              '- ShellDeck は作業ディレクトリと Python 仮想環境の記憶を試みます。\n'
                                              '- ワークスペースではタブごとに復元コマンドと venv のパスが保存されます。\n'
                                              '- ワークスペースの読み込み時に、認識された有効化コマンドを再実行できる場合があります。\n'
                                              '- この機能は汎用的に設計されており、バックエンドと表示されているシェルプロンプトに依存します。'),
                                       'ko': ('가상 환경과 복원',
                                              '- ShellDeck은 작업 디렉터리와 Python 가상 환경을 기억하려고 시도합니다.\n'
                                              '- 작업 공간은 탭마다 복원 명령과 venv 경로를 저장합니다.\n'
                                              '- 작업 공간을 불러올 때 인식된 활성화 명령을 다시 실행할 수 있습니다.\n'
                                              '- 이 기능은 의도적으로 범용으로 설계되었으며 백엔드와 화면에 보이는 셸 프롬프트에 따라 달라집니다.'),
                                       'nl': ('Virtuele omgevingen en herstel',
                                              '- ShellDeck probeert werkmappen en virtuele Python-omgevingen te '
                                              'onthouden.\n'
                                              '- Werkruimten slaan per tabblad herstelopdrachten en venv-paden op.\n'
                                              '- Bij het laden van een werkruimte kan een herkende activeringsopdracht '
                                              'opnieuw worden uitgevoerd.\n'
                                              '- De functie is bewust algemeen gehouden en hangt af van de backend en '
                                              'de zichtbare shellprompt.'),
                                       'pl': ('Środowiska wirtualne i przywracanie',
                                              '- ShellDeck próbuje zapamiętać katalogi robocze i wirtualne środowiska '
                                              'Pythona.\n'
                                              '- Obszary robocze zapisują polecenia przywracania i ścieżki venv dla '
                                              'każdej karty.\n'
                                              '- Podczas ładowania obszaru roboczego rozpoznane polecenie aktywacji '
                                              'może zostać wykonane ponownie.\n'
                                              '- Funkcja jest celowo ogólna i zależy od backendu oraz widocznego znaku '
                                              'zachęty powłoki.'),
                                       'ru': ('Виртуальные окружения и восстановление',
                                              '- ShellDeck пытается запоминать рабочие каталоги и виртуальные '
                                              'окружения Python.\n'
                                              '- В рабочих пространствах для каждой вкладки сохраняются команды '
                                              'восстановления и пути venv.\n'
                                              '- При загрузке рабочего пространства распознанная команда активации '
                                              'может выполняться повторно.\n'
                                              '- Функция намеренно универсальна и зависит от бэкенда и видимого '
                                              'приглашения оболочки.'),
                                       'sv': ('Virtuella miljöer och återställning',
                                              '- ShellDeck försöker komma ihåg arbetskataloger och virtuella '
                                              'Python-miljöer.\n'
                                              '- Arbetsytor sparar återställningskommandon och venv-sökvägar per '
                                              'flik.\n'
                                              '- När en arbetsyta läses in kan ett identifierat aktiveringskommando '
                                              'köras igen.\n'
                                              '- Funktionen är avsiktligt generell och beror på backend och den '
                                              'synliga skalprompten.'),
                                       'th': ('สภาพแวดล้อมเสมือนและการกู้คืน',
                                              '- ShellDeck พยายามจดจำไดเรกทอรีทำงานและสภาพแวดล้อมเสมือนของ Python\n'
                                              '- พื้นที่ทำงานจะบันทึกคำสั่งกู้คืนและพาธ venv แยกตามแท็บ\n'
                                              '- เมื่อโหลดพื้นที่ทำงาน '
                                              'สามารถเรียกใช้คำสั่งเปิดใช้งานที่ตรวจพบได้อีกครั้ง\n'
                                              '- '
                                              'ฟังก์ชันนี้ออกแบบให้ใช้ได้ทั่วไปและขึ้นอยู่กับแบ็กเอนด์กับพรอมต์เชลล์ที่มองเห็น'),
                                       'tr': ('Sanal ortamlar ve geri yükleme',
                                              '- ShellDeck çalışma dizinlerini ve Python sanal ortamlarını hatırlamaya '
                                              'çalışır.\n'
                                              '- Çalışma alanları her sekme için geri yükleme komutlarını ve venv '
                                              'yollarını saklar.\n'
                                              '- Bir çalışma alanı yüklenirken tanınan etkinleştirme komutu yeniden '
                                              'çalıştırılabilir.\n'
                                              '- Bu özellik bilinçli olarak genel tutulmuştur; arka uca ve görünür '
                                              'kabuk istemine bağlıdır.'),
                                       'uk': ('Віртуальні середовища й відновлення',
                                              '- ShellDeck намагається запам’ятовувати робочі каталоги та віртуальні '
                                              'середовища Python.\n'
                                              '- Робочі простори зберігають команди відновлення та шляхи venv для '
                                              'кожної вкладки.\n'
                                              '- Під час завантаження робочого простору розпізнану команду активації '
                                              'можна виконати повторно.\n'
                                              '- Функція навмисно універсальна й залежить від бекенду та видимого '
                                              'запрошення оболонки.'),
                                       'vi': ('Môi trường ảo và khôi phục',
                                              '- ShellDeck cố gắng ghi nhớ thư mục làm việc và môi trường ảo Python.\n'
                                              '- Không gian làm việc lưu các lệnh khôi phục và đường dẫn venv theo '
                                              'từng thẻ.\n'
                                              '- Khi tải không gian làm việc, một lệnh kích hoạt đã nhận diện có thể '
                                              'được thực thi lại.\n'
                                              '- Chức năng được thiết kế có tính tổng quát và phụ thuộc vào backend '
                                              'cũng như dấu nhắc shell hiển thị.'),
                                       'zh': ('虚拟环境和恢复',
                                              '- ShellDeck 尝试记住工作目录和 Python 虚拟环境。\n'
                                              '- 工作区为每个标签页保存恢复命令及 venv 路径。\n'
                                              '- 加载工作区时，可以重新执行已识别的激活命令。\n'
                                              '- 该功能有意采用通用设计，取决于后端及可见的 Shell 提示符。')}),
 'gespeicherte-daten': ('177e7e92df8ee616d663921e3e502714f6ae0321f5315d91e3b5546387fc2a4f',
                        {'en': ('Stored data',
                                '- General settings are stored through the application settings.\n'
                                '- Workspaces are also stored in a JSON file in the ShellDeckTerminal configuration '
                                'directory.\n'
                                '- The pre-command state is additionally stored robustly in pre_command.json.\n'
                                '- Stored data includes window state, theme, tabs, tab history, paths, profiles, '
                                'workspaces, AI menu state, pre-command visibility, activation and history.'),
                         'ar': ('البيانات المحفوظة',
                                '- تُحفظ الإعدادات العامة عبر إعدادات التطبيق.\n'
                                '- تُحفظ مساحات العمل أيضًا في ملف JSON في مجلد إعدادات ShellDeckTerminal.\n'
                                '- تُحفظ حالة الأمر المسبق أيضًا بصورة موثوقة في pre_command.json.\n'
                                '- تشمل البيانات المحفوظة حالة النافذة والمظهر وعلامات التبويب وسجلها والمسارات وملفات '
                                'التعريف ومساحات العمل وحالة قائمة الذكاء الاصطناعي وظهور الأمر المسبق وتفعيله وسجله.'),
                         'br': ('Dados armazenados',
                                '- As configurações gerais são salvas pelas configurações do aplicativo.\n'
                                '- Os espaços de trabalho também são armazenados em um arquivo JSON no diretório de '
                                'configuração do ShellDeckTerminal.\n'
                                '- O estado do pré-comando também é salvo de modo robusto em pre_command.json.\n'
                                '- São salvos, entre outros, o estado da janela, o tema, as abas, o histórico de abas, '
                                'os caminhos, os perfis, os espaços de trabalho, o estado do menu de IA, a '
                                'visibilidade, a ativação e o histórico do pré-comando.'),
                         'cs': ('Uložená data',
                                '- Obecná nastavení se ukládají prostřednictvím nastavení aplikace.\n'
                                '- Pracovní prostory jsou navíc uloženy jako soubor JSON v konfiguračním adresáři '
                                'ShellDeckTerminal.\n'
                                '- Stav předřazeného příkazu se navíc spolehlivě ukládá do pre_command.json.\n'
                                '- Ukládá se mimo jiné stav okna, vzhled, karty, historie karet, cesty, profily, '
                                'pracovní prostory, stav nabídky AI, viditelnost, aktivace a historie předřazeného '
                                'příkazu.'),
                         'el': ('Αποθηκευμένα δεδομένα',
                                '- Οι γενικές ρυθμίσεις αποθηκεύονται μέσω των ρυθμίσεων της εφαρμογής.\n'
                                '- Οι χώροι εργασίας αποθηκεύονται επιπλέον ως αρχείο JSON στον κατάλογο ρυθμίσεων του '
                                'ShellDeckTerminal.\n'
                                '- Η κατάσταση της προκαταρκτικής εντολής αποθηκεύεται επιπλέον με ανθεκτικό τρόπο στο '
                                'pre_command.json.\n'
                                '- Αποθηκεύονται μεταξύ άλλων η κατάσταση παραθύρου, το θέμα, οι καρτέλες, το ιστορικό '
                                'καρτελών, οι διαδρομές, τα προφίλ, οι χώροι εργασίας, η κατάσταση του μενού AI, η '
                                'ορατότητα, η ενεργοποίηση και το ιστορικό της προκαταρκτικής εντολής.'),
                         'es': ('Datos guardados',
                                '- La configuración general se guarda mediante los ajustes de la aplicación.\n'
                                '- Los espacios de trabajo se guardan además como archivo JSON en la carpeta de '
                                'configuración de ShellDeckTerminal.\n'
                                '- El estado del comando previo también se guarda de forma robusta en '
                                'pre_command.json.\n'
                                '- Se guardan, entre otros, el estado de la ventana, el diseño, las pestañas, su '
                                'historial, las rutas, los perfiles, los espacios de trabajo, el estado del menú de IA '
                                'y la visibilidad, activación e historial del comando previo.'),
                         'fa': ('داده\u200cهای ذخیره\u200cشده',
                                '- تنظیمات عمومی از طریق تنظیمات برنامه ذخیره می\u200cشوند.\n'
                                '- فضاهای کاری همچنین در یک فایل JSON در پوشه تنظیمات ShellDeckTerminal ذخیره '
                                'می\u200cشوند.\n'
                                '- وضعیت فرمان پیشین نیز به شکل مطمئن در pre_command.json ذخیره می\u200cشود.\n'
                                '- از جمله وضعیت پنجره، طرح، زبانه\u200cها، تاریخچه زبانه\u200cها، مسیرها، '
                                'نمایه\u200cها، فضاهای کاری، وضعیت منوی هوش مصنوعی و نمایش، فعال\u200cسازی و تاریخچه '
                                'فرمان پیشین ذخیره می\u200cشوند.'),
                         'fr': ('Données enregistrées',
                                '- Les réglages généraux sont enregistrés via les paramètres de l’application.\n'
                                '- Les espaces de travail sont également enregistrés dans un fichier JSON du dossier '
                                'de configuration ShellDeckTerminal.\n'
                                '- L’état de la précommande est en outre enregistré de manière robuste dans '
                                'pre_command.json.\n'
                                '- Sont notamment enregistrés l’état de la fenêtre, le thème, les onglets, leur '
                                'historique, les chemins, les profils, les espaces de travail, l’état du menu IA, '
                                'ainsi que la visibilité, l’activation et l’historique de la précommande.'),
                         'hi': ('सहेजा गया डेटा',
                                '- सामान्य सेटिंग्स ऐप की सेटिंग्स के माध्यम से सहेजी जाती हैं।\n'
                                '- कार्यस्थान ShellDeckTerminal कॉन्फ़िगरेशन फ़ोल्डर में JSON फ़ाइल के रूप में भी '
                                'सहेजे जाते हैं।\n'
                                '- पूर्व-कमांड की स्थिति भी pre_command.json में विश्वसनीय ढंग से सहेजी जाती है।\n'
                                '- सहेजे गए डेटा में विंडो की स्थिति, थीम, टैब, टैब इतिहास, पथ, प्रोफ़ाइल, कार्यस्थान, '
                                'AI मेनू की स्थिति और पूर्व-कमांड की दृश्यता, सक्रियण तथा इतिहास शामिल हैं।'),
                         'it': ('Dati salvati',
                                '- Le impostazioni generali sono salvate tramite le impostazioni dell’applicazione.\n'
                                '- Gli spazi di lavoro sono inoltre salvati in un file JSON nella cartella di '
                                'configurazione di ShellDeckTerminal.\n'
                                '- Lo stato del precomando viene inoltre salvato in modo robusto in pre_command.json.\n'
                                '- Vengono salvati, tra l’altro, lo stato della finestra, il tema, le schede, la '
                                'cronologia delle schede, i percorsi, i profili, gli spazi di lavoro, lo stato del '
                                'menu IA e la visibilità, l’attivazione e la cronologia del precomando.'),
                         'ja': ('保存されるデータ',
                                '- 一般設定はアプリケーション設定を通じて保存されます。\n'
                                '- ワークスペースは ShellDeckTerminal の設定フォルダー内の JSON ファイルにも保存されます。\n'
                                '- 事前コマンドの状態は pre_command.json にも堅牢な方法で保存されます。\n'
                                '- 保存されるデータにはウィンドウ状態、テーマ、タブ、タブ履歴、パス、プロファイル、ワークスペース、AI '
                                'メニューの状態、事前コマンドの表示状態、有効化状態、履歴などがあります。'),
                         'ko': ('저장되는 데이터',
                                '- 일반 설정은 애플리케이션 설정을 통해 저장됩니다.\n'
                                '- 작업 공간은 ShellDeckTerminal 구성 폴더의 JSON 파일에도 저장됩니다.\n'
                                '- 사전 명령 상태는 pre_command.json에도 안정적으로 저장됩니다.\n'
                                '- 저장되는 데이터에는 창 상태, 테마, 탭, 탭 기록, 경로, 프로필, 작업 공간, AI 메뉴 상태, 사전 명령의 표시 여부, 활성화 상태와 기록 등이 '
                                '포함됩니다.'),
                         'nl': ('Opgeslagen gegevens',
                                '- Algemene instellingen worden opgeslagen via de toepassingsinstellingen.\n'
                                '- Werkruimten worden daarnaast opgeslagen als JSON-bestand in de configuratiemap van '
                                'ShellDeckTerminal.\n'
                                '- De status van de voorafgaande opdracht wordt daarnaast robuust opgeslagen in '
                                'pre_command.json.\n'
                                '- Onder meer vensterstatus, thema, tabbladen, tabbladgeschiedenis, paden, profielen, '
                                'werkruimten, AI-menustatus en zichtbaarheid, activering en geschiedenis van de '
                                'voorafgaande opdracht worden opgeslagen.'),
                         'pl': ('Zapisane dane',
                                '- Ustawienia ogólne są zapisywane za pomocą ustawień aplikacji.\n'
                                '- Obszary robocze są dodatkowo zapisywane w pliku JSON w katalogu konfiguracji '
                                'ShellDeckTerminal.\n'
                                '- Stan polecenia wstępnego jest dodatkowo zapisywany w odporny sposób w '
                                'pre_command.json.\n'
                                '- Zapisywane są m.in. stan okna, motyw, karty, historia kart, ścieżki, profile, '
                                'obszary robocze, stan menu AI oraz widoczność, aktywacja i historia polecenia '
                                'wstępnego.'),
                         'ru': ('Сохранённые данные',
                                '- Общие настройки сохраняются через настройки приложения.\n'
                                '- Рабочие пространства также сохраняются в файле JSON в каталоге конфигурации '
                                'ShellDeckTerminal.\n'
                                '- Состояние предварительной команды дополнительно надёжно сохраняется в '
                                'pre_command.json.\n'
                                '- Сохраняются, в частности, состояние окна, тема, вкладки, история вкладок, пути, '
                                'профили, рабочие пространства, состояние меню ИИ, видимость, активация и история '
                                'предварительной команды.'),
                         'sv': ('Sparade data',
                                '- Allmänna inställningar sparas via programmets inställningar.\n'
                                '- Arbetsytor sparas dessutom som en JSON-fil i ShellDeckTerminals '
                                'konfigurationsmapp.\n'
                                '- Förkommandots tillstånd sparas dessutom robust i pre_command.json.\n'
                                '- Bland annat sparas fönsterstatus, tema, flikar, flikhistorik, sökvägar, profiler, '
                                'arbetsytor, AI-menyns tillstånd samt förkommandots synlighet, aktivering och '
                                'historik.'),
                         'th': ('ข้อมูลที่บันทึก',
                                '- การตั้งค่าทั่วไปบันทึกผ่านการตั้งค่าของแอปพลิเคชัน\n'
                                '- พื้นที่ทำงานบันทึกเพิ่มเติมเป็นไฟล์ JSON ในโฟลเดอร์การกำหนดค่าของ '
                                'ShellDeckTerminal\n'
                                '- สถานะคำสั่งก่อนหน้าบันทึกเพิ่มเติมอย่างรัดกุมใน pre_command.json\n'
                                '- ข้อมูลที่บันทึกประกอบด้วยสถานะหน้าต่าง ธีม แท็บ ประวัติแท็บ พาธ โปรไฟล์ '
                                'พื้นที่ทำงาน สถานะเมนู AI รวมถึงการแสดง การเปิดใช้งาน และประวัติของคำสั่งก่อนหน้า'),
                         'tr': ('Kaydedilen veriler',
                                '- Genel ayarlar uygulama ayarları üzerinden saklanır.\n'
                                '- Çalışma alanları ayrıca ShellDeckTerminal yapılandırma klasöründe JSON dosyası '
                                'olarak saklanır.\n'
                                '- Ön komutun durumu ayrıca pre_command.json dosyasına güvenilir biçimde kaydedilir.\n'
                                '- Pencere durumu, tema, sekmeler, sekme geçmişi, yollar, profiller, çalışma alanları, '
                                'yapay zekâ menüsü durumu ve ön komutun görünürlüğü, etkinliği ve geçmişi de dahil '
                                'olmak üzere çeşitli veriler kaydedilir.'),
                         'uk': ('Збережені дані',
                                '- Загальні налаштування зберігаються через налаштування програми.\n'
                                '- Робочі простори додатково зберігаються у файлі JSON у каталозі конфігурації '
                                'ShellDeckTerminal.\n'
                                '- Стан попередньої команди додатково надійно зберігається в pre_command.json.\n'
                                '- Зберігаються, зокрема, стан вікна, тема, вкладки, історія вкладок, шляхи, профілі, '
                                'робочі простори, стан меню ШІ, видимість, активація та історія попередньої команди.'),
                         'vi': ('Dữ liệu đã lưu',
                                '- Các cài đặt chung được lưu qua phần cài đặt ứng dụng.\n'
                                '- Không gian làm việc còn được lưu dưới dạng tệp JSON trong thư mục cấu hình '
                                'ShellDeckTerminal.\n'
                                '- Trạng thái lệnh trước cũng được lưu một cách ổn định trong pre_command.json.\n'
                                '- Các dữ liệu được lưu bao gồm trạng thái cửa sổ, giao diện, thẻ, lịch sử thẻ, đường '
                                'dẫn, hồ sơ, không gian làm việc, trạng thái menu AI, trạng thái hiển thị, kích hoạt '
                                'và lịch sử lệnh trước.'),
                         'zh': ('已保存的数据',
                                '- 常规设置通过应用程序设置保存。\n'
                                '- 工作区还会以 JSON 文件的形式保存在 ShellDeckTerminal 配置目录中。\n'
                                '- 前置命令状态也会以稳健的方式保存在 pre_command.json 中。\n'
                                '- 保存的数据包括窗口状态、主题、标签页、标签页历史、路径、配置文件、工作区、AI 菜单状态以及前置命令的可见性、启用状态和历史记录等。')})}


from shelldeck_help_translations_reference import REFERENCE_CHAPTERS

CHAPTERS.update(REFERENCE_CHAPTERS)


from shelldeck_help_translations_basics import BASIC_CHAPTERS

CHAPTERS.update(BASIC_CHAPTERS)


from shelldeck_help_translations_settings import SETTINGS_CHAPTERS

CHAPTERS.update(SETTINGS_CHAPTERS)


from shelldeck_help_translations_output import OUTPUT_CHAPTERS

CHAPTERS.update(OUTPUT_CHAPTERS)


from shelldeck_help_translations_commands import COMMAND_CHAPTERS

CHAPTERS.update(COMMAND_CHAPTERS)


from shelldeck_help_translations_ai import AI_CHAPTERS

CHAPTERS.update(AI_CHAPTERS)


from shelldeck_help_translations_ollama import OLLAMA_CHAPTERS

CHAPTERS.update(OLLAMA_CHAPTERS)


from shelldeck_help_translations_clients import CLIENT_CHAPTERS

CHAPTERS.update(CLIENT_CHAPTERS)


from shelldeck_help_translations_shell import SHELL_CHAPTERS

CHAPTERS.update(SHELL_CHAPTERS)


from shelldeck_help_translations_vt import VT_CHAPTERS

CHAPTERS.update(VT_CHAPTERS)
