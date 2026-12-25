"""Group management UI and help strings."""
MANAGEMENT_KEYS = ('qg.grouped', 'qg.automatic', 'qg.manage', 'qg.project', 'qg.bind', 'qg.unbind', 'qg.dissolve', 'qg.dissolve_question', 'qg.invalid_name', 'qg.wrong_project', 'qg.bound_new_tab', 'qg.save_draft', 'qc.resize')
MANAGEMENT_ROWS = {'de': ('Gruppen ein-/ausklappbar anzeigen|Projektgruppen automatisch filtern|Gruppe verwalten…|Projektordner|Projektordner zuordnen…|Projektbindung lösen|Gruppe auflösen|Gruppe '
        'auflösen? Alle Befehle werden nach Ungruppiert verschoben.|Ungültiger oder bereits vergebener Gruppenname.|Projektordner stimmt nicht überein oder ist nicht '
        'bekannt.|Projektgebundene Befehle bitte im passenden bestehenden Tab ausführen.|Als Schnellbefehl speichern…|Breite der Schnellbefehlsleiste ändern',
        'In der Lupe Gruppenansicht und automatische Projektfilterung getrennt aktivieren. Gruppenüberschrift anklicken zum Ein-/Ausklappen; Befehle direkt ziehen: obere/untere '
        'Hälfte eines Befehls = davor/dahinter, Gruppenüberschrift = ans Ende. Gruppenwechsel nur bei gleicher Projektbindung; sonst den Befehl bearbeiten. Ziehen führt nichts '
        'aus. Rechtsklick auf eine benannte Überschrift oder Gruppe verwalten in der Lupe: umbenennen, auflösen (Befehle bleiben erhalten), einen lokalen Projektordner zuordnen '
        'oder lösen. Automatik zeigt globale und zum aktuellen Ordner passende Gruppen einschließlich Unterordnern. Projektgebundene Befehle und ihre Kürzel werden außerhalb des '
        'passenden Ordners oder bei unbekanntem Ordner abgelehnt; kein neuer Tab für diese Befehle. Linux nutzt den lokalen Shell-Ordner, andere Systeme den erfassten Tab-Ordner; '
        'kein Sicherheits-Sandboxing. Ordnerbindungen bleiben lokal, nicht im JSON-Export. Im Befehlseditor speichert Als Schnellbefehl speichern eine Kopie ohne Ausführung; '
        'Entwurf und Datei bleiben unverändert. Die Gruppenansicht ist standardmäßig aktiv. Befehle ohne Zuordnung erscheinen automatisch in der festen Gruppe „Ungruppiert“; '
        'diese bleibt global und kann nicht umbenannt oder aufgelöst werden. Die flache Ansicht bleibt wählbar. Den inneren Rand der geöffneten Schnellbefehlsleiste mit '
        'gedrückter linker Maustaste ziehen. Die Breite wird beim Loslassen gespeichert, getrennt für normale und kompakte Ansicht. Beim automatischen Einklappen bleibt die '
        'gespeicherte Breite erhalten.'),
 'en': ('Show collapsible groups|Automatically filter project groups|Manage group…|Project folder|Assign project folder…|Remove project binding|Dissolve group|Dissolve group? All '
        'commands remain ungrouped.|Invalid or already used group name.|Project folder does not match or is unknown.|Run project-bound commands in the matching existing tab.|Save '
        'as quick command…|Resize quick commands bar',
        'Enable grouped view and automatic project filtering separately in the magnifier dialog. Click a group heading to collapse or expand; drag commands directly: upper/lower '
        'half of an entry = before/after, group heading = append. Move between groups only with the same project binding; otherwise edit the command. Dragging executes nothing. '
        'Right-click a named heading or use Manage group in the filter: rename, dissolve (commands remain), assign or remove a local project folder. Automatic filtering shows '
        'global groups and those matching the current folder including subfolders. Bound commands and shortcuts are refused outside the matching or known folder; no new tab for '
        'these commands. Linux uses the local shell folder, other systems the tracked tab folder; this is not a security sandbox. Folder bindings stay local, not in JSON exports. '
        'Save as quick command in the editor saves a copy without execution; the draft and file remain unchanged. Grouped view is enabled by default. Unassigned commands '
        'automatically appear in the fixed Ungrouped section; it remains global and cannot be renamed or dissolved. Flat view is still available. Drag the inner edge of the '
        'expanded quick commands bar with the left mouse button held down. Width is saved on release, separately for normal and compact views. Auto-hide preserves the saved '
        'width.'),
 'ar': ('عرض مجموعات قابلة للطي|تصفية مجموعات المشاريع تلقائيًا|إدارة المجموعة…|مجلد المشروع|تعيين مجلد المشروع…|إزالة ربط المشروع|حل المجموعة|حل المجموعة؟ تبقى كل الأوامر بلا '
        'مجموعة.|اسم مجموعة غير صالح أو مستخدم.|مجلد المشروع غير مطابق أو غير معروف.|نفّذ الأوامر المرتبطة بالمشروع في علامة التبويب الحالية المطابقة.|حفظ كأمر سريع…|تغيير عرض '
        'شريط الأوامر السريعة',
        'فعّل عرض المجموعات والتصفية التلقائية بشكل مستقل من العدسة. انقر عنوان المجموعة لطيها أو توسيعها؛ اسحب الأوامر مباشرة: النصف العلوي أو السفلي للعنصر يعني قبله أو بعده، '
        'وعنوان المجموعة يعني الإضافة إلى النهاية. النقل بين المجموعات يتطلب نفس ارتباط المشروع؛ وإلا عدّل الأمر. السحب لا ينفذ شيئًا. انقر بالزر الأيمن على عنوان مسمى أو اختر '
        'إدارة المجموعة لإعادة التسمية أو الحل دون حذف الأوامر أو ربط مجلد محلي أو فصله. تظهر المجموعات العامة والمطابقة للمجلد الحالي وفروعه. تُرفض الأوامر المرتبطة واختصاراتها '
        'خارج المجلد المطابق أو عند جهله، ولا تُفتح علامة جديدة. يستخدم Linux مجلد الصدفة المحلي وغيره المجلد المتتبع؛ ليس عزلاً أمنيًا. الربط محلي ولا يُصدّر في JSON. يحفظ محرر '
        'الأوامر نسخة كأمر سريع دون تنفيذ أو تغيير المسودة والملف. عرض المجموعات مفعّل افتراضيًا. تظهر الأوامر غير المعيّنة تلقائيًا في مجموعة بلا مجموعة الثابتة، وهي عامة ولا '
        'يمكن إعادة تسميتها أو حلها. يظل العرض المسطح متاحًا. اسحب الحافة الداخلية لشريط الأوامر السريعة المفتوح مع الضغط على زر الفأرة الأيسر. يُحفظ العرض عند الإفلات بشكل مستقل '
        'للعرض العادي والمدمج. يحافظ الإخفاء التلقائي على العرض المحفوظ.'),
 'br': ('Mostrar grupos recolhíveis|Filtrar grupos de projetos automaticamente|Gerenciar grupo…|Pasta do projeto|Vincular pasta do projeto…|Remover vínculo do projeto|Dissolver '
        'grupo|Dissolver grupo? Todos os comandos ficam sem grupo.|Nome de grupo inválido ou já usado.|Pasta do projeto diferente ou desconhecida.|Execute comandos vinculados na '
        'aba existente correspondente.|Salvar como comando rápido…|Redimensionar barra de comandos rápidos',
        'Ative separadamente a visão de grupos e o filtro automático na lupa. Clique no título para recolher ou expandir; arraste diretamente: metade superior/inferior de um '
        'comando = antes/depois; título do grupo = fim. Mova entre grupos apenas com o mesmo vínculo de projeto; caso contrário, edite o comando. Arrastar não executa nada. '
        'Clique com o botão direito no título nomeado ou use Gerenciar grupo para renomear, dissolver sem apagar comandos, vincular ou desvincular uma pasta local. O filtro '
        'mostra grupos globais e os correspondentes à pasta e subpastas. Comandos vinculados e atalhos são recusados fora da pasta correta ou desconhecida; não abrem nova aba. '
        'Linux usa a pasta do shell local, outros sistemas a pasta rastreada; não é uma sandbox de segurança. Vínculos ficam locais, fora do JSON. No editor, salvar como comando '
        'rápido copia sem executar ou alterar o rascunho e arquivo. A exibição em grupos é ativada por padrão. Comandos sem atribuição aparecem automaticamente na seção fixa Sem '
        'grupo, que é global e não pode ser renomeada ou dissolvida. A lista plana continua disponível. Arraste a borda interna da barra de comandos rápidos aberta com o botão '
        'esquerdo do mouse pressionado. A largura é salva ao soltar, separadamente nas vistas normal e compacta. Ocultar automaticamente preserva a largura salva.'),
 'cs': ('Zobrazit sbalitelné skupiny|Automaticky filtrovat projektové skupiny|Spravovat skupinu…|Složka projektu|Přiřadit složku projektu…|Zrušit vazbu projektu|Zrušit '
        'skupinu|Zrušit skupinu? Příkazy zůstanou bez skupiny.|Neplatný nebo již použitý název skupiny.|Složka projektu neodpovídá nebo není známá.|Projektové příkazy spusťte v '
        'odpovídající existující kartě.|Uložit jako rychlý příkaz…|Změnit šířku panelu rychlých příkazů',
        'V lupě zapněte samostatně skupinové zobrazení a automatický filtr. Kliknutím na nadpis skupinu sbalíte nebo rozbalíte; přetahujte přímo: horní/dolní polovina položky = '
        'před/za, nadpis skupiny = na konec. Mezi skupinami přesouvejte jen se stejnou vazbou projektu; jinak příkaz upravte. Přetažení nic nespouští. Pravým kliknutím na '
        'pojmenovaný nadpis nebo správou skupiny ji přejmenujete, zrušíte bez mazání příkazů či připojíte nebo odpojíte místní složku. Filtr ukazuje globální skupiny a skupiny '
        'odpovídající složce včetně podsložek. Vázané příkazy a zkratky jsou mimo odpovídající či známou složku odmítnuty, bez nové karty. Linux používá místní složku shellu, '
        'jiné systémy sledovanou složku karty; nejde o bezpečnostní izolaci. Vazby se do JSON neexportují. Editor uloží kopii jako rychlý příkaz bez spuštění či změny konceptu a '
        'souboru. Seskupené zobrazení je ve výchozím stavu zapnuté. Nepřiřazené příkazy se automaticky zobrazují v pevné skupině Bez skupiny, která je globální a nelze ji '
        'přejmenovat ani zrušit. Ploché zobrazení zůstává dostupné. Táhněte vnitřní okraj rozbaleného panelu levým tlačítkem myši. Šířka se uloží po uvolnění zvlášť pro normální '
        'a kompaktní zobrazení. Automatické skrytí uloženou šířku zachová.'),
 'el': ('Εμφάνιση συμπτυσσόμενων ομάδων|Αυτόματο φιλτράρισμα ομάδων έργου|Διαχείριση ομάδας…|Φάκελος έργου|Σύνδεση φακέλου έργου…|Αφαίρεση σύνδεσης έργου|Διάλυση ομάδας|Διάλυση '
        'ομάδας; Οι εντολές μένουν χωρίς ομάδα.|Μη έγκυρο ή ήδη χρησιμοποιημένο όνομα ομάδας.|Ο φάκελος έργου δεν ταιριάζει ή είναι άγνωστος.|Εκτελέστε τις δεσμευμένες εντολές '
        'στην αντίστοιχη υπάρχουσα καρτέλα.|Αποθήκευση ως γρήγορη εντολή…|Αλλαγή πλάτους γραμμής γρήγορων εντολών',
        'Στον μεγεθυντικό φακό ενεργοποιήστε χωριστά την προβολή ομάδων και το αυτόματο φίλτρο. Κλικ στην επικεφαλίδα για σύμπτυξη ή ανάπτυξη· σύρετε απευθείας: πάνω/κάτω μισό '
        'εντολής = πριν/μετά, επικεφαλίδα = στο τέλος. Μεταφορά μεταξύ ομάδων μόνο με ίδια σύνδεση έργου, αλλιώς επεξεργαστείτε την εντολή. Η μεταφορά δεν εκτελεί τίποτα. Δεξί '
        'κλικ σε επώνυμη επικεφαλίδα ή διαχείριση ομάδας για μετονομασία, διάλυση χωρίς διαγραφή εντολών και σύνδεση ή αποσύνδεση τοπικού φακέλου. Εμφανίζονται καθολικές ομάδες '
        'και όσες αντιστοιχούν στον φάκελο και υποφακέλους. Δεσμευμένες εντολές και συντομεύσεις απορρίπτονται εκτός σωστού ή γνωστού φακέλου, χωρίς νέα καρτέλα. Linux '
        'χρησιμοποιεί τον τοπικό φάκελο κελύφους, άλλα συστήματα τον καταγεγραμμένο φάκελο· όχι απομόνωση ασφαλείας. Οι συνδέσεις δεν εξάγονται σε JSON. Ο επεξεργαστής αποθηκεύει '
        'αντίγραφο χωρίς εκτέλεση ή αλλαγή προσχεδίου και αρχείου. Η ομαδοποιημένη προβολή είναι ενεργή από προεπιλογή. Οι μη εκχωρημένες εντολές εμφανίζονται αυτόματα στη '
        'σταθερή καθολική ομάδα Χωρίς ομάδα, η οποία δεν μετονομάζεται ούτε διαλύεται. Η επίπεδη προβολή παραμένει διαθέσιμη. Σύρετε την εσωτερική άκρη της ανοικτής γραμμής με '
        'πατημένο το αριστερό κουμπί του ποντικιού. Το πλάτος αποθηκεύεται κατά την απελευθέρωση, χωριστά για κανονική και συμπαγή προβολή. Η αυτόματη απόκρυψη διατηρεί το '
        'πλάτος.'),
 'es': ('Mostrar grupos plegables|Filtrar grupos de proyectos automáticamente|Gestionar grupo…|Carpeta del proyecto|Asignar carpeta del proyecto…|Quitar vínculo del '
        'proyecto|Disolver grupo|¿Disolver el grupo? Los comandos quedarán sin grupo.|Nombre de grupo no válido o ya usado.|La carpeta del proyecto no coincide o se '
        'desconoce.|Ejecute los comandos vinculados en la pestaña existente correspondiente.|Guardar como comando rápido…|Cambiar ancho de la barra de comandos rápidos',
        'Active por separado la vista de grupos y el filtro automático en la lupa. Pulse el encabezado para plegar o desplegar; arrastre directamente: mitad superior/inferior de '
        'una orden = antes/después, encabezado = al final. Mueva entre grupos solo con el mismo vínculo de proyecto; en otro caso edite la orden. Arrastrar no ejecuta nada. Clic '
        'derecho en un encabezado con nombre o Gestionar grupo para renombrar, disolver sin borrar comandos, vincular o desvincular una carpeta local. El filtro muestra grupos '
        'globales y los de la carpeta actual y subcarpetas. Los comandos vinculados y sus atajos se rechazan fuera de la carpeta adecuada o desconocida; no se abre otra pestaña. '
        'Linux usa la carpeta del shell local, otros sistemas la registrada en la pestaña; no es aislamiento de seguridad. Los vínculos son locales, no se exportan en JSON. El '
        'editor guarda una copia como comando rápido sin ejecutar ni cambiar el borrador o archivo. La vista agrupada está activa por defecto. Los comandos no asignados aparecen '
        'automáticamente en la sección fija Sin grupo, global y sin posibilidad de renombrarla o disolverla. La vista plana sigue disponible. Arrastra el borde interior de la '
        'barra abierta con el botón izquierdo del ratón pulsado. El ancho se guarda al soltarlo, por separado para las vistas normal y compacta. La ocultación automática conserva '
        'el ancho guardado.'),
 'fa': ('نمایش گروه\u200cهای جمع\u200cشدنی|پالایش خودکار گروه\u200cهای پروژه|مدیریت گروه…|پوشهٔ پروژه|اختصاص پوشهٔ پروژه…|حذف پیوند پروژه|انحلال گروه|گروه منحل شود؟ همهٔ '
        'فرمان\u200cها بدون گروه باقی می\u200cمانند.|نام گروه نامعتبر یا تکراری است.|پوشهٔ پروژه مطابق نیست یا ناشناخته است.|فرمان\u200cهای وابسته به پروژه را در زبانهٔ موجود و '
        'مطابق اجرا کنید.|ذخیره به\u200cعنوان فرمان سریع…|تغییر عرض نوار فرمان\u200cهای سریع',
        'در ذره\u200cبین نمایش گروهی و پالایش خودکار را جداگانه فعال کنید. با کلیک روی عنوان گروه آن را باز یا بسته کنید؛ فرمان\u200cها را مستقیم بکشید: نیمهٔ بالا یا پایین هر '
        'فرمان یعنی قبل یا بعد، عنوان گروه یعنی انتهای گروه. انتقال بین گروه\u200cها فقط با پیوند پروژهٔ یکسان؛ در غیر این صورت فرمان را ویرایش کنید. کشیدن هیچ فرمانی را اجرا '
        'نمی\u200cکند. روی عنوان نام\u200cدار راست\u200cکلیک کنید یا مدیریت گروه را برای تغییر نام، انحلال بدون حذف فرمان\u200cها، اتصال یا قطع پوشهٔ محلی انتخاب کنید. '
        'گروه\u200cهای عمومی و مطابق با پوشهٔ جاری و زیرپوشه\u200cها نمایش داده می\u200cشوند. فرمان\u200cها و میانبرهای وابسته خارج از پوشهٔ مطابق یا در پوشهٔ ناشناخته رد '
        'می\u200cشوند؛ زبانهٔ جدید باز نمی\u200cشود. Linux از پوشهٔ پوستهٔ محلی و دیگر سیستم\u200cها از پوشهٔ ثبت\u200cشدهٔ زبانه استفاده می\u200cکنند؛ جداسازی امنیتی نیست. '
        'پیوندها محلی\u200cاند و در JSON صادر نمی\u200cشوند. ویرایشگر یک کپی را بدون اجرا یا تغییر پیش\u200cنویس و فایل ذخیره می\u200cکند. نمایش گروهی به\u200cطور پیش\u200cفرض '
        'فعال است. فرمان\u200cهای بدون تخصیص خودکار در گروه ثابت بدون گروه نمایش داده می\u200cشوند؛ این گروه سراسری است و نمی\u200cتوان آن را تغییر نام داد یا منحل کرد. نمایش تخت '
        'همچنان در دسترس است. لبهٔ داخلی نوار باز فرمان\u200cهای سریع را با نگه داشتن دکمهٔ چپ ماوس بکشید. عرض هنگام رها کردن، جداگانه برای نمای عادی و فشرده ذخیره می\u200cشود. '
        'پنهان\u200cسازی خودکار عرض ذخیره\u200cشده را حفظ می\u200cکند.'),
 'fr': ('Afficher les groupes repliables|Filtrer automatiquement les groupes de projet|Gérer le groupe…|Dossier du projet|Associer un dossier de projet…|Retirer le lien au '
        'projet|Dissoudre le groupe|Dissoudre le groupe ? Les commandes restent sans groupe.|Nom de groupe invalide ou déjà utilisé.|Dossier du projet différent ou '
        'inconnu.|Exécutez les commandes liées dans l’onglet existant correspondant.|Enregistrer comme commande rapide…|Redimensionner la barre de commandes rapides',
        'Activez séparément la vue groupée et le filtre automatique dans la loupe. Cliquez sur un titre pour replier ou déplier ; glissez directement : moitié haute/basse d’une '
        'commande = avant/après, titre du groupe = à la fin. Déplacez entre groupes uniquement si leur liaison de projet est identique ; sinon modifiez la commande. Le '
        'glisser-déposer n’exécute rien. Clic droit sur un titre nommé ou Gérer le groupe pour renommer, dissoudre sans supprimer les commandes, associer ou détacher un dossier '
        'local. Le filtre affiche les groupes globaux et ceux du dossier courant et de ses sous-dossiers. Commandes liées et raccourcis sont refusés hors du dossier correspondant '
        'ou inconnu ; pas de nouvel onglet. Linux utilise le dossier du shell local, les autres systèmes le dossier suivi ; ce n’est pas une isolation de sécurité. Les liens '
        'restent locaux, hors JSON. L’éditeur enregistre une copie sans exécuter ni modifier le brouillon ou fichier. La vue groupée est activée par défaut. Les commandes non '
        'attribuées apparaissent automatiquement dans la section fixe Sans groupe, globale et non renommable ni dissoluble. La vue à plat reste disponible. Faites glisser le bord '
        'intérieur de la barre ouverte en maintenant le bouton gauche de la souris. La largeur est enregistrée au relâchement, séparément pour les vues normale et compacte. Le '
        'masquage automatique conserve cette largeur.'),
 'hi': ('सिमटने वाले समूह दिखाएँ|प्रोजेक्ट समूह अपने आप फ़िल्टर करें|समूह प्रबंधित करें…|प्रोजेक्ट फ़ोल्डर|प्रोजेक्ट फ़ोल्डर जोड़ें…|प्रोजेक्ट संबंध हटाएँ|समूह भंग करें|समूह भंग '
        'करें? सभी कमांड बिना समूह के रहेंगी।|समूह का नाम अमान्य है या पहले से उपयोग में है।|प्रोजेक्ट फ़ोल्डर मेल नहीं खाता या अज्ञात है।|प्रोजेक्ट से जुड़े कमांड मेल खाते '
        'मौजूदा टैब में चलाएँ।|त्वरित कमांड के रूप में सहेजें…|त्वरित आदेश पट्टी की चौड़ाई बदलें',
        'आवर्धक में समूह दृश्य और स्वतः फ़िल्टर अलग-अलग चालू करें। शीर्षक पर क्लिक करके समूह खोलें या समेटें; आदेश सीधे खींचें: प्रविष्टि का ऊपरी/निचला आधा = पहले/बाद में, समूह '
        'शीर्षक = अंत में। समान परियोजना संबंध वाले समूहों के बीच ही ले जाएँ; अन्यथा आदेश संपादित करें। खींचने से कोई आदेश नहीं चलता। नाम वाले शीर्षक पर दायाँ क्लिक या समूह '
        'प्रबंधन से नाम बदलें, कमांड हटाए बिना समूह भंग करें, स्थानीय फ़ोल्डर जोड़ें या हटाएँ। वैश्विक और वर्तमान फ़ोल्डर व उपफ़ोल्डर से मेल खाने वाले समूह दिखते हैं। मेल न खाने '
        'या अज्ञात फ़ोल्डर में जुड़े कमांड और शॉर्टकट अस्वीकार होंगे; नया टैब नहीं खुलेगा। Linux स्थानीय शेल फ़ोल्डर और अन्य सिस्टम दर्ज टैब फ़ोल्डर उपयोग करते हैं; यह सुरक्षा '
        'सैंडबॉक्स नहीं है। संबंध स्थानीय हैं, JSON में नहीं जाते। संपादक निष्पादन या ड्राफ़्ट और फ़ाइल बदले बिना कॉपी सहेजता है। समूह दृश्य डिफ़ॉल्ट रूप से चालू है। बिना आवंटन '
        'के आदेश स्वतः निश्चित वैश्विक बिना समूह अनुभाग में दिखते हैं; इसका नाम बदलना या इसे हटाना संभव नहीं है। सपाट दृश्य भी उपलब्ध है। खुली त्वरित आदेश पट्टी के अंदरूनी किनारे '
        'को बायाँ माउस बटन दबाकर खींचें। छोड़ने पर सामान्य और संक्षिप्त दृश्य की चौड़ाई अलग-अलग सहेजी जाती है। स्वतः छिपाने पर सहेजी चौड़ाई बनी रहती है।'),
 'it': ('Mostra gruppi comprimibili|Filtra automaticamente i gruppi di progetto|Gestisci gruppo…|Cartella del progetto|Associa cartella del progetto…|Rimuovi associazione al '
        'progetto|Sciogli gruppo|Sciogliere il gruppo? I comandi resteranno senza gruppo.|Nome del gruppo non valido o già usato.|Cartella del progetto non corrispondente o '
        'sconosciuta.|Esegui i comandi associati nella scheda esistente corrispondente.|Salva come comando rapido…|Ridimensiona la barra dei comandi rapidi',
        'Attiva separatamente vista a gruppi e filtro automatico nella lente. Clic sul titolo per comprimere o espandere; trascina direttamente: metà superiore/inferiore di un '
        'comando = prima/dopo, titolo del gruppo = in fondo. Sposta tra gruppi solo con lo stesso collegamento al progetto; altrimenti modifica il comando. Il trascinamento non '
        'esegue nulla. Clic destro su un titolo con nome o Gestisci gruppo per rinominare, sciogliere senza eliminare comandi, associare o scollegare una cartella locale. Il '
        'filtro mostra gruppi globali e quelli della cartella corrente e sottocartelle. Comandi associati e scorciatoie sono rifiutati fuori dalla cartella corretta o '
        'sconosciuta; nessuna nuova scheda. Linux usa la cartella della shell locale, altri sistemi quella tracciata; non è isolamento di sicurezza. Le associazioni restano '
        'locali, fuori dal JSON. L’editor salva una copia senza esecuzione o modifiche alla bozza e al file. La vista raggruppata è attiva per impostazione predefinita. I comandi '
        'non assegnati appaiono automaticamente nella sezione fissa Senza gruppo, globale e non rinominabile né eliminabile. La vista piatta resta disponibile. Trascina il bordo '
        'interno della barra aperta tenendo premuto il pulsante sinistro del mouse. La larghezza viene salvata al rilascio, separatamente per le viste normale e compatta. La '
        'scomparsa automatica conserva la larghezza salvata.'),
 'ja': ('折りたたみ可能なグループを表示|プロジェクトグループを自動絞り込み|グループを管理…|プロジェクトフォルダー|プロジェクトフォルダーを割り当て…|プロジェクトの関連付けを解除|グループを解散|グループを解散しますか？コマンドは未分類で残ります。|無効または使用済みのグループ名です。|プロジェクトフォルダーが一致しないか不明です。|プロジェクトに紐づくコマンドは対応する既存タブで実行してください。|クイックコマンドとして保存…|クイックコマンドバーの幅を変更',
        '虫眼鏡からグループ表示と自動絞り込みを個別に有効化します。見出しをクリックして展開・折りたたみ、コマンドを直接ドラッグできます。項目の上半分／下半分は前／後、グループ見出しは末尾への移動です。プロジェクトの関連付けが同じグループ間のみ移動でき、異なる場合はコマンドを編集してください。ドラッグでコマンドは実行されません。名前付き見出しの右クリックまたはグループ管理で名前変更、コマンドを残した解散、ローカルフォルダーの関連付けと解除ができます。共通グループと現在のフォルダー（サブフォルダーを含む）に合うグループを表示します。対応外または不明なフォルダーでは関連コマンドとショートカットを拒否し、新規タブでは実行しません。Linux '
        'はローカルシェルのフォルダー、他は追跡されたタブのフォルダーを使用し、セキュリティ隔離ではありません。関連付けは JSON に出力されません。エディターから実行せずにコピーを保存し、下書きとファイルは変更しません。 '
        'グループ表示は既定で有効です。未割り当てのコマンドは固定の「グループなし」に自動表示されます。このグループは全体共通で、名前変更や解散はできません。フラット表示も選べます。 '
        '展開したクイックコマンドバーの内側の端をマウスの左ボタンを押したままドラッグします。ボタンを離すと、通常表示とコンパクト表示の幅が個別に保存されます。自動非表示でも保存した幅は維持されます。'),
 'ko': ('접을 수 있는 그룹 표시|프로젝트 그룹 자동 필터링|그룹 관리…|프로젝트 폴더|프로젝트 폴더 연결…|프로젝트 연결 해제|그룹 해체|그룹을 해체할까요? 모든 명령은 그룹 없이 유지됩니다.|잘못되었거나 이미 사용 중인 그룹 이름입니다.|프로젝트 폴더가 일치하지 않거나 알 수 없습니다.|프로젝트 연결 명령은 '
        '해당 기존 탭에서 실행하세요.|빠른 명령으로 저장…|빠른 명령 모음 너비 변경',
        '돋보기에서 그룹 보기와 자동 필터를 따로 켭니다. 제목을 클릭하여 접거나 펼치고 명령을 직접 끕니다. 항목 위쪽/아래쪽 절반은 앞/뒤, 그룹 제목은 끝으로 이동합니다. 프로젝트 연결이 같은 그룹 사이에서만 이동할 수 있으며, 다르면 명령을 편집하세요. 끌기로 명령이 실행되지 않습니다. 이름이 있는 '
        '제목을 우클릭하거나 그룹 관리에서 이름 변경, 명령을 남긴 채 해체, 로컬 폴더 연결 및 해제를 할 수 있습니다. 전역 그룹과 현재 폴더 및 하위 폴더에 해당하는 그룹이 표시됩니다. 연결된 명령과 단축키는 맞지 않거나 알 수 없는 폴더에서 거부되며 새 탭을 열지 않습니다. Linux는 로컬 셸 폴더를, '
        '다른 시스템은 추적한 탭 폴더를 사용하며 보안 샌드박스는 아닙니다. 연결은 JSON으로 내보내지 않습니다. 편집기에서 실행이나 초안·파일 변경 없이 사본을 저장합니다. 그룹 보기는 기본적으로 활성화됩니다. 미지정 명령은 고정된 전역 그룹 없음에 자동 표시되며 이름 변경이나 해체가 불가능합니다. 평면 '
        '보기도 선택할 수 있습니다. 펼쳐진 빠른 명령 모음의 안쪽 가장자리를 마우스 왼쪽 버튼으로 끌어 이동합니다. 버튼을 놓으면 일반 보기와 압축 보기의 너비가 각각 저장됩니다. 자동 숨김은 저장된 너비를 유지합니다.'),
 'nl': ('Inklapbare groepen tonen|Projectgroepen automatisch filteren|Groep beheren…|Projectmap|Projectmap koppelen…|Projectkoppeling verwijderen|Groep opheffen|Groep opheffen? '
        'Alle opdrachten blijven ongegroepeerd.|Ongeldige of reeds gebruikte groepsnaam.|Projectmap komt niet overeen of is onbekend.|Voer gekoppelde opdrachten uit in het '
        'passende bestaande tabblad.|Opslaan als snelopdracht…|Breedte van snelopdrachtenbalk wijzigen',
        'Schakel groepsweergave en automatisch filter afzonderlijk in via het vergrootglas. Klik op een kop om in of uit te klappen; sleep direct: bovenste/onderste helft van een '
        'opdracht = ervoor/erna, groepskop = achteraan. Verplaats alleen tussen groepen met dezelfde projectkoppeling; bewerk anders de opdracht. Slepen voert niets uit. '
        'Rechtsklik op een benoemde kop of kies Groep beheren om te hernoemen, op te heffen zonder opdrachten te wissen, een lokale map te koppelen of los te maken. Het filter '
        'toont globale groepen en groepen van de huidige map en submappen. Gekoppelde opdrachten en sneltoetsen worden geweigerd buiten de juiste of bekende map; geen nieuw '
        'tabblad. Linux gebruikt de lokale shellmap, andere systemen de bijgehouden tabmap; geen beveiligingssandbox. Koppelingen blijven lokaal, niet in JSON. De editor bewaart '
        'een kopie zonder uitvoering of wijziging van concept en bestand. Groepsweergave is standaard actief. Niet-toegewezen opdrachten verschijnen automatisch in de vaste '
        'algemene groep Zonder groep, die niet kan worden hernoemd of opgeheven. Platte weergave blijft beschikbaar. Sleep de binnenrand van de geopende balk met de '
        'linkermuisknop ingedrukt. De breedte wordt bij loslaten opgeslagen, afzonderlijk voor normale en compacte weergave. Automatisch verbergen behoudt de opgeslagen breedte.'),
 'pl': ('Pokaż zwijane grupy|Automatycznie filtruj grupy projektów|Zarządzaj grupą…|Folder projektu|Przypisz folder projektu…|Usuń powiązanie projektu|Rozwiąż grupę|Rozwiązać '
        'grupę? Polecenia pozostaną bez grupy.|Nieprawidłowa lub zajęta nazwa grupy.|Folder projektu nie pasuje lub jest nieznany.|Uruchamiaj powiązane polecenia w odpowiedniej '
        'istniejącej karcie.|Zapisz jako szybkie polecenie…|Zmień szerokość paska szybkich poleceń',
        'W lupie osobno włącz widok grup i automatyczny filtr. Kliknij nagłówek, aby zwinąć lub rozwinąć; przeciągaj bezpośrednio: górna/dolna połowa polecenia = przed/za, '
        'nagłówek = na koniec. Przenoś między grupami tylko przy takim samym powiązaniu projektu; inaczej edytuj polecenie. Przeciąganie niczego nie uruchamia. Prawy klik na '
        'nazwanym nagłówku lub zarządzanie grupą pozwala zmienić nazwę, rozwiązać bez usuwania poleceń, przypisać lub odłączyć lokalny folder. Filtr pokazuje grupy globalne i '
        'pasujące do folderu oraz podfolderów. Powiązane polecenia i skróty są odrzucane poza pasującym lub znanym folderem; bez nowej karty. Linux używa lokalnego folderu '
        'powłoki, inne systemy śledzonego folderu karty; to nie izolacja bezpieczeństwa. Powiązania pozostają lokalne, poza JSON. Edytor zapisuje kopię bez wykonania ani zmiany '
        'szkicu i pliku. Widok grup jest domyślnie aktywny. Nieprzypisane polecenia pojawiają się automatycznie w stałej globalnej sekcji Bez grupy, której nie można przemianować '
        'ani rozwiązać. Widok płaski pozostaje dostępny. Przeciągnij wewnętrzną krawędź rozwiniętego paska z wciśniętym lewym przyciskiem myszy. Szerokość jest zapisywana po '
        'zwolnieniu przycisku osobno dla widoku normalnego i kompaktowego. Automatyczne ukrywanie zachowuje zapisaną szerokość.'),
 'ru': ('Показывать сворачиваемые группы|Автоматически фильтровать группы проектов|Управление группой…|Папка проекта|Привязать папку проекта…|Удалить привязку проекта|Распустить '
        'группу|Распустить группу? Все команды останутся без группы.|Недопустимое или занятое имя группы.|Папка проекта не совпадает или неизвестна.|Выполняйте привязанные '
        'команды в соответствующей существующей вкладке.|Сохранить как быструю команду…|Изменить ширину панели быстрых команд',
        'В лупе отдельно включите группировку и автофильтр. Щелчок по заголовку сворачивает или разворачивает группу; перетаскивайте напрямую: верхняя/нижняя половина команды — '
        'до/после, заголовок группы — в конец. Между группами переносите только при одинаковой привязке проекта; иначе измените команду. Перетаскивание ничего не выполняет. '
        'Правый щелчок по именованному заголовку или управление группой позволяет переименовать, распустить без удаления команд, привязать или отвязать локальную папку. Фильтр '
        'показывает глобальные группы и соответствующие текущей папке и подпапкам. Привязанные команды и сочетания отклоняются вне подходящей или известной папки; без новой '
        'вкладки. Linux использует локальную папку оболочки, другие системы — отслеживаемую папку вкладки; это не изоляция безопасности. Привязки остаются локальными, вне JSON. '
        'Редактор сохраняет копию без выполнения и изменения черновика и файла. Группировка включена по умолчанию. Неназначенные команды автоматически отображаются в постоянной '
        'общей группе «Без группы», которую нельзя переименовать или расформировать. Плоский список остаётся доступным. Перетащите внутренний край раскрытой панели, удерживая '
        'левую кнопку мыши. Ширина сохраняется при отпускании кнопки отдельно для обычного и компактного вида. Автоскрытие сохраняет выбранную ширину.'),
 'sv': ('Visa hopfällbara grupper|Filtrera projektgrupper automatiskt|Hantera grupp…|Projektmapp|Koppla projektmapp…|Ta bort projektkoppling|Upplös grupp|Upplösa gruppen? Alla '
        'kommandon förblir ogrupperade.|Ogiltigt eller redan använt gruppnamn.|Projektmappen stämmer inte eller är okänd.|Kör projektbundna kommandon i motsvarande befintlig '
        'flik.|Spara som snabbkommando…|Ändra bredd på snabbkommandofältet',
        'Aktivera gruppvy och automatiskt filter separat i förstoringsglaset. Klicka på rubriken för att fälla ihop eller ut; dra direkt: övre/nedre halvan av ett kommando = '
        'före/efter, grupprubrik = sist. Flytta mellan grupper bara med samma projektkoppling; redigera annars kommandot. Dragning kör ingenting. Högerklicka på namngiven rubrik '
        'eller Hantera grupp för att byta namn, upplösa utan att radera kommandon, koppla eller ta bort lokal mapp. Filtret visar globala grupper och de som matchar aktuell mapp '
        'och undermappar. Kopplade kommandon och genvägar avvisas utanför rätt eller känd mapp; ingen ny flik. Linux använder lokal skalmapp, andra system den spårade flikmappen; '
        'ingen säkerhetssandbox. Kopplingar stannar lokalt, inte i JSON. Redigeraren sparar en kopia utan körning eller ändring av utkast och fil. Gruppvyn är aktiverad som '
        'standard. Ej tilldelade kommandon visas automatiskt i den fasta globala gruppen Utan grupp, som inte kan byta namn eller upplösas. Platt vy är fortfarande tillgänglig. '
        'Dra den inre kanten på det öppna fältet med vänster musknapp nedtryckt. Bredden sparas när knappen släpps, separat för normal och kompakt vy. Automatisk döljning bevarar '
        'den sparade bredden.'),
 'th': ('แสดงกลุ่มที่ยุบได้|กรองกลุ่มโครงการโดยอัตโนมัติ|จัดการกลุ่ม…|โฟลเดอร์โครงการ|ผูกโฟลเดอร์โครงการ…|ยกเลิกการผูกโครงการ|ยุบเลิกกลุ่ม|ยุบเลิกกลุ่มหรือไม่ '
        'คำสั่งทั้งหมดจะยังอยู่โดยไม่มีกลุ่ม|ชื่อกลุ่มไม่ถูกต้องหรือถูกใช้แล้ว|โฟลเดอร์โครงการไม่ตรงกันหรือไม่ทราบ|เรียกใช้คำสั่งที่ผูกโครงการในแท็บเดิมที่ตรงกัน|บันทึกเป็นคำสั่งด่วน…|ปรับความกว้างแถบคำสั่งด่วน',
        'เปิดมุมมองกลุ่มและตัวกรองอัตโนมัติแยกกันในแว่นขยาย คลิกหัวกลุ่มเพื่อยุบหรือขยาย ลากคำสั่งโดยตรง: ครึ่งบน/ล่างของรายการหมายถึงก่อน/หลัง หัวกลุ่มหมายถึงท้ายกลุ่ม '
        'ย้ายระหว่างกลุ่มได้เมื่อการผูกโครงการเหมือนกันเท่านั้น มิฉะนั้นให้แก้ไขคำสั่ง การลากไม่เรียกใช้คำสั่ง คลิกขวาที่หัวกลุ่มที่มีชื่อหรือจัดการกลุ่มเพื่อเปลี่ยนชื่อ '
        'ยุบเลิกโดยไม่ลบคำสั่ง ผูกหรือยกเลิกโฟลเดอร์ในเครื่อง ตัวกรองแสดงกลุ่มทั่วไปและที่ตรงกับโฟลเดอร์ปัจจุบันรวมถึงโฟลเดอร์ย่อย '
        'คำสั่งและแป้นลัดที่ผูกไว้จะถูกปฏิเสธนอกโฟลเดอร์ที่ตรงกันหรือไม่ทราบ และไม่เปิดแท็บใหม่ Linux ใช้โฟลเดอร์เชลล์ในเครื่อง ระบบอื่นใช้โฟลเดอร์แท็บที่ติดตาม '
        'ไม่ใช่การแยกเพื่อความปลอดภัย การผูกอยู่ในเครื่อง ไม่ส่งออกใน JSON ตัวแก้ไขบันทึกสำเนาโดยไม่รันหรือเปลี่ยนแบบร่างและไฟล์ มุมมองกลุ่มเปิดโดยค่าเริ่มต้น '
        'คำสั่งที่ไม่ได้กำหนดกลุ่มจะอยู่ในกลุ่มไม่มีกลุ่มโดยอัตโนมัติ กลุ่มนี้ใช้ทั่วไปรวมทั้งไม่สามารถเปลี่ยนชื่อหรือยุบเลิกได้ ยังเลือกมุมมองรายการแบบแบนได้ '
        'ลากขอบด้านในของแถบคำสั่งด่วนที่เปิดอยู่โดยกดปุ่มเมาส์ซ้ายค้างไว้ ระบบบันทึกความกว้างเมื่อปล่อยปุ่ม แยกสำหรับมุมมองปกติและกะทัดรัด '
        'การซ่อนอัตโนมัติจะรักษาความกว้างที่บันทึกไว้'),
 'tr': ('Daraltılabilir grupları göster|Proje gruplarını otomatik filtrele|Grubu yönet…|Proje klasörü|Proje klasörü bağla…|Proje bağını kaldır|Grubu dağıt|Grup dağıtılsın mı? Tüm '
        'komutlar grup olmadan kalır.|Geçersiz veya kullanımdaki grup adı.|Proje klasörü eşleşmiyor veya bilinmiyor.|Projeye bağlı komutları eşleşen mevcut sekmede '
        'çalıştırın.|Hızlı komut olarak kaydet…|Hızlı komut çubuğunun genişliğini değiştir',
        'Büyüteçte grup görünümü ve otomatik filtreyi ayrı ayrı açın. Başlığa tıklayarak daraltıp genişletin; doğrudan sürükleyin: komutun üst/alt yarısı = önce/sonra, grup '
        'başlığı = sona. Yalnızca aynı proje bağlantısına sahip gruplar arasında taşıyın; aksi halde komutu düzenleyin. Sürükleme komut çalıştırmaz. Adlı başlığa sağ tıklayın '
        'veya grubu yöneterek yeniden adlandırın, komutları silmeden dağıtın, yerel klasör bağlayın veya ayırın. Filtre genel grupları ve geçerli klasör ile alt klasörlere '
        'uyanları gösterir. Bağlı komutlar ve kısayollar uygun veya bilinen klasör dışında reddedilir; yeni sekme açılmaz. Linux yerel kabuk klasörünü, diğer sistemler izlenen '
        'sekme klasörünü kullanır; güvenlik korumalı alanı değildir. Bağlar yereldir, JSON ile aktarılmaz. Düzenleyici çalıştırmadan veya taslak ve dosyayı değiştirmeden bir '
        'kopya kaydeder. Gruplu görünüm varsayılan olarak açıktır. Atanmamış komutlar otomatik olarak sabit ve genel Grupsuz bölümünde görünür; bu bölüm yeniden adlandırılamaz '
        'veya dağıtılamaz. Düz görünüm kullanılabilir. Açık hızlı komut çubuğunun iç kenarını sol fare düğmesini basılı tutarak sürükleyin. Genişlik bırakıldığında normal ve '
        'kompakt görünümler için ayrı ayrı kaydedilir. Otomatik gizleme kayıtlı genişliği korur.'),
 'uk': ('Показувати згортні групи|Автоматично фільтрувати групи проєктів|Керувати групою…|Папка проєкту|Прив’язати папку проєкту…|Видалити прив’язку проєкту|Розпустити '
        'групу|Розпустити групу? Усі команди залишаться без групи.|Некоректна або зайнята назва групи.|Папка проєкту не збігається або невідома.|Виконуйте прив’язані команди у '
        'відповідній наявній вкладці.|Зберегти як швидку команду…|Змінити ширину панелі швидких команд',
        'У лупі окремо увімкніть груповий вигляд і автофільтр. Клік по заголовку згортає або розгортає; перетягуйте безпосередньо: верхня/нижня половина команди — перед/після, '
        'заголовок — у кінець. Між групами переміщуйте лише за однакової прив’язки проєкту; інакше редагуйте команду. Перетягування нічого не виконує. Правий клік по іменованому '
        'заголовку або керування групою дозволяє перейменувати, розпустити без видалення команд, прив’язати чи від’єднати локальну папку. Фільтр показує глобальні групи та '
        'відповідні поточній папці і підпапкам. Прив’язані команди й скорочення відхиляються поза відповідною чи відомою папкою; без нової вкладки. Linux використовує локальну '
        'папку оболонки, інші системи відстежену папку вкладки; це не ізоляція безпеки. Прив’язки локальні, поза JSON. Редактор зберігає копію без виконання чи зміни чернетки та '
        'файлу. Групування ввімкнено за замовчуванням. Непризначені команди автоматично відображаються у фіксованій глобальній групі «Без групи», яку не можна перейменувати або '
        'розформувати. Плоский список залишається доступним. Перетягніть внутрішній край розгорнутої панелі, утримуючи ліву кнопку миші. Ширина зберігається після відпускання '
        'кнопки окремо для звичайного й компактного вигляду. Автоматичне приховування зберігає вибрану ширину.'),
 'vi': ('Hiện nhóm có thể thu gọn|Tự động lọc nhóm dự án|Quản lý nhóm…|Thư mục dự án|Gán thư mục dự án…|Bỏ liên kết dự án|Giải tán nhóm|Giải tán nhóm? Tất cả lệnh vẫn còn và '
        'không thuộc nhóm.|Tên nhóm không hợp lệ hoặc đã dùng.|Thư mục dự án không khớp hoặc không xác định.|Chạy lệnh gắn với dự án trong tab hiện có phù hợp.|Lưu thành lệnh '
        'nhanh…|Đổi chiều rộng thanh lệnh nhanh',
        'Bật riêng chế độ nhóm và bộ lọc tự động trong kính lúp. Bấm tiêu đề để thu gọn hoặc mở rộng; kéo trực tiếp: nửa trên/dưới mục lệnh = trước/sau, tiêu đề nhóm = cuối nhóm. '
        'Chỉ chuyển giữa các nhóm có cùng liên kết dự án; nếu khác, hãy sửa lệnh. Kéo không thực thi lệnh. Bấm phải vào tiêu đề có tên hoặc Quản lý nhóm để đổi tên, giải tán mà '
        'không xóa lệnh, gán hoặc bỏ thư mục cục bộ. Bộ lọc hiện nhóm chung và nhóm phù hợp thư mục hiện tại cùng thư mục con. Lệnh và phím tắt có liên kết bị từ chối ngoài thư '
        'mục phù hợp hoặc không xác định; không mở tab mới. Linux dùng thư mục shell cục bộ, hệ khác dùng thư mục tab được theo dõi; không phải cách ly bảo mật. Liên kết chỉ lưu '
        'cục bộ, không xuất JSON. Trình soạn lưu bản sao mà không chạy hoặc đổi bản nháp và tệp. Chế độ nhóm mặc định được bật. Lệnh chưa gán tự động xuất hiện trong mục cố định '
        'Không nhóm, có phạm vi toàn cục và không thể đổi tên hay giải tán. Vẫn có thể chọn danh sách phẳng. Kéo mép trong của thanh lệnh nhanh đang mở trong khi giữ nút chuột '
        'trái. Chiều rộng được lưu khi thả nút, riêng cho chế độ thường và thu gọn. Tự động ẩn giữ nguyên chiều rộng đã lưu.'),
 'zh': ('显示可折叠分组|自动筛选项目分组|管理分组…|项目文件夹|关联项目文件夹…|解除项目关联|解散分组|解散分组？所有命令仍保留为未分组。|分组名称无效或已使用。|项目文件夹不匹配或未知。|请在匹配的现有标签页执行项目关联命令。|保存为快捷命令…|调整快捷命令栏宽度',
        '在放大镜中分别启用分组视图和自动项目筛选。点击标题折叠或展开；可直接拖动命令：条目上半部／下半部表示之前／之后，组标题表示移到组末尾。仅可在项目绑定相同的组之间移动，否则请编辑命令。拖动不会执行命令。右键单击有名称的标题或选择管理分组，可重命名、解散而不删除命令、关联或解除本地文件夹。筛选显示全局分组和匹配当前文件夹及子文件夹的分组。关联命令及快捷键在不匹配或未知文件夹中会被拒绝，不打开新标签页。Linux '
        '使用本地 shell 文件夹，其他系统使用跟踪的标签页文件夹；这不是安全沙箱。关联仅保留在本地，不导出到 JSON。编辑器保存副本而不执行，也不修改草稿和文件。 分组视图默认启用。未指定分组的命令自动显示在固定的全局“未分组”中，不能重命名或解散该分组。仍可选择平铺列表。 '
        '按住鼠标左键拖动已展开的快捷命令栏内侧边缘。松开时保存宽度，普通视图和紧凑视图分别保存。自动隐藏不会改变已保存的宽度。')}
