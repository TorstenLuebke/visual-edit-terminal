"""Exercise all three localized context menus without starting any shell."""
import ast
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate, text_direction
from shelldeck_i18n_context import CONTEXT_KEYS, CONTEXT_ROWS
from test_shelldeck_i18n_terminal_21632 import _terminal_method

COMMAND = 'cd "/tmp/Neuer Tab 你好"; printf "%s" "$HOME"'
TASK = dict(original_command=COMMAND, sent_command='clear; ' + COMMAND,
            stdout='Ausgabe 你好', stderr='Fehler', working_directory='/tmp/Neuer Tab')


class Action:
    def __init__(self, text, parent):
        self.text, self.parent, self.enabled, self.tooltip = text, parent, True, None
        self.callback = None
        self.triggered = SimpleNamespace(connect=self.connect)

    def connect(self, callback):
        self.callback = callback

    def setEnabled(self, enabled):
        self.enabled = enabled

    def setToolTip(self, text):
        self.tooltip = text

    def setShortcut(self, text):
        self.shortcut = text

    def setCheckable(self, value):
        self.checkable = value

    def setChecked(self, value):
        self.checked = value

    def trigger(self):
        if self.enabled and self.callback:
            self.callback()


class Menu:
    def __init__(self, parent):
        self.parent, self.actions, self.submenus, self.deleted = parent, [], [], False
        parent.last_menu = self

    def addAction(self, action, callback=None):
        if isinstance(action, str):
            action = Action(action, self)
        if callback is not None:
            action.triggered.connect(callback)
        assert action.parent is self
        self.actions.append(action)
        return action

    def addMenu(self, text):
        child = Menu(self)
        self.submenus.append((text, child))
        return child

    def addSeparator(self):
        pass

    def setToolTipsVisible(self, enabled):
        self.tips = enabled

    def exec(self, pos):
        self.pos = pos

    def deleteLater(self):
        self.deleted = True


def callbacks(host, names):
    for name in names.split():
        setattr(host, name, Mock())


def host_for(code, host=None):
    host = host if host is not None else SimpleNamespace()
    host.window = SimpleNamespace(ui_language=code)
    callbacks(host.window, 'save_current_output save_current_ollama_chat_markdown stop_current_ollama_response new_tab duplicate_current_tab rename_current_tab show_command_palette update_current_tab_directory close_current_tab attach_file_to_current_prompt')
    callbacks(host, 'open_command_editor paste_into_inline_input cut_inline_selection copy_all_output copy_output_plain_text copy_all_output_plain_text clear_terminal_output copy_last_ollama_code_block show_output_search_dialog find_output_text paste_and_execute_command exit_client_mode restart_lost_batch_shell send_return_key send_control_character toggle_pure_terminal_mode rerun_command_task load_command_task_into_input undo_command_task delete_command_task clear_command_tasks command_task_details_text all_command_tasks_text set_command_task_panel_expanded load_selected delete_entries delete_filtered')
    for attr in ('output_area', 'input_line'):
        widget = SimpleNamespace(mapToGlobal=lambda pos: pos, textCursor=lambda: SimpleNamespace(hasSelection=lambda: True))
        callbacks(widget, 'copy paste cut selectAll')
        setattr(host, attr, widget)
    host.inline_mode_active = lambda: True
    host.inline_selection_in_input_region = lambda: False
    host.client_mode_active = True
    host.client_mode_kind = 'ollama_api'
    host.ollama_worker = SimpleNamespace(isRunning=lambda: True)
    host.last_ollama_code_blocks = ['print(1)']
    host.output_search_text = 'Ausgabe'
    host._batch_shell_lost_state = True
    host.command_task_list = SimpleNamespace(itemAt=lambda pos: None, currentRow=lambda: 0,
                                             viewport=lambda: host.output_area)
    host.command_task_from_item = lambda item: None
    host.command_task_from_table_row = lambda row: TASK
    host.can_undo_command_task = lambda task: False
    host.command_tasks = [TASK]
    host.command_task_panel_expanded = False
    host.owner = host.window
    host.table = host.command_task_list
    host.selected_entry = lambda: TASK
    return host


def command_text_function():
    path = Path(__file__).with_name('shelldeck_command_history.py')
    tree = ast.parse(path.read_text(encoding='utf-8'))
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'command_text')
    env = {}
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), 'exec'), env)
    return env['command_text']


def method(name, clipboard, menu=Menu, action=Action):
    file, cls = ('shelldeck_command_history.py', 'CommandHistoryDialog') if name == 'show_context_menu' else ('shelldeck_terminal_widget.py', 'ShellDeckTerminalWidget')
    if menu is Menu:
        direction = lambda widget, language: setattr(widget, "direction", text_direction(language))
    else:
        from shelldeck_rtl import apply_ui_direction as direction
    return _terminal_method(file, cls, name, {'translate': translate, 'QMenu': menu, 'RightAlignedMenu': menu,
                            'apply_ui_direction': direction,
                            'QAction': action, 'command_text': command_text_function(), 'QApplication': SimpleNamespace(clipboard=lambda: clipboard)})


def test_catalog_and_warning_content():
    assert len(set(CONTEXT_KEYS)) == len(CONTEXT_KEYS) == 38
    assert set(CONTEXT_ROWS) == set(LANGUAGES)
    for code, row in CONTEXT_ROWS.items():
        assert len(row) == len(CONTEXT_KEYS)
        for key, text, german in zip(CONTEXT_KEYS, row, CONTEXT_ROWS['de']):
            assert text.strip()
            if code != 'de':
                assert text != german, (code, key)
            if key == 'help.context_update':
                assert text in CATALOGS[code]['help.language_body']
            else:
                assert CATALOGS[code][key] == text
            for literal in ('Bash', 'mkdir', 'ShellDeck'):
                if literal in german:
                    assert literal in text, (code, key, literal)


OUTPUT_KEYS = ('classic.copy', 'classic.paste', 'classic.cut', 'vt.copy_all', 'vt.copy_clean', 'vt.copy_all_clean', 'classic.clear', 'vt.save_output', 'vt.save_markdown', 'classic.save_text', 'ai.markdown', 'ai.stop', 'classic.copy_code', 'classic.search', 'classic.next', 'classic.previous')
INPUT_KEYS = ('classic.copy', 'classic.paste', 'classic.paste_execute', 'classic.cut', 'classic.select_all', 'file.attach')
COMMON_KEYS = ('file.new', 'file.duplicate', 'file.rename', 'vt.palette', 'context.tab_folder', 'classic.stop_client', 'classic.recover', 'file.close', 'classic.pure')
TASK_KEYS = ('history.rerun', 'history.load', 'history.undo', 'history.delete', 'history.clear', 'history.copy_original', 'history.copy_sent', 'history.copy_details', 'history.copy_all', 'history.copy_stdout', 'history.copy_stderr', 'view.expand', 'history.collapse')
GLOBAL_KEYS = ('history.load', 'history.clipboard', 'history.delete_entry', 'history.delete_filtered')


@pytest.mark.parametrize('code', LANGUAGES)
def test_context_menus_labels_callbacks_and_protection(code):
    clipboard = SimpleNamespace(text=lambda: COMMAND, setText=Mock())
    host = host_for(code)
    classic = method('show_terminal_context_menu', clipboard)
    host.sender = lambda: host.output_area
    classic(host, 1)
    menu = host.last_menu
    assert menu.deleted
    assert menu.direction == text_direction(code)
    assert [a.text for a in menu.actions] == [translate(k, code) for k in ('editor.title',) + OUTPUT_KEYS + COMMON_KEYS]
    assert menu.submenus[0][0] == translate('classic.signal', code)
    menu.actions[0].trigger()
    host.open_command_editor.assert_called_once_with()
    assert not menu.actions[3].enabled
    assert menu.actions[3].tooltip == translate('classic.tip_cut_protected', code)
    menu.actions[3].trigger()
    host.cut_inline_selection.assert_not_called()
    assert menu.actions[-3].tooltip == translate('classic.tip_recover', code)
    host.restart_lost_batch_shell.assert_not_called()
    host.sender = lambda: host.input_line
    classic(host, 2)
    menu = host.last_menu
    assert menu.deleted
    assert menu.direction == text_direction(code)
    assert [a.text for a in menu.actions] == [translate(k, code) for k in ('editor.title',) + INPUT_KEYS + COMMON_KEYS]
    assert menu.actions[3].tooltip == translate('classic.tip_paste_execute', code)
    host.paste_and_execute_command.assert_not_called()
    menu.actions[3].trigger()
    host.paste_and_execute_command.assert_called_once_with()
    task_menu = method('show_command_task_context_menu', clipboard)
    task_menu(host, 3)
    menu = host.last_menu
    assert menu.deleted
    assert menu.direction == text_direction(code)
    assert [a.text for a in menu.actions] == [translate(k, code) for k in TASK_KEYS]
    for index, key in ((1, 'history.tip_load'), (2, 'history.tip_undo'), (3, 'history.tip_delete'), (4, 'history.tip_clear')):
        assert menu.actions[index].tooltip == translate(key, code)
    assert not menu.actions[2].enabled
    menu.actions[2].trigger()
    host.undo_command_task.assert_not_called()
    host.rerun_command_task.assert_not_called()
    menu.actions[1].trigger()
    host.load_command_task_into_input.assert_called_once_with(TASK)
    menu.actions[5].trigger()
    clipboard.setText.assert_called_with(COMMAND)
    menu.actions[6].trigger()
    clipboard.setText.assert_called_with(TASK['sent_command'])
    host.delete_command_task.assert_not_called()
    method('show_context_menu', clipboard)(host, 4)
    menu = host.last_menu
    assert menu.deleted
    assert [a.text for a in menu.actions] == [translate(k, code) for k in GLOBAL_KEYS]
    menu.actions[1].trigger()
    clipboard.setText.assert_called_with(COMMAND)
    host.delete_entries.assert_not_called()
    host.delete_filtered.assert_not_called()
    assert TASK['original_command'] == COMMAND and host.command_tasks == [TASK]


def test_real_qt_menu_ownership_and_cleanup():
    pytest.importorskip('PySide6')
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtGui import QAction
    from PySide6.QtWidgets import QApplication, QMenu, QWidget
    from shiboken6 import isValid
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    get_test_application()
    root = QWidget()
    menus = []
    snapshots = []

    class CaptureMenu(QMenu):
        def __init__(self, parent):
            super().__init__(root)
            menus.append(self)

        def exec(self, pos):
            actions = [action for action in self.actions() if not action.isSeparator()]
            assert all(action.parent() is self for action in actions)
            snapshots.append(([action.text() for action in actions], [action.toolTip() for action in actions], self.layoutDirection()))

    try:
        host = host_for('es')
        run = method('show_command_task_context_menu', QApplication.clipboard(), CaptureMenu, QAction)
        for code in ('es', 'tr', 'fa', 'de'):
            host.window.ui_language = code
            run(host, QPoint())
            labels, tips, direction = snapshots[-1]
            assert direction == (Qt.LayoutDirection.RightToLeft if code == "fa" else Qt.LayoutDirection.LeftToRight)
            assert labels == [translate(k, code) for k in TASK_KEYS]
            assert tips == [translate(k, code) for k in (
                'terminal.tip_rerun', 'history.tip_load', 'history.tip_undo',
                'history.tip_delete', 'history.tip_clear', 'terminal.tip_original',
                'terminal.tip_sent', 'terminal.tip_details', 'terminal.tip_all_details',
                'terminal.tip_stdout', 'terminal.tip_stderr', 'terminal.tip_expand',
                'terminal.tip_collapse')]
            collect_test_objects()
            assert not isValid(menus[-1])
        host.rerun_command_task.assert_not_called()
    finally:
        dispose_widget(root)
        collect_test_objects()
