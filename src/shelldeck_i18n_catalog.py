"""ShellDeck UI catalog. Keys are stable; br matches VisualEdit's pt-BR code.

Python data is included by standalone/frozen builds through normal imports.
Only translated UI strings belong here, never shell commands or stored names.
"""

# Explicit keys in every locale keep later additions/reordering safe.
# Uncovered UI remains visibly in the source language, never as fake translations.
ROWS = {
    'de': ('Deutsch', {
        'menu.file': '&Datei',
        'menu.paths': '&Pfade',
        'menu.profiles': '&Profile',
        'menu.workspaces': '&Workspaces',
        'menu.view': '&Ansicht',
        'menu.settings': '&Einstellungen',
        'menu.ai': '&KI',
        'menu.help': '&Hilfe',
        'menu.language': 'Sprache (Vorschau)',
        'file.new': 'Neuer Tab',
        'file.backend': 'Neuer Tab mit Backend',
        'file.attach': 'Datei an aktuellen Prompt anhängen',
        'file.close': 'Aktuellen Tab schließen',
        'file.duplicate': 'Tab duplizieren',
        'file.rename': 'Tab umbenennen',
        'file.exit': '&Beenden',
        'help.open': 'Hilfe und Handbuch (eigenes Fenster)',
        'help.about': 'Über',
        'help.language_title': 'Sprache der Oberfläche',
        'help.language_body': 'Wähle unter Einstellungen → Sprache (Vorschau) eine Sprache. Die Menüleiste, die festen Menüeinträge, Hilfe und Über werden sofort umgestellt. Die Wahl bleibt beim Neustart erhalten. Das Handbuch und die 13 integrierten Programmhilfen liegen in allen 22 Sprachen vor. Fehlende oder veraltete Hilfeübersetzungen werden durch den gekennzeichneten deutschen Originaltext ersetzt. Die Oberflächenübersetzung befindet sich noch in der Abnahme; einzelne Texte können auf Deutsch oder in der Systemsprache erscheinen. Terminalbefehle und gespeicherte Namen bleiben unverändert.',
        'language.save_error': 'Die Spracheinstellung konnte nicht gespeichert werden.',
    }),
    'en': ('English', {
        'menu.file': 'File',
        'menu.paths': 'Paths',
        'menu.profiles': 'Profiles',
        'menu.workspaces': 'Workspaces',
        'menu.view': 'View',
        'menu.settings': 'Settings',
        'menu.ai': 'AI',
        'menu.help': 'Help',
        'menu.language': 'Language (preview)',
        'file.new': 'New tab',
        'file.backend': 'New tab with backend',
        'file.attach': 'Attach file to current prompt',
        'file.close': 'Close current tab',
        'file.duplicate': 'Duplicate tab',
        'file.rename': 'Rename tab',
        'file.exit': 'Exit',
        'help.open': 'Help and manual (separate window)',
        'help.about': 'About',
        'help.language_title': 'Interface language',
        'help.language_body': 'Choose a language under Settings → Language (preview). The menu bar, fixed menu entries, Help and About change immediately. Your choice is retained after restart. The manual and all 13 built-in program guides are available in all 22 languages. Missing or outdated help translations fall back to the marked German original. Interface localization is still being verified; individual texts may appear in German or the system language. Terminal commands and saved names are unchanged.',
        'language.save_error': 'The language preference could not be saved.',
    }),
    'ar': ('العربية', {
        'menu.file': 'ملف',
        'menu.paths': 'المسارات',
        'menu.profiles': 'ملفات التعريف',
        'menu.workspaces': 'مساحات العمل',
        'menu.view': 'عرض',
        'menu.settings': 'الإعدادات',
        'menu.ai': 'الذكاء الاصطناعي',
        'menu.help': 'مساعدة',
        'menu.language': 'اللغة (معاينة)',
        'file.new': 'علامة تبويب جديدة',
        'file.backend': 'علامة تبويب جديدة مع واجهة خلفية',
        'file.attach': 'إرفاق ملف بالموجه الحالي',
        'file.close': 'إغلاق علامة التبويب الحالية',
        'file.duplicate': 'تكرار علامة التبويب',
        'file.rename': 'إعادة تسمية علامة التبويب',
        'file.exit': 'خروج',
        'help.open': 'المساعدة والدليل (نافذة مستقلة)',
        'help.about': 'حول البرنامج',
        'help.language_title': 'لغة الواجهة',
        'help.language_body': 'اختر لغة من الإعدادات ← اللغة (معاينة). يتغير شريط القوائم وعناصر القوائم الثابتة وعنصرا المساعدة وحول البرنامج فورًا. يُحفظ اختيارك بعد إعادة التشغيل. يتوفر الدليل وأدلة البرامج المدمجة الـ13 بجميع اللغات الـ22. عند غياب ترجمة للمساعدة أو تقادمها، يظهر النص الألماني الأصلي مع علامة توضيحية. لا يزال تعريب الواجهة قيد التحقق؛ قد تظهر بعض النصوص بالألمانية أو بلغة النظام. لا تتغير أوامر الطرفية والأسماء المحفوظة.',
        'language.save_error': 'تعذر حفظ إعداد اللغة.',
    }),
    'br': ('Português (Brasil)', {
        'menu.file': 'Arquivo',
        'menu.paths': 'Caminhos',
        'menu.profiles': 'Perfis',
        'menu.workspaces': 'Espaços de trabalho',
        'menu.view': 'Exibir',
        'menu.settings': 'Configurações',
        'menu.ai': 'IA',
        'menu.help': 'Ajuda',
        'menu.language': 'Idioma (prévia)',
        'file.new': 'Nova aba',
        'file.backend': 'Nova aba com backend',
        'file.attach': 'Anexar arquivo ao prompt atual',
        'file.close': 'Fechar aba atual',
        'file.duplicate': 'Duplicar aba',
        'file.rename': 'Renomear aba',
        'file.exit': 'Sair',
        'help.open': 'Ajuda e manual (janela separada)',
        'help.about': 'Sobre',
        'help.language_title': 'Idioma da interface',
        'help.language_body': 'Escolha um idioma em Configurações → Idioma (prévia). A barra de menus, as opções fixas, Ajuda e Sobre mudam imediatamente. A escolha é mantida após reiniciar. O manual e as 13 ajudas de programas integradas estão disponíveis nos 22 idiomas. Traduções de ajuda ausentes ou desatualizadas dão lugar ao original alemão identificado. A tradução da interface ainda está em verificação; alguns textos podem aparecer em alemão ou no idioma do sistema. Comandos do terminal e nomes salvos não mudam.',
        'language.save_error': 'Não foi possível salvar a preferência de idioma.',
    }),
    'cs': ('Čeština', {
        'menu.file': 'Soubor',
        'menu.paths': 'Cesty',
        'menu.profiles': 'Profily',
        'menu.workspaces': 'Pracovní prostory',
        'menu.view': 'Zobrazení',
        'menu.settings': 'Nastavení',
        'menu.ai': 'AI',
        'menu.help': 'Nápověda',
        'menu.language': 'Jazyk (náhled)',
        'file.new': 'Nová karta',
        'file.backend': 'Nová karta s backendem',
        'file.attach': 'Připojit soubor k aktuální výzvě',
        'file.close': 'Zavřít aktuální kartu',
        'file.duplicate': 'Duplikovat kartu',
        'file.rename': 'Přejmenovat kartu',
        'file.exit': 'Ukončit',
        'help.open': 'Nápověda a příručka (samostatné okno)',
        'help.about': 'O aplikaci',
        'help.language_title': 'Jazyk rozhraní',
        'help.language_body': 'Vyberte jazyk v nabídce Nastavení → Jazyk (náhled). Lišta nabídek, pevné položky nabídek, Nápověda a O aplikaci se změní ihned. Volba zůstane zachována po restartu. Příručka a všech 13 integrovaných nápověd k programům jsou dostupné ve všech 22 jazycích. Chybějící nebo zastaralé překlady nápovědy nahradí označený německý originál. Překlad rozhraní se stále ověřuje; některé texty mohou být německy nebo v jazyce systému. Příkazy terminálu a uložené názvy se nemění.',
        'language.save_error': 'Nastavení jazyka se nepodařilo uložit.',
    }),
    'el': ('Ελληνικά', {
        'menu.file': 'Αρχείο',
        'menu.paths': 'Διαδρομές',
        'menu.profiles': 'Προφίλ',
        'menu.workspaces': 'Χώροι εργασίας',
        'menu.view': 'Προβολή',
        'menu.settings': 'Ρυθμίσεις',
        'menu.ai': 'ΤΝ',
        'menu.help': 'Βοήθεια',
        'menu.language': 'Γλώσσα (προεπισκόπηση)',
        'file.new': 'Νέα καρτέλα',
        'file.backend': 'Νέα καρτέλα με backend',
        'file.attach': 'Επισύναψη αρχείου στην τρέχουσα προτροπή',
        'file.close': 'Κλείσιμο τρέχουσας καρτέλας',
        'file.duplicate': 'Διπλασιασμός καρτέλας',
        'file.rename': 'Μετονομασία καρτέλας',
        'file.exit': 'Έξοδος',
        'help.open': 'Βοήθεια και εγχειρίδιο (ξεχωριστό παράθυρο)',
        'help.about': 'Σχετικά',
        'help.language_title': 'Γλώσσα διεπαφής',
        'help.language_body': 'Επιλέξτε γλώσσα στις Ρυθμίσεις → Γλώσσα (προεπισκόπηση). Η γραμμή μενού, τα σταθερά στοιχεία μενού, η Βοήθεια και τα Σχετικά αλλάζουν αμέσως. Η επιλογή διατηρείται μετά την επανεκκίνηση. Το εγχειρίδιο και οι 13 ενσωματωμένοι οδηγοί προγραμμάτων διατίθενται και στις 22 γλώσσες. Αν λείπει ή είναι παρωχημένη μια μετάφραση βοήθειας, εμφανίζεται το επισημασμένο γερμανικό πρωτότυπο. Η μετάφραση της διεπαφής ακόμη ελέγχεται· ορισμένα κείμενα μπορεί να εμφανίζονται στα γερμανικά ή στη γλώσσα του συστήματος. Οι εντολές τερματικού και τα αποθηκευμένα ονόματα δεν αλλάζουν.',
        'language.save_error': 'Δεν ήταν δυνατή η αποθήκευση της γλώσσας.',
    }),
    'es': ('Español', {
        'menu.file': 'Archivo',
        'menu.paths': 'Rutas',
        'menu.profiles': 'Perfiles',
        'menu.workspaces': 'Espacios de trabajo',
        'menu.view': 'Vista',
        'menu.settings': 'Configuración',
        'menu.ai': 'IA',
        'menu.help': 'Ayuda',
        'menu.language': 'Idioma (vista previa)',
        'file.new': 'Nueva pestaña',
        'file.backend': 'Nueva pestaña con backend',
        'file.attach': 'Adjuntar archivo al prompt actual',
        'file.close': 'Cerrar pestaña actual',
        'file.duplicate': 'Duplicar pestaña',
        'file.rename': 'Renombrar pestaña',
        'file.exit': 'Salir',
        'help.open': 'Ayuda y manual (ventana independiente)',
        'help.about': 'Acerca de',
        'help.language_title': 'Idioma de la interfaz',
        'help.language_body': 'Elija un idioma en Configuración → Idioma (vista previa). La barra de menús, las opciones fijas, Ayuda y Acerca de cambian de inmediato. La elección se conserva tras reiniciar. El manual y las 13 ayudas de programas integradas están disponibles en los 22 idiomas. Si falta una traducción de ayuda o está desactualizada, se muestra el original alemán debidamente identificado. La traducción de la interfaz sigue en verificación; algunos textos pueden aparecer en alemán o en el idioma del sistema. Los comandos del terminal y los nombres guardados no cambian.',
        'language.save_error': 'No se pudo guardar la preferencia de idioma.',
    }),
    'fa': ('فارسی', {
        'menu.file': 'پرونده',
        'menu.paths': 'مسیرها',
        'menu.profiles': 'نمایه\u200cها',
        'menu.workspaces': 'فضاهای کاری',
        'menu.view': 'نمایش',
        'menu.settings': 'تنظیمات',
        'menu.ai': 'هوش مصنوعی',
        'menu.help': 'راهنما',
        'menu.language': 'زبان (پیش\u200cنمایش)',
        'file.new': 'زبانه جدید',
        'file.backend': 'زبانه جدید با بخش پشتیبان',
        'file.attach': 'پیوست پرونده به اعلان فعلی',
        'file.close': 'بستن زبانه فعلی',
        'file.duplicate': 'تکثیر زبانه',
        'file.rename': 'تغییر نام زبانه',
        'file.exit': 'خروج',
        'help.open': 'راهنما و دفترچه (پنجره جداگانه)',
        'help.about': 'درباره',
        'help.language_title': 'زبان رابط کاربری',
        'help.language_body': 'زبان را از تنظیمات ← زبان (پیش\u200cنمایش) انتخاب کنید. نوار منو، گزینه\u200cهای ثابت منو، راهنما و درباره بلافاصله تغییر می\u200cکنند. انتخاب شما پس از راه\u200cاندازی دوباره حفظ می\u200cشود. دفترچه و هر 13 راهنمای داخلی برنامه\u200cها به هر 22 زبان موجودند. اگر ترجمه\u200cای از راهنما موجود نباشد یا قدیمی باشد، متن اصلی آلمانی با علامت مشخص نمایش داده می\u200cشود. ترجمه رابط هنوز در حال بررسی است؛ بعضی متن\u200cها ممکن است به آلمانی یا زبان سامانه نمایش داده شوند. فرمان\u200cهای پایانه و نام\u200cهای ذخیره\u200cشده تغییر نمی\u200cکنند.',
        'language.save_error': 'ذخیره تنظیم زبان ممکن نبود.',
    }),
    'fr': ('Français', {
        'menu.file': 'Fichier',
        'menu.paths': 'Chemins',
        'menu.profiles': 'Profils',
        'menu.workspaces': 'Espaces de travail',
        'menu.view': 'Affichage',
        'menu.settings': 'Paramètres',
        'menu.ai': 'IA',
        'menu.help': 'Aide',
        'menu.language': 'Langue (aperçu)',
        'file.new': 'Nouvel onglet',
        'file.backend': 'Nouvel onglet avec moteur',
        'file.attach': 'Joindre un fichier à l’invite actuelle',
        'file.close': 'Fermer l’onglet actuel',
        'file.duplicate': 'Dupliquer l’onglet',
        'file.rename': 'Renommer l’onglet',
        'file.exit': 'Quitter',
        'help.open': 'Aide et manuel (fenêtre séparée)',
        'help.about': 'À propos',
        'help.language_title': 'Langue de l’interface',
        'help.language_body': 'Choisissez une langue dans Paramètres → Langue (aperçu). La barre de menus, les entrées fixes, Aide et À propos changent immédiatement. Votre choix est conservé après le redémarrage. Le manuel et les 13 aides intégrées aux programmes sont disponibles dans les 22 langues. Si une traduction de l’aide manque ou est obsolète, le texte allemand original est affiché avec un repère. La traduction de l’interface est encore en cours de validation ; certains textes peuvent apparaître en allemand ou dans la langue du système. Les commandes du terminal et les noms enregistrés ne changent pas.',
        'language.save_error': 'Impossible d’enregistrer la langue choisie.',
    }),
    'hi': ('हिन्दी', {
        'menu.file': 'फ़ाइल',
        'menu.paths': 'पथ',
        'menu.profiles': 'प्रोफ़ाइल',
        'menu.workspaces': 'कार्यस्थान',
        'menu.view': 'दृश्य',
        'menu.settings': 'सेटिंग्स',
        'menu.ai': 'एआई',
        'menu.help': 'सहायता',
        'menu.language': 'भाषा (पूर्वावलोकन)',
        'file.new': 'नया टैब',
        'file.backend': 'बैकएंड के साथ नया टैब',
        'file.attach': 'वर्तमान प्रॉम्प्ट में फ़ाइल जोड़ें',
        'file.close': 'वर्तमान टैब बंद करें',
        'file.duplicate': 'टैब की प्रतिलिपि बनाएँ',
        'file.rename': 'टैब का नाम बदलें',
        'file.exit': 'बाहर निकलें',
        'help.open': 'सहायता और पुस्तिका (अलग विंडो)',
        'help.about': 'परिचय',
        'help.language_title': 'इंटरफ़ेस की भाषा',
        'help.language_body': 'सेटिंग्स → भाषा (पूर्वावलोकन) में भाषा चुनें। मेनू बार, स्थायी मेनू प्रविष्टियाँ, सहायता और परिचय तुरंत बदल जाते हैं। पुनः आरंभ करने पर भी चयन सुरक्षित रहता है। पुस्तिका और 13 अंतर्निहित प्रोग्राम सहायता सभी 22 भाषाओं में उपलब्ध हैं। अनुपलब्ध या पुराने सहायता अनुवाद की जगह चिह्नित मूल जर्मन पाठ दिखाया जाता है। इंटरफ़ेस अनुवाद की जाँच अभी जारी है; कुछ पाठ जर्मन या सिस्टम की भाषा में दिख सकते हैं। टर्मिनल कमांड और सहेजे गए नाम नहीं बदलते।',
        'language.save_error': 'भाषा सेटिंग सहेजी नहीं जा सकी।',
    }),
    'it': ('Italiano', {
        'menu.file': 'File',
        'menu.paths': 'Percorsi',
        'menu.profiles': 'Profili',
        'menu.workspaces': 'Spazi di lavoro',
        'menu.view': 'Visualizza',
        'menu.settings': 'Impostazioni',
        'menu.ai': 'IA',
        'menu.help': 'Aiuto',
        'menu.language': 'Lingua (anteprima)',
        'file.new': 'Nuova scheda',
        'file.backend': 'Nuova scheda con backend',
        'file.attach': 'Allega file al prompt corrente',
        'file.close': 'Chiudi scheda corrente',
        'file.duplicate': 'Duplica scheda',
        'file.rename': 'Rinomina scheda',
        'file.exit': 'Esci',
        'help.open': 'Aiuto e manuale (finestra separata)',
        'help.about': 'Informazioni',
        'help.language_title': 'Lingua dell’interfaccia',
        'help.language_body': 'Scegli una lingua in Impostazioni → Lingua (anteprima). La barra dei menu, le voci fisse, Aiuto e Informazioni cambiano subito. La scelta viene conservata dopo il riavvio. Il manuale e le 13 guide integrate dei programmi sono disponibili in tutte le 22 lingue. Se una traduzione della guida manca o è obsoleta, viene mostrato il testo originale tedesco con un’indicazione. La traduzione dell’interfaccia è ancora in verifica; alcuni testi possono apparire in tedesco o nella lingua di sistema. I comandi del terminale e i nomi salvati non cambiano.',
        'language.save_error': 'Impossibile salvare la lingua scelta.',
    }),
    'ja': ('日本語', {
        'menu.file': 'ファイル',
        'menu.paths': 'パス',
        'menu.profiles': 'プロファイル',
        'menu.workspaces': 'ワークスペース',
        'menu.view': '表示',
        'menu.settings': '設定',
        'menu.ai': 'AI',
        'menu.help': 'ヘルプ',
        'menu.language': '言語（プレビュー）',
        'file.new': '新しいタブ',
        'file.backend': 'バックエンドを指定して新しいタブ',
        'file.attach': '現在のプロンプトにファイルを添付',
        'file.close': '現在のタブを閉じる',
        'file.duplicate': 'タブを複製',
        'file.rename': 'タブ名を変更',
        'file.exit': '終了',
        'help.open': 'ヘルプとマニュアル（別ウィンドウ）',
        'help.about': 'バージョン情報',
        'help.language_title': 'インターフェースの言語',
        'help.language_body': '設定 → 言語（プレビュー）で言語を選択します。メニューバー、固定メニュー項目、ヘルプとバージョン情報がすぐに切り替わります。再起動後も選択は保持されます。マニュアルと13種類の組み込みプログラムヘルプは、全22言語で利用できます。ヘルプの翻訳がない場合や古い場合は、その旨を示してドイツ語の原文を表示します。インターフェースの翻訳は検証中で、一部の文章はドイツ語またはシステム言語で表示されることがあります。端末コマンドと保存済みの名前は変更されません。',
        'language.save_error': '言語設定を保存できませんでした。',
    }),
    'ko': ('한국어', {
        'menu.file': '파일',
        'menu.paths': '경로',
        'menu.profiles': '프로필',
        'menu.workspaces': '작업 공간',
        'menu.view': '보기',
        'menu.settings': '설정',
        'menu.ai': 'AI',
        'menu.help': '도움말',
        'menu.language': '언어 (미리 보기)',
        'file.new': '새 탭',
        'file.backend': '백엔드를 지정하여 새 탭 열기',
        'file.attach': '현재 프롬프트에 파일 첨부',
        'file.close': '현재 탭 닫기',
        'file.duplicate': '탭 복제',
        'file.rename': '탭 이름 변경',
        'file.exit': '종료',
        'help.open': '도움말 및 설명서 (별도 창)',
        'help.about': '정보',
        'help.language_title': '인터페이스 언어',
        'help.language_body': '설정 → 언어 (미리 보기)에서 언어를 선택하세요. 메뉴 모음, 고정 메뉴 항목, 도움말 및 정보 항목이 즉시 변경됩니다. 재시작 후에도 선택이 유지됩니다. 설명서와 13개의 내장 프로그램 도움말은 22개 언어 모두에서 제공됩니다. 도움말 번역이 없거나 오래된 경우 표시를 붙여 독일어 원문을 보여 줍니다. 인터페이스 번역은 아직 검증 중이며 일부 텍스트는 독일어 또는 시스템 언어로 표시될 수 있습니다. 터미널 명령과 저장된 이름은 변경되지 않습니다.',
        'language.save_error': '언어 설정을 저장하지 못했습니다.',
    }),
    'nl': ('Nederlands', {
        'menu.file': 'Bestand',
        'menu.paths': 'Paden',
        'menu.profiles': 'Profielen',
        'menu.workspaces': 'Werkruimten',
        'menu.view': 'Beeld',
        'menu.settings': 'Instellingen',
        'menu.ai': 'AI',
        'menu.help': 'Help',
        'menu.language': 'Taal (voorbeeld)',
        'file.new': 'Nieuw tabblad',
        'file.backend': 'Nieuw tabblad met backend',
        'file.attach': 'Bestand aan huidige prompt toevoegen',
        'file.close': 'Huidig tabblad sluiten',
        'file.duplicate': 'Tabblad dupliceren',
        'file.rename': 'Tabblad hernoemen',
        'file.exit': 'Afsluiten',
        'help.open': 'Help en handleiding (apart venster)',
        'help.about': 'Over',
        'help.language_title': 'Interfacetaal',
        'help.language_body': 'Kies een taal via Instellingen → Taal (voorbeeld). De menubalk, vaste menuopties, Help en Over veranderen direct. De keuze blijft behouden na opnieuw opstarten. De handleiding en de 13 geïntegreerde programmahandleidingen zijn beschikbaar in alle 22 talen. Bij ontbrekende of verouderde helpvertalingen wordt de gemarkeerde Duitse brontekst weergegeven. De vertaling van de interface wordt nog gecontroleerd; sommige teksten kunnen in het Duits of de systeemtaal verschijnen. Terminalopdrachten en opgeslagen namen veranderen niet.',
        'language.save_error': 'De taalvoorkeur kon niet worden opgeslagen.',
    }),
    'pl': ('Polski', {
        'menu.file': 'Plik',
        'menu.paths': 'Ścieżki',
        'menu.profiles': 'Profile',
        'menu.workspaces': 'Obszary robocze',
        'menu.view': 'Widok',
        'menu.settings': 'Ustawienia',
        'menu.ai': 'AI',
        'menu.help': 'Pomoc',
        'menu.language': 'Język (podgląd)',
        'file.new': 'Nowa karta',
        'file.backend': 'Nowa karta z backendem',
        'file.attach': 'Dołącz plik do bieżącego promptu',
        'file.close': 'Zamknij bieżącą kartę',
        'file.duplicate': 'Powiel kartę',
        'file.rename': 'Zmień nazwę karty',
        'file.exit': 'Zakończ',
        'help.open': 'Pomoc i podręcznik (osobne okno)',
        'help.about': 'O programie',
        'help.language_title': 'Język interfejsu',
        'help.language_body': 'Wybierz język w menu Ustawienia → Język (podgląd). Pasek menu, stałe pozycje menu, Pomoc i O programie zmienią się natychmiast. Wybór zostanie zachowany po ponownym uruchomieniu. Podręcznik i 13 wbudowanych pomocy do programów są dostępne we wszystkich 22 językach. Brakujące lub nieaktualne tłumaczenia pomocy zastępuje oznaczony tekst niemieckiego oryginału. Tłumaczenie interfejsu nadal jest sprawdzane; niektóre teksty mogą być wyświetlane po niemiecku lub w języku systemu. Polecenia terminala i zapisane nazwy nie zmieniają się.',
        'language.save_error': 'Nie udało się zapisać ustawienia języka.',
    }),
    'ru': ('Русский', {
        'menu.file': 'Файл',
        'menu.paths': 'Пути',
        'menu.profiles': 'Профили',
        'menu.workspaces': 'Рабочие пространства',
        'menu.view': 'Вид',
        'menu.settings': 'Настройки',
        'menu.ai': 'ИИ',
        'menu.help': 'Справка',
        'menu.language': 'Язык (предпросмотр)',
        'file.new': 'Новая вкладка',
        'file.backend': 'Новая вкладка с выбором бэкенда',
        'file.attach': 'Прикрепить файл к текущему запросу',
        'file.close': 'Закрыть текущую вкладку',
        'file.duplicate': 'Дублировать вкладку',
        'file.rename': 'Переименовать вкладку',
        'file.exit': 'Выход',
        'help.open': 'Справка и руководство (отдельное окно)',
        'help.about': 'О программе',
        'help.language_title': 'Язык интерфейса',
        'help.language_body': 'Выберите язык в меню Настройки → Язык (предпросмотр). Строка меню, постоянные пункты меню, Справка и О программе изменятся сразу. Выбор сохраняется после перезапуска. Руководство и все 13 встроенных справок по программам доступны на всех 22 языках. При отсутствии или устаревании перевода справки показывается немецкий оригинал с соответствующей пометкой. Перевод интерфейса ещё проверяется; отдельные тексты могут отображаться на немецком или системном языке. Команды терминала и сохранённые имена не изменяются.',
        'language.save_error': 'Не удалось сохранить настройку языка.',
    }),
    'sv': ('Svenska', {
        'menu.file': 'Arkiv',
        'menu.paths': 'Sökvägar',
        'menu.profiles': 'Profiler',
        'menu.workspaces': 'Arbetsytor',
        'menu.view': 'Visa',
        'menu.settings': 'Inställningar',
        'menu.ai': 'AI',
        'menu.help': 'Hjälp',
        'menu.language': 'Språk (förhandsvisning)',
        'file.new': 'Ny flik',
        'file.backend': 'Ny flik med backend',
        'file.attach': 'Bifoga fil till aktuell prompt',
        'file.close': 'Stäng aktuell flik',
        'file.duplicate': 'Duplicera flik',
        'file.rename': 'Byt namn på flik',
        'file.exit': 'Avsluta',
        'help.open': 'Hjälp och handbok (separat fönster)',
        'help.about': 'Om',
        'help.language_title': 'Gränssnittets språk',
        'help.language_body': 'Välj ett språk under Inställningar → Språk (förhandsvisning). Menyraden, fasta menyalternativ, Hjälp och Om ändras direkt. Valet sparas efter omstart. Handboken och de 13 inbyggda programguiderna finns på alla 22 språk. Om en hjälpöversättning saknas eller är inaktuell visas det markerade tyska originalet. Gränssnittets översättning granskas fortfarande; enskilda texter kan visas på tyska eller systemspråket. Terminalkommandon och sparade namn ändras inte.',
        'language.save_error': 'Det gick inte att spara språkinställningen.',
    }),
    'th': ('ไทย', {
        'menu.file': 'ไฟล์',
        'menu.paths': 'พาธ',
        'menu.profiles': 'โปรไฟล์',
        'menu.workspaces': 'พื้นที่ทำงาน',
        'menu.view': 'มุมมอง',
        'menu.settings': 'การตั้งค่า',
        'menu.ai': 'AI',
        'menu.help': 'วิธีใช้',
        'menu.language': 'ภาษา (ตัวอย่าง)',
        'file.new': 'แท็บใหม่',
        'file.backend': 'แท็บใหม่พร้อมแบ็กเอนด์',
        'file.attach': 'แนบไฟล์กับพรอมต์ปัจจุบัน',
        'file.close': 'ปิดแท็บปัจจุบัน',
        'file.duplicate': 'ทำสำเนาแท็บ',
        'file.rename': 'เปลี่ยนชื่อแท็บ',
        'file.exit': 'ออก',
        'help.open': 'วิธีใช้และคู่มือ (หน้าต่างแยก)',
        'help.about': 'เกี่ยวกับ',
        'help.language_title': 'ภาษาของอินเทอร์เฟซ',
        'help.language_body': 'เลือกภาษาที่ การตั้งค่า → ภาษา (ตัวอย่าง) แถบเมนู รายการเมนูคงที่ วิธีใช้ และเกี่ยวกับจะเปลี่ยนทันที ตัวเลือกจะยังคงอยู่หลังเริ่มโปรแกรมใหม่ คู่มือและวิธีใช้โปรแกรมในตัวทั้ง 13 รายการมีครบทั้ง 22 ภาษา หากคำแปลวิธีใช้ขาดหายหรือล้าสมัย จะแสดงต้นฉบับภาษาเยอรมันพร้อมเครื่องหมายกำกับ การแปลส่วนติดต่อยังอยู่ระหว่างการตรวจสอบ บางข้อความอาจแสดงเป็นภาษาเยอรมันหรือภาษาระบบ คำสั่งเทอร์มินัลและชื่อที่บันทึกไว้จะไม่เปลี่ยนแปลง',
        'language.save_error': 'ไม่สามารถบันทึกการตั้งค่าภาษาได้',
    }),
    'tr': ('Türkçe', {
        'menu.file': 'Dosya',
        'menu.paths': 'Yollar',
        'menu.profiles': 'Profiller',
        'menu.workspaces': 'Çalışma alanları',
        'menu.view': 'Görünüm',
        'menu.settings': 'Ayarlar',
        'menu.ai': 'Yapay zekâ',
        'menu.help': 'Yardım',
        'menu.language': 'Dil (önizleme)',
        'file.new': 'Yeni sekme',
        'file.backend': 'Arka uç ile yeni sekme',
        'file.attach': 'Geçerli isteme dosya ekle',
        'file.close': 'Geçerli sekmeyi kapat',
        'file.duplicate': 'Sekmeyi çoğalt',
        'file.rename': 'Sekmeyi yeniden adlandır',
        'file.exit': 'Çıkış',
        'help.open': 'Yardım ve kılavuz (ayrı pencere)',
        'help.about': 'Hakkında',
        'help.language_title': 'Arayüz dili',
        'help.language_body': 'Ayarlar → Dil (önizleme) bölümünden bir dil seçin. Menü çubuğu, sabit menü öğeleri, Yardım ve Hakkında hemen değişir. Seçiminiz yeniden başlatmadan sonra korunur. Kılavuz ve 13 yerleşik program yardımı 22 dilin tümünde mevcuttur. Eksik veya eski yardım çevirileri yerine işaretlenmiş Almanca özgün metin gösterilir. Arayüz çevirisi henüz doğrulama aşamasındadır; bazı metinler Almanca veya sistem dilinde görünebilir. Terminal komutları ve kayıtlı adlar değişmez.',
        'language.save_error': 'Dil tercihi kaydedilemedi.',
    }),
    'uk': ('Українська', {
        'menu.file': 'Файл',
        'menu.paths': 'Шляхи',
        'menu.profiles': 'Профілі',
        'menu.workspaces': 'Робочі простори',
        'menu.view': 'Вигляд',
        'menu.settings': 'Налаштування',
        'menu.ai': 'ШІ',
        'menu.help': 'Довідка',
        'menu.language': 'Мова (попередній перегляд)',
        'file.new': 'Нова вкладка',
        'file.backend': 'Нова вкладка з вибором бекенду',
        'file.attach': 'Прикріпити файл до поточного запиту',
        'file.close': 'Закрити поточну вкладку',
        'file.duplicate': 'Дублювати вкладку',
        'file.rename': 'Перейменувати вкладку',
        'file.exit': 'Вихід',
        'help.open': 'Довідка й посібник (окреме вікно)',
        'help.about': 'Про програму',
        'help.language_title': 'Мова інтерфейсу',
        'help.language_body': 'Виберіть мову в меню Налаштування → Мова (попередній перегляд). Рядок меню, постійні пункти меню, Довідка та Про програму зміняться одразу. Вибір збережеться після перезапуску. Посібник і 13 вбудованих довідок про програми доступні всіма 22 мовами. Якщо переклад довідки відсутній або застарілий, відображається позначений німецький оригінал. Переклад інтерфейсу ще перевіряється; окремі тексти можуть відображатися німецькою або мовою системи. Команди термінала та збережені назви не змінюються.',
        'language.save_error': 'Не вдалося зберегти налаштування мови.',
    }),
    'vi': ('Tiếng Việt', {
        'menu.file': 'Tệp',
        'menu.paths': 'Đường dẫn',
        'menu.profiles': 'Hồ sơ',
        'menu.workspaces': 'Không gian làm việc',
        'menu.view': 'Hiển thị',
        'menu.settings': 'Cài đặt',
        'menu.ai': 'AI',
        'menu.help': 'Trợ giúp',
        'menu.language': 'Ngôn ngữ (xem trước)',
        'file.new': 'Thẻ mới',
        'file.backend': 'Thẻ mới với backend',
        'file.attach': 'Đính kèm tệp vào lời nhắc hiện tại',
        'file.close': 'Đóng thẻ hiện tại',
        'file.duplicate': 'Nhân bản thẻ',
        'file.rename': 'Đổi tên thẻ',
        'file.exit': 'Thoát',
        'help.open': 'Trợ giúp và hướng dẫn (cửa sổ riêng)',
        'help.about': 'Giới thiệu',
        'help.language_title': 'Ngôn ngữ giao diện',
        'help.language_body': 'Chọn ngôn ngữ trong Cài đặt → Ngôn ngữ (xem trước). Thanh menu, các mục menu cố định, Trợ giúp và Giới thiệu sẽ thay đổi ngay. Lựa chọn được giữ lại sau khi khởi động lại. Sổ tay và 13 mục trợ giúp chương trình tích hợp có đủ 22 ngôn ngữ. Nếu bản dịch trợ giúp bị thiếu hoặc đã cũ, văn bản gốc tiếng Đức có đánh dấu sẽ được hiển thị. Bản dịch giao diện vẫn đang được kiểm tra; một số văn bản có thể hiển thị bằng tiếng Đức hoặc ngôn ngữ hệ thống. Lệnh terminal và tên đã lưu không thay đổi.',
        'language.save_error': 'Không thể lưu tùy chọn ngôn ngữ.',
    }),
    'zh': ('简体中文', {
        'menu.file': '文件',
        'menu.paths': '路径',
        'menu.profiles': '配置文件',
        'menu.workspaces': '工作区',
        'menu.view': '视图',
        'menu.settings': '设置',
        'menu.ai': '人工智能',
        'menu.help': '帮助',
        'menu.language': '语言（预览）',
        'file.new': '新建标签页',
        'file.backend': '使用指定后端新建标签页',
        'file.attach': '将文件附加到当前提示',
        'file.close': '关闭当前标签页',
        'file.duplicate': '复制标签页',
        'file.rename': '重命名标签页',
        'file.exit': '退出',
        'help.open': '帮助和手册（独立窗口）',
        'help.about': '关于',
        'help.language_title': '界面语言',
        'help.language_body': '在设置 → 语言（预览）中选择语言。菜单栏、固定菜单项、帮助和关于将立即切换。重新启动后仍会保留所选语言。手册和13项内置程序帮助均提供全部22种语言。帮助译文缺失或过时时，将显示带有标记的德语原文。界面翻译仍在验证中；个别文本可能以德语或系统语言显示。终端命令和已保存的名称不会更改。',
        'language.save_error': '无法保存语言设置。',
    }),
}

# Stage-specific catalogs are merged once, before the public key set is frozen.
from shelldeck_i18n_menus import MENU_KEYS, MENU_ROWS

if set(MENU_ROWS) != set(ROWS) or len(MENU_KEYS) != len(set(MENU_KEYS)):
    raise ValueError("Invalid menu language coverage")
for code, (_, values) in ROWS.items():
    row = MENU_ROWS[code]
    if len(row) != len(MENU_KEYS):
        raise ValueError(f"Invalid menu translation count: {code}")
    additions = dict(zip(MENU_KEYS, row))
    values["help.language_body"] += "\n\n" + additions.pop("help.menu_update")
    if values.keys() & additions.keys():
        raise ValueError("Duplicate menu translation key")
    values.update(additions)

from shelldeck_i18n_view import VIEW_KEYS, VIEW_ROWS

if set(VIEW_ROWS) != set(ROWS) or len(VIEW_KEYS) != len(set(VIEW_KEYS)):
    raise ValueError("Invalid view menu language coverage")
for code, (_, values) in ROWS.items():
    row = VIEW_ROWS[code]
    if len(row) != len(VIEW_KEYS) or values.keys() & set(VIEW_KEYS):
        raise ValueError(f"Invalid view menu translations: {code}")
    values.update(zip(VIEW_KEYS, row))

from shelldeck_i18n_tooltips import TOOLTIP_KEYS, TOOLTIP_ROWS

if set(TOOLTIP_ROWS) != set(ROWS) or len(TOOLTIP_KEYS) != len(set(TOOLTIP_KEYS)):
    raise ValueError("Invalid tooltip language coverage")
for code, (_, values) in ROWS.items():
    row = TOOLTIP_ROWS[code]
    if len(row) != len(TOOLTIP_KEYS) or values.keys() & set(TOOLTIP_KEYS):
        raise ValueError(f"Invalid tooltip translations: {code}")
    additions = dict(zip(TOOLTIP_KEYS, row))
    values["help.language_body"] += "\n\n" + additions.pop("help.tooltip_update")
    values.update(additions)

from shelldeck_i18n_terminal import TERMINAL_KEYS, TERMINAL_ROWS

if set(TERMINAL_ROWS) != set(ROWS) or len(TERMINAL_KEYS) != len(set(TERMINAL_KEYS)):
    raise ValueError("Invalid terminal language coverage")
for code, (_, values) in ROWS.items():
    row = TERMINAL_ROWS[code]
    if len(row) != len(TERMINAL_KEYS) or values.keys() & set(TERMINAL_KEYS):
        raise ValueError(f"Invalid terminal translations: {code}")
    additions = dict(zip(TERMINAL_KEYS, row))
    values["help.language_body"] += "\n\n" + additions.pop("help.toolbar_update")
    values.update(additions)

from shelldeck_i18n_context import CONTEXT_KEYS, CONTEXT_ROWS

if set(CONTEXT_ROWS) != set(ROWS) or len(CONTEXT_KEYS) != len(set(CONTEXT_KEYS)):
    raise ValueError("Invalid context menu language coverage")
for code, (_, values) in ROWS.items():
    row = CONTEXT_ROWS[code]
    if len(row) != len(CONTEXT_KEYS) or values.keys() & set(CONTEXT_KEYS):
        raise ValueError(f"Invalid context menu translations: {code}")
    additions = dict(zip(CONTEXT_KEYS, row))
    values["help.language_body"] += "\n\n" + additions.pop("help.context_update")
    values.update(additions)

from shelldeck_i18n_history import HISTORY_KEYS, HISTORY_ROWS

if set(HISTORY_ROWS) != set(ROWS) or len(HISTORY_KEYS) != len(set(HISTORY_KEYS)):
    raise ValueError("Invalid history language coverage")
for code, (_, values) in ROWS.items():
    row = HISTORY_ROWS[code]
    if len(row) != len(HISTORY_KEYS) or values.keys() & set(HISTORY_KEYS):
        raise ValueError(f"Invalid history translations: {code}")
    additions = dict(zip(HISTORY_KEYS, row))
    values["help.language_body"] += "\n\n" + additions.pop("help.history_update")
    values.update(additions)

from shelldeck_i18n_quick import QUICK_KEYS, QUICK_ROWS

if set(QUICK_ROWS) != set(ROWS) or len(QUICK_KEYS) != len(set(QUICK_KEYS)):
    raise ValueError("Invalid quick-command language coverage")
for code, (_, values) in ROWS.items():
    row = QUICK_ROWS[code]
    if len(row) != len(QUICK_KEYS) or values.keys() & set(QUICK_KEYS):
        raise ValueError(f"Invalid quick-command translations: {code}")
    additions = dict(zip(QUICK_KEYS, row))
    values["help.language_body"] += "\n\n" + additions.pop("help.quick_update")
    values.update(additions)

from shelldeck_i18n_terminal_details import DETAIL_KEYS, DETAIL_ROWS, DIAG_KEYS, DIAG_ROWS

for keys, rows, help_key in (
        (DETAIL_KEYS, DETAIL_ROWS, "help.terminal_tips_update"),
        (DIAG_KEYS, DIAG_ROWS, "help.shell_diag_update")):
    if set(rows) != set(ROWS) or len(keys) != len(set(keys)):
        raise ValueError("Invalid terminal details language coverage")
    for code, (_, values) in ROWS.items():
        row = rows[code]
        if len(row) != len(keys) or values.keys() & set(keys):
            raise ValueError(f"Invalid terminal details translations: {code}")
        additions = dict(zip(keys, row))
        values["help.language_body"] += "\n\n" + additions.pop(help_key)
        values.update(additions)

from shelldeck_i18n_profile_dialogs import PROFILE_DIALOG_KEYS, PROFILE_DIALOG_ROWS

if set(PROFILE_DIALOG_ROWS) != set(ROWS) or len(PROFILE_DIALOG_KEYS) != len(set(PROFILE_DIALOG_KEYS)):
    raise ValueError("Invalid profile/workspace language coverage")
for code, (_, values) in ROWS.items():
    row = PROFILE_DIALOG_ROWS[code]
    if len(row) != len(PROFILE_DIALOG_KEYS) or values.keys() & set(PROFILE_DIALOG_KEYS):
        raise ValueError(f"Invalid profile/workspace translations: {code}")
    additions = dict(zip(PROFILE_DIALOG_KEYS, row))
    values["help.language_body"] += "\n\n" + additions.pop("help.profile_dialog_update")
    values.update(additions)

from shelldeck_i18n_settings import SETTINGS_DIALOG_KEYS, SETTINGS_DIALOG_ROWS

if set(SETTINGS_DIALOG_ROWS) != set(ROWS) or len(SETTINGS_DIALOG_KEYS) != len(set(SETTINGS_DIALOG_KEYS)):
    raise ValueError("Invalid settings dialog language coverage")
for code, (_, values) in ROWS.items():
    row = SETTINGS_DIALOG_ROWS[code]
    if len(row) != len(SETTINGS_DIALOG_KEYS) or values.keys() & set(SETTINGS_DIALOG_KEYS):
        raise ValueError(f"Invalid settings dialog translations: {code}")
    additions = dict(zip(SETTINGS_DIALOG_KEYS, row))
    values["help.language_body"] += "\n\n" + additions.pop("help.settings_dialog_update")
    values.update(additions)

from shelldeck_i18n_theme import THEME_KEYS, THEME_ROWS

if set(THEME_ROWS) != set(ROWS) or len(THEME_KEYS) != len(set(THEME_KEYS)):
    raise ValueError("Invalid theme dialog language coverage")
for code, (_, values) in ROWS.items():
    row = THEME_ROWS[code]
    if len(row) != len(THEME_KEYS) or values.keys() & set(THEME_KEYS):
        raise ValueError(f"Invalid theme dialog translations: {code}")
    additions = dict(zip(THEME_KEYS, row))
    values["help.language_body"] += "\n\n" + additions.pop("help.theme_update")
    values.update(additions)

from shelldeck_i18n_standard import STANDARD_KEYS, STANDARD_ROWS

if set(STANDARD_ROWS) != set(ROWS) or len(STANDARD_KEYS) != len(set(STANDARD_KEYS)):
    raise ValueError("Invalid standard dialog language coverage")
for code, (_, values) in ROWS.items():
    row = STANDARD_ROWS[code]
    if len(row) != len(STANDARD_KEYS) or values.keys() & set(STANDARD_KEYS):
        raise ValueError(f"Invalid standard dialog translations: {code}")
    additions = dict(zip(STANDARD_KEYS, row))
    values["help.language_body"] += "\n\n" + additions.pop("help.standard_update")
    values.update(additions)

from shelldeck_i18n_install import INSTALL_KEYS, INSTALL_ROWS

if set(INSTALL_ROWS) != set(ROWS) or len(INSTALL_KEYS) != len(set(INSTALL_KEYS)):
    raise ValueError("Invalid backend language coverage")
for code, (_, values) in ROWS.items():
    row = INSTALL_ROWS[code]
    if len(row) != len(INSTALL_KEYS) or values.keys() & set(INSTALL_KEYS):
        raise ValueError(f"Invalid backend translations: {code}")
    additions = dict(zip(INSTALL_KEYS, row))
    values["help.language_body"] += "\n\n" + additions.pop("help.backend_update")
    values.update(additions)

from shelldeck_i18n_integration import INTEGRATION_KEYS, INTEGRATION_ROWS

if set(INTEGRATION_ROWS) != set(ROWS) or len(INTEGRATION_KEYS) != len(set(INTEGRATION_KEYS)):
    raise ValueError("Invalid system integration language coverage")
for code, (_, values) in ROWS.items():
    row = INTEGRATION_ROWS[code]
    if len(row) != len(INTEGRATION_KEYS) or values.keys() & set(INTEGRATION_KEYS):
        raise ValueError(f"Invalid system integration translations: {code}")
    additions = dict(zip(INTEGRATION_KEYS, row))
    values["help.language_body"] += "\n\n" + additions.pop("help.integration_update")
    values.update(additions)

from shelldeck_i18n_ai import AI_KEYS, AI_ROWS

if set(AI_ROWS) != set(ROWS) or len(AI_KEYS) != len(set(AI_KEYS)):
    raise ValueError("Invalid AI language coverage")
for code, (_, values) in ROWS.items():
    row = AI_ROWS[code]
    if len(row) != len(AI_KEYS) or values.keys() & set(AI_KEYS):
        raise ValueError(f"Invalid AI translations: {code}")
    additions = dict(zip(AI_KEYS, row))
    values["help.language_body"] += "\n\n" + additions.pop("help.ai_update")
    values.update(additions)

from shelldeck_i18n_terminal_ui import TERMINAL_UI_KEYS, TERMINAL_UI_ROWS

if set(TERMINAL_UI_ROWS) != set(ROWS) or len(TERMINAL_UI_KEYS) != len(set(TERMINAL_UI_KEYS)):
    raise ValueError("Invalid terminal UI language coverage")
for code, (_, values) in ROWS.items():
    row = TERMINAL_UI_ROWS[code]
    if len(row) != len(TERMINAL_UI_KEYS) or values.keys() & set(TERMINAL_UI_KEYS):
        raise ValueError(f"Invalid terminal UI translations: {code}")
    additions = dict(zip(TERMINAL_UI_KEYS, row))
    values["help.language_body"] += "\n\n" + additions.pop("help.terminal_ui_update")
    values.update(additions)

from shelldeck_i18n_terminal_extra import TERMINAL_EXTRA_KEYS, TERMINAL_EXTRA_ROWS

if set(TERMINAL_EXTRA_ROWS) != set(ROWS) or len(TERMINAL_EXTRA_KEYS) != len(set(TERMINAL_EXTRA_KEYS)):
    raise ValueError("Invalid terminal extra language coverage")
for code, (_, values) in ROWS.items():
    row = TERMINAL_EXTRA_ROWS[code]
    if len(row) != len(TERMINAL_EXTRA_KEYS) or values.keys() & set(TERMINAL_EXTRA_KEYS):
        raise ValueError(f"Invalid terminal extra translations: {code}")
    additions = dict(zip(TERMINAL_EXTRA_KEYS, row))
    values["help.language_body"] += "\n\n" + additions.pop("help.terminal_extra_update")
    values.update(additions)

from shelldeck_i18n_diagnostics import DIAGNOSTIC_KEYS, DIAGNOSTIC_ROWS

if set(DIAGNOSTIC_ROWS) != set(ROWS) or len(DIAGNOSTIC_KEYS) != len(set(DIAGNOSTIC_KEYS)):
    raise ValueError("Invalid diagnostic language coverage")
for code, (_, values) in ROWS.items():
    row = DIAGNOSTIC_ROWS[code]
    if len(row) != len(DIAGNOSTIC_KEYS) or values.keys() & set(DIAGNOSTIC_KEYS):
        raise ValueError(f"Invalid diagnostic translations: {code}")
    additions = dict(zip(DIAGNOSTIC_KEYS, row))
    values["help.language_body"] += "\n\n" + additions.pop("help.diag_update")
    values.update(additions)

from shelldeck_i18n_diagnostics import OUTPUT_UNDO_KEYS, OUTPUT_UNDO_ROWS

if set(OUTPUT_UNDO_ROWS) != set(ROWS) or len(OUTPUT_UNDO_KEYS) != len(set(OUTPUT_UNDO_KEYS)):
    raise ValueError("Invalid output/undo language coverage")
for code, (_, values) in ROWS.items():
    row = OUTPUT_UNDO_ROWS[code]
    if len(row) != len(OUTPUT_UNDO_KEYS) or values.keys() & set(OUTPUT_UNDO_KEYS):
        raise ValueError(f"Invalid output/undo translations: {code}")
    values.update(dict(zip(OUTPUT_UNDO_KEYS, row)))

from shelldeck_i18n_status import STATUS_KEYS, STATUS_ROWS

if set(STATUS_ROWS) != set(ROWS) or len(STATUS_KEYS) != len(set(STATUS_KEYS)):
    raise ValueError("Invalid status language coverage")
for code, (_, values) in ROWS.items():
    row = STATUS_ROWS[code]
    if len(row) != len(STATUS_KEYS) or values.keys() & set(STATUS_KEYS):
        raise ValueError(f"Invalid status translations: {code}")
    additions = dict(zip(STATUS_KEYS, row))
    values["help.language_body"] += "\n\n" + additions.pop("help.status_update")
    values.update(additions)

from shelldeck_i18n_rtl_notes import RTL_NOTES, LANGUAGE_CHOICE_TIPS, POPUP_HELP_NOTES

if set(RTL_NOTES) != set(ROWS) or not all(text.strip() for text in RTL_NOTES.values()):
    raise ValueError("Invalid RTL help coverage")
for code, (_, values) in ROWS.items():
    values["help.language_body"] += "\n\n" + RTL_NOTES[code]

if set(LANGUAGE_CHOICE_TIPS) != set(ROWS) or set(POPUP_HELP_NOTES) != set(ROWS):
    raise ValueError("Invalid language selector coverage")
for code, (_, values) in ROWS.items():
    values["tip.language_choice"] = LANGUAGE_CHOICE_TIPS[code]
    values["help.language_body"] += "\n\n" + POPUP_HELP_NOTES[code]

from shelldeck_i18n_rtl_notes import HELP_LINK_NOTES

if set(HELP_LINK_NOTES) != set(ROWS) or not all(text.strip() for text in HELP_LINK_NOTES.values()):
    raise ValueError("Invalid help link note coverage")
for code, (_, values) in ROWS.items():
    values["help.language_body"] += "\n\n" + HELP_LINK_NOTES[code]

from shelldeck_i18n_explorer import EXPLORER_ROWS

if set(EXPLORER_ROWS) != set(ROWS) or any(len(row) != 3 or not all(text.strip() for text in row)
                                         for row in EXPLORER_ROWS.values()):
    raise ValueError("Invalid Explorer label coverage")
for code, (_, values) in ROWS.items():
    label, stale, help_text = EXPLORER_ROWS[code]
    values["integration.win_label"] = label
    values["integration.win_label_stale"] = stale
    values["help.language_body"] += "\n\n" + help_text

from shelldeck_i18n_process import PROCESS_KEYS, PROCESS_ROWS

if set(PROCESS_ROWS) != set(ROWS) or len(PROCESS_KEYS) != len(set(PROCESS_KEYS)):
    raise ValueError("Invalid process language coverage")
for code, (_, values) in ROWS.items():
    row = PROCESS_ROWS[code]
    if len(row) != len(PROCESS_KEYS) + 1 or values.keys() & set(PROCESS_KEYS):
        raise ValueError(f"Invalid process translations: {code}")
    values.update(dict(zip(PROCESS_KEYS, row[:-1])))
    values["help.language_body"] += "\n\n" + row[-1]

from shelldeck_i18n_launch import LAUNCH_KEYS, LAUNCH_ROWS

if set(LAUNCH_ROWS) != set(ROWS) or len(LAUNCH_KEYS) != len(set(LAUNCH_KEYS)):
    raise ValueError("Invalid launch language coverage")
for code, (_, values) in ROWS.items():
    row = LAUNCH_ROWS[code]
    if len(row) != len(LAUNCH_KEYS) + 1 or values.keys() & set(LAUNCH_KEYS):
        raise ValueError(f"Invalid launch translations: {code}")
    values.update(dict(zip(LAUNCH_KEYS, row[:-1])))
    values["help.language_body"] += "\n\n" + row[-1]

from shelldeck_i18n_startup import STARTUP_ROWS

if set(STARTUP_ROWS) != set(ROWS) or any(len(row) != 3 or not all(text.strip() for text in row)
                                         for row in STARTUP_ROWS.values()):
    raise ValueError("Invalid startup language coverage")
for code, (_, values) in ROWS.items():
    if values.keys() & {"startup.session_failed", "startup.self_skipped"}:
        raise ValueError("Duplicate startup key")
    message, skipped, help_text = STARTUP_ROWS[code]
    values["startup.session_failed"] = message
    values["startup.self_skipped"] = skipped
    values["help.language_body"] += "\n\n" + help_text

from shelldeck_i18n_packaging import PACKAGING_ROWS

if set(PACKAGING_ROWS) != set(ROWS) or any(len(row) != 9 or not all(text.strip() for text in row)
                                          for row in PACKAGING_ROWS.values()):
    raise ValueError("Invalid packaging language coverage")
for code, (_, values) in ROWS.items():
    values["help.language_body"] += "\n\n" + PACKAGING_ROWS[code][-1]

from shelldeck_i18n_task_details import TASK_DETAIL_KEYS, TASK_DETAIL_ROWS

if set(TASK_DETAIL_ROWS) != set(ROWS) or len(TASK_DETAIL_KEYS) != len(set(TASK_DETAIL_KEYS)):
    raise ValueError("Invalid task details language coverage")
for code, (_, values) in ROWS.items():
    row = TASK_DETAIL_ROWS[code]
    if len(row) != len(TASK_DETAIL_KEYS) + 1 or values.keys() & set(TASK_DETAIL_KEYS):
        raise ValueError(f"Invalid task details translations: {code}")
    values.update(dict(zip(TASK_DETAIL_KEYS, row[:-1])))
    values["help.language_body"] += "\n\n" + row[-1]

from shelldeck_i18n_grid_notices import GRID_NOTICE_KEYS, GRID_NOTICE_ROWS

if set(GRID_NOTICE_ROWS) != set(ROWS) or len(GRID_NOTICE_KEYS) != len(set(GRID_NOTICE_KEYS)):
    raise ValueError("Invalid grid notice language coverage")
for code, (_, values) in ROWS.items():
    row = GRID_NOTICE_ROWS[code]
    if len(row) != len(GRID_NOTICE_KEYS) + 1 or values.keys() & set(GRID_NOTICE_KEYS):
        raise ValueError(f"Invalid grid notice translations: {code}")
    values.update(dict(zip(GRID_NOTICE_KEYS, row[:-1])))
    values["help.language_body"] += "\n\n" + row[-1]

from shelldeck_i18n_embedding import EMBED_KEYS, EMBED_ROWS

if set(EMBED_ROWS) != set(ROWS) or len(EMBED_KEYS) != len(set(EMBED_KEYS)):
    raise ValueError("Invalid embedded terminal language coverage")
for code, (_, values) in ROWS.items():
    row = EMBED_ROWS[code]
    if len(row) != len(EMBED_KEYS) + 1 or values.keys() & set(EMBED_KEYS):
        raise ValueError(f"Invalid embedded terminal translations: {code}")
    values.update(dict(zip(EMBED_KEYS, row[:-1])))
    values["help.language_body"] += "\n\n" + row[-1]

from shelldeck_i18n_program_fallback import PROGRAM_FALLBACK_ROWS

if set(PROGRAM_FALLBACK_ROWS) != set(ROWS):
    raise ValueError("Invalid program fallback language coverage")
for code, (_, values) in ROWS.items():
    if "program_ui.custom_heading" in values:
        raise ValueError("Duplicate custom help heading")
    heading, note = PROGRAM_FALLBACK_ROWS[code]
    values["program_ui.custom_heading"] = heading
    values["help.language_body"] += "\n\n" + note

from shelldeck_i18n_zoom import ZOOM_KEYS, ZOOM_ROWS

if set(ZOOM_ROWS) != set(ROWS):
    raise ValueError("Invalid zoom language coverage")
for code, (_, values) in ROWS.items():
    row = ZOOM_ROWS[code]
    if len(row) != len(ZOOM_KEYS) + 1 or values.keys() & set(ZOOM_KEYS):
        raise ValueError(f"Invalid zoom translations: {code}")
    values.update(dict(zip(ZOOM_KEYS, row[:-1])))
    values["help.language_body"] += "\n\n" + row[-1]

from shelldeck_i18n_editor import EDITOR_KEYS, EDITOR_ROWS

if set(EDITOR_ROWS) != set(ROWS):
    raise ValueError("Invalid editor language coverage")
for code, (_, values) in ROWS.items():
    labels, help_text = EDITOR_ROWS[code]
    row = labels.split("|")
    if len(row) != len(EDITOR_KEYS) or values.keys() & set(EDITOR_KEYS):
        raise ValueError(f"Invalid editor translations: {code}")
    values.update(dict(zip(EDITOR_KEYS, row)))
    values["help.language_body"] += "\n\n" + help_text

from shelldeck_i18n_tab_monitor import TAB_KEYS, TAB_ROWS, PREVIEW_COLOR_ROWS

if set(TAB_ROWS) != set(ROWS):
    raise ValueError("Invalid tab monitor language coverage")
for code, (_, values) in ROWS.items():
    labels, _ = TAB_ROWS[code]
    row = labels.split("|")
    if len(row) != len(TAB_KEYS) or values.keys() & set(TAB_KEYS):
        raise ValueError(f"Invalid tab monitor translations: {code}")
    values.update(dict(zip(TAB_KEYS, row)))
    values["tabwatch.preview_colors"] = PREVIEW_COLOR_ROWS[code][0]

from shelldeck_i18n_shortcuts import SHORTCUT_KEYS, SHORTCUT_ROWS

if set(SHORTCUT_ROWS) != set(ROWS):
    raise ValueError("Invalid shortcut language coverage")
for code, (_, values) in ROWS.items():
    labels, help_text = SHORTCUT_ROWS[code]
    row = labels.split("|") + [help_text]
    if len(row) != len(SHORTCUT_KEYS) or values.keys() & set(SHORTCUT_KEYS):
        raise ValueError(f"Invalid shortcut translations: {code}")
    values.update(dict(zip(SHORTCUT_KEYS, row)))

from shelldeck_i18n_quick_groups import GROUP_KEYS, GROUP_ROWS

if set(GROUP_ROWS) != set(ROWS):
    raise ValueError("Invalid quick group language coverage")
for code, (_, values) in ROWS.items():
    labels, _ = GROUP_ROWS[code]
    row = labels.split("|")
    if len(row) != len(GROUP_KEYS) or values.keys() & set(GROUP_KEYS):
        raise ValueError(f"Invalid quick group translations: {code}")
    values.update(dict(zip(GROUP_KEYS, row)))

from shelldeck_i18n_group_management import MANAGEMENT_KEYS, MANAGEMENT_ROWS

if set(MANAGEMENT_ROWS) != set(ROWS):
    raise ValueError("Invalid group management language coverage")
for code, (_, values) in ROWS.items():
    labels, _ = MANAGEMENT_ROWS[code]
    row = labels.split("|")
    if len(row) != len(MANAGEMENT_KEYS) or values.keys() & set(MANAGEMENT_KEYS):
        raise ValueError(f"Invalid group management translations: {code}")
    values.update(dict(zip(MANAGEMENT_KEYS, row)))

from shelldeck_i18n_profile_quick import PROFILE_QUICK_KEYS, PROFILE_QUICK_ROWS

if set(PROFILE_QUICK_ROWS) != set(ROWS):
    raise ValueError("Invalid profile quick command language coverage")
for code, (_, values) in ROWS.items():
    row = PROFILE_QUICK_ROWS[code]
    if len(row) != len(PROFILE_QUICK_KEYS) or values.keys() & set(PROFILE_QUICK_KEYS):
        raise ValueError(f"Invalid profile quick command translations: {code}")
    values.update(dict(zip(PROFILE_QUICK_KEYS, row)))

from shelldeck_i18n_settings_center import CENTER_KEYS, CENTER_ROWS

if set(CENTER_ROWS) != set(ROWS):
    raise ValueError("Invalid settings center language coverage")
for code, (_, values) in ROWS.items():
    row = CENTER_ROWS[code].split('|')
    if len(row) != len(CENTER_KEYS) or values.keys() & set(CENTER_KEYS):
        raise ValueError(f"Invalid settings center translations: {code}")
    values.update(dict(zip(CENTER_KEYS, row)))

from shelldeck_i18n_quick_appearance import APPEARANCE_KEYS, APPEARANCE_ROWS

if set(APPEARANCE_ROWS) != set(ROWS):
    raise ValueError("Invalid quick appearance language coverage")
for code, (_, values) in ROWS.items():
    row = APPEARANCE_ROWS[code].split('|')
    if len(row) != len(APPEARANCE_KEYS) or values.keys() & set(APPEARANCE_KEYS):
        raise ValueError(f"Invalid quick appearance translations: {code}")
    values.update(dict(zip(APPEARANCE_KEYS, row)))

from shelldeck_i18n_autogroup import AUTO_KEYS, AUTO_ROWS

if set(AUTO_ROWS) != set(ROWS):
    raise ValueError("Invalid automatic grouping language coverage")
for code, (_, values) in ROWS.items():
    row = AUTO_ROWS[code].split('|')
    if len(row) != len(AUTO_KEYS) or values.keys() & set(AUTO_KEYS):
        raise ValueError(f"Invalid automatic grouping translations: {code}")
    values.update(dict(zip(AUTO_KEYS, row)))

KEYS = tuple(ROWS["de"][1])
