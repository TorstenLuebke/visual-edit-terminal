"""Actual Qt integration checks; requires the application's PySide6 dependency."""
import pytest

pytest.importorskip('PySide6')
from PySide6.QtWidgets import QMenu
from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
from PySide6.QtGui import QAction
from shelldeck_help_dialog import ShellDeckHelpDialog
from shelldeck_i18n import LANGUAGES, translate, update_labels


@pytest.fixture(scope='module')
def app():
    return get_test_application()


def test_qt_menu_labels_all_languages(app):
    menu = QMenu()
    try:
        action = QAction(menu)
        menu.addAction(action)
        for code in LANGUAGES:
            update_labels((('menu.file', menu.setTitle), ('file.new', action.setText)), code)
            assert menu.title() == translate('menu.file', code)
            assert action.text() == translate('file.new', code)
    finally:
        dispose_widget(menu)
        collect_test_objects()


def test_real_help_preserves_original_content_navigation_and_query(app):
    manual = ShellDeckHelpDialog('ShellDeck 2.16\n\nÜbersicht\n- original content')
    try:
        base = manual._topics
        manual.set_ui_language('en')
        assert manual._topics[1:] == base
        key = 'shelldeck-language-settings'
        manual.navigate(key)
        manual.search_edit.setText('language')
        for code in LANGUAGES:
            manual.set_ui_language(code)
            assert manual.search_edit.text() == 'language'
            assert manual._history[manual._history_position] == key
            assert manual._topics[1:] == base
            assert manual._by_key[key].body == translate('help.language_body', code)
        manual.search_edit.clear()
        assert translate('help.language_title', 'zh') in manual.page.toPlainText()
        manual.go_back()
        assert 'original content' in manual._base_topics[0].body
    finally:
        dispose_widget(manual)
        collect_test_objects()


def test_qt_lifetime_cleanup(app):
    from PySide6.QtWidgets import QWidget
    from shiboken6 import isValid

    assert get_test_application() is app
    root = QWidget()
    child = QMenu(root)
    action = QAction(child)
    child.addAction(action)
    try:
        assert isValid(root) and isValid(child) and isValid(action)
    finally:
        dispose_widget(root)
        collect_test_objects()
    assert not isValid(root) and not isValid(child) and not isValid(action)
    assert get_test_application() is app
