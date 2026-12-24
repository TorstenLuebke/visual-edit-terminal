"""Main menu help text, live bindings and tab context actions in every language."""
import ast
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_i18n import LANGUAGES, translate, update_labels
from shelldeck_i18n_tooltips import TOOLTIP_KEYS, TOOLTIP_ROWS
from test_shelldeck_i18n_21628 import MAIN, _method
from test_shelldeck_i18n_menus_21629 import Menu, Action
from test_shelldeck_i18n_view_21630 import expected

TIP_KEYS = TOOLTIP_KEYS[:18]
CALLBACKS = ('new_tab', 'duplicate_current_tab', 'rename_current_tab',
             'update_current_tab_directory', 'move_current_tab_to_pane',
             'move_current_tab_to_other_view', 'reattach_current_tab',
             'detach_current_tab', 'close_current_tab')
PANES = ['left', 'right']


def make_host(code, detached=False):
    widget = SimpleNamespace(tabBar=lambda: SimpleNamespace(mapToGlobal=lambda pos: pos))
    host = SimpleNamespace(ui_language=code, tab_widget=widget,
                           view_mode_pane_order=lambda: PANES,
                           is_detached_tab_widget=lambda tab: detached)
    for name in CALLBACKS:
        setattr(host, name, Mock())
    return host


def test_catalog_preserves_detail_and_help():
    assert len(set(TOOLTIP_KEYS)) == len(TOOLTIP_KEYS) == 20
    assert set(TOOLTIP_ROWS) == set(LANGUAGES)
    for code, row in TOOLTIP_ROWS.items():
        assert len(row) == len(TOOLTIP_KEYS)
        assert all(text.strip() for text in row)
        for key, text, german in zip(TOOLTIP_KEYS[:-1], row[:-1], TOOLTIP_ROWS['de']):
            assert translate(key, code) == text
            if code != 'de':
                assert text != german
            for token in ('Ctrl+Shift+E', 'VT/ANSI', 'pyte', 'PTY', 'Linux', 'Windows'):
                if token in german:
                    assert token in text, (code, key, token)
        assert row[-1] in translate('help.language_body', code)
    assert translate('context.tab_folder', 'zh') == '更新标签页文件夹'
    assert translate('tip.vt_scrollback', 'en').endswith('are preserved when changed.')


def test_all_eighteen_detailed_tooltips_are_bound_to_actual_actions():
    tree = ast.parse(MAIN.read_text(encoding='utf-8'))
    targets = next(n.value for n in ast.walk(tree) if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Attribute) and t.attr == '_language_targets' for t in n.targets))
    mapping = {row.elts[0].value: ast.unparse(row.elts[1]) for row in targets.elts}
    expected_targets = ('self.pre_command_bar_action self.command_task_panel_action '
                        'self.command_task_expand_action self.pure_terminal_view_action '
                        'self.real_terminal_view_action self.view_single_action self.split_view_action '
                        'self.view_vertical_action self.view_quad_action self.move_to_other_view_action '
                        'self.detach_current_tab_action self.reattach_current_tab_action scrollback_action '
                        'vt_scrollback_action pre_command_action personal_defaults_action '
                        'system_integration_action vt_diagnostics_help_action').split()
    assert [mapping[key] for key in TIP_KEYS] == [name + '.setToolTip' for name in expected_targets]


@pytest.mark.parametrize('code', LANGUAGES)
def test_tab_context_menu_routes_all_actions_and_uses_current_language(code):
    built = []
    class ContextMenu(Menu):
        def __init__(self, parent):
            super().__init__()
            built.append(self)
        def exec(self, pos):
            assert pos == 123
    show = _method('show_tab_context_menu', dict(QMenu=ContextMenu, QAction=Action, translate=translate))
    for detached in (False, True):
        host = make_host(code, detached)
        show(host, 123)
        menu = built[-1]
        items = menu.items
        keys = ['file.new', 'file.duplicate', 'file.rename', 'context.tab_folder',
                'view.next', 'view.reattach' if detached else 'view.detach', 'file.close']
        actions = [item for item in items if isinstance(item, Action) and item.text]
        assert [item.text for item in actions] == [translate(k, code) for k in keys]
        names = list(CALLBACKS[:4]) + [CALLBACKS[5], CALLBACKS[6 if detached else 7], CALLBACKS[8]]
        for action, name in zip(actions, names):
            action.callback()
            getattr(host, name).assert_called_once_with()
        submenu = items[4]
        assert submenu.title == translate('view.move', code)
        assert [item.text for item in submenu.items] == expected(code, PANES)
        for action, pane in zip([i for i in submenu.items if i.text], PANES + ['right', 'bottom', 'top_right', 'bottom_left', 'bottom_right']):
            action.callback(False)
            host.move_current_tab_to_pane.assert_called_with(pane)
        assert menu.disposed
        assert host.active_tab_widget is host.tab_widget


def test_real_qt_tooltips_and_context_menu_cleanup():
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QMenu, QWidget
    from PySide6.QtGui import QAction
    from shiboken6 import isValid
    from shelldeck_test_qt import (get_test_application, dispose_widget,
                                  collect_test_objects, flush_deferred_deletes)
    get_test_application()
    root = QWidget()
    try:
        actions = [QAction(root) for _ in TIP_KEYS]
        bindings = tuple((key, action.setToolTip) for key, action in zip(TIP_KEYS, actions))
        built = []
        class ContextMenu(QMenu):
            def exec(self, pos):
                built.append(self)
                assert self.actions()[3].text() == translate('context.tab_folder', host.ui_language)
                self.actions()[3].trigger()
                self.actions()[4].menu().actions()[-1].trigger()
        show = _method('show_tab_context_menu', dict(QMenu=lambda _: ContextMenu(root), QAction=QAction, translate=translate))
        for code in LANGUAGES:
            update_labels(bindings, code)
            assert [a.toolTip() for a in actions] == [translate(key, code) for key in TIP_KEYS]
            host = make_host(code)
            show(host, 0)
            host.update_current_tab_directory.assert_called_once()
            host.move_current_tab_to_pane.assert_called_once_with('bottom_right')
            flush_deferred_deletes()
            assert not isValid(built[-1])
        assert not root.findChildren(QMenu)
    finally:
        dispose_widget(root)
        collect_test_objects()
