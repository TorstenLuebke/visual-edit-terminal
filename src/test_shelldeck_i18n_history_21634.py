"""Localization of history and quick commands, keeping stored data stable."""
import ast
import csv
from pathlib import Path
from string import Formatter
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate
from shelldeck_i18n_history import HISTORY_KEYS, HISTORY_ROWS
from test_shelldeck_i18n_terminal_21632 import _terminal_method


def history_functions():
    path = Path(__file__).with_name('shelldeck_command_history.py')
    tree = ast.parse(path.read_text(encoding='utf-8'))
    funcs = [node for node in tree.body if isinstance(node, ast.FunctionDef)
             and node.name in ('history_columns', 'history_status_labels')]
    env = {'translate': translate}
    exec(compile(ast.Module(body=funcs, type_ignores=[]), str(path), 'exec'), env)
    return env


@pytest.mark.parametrize('code', LANGUAGES)
def test_history_catalog_and_stable_values(code):
    assert len(set(HISTORY_KEYS)) == len(HISTORY_KEYS) == 28
    assert set(HISTORY_ROWS) == set(LANGUAGES)
    for key, text, german in zip(HISTORY_KEYS, HISTORY_ROWS[code], HISTORY_ROWS['de']):
        assert text.strip()
        assert [f for _, f, _, _ in Formatter().parse(text) if f] == [f for _, f, _, _ in Formatter().parse(german) if f]
        if key == 'help.history_update':
            assert text in CATALOGS[code]['help.language_body']
        else:
            assert CATALOGS[code][key] == text
    assert '*.csv' in translate('hist.export_filter', code)
    functions = history_functions()
    assert list(functions['history_status_labels'](code)) == ['alle', 'erfolgreich', 'fehler', 'abgebrochen', 'unbekannt', 'läuft']
    assert len(functions['history_columns'](code)) == 8
    if code == 'es':
        assert functions['history_status_labels'](code)['erfolgreich'] == 'correcto'
        assert functions['history_columns'](code)[4] == 'Comando'


@pytest.mark.parametrize('choice', (None, 0, 1, 2, 3, 4, 5))
def test_quick_menu_keeps_actions_and_user_id(choice):
    item = SimpleNamespace(data=lambda _: None)
    point = object()
    ident = 'Projekt 你好'
    callbacks = [Mock() for _ in range(6)]
    owner = SimpleNamespace(ui_language='es', edit_quick_command=callbacks[1], quick_command_to_editor=callbacks[2], duplicate_quick_command=callbacks[3])
    host = SimpleNamespace(buttons=SimpleNamespace(itemAt=lambda p: item, setCurrentItem=Mock(), mapToGlobal=lambda p: p),
                           parent=lambda: owner, _hide_timer=SimpleNamespace(stop=Mock()), request_selected=callbacks[0],
                           remove_requested=callbacks[4], selected_id=lambda: ident, schedule_collapse=Mock())
    class Menu:
        def __init__(self, parent):
            self.actions = []
            host.menu = self
            self.deleted = False
        def addAction(self, text):
            action = SimpleNamespace(text=text)
            self.actions.append(action)
            return action
        def exec(self, p):
            assert p is point
            return None if choice is None else self.actions[choice]
        def deleteLater(self):
            self.deleted = True
    method = _terminal_method('shelldeck_quick_commands_ui.py', 'QuickCommandsDock', 'context_menu', {'QMenu': Menu, 'translate': translate, 'Qt': SimpleNamespace(ItemDataRole=SimpleNamespace(UserRole=256)), 'edit_appearance': callbacks[5]})
    method(host, point)
    assert [a.text for a in host.menu.actions] == [translate(key, 'es') for key in ('quick.run', 'quick.edit', 'qg.to_editor', 'quick.duplicate', 'quick.remove', 'qa.command_color')]
    assert host.menu.deleted
    host.schedule_collapse.assert_called_once()
    for i, callback in enumerate(callbacks):
        if i != choice:
            callback.assert_not_called()
        elif i == 0:
            callback.assert_called_once_with(item)
        elif i in (1, 2, 3):
            callback.assert_called_once_with(ident)
        elif i == 5:
            callback.assert_called_once_with(owner, host, 'es', command_id=ident)
        else:
            callback.assert_called_once_with()


def test_real_history_switch_filter_and_csv(tmp_path, monkeypatch):
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QWidget, QFileDialog
    from PySide6.QtCore import Qt
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    from shelldeck_command_history import CommandHistoryDialog, COLUMNS
    get_test_application()
    owner = QWidget()
    owner.ui_language = 'de'
    command = 'cd "/tmp/Neuer Tab 你好"'
    folder = '/tmp/Neuer Tab 你好'
    owner.command_history_entries = [dict(command=command, working_directory=folder, status='erfolgreich', shell_type='bash'),
                                     dict(command='false', working_directory=folder, status='Fehler', shell_type='bash'),
                                     dict(command='echo ok', working_directory=folder, status='erfolgreich', shell_type='zsh')]
    try:
        dialog = CommandHistoryDialog(owner)
        dialog.status.setCurrentIndex(dialog.status.findData('erfolgreich'))
        dialog.shell.setCurrentIndex(dialog.shell.findData('bash'))
        dialog.search.setText('Neuer Tab')
        date_from, date_to = dialog.from_date.date(), dialog.to_date.date()
        assert dialog.proxy.rowCount() == 1
        for code in LANGUAGES:
            owner.ui_language = code
            dialog.set_ui_language(code)
            assert dialog.status.currentData() == 'erfolgreich'
            assert dialog.shell.currentData() == 'bash'
            assert dialog.search.text() == 'Neuer Tab'
            assert (dialog.from_date.date(), dialog.to_date.date()) == (date_from, date_to)
            assert dialog.proxy.rowCount() == 1
            assert dialog.windowTitle() == translate('hist.title', code)
            assert dialog.model.headerData(4, Qt.Orientation.Horizontal) == translate('hist.command', code)
            assert dialog.proxy.data(dialog.proxy.index(0, 2)) == translate('hist.success', code)
            assert dialog.proxy.data(dialog.proxy.index(0, 4)) == command
            assert dialog.count_label.text() == translate('hist.count', code).format(count=1)
            dialog.refresh()
            assert dialog.shell.currentData() == 'bash' and dialog.proxy.rowCount() == 1
        out = tmp_path / 'history.csv'
        monkeypatch.setattr(QFileDialog, 'getSaveFileName', lambda *args: (str(out), ''))
        dialog.export_csv()
        with out.open(encoding='utf-8-sig', newline='') as handle:
            rows = list(csv.reader(handle, delimiter=';'))
        assert rows[0] == list(COLUMNS)
        assert rows[1][2:6] == ['erfolgreich', 'bash', command, folder]
        assert len(rows) == 2
        assert owner.command_history_entries[0]['status'] == 'erfolgreich'
    finally:
        dispose_widget(owner)
        collect_test_objects()
