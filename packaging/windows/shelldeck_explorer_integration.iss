; ShellDeck - Explorer-Integration (Include fuer das Inno-Setup-Hauptskript)
;
; Einbinden im Haupt-Setup ueber:
;     #include "shelldeck_explorer_integration.iss"
;
; Erwartet, dass das Haupt-Setup die Programmdatei {app}\ShellDeck.exe
; installiert. Es werden ausschliesslich benutzerbezogene Schluessel unter
; HKCU\Software\Classes gesetzt - keine systemweite HKLM-Aenderung.
;
; Der Eintrag "In ShellDeck oeffnen" erscheint unter Windows 11 ggf. erst
; unter "Weitere Optionen anzeigen". ShellDeck wird dadurch NICHT zum nativen
; Windows-Standard-Terminalhost (siehe Projektdokumentation).

; UTF-8: Inno Setup 6.3+; aktive Setup-Sprache (nicht ShellDeck-Einstellung).
; Sprachkennungen und Einbindung siehe packaging/README.md.

[Tasks]
Name: "shelldeck_explorer"; Description: "{code:ShellDeckInstallerText|Task}"; GroupDescription: "{code:ShellDeckInstallerText|Group}"; Flags: unchecked
Name: "shelldeck_explorer_drives"; Description: "{code:ShellDeckInstallerText|Drives}"; GroupDescription: "{code:ShellDeckInstallerText|Group}"; Flags: unchecked

[Registry]
; --- Ordner (Rechtsklick auf einen Ordner) -> %1 ist der Ordnerpfad ---
Root: HKCU; Subkey: "Software\Classes\Directory\shell\ShellDeck"; ValueType: string; ValueData: "{code:ShellDeckInstallerText|Label}"; Flags: uninsdeletekey; Tasks: shelldeck_explorer
Root: HKCU; Subkey: "Software\Classes\Directory\shell\ShellDeck"; ValueType: string; ValueName: "Icon"; ValueData: """{app}\ShellDeck.exe"",0"; Tasks: shelldeck_explorer
Root: HKCU; Subkey: "Software\Classes\Directory\shell\ShellDeck\command"; ValueType: string; ValueData: """{app}\ShellDeck.exe"" --working-directory ""%1"""; Tasks: shelldeck_explorer

; --- Ordnerhintergrund (Rechtsklick in den freien Bereich) -> %V ---
Root: HKCU; Subkey: "Software\Classes\Directory\Background\shell\ShellDeck"; ValueType: string; ValueData: "{code:ShellDeckInstallerText|Label}"; Flags: uninsdeletekey; Tasks: shelldeck_explorer
Root: HKCU; Subkey: "Software\Classes\Directory\Background\shell\ShellDeck"; ValueType: string; ValueName: "Icon"; ValueData: """{app}\ShellDeck.exe"",0"; Tasks: shelldeck_explorer
Root: HKCU; Subkey: "Software\Classes\Directory\Background\shell\ShellDeck\command"; ValueType: string; ValueData: """{app}\ShellDeck.exe"" --working-directory ""%V"""; Tasks: shelldeck_explorer

; --- Laufwerke (optional) -> %V ist der Laufwerksstamm ---
Root: HKCU; Subkey: "Software\Classes\Drive\shell\ShellDeck"; ValueType: string; ValueData: "{code:ShellDeckInstallerText|Label}"; Flags: uninsdeletekey; Tasks: shelldeck_explorer_drives
Root: HKCU; Subkey: "Software\Classes\Drive\shell\ShellDeck"; ValueType: string; ValueName: "Icon"; ValueData: """{app}\ShellDeck.exe"",0"; Tasks: shelldeck_explorer_drives
Root: HKCU; Subkey: "Software\Classes\Drive\shell\ShellDeck\command"; ValueType: string; ValueData: """{app}\ShellDeck.exe"" --working-directory ""%V"""; Tasks: shelldeck_explorer_drives

[CustomMessages]
; All values are available even if the host setup declares only a subset of languages.
ShellDeckExplorerLabel_de=In ShellDeck öffnen
ShellDeckExplorerTask_de=„In ShellDeck öffnen“ zum Explorer-Kontextmenü hinzufügen
ShellDeckExplorerDrives_de=Auch für Laufwerke anzeigen
ShellDeckExplorerGroup_de=Explorer-Integration:
ShellDeckExplorerLabel_en=Open in ShellDeck
ShellDeckExplorerTask_en=Add “Open in ShellDeck” to the Explorer context menu
ShellDeckExplorerDrives_en=Also show for drives
ShellDeckExplorerGroup_en=Explorer integration:
ShellDeckExplorerLabel_ar=فتح في ShellDeck
ShellDeckExplorerTask_ar=إضافة «فتح في ShellDeck» إلى قائمة سياق المستكشف
ShellDeckExplorerDrives_ar=الإظهار أيضًا لمحركات الأقراص
ShellDeckExplorerGroup_ar=تكامل المستكشف:
ShellDeckExplorerLabel_br=Abrir no ShellDeck
ShellDeckExplorerTask_br=Adicionar “Abrir no ShellDeck” ao menu de contexto do Explorador
ShellDeckExplorerDrives_br=Mostrar também para unidades
ShellDeckExplorerGroup_br=Integração com o Explorador:
ShellDeckExplorerLabel_cs=Otevřít v ShellDecku
ShellDeckExplorerTask_cs=Přidat „Otevřít v ShellDecku“ do místní nabídky Průzkumníka
ShellDeckExplorerDrives_cs=Zobrazit také pro jednotky
ShellDeckExplorerGroup_cs=Integrace s Průzkumníkem:
ShellDeckExplorerLabel_el=Άνοιγμα στο ShellDeck
ShellDeckExplorerTask_el=Προσθήκη «Άνοιγμα στο ShellDeck» στο μενού περιβάλλοντος της Εξερεύνησης
ShellDeckExplorerDrives_el=Εμφάνιση και για μονάδες δίσκου
ShellDeckExplorerGroup_el=Ενσωμάτωση στην Εξερεύνηση:
ShellDeckExplorerLabel_es=Abrir en ShellDeck
ShellDeckExplorerTask_es=Añadir «Abrir en ShellDeck» al menú contextual del Explorador
ShellDeckExplorerDrives_es=Mostrar también para unidades
ShellDeckExplorerGroup_es=Integración con el Explorador:
ShellDeckExplorerLabel_fa=باز کردن در ShellDeck
ShellDeckExplorerTask_fa=افزودن «باز کردن در ShellDeck» به منوی زمینه کاوشگر
ShellDeckExplorerDrives_fa=نمایش برای درایوها نیز
ShellDeckExplorerGroup_fa=یکپارچه‌سازی با کاوشگر:
ShellDeckExplorerLabel_fr=Ouvrir dans ShellDeck
ShellDeckExplorerTask_fr=Ajouter « Ouvrir dans ShellDeck » au menu contextuel de l’Explorateur
ShellDeckExplorerDrives_fr=Afficher aussi pour les lecteurs
ShellDeckExplorerGroup_fr=Intégration à l’Explorateur :
ShellDeckExplorerLabel_hi=ShellDeck में खोलें
ShellDeckExplorerTask_hi=Explorer के संदर्भ मेनू में “ShellDeck में खोलें” जोड़ें
ShellDeckExplorerDrives_hi=ड्राइव के लिए भी दिखाएँ
ShellDeckExplorerGroup_hi=Explorer एकीकरण:
ShellDeckExplorerLabel_it=Apri in ShellDeck
ShellDeckExplorerTask_it=Aggiungi «Apri in ShellDeck» al menu contestuale di Esplora file
ShellDeckExplorerDrives_it=Mostra anche per le unità
ShellDeckExplorerGroup_it=Integrazione con Esplora file:
ShellDeckExplorerLabel_ja=ShellDeck で開く
ShellDeckExplorerTask_ja=「ShellDeck で開く」をエクスプローラーのコンテキストメニューに追加
ShellDeckExplorerDrives_ja=ドライブにも表示
ShellDeckExplorerGroup_ja=エクスプローラーとの統合:
ShellDeckExplorerLabel_ko=ShellDeck에서 열기
ShellDeckExplorerTask_ko=탐색기 상황에 맞는 메뉴에 ‘ShellDeck에서 열기’ 추가
ShellDeckExplorerDrives_ko=드라이브에도 표시
ShellDeckExplorerGroup_ko=탐색기 통합:
ShellDeckExplorerLabel_nl=Openen in ShellDeck
ShellDeckExplorerTask_nl=‘Openen in ShellDeck’ toevoegen aan het contextmenu van Verkenner
ShellDeckExplorerDrives_nl=Ook weergeven voor stations
ShellDeckExplorerGroup_nl=Integratie met Verkenner:
ShellDeckExplorerLabel_pl=Otwórz w ShellDeck
ShellDeckExplorerTask_pl=Dodaj „Otwórz w ShellDeck” do menu kontekstowego Eksploratora
ShellDeckExplorerDrives_pl=Pokaż również dla dysków
ShellDeckExplorerGroup_pl=Integracja z Eksploratorem:
ShellDeckExplorerLabel_ru=Открыть в ShellDeck
ShellDeckExplorerTask_ru=Добавить «Открыть в ShellDeck» в контекстное меню Проводника
ShellDeckExplorerDrives_ru=Показывать также для дисков
ShellDeckExplorerGroup_ru=Интеграция с Проводником:
ShellDeckExplorerLabel_sv=Öppna i ShellDeck
ShellDeckExplorerTask_sv=Lägg till ”Öppna i ShellDeck” i Utforskarens snabbmeny
ShellDeckExplorerDrives_sv=Visa även för enheter
ShellDeckExplorerGroup_sv=Integrering med Utforskaren:
ShellDeckExplorerLabel_th=เปิดใน ShellDeck
ShellDeckExplorerTask_th=เพิ่ม “เปิดใน ShellDeck” ในเมนูบริบทของ Explorer
ShellDeckExplorerDrives_th=แสดงสำหรับไดรฟ์ด้วย
ShellDeckExplorerGroup_th=การผสานกับ Explorer:
ShellDeckExplorerLabel_tr=ShellDeck ile aç
ShellDeckExplorerTask_tr=Dosya Gezgini bağlam menüsüne “ShellDeck ile aç” ekle
ShellDeckExplorerDrives_tr=Sürücüler için de göster
ShellDeckExplorerGroup_tr=Dosya Gezgini entegrasyonu:
ShellDeckExplorerLabel_uk=Відкрити в ShellDeck
ShellDeckExplorerTask_uk=Додати «Відкрити в ShellDeck» до контекстного меню Провідника
ShellDeckExplorerDrives_uk=Показувати також для дисків
ShellDeckExplorerGroup_uk=Інтеграція з Провідником:
ShellDeckExplorerLabel_vi=Mở trong ShellDeck
ShellDeckExplorerTask_vi=Thêm “Mở trong ShellDeck” vào menu ngữ cảnh của Explorer
ShellDeckExplorerDrives_vi=Hiển thị cả cho ổ đĩa
ShellDeckExplorerGroup_vi=Tích hợp Explorer:
ShellDeckExplorerLabel_zh=在 ShellDeck 中打开
ShellDeckExplorerTask_zh=将“在 ShellDeck 中打开”添加到资源管理器上下文菜单
ShellDeckExplorerDrives_zh=也为驱动器显示
ShellDeckExplorerGroup_zh=资源管理器集成：

[Code]
// No registry or file access here. Only resolve ShellDeck-owned text.
function ShellDeckInstallerText(Param: String): String;
var
  Lang: String;
begin
  Lang := Lowercase(ActiveLanguage);
  if (Lang = 'de') or (Lang = 'german') then Lang := 'de'
  else if (Lang = 'en') or (Lang = 'english') or (Lang = 'default') then Lang := 'en'
  else if (Lang = 'ar') or (Lang = 'arabic') then Lang := 'ar'
  else if (Lang = 'br') or (Lang = 'brazilianportuguese') or (Lang = 'brazilian_portuguese') or (Lang = 'pt_br') or (Lang = 'pt-br') then Lang := 'br'
  else if (Lang = 'cs') or (Lang = 'czech') then Lang := 'cs'
  else if (Lang = 'el') or (Lang = 'greek') then Lang := 'el'
  else if (Lang = 'es') or (Lang = 'spanish') then Lang := 'es'
  else if (Lang = 'fa') or (Lang = 'persian') or (Lang = 'farsi') then Lang := 'fa'
  else if (Lang = 'fr') or (Lang = 'french') then Lang := 'fr'
  else if (Lang = 'hi') or (Lang = 'hindi') then Lang := 'hi'
  else if (Lang = 'it') or (Lang = 'italian') then Lang := 'it'
  else if (Lang = 'ja') or (Lang = 'japanese') then Lang := 'ja'
  else if (Lang = 'ko') or (Lang = 'korean') then Lang := 'ko'
  else if (Lang = 'nl') or (Lang = 'dutch') then Lang := 'nl'
  else if (Lang = 'pl') or (Lang = 'polish') then Lang := 'pl'
  else if (Lang = 'ru') or (Lang = 'russian') then Lang := 'ru'
  else if (Lang = 'sv') or (Lang = 'swedish') then Lang := 'sv'
  else if (Lang = 'th') or (Lang = 'thai') then Lang := 'th'
  else if (Lang = 'tr') or (Lang = 'turkish') then Lang := 'tr'
  else if (Lang = 'uk') or (Lang = 'ukrainian') then Lang := 'uk'
  else if (Lang = 'vi') or (Lang = 'vietnamese') then Lang := 'vi'
  else if (Lang = 'zh') or (Lang = 'chinesesimplified') or (Lang = 'chinese_simplified') or (Lang = 'simplifiedchinese') or (Lang = 'simplified_chinese') or (Lang = 'zh_cn') or (Lang = 'zh-cn') then Lang := 'zh'
  else Lang := 'de';
  Result := CustomMessage('ShellDeckExplorer' + Param + '_' + Lang);
end;
