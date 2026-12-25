"""Offscreen editor widget and interaction tests (Qt is a runtime dependency)."""
from types import SimpleNamespace
from unittest.mock import Mock
import pytest


@pytest.fixture
def editors():
    pytest.importorskip('PySide6')
    from PySide6.QtGui import QFont
    from PySide6.QtWidgets import QWidget, QVBoxLayout, QPlainTextEdit
    from shelldeck_command_editor import CommandEditorPanel
    from shelldeck_test_qt import get_test_application, dispose_widget
    app = get_test_application()
    hosts = []
    panels = []
    try:
        for i in range(2):
            host = QWidget()
            hosts.append(host)
            host.window = SimpleNamespace(terminal_font=QFont('DejaVu Sans Mono', 11),
                                          ui_language='de', active_pre_command_text=lambda: 'export TEST_PREFIX=yes')
            host.input_line = QPlainTextEdit(host)
            layout = QVBoxLayout(host)
            layout.addWidget(host.input_line)
            panel = CommandEditorPanel(host)
            layout.addWidget(panel)
            panels.append(panel)
            host.show()
        app.processEvents()
        yield panels
    finally:
        for host in hosts:
            dispose_widget(host)


def test_enter_undo_redo_and_tab_isolation(editors):
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    first, second = editors
    first.dispatch.start = Mock()
    first.editor.setFocus()
    QTest.keyClicks(first.editor, 'echo one')
    QTest.keyClick(first.editor, Qt.Key.Key_Return)
    QTest.keyClicks(first.editor, '  echo two')
    assert first.text() == 'echo one\n  echo two'
    first.dispatch.start.assert_not_called()
    first.undo_button.click()
    assert first.text() != 'echo one\n  echo two'
    first.redo_button.click()
    assert first.text() == 'echo one\n  echo two'
    assert not second.text()
    first.close_button.click()
    assert first.isHidden()
    first.show()
    assert first.text() == 'echo one\n  echo two'


def test_stage_vs_explicit_run_and_prefix(editors, monkeypatch):
    import shelldeck_command_editor as module
    first, second = editors
    text = 'echo 日本語\n  echo سلام\n\n'
    first.editor.setPlainText(text)
    first.dispatch.start = Mock(return_value='editor.staged')
    first.prefix.setChecked(True)
    first.stage_button.click()
    first.dispatch.start.assert_called_once_with(text, run=False, prefix='')
    first.dispatch.start.reset_mock()
    ask = Mock(return_value=False)
    monkeypatch.setattr(module, 'localized_question', ask)
    first.run_button.click()
    first.dispatch.start.assert_not_called()
    ask.return_value = True
    first.run_button.click()
    first.dispatch.start.assert_called_once_with(text, run=True, prefix='export TEST_PREFIX=yes')
    assert 'export TEST_PREFIX=yes' in ask.call_args.args[2]
    assert first.text() == text and not second.text()


def test_file_roundtrip_and_unsaved_guard(editors, monkeypatch, tmp_path):
    from PySide6.QtWidgets import QFileDialog, QApplication
    import shelldeck_command_editor as module
    first, second = editors
    path = tmp_path / 'draft.txt'
    text = 'echo ÄÖÜ\n  printf "x\u00a0y"\n\n'
    first.editor.setPlainText(text)
    assert first.text() == text
    assert first.dirty()
    monkeypatch.setattr(module, 'localized_question', lambda *args: False)
    assert not first.confirm_discard()
    monkeypatch.setattr(QFileDialog, 'getSaveFileName', lambda *args: (str(path), ''))
    first.save_button.click()
    assert path.read_bytes() == text.encode('utf-8')
    assert first.confirm_discard() and not first.dirty()
    first.copy_button.click()
    assert QApplication.clipboard().text() == text
    monkeypatch.setattr(QFileDialog, 'getOpenFileName', lambda *args: (str(path), ''))
    second.load_button.click()
    assert second.text() == text and not second.dirty()
    first.editor.insertPlainText('x')
    assert second.text() == text


def test_live_language_keeps_draft(editors):
    from shelldeck_i18n import LANGUAGES, translate
    first, _ = editors
    first.editor.setPlainText('echo 日本語')
    first.set_status('editor.busy')
    for language in LANGUAGES:
        first.tab.window.ui_language = language
        first.refresh_language()
        assert first.stage_button.text() == translate('editor.stage', language)
        assert first.status.text() == translate('editor.busy', language)
        assert first.text() == 'echo 日本語'


def test_all_editor_labels_and_help_present():
    from shelldeck_i18n import LANGUAGES, CATALOGS
    from shelldeck_i18n_editor import EDITOR_KEYS, EDITOR_ROWS
    from shelldeck_help_translations_settings import SETTINGS_CHAPTERS
    assert set(EDITOR_ROWS) == set(LANGUAGES)
    _, entries = SETTINGS_CHAPTERS['ansicht-menu']
    for language in LANGUAGES:
        assert all(CATALOGS[language][key].strip() for key in EDITOR_KEYS)
        assert EDITOR_ROWS[language][1] in CATALOGS[language]['help.language_body']
        if language != 'de':
            assert EDITOR_ROWS[language][1] in entries[language][1]


MENU_KEYS = ('editor.undo', 'editor.redo', 'classic.cut', 'classic.copy',
             'classic.paste', 'editor.delete_selection', 'classic.select_all')


def test_context_menu_catalog_all_languages():
    from shelldeck_i18n import LANGUAGES, CATALOGS, translate
    from shelldeck_help_locale import localized_topics
    from shelldeck_help_center import topics_from_plain_help
    from shelldeck_i18n_editor import EDITOR_ROWS
    from test_shelldeck_help_center_295 import _help_text
    for language in LANGUAGES:
        assert all(key in CATALOGS[language] and translate(key, language).strip()
                   for key in MENU_KEYS)
        topics, fallback = localized_topics(topics_from_plain_help(_help_text()), language)
        assert 'ansicht-menu' not in fallback
        chapter = next(topic for topic in topics if topic.key == 'ansicht-menu')
        assert EDITOR_ROWS[language][1] in chapter.body
    assert translate('editor.delete_selection', 'de') == 'Auswahl löschen'
    assert translate('editor.delete_selection', 'en') == 'Delete selection'


def test_context_menu_live_language_direction_and_shortcuts(editors):
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QKeySequence
    from shelldeck_i18n import LANGUAGES, translate, text_direction
    first, second = editors
    first.editor.setPlainText('echo 日本語 سلام')
    first.editor.selectAll()
    second.editor.setPlainText('other draft')
    old_selection = first.editor.textCursor().selectedText()
    keys = QKeySequence.StandardKey
    shortcuts = (keys.Undo, keys.Redo, keys.Cut, keys.Copy, keys.Paste,
                 keys.Delete, keys.SelectAll)
    for language in LANGUAGES:
        first.tab.window.ui_language = language
        first.refresh_language()
        menu = first.create_editor_context_menu()
        try:
            actions = [action for action in menu.actions() if not action.isSeparator()]
            assert [action.text() for action in actions] == [translate(key, language) for key in MENU_KEYS]
            assert sum(action.isSeparator() for action in menu.actions()) == 2
            assert [action.shortcuts() for action in actions] == [QKeySequence.keyBindings(key) for key in shortcuts]
            expected = Qt.LayoutDirection.RightToLeft if text_direction(language) == 'rtl' else Qt.LayoutDirection.LeftToRight
            assert menu.layoutDirection() == expected
            assert first.editor.layoutDirection() == Qt.LayoutDirection.LeftToRight
            assert first.editor.textCursor().selectedText() == old_selection
            assert second.text() == 'other draft'
        finally:
            menu.deleteLater()


def test_context_menu_actions_only_edit_draft(editors):
    from PySide6.QtGui import QTextCursor
    from PySide6.QtWidgets import QApplication
    first, second = editors
    first.dispatch.start = Mock()
    original = 'echo ÄÖÜ'
    first.editor.setPlainText(original)
    second.editor.setPlainText('other')
    clipboard = QApplication.clipboard()
    old_clipboard = clipboard.text()
    try:
        clipboard.setText('日本語')
        def actions():
            menu = first.create_editor_context_menu()
            return menu, dict(zip(MENU_KEYS, (a for a in menu.actions() if not a.isSeparator())))
        cursor = first.editor.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        first.editor.setTextCursor(cursor)
        menu, items = actions()
        try:
            assert not items['classic.copy'].isEnabled()
            assert not items['classic.cut'].isEnabled()
            assert not items['editor.delete_selection'].isEnabled()
            assert items['classic.paste'].isEnabled()
            items['classic.select_all'].trigger()
        finally:
            menu.deleteLater()
        menu, items = actions()
        try:
            assert items['classic.copy'].isEnabled()
            items['classic.copy'].trigger()
            assert clipboard.text() == original
            items['editor.delete_selection'].trigger()
            assert first.text() == ''
        finally:
            menu.deleteLater()
        menu, items = actions()
        try:
            assert items['editor.undo'].isEnabled()
            items['editor.undo'].trigger()
            assert first.text() == original
        finally:
            menu.deleteLater()
        menu, items = actions()
        try:
            assert items['editor.redo'].isEnabled()
            items['editor.redo'].trigger()
            assert first.text() == ''
        finally:
            menu.deleteLater()
        clipboard.setText('日本語')
        menu, items = actions()
        try:
            items['classic.paste'].trigger()
            assert first.text() == '日本語'
        finally:
            menu.deleteLater()
        first.editor.selectAll()
        menu, items = actions()
        try:
            items['classic.cut'].trigger()
            assert first.text() == '' and clipboard.text() == '日本語'
        finally:
            menu.deleteLater()
        first.editor.setPlainText(original)
        first.editor.selectAll()
        first.editor.setReadOnly(True)
        menu, items = actions()
        try:
            assert items['classic.copy'].isEnabled()
            assert all(not items[key].isEnabled() for key in ('classic.cut', 'classic.paste', 'editor.delete_selection', 'editor.undo', 'editor.redo'))
        finally:
            menu.deleteLater()
        first.dispatch.start.assert_not_called()
        assert second.text() == 'other'
    finally:
        clipboard.setText(old_clipboard)


def test_editor_context_menu_request_uses_viewport_and_current_language(editors, monkeypatch):
    from PySide6.QtCore import QPoint, Qt
    from shelldeck_rtl import RightAlignedMenu
    from shelldeck_i18n import translate
    first, _ = editors
    seen = []
    def intercept(menu, position):
        seen.append((position, [a.text() for a in menu.actions() if not a.isSeparator()]))
    monkeypatch.setattr(RightAlignedMenu, 'exec', intercept)
    assert first.editor.contextMenuPolicy() == Qt.ContextMenuPolicy.CustomContextMenu
    position = QPoint(12, 14)
    for language in ('de', 'fa', 'ja'):
        first.tab.window.ui_language = language
        first.editor.customContextMenuRequested.emit(position)
        assert seen[-1] == (first.editor.viewport().mapToGlobal(position),
                            [translate(key, language) for key in MENU_KEYS])


def test_autosave_checkbox_debounce_and_tab_isolation(editors, monkeypatch, tmp_path):
    from PySide6.QtWidgets import QFileDialog
    from PySide6.QtTest import QTest
    from shelldeck_i18n import LANGUAGES, translate
    first, second = editors
    path = tmp_path / 'draft.txt'
    monkeypatch.setattr(QFileDialog, 'getSaveFileName', lambda *args: (str(path), ''))
    assert not first.autosave_checkbox.isChecked()
    assert not second.autosave_checkbox.isChecked()
    tools = first.layout().itemAt(1).layout()
    assert tools.indexOf(first.autosave_checkbox) == tools.indexOf(first.save_button) + 1
    first.editor.setPlainText('echo one')
    assert not path.exists()
    first.autosave_checkbox.click()
    assert path.read_text() == 'echo one'
    first.editor.setPlainText('echo 日本語\n  echo سلام\n\n')
    second.editor.setPlainText('other tab')
    assert first._autosave_timer.isActive()
    assert not second._autosave_timer.isActive()
    # Exercise the actual Qt timer (shortened in the test only).
    first._autosave_timer.setInterval(20)
    QTest.qWait(120)
    assert path.read_text() == first.text()
    assert not first.dirty()
    for language in LANGUAGES:
        first.tab.window.ui_language = language
        first.refresh_language()
        assert first.autosave_checkbox.text() == translate('editor.autosave', language)
        assert first.autosave_checkbox.isChecked()
    first.autosave_checkbox.click()
    first.editor.setPlainText('not saved')
    assert not first._autosave_timer.isActive()
    assert path.read_text() != first.text()
    assert first.dirty()


def test_autosave_cancel_and_conflict_preserve_draft(editors, monkeypatch, tmp_path):
    from PySide6.QtWidgets import QFileDialog
    import shelldeck_command_editor as module
    first, _ = editors
    first.editor.setPlainText('draft')
    monkeypatch.setattr(QFileDialog, 'getSaveFileName', lambda *args: ('', ''))
    first.autosave_checkbox.click()
    assert not first.autosave_checkbox.isChecked()
    assert first.dirty()
    path = tmp_path / 'draft.txt'
    monkeypatch.setattr(QFileDialog, 'getSaveFileName', lambda *args: (str(path), ''))
    first.autosave_checkbox.click()
    first.editor.setPlainText('new draft')
    path.write_text('external')
    first.flush_autosave()
    assert path.read_text() == 'external'
    assert first.text() == 'new draft' and first.dirty()
    assert not first.autosave_checkbox.isChecked()
    assert first._status_key == 'editor.autosave_conflict'
    monkeypatch.setattr(module, 'localized_question', lambda *args: False)
    assert not first.confirm_discard()


def test_autosave_flush_on_close_and_discard_does_not_erase_file(editors, monkeypatch, tmp_path):
    from PySide6.QtWidgets import QFileDialog
    import shelldeck_command_editor as module
    first, _ = editors
    path = tmp_path / 'draft.txt'
    monkeypatch.setattr(QFileDialog, 'getSaveFileName', lambda *args: (str(path), ''))
    first.editor.setPlainText('one')
    first.autosave_checkbox.click()
    first.editor.setPlainText('two')
    assert first.confirm_discard()
    assert path.read_text() == 'two'
    monkeypatch.setattr(module, 'localized_question', lambda *args: True)
    first.discard()
    assert not first.autosave_checkbox.isChecked()
    assert not first.text()
    assert path.read_text() == 'two'


def test_autosave_load_disables_previous_target(editors, monkeypatch, tmp_path):
    from PySide6.QtWidgets import QFileDialog
    first, _ = editors
    path = tmp_path / 'draft.txt'
    other = tmp_path / 'other.txt'
    other.write_text('another draft')
    monkeypatch.setattr(QFileDialog, 'getSaveFileName', lambda *args: (str(path), ''))
    first.editor.setPlainText('one')
    first.autosave_checkbox.click()
    monkeypatch.setattr(QFileDialog, 'getOpenFileName', lambda *args: (str(other), ''))
    first.load_file()
    assert not first.autosave_checkbox.isChecked()
    assert first.text() == 'another draft'
    first.editor.setPlainText('changed')
    assert not first._autosave_timer.isActive()
    assert path.read_text() == 'one' and other.read_text() == 'another draft'
