"""View and AI menu translations, routing and lifetime checks."""
from types import SimpleNamespace
from unittest.mock import Mock
from string import Formatter
import ast

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate, update_labels
from shelldeck_i18n_view import VIEW_KEYS, VIEW_ROWS
from test_shelldeck_i18n_21628 import _method, MAIN
from test_shelldeck_i18n_menus_21629 import Menu, Action


MODES = {
    'single': ['main'], 'horizontal': ['left', 'right'],
    'vertical': ['top', 'bottom'], 'quad': ['top_left', 'top_right', 'bottom_left', 'bottom_right'],
}
EXTRA = [('horizontal_target', 'right'), ('vertical_target', 'bottom'),
         ('grid_target', 'top_right'), ('grid_target', 'bottom_left'), ('grid_target', 'bottom_right')]


def expected(code, panes):
    return [translate('view.' + pane, code) for pane in panes] + [''] + [
        translate('view.' + pattern, code).format(position=translate('view.' + pane, code))
        for pattern, pane in EXTRA]


def test_catalogs():
    assert len(VIEW_KEYS) == len(set(VIEW_KEYS)) == 41
    assert set(VIEW_ROWS) == set(LANGUAGES)
    for code, row in VIEW_ROWS.items():
        assert len(row) == len(VIEW_KEYS)
        for key, text, base in zip(VIEW_KEYS, row, VIEW_ROWS['de']):
            assert text.strip() and CATALOGS[code][key] == text
            assert [v[1] for v in Formatter().parse(text) if v[1] is not None] == [
                v[1] for v in Formatter().parse(base) if v[1] is not None]
    assert translate('ai.new', 'en') == 'New Ollama chat'
    assert translate('view.quad', 'zh') == '四窗格网格'
    assert translate('view.left', 'fa') == 'چپ'


@pytest.mark.parametrize('code', LANGUAGES)
def test_move_menu_all_modes_and_targets(code):
    fake = SimpleNamespace(ui_language=code, move_view_menu=Menu(),
                           move_current_tab_to_pane=Mock())
    rebuild = _method('rebuild_move_view_menu', dict(QAction=Action, translate=translate))
    order = _method('view_mode_pane_order', {})
    fake.view_mode_pane_order = lambda: order(fake)
    for mode, panes in MODES.items():
        fake.view_layout_mode = mode
        rebuild(fake)
        actions = fake.move_view_menu.items
        assert [a.text for a in actions] == expected(code, panes)
        for action, pane in zip([a for a in actions if a.text], panes + [p for _, p in EXTRA]):
            action.callback(False)
            fake.move_current_tab_to_pane.assert_called_with(pane)
    fake.move_view_menu = None
    rebuild(fake)


def test_static_menu_bindings_cover_view_and_ai():
    tree = ast.parse(MAIN.read_text(encoding='utf-8'))
    targets = next(n.value for n in ast.walk(tree) if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Attribute) and t.attr == '_language_targets' for t in n.targets))
    mapping = {row.elts[0].value: ast.unparse(row.elts[1]) for row in targets.elts}
    for key in VIEW_KEYS[:31]:
        assert key in mapping
    assert mapping['view.quick'] == 'self.quick_commands_menu.setTitle'
    assert mapping['view.position'] == 'self.quick_commands_position_menu.setTitle'
    assert mapping['view.move'] == 'self.move_view_menu.setTitle'
    assert mapping['ai.stop'] == 'stop_ollama_action.setText'


def test_real_qt_move_menu_live_switch():
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QMenu, QWidget
    from PySide6.QtGui import QAction
    from shelldeck_test_qt import (get_test_application, dispose_widget,
                                  collect_test_objects, flush_deferred_deletes)
    get_test_application()
    root = QWidget()
    try:
        menu = QMenu(root)
        fake = SimpleNamespace(ui_language='de', move_view_menu=menu,
                               view_mode_pane_order=lambda: MODES['quad'], move_current_tab_to_pane=Mock())
        rebuild = _method('rebuild_move_view_menu', dict(QAction=QAction, translate=translate))
        action = QAction(root)
        for code in LANGUAGES:
            fake.ui_language = code
            update_labels((('view.move', menu.setTitle), ('ai.new', action.setText)), code)
            rebuild(fake)
            assert menu.title() == translate('view.move', code)
            assert action.text() == translate('ai.new', code)
            assert [a.text() for a in menu.actions()] == expected(code, MODES['quad'])
            menu.actions()[-1].trigger()
            fake.move_current_tab_to_pane.assert_called_with('bottom_right')
            flush_deferred_deletes()
            assert len(menu.findChildren(QAction)) <= len(menu.actions()) + 1
    finally:
        dispose_widget(root)
        fake = None
        collect_test_objects()
