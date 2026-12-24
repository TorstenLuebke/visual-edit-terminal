"""Localized renderer and opt-in startup diagnostic notices."""

GRID_NOTICE_KEYS = ("diag.pyte_fallback", "diag.startup_disabled")
GRID_NOTICE_ROWS = {'de': ('pyte nicht installiert – klassische Ansicht aktiv',
        'ShellDeck Startdiagnose deaktiviert: {error}',
        'Der VT-Hinweis bei fehlendem pyte und Fehler der optionalen Startaufzeichnung erscheinen in der '
        'Oberflächensprache. Die ursprünglichen Fehlerdetails bleiben unverändert.'),
 'en': ('pyte not installed – classic view active',
        'ShellDeck startup diagnostics disabled: {error}',
        'The VT notice when pyte is missing and errors in optional startup recording use the interface '
        'language. Original error details remain unchanged.'),
 'ar': ('pyte غير مثبتة – العرض التقليدي نشط',
        'تم تعطيل تشخيص بدء تشغيل ShellDeck: {error}',
        'يظهر تنبيه VT عند غياب pyte وأخطاء التسجيل الاختياري عند بدء التشغيل بلغة الواجهة. تبقى تفاصيل '
        'الأخطاء الأصلية دون تغيير.'),
 'br': ('pyte não instalado – visualização clássica ativa',
        'Diagnóstico de inicialização do ShellDeck desativado: {error}',
        'O aviso de VT quando falta pyte e os erros da gravação opcional na inicialização usam o idioma da '
        'interface. Os detalhes originais dos erros permanecem inalterados.'),
 'cs': ('pyte není nainstalován – klasické zobrazení je aktivní',
        'Diagnostika spuštění ShellDeck vypnuta: {error}',
        'Upozornění VT při chybějícím pyte a chyby volitelného záznamu při spuštění používají jazyk '
        'rozhraní. Původní podrobnosti chyb zůstávají beze změny.'),
 'el': ('Το pyte δεν είναι εγκατεστημένο – ενεργή η κλασική προβολή',
        'Απενεργοποιήθηκε η διάγνωση εκκίνησης του ShellDeck: {error}',
        'Η ειδοποίηση VT όταν λείπει το pyte και τα σφάλματα της προαιρετικής καταγραφής εκκίνησης '
        'εμφανίζονται στη γλώσσα της διεπαφής. Οι αρχικές λεπτομέρειες σφαλμάτων παραμένουν αμετάβλητες.'),
 'es': ('pyte no está instalado – vista clásica activa',
        'Diagnóstico de inicio de ShellDeck desactivado: {error}',
        'El aviso de VT cuando falta pyte y los errores de la grabación opcional al iniciar usan el idioma '
        'de la interfaz. Los detalles originales de los errores no cambian.'),
 'fa': ('pyte نصب نشده است – نمای کلاسیک فعال است',
        'عیب\u200cیابی آغاز ShellDeck غیرفعال شد: {error}',
        'پیام VT در صورت نبود pyte و خطاهای ضبط اختیاری هنگام آغاز به زبان رابط نمایش داده می\u200cشوند. '
        'جزئیات اصلی خطاها بدون تغییر می\u200cمانند.'),
 'fr': ('pyte non installé – vue classique active',
        'Diagnostic de démarrage de ShellDeck désactivé : {error}',
        'Le message VT en l’absence de pyte et les erreurs de l’enregistrement facultatif au démarrage '
        'utilisent la langue de l’interface. Les détails d’erreur d’origine restent inchangés.'),
 'hi': ('pyte स्थापित नहीं है – क्लासिक दृश्य सक्रिय है',
        'ShellDeck आरंभ निदान निष्क्रिय: {error}',
        'pyte न होने पर VT सूचना और वैकल्पिक आरंभ रिकॉर्डिंग की त्रुटियाँ इंटरफ़ेस की भाषा में दिखाई देती '
        'हैं। मूल त्रुटि विवरण अपरिवर्तित रहते हैं।'),
 'it': ('pyte non installato – vista classica attiva',
        'Diagnostica di avvio di ShellDeck disattivata: {error}',
        'L’avviso VT quando manca pyte e gli errori della registrazione facoltativa all’avvio usano la '
        'lingua dell’interfaccia. I dettagli originali degli errori restano invariati.'),
 'ja': ('pyte が未インストール – クラシック表示が有効',
        'ShellDeck の起動診断を無効にしました: {error}',
        'pyte がない場合の VT 通知と任意の起動時記録のエラーはインターフェースの言語で表示されます。元のエラー詳細は変更されません。'),
 'ko': ('pyte 미설치 – 클래식 보기 활성화',
        'ShellDeck 시작 진단 비활성화: {error}',
        'pyte가 없을 때의 VT 알림과 선택적 시작 기록 오류는 인터페이스 언어로 표시됩니다. 원래 오류 세부 정보는 변경되지 않습니다.'),
 'nl': ('pyte niet geïnstalleerd – klassieke weergave actief',
        'Opstartdiagnose van ShellDeck uitgeschakeld: {error}',
        'De VT-melding bij ontbrekende pyte en fouten bij de optionele opstartopname gebruiken de '
        'interfacetaal. De oorspronkelijke foutdetails blijven ongewijzigd.'),
 'pl': ('pyte nie jest zainstalowany – aktywny widok klasyczny',
        'Diagnostyka uruchamiania ShellDeck wyłączona: {error}',
        'Komunikat VT przy braku pyte i błędy opcjonalnego nagrywania przy uruchamianiu używają języka '
        'interfejsu. Oryginalne szczegóły błędów pozostają bez zmian.'),
 'ru': ('pyte не установлен — активен классический вид',
        'Диагностика запуска ShellDeck отключена: {error}',
        'Уведомление VT при отсутствии pyte и ошибки необязательной записи при запуске отображаются на языке '
        'интерфейса. Исходные сведения об ошибках не меняются.'),
 'sv': ('pyte är inte installerat – klassisk vy aktiv',
        'Startdiagnostik för ShellDeck inaktiverad: {error}',
        'VT-meddelandet när pyte saknas och fel vid valfri startinspelning använder gränssnittets språk. '
        'Ursprungliga feluppgifter förblir oförändrade.'),
 'th': ('ไม่ได้ติดตั้ง pyte – ใช้มุมมองแบบคลาสสิก',
        'ปิดการวินิจฉัยการเริ่มต้น ShellDeck: {error}',
        'ข้อความ VT เมื่อไม่มี pyte และข้อผิดพลาดจากการบันทึกขณะเริ่มต้นแบบเลือกได้ใช้ภาษาของส่วนติดต่อ '
        'รายละเอียดข้อผิดพลาดเดิมไม่เปลี่ยนแปลง'),
 'tr': ('pyte kurulu değil – klasik görünüm etkin',
        'ShellDeck başlangıç tanılaması devre dışı: {error}',
        'pyte eksik olduğunda VT bildirimi ve isteğe bağlı başlangıç kaydı hataları arayüz dilinde '
        'gösterilir. Özgün hata ayrıntıları değişmez.'),
 'uk': ('pyte не встановлено — активний класичний вигляд',
        'Діагностику запуску ShellDeck вимкнено: {error}',
        'Сповіщення VT за відсутності pyte та помилки необов’язкового запису під час запуску відображаються '
        'мовою інтерфейсу. Початкові відомості про помилки залишаються незмінними.'),
 'vi': ('Chưa cài pyte – chế độ xem cổ điển đang hoạt động',
        'Đã tắt chẩn đoán khởi động ShellDeck: {error}',
        'Thông báo VT khi thiếu pyte và lỗi ghi tùy chọn lúc khởi động sử dụng ngôn ngữ giao diện. Chi tiết '
        'lỗi gốc không thay đổi.'),
 'zh': ('未安装 pyte – 经典视图已启用', 'ShellDeck 启动诊断已禁用：{error}', '缺少 pyte 时的 VT 提示以及可选启动录制的错误使用界面语言。原始错误详情保持不变。')}
