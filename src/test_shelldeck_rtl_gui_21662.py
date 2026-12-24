"""Real Qt tests; require PySide6 (and pyte for the VT test)."""
from types import SimpleNamespace
import pytest
from shelldeck_test_qt import get_test_application, dispose_widget


@pytest.fixture
def app():
    return get_test_application()


def test_owned_popups_and_technical_text_preserve_host(app):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QWidget, QDialog, QMenu, QPlainTextEdit, QLineEdit
    from shelldeck_rtl import WindowDirectionScope, keep_technical_ltr
    host = QWidget()
    root = QWidget(host)
    foreign = QDialog(host)
    popup = QDialog(root)
    menu = QMenu(root)
    editor = QPlainTextEdit(root)
    path = QLineEdit(popup)
    keep_technical_ltr(editor)
    keep_technical_ltr(path)
    original = 'printf "%s" "العربية فارسی"\ncd /tmp/123'
    editor.setPlainText(original)
    path.setText('/tmp/فارسی/123')
    cursor = editor.textCursor()
    cursor.setPosition(7)
    editor.setTextCursor(cursor)
    initial_app = app.layoutDirection()
    initial_host = host.layoutDirection()
    initial_foreign = foreign.layoutDirection()
    try:
        scope = WindowDirectionScope(root, 'de')
        popup.show()
        foreign.show()
        for code, expected in [('ar', Qt.LayoutDirection.RightToLeft), ('fa', Qt.LayoutDirection.RightToLeft), ('en', Qt.LayoutDirection.LeftToRight)]:
            scope.set_language(code)
            menu.show()
            app.processEvents()
            assert root.layoutDirection() == popup.layoutDirection() == menu.layoutDirection() == expected
            assert host.layoutDirection() == initial_host
            assert foreign.layoutDirection() == initial_foreign
            assert app.layoutDirection() == initial_app
            assert editor.layoutDirection() == path.layoutDirection() == Qt.LayoutDirection.LeftToRight
            assert editor.toPlainText() == original and editor.textCursor().position() == 7
            assert path.text() == '/tmp/فارسی/123'
            menu.hide()
    finally:
        dispose_widget(host)


@pytest.mark.parametrize('code', ('ar', 'fa'))
def test_help_direction_navigation_and_program_commands(app, code):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QWidget
    from shelldeck_help_dialog import ShellDeckHelpDialog
    from shelldeck_program_help_dialog import ProgramHelpDialog
    from shelldeck_program_assist import GUIDES
    root = QWidget()
    root.window = SimpleNamespace(ui_language=code)
    manual = ShellDeckHelpDialog('ShellDeck\n\nÜbersicht\n- Original', root)
    program = ProgramHelpDialog(GUIDES['tmux'], root)
    try:
        manual.set_ui_language(code)
        manual.navigate('shelldeck-language-settings')
        manual.search_edit.setText('ShellDeck')
        assert manual.layoutDirection() == program.layoutDirection() == Qt.LayoutDirection.RightToLeft
        assert '→' in manual.back_button.text() and '←' in manual.next_button.text()
        entry = program._sections[0].entries[-1]
        program.search_edit.setText(entry.keys)
        assert entry.keys in program.details.toPlainText()
        assert entry.description in program.details.toPlainText()
        manual.set_ui_language('en')
        assert manual.layoutDirection() == Qt.LayoutDirection.LeftToRight
        assert manual.search_edit.text() == 'ShellDeck'
        assert manual._history[manual._history_position] == 'shelldeck-language-settings'
    finally:
        dispose_widget(root)


def test_vt_grid_keeps_cell_coordinates_and_bytes(app):
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtWidgets import QWidget
    from shelldeck_rtl import WindowDirectionScope
    from shelldeck_terminal_grid import TerminalGridView
    host = QWidget()
    try:
        scope = WindowDirectionScope(host, 'de')
        grid = TerminalGridView(host, rows=6, cols=30, startup_capture_eligible=False)
        assert grid.is_usable(), 'pyte is required for VT validation'
        grid.resize(400, 180)
        grid.feed(b'abc 123')
        before = grid.transcript_text()
        cell = grid._cell_at(QPoint(18, 8))
        for code in ('ar', 'fa', 'de'):
            scope.set_language(code)
            assert grid.layoutDirection() == Qt.LayoutDirection.LeftToRight
            assert grid.transcript_text() == before
            assert grid._cell_at(QPoint(18, 8)) == cell
    finally:
        dispose_widget(host)
