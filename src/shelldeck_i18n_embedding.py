"""Localized notices from the embeddable terminal API."""

EMBED_KEYS = ('embed_ui.folder_missing', 'embed_ui.folder_invalid', 'embed_ui.inactive')
EMBED_ROWS = {'de': ('[Arbeitsordner nicht gefunden: {path}]',
        '[Arbeitsordner ungültig: {path}]',
        '[Shell ist nicht aktiv; Text wurde nicht gesendet.]',
        'Bei der eingebetteten Terminalkomponente werden Meldungen zu fehlenden oder ungültigen Arbeitsordnern '
        'und zur inaktiven Shell in der Oberflächensprache angezeigt. Pfade und gesendete Inhalte bleiben '
        'unverändert.'),
 'en': ('[Working directory not found: {path}]',
        '[Invalid working directory: {path}]',
        '[Shell is not active; text was not sent.]',
        'In the embedded terminal component, notices about missing or invalid working directories and an '
        'inactive shell use the interface language. Paths and sent content remain unchanged.'),
 'ar': ('[مجلد العمل غير موجود: {path}]',
        '[مجلد العمل غير صالح: {path}]',
        '[الصدفة غير نشطة؛ لم يُرسل النص.]',
        'تعرض مكوّنة الطرفية المضمّنة رسائل مجلد العمل المفقود أو غير الصالح والصدفة غير النشطة بلغة الواجهة. '
        'تبقى المسارات والمحتويات المرسلة دون تغيير.'),
 'br': ('[Diretório de trabalho não encontrado: {path}]',
        '[Diretório de trabalho inválido: {path}]',
        '[Shell inativo; o texto não foi enviado.]',
        'No componente de terminal incorporado, os avisos sobre diretórios de trabalho ausentes ou inválidos e '
        'shell inativo usam o idioma da interface. Caminhos e conteúdo enviado permanecem inalterados.'),
 'cs': ('[Pracovní adresář nenalezen: {path}]',
        '[Neplatný pracovní adresář: {path}]',
        '[Shell není aktivní; text nebyl odeslán.]',
        'Ve vestavěné terminálové komponentě se oznámení o chybějících či neplatných pracovních adresářích a '
        'neaktivním shellu zobrazují v jazyce rozhraní. Cesty a odesílaný obsah zůstávají beze změny.'),
 'el': ('[Ο κατάλογος εργασίας δεν βρέθηκε: {path}]',
        '[Μη έγκυρος κατάλογος εργασίας: {path}]',
        '[Το κέλυφος δεν είναι ενεργό· το κείμενο δεν στάλθηκε.]',
        'Στο ενσωματωμένο τερματικό, οι ειδοποιήσεις για καταλόγους εργασίας που λείπουν ή δεν είναι έγκυροι '
        'και για ανενεργό κέλυφος εμφανίζονται στη γλώσσα της διεπαφής. Οι διαδρομές και το αποστελλόμενο '
        'περιεχόμενο δεν αλλάζουν.'),
 'es': ('[Directorio de trabajo no encontrado: {path}]',
        '[Directorio de trabajo no válido: {path}]',
        '[La shell no está activa; no se envió el texto.]',
        'En el componente de terminal integrado, los avisos sobre directorios de trabajo inexistentes o no '
        'válidos y una shell inactiva usan el idioma de la interfaz. Las rutas y el contenido enviado no '
        'cambian.'),
 'fa': ('[پوشهٔ کاری پیدا نشد: {path}]',
        '[پوشهٔ کاری نامعتبر است: {path}]',
        '[پوسته فعال نیست؛ متن ارسال نشد.]',
        'در مؤلفهٔ پایانهٔ تعبیه\u200cشده، پیام\u200cهای مربوط به پوشهٔ کاری ناموجود یا نامعتبر و پوستهٔ '
        'غیرفعال به زبان رابط نمایش داده می\u200cشوند. مسیرها و محتوای ارسالی بدون تغییر می\u200cمانند.'),
 'fr': ('[Dossier de travail introuvable : {path}]',
        '[Dossier de travail non valide : {path}]',
        '[Le shell est inactif ; le texte n’a pas été envoyé.]',
        'Dans le composant de terminal intégré, les messages concernant les dossiers de travail absents ou non '
        'valides et un shell inactif utilisent la langue de l’interface. Les chemins et le contenu envoyé '
        'restent inchangés.'),
 'hi': ('[कार्य निर्देशिका नहीं मिली: {path}]',
        '[अमान्य कार्य निर्देशिका: {path}]',
        '[शेल सक्रिय नहीं है; पाठ नहीं भेजा गया।]',
        'एम्बेड किए गए टर्मिनल घटक में अनुपलब्ध या अमान्य कार्य निर्देशिकाओं और निष्क्रिय शेल के संदेश '
        'इंटरफ़ेस की भाषा में दिखाई देते हैं। पथ और भेजी गई सामग्री अपरिवर्तित रहती हैं।'),
 'it': ('[Cartella di lavoro non trovata: {path}]',
        '[Cartella di lavoro non valida: {path}]',
        '[La shell non è attiva; il testo non è stato inviato.]',
        'Nel componente terminale incorporato, gli avvisi sulle cartelle di lavoro mancanti o non valide e '
        'sulla shell inattiva usano la lingua dell’interfaccia. Percorsi e contenuto inviato restano '
        'invariati.'),
 'ja': ('[作業ディレクトリが見つかりません: {path}]',
        '[無効な作業ディレクトリ: {path}]',
        '[シェルが動作していないため、テキストは送信されませんでした。]',
        '組み込み端末コンポーネントでは、存在しない作業ディレクトリや無効な作業ディレクトリ、非稼働のシェルに関する通知がインターフェースの言語で表示されます。パスと送信内容は変更されません。'),
 'ko': ('[작업 디렉터리를 찾을 수 없음: {path}]',
        '[잘못된 작업 디렉터리: {path}]',
        '[셸이 활성 상태가 아니므로 텍스트를 보내지 않았습니다.]',
        '내장 터미널 구성 요소에서 없거나 잘못된 작업 디렉터리와 비활성 셸에 관한 알림은 인터페이스 언어로 표시됩니다. 경로와 전송 내용은 변경되지 않습니다.'),
 'nl': ('[Werkmap niet gevonden: {path}]',
        '[Ongeldige werkmap: {path}]',
        '[De shell is niet actief; tekst is niet verzonden.]',
        'In de ingebedde terminalcomponent worden meldingen over ontbrekende of ongeldige werkmappen en een '
        'inactieve shell in de interfacetaal weergegeven. Paden en verzonden inhoud blijven ongewijzigd.'),
 'pl': ('[Nie znaleziono katalogu roboczego: {path}]',
        '[Nieprawidłowy katalog roboczy: {path}]',
        '[Powłoka nie jest aktywna; tekst nie został wysłany.]',
        'W osadzonym komponencie terminala komunikaty o brakujących lub nieprawidłowych katalogach roboczych i '
        'nieaktywnej powłoce używają języka interfejsu. Ścieżki i wysyłana zawartość pozostają bez zmian.'),
 'ru': ('[Рабочий каталог не найден: {path}]',
        '[Недопустимый рабочий каталог: {path}]',
        '[Оболочка не активна; текст не отправлен.]',
        'Во встраиваемом терминальном компоненте сообщения об отсутствующих или недопустимых рабочих каталогах '
        'и неактивной оболочке отображаются на языке интерфейса. Пути и отправляемое содержимое не меняются.'),
 'sv': ('[Arbetskatalogen hittades inte: {path}]',
        '[Ogiltig arbetskatalog: {path}]',
        '[Skalet är inte aktivt; texten skickades inte.]',
        'I den inbäddade terminalkomponenten visas meddelanden om saknade eller ogiltiga arbetskataloger och '
        'ett inaktivt skal på gränssnittets språk. Sökvägar och skickat innehåll förblir oförändrade.'),
 'th': ('[ไม่พบไดเรกทอรีทำงาน: {path}]',
        '[ไดเรกทอรีทำงานไม่ถูกต้อง: {path}]',
        '[เชลล์ไม่ทำงาน จึงไม่ได้ส่งข้อความ]',
        'ในส่วนประกอบเทอร์มินัลแบบฝัง '
        'ข้อความแจ้งเกี่ยวกับไดเรกทอรีทำงานที่ไม่มีหรือไม่ถูกต้องและเชลล์ที่ไม่ทำงานจะแสดงเป็นภาษาของส่วนติดต่อ '
        'พาธและเนื้อหาที่ส่งไม่เปลี่ยนแปลง'),
 'tr': ('[Çalışma dizini bulunamadı: {path}]',
        '[Geçersiz çalışma dizini: {path}]',
        '[Kabuk etkin değil; metin gönderilmedi.]',
        'Gömülü terminal bileşeninde eksik veya geçersiz çalışma dizinleri ve etkin olmayan kabukla ilgili '
        'bildirimler arayüz dilinde gösterilir. Yollar ve gönderilen içerik değişmez.'),
 'uk': ('[Робочий каталог не знайдено: {path}]',
        '[Неприпустимий робочий каталог: {path}]',
        '[Оболонка не активна; текст не надіслано.]',
        'У вбудованому термінальному компоненті повідомлення про відсутні чи неприпустимі робочі каталоги та '
        'неактивну оболонку відображаються мовою інтерфейсу. Шляхи та надісланий вміст залишаються '
        'незмінними.'),
 'vi': ('[Không tìm thấy thư mục làm việc: {path}]',
        '[Thư mục làm việc không hợp lệ: {path}]',
        '[Shell không hoạt động; văn bản chưa được gửi.]',
        'Trong thành phần thiết bị đầu cuối nhúng, thông báo về thư mục làm việc bị thiếu hoặc không hợp lệ và '
        'shell không hoạt động sử dụng ngôn ngữ giao diện. Đường dẫn và nội dung gửi đi không thay đổi.'),
 'zh': ('[找不到工作目录：{path}]',
        '[工作目录无效：{path}]',
        '[Shell 未运行；文本未发送。]',
        '嵌入式终端组件中，工作目录不存在或无效以及 Shell 未运行的提示使用界面语言。路径和发送的内容保持不变。')}
