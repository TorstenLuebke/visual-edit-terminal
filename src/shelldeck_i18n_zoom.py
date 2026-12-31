"""Zoom controls and localized help in all supported languages."""
ZOOM_KEYS = ('zoom.title', 'zoom.enabled', 'zoom.all_tabs', 'zoom.persist', 'zoom.indicator', 'zoom.step', 'zoom.size')
ZOOM_ROWS = {'de': ('Terminalschriftzoom…',
        'Zoom aktivieren',
        'Alle Terminaltabs zoomen',
        'Zoom je Tab beim Neustart wiederherstellen',
        'Schriftgröße kurz anzeigen',
        'Zoomschritt (1–5)',
        'Schriftgröße',
        'Unter Einstellungen → Erscheinungsbild → Terminalschriftzoom lassen sich Zoom, Schrittweite, alle Tabs, '
        'Wiederherstellung beim Neustart und Größenanzeige einstellen. Die globale Schrift bleibt unverändert. Im VT '
        'werden breite Zeichen über zwei Zellen gezeichnet; arabische und persische Wörter werden zusammen geformt. '
        'Bei unklarer Zuordnung, insbesondere RTL-Eingaben, bleibt der Bash-Mauscursor gesperrt. Gleich formatierte '
        'arabische und persische Wörter mit einem einzelnen Leerzeichen werden als Phrase geformt. Die visuelle '
        'Textauswahl bleibt eingeschränkt. Strg+C verwirft in Bash die noch nicht ausgeführte Eingabe. Die alte Zeile '
        'kann mit ^C sichtbar bleiben; ein neuer Prompt zeigt den Abbruch an. Ein Klick auf die aktuelle '
        'Cursorposition wird ebenfalls geprüft. Beim Markieren im VT werden breite Zeichen und zusammenhängend '
        'geformte RTL-Phrasen vollständig ausgewählt und in ihrer ursprünglichen logischen Reihenfolge kopiert. Eine '
        'buchstabengenaue Auswahl innerhalb solcher Phrasen ist noch nicht verfügbar. In gemischten Bash-Eingaben mit '
        'arabischen oder persischen Buchstaben ist ein Mausklick in eindeutig zuordenbaren Bereichen außerhalb der '
        'geformten RTL-Phrase möglich. Klicks innerhalb der Phrase bleiben gesperrt. Zahlen zwischen RTL-Wörtern und '
        'geeignete arabische Satzzeichen mit folgendem Leerzeichen können in derselben Phrase dargestellt werden. '
        'Solche Phrasen werden als Ganzes kopiert; Mausklicks zur Cursorbewegung innerhalb der Phrase bleiben '
        'gesperrt. Bei unterstützten RTL-Zahlenphrasen ist die Bash-Cursorbewegung per Mausklick außerhalb der Phrase '
        'möglich; innerhalb bleibt sie gesperrt. Ausnahme: Beim normalen Ziehen innerhalb einer einzelnen RTL-Phrase '
        'können eindeutig zugeordnete Schriftzeichengruppen einzeln markiert werden. Bei mehrdeutiger Zuordnung oder '
        'beim Verlassen der Phrase bleibt die Ganzphrasenauswahl; die Maus-Cursorbewegung innerhalb bleibt gesperrt. '
        'Ein einzelnes Zeichen markieren: mit der linken Maustaste innerhalb seiner sichtbaren Fläche kurz ziehen und '
        'loslassen. Ein einfacher Klick markiert nichts. Weitere Ausnahme: Strg+Klick (macOS: Cmd+Klick) kann in einem '
        'einzelnen arabischen oder persischen Wort zwischen eindeutig zugeordneten Schriftzeichengruppen '
        'positionieren. Dort zeigt ein schmaler Cursor die Einfügestelle. Wortgrenzen, Zahlenphrasen und unklare '
        'Positionen bleiben gesperrt.'),
 'en': ('Terminal font zoom…',
        'Enable zoom',
        'Zoom all terminal tabs',
        'Restore each tab’s zoom on restart',
        'Briefly show font size',
        'Zoom step (1–5)',
        'Font size',
        'Under Settings → Appearance → Terminal font zoom, configure zoom, step size, all tabs, restart restoration '
        'and size display. The global font stays unchanged. VT draws wide characters across two cells and shapes '
        'Arabic and Persian words together. Bash mouse cursor movement remains blocked for ambiguous mappings, '
        'especially RTL input. Equally styled Arabic and Persian words separated by one space are shaped as a phrase. '
        'Visual text selection remains limited. Ctrl+C cancels unsubmitted Bash input. The old line may remain visible '
        'with ^C; a new prompt indicates cancellation. A click at the current cursor position is also verified. VT '
        'selection includes whole wide characters and shaped RTL phrases, copying them in their original logical '
        'order. Individual-letter selection within such phrases is not yet available. In mixed Bash input containing '
        'Arabic or Persian letters, mouse clicks are supported in unambiguous areas outside the shaped RTL phrase. '
        'Clicks within the phrase remain blocked. Numbers between RTL words and suitable Arabic punctuation followed '
        'by a space can be displayed in the same phrase. Such phrases are copied as a whole; mouse clicks to move the '
        'cursor within the phrase remain blocked. With supported RTL numeric phrases, Bash mouse cursor movement is '
        'possible outside the phrase but remains blocked inside it. Exception: when dragging normally within a single '
        'RTL phrase, unambiguously mapped grapheme groups can be selected individually. Ambiguous mappings or dragging '
        'outside the phrase retain whole-phrase selection; mouse cursor movement inside remains blocked. To select a '
        'single character, briefly drag the left mouse button within its visible area and release. A plain click '
        'selects nothing. Further exception: Ctrl+click (macOS: Cmd+click) can position the cursor between '
        'unambiguously mapped glyph clusters inside a single Arabic or Persian word. A thin cursor shows the insertion '
        'point there. Word edges, numeric phrases and ambiguous positions remain blocked.'),
 'ar': ('تكبير خط الطرفية…',
        'تمكين التكبير',
        'تكبير جميع علامات تبويب الطرفية',
        'استعادة تكبير كل تبويب عند إعادة التشغيل',
        'عرض حجم الخط مؤقتًا',
        'خطوة التكبير (1–5)',
        'حجم الخط',
        'من الإعدادات ← المظهر ← تكبير خط الطرفية يمكن ضبط التكبير وخطوته وكل التبويبات والاستعادة عند التشغيل وعرض '
        'الحجم. لا يتغير الخط العام. يرسم VT الحروف العريضة في خليتين ويشكل الكلمات العربية والفارسية معًا. يبقى تحريك '
        'مؤشر Bash بالفأرة محظورًا عند غموض المواضع، خصوصًا الإدخال من اليمين إلى اليسار. تُشكّل الكلمات العربية '
        'والفارسية ذات التنسيق نفسه والمفصولة بمسافة واحدة كعبارة متصلة. لا يزال التحديد المرئي للنص محدودًا. يلغي '
        'Ctrl+C إدخال Bash الذي لم يُنفّذ بعد. قد يبقى السطر القديم ظاهرًا مع ^C؛ ويشير ظهور محث جديد إلى الإلغاء. '
        'ويتم التحقق أيضًا من النقر على موضع المؤشر الحالي. يحدد التحديد في VT الأحرف العريضة والعبارات المشكلة من '
        'اليمين إلى اليسار كاملة، وينسخها بترتيبها المنطقي الأصلي. لا يتوفر بعد تحديد حرف بعينه داخل هذه العبارات. في '
        'إدخال Bash المختلط الذي يحتوي على أحرف عربية أو فارسية، يمكن النقر بالفأرة في المناطق التي يمكن تحديد موضعها '
        'بوضوح خارج العبارة المشكلة من اليمين إلى اليسار. يظل النقر داخل العبارة محظورًا. يمكن عرض الأرقام بين الكلمات '
        'من اليمين إلى اليسار وعلامات الترقيم العربية المناسبة المتبوعة بمسافة ضمن العبارة نفسها. تُنسخ هذه العبارات '
        'كاملة، ويظل تحريك المؤشر بالنقر داخلها محظورًا. في العبارات الرقمية المدعومة من اليمين إلى اليسار، يمكن تحريك '
        'مؤشر Bash بالنقر خارج العبارة، ويظل ذلك محظورًا داخلها. استثناء: عند السحب العادي داخل عبارة واحدة من اليمين '
        'إلى اليسار، يمكن تحديد مجموعات المحارف ذات المواضع الواضحة كلًّا على حدة. عند غموض المواضع أو تجاوز العبارة '
        'يبقى تحديد العبارة كاملة؛ ويظل تحريك المؤشر بالفأرة داخلها محظورًا. لتحديد حرف واحد، اسحب قليلًا بزر الفأرة '
        'الأيسر داخل مساحته المرئية ثم حرره. النقرة وحدها لا تحدد شيئًا. استثناء إضافي: يمكن استخدام Ctrl مع النقر '
        '(Cmd على macOS) لوضع المؤشر بين مجموعات المحارف ذات التعيين الواضح داخل كلمة عربية أو فارسية واحدة. يبيّن '
        'مؤشر رفيع موضع الإدراج. تبقى حدود الكلمات والعبارات العددية والمواضع الملتبسة محظورة.'),
 'br': ('Zoom da fonte do terminal…',
        'Ativar zoom',
        'Ampliar todas as abas do terminal',
        'Restaurar o zoom de cada aba ao reiniciar',
        'Mostrar brevemente o tamanho da fonte',
        'Passo do zoom (1–5)',
        'Tamanho da fonte',
        'Em Configurações → Aparência → Zoom da fonte do terminal, configure zoom, passo, todas as abas, restauração '
        'ao reiniciar e indicação do tamanho. A fonte global não muda. O VT desenha caracteres largos em duas células '
        'e forma palavras árabes e persas em conjunto. O cursor do Bash por mouse continua bloqueado quando o '
        'mapeamento é ambíguo, especialmente em texto RTL. Palavras árabes e persas com o mesmo estilo e separadas por '
        'um espaço são renderizadas como uma frase. A seleção visual de texto continua limitada. Ctrl+C cancela a '
        'entrada do Bash ainda não executada. A linha antiga pode permanecer visível com ^C; um novo prompt indica o '
        'cancelamento. Um clique na posição atual do cursor também é verificado. A seleção no VT inclui caracteres '
        'largos e frases RTL moldadas por inteiro, copiando-os na ordem lógica original. Ainda não é possível '
        'selecionar letras individuais dentro dessas frases. Em entradas mistas do Bash com letras árabes ou persas, é '
        'possível clicar com o mouse em áreas inequívocas fora da frase RTL moldada. Cliques dentro da frase continuam '
        'bloqueados. Números entre palavras RTL e sinais de pontuação árabes adequados seguidos de espaço podem ser '
        'exibidos na mesma frase. Essas frases são copiadas por inteiro; cliques para mover o cursor dentro delas '
        'continuam bloqueados. Em frases RTL numéricas compatíveis, é possível mover o cursor do Bash com o mouse fora '
        'da frase; dentro dela continua bloqueado. Exceção: ao arrastar normalmente dentro de uma única frase RTL, é '
        'possível selecionar separadamente grupos de grafemas com posições inequívocas. Se houver ambiguidade ou o '
        'arraste sair da frase, mantém-se a seleção da frase inteira; mover o cursor com o mouse dentro dela continua '
        'bloqueado. Para selecionar um único caractere, arraste brevemente o botão esquerdo dentro de sua área visível '
        'e solte. Um simples clique não seleciona nada. Outra exceção: Ctrl+clique (Cmd+clique no macOS) pode '
        'posicionar o cursor entre grupos de caracteres com mapeamento inequívoco dentro de uma única palavra árabe ou '
        'persa. Um cursor fino indica o ponto de inserção. Limites de palavras, frases numéricas e posições ambíguas '
        'continuam bloqueados.'),
 'cs': ('Zvětšení písma terminálu…',
        'Povolit zvětšení',
        'Zvětšovat všechny karty terminálu',
        'Obnovit zvětšení každé karty po restartu',
        'Krátce zobrazit velikost písma',
        'Krok zvětšení (1–5)',
        'Velikost písma',
        'V Nastavení → Vzhled → Zvětšení písma terminálu nastavte zvětšení, krok, všechny karty, obnovu po restartu a '
        'zobrazení velikosti. Globální písmo se nemění. VT kreslí široké znaky přes dvě buňky a tvaruje arabská a '
        'perská slova společně. Kurzor Bash ovládaný myší zůstává blokován při nejasném mapování, zejména u vstupu '
        'RTL. Arabská a perská slova se stejným formátováním oddělená jednou mezerou se tvarují jako fráze. Vizuální '
        'výběr textu zůstává omezený. Ctrl+C zruší dosud neprovedený vstup v Bash. Starý řádek může zůstat viditelný s '
        '^C; nový prompt označuje zrušení. Ověřuje se i kliknutí na aktuální pozici kurzoru. Výběr ve VT zahrnuje celé '
        'široké znaky a tvarované fráze RTL a kopíruje je v původním logickém pořadí. Výběr jednotlivých písmen uvnitř '
        'těchto frází zatím není dostupný. Ve smíšeném vstupu Bash s arabskými či perskými písmeny lze kliknout myší '
        'do jednoznačně přiřaditelných oblastí mimo tvarovanou frázi RTL. Kliknutí uvnitř fráze zůstává zakázáno. '
        'Čísla mezi slovy RTL a vhodná arabská interpunkce následovaná mezerou se mohou zobrazit ve stejné frázi. '
        'Takové fráze se kopírují celé; přesun kurzoru kliknutím uvnitř fráze zůstává zakázán. U podporovaných '
        'číselných frází RTL lze kurzor Bash přesouvat myší mimo frázi; uvnitř zůstává tato možnost zakázána. Výjimka: '
        'při běžném tažení uvnitř jedné fráze RTL lze samostatně vybrat jednoznačně přiřazené skupiny grafémů. Při '
        'nejednoznačnosti nebo opuštění fráze zůstává výběr celé fráze; pohyb kurzoru myší uvnitř je nadále zakázán. '
        'Chcete-li vybrat jediný znak, krátce táhněte levým tlačítkem myši uvnitř jeho viditelné plochy a uvolněte je. '
        'Samotné kliknutí nic nevybere. Další výjimka: Ctrl+kliknutí (na macOS Cmd+kliknutí) může umístit kurzor mezi '
        'jednoznačně přiřazené skupiny znaků uvnitř jediného arabského či perského slova. Tenký kurzor označuje místo '
        'vložení. Okraje slov, číselné fráze a nejednoznačné pozice zůstávají blokovány.'),
 'el': ('Μεγέθυνση γραμματοσειράς τερματικού…',
        'Ενεργοποίηση μεγέθυνσης',
        'Μεγέθυνση όλων των καρτελών τερματικού',
        'Επαναφορά μεγέθυνσης κάθε καρτέλας κατά την επανεκκίνηση',
        'Σύντομη εμφάνιση μεγέθους γραμματοσειράς',
        'Βήμα μεγέθυνσης (1–5)',
        'Μέγεθος γραμματοσειράς',
        'Στις Ρυθμίσεις → Εμφάνιση → Μεγέθυνση γραμματοσειράς τερματικού ρυθμίστε τη μεγέθυνση, το βήμα, όλες τις '
        'καρτέλες, την επαναφορά και την ένδειξη μεγέθους. Η καθολική γραμματοσειρά δεν αλλάζει. Το VT σχεδιάζει '
        'πλατείς χαρακτήρες σε δύο κελιά και μορφοποιεί μαζί τις αραβικές και περσικές λέξεις. Η μετακίνηση του δρομέα '
        'Bash με το ποντίκι αποκλείεται όταν η αντιστοίχιση είναι ασαφής, ιδιαίτερα σε είσοδο RTL. Αραβικές και '
        'περσικές λέξεις με ίδια μορφοποίηση και ένα ενδιάμεσο κενό διαμορφώνονται ως ενιαία φράση. Η οπτική επιλογή '
        'κειμένου παραμένει περιορισμένη. Το Ctrl+C ακυρώνει τη μη εκτελεσμένη εισαγωγή στο Bash. Η παλιά γραμμή '
        'μπορεί να παραμείνει ορατή με ^C· μια νέα προτροπή δείχνει την ακύρωση. Ελέγχεται επίσης το κλικ στην '
        'τρέχουσα θέση του δρομέα. Η επιλογή στο VT περιλαμβάνει ολόκληρους χαρακτήρες μεγάλου πλάτους και '
        'διαμορφωμένες φράσεις RTL, αντιγράφοντάς τους στην αρχική λογική σειρά. Η επιλογή μεμονωμένων γραμμάτων μέσα '
        'σε αυτές τις φράσεις δεν είναι ακόμη διαθέσιμη. Σε μικτή είσοδο Bash με αραβικά ή περσικά γράμματα, '
        'επιτρέπονται κλικ του ποντικιού σε περιοχές με σαφή αντιστοίχιση έξω από τη διαμορφωμένη φράση RTL. Τα κλικ '
        'μέσα στη φράση παραμένουν αποκλεισμένα. Οι αριθμοί μεταξύ λέξεων RTL και κατάλληλα αραβικά σημεία στίξης που '
        'ακολουθούνται από κενό μπορούν να εμφανίζονται στην ίδια φράση. Οι φράσεις αντιγράφονται ολόκληρες· η '
        'μετακίνηση του δρομέα με κλικ μέσα στη φράση παραμένει αποκλεισμένη. Στις υποστηριζόμενες αριθμητικές φράσεις '
        'RTL, ο δρομέας του Bash μπορεί να μετακινηθεί με το ποντίκι εκτός της φράσης· εντός παραμένει αποκλεισμένο. '
        'Εξαίρεση: με κανονική μεταφορά μέσα σε μία φράση RTL μπορούν να επιλεγούν χωριστά ομάδες γραφημάτων με σαφή '
        'αντιστοίχιση. Σε αμφισημία ή έξοδο από τη φράση διατηρείται η επιλογή ολόκληρης της φράσης· η μετακίνηση του '
        'δρομέα με το ποντίκι στο εσωτερικό παραμένει αποκλεισμένη. Για επιλογή ενός χαρακτήρα, σύρετε λίγο με το '
        'αριστερό κουμπί μέσα στην ορατή περιοχή του και αφήστε το. Ένα απλό κλικ δεν επιλέγει τίποτα. Πρόσθετη '
        'εξαίρεση: Ctrl+κλικ (Cmd+κλικ στο macOS) μπορεί να τοποθετήσει τον δρομέα μεταξύ ομάδων χαρακτήρων με σαφή '
        'αντιστοίχιση μέσα σε μία αραβική ή περσική λέξη. Ένας λεπτός δρομέας δείχνει τη θέση εισαγωγής. Τα όρια '
        'λέξεων, οι φράσεις με αριθμούς και οι ασαφείς θέσεις παραμένουν αποκλεισμένα.'),
 'es': ('Zoom de fuente del terminal…',
        'Activar zoom',
        'Ampliar todas las pestañas del terminal',
        'Restaurar el zoom de cada pestaña al reiniciar',
        'Mostrar brevemente el tamaño de fuente',
        'Paso de zoom (1–5)',
        'Tamaño de fuente',
        'En Ajustes → Apariencia → Zoom de fuente del terminal, configura el zoom, paso, todas las pestañas, '
        'restauración al reiniciar e indicador de tamaño. La fuente global no cambia. VT dibuja caracteres anchos en '
        'dos celdas y da forma conjunta a palabras árabes y persas. El cursor de Bash por ratón sigue bloqueado si la '
        'correspondencia es ambigua, especialmente en entrada RTL. Las palabras árabes y persas con el mismo estilo y '
        'separadas por un espacio se representan como una frase. La selección visual de texto sigue limitada. Ctrl+C '
        'cancela la entrada de Bash aún no ejecutada. La línea anterior puede seguir visible con ^C; un nuevo '
        'indicador señala la cancelación. También se verifica un clic en la posición actual del cursor. La selección '
        'en VT abarca caracteres anchos y frases RTL conformadas completas y los copia en su orden lógico original. '
        'Todavía no se pueden seleccionar letras individuales dentro de esas frases. En entradas mixtas de Bash con '
        'letras árabes o persas, se puede hacer clic en zonas inequívocas fuera de la frase RTL conformada. Los clics '
        'dentro de la frase siguen bloqueados. Los números entre palabras RTL y los signos de puntuación árabes '
        'adecuados seguidos de un espacio pueden mostrarse en la misma frase. Estas frases se copian completas; los '
        'clics para mover el cursor dentro de ellas siguen bloqueados. En frases numéricas RTL compatibles, el cursor '
        'de Bash puede moverse con el ratón fuera de la frase; dentro sigue bloqueado. Excepción: al arrastrar '
        'normalmente dentro de una sola frase RTL, se pueden seleccionar por separado los grupos de grafemas con '
        'correspondencia inequívoca. Si hay ambigüedad o se sale de la frase, se conserva la selección de toda la '
        'frase; mover el cursor con el ratón dentro de ella sigue bloqueado. Para seleccionar un solo carácter, '
        'arrastra brevemente con el botón izquierdo dentro de su área visible y suéltalo. Un clic simple no selecciona '
        'nada. Otra excepción: Ctrl+clic (Cmd+clic en macOS) permite colocar el cursor entre grupos de caracteres con '
        'correspondencia inequívoca dentro de una sola palabra árabe o persa. Un cursor fino indica el punto de '
        'inserción. Los límites de palabra, las frases numéricas y las posiciones ambiguas siguen bloqueados.'),
 'fa': ('بزرگ\u200cنمایی قلم پایانه…',
        'فعال\u200cکردن بزرگ\u200cنمایی',
        'بزرگ\u200cنمایی همه زبانه\u200cهای پایانه',
        'بازیابی بزرگ\u200cنمایی هر زبانه پس از راه\u200cاندازی مجدد',
        'نمایش کوتاه اندازه قلم',
        'گام بزرگ\u200cنمایی (۱–۵)',
        'اندازه قلم',
        'در تنظیمات ← ظاهر ← بزرگ\u200cنمایی قلم پایانه، بزرگ\u200cنمایی، گام، همه زبانه\u200cها، بازیابی و نمایش '
        'اندازه را تنظیم کنید. قلم سراسری تغییر نمی\u200cکند. VT نویسه\u200cهای پهن را در دو خانه و واژه\u200cهای عربی '
        'و فارسی را به\u200cصورت پیوسته ترسیم می\u200cکند. در نگاشت مبهم، به\u200cویژه ورودی راست\u200cبه\u200cچپ، '
        'جابه\u200cجایی نشانگر Bash با ماوس مسدود می\u200cماند. واژه\u200cهای عربی و فارسی با قالب یکسان و جداشده با '
        'یک فاصله به صورت یک عبارت پیوسته شکل می\u200cگیرند. انتخاب دیداری متن همچنان محدود است. Ctrl+C ورودی اجرا '
        'نشدهٔ Bash را لغو می\u200cکند. خط قبلی ممکن است همراه ^C دیده شود؛ نمایش اعلان جدید نشانهٔ لغو است. کلیک روی '
        'موقعیت فعلی مکان\u200cنما نیز بررسی می\u200cشود. در VT نویسه\u200cهای پهن و عبارت\u200cهای '
        'شکل\u200cدهی\u200cشدهٔ راست\u200cبه\u200cچپ به\u200cطور کامل انتخاب و با ترتیب منطقی اصلی کپی می\u200cشوند. '
        'انتخاب حرف به حرف درون این عبارت\u200cها هنوز ممکن نیست. در ورودی ترکیبی Bash که شامل حروف عربی یا فارسی است، '
        'کلیک ماوس در بخش\u200cهای دارای موقعیت مشخص خارج از عبارت شکل\u200cدهی\u200cشدهٔ راست\u200cبه\u200cچپ '
        'امکان\u200cپذیر است. کلیک درون عبارت همچنان مسدود است. اعداد میان واژه\u200cهای راست\u200cبه\u200cچپ و '
        'نشانه\u200cهای نگارشی مناسب عربی که پس از آن\u200cها فاصله می\u200cآید، می\u200cتوانند در همان عبارت نمایش '
        'داده شوند. این عبارت\u200cها به\u200cطور کامل کپی می\u200cشوند؛ جابه\u200cجایی نشانگر با کلیک درون عبارت '
        'همچنان مسدود است. در عبارت\u200cهای عددی راست\u200cبه\u200cچپِ پشتیبانی\u200cشده، جابه\u200cجایی نشانگر Bash '
        'با کلیک بیرون از عبارت ممکن است؛ درون آن همچنان مسدود است. استثنا: هنگام کشیدن معمولی ماوس درون یک عبارت '
        'راست\u200cبه\u200cچپ، می\u200cتوان گروه\u200cهای نویسه\u200cای با موقعیت دقیق و بدون ابهام را جداگانه انتخاب '
        'کرد. اگر موقعیت مبهم باشد یا از عبارت خارج شوید، انتخاب کل عبارت حفظ می\u200cشود؛ جابه\u200cجایی '
        'مکان\u200cنما با ماوس درون عبارت همچنان غیرفعال است. برای انتخاب یک نویسه، دکمهٔ چپ ماوس را در محدودهٔ دیداری '
        'آن کمی بکشید و رها کنید. کلیک ساده چیزی را انتخاب نمی\u200cکند. استثنای دیگر: با Ctrl و کلیک (Cmd در macOS) '
        'می\u200cتوان مکان\u200cنما را بین گروه\u200cهای نویسه با نگاشت روشن درون یک واژهٔ عربی یا فارسی قرار داد. '
        'مکان\u200cنمای باریک محل درج را نشان می\u200cدهد. مرز واژه\u200cها، عبارت\u200cهای عددی و موقعیت\u200cهای '
        'مبهم همچنان مسدود هستند.'),
 'fr': ('Zoom de la police du terminal…',
        'Activer le zoom',
        'Zoomer tous les onglets du terminal',
        'Restaurer le zoom de chaque onglet au redémarrage',
        'Afficher brièvement la taille de police',
        'Pas du zoom (1–5)',
        'Taille de police',
        'Dans Paramètres → Apparence → Zoom de la police du terminal, réglez le zoom, le pas, tous les onglets, la '
        'restauration au redémarrage et l’indication de taille. La police globale ne change pas. VT dessine les '
        'caractères larges sur deux cellules et forme ensemble les mots arabes et persans. Le curseur Bash à la souris '
        'reste bloqué si la correspondance est ambiguë, notamment pour la saisie RTL. Les mots arabes et persans de '
        'même style séparés par une seule espace sont mis en forme comme une phrase. La sélection visuelle du texte '
        'reste limitée. Ctrl+C annule la saisie Bash non exécutée. L’ancienne ligne peut rester visible avec ^C ; une '
        'nouvelle invite indique l’annulation. Un clic à la position actuelle du curseur est également vérifié. Dans '
        'VT, la sélection englobe les caractères larges et les phrases RTL mises en forme dans leur intégralité, puis '
        'les copie dans leur ordre logique d’origine. La sélection lettre par lettre dans ces phrases n’est pas encore '
        'disponible. Dans une saisie Bash mixte contenant des lettres arabes ou persanes, les clics sont possibles '
        "dans les zones sans ambiguïté en dehors de la phrase RTL mise en forme. Les clics à l'intérieur de cette "
        'phrase restent bloqués. Les nombres entre des mots RTL et les signes de ponctuation arabes appropriés suivis '
        'd’une espace peuvent être affichés dans la même phrase. Ces phrases sont copiées intégralement ; les clics '
        'pour déplacer le curseur à l’intérieur restent bloqués. Pour les expressions numériques RTL prises en charge, '
        'le curseur Bash peut être déplacé à la souris en dehors de l’expression ; à l’intérieur, cela reste bloqué. '
        'Exception : lors d’un glissement normal dans une seule phrase RTL, les groupes de graphèmes dont la position '
        'est non ambiguë peuvent être sélectionnés individuellement. En cas d’ambiguïté ou de sortie de la phrase, la '
        'sélection de la phrase entière est conservée ; le déplacement du curseur à la souris à l’intérieur reste '
        'bloqué. Pour sélectionner un seul caractère, faites glisser brièvement le bouton gauche de la souris dans sa '
        'zone visible, puis relâchez-le. Un simple clic ne sélectionne rien. Autre exception : Ctrl+clic (Cmd+clic '
        'sous macOS) peut placer le curseur entre des groupes de caractères dont la correspondance est certaine dans '
        'un seul mot arabe ou persan. Un curseur fin indique le point d’insertion. Les limites de mots, les '
        'expressions numériques et les positions ambiguës restent bloquées.'),
 'hi': ('टर्मिनल फ़ॉन्ट ज़ूम…',
        'ज़ूम चालू करें',
        'सभी टर्मिनल टैब ज़ूम करें',
        'पुनः शुरू करने पर हर टैब का ज़ूम बहाल करें',
        'फ़ॉन्ट आकार थोड़ी देर दिखाएँ',
        'ज़ूम चरण (1–5)',
        'फ़ॉन्ट आकार',
        'सेटिंग्स → रूप → टर्मिनल फ़ॉन्ट ज़ूम में ज़ूम, चरण, सभी टैब, पुनः आरंभ पर बहाली और आकार प्रदर्शन सेट करें। '
        'वैश्विक फ़ॉन्ट नहीं बदलता। VT चौड़े अक्षरों को दो सेल में और अरबी व फ़ारसी शब्दों को संयुक्त रूप से बनाता है। '
        'अस्पष्ट मैपिंग, विशेषकर RTL इनपुट में Bash माउस कर्सर अवरुद्ध रहता है। समान शैली वाले अरबी और फ़ारसी शब्दों '
        'के बीच एक रिक्ति होने पर उन्हें एक वाक्यांश के रूप में आकार दिया जाता है। दृश्य पाठ चयन अभी सीमित है। Ctrl+C '
        'Bash में अभी तक न चलाए गए इनपुट को रद्द करता है। पुरानी पंक्ति ^C के साथ दिखाई दे सकती है; नया प्रॉम्प्ट रद्द '
        'होने का संकेत है। वर्तमान कर्सर स्थान पर क्लिक की भी जाँच होती है। VT में चयन पूरे चौड़े वर्णों और आकारित RTL '
        'वाक्यांशों को शामिल करता है तथा उन्हें मूल तार्किक क्रम में कॉपी करता है। ऐसे वाक्यांशों के भीतर अलग-अलग '
        'अक्षरों का चयन अभी उपलब्ध नहीं है। अरबी या फ़ारसी अक्षरों वाले मिश्रित Bash इनपुट में आकारित RTL वाक्यांश के '
        'बाहर स्पष्ट रूप से निर्धारित क्षेत्रों में माउस क्लिक संभव है। वाक्यांश के भीतर क्लिक अभी भी अवरुद्ध हैं। RTL '
        'शब्दों के बीच की संख्याएँ और उपयुक्त अरबी विराम चिह्न जिनके बाद रिक्त स्थान हो, एक ही वाक्यांश में दिखाए जा '
        'सकते हैं। ऐसे वाक्यांश पूरे कॉपी होते हैं; उनके भीतर क्लिक करके कर्सर ले जाना अभी भी अवरुद्ध है। समर्थित RTL '
        'संख्या वाले वाक्यांशों में Bash कर्सर को माउस से वाक्यांश के बाहर ले जाया जा सकता है; भीतर यह अभी भी अवरुद्ध '
        'है। अपवाद: किसी एक RTL वाक्यांश के भीतर सामान्य रूप से खींचने पर स्पष्ट रूप से निर्धारित अक्षर-समूहों को '
        'अलग-अलग चुना जा सकता है। अस्पष्ट स्थिति या वाक्यांश से बाहर खींचने पर पूरा वाक्यांश चुना जाता है; उसके भीतर '
        'माउस से कर्सर ले जाना अभी भी अवरुद्ध है। एक अक्षर चुनने के लिए उसके दिखाई देने वाले क्षेत्र में बायाँ माउस '
        'बटन थोड़ा खींचकर छोड़ें। केवल क्लिक करने से कुछ नहीं चुना जाता। एक और अपवाद: Ctrl+क्लिक (macOS पर Cmd+क्लिक) '
        'किसी एक अरबी या फ़ारसी शब्द के भीतर स्पष्ट रूप से मैप किए गए अक्षर समूहों के बीच कर्सर रख सकता है। वहाँ पतला '
        'कर्सर सम्मिलन बिंदु दिखाता है। शब्द की सीमाएँ, संख्यात्मक वाक्यांश और अस्पष्ट स्थान अवरुद्ध रहते हैं।'),
 'it': ('Zoom carattere del terminale…',
        'Attiva zoom',
        'Ingrandisci tutte le schede del terminale',
        'Ripristina lo zoom di ogni scheda al riavvio',
        'Mostra brevemente la dimensione del carattere',
        'Passo dello zoom (1–5)',
        'Dimensione carattere',
        'In Impostazioni → Aspetto → Zoom carattere del terminale, configura zoom, passo, tutte le schede, ripristino '
        'al riavvio e indicazione della dimensione. Il carattere globale non cambia. VT disegna i caratteri larghi su '
        'due celle e forma insieme le parole arabe e persiane. Il cursore Bash via mouse resta bloccato se la '
        'corrispondenza è ambigua, soprattutto con input RTL. Le parole arabe e persiane con lo stesso stile separate '
        'da un solo spazio vengono formate come una frase. La selezione visiva del testo resta limitata. Ctrl+C '
        'annulla l’input Bash non ancora eseguito. La vecchia riga può restare visibile con ^C; un nuovo prompt indica '
        'l’annullamento. Viene verificato anche un clic nella posizione corrente del cursore. La selezione in VT '
        'comprende interamente i caratteri larghi e le frasi RTL con forme contestuali, copiandoli nell’ordine logico '
        "originale. La selezione di singole lettere all’interno di tali frasi non è ancora disponibile. Nell'input "
        'misto di Bash con lettere arabe o persiane, è possibile fare clic nelle zone non ambigue esterne alla frase '
        "RTL modellata. I clic all'interno della frase restano bloccati. I numeri tra parole RTL e i segni di "
        'punteggiatura arabi appropriati seguiti da uno spazio possono essere visualizzati nella stessa frase. Queste '
        'frasi vengono copiate per intero; i clic per spostare il cursore al loro interno restano bloccati. Nelle '
        'frasi numeriche RTL supportate, il cursore di Bash può essere spostato con il mouse fuori dalla frase; al suo '
        'interno resta bloccato. Eccezione: trascinando normalmente all’interno di una singola frase RTL, si possono '
        'selezionare singolarmente i gruppi di grafemi con corrispondenza univoca. In caso di ambiguità o uscita dalla '
        'frase, resta la selezione dell’intera frase; lo spostamento del cursore con il mouse al suo interno rimane '
        'bloccato. Per selezionare un singolo carattere, trascina brevemente con il pulsante sinistro del mouse nella '
        'sua area visibile e rilascialo. Un semplice clic non seleziona nulla. Ulteriore eccezione: Ctrl+clic '
        '(Cmd+clic su macOS) può posizionare il cursore tra gruppi di caratteri associati senza ambiguità all’interno '
        'di una singola parola araba o persiana. Un cursore sottile indica il punto di inserimento. I limiti delle '
        'parole, le frasi numeriche e le posizioni ambigue restano bloccati.'),
 'ja': ('端末フォントのズーム…',
        'ズームを有効にする',
        'すべての端末タブをズーム',
        '再起動時に各タブのズームを復元',
        'フォントサイズを一時表示',
        'ズーム刻み (1–5)',
        'フォントサイズ',
        '設定 → 外観 → 端末フォントのズームで、有効化、刻み、全タブ、再起動時の復元、サイズ表示を設定します。全体のフォントは変わりません。VT '
        'は幅広文字を2セルに描画し、アラビア語とペルシア語の単語をまとめて整形します。対応が曖昧な場合、特に RTL 入力では Bash のマウスによるカーソル移動を禁止します。 '
        '同じ書式で1つの空白で区切られたアラビア語とペルシア語の単語は、まとまった句として整形されます。画面上のテキスト選択には引き続き制限があります。 Ctrl+C は Bash の未実行の入力を取り消します。以前の行が '
        '^C とともに表示されたままになることがあります。新しいプロンプトは取り消しを示します。現在のカーソル位置へのクリックも検証されます。 VT の選択では幅広文字と整形済みの RTL '
        'フレーズを全体として選び、元の論理順序でコピーします。そのようなフレーズ内の個々の文字の選択にはまだ対応していません。 アラビア文字やペルシア文字を含む混在した Bash 入力では、字形整形された RTL '
        'フレーズの外側で位置が明確な領域をマウスでクリックできます。フレーズ内部のクリックは引き続き無効です。 RTL '
        'の単語間にある数字や、空白が続く適切なアラビア語の句読点は、同じフレーズとして表示できます。これらのフレーズは全体がコピーされ、内部でクリックしてカーソルを移動する操作は引き続き無効です。 対応する RTL '
        '数値フレーズでは、フレーズの外側で Bash カーソルをマウスで移動できます。内部での移動は引き続き無効です。 '
        '例外：単一のRTLフレーズ内で通常のドラッグを行うと、位置が一意に対応する書記素のまとまりを個別に選択できます。対応が曖昧な場合やフレーズの外へドラッグした場合はフレーズ全体を選択し、内部でのマウスによるカーソル移動は引き続き禁止されます。 '
        '1文字を選択するには、表示領域内でマウスの左ボタンを短くドラッグして放します。単なるクリックでは選択されません。 '
        '追加の例外：単独のアラビア語またはペルシャ語の単語内で対応が明確な文字グループ間に、Ctrl+クリック（macOSではCmd+クリック）でカーソルを移動できます。細いカーソルが挿入位置を示します。単語の境界、数値を含む句、曖昧な位置は引き続き無効です。'),
 'ko': ('터미널 글꼴 확대/축소…',
        '확대/축소 활성화',
        '모든 터미널 탭 확대/축소',
        '재시작할 때 각 탭의 확대/축소 복원',
        '글꼴 크기 잠시 표시',
        '확대/축소 간격 (1–5)',
        '글꼴 크기',
        '설정 → 모양 → 터미널 글꼴 확대/축소에서 활성화, 간격, 모든 탭, 재시작 복원 및 크기 표시를 설정합니다. 전역 글꼴은 바뀌지 않습니다. VT는 넓은 문자를 두 셀에 그리고 아랍어와 '
        '페르시아어 단어를 함께 조형합니다. 특히 RTL 입력처럼 매핑이 불명확하면 Bash 마우스 커서 이동은 차단됩니다. 동일한 서식의 아랍어와 페르시아어 단어가 공백 하나로 구분되면 하나의 구절로 '
        '조형됩니다. 시각적 텍스트 선택은 여전히 제한됩니다. Ctrl+C는 아직 실행하지 않은 Bash 입력을 취소합니다. 이전 줄이 ^C와 함께 남아 있을 수 있으며 새 프롬프트는 취소를 나타냅니다. '
        '현재 커서 위치를 클릭하는 경우도 확인합니다. VT에서는 너비가 넓은 문자와 형태가 조정된 RTL 구절 전체를 선택하고 원래의 논리적 순서로 복사합니다. 이러한 구절 안에서 개별 글자를 선택하는 '
        '기능은 아직 지원하지 않습니다. 아랍어 또는 페르시아어 문자가 포함된 혼합 Bash 입력에서는 형태가 조정된 RTL 구문 외부의 위치가 명확한 영역을 마우스로 클릭할 수 있습니다. 구문 내부 '
        '클릭은 계속 차단됩니다. RTL 단어 사이의 숫자와 공백이 뒤따르는 적절한 아랍어 문장 부호를 같은 구문으로 표시할 수 있습니다. 이러한 구문은 전체가 복사되며 내부에서 클릭하여 커서를 이동하는 '
        '기능은 계속 차단됩니다. 지원되는 RTL 숫자 구문의 바깥에서는 마우스로 Bash 커서를 이동할 수 있으며, 구문 내부에서는 계속 차단됩니다. 예외: 하나의 RTL 구문 안에서 일반적으로 '
        '드래그하면 위치 대응이 명확한 문자소 묶음을 개별적으로 선택할 수 있습니다. 대응이 모호하거나 구문 밖으로 드래그하면 구문 전체 선택을 유지하며, 내부의 마우스 커서 이동은 계속 차단됩니다. 한 '
        '글자를 선택하려면 표시 영역 안에서 마우스 왼쪽 버튼을 짧게 끌었다 놓습니다. 단순 클릭으로는 선택되지 않습니다. 추가 예외: Ctrl+클릭(macOS에서는 Cmd+클릭)으로 단일 아랍어 또는 '
        '페르시아어 단어 안의 명확하게 대응되는 문자 그룹 사이에 커서를 놓을 수 있습니다. 가는 커서가 삽입 위치를 표시합니다. 단어 경계, 숫자 구절 및 모호한 위치는 계속 차단됩니다.'),
 'nl': ('Terminallettertype zoomen…',
        'Zoom inschakelen',
        'Alle terminaltabbladen zoomen',
        'Zoom per tabblad herstellen bij herstart',
        'Lettergrootte kort tonen',
        'Zoomstap (1–5)',
        'Lettergrootte',
        'Via Instellingen → Uiterlijk → Terminallettertype zoomen stel je zoom, stap, alle tabbladen, herstel bij '
        'herstart en grootte-indicatie in. Het algemene lettertype verandert niet. VT tekent brede tekens over twee '
        'cellen en vormt Arabische en Perzische woorden samen. De Bash-muiscursor blijft geblokkeerd bij een '
        'onduidelijke koppeling, vooral bij RTL-invoer. Arabische en Perzische woorden met dezelfde opmaak en één '
        'spatie ertussen worden als één woordgroep gevormd. Visuele tekstselectie blijft beperkt. Ctrl+C annuleert nog '
        'niet uitgevoerde Bash-invoer. De oude regel kan zichtbaar blijven met ^C; een nieuwe prompt geeft de '
        'annulering aan. Ook een klik op de huidige cursorpositie wordt gecontroleerd. Selecteren in VT omvat brede '
        'tekens en gevormde RTL-frases in hun geheel en kopieert ze in de oorspronkelijke logische volgorde. '
        'Afzonderlijke letters binnen zulke frases selecteren is nog niet mogelijk. In gemengde Bash-invoer met '
        'Arabische of Perzische letters zijn muisklikken mogelijk in eenduidige gebieden buiten de gevormde RTL-frase. '
        'Klikken binnen de frase blijven geblokkeerd. Getallen tussen RTL-woorden en geschikte Arabische leestekens '
        'gevolgd door een spatie kunnen in dezelfde frase worden weergegeven. Zulke frasen worden in hun geheel '
        'gekopieerd; klikken om de cursor erin te verplaatsen blijft geblokkeerd. Bij ondersteunde RTL-frases met '
        'getallen kan de Bash-cursor met de muis buiten de frase worden verplaatst; binnen de frase blijft dit '
        'geblokkeerd. Uitzondering: bij normaal slepen binnen één RTL-frase kunnen eenduidig gekoppelde grafeemgroepen '
        'afzonderlijk worden geselecteerd. Bij dubbelzinnigheid of slepen buiten de frase blijft de hele frase '
        'geselecteerd; muisgestuurde cursorverplaatsing binnen de frase blijft geblokkeerd. Om één teken te '
        'selecteren, sleept u kort met de linkermuisknop binnen het zichtbare gebied ervan en laat u los. Een gewone '
        'klik selecteert niets. Extra uitzondering: Ctrl+klik (Cmd+klik op macOS) kan de cursor tussen eenduidig '
        'gekoppelde tekengroepen binnen één Arabisch of Perzisch woord plaatsen. Een dunne cursor toont daar het '
        'invoegpunt. Woordgrenzen, numerieke woordgroepen en onduidelijke posities blijven geblokkeerd.'),
 'pl': ('Powiększenie czcionki terminala…',
        'Włącz powiększenie',
        'Powiększ wszystkie karty terminala',
        'Przywróć powiększenie każdej karty po restarcie',
        'Pokaż krótko rozmiar czcionki',
        'Krok powiększenia (1–5)',
        'Rozmiar czcionki',
        'W Ustawienia → Wygląd → Powiększenie czcionki terminala ustaw powiększenie, krok, wszystkie karty, '
        'przywracanie po restarcie i wskazanie rozmiaru. Czcionka globalna nie zmienia się. VT rysuje szerokie znaki w '
        'dwóch komórkach i łącznie kształtuje słowa arabskie oraz perskie. Ruch kursora Bash myszą pozostaje '
        'zablokowany przy niejasnym mapowaniu, zwłaszcza dla wejścia RTL. Słowa arabskie i perskie o tym samym stylu, '
        'rozdzielone pojedynczą spacją, są kształtowane jako fraza. Wizualne zaznaczanie tekstu nadal ma ograniczenia. '
        'Ctrl+C anuluje niewykonane jeszcze polecenie Bash. Stary wiersz może pozostać widoczny z ^C; nowy monit '
        'oznacza anulowanie. Sprawdzane jest również kliknięcie w bieżącą pozycję kursora. Zaznaczanie w VT obejmuje '
        'całe szerokie znaki i ukształtowane frazy RTL oraz kopiuje je w pierwotnej kolejności logicznej. Zaznaczanie '
        'pojedynczych liter wewnątrz takich fraz nie jest jeszcze dostępne. W mieszanym tekście wejściowym Bash z '
        'literami arabskimi lub perskimi można klikać myszą w jednoznacznie przypisanych obszarach poza ukształtowaną '
        'frazą RTL. Kliknięcia wewnątrz frazy pozostają zablokowane. Liczby między słowami RTL oraz odpowiednie '
        'arabskie znaki interpunkcyjne, po których występuje spacja, mogą być wyświetlane w tej samej frazie. Takie '
        'frazy są kopiowane w całości; kliknięcia przesuwające kursor wewnątrz pozostają zablokowane. W obsługiwanych '
        'frazach liczbowych RTL można przesuwać kursor Bash myszą poza frazą; wewnątrz pozostaje to zablokowane. '
        'Wyjątek: podczas zwykłego przeciągania w obrębie jednej frazy RTL można osobno zaznaczać jednoznacznie '
        'przyporządkowane grupy grafemów. W razie niejednoznaczności lub wyjścia poza frazę pozostaje zaznaczenie '
        'całej frazy; przesuwanie kursora myszą w jej obrębie nadal jest zablokowane. Aby zaznaczyć pojedynczy znak, '
        'przeciągnij krótko lewym przyciskiem myszy w jego widocznym obszarze i zwolnij przycisk. Zwykłe kliknięcie '
        'niczego nie zaznacza. Dodatkowy wyjątek: Ctrl+kliknięcie (Cmd+kliknięcie w macOS) może umieścić kursor '
        'pomiędzy jednoznacznie przyporządkowanymi grupami znaków w pojedynczym słowie arabskim lub perskim. Cienki '
        'kursor wskazuje punkt wstawiania. Granice słów, frazy liczbowe i niejednoznaczne pozycje pozostają '
        'zablokowane.'),
 'ru': ('Масштаб шрифта терминала…',
        'Включить масштабирование',
        'Масштабировать все вкладки терминала',
        'Восстанавливать масштаб каждой вкладки при перезапуске',
        'Кратко показывать размер шрифта',
        'Шаг масштабирования (1–5)',
        'Размер шрифта',
        'В Настройки → Внешний вид → Масштаб шрифта терминала настройте масштаб, шаг, все вкладки, восстановление и '
        'показ размера. Общий шрифт не меняется. VT рисует широкие символы в двух ячейках и совместно формирует '
        'арабские и персидские слова. Перемещение курсора Bash мышью блокируется при неоднозначном соответствии, '
        'особенно при вводе RTL. Арабские и персидские слова с одинаковым оформлением, разделённые одним пробелом, '
        'формируются как единая фраза. Визуальное выделение текста по-прежнему ограничено. Ctrl+C отменяет ещё не '
        'выполненный ввод Bash. Старая строка может остаться видимой с ^C; новое приглашение означает отмену. Щелчок в '
        'текущей позиции курсора также проверяется. Выделение в VT охватывает широкие символы и сформированные фразы '
        'RTL целиком и копирует их в исходном логическом порядке. Выделение отдельных букв внутри таких фраз пока '
        'недоступно. В смешанном вводе Bash с арабскими или персидскими буквами щелчки мышью допустимы в однозначно '
        'определяемых областях за пределами сформированной RTL-фразы. Щелчки внутри фразы остаются заблокированными. '
        'Числа между словами RTL и подходящие арабские знаки препинания с последующим пробелом могут отображаться в '
        'одной фразе. Такие фразы копируются целиком; перемещение курсора щелчком внутри фразы остаётся '
        'заблокированным. В поддерживаемых числовых фразах RTL перемещение курсора Bash мышью возможно за пределами '
        'фразы; внутри оно по-прежнему заблокировано. Исключение: при обычном перетаскивании внутри одной фразы RTL '
        'можно отдельно выделять группы графем с однозначным соответствием позиций. При неоднозначности или выходе за '
        'пределы фразы сохраняется выделение всей фразы; перемещение курсора мышью внутри неё по-прежнему '
        'заблокировано. Чтобы выделить один символ, немного протяните мышь с нажатой левой кнопкой внутри его видимой '
        'области и отпустите кнопку. Обычный щелчок ничего не выделяет. Дополнительное исключение: Ctrl+щелчок '
        '(Cmd+щелчок в macOS) позволяет поставить курсор между однозначно сопоставленными группами символов внутри '
        'одного арабского или персидского слова. Тонкий курсор показывает место вставки. Границы слов, числовые фразы '
        'и неоднозначные позиции остаются заблокированными.'),
 'sv': ('Zooma terminalteckensnitt…',
        'Aktivera zoom',
        'Zooma alla terminalflikar',
        'Återställ varje fliks zoom vid omstart',
        'Visa teckenstorleken kort',
        'Zoomsteg (1–5)',
        'Teckenstorlek',
        'Under Inställningar → Utseende → Zooma terminalteckensnitt ställer du in zoom, steg, alla flikar, '
        'återställning och storleksvisning. Det globala teckensnittet ändras inte. VT ritar breda tecken över två '
        'celler och formar arabiska och persiska ord tillsammans. Bash-markören med musen förblir spärrad vid otydlig '
        'mappning, särskilt vid RTL-inmatning. Arabiska och persiska ord med samma formatering och ett mellanrum '
        'mellan sig formas som en fras. Visuell textmarkering är fortfarande begränsad. Ctrl+C avbryter ännu inte körd '
        'Bash-inmatning. Den gamla raden kan visas med ^C; en ny prompt visar att inmatningen avbrutits. Klick på '
        'markörens aktuella position kontrolleras också. Markering i VT omfattar hela breda tecken och formade '
        'RTL-fraser och kopierar dem i ursprunglig logisk ordning. Markering av enskilda bokstäver i sådana fraser är '
        'ännu inte tillgänglig. I blandad Bash-inmatning med arabiska eller persiska bokstäver kan man klicka med '
        'musen i entydiga områden utanför den formade RTL-frasen. Klick inuti frasen är fortfarande blockerade. Tal '
        'mellan RTL-ord och lämpliga arabiska skiljetecken följda av ett mellanslag kan visas i samma fras. Sådana '
        'fraser kopieras i sin helhet; klick för att flytta markören inom frasen är fortsatt blockerade. För '
        'RTL-fraser med tal som stöds kan Bash-markören flyttas med musen utanför frasen; inuti är det fortfarande '
        'blockerat. Undantag: vid vanlig dragning inom en enda RTL-fras kan entydigt mappade grafemgrupper markeras '
        'var för sig. Vid tvetydighet eller dragning utanför frasen behålls markering av hela frasen; musstyrd '
        'markörförflyttning inuti är fortfarande spärrad. Markera ett enskilt tecken genom att dra kort med vänster '
        'musknapp inom dess synliga område och släppa. Ett vanligt klick markerar ingenting. Ytterligare undantag: '
        'Ctrl+klick (Cmd+klick på macOS) kan placera markören mellan entydigt mappade teckengrupper i ett enskilt '
        'arabiskt eller persiskt ord. En tunn markör visar infogningspunkten. Ordgränser, numeriska fraser och '
        'tvetydiga positioner förblir blockerade.'),
 'th': ('ซูมแบบอักษรเทอร์มินัล…',
        'เปิดใช้งานการซูม',
        'ซูมทุกแท็บเทอร์มินัล',
        'คืนค่าการซูมแต่ละแท็บเมื่อเริ่มใหม่',
        'แสดงขนาดแบบอักษรชั่วครู่',
        'ขั้นการซูม (1–5)',
        'ขนาดแบบอักษร',
        'ใน การตั้งค่า → รูปลักษณ์ → ซูมแบบอักษรเทอร์มินัล ให้ตั้งค่าการซูม ขั้น ทุกแท็บ การคืนค่า และการแสดงขนาด '
        'แบบอักษรส่วนกลางไม่เปลี่ยน VT วาดอักขระกว้างในสองเซลล์และจัดรูปคำอาหรับและเปอร์เซียร่วมกัน '
        'การเลื่อนเคอร์เซอร์ Bash ด้วยเมาส์จะถูกปิดกั้นเมื่อการจับคู่ไม่ชัดเจน โดยเฉพาะอินพุต RTL '
        'คำภาษาอาหรับและเปอร์เซียที่มีรูปแบบเดียวกันและคั่นด้วยช่องว่างหนึ่งช่องจะถูกจัดรูปเป็นวลีเดียว '
        'การเลือกข้อความจากตำแหน่งที่แสดงยังมีข้อจำกัด Ctrl+C ยกเลิกข้อความป้อน Bash ที่ยังไม่ได้เรียกใช้ '
        'บรรทัดเดิมอาจยังปรากฏพร้อม ^C โดยพรอมต์ใหม่แสดงว่ามีการยกเลิก '
        'การคลิกที่ตำแหน่งเคอร์เซอร์ปัจจุบันจะได้รับการตรวจสอบด้วย การเลือกข้อความใน VT จะครอบคลุมอักขระกว้างและวลี '
        'RTL ที่จัดรูปอักษรแล้วทั้งหน่วย และคัดลอกตามลำดับเชิงตรรกะเดิม '
        'ยังไม่สามารถเลือกตัวอักษรทีละตัวภายในวลีดังกล่าวได้ ในการป้อนข้อมูล Bash แบบผสมที่มีอักษรอาหรับหรือเปอร์เซีย '
        'สามารถคลิกเมาส์ในบริเวณที่ระบุตำแหน่งได้ชัดเจนนอกวลี RTL ที่จัดรูปอักษรแล้ว การคลิกภายในวลียังคงถูกปิดกั้น '
        'ตัวเลขระหว่างคำ RTL และเครื่องหมายวรรคตอนอาหรับที่เหมาะสมซึ่งตามด้วยช่องว่างสามารถแสดงในวลีเดียวกันได้ '
        'วลีเหล่านี้จะถูกคัดลอกทั้งวลี การคลิกเพื่อย้ายเคอร์เซอร์ภายในวลียังคงถูกปิดกั้น ในวลี RTL '
        'ที่มีตัวเลขและรองรับ สามารถใช้เมาส์ย้ายเคอร์เซอร์ Bash นอกวลีได้ แต่ภายในวลียังคงถูกปิดกั้น ข้อยกเว้น: '
        'เมื่อคลิกลากตามปกติภายในวลี RTL เดียว สามารถเลือกกลุ่มอักขระที่ระบุตำแหน่งได้ชัดเจนแยกกันได้ '
        'หากตำแหน่งกำกวมหรือลากออกนอกวลี จะยังเลือกทั้งวลี และการย้ายเคอร์เซอร์ด้วยเมาส์ภายในวลียังคงถูกปิดกั้น '
        'หากต้องการเลือกอักขระเดียว ให้กดปุ่มเมาส์ซ้ายแล้วลากเล็กน้อยภายในพื้นที่ที่มองเห็นของอักขระนั้นก่อนปล่อย '
        'การคลิกอย่างเดียวจะไม่เลือกอะไร ข้อยกเว้นเพิ่มเติม: Ctrl+คลิก (Cmd+คลิกบน macOS) '
        'สามารถวางเคอร์เซอร์ระหว่างกลุ่มอักขระที่จับคู่ได้ชัดเจนภายในคำภาษาอาหรับหรือเปอร์เซียคำเดียว '
        'เคอร์เซอร์แบบบางแสดงตำแหน่งแทรก ขอบคำ วลีที่มีตัวเลข และตำแหน่งกำกวมยังคงถูกปิดกั้น'),
 'tr': ('Terminal yazı tipi yakınlaştırma…',
        'Yakınlaştırmayı etkinleştir',
        'Tüm terminal sekmelerini yakınlaştır',
        'Yeniden başlatınca her sekmenin yakınlaştırmasını geri yükle',
        'Yazı boyutunu kısaca göster',
        'Yakınlaştırma adımı (1–5)',
        'Yazı boyutu',
        'Ayarlar → Görünüm → Terminal yazı tipi yakınlaştırma bölümünde yakınlaştırmayı, adımı, tüm sekmeleri, geri '
        'yüklemeyi ve boyut göstergesini ayarlayın. Genel yazı tipi değişmez. VT geniş karakterleri iki hücreye çizer '
        've Arapça ile Farsça sözcükleri birlikte biçimlendirir. Eşleme belirsizse, özellikle RTL girişinde, Bash fare '
        'imleci engellenir. Aynı biçimdeki ve tek boşlukla ayrılmış Arapça ve Farsça sözcükler bir ifade olarak '
        'biçimlendirilir. Görsel metin seçimi hâlâ sınırlıdır. Ctrl+C henüz çalıştırılmamış Bash girdisini iptal eder. '
        'Eski satır ^C ile görünür kalabilir; yeni istem iptali gösterir. İmlecin mevcut konumuna tıklama da '
        "doğrulanır. VT'de seçim, geniş karakterlerin ve biçimlendirilmiş RTL ifadelerinin tamamını kapsar ve bunları "
        'özgün mantıksal sırayla kopyalar. Bu ifadelerin içinde tek tek harf seçimi henüz kullanılamaz. Arapça veya '
        'Farsça harfler içeren karma Bash girdisinde, biçimlendirilmiş RTL ifadesinin dışındaki konumu kesin olarak '
        'belirlenebilen alanlara fareyle tıklanabilir. İfade içindeki tıklamalar engellenmeye devam eder. RTL '
        'sözcükleri arasındaki sayılar ve ardından boşluk gelen uygun Arapça noktalama işaretleri aynı ifadede '
        'gösterilebilir. Bu ifadeler bir bütün olarak kopyalanır; ifade içinde tıklayarak imleci taşıma engellenmeye '
        'devam eder. Desteklenen sayısal RTL ifadelerinde Bash imleci fareyle ifadenin dışında taşınabilir; içinde bu '
        'işlem engellenmeye devam eder. İstisna: tek bir RTL ifadesi içinde normal sürükleme yaparken konumu kesin '
        'olarak eşlenen grafem grupları ayrı ayrı seçilebilir. Eşleme belirsizse veya ifade dışına sürüklenirse tüm '
        'ifade seçilir; ifade içinde fareyle imleç hareketi engellenmeye devam eder. Tek bir karakteri seçmek için sol '
        'fare düğmesini görünür alanı içinde kısa bir mesafe sürükleyip bırakın. Yalnızca tıklamak hiçbir şey seçmez. '
        'Ek istisna: Ctrl+tıklama (macOS’ta Cmd+tıklama), tek bir Arapça veya Farsça sözcük içindeki eşlemesi kesin '
        'karakter grupları arasına imleci yerleştirebilir. İnce bir imleç ekleme noktasını gösterir. Sözcük sınırları, '
        'sayısal ifadeler ve belirsiz konumlar engellenmeye devam eder.'),
 'uk': ('Масштаб шрифту термінала…',
        'Увімкнути масштабування',
        'Масштабувати всі вкладки термінала',
        'Відновлювати масштаб кожної вкладки після перезапуску',
        'Коротко показувати розмір шрифту',
        'Крок масштабування (1–5)',
        'Розмір шрифту',
        'У Налаштування → Вигляд → Масштаб шрифту термінала налаштуйте масштаб, крок, усі вкладки, відновлення й показ '
        'розміру. Загальний шрифт не змінюється. VT малює широкі символи у двох клітинках і разом формує арабські та '
        'перські слова. Переміщення курсора Bash мишею заблоковане за неоднозначного зіставлення, зокрема введення '
        'RTL. Арабські та перські слова з однаковим оформленням, розділені одним пробілом, формуються як єдина фраза. '
        'Візуальне виділення тексту залишається обмеженим. Ctrl+C скасовує ще не виконане введення Bash. Старий рядок '
        'може залишатися видимим із ^C; нове запрошення означає скасування. Клацання в поточній позиції курсора також '
        'перевіряється. Виділення у VT охоплює широкі символи та сформовані фрази RTL цілком і копіює їх у початковому '
        'логічному порядку. Виділення окремих літер усередині таких фраз ще недоступне. У змішаному введенні Bash з '
        'арабськими або перськими літерами можна клацати мишею в однозначно визначених областях поза сформованою '
        'RTL-фразою. Клацання всередині фрази залишаються заблокованими. Числа між словами RTL та відповідні арабські '
        'розділові знаки, після яких є пробіл, можуть відображатися в одній фразі. Такі фрази копіюються повністю; '
        'переміщення курсора клацанням усередині фрази залишається заблокованим. У підтримуваних числових фразах RTL '
        'переміщення курсора Bash мишею можливе поза фразою; всередині воно залишається заблокованим. Виняток: під час '
        'звичайного перетягування в межах однієї фрази RTL можна окремо виділяти групи графем з однозначним '
        'зіставленням позицій. У разі неоднозначності або виходу за межі фрази зберігається виділення всієї фрази; '
        'переміщення курсора мишею всередині неї й надалі заблоковане. Щоб виділити один символ, трохи протягніть мишу '
        'із затиснутою лівою кнопкою в межах його видимої області та відпустіть кнопку. Звичайне клацання нічого не '
        'виділяє. Додатковий виняток: Ctrl+клацання (Cmd+клацання в macOS) дає змогу розмістити курсор між однозначно '
        'зіставленими групами символів усередині одного арабського або перського слова. Тонкий курсор показує місце '
        'вставлення. Межі слів, числові фрази та неоднозначні позиції залишаються заблокованими.'),
 'vi': ('Thu phóng phông chữ terminal…',
        'Bật thu phóng',
        'Thu phóng mọi thẻ terminal',
        'Khôi phục mức thu phóng từng thẻ khi khởi động lại',
        'Hiện nhanh cỡ chữ',
        'Bước thu phóng (1–5)',
        'Cỡ chữ',
        'Trong Cài đặt → Giao diện → Thu phóng phông chữ terminal, đặt thu phóng, bước, mọi thẻ, khôi phục và hiển thị '
        'cỡ chữ. Phông chữ chung không đổi. VT vẽ ký tự rộng trên hai ô và tạo hình chung các từ Ả Rập, Ba Tư. Di '
        'chuyển con trỏ Bash bằng chuột vẫn bị chặn khi ánh xạ không rõ ràng, nhất là đầu vào RTL. Các từ tiếng Ả Rập '
        'và Ba Tư có cùng định dạng, ngăn cách bằng một dấu cách, được tạo hình thành một cụm từ. Lựa chọn văn bản '
        'trực quan vẫn còn hạn chế. Ctrl+C hủy nội dung nhập Bash chưa được thực thi. Dòng cũ có thể vẫn hiển thị cùng '
        '^C; dấu nhắc mới cho biết đã hủy. Thao tác nhấp vào vị trí con trỏ hiện tại cũng được xác minh. Trong VT, '
        'vùng chọn bao gồm toàn bộ ký tự rộng và cụm RTL đã định hình, rồi sao chép chúng theo thứ tự logic ban đầu. '
        'Chưa thể chọn từng chữ cái trong các cụm này. Trong dữ liệu nhập Bash hỗn hợp có chữ Ả Rập hoặc Ba Tư, có thể '
        'nhấp chuột vào các vùng xác định được vị trí rõ ràng bên ngoài cụm RTL đã định hình chữ. Các lần nhấp bên '
        'trong cụm vẫn bị chặn. Các số giữa các từ RTL và dấu câu Ả Rập phù hợp có khoảng trắng theo sau có thể được '
        'hiển thị trong cùng một cụm từ. Các cụm từ này được sao chép toàn bộ; thao tác nhấp để di chuyển con trỏ bên '
        'trong cụm từ vẫn bị chặn. Với các cụm RTL có số được hỗ trợ, có thể di chuyển con trỏ Bash bằng chuột bên '
        'ngoài cụm; bên trong vẫn bị chặn. Ngoại lệ: khi kéo chuột bình thường trong một cụm RTL duy nhất, có thể chọn '
        'riêng các nhóm ký tự có vị trí được ánh xạ rõ ràng. Nếu ánh xạ không rõ ràng hoặc kéo ra ngoài cụm, vẫn chọn '
        'toàn bộ cụm; việc di chuyển con trỏ bằng chuột bên trong cụm vẫn bị chặn. Để chọn một ký tự, kéo nhẹ bằng nút '
        'chuột trái trong vùng hiển thị của ký tự rồi thả ra. Chỉ nhấp chuột không chọn gì. Ngoại lệ bổ sung: '
        'Ctrl+nhấp (Cmd+nhấp trên macOS) có thể đặt con trỏ giữa các nhóm ký tự có ánh xạ rõ ràng bên trong một từ '
        'tiếng Ả Rập hoặc tiếng Ba Tư. Con trỏ mảnh chỉ điểm chèn. Ranh giới từ, cụm chứa số và vị trí mơ hồ vẫn bị '
        'chặn.'),
 'zh': ('终端字体缩放…',
        '启用缩放',
        '缩放所有终端标签页',
        '重启时恢复各标签页缩放',
        '短暂显示字号',
        '缩放步长 (1–5)',
        '字号',
        '在设置 → 外观 → 终端字体缩放中配置启用、步长、所有标签页、重启恢复及字号显示。全局字体不变。VT 将宽字符绘制在两个单元格中，并对阿拉伯语和波斯语单词整体塑形。映射不明确时，尤其是 RTL '
        '输入，仍禁止通过鼠标移动 Bash 光标。 格式相同且以单个空格分隔的阿拉伯语和波斯语单词将作为一个短语整体塑形。可视文本选择仍有限制。 Ctrl+C 取消尚未执行的 Bash 输入。旧行可能仍显示并带有 '
        '^C；新的提示符表示已取消。单击当前光标位置也会经过验证。 VT 选择会包含完整的宽字符和经过字形处理的 RTL 短语，并按原始逻辑顺序复制。目前尚不支持逐字母选择这些短语中的内容。 在包含阿拉伯字母或波斯字母的混合 '
        'Bash 输入中，可以在已整形的 RTL 短语之外、位置明确的区域使用鼠标点击。短语内部的点击仍被禁止。 RTL '
        '单词之间的数字和后接空格的适当阿拉伯语标点可以在同一短语中显示。此类短语将整体复制；仍禁止在短语内部通过鼠标单击移动光标。 对于受支持的含数字 RTL 短语，可以在短语外通过鼠标移动 Bash '
        '光标；短语内部仍禁止此操作。 例外：在单个 RTL 短语内正常拖动时，可以单独选中位置映射明确的字素组。如果映射不明确或拖出短语，则仍选中整个短语；短语内部的鼠标光标移动仍被禁止。 '
        '若要选中单个字符，请按住鼠标左键，在该字符的可见区域内短距离拖动后松开。单击不会选中任何内容。 新增例外：在单个阿拉伯语或波斯语单词内，可使用 Ctrl+单击（macOS 上为 '
        'Cmd+单击）将光标定位到映射明确的字形组之间。细光标指示插入位置。单词边界、数字短语和存在歧义的位置仍被禁用。')}
