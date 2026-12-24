"""Translate toolbar and VT menus without modifying commands or shell state."""
from __future__ import annotations

import ast
from string import Formatter
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate, update_labels, text_direction
from shelldeck_i18n_terminal import TERMINAL_KEYS, TERMINAL_ROWS
from test_shelldeck_i18n_21628 import MAIN, _method


ENGINE_IDS = ('auto', 'qprocess', 'pty')
ENGINE_KEYS = ('toolbar.engine_auto', 'toolbar.engine_qprocess', 'toolbar.engine_pty')
BASH_IDS = ('classic', 'batch')
BASH_KEYS = ('toolbar.bash_classic', 'toolbar.bash_batch')
GRID_KEYS = ('vt.copy', 'vt.paste', 'vt.select_visible', 'vt.select_history', 'vt.clear_selection')
HOST_KEYS = ('vt.copy_all', 'vt.copy_clean', 'vt.copy_all_clean', 'vt.save_output',
             'vt.save_markdown', 'vt.find', 'vt.find_next', 'vt.find_previous',
             'file.new', 'file.duplicate', 'file.rename', 'context.tab_folder',
             'vt.palette', 'file.close')
COMMAND = 'cd "/tmp/Vorbefehl 你好 {engine}"; clear'
HISTORY = ('clear', 'cls', COMMAND)


def labels(keys, language):
    return [translate(key, language) for key in keys]


def _terminal_method(filename, classname, name, namespace):
    path = MAIN.with_name(filename)
    tree = ast.parse(path.read_text(encoding='utf-8'))
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef)
               and node.name == classname)
    node = next(node for node in cls.body if isinstance(node, ast.FunctionDef)
                and node.name == name)
    # Postponed annotations, as in the actual grid module.
    module = ast.Module(body=[ast.ImportFrom(module='__future__', names=[ast.alias(name='annotations')], level=0), node], type_ignores=[])
    env = dict(namespace)
    exec(compile(ast.fix_missing_locations(module), str(path), 'exec'), env)
    return env[name]


def test_catalogs_placeholders_and_help():
    assert len(TERMINAL_KEYS) == len(set(TERMINAL_KEYS)) == 32
    assert set(TERMINAL_ROWS) == set(LANGUAGES)
    for code, row in TERMINAL_ROWS.items():
        assert len(row) == len(TERMINAL_KEYS)
        for key, text, base in zip(TERMINAL_KEYS, row, TERMINAL_ROWS['de']):
            assert text.strip()
            if code != 'de':
                assert text != base
            assert [v[1] for v in Formatter().parse(text) if v[1] is not None] == [
                v[1] for v in Formatter().parse(base) if v[1] is not None]
            if key == 'help.toolbar_update':
                assert text in translate('help.language_body', code)
                continue
            assert CATALOGS[code][key] == text
            for technical in ('ConPTY', 'POSIX-PTY', 'QProcess', 'Bash', 'PTY/ConPTY',
                              'Readline', 'Markdown', 'ShellDeck', 'F3', 'cls', 'cd ..; dir'):
                if technical in base:
                    assert technical in text, (code, key, technical)
    assert translate('vt.copy_all', 'es') == 'Copiar todo'
    assert translate('toolbar.engine_pty', 'zh') == 'PTY/ConPTY – 交互式'


class Combo:
    def __init__(self, ids, index, blocked=False):
        self.ids = tuple(ids)
        self.texts = list(ids)
        self.index = index
        self.blocked = blocked
        self.setToolTip = Mock()
        self.setCurrentIndex = self._set_index
        self.count = lambda: len(self.ids)

    def blockSignals(self, enabled):
        previous, self.blocked = self.blocked, enabled
        return previous

    def findData(self, value):
        return self.ids.index(value) if value in self.ids else -1

    def setItemText(self, index, label):
        assert self.blocked, 'changing translated labels could trigger shell handlers'
        self.texts[index] = label

    def itemData(self, index):
        return self.ids[index]

    def _set_index(self, index):
        assert self.blocked
        self.index = index

    def currentData(self):
        return self.ids[self.index]

    def currentText(self):
        return self.texts[self.index]


def attach_toolbar_methods(host):
    tip = _method('refresh_terminal_engine_tooltip', {'translate': translate})
    refresh = _method('refresh_toolbar_language', {'translate': translate})
    host.refresh_terminal_engine_tooltip = lambda: tip(host)
    host.refresh_toolbar_language = lambda: refresh(host)
    host.terminal_engine_label = Mock(return_value='POSIX-PTY')
    return host


def test_initial_refresh_before_toolbar_exists():
    refresh = _method('refresh_toolbar_language', {'translate': translate})
    refresh(SimpleNamespace(ui_language='de'))


@pytest.mark.parametrize('code', LANGUAGES)
def test_toolbar_preserves_ids_and_signals_on_language_switch(code):
    editor = SimpleNamespace(setPlaceholderText=Mock(), text=COMMAND)
    entry = SimpleNamespace(lineEdit=lambda: editor, history=HISTORY,
                            setToolTip=Mock())
    checkbox = SimpleNamespace(checked=True, setText=Mock(), setToolTip=Mock())
    host = attach_toolbar_methods(SimpleNamespace(
        ui_language='de', terminal_engine_combo=Combo(ENGINE_IDS, 2),
        qprocess_bash_combo=Combo(BASH_IDS, 1, blocked=True),
        pre_command_enabled_checkbox=checkbox, pre_command_input=entry))
    host.refresh_toolbar_language()
    host.ui_language = code
    host.refresh_toolbar_language()
    assert host.terminal_engine_combo.texts == labels(ENGINE_KEYS, code)
    assert host.qprocess_bash_combo.texts == labels(BASH_KEYS, code)
    assert host.terminal_engine_combo.currentData() == 'pty'
    assert host.qprocess_bash_combo.currentData() == 'batch'
    assert not host.terminal_engine_combo.blocked
    assert host.qprocess_bash_combo.blocked  # restore previous block state
    assert editor.text == COMMAND and entry.history == HISTORY and checkbox.checked
    editor.setPlaceholderText.assert_called_with(translate('toolbar.pre_placeholder', code))
    checkbox.setText.assert_called_with(translate('toolbar.pre_active', code))
    checkbox.setToolTip.assert_called_with(translate('toolbar.tip_pre', code))
    entry.setToolTip.assert_called_with(translate('toolbar.tip_pre_text', code))
    host.qprocess_bash_combo.setToolTip.assert_called_with(translate('toolbar.tip_bash', code))
    expected_tip = translate('toolbar.tip_engine_current', code).format(engine='POSIX-PTY')
    host.terminal_engine_combo.setToolTip.assert_called_with(
        expected_tip + '\n\n' + translate('toolbar.tip_engine_auto', code))
    # The tab switch also refreshes the tooltip, in the chosen language.
    host.current_terminal = lambda: SimpleNamespace(terminal_engine='qprocess')
    host.terminal_engine = 'auto'
    host.normalize_terminal_engine = lambda value: value
    update = _method('update_terminal_engine_ui', {})
    update(host)
    assert host.terminal_engine_combo.currentData() == 'qprocess'
    host.terminal_engine_combo.setToolTip.assert_called_with(
        translate('toolbar.tip_engine_current', code).format(engine=translate('toolbar.engine_qprocess', code))
        + '\n\n' + translate('toolbar.tip_engine_auto', code))


class Action:
    def __init__(self, text, callback):
        self.text, self.callback, self.enabled = text, callback, True
        self.triggered = SimpleNamespace(connect=self.connect)

    def connect(self, callback):
        self.callback = callback

    def setEnabled(self, enabled):
        self.enabled = enabled

    def trigger(self):
        if self.enabled and self.callback:
            self.callback()


class Menu:
    def __init__(self, parent):
        self.parent, self.actions = parent, []

    def addAction(self, text, callback=None):
        action = Action(text, callback)
        self.actions.append(action)
        return action

    def addSeparator(self):
        self.actions.append(None)


def configure_vt_host(host, grid, language):
    host.window = SimpleNamespace(ui_language=language, **{name: Mock() for name in (
        'save_current_output', 'new_tab', 'duplicate_current_tab', 'rename_current_tab',
        'update_current_tab_directory', 'show_command_palette', 'close_current_tab', 'close')})
    host.terminal_grid = grid
    for name in ('copy_vt_text', 'show_output_search_dialog', 'find_output_text',
                 'restart_shelldeck_with_vt_startup_trace'):
        setattr(host, name, Mock())
    populate = _terminal_method('shelldeck_terminal_widget.py', 'ShellDeckTerminalWidget',
                                'populate_vt_context_menu', {'translate': translate})
    host.populate_vt_context_menu = lambda menu: populate(host, menu)
    return host


@pytest.mark.parametrize('code', LANGUAGES)
def test_vt_menu_all_labels_states_and_callback_routes(code):
    grid = SimpleNamespace(_model=object(), _vt_raw_trace=SimpleNamespace(active=False),
                           _vt_trace_start_snapshot=None, has_selection=lambda: False)
    for name in ('copy_selection', 'paste_clipboard', 'select_all_visible', 'select_all_history',
                 'clear_selection', 'save_vt_diagnostic', 'toggle_vt_raw_trace', 'copy_all_output'):
        setattr(grid, name, Mock())
    host = configure_vt_host(SimpleNamespace(), grid, 'de')
    grid.parentWidget = lambda: host
    clipboard = SimpleNamespace(text=lambda: COMMAND)
    build = _terminal_method('shelldeck_terminal_grid.py', 'TerminalGridView', '_create_context_menu',
                             dict(translate=translate, QMenu=Menu, RightAlignedMenu=Menu,
                                  apply_ui_direction=lambda menu, language: setattr(menu, "direction", text_direction(language)),
                                  QApplication=SimpleNamespace(clipboard=lambda: clipboard)))
    assert build(grid).actions[0].text == translate('vt.copy', 'de')
    host.window.ui_language = code
    for active, snapshot, key in [(False, None, 'vt.trace_start'), (True, 'model', 'vt.trace_stop'),
                                  (False, 'model', 'vt.trace_save')]:
        grid._vt_raw_trace.active, grid._vt_trace_start_snapshot = active, snapshot
        menu = build(grid)
        assert menu.direction == text_direction(code)
        actions = [a for a in menu.actions if a is not None]
        keys = GRID_KEYS + HOST_KEYS + ('vt.diagnostic', key, 'vt.restart')
        assert [a.text for a in actions] == labels(keys, code)
        assert [i for i, a in enumerate(actions) if not a.enabled] == [0, 4, 6]
        assert all(a.callback is not None for a in actions)
    grid.has_selection = lambda: True
    actions = [a for a in build(grid).actions if a is not None]
    for action in actions:
        assert action.enabled
        action.trigger()
    for name in ('copy_selection', 'paste_clipboard', 'select_all_visible', 'select_all_history',
                 'clear_selection', 'save_vt_diagnostic', 'toggle_vt_raw_trace', 'copy_all_output'):
        getattr(grid, name).assert_called_once_with()
    host.copy_vt_text.assert_any_call(clean=True, selected=True)
    host.copy_vt_text.assert_any_call(clean=True)
    assert host.copy_vt_text.call_count == 2
    host.window.save_current_output.assert_any_call('txt')
    host.window.save_current_output.assert_any_call('md')
    host.find_output_text.assert_any_call(backward=False)
    host.find_output_text.assert_any_call(backward=True)
    host.show_output_search_dialog.assert_called_once_with()
    for name in ('new_tab', 'duplicate_current_tab', 'rename_current_tab', 'update_current_tab_directory',
                 'show_command_palette', 'close_current_tab'):
        getattr(host.window, name).assert_called_once_with()
    host.restart_shelldeck_with_vt_startup_trace.assert_called_once_with()
    # Standalone grids use German, do not require a ShellDeck app host.
    grid.parentWidget = lambda: None
    actions = [a for a in build(grid).actions if a is not None]
    assert [a.text for a in actions] == labels(GRID_KEYS + ('vt.diagnostic', 'vt.trace_save'), 'de')


def test_real_qt_toolbar_language_switch_does_not_emit_command_signals():
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QCheckBox, QComboBox, QWidget
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    get_test_application()
    root = QWidget()
    try:
        engine, bash, entry = (QComboBox(root) for _ in range(3))
        checkbox = QCheckBox(root)
        for combo, ids in ((engine, ENGINE_IDS), (bash, BASH_IDS)):
            for id_ in ids:
                combo.addItem(id_, id_)
            combo.setCurrentIndex(combo.count() - 1)
        bash.setEnabled(False)
        entry.setEditable(True)
        entry.addItems(list(HISTORY))
        entry.setEditText(COMMAND)
        editor = entry.lineEdit()
        editor.setSelection(3, 5)
        selection = (editor.cursorPosition(), editor.selectedText())
        checkbox.setChecked(True)
        signal = Mock()
        for combo in (engine, bash, entry):
            combo.currentIndexChanged.connect(signal)
            combo.currentTextChanged.connect(signal)
        entry.editTextChanged.connect(signal)
        checkbox.toggled.connect(signal)
        host = attach_toolbar_methods(SimpleNamespace(ui_language='de', terminal_engine_combo=engine,
            qprocess_bash_combo=bash, pre_command_input=entry, pre_command_enabled_checkbox=checkbox,
            _language_targets=(), language_actions={code: Mock() for code in LANGUAGES}, _help_window=None))
        refresh = _method('refresh_language_labels', dict(update_labels=update_labels, translate=translate))
        for code in LANGUAGES:
            host.ui_language = code
            refresh(host)
            assert [engine.itemText(i) for i in range(engine.count())] == labels(ENGINE_KEYS, code)
            assert [bash.itemText(i) for i in range(bash.count())] == labels(BASH_KEYS, code)
            assert (engine.currentData(), bash.currentData()) == ('pty', 'batch')
            assert not bash.isEnabled() and checkbox.isChecked()
            assert checkbox.text() == translate('toolbar.pre_active', code)
            assert editor.text() == COMMAND and (editor.cursorPosition(), editor.selectedText()) == selection
            assert tuple(entry.itemText(i) for i in range(entry.count())) == HISTORY
        signal.assert_not_called()
    finally:
        dispose_widget(root)
        collect_test_objects()


def test_real_qt_vt_context_menu_language_and_cleanup():
    pytest.importorskip('PySide6')
    pytest.importorskip('pyte')
    from PySide6.QtWidgets import QApplication, QWidget
    from PySide6.QtCore import Qt
    from shelldeck_terminal_grid import TerminalGridView
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    from shiboken6 import isValid
    get_test_application()
    root = QWidget()
    try:
        grid = TerminalGridView(root, rows=6, cols=24, startup_capture_eligible=False)
        configure_vt_host(root, grid, 'de')
        grid.feed('hello')
        for code in LANGUAGES:
            root.window.ui_language = code
            grid.clear_selection()
            menu = grid._create_context_menu()
            try:
                expected = Qt.LayoutDirection.RightToLeft if code in ("ar", "fa") else Qt.LayoutDirection.LeftToRight
                assert menu.layoutDirection() == expected
                assert grid.layoutDirection() == Qt.LayoutDirection.LeftToRight
                actions = [a for a in menu.actions() if not a.isSeparator()]
                keys = GRID_KEYS + HOST_KEYS + ('vt.diagnostic', 'vt.trace_start', 'vt.restart')
                assert [a.text() for a in actions] == labels(keys, code)
                assert not actions[0].isEnabled()
                actions[2].trigger()  # select visible text, no shell input
                assert grid.has_selection()
                actions[11].trigger()  # next search result (mocked host)
                root.find_output_text.assert_called_with(backward=False)
                actions[13].trigger()  # new tab (mocked host)
                root.window.new_tab.assert_called()
            finally:
                dispose_widget(menu)
            assert not isValid(menu)
        assert grid._model is not None
    finally:
        dispose_widget(root)
        collect_test_objects()
