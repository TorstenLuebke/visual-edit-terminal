"""Quick-command presentation and shortcut safety in all interface languages."""
from copy import deepcopy
from pathlib import Path
from string import Formatter
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate, update_labels
from shelldeck_i18n_quick import QUICK_KEYS, QUICK_ROWS
from shelldeck_quick_commands import normalized_command, resolved_command
from shelldeck_quick_shortcuts import shortcut_identity, system_shortcut_conflict
from test_shelldeck_i18n_21628 import _method


@pytest.mark.parametrize('code', LANGUAGES)
def test_quick_catalog_and_shortcut_safety(code):
    assert len(QUICK_KEYS) == len(set(QUICK_KEYS)) == 54
    assert set(QUICK_ROWS) == set(LANGUAGES)
    for key, text, german in zip(QUICK_KEYS, QUICK_ROWS[code], QUICK_ROWS['de']):
        assert text.strip()
        assert sorted(f for _, f, _, _ in Formatter().parse(text) if f) == sorted(f for _, f, _, _ in Formatter().parse(german) if f)
        if key == 'help.quick_update':
            assert text in CATALOGS[code]['help.language_body']
        else:
            assert CATALOGS[code][key] == text
    cases = [('Alt+Tab', 'win32', set(), 'system_reserved'),
             ('Meta+D', 'win32', set(), 'windows_reserved'),
             ('Meta+Space', 'darwin', set(), 'mac_reserved'),
             ('Ctrl+Alt+T', 'linux', set(), 'linux_reserved'),
             ('Ctrl+Alt+1', 'linux', {'CTRL+ALT+1'}, 'gnome_reserved'),
             ('', 'linux', set(), 'invalid')]
    for sequence, platform, bindings, key in cases:
        assert system_shortcut_conflict(sequence, platform=platform, gn_bindings=bindings, language=code) == translate('qc.' + key, code)
    assert system_shortcut_conflict('Ctrl+Alt+8', platform='linux', gn_bindings=set(), language=code) == ''
    if code != 'de':
        assert translate('qc.edit_title', code) != translate('qc.edit_title', 'de')


def test_main_refresh_updates_dock_without_rebuilding_commands():
    dock = Mock(spec=['set_ui_language'])
    fake = SimpleNamespace(ui_language='es', _language_targets=(),
                           language_actions={c: Mock() for c in LANGUAGES},
                           _help_window=None, quick_commands_dock=dock)
    refresh = _method('refresh_language_labels', dict(update_labels=update_labels, translate=translate))
    refresh(fake)
    dock.set_ui_language.assert_called_once_with('es')


@pytest.mark.parametrize('confirmed', [False, True])
def test_remove_confirmation_preserves_user_name_and_command(confirmed):
    item = normalized_command(dict(id='original', name='Projekt <b>{name}</b> 你好', command='echo "${HOME}"', shortcut='Ctrl+Alt+8'))
    other = normalized_command(dict(id='other', name='Other', command='pwd'))
    items = [item, other]
    ask = Mock(return_value=confirmed)
    fake = SimpleNamespace(ui_language='es', quick_commands_data={'commands': items}, _quick_commands_updated=Mock())
    method = _method('remove_quick_command', dict(translate=translate, quick_question=ask))
    method(fake, 'original')
    ask.assert_called_once_with(fake, translate('qc.remove_title', 'es'), translate('qc.remove_question', 'es').format(name=item['name']), 'es')
    assert items == ([other] if confirmed else [item, other])
    assert fake._quick_commands_updated.call_count == int(confirmed)


def test_copy_localizes_new_name_but_preserves_original_data():
    original = normalized_command(dict(id='original', name='Mein Projekt', command='pwd', shortcut='Ctrl+Alt+8', variants={'posix': 'pwd', 'cmd': 'cd'}))
    baseline = deepcopy(original)
    fake = SimpleNamespace(ui_language='es', quick_commands_data={'commands': [original]}, _quick_commands_updated=Mock())
    method = _method('duplicate_quick_command', dict(translate=translate))
    method(fake, 'original')
    first, copied = fake.quick_commands_data['commands']
    assert first == baseline
    assert copied['name'] == translate('qc.copy_name', 'es').format(name=original['name'])
    assert copied['id'] != first['id'] and copied['shortcut'] == ''
    assert copied['variants'] == first['variants'] and copied['command'] == first['command']


def test_duplicate_shortcut_uses_current_language():
    fake = SimpleNamespace(ui_language='es', quick_commands_data={'commands': [dict(id='first', name='我的命令', shortcut='Ctrl+Alt+8')]})
    method = _method('validate_quick_command_shortcut', dict(translate=translate, shortcut_identity=shortcut_identity))
    assert method(fake, 'Ctrl+C') == translate('qc.terminal_reserved', 'es')
    assert method(fake, 'Alt+Ctrl+8') == translate('qc.duplicate_short', 'es').format(name='我的命令')


def test_real_dock_language_and_editor_preserve_commands():
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QMainWindow, QDialogButtonBox, QLabel
    from PySide6.QtCore import Qt
    from shelldeck_quick_commands_ui import QuickCommandsDock, QuickCommandDialog
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    get_test_application()
    root = QMainWindow()
    root.ui_language = 'de'
    command = normalized_command(dict(id='test', name='Mein Projekt 你好', command='pwd', variants={'posix': 'pwd', 'mac': 'pwd', 'powershell': 'Get-Location', 'cmd': 'cd'}, shortcut='Ctrl+Alt+8', confirm=True))
    empty = normalized_command(dict(id='empty', name='Leer', command=''))
    baseline = deepcopy([command, empty])
    try:
        dock = QuickCommandsDock(root)
        root.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, dock)
        dock.populate([command, empty], 'bash')
        dock.buttons.setCurrentRow(0)
        dock.set_compact(True)
        dock.set_pinned(False, emit=False)
        dock.collapse()
        first = dock.buttons.item(0)
        state = (dock._pinned, dock._expanded, dock._compact)
        changes = Mock()
        dock.changed.connect(changes)
        dock.commandRequested.connect(changes)
        for code in LANGUAGES:
            root.ui_language = code
            dock.set_ui_language(code)
            assert dock.windowTitle() == translate('view.quick', code)
            assert dock.add_button.toolTip() == translate('qc.add', code)
            assert dock.pin.toolTip() == translate('qc.pin_fixed', code)
            assert dock.buttons.item(0) is first
            assert dock.selected_id() == 'test'
            assert first.text() == command['name']
            assert first.toolTip() == command['name'] + '\npwd'
            assert dock.buttons.item(1).toolTip() == empty['name'] + '\n' + translate('qc.no_command', code)
            assert state == (dock._pinned, dock._expanded, dock._compact)
            dialog = QuickCommandDialog(command, 'bash', root)
            try:
                assert dialog.windowTitle() == translate('qc.edit_title', code)
                assert dialog.name.text() == command['name']
                assert dialog.command.toPlainText() == 'pwd'
                assert dialog.confirm.text() == translate('qc.confirm', code)
                assert dialog.confirm.isChecked()
                assert dialog.shortcut.toolTip() == translate('qc.shortcut_tip', code)
                assert translate('qc.template_info', code) in [label.text() for label in dialog.findChildren(QLabel)]
                buttons = dialog.findChild(QDialogButtonBox)
                assert buttons.button(QDialogButtonBox.StandardButton.Save).text() == translate('qc.save', code)
                assert buttons.button(QDialogButtonBox.StandardButton.Cancel).text() == translate('qc.cancel', code)
                dialog.accept()
                assert dialog.result_command(command) == baseline[0]
            finally:
                dispose_widget(dialog)
        assert [command, empty] == baseline
        changes.assert_not_called()
    finally:
        dispose_widget(root)
        collect_test_objects()


def test_dock_retranslation_only_changes_labels():
    from test_shelldeck_i18n_terminal_21632 import _terminal_method
    row1 = SimpleNamespace(data=lambda role: 'custom', text=lambda: 'Nicht übersetzen', setToolTip=Mock())
    row2 = SimpleNamespace(data=lambda role: 'empty', text=lambda: 'Leere Vorlage', setToolTip=Mock())
    command = normalized_command(dict(id='custom', name='Nicht übersetzen', command='echo "${HOME}"', shortcut='Ctrl+Alt+8'))
    empty = normalized_command(dict(id='empty', name='Leere Vorlage', command=''))
    entries = [command, empty]
    baseline = deepcopy(entries)
    host = SimpleNamespace(_commands=entries, _shell_type='bash', _pinned=False, _compact=True,
                           _expanded=False, setWindowTitle=Mock(), title=SimpleNamespace(setText=Mock()),
                           handle=SimpleNamespace(setToolTip=Mock()), add_button=SimpleNamespace(setToolTip=Mock()),
                           remove_button=SimpleNamespace(setToolTip=Mock()), pin=SimpleNamespace(setToolTip=Mock()),
                           manager_button=SimpleNamespace(setToolTip=Mock(), setAccessibleName=Mock()),
                           buttons=SimpleNamespace(count=lambda: 2, item=lambda i: [row1, row2][i]))
    env = dict(translate=translate, resolved_command=resolved_command, Qt=SimpleNamespace(ItemDataRole=SimpleNamespace(UserRole=32)))
    pin = _terminal_method('shelldeck_quick_commands_ui.py', 'QuickCommandsDock', '_refresh_pin_tooltip', env)
    host._refresh_pin_tooltip = lambda: pin(host)
    update = _terminal_method('shelldeck_quick_commands_ui.py', 'QuickCommandsDock', 'set_ui_language', env)
    for code in LANGUAGES:
        update(host, code)
        host.title.setText.assert_called_with(translate('view.quick', code))
        host.handle.setToolTip.assert_called_with(translate('qc.open', code))
        host.pin.setToolTip.assert_called_with(translate('qc.pin_fixed', code))
        host.manager_button.setToolTip.assert_called_with(translate('view.manage', code))
        host.manager_button.setAccessibleName.assert_called_with(translate('view.manage', code))
        row1.setToolTip.assert_called_with(command['name'] + '\n' + command['command'])
        row2.setToolTip.assert_called_with(empty['name'] + '\n' + translate('qc.no_command', code))
        assert (host._pinned, host._compact, host._expanded) == (False, True, False)
        assert entries == baseline


@pytest.mark.parametrize('confirm', [False, True])
def test_execution_confirmation_does_not_change_command_or_target(confirm):
    class Terminal:
        shell_type = 'bash'
        _shell_generation = 3
    tab = Terminal()
    entry = normalized_command(dict(id='selected', name='Projekt <b> & {name}', command='printf "%s" "$HOME"', confirm=True, use_precommand=True))
    ask = Mock(return_value=confirm)
    dispatch = Mock()
    host = SimpleNamespace(ui_language='zh', quick_commands_data={'commands': [entry]},
                           current_terminal=lambda: tab, _dispatch_quick_command=dispatch)
    run = _method('run_quick_command', dict(TerminalTab=Terminal, translate=translate,
                                           quick_question=ask, resolved_command=resolved_command))
    run(host, 'selected')
    ask.assert_called_once_with(host, translate('qc.run_title', 'zh'), entry['name']+'\n\n'+entry['command'], 'zh')
    if confirm:
        dispatch.assert_called_once_with(tab, entry['command'], True, remaining=0, fresh_tab=False, starting_generation=3)
    else:
        dispatch.assert_not_called()
