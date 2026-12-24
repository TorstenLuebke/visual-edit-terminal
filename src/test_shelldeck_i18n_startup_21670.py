"""Pre-Qt diagnostics and the remaining standard message boxes."""
import ast
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import shelldeck_startup_session as startup
from shelldeck_i18n import LANGUAGES, language_store_path, save_language, translate
from shelldeck_i18n_startup import STARTUP_ROWS
from test_shelldeck_i18n_21628 import _method
from test_shelldeck_i18n_launch_21668 import method


@pytest.mark.parametrize('code', LANGUAGES)
def test_pre_qt_failure_uses_saved_language_and_keeps_native_details(code, tmp_path, monkeypatch, capsys):
    monkeypatch.setenv('APPDATA', str(tmp_path))
    path = language_store_path()
    assert path == tmp_path / 'ShellDeckTerminal' / 'language.json'
    save_language(path, code)
    before = path.read_bytes()
    detail = 'native error <file> {raw} 日本語 فارسی'
    spawn = Mock(side_effect=OSError(detail))
    monkeypatch.setattr(startup, 'os', SimpleNamespace(name='posix'))
    monkeypatch.setattr(startup, 'has_controlling_terminal', lambda: True)
    monkeypatch.setattr(startup, '_relaunch_executable', lambda args: '/actual/python')
    monkeypatch.setattr(startup.subprocess, 'Popen', spawn)
    argv = ['src/main.py', '--directory', '/some path/日本語', '-e', 'printf', 'two words']
    assert startup.relaunch_without_controlling_tty(argv) == 1
    assert capsys.readouterr().err == 'ShellDeck: ' + translate('startup.session_failed', code).format(error=detail) + '\n'
    spawn.assert_called_once_with(['/actual/python', *argv], stdin=startup.subprocess.DEVNULL, start_new_session=True)
    assert path.read_bytes() == before
    assert list(path.parent.iterdir()) == [path]
    assert STARTUP_ROWS[code][0] == translate('startup.session_failed', code)
    assert STARTUP_ROWS[code][-1] in translate('help.language_body', code)


@pytest.mark.parametrize('invalid', [None, '{broken', '{"language":"xx"}'])
def test_pre_qt_failure_fallback_does_not_create_or_change_preferences(invalid, tmp_path, monkeypatch, capsys):
    monkeypatch.setenv('APPDATA', str(tmp_path))
    path = language_store_path()
    if invalid is not None:
        path.parent.mkdir()
        path.write_text(invalid, encoding='utf-8')
    monkeypatch.setattr(startup, 'os', SimpleNamespace(name='posix'))
    monkeypatch.setattr(startup, 'has_controlling_terminal', lambda: True)
    monkeypatch.setattr(startup, '_relaunch_executable', lambda args: '/python')
    monkeypatch.setattr(startup.subprocess, 'Popen', Mock(side_effect=OSError('raw')))
    assert startup.relaunch_without_controlling_tty(['main.py']) == 1
    assert capsys.readouterr().err == 'ShellDeck: ' + translate('startup.session_failed', 'de').format(error='raw') + '\n'
    if invalid is None:
        assert not path.parent.exists()
    else:
        assert path.read_text(encoding='utf-8') == invalid


def test_language_location_falls_back_to_home(monkeypatch, tmp_path):
    monkeypatch.delenv('APPDATA', raising=False)
    monkeypatch.setattr(Path, 'home', classmethod(lambda cls: tmp_path))
    assert language_store_path() == tmp_path / 'ShellDeckTerminal' / 'language.json'


@pytest.mark.parametrize('code', LANGUAGES)
def test_empty_quick_commands_and_save_failure_remain_blocked(code):
    from shelldeck_quick_commands import normalized_command, resolved_command
    warn = Mock()
    item = normalized_command({'name': 'Test {raw}', 'command': 'pwd', 'id': 'existing'})
    candidate = dict(item, command='')
    dialog = Mock()
    dialog.exec.return_value = 1
    dialog.result_command.return_value = candidate
    host = SimpleNamespace(ui_language=code, shell_type='bash', quick_commands_data={'commands': [item]},
                           current_terminal=lambda: None, validate_quick_command_shortcut=Mock(),
                           _quick_commands_updated=Mock())
    scope = dict(translate=translate, localized_warning=warn, normalized_command=normalized_command,
                 resolved_command=resolved_command, TerminalTab=type('Tab', (), {}),
                 QuickCommandDialog=Mock(return_value=dialog), QDialog=SimpleNamespace(DialogCode=SimpleNamespace(Accepted=1)))
    _method('add_quick_command', scope)(host)
    _method('edit_quick_command', scope)(host, 'existing')
    assert host.quick_commands_data['commands'] == [item]
    host._quick_commands_updated.assert_not_called()
    assert warn.call_count == 2
    for call in warn.call_args_list:
        assert call.args == (host, translate('qc.noun', code), translate('qc.empty', code), code)
    warn.reset_mock()
    host.language_store_file = Path('unused')
    host.language_actions = {code: Mock()}
    host.refresh_language_labels = Mock()
    _method('change_ui_language', dict(translate=translate, localized_warning=warn, LANGUAGES=LANGUAGES,
                                       save_language=Mock(side_effect=OSError('read only')), APP_NAME='ShellDeck'))(
        host, 'en' if code != 'en' else 'de')
    assert host.ui_language == code
    host.refresh_language_labels.assert_not_called()
    host.language_actions[code].setChecked.assert_called_once_with(True)
    warn.assert_called_once_with(host, 'ShellDeck', translate('language.save_error', code), code)


@pytest.mark.parametrize('code', LANGUAGES)
def test_shortcut_rejection_uses_localized_warning_and_keeps_focus(code):
    warning = Mock()
    shortcut = Mock()
    shortcut.keySequence.return_value.count.return_value = 2
    host = SimpleNamespace(_language=code, shortcut=shortcut, _accepted_shortcut='old')
    accept = method('shelldeck_quick_commands_ui.py', 'QuickCommandDialog', 'accept', localized_warning=warning,
                    QKeySequence=SimpleNamespace(SequenceFormat=SimpleNamespace(PortableText=1)))
    accept(host)
    warning.assert_called_once_with(host, translate('qc.shortcut', code).rstrip(':'), translate('qc.single_shortcut', code), code)
    shortcut.setFocus.assert_called_once_with()
    assert host._accepted_shortcut == 'old'
    warning.reset_mock()
    shortcut.reset_mock()
    shortcut.keySequence.return_value.count.return_value = 1
    shortcut.keySequence.return_value.toString.return_value = 'Ctrl+C'
    reason = translate('qc.terminal_reserved', code)
    host._shortcut_validator = Mock(return_value=reason)
    accept(host)
    warning.assert_called_once_with(host, translate('qc.unavailable', code), reason, code)
    shortcut.setFocus.assert_called_once_with()
    assert host._accepted_shortcut == 'old'


def test_no_unlocalized_static_message_box_calls_in_changed_modules():
    for filename in ('main.py', 'shelldeck_quick_commands_ui.py'):
        tree = ast.parse(Path(__file__).with_name(filename).read_text(encoding='utf-8'))
        for call in (n for n in ast.walk(tree) if isinstance(n, ast.Call)):
            func = call.func
            assert not (isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name)
                        and func.value.id == 'QMessageBox' and func.attr in ('warning', 'information', 'question', 'critical'))


def test_actual_message_boxes_all_languages(monkeypatch):
    pytest.importorskip('PySide6')
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QApplication, QMessageBox, QWidget
    from shelldeck_i18n_dialogs import localized_warning, localized_information
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    get_test_application()
    root = QWidget()
    app_direction = QApplication.layoutDirection()
    raw = '<b>native & {raw}</b> 日本語 فارسی'
    seen = []
    def inspect(box):
        seen.append((box.windowTitle(), box.text(), box.textFormat(), box.layoutDirection(),
                     box.icon(), box.button(QMessageBox.StandardButton.Ok).text()))
        return QMessageBox.StandardButton.Ok
    monkeypatch.setattr(QMessageBox, 'exec', inspect)
    try:
        for code in LANGUAGES:
            direction = Qt.LayoutDirection.RightToLeft if code in ('ar', 'fa') else Qt.LayoutDirection.LeftToRight
            for helper, icon in ((localized_warning, QMessageBox.Icon.Warning), (localized_information, QMessageBox.Icon.Information)):
                helper(root, 'ShellDeck', raw, code)
                assert seen[-1] == ('ShellDeck', raw, Qt.TextFormat.PlainText, direction, icon, translate('dialog.ok', code))
            assert QApplication.layoutDirection() == app_direction
        assert len(seen) == 44
    finally:
        dispose_widget(root)
        collect_test_objects()


@pytest.mark.parametrize('code', LANGUAGES)
def test_self_start_guard_keeps_commands_unchanged(code):
    # Exercise the real branch, not just the presence of a translated catalog key.
    raw = 'ShellDeck --directory "日本語 {raw}"'
    allowed = 'printf "%s" "فارسی {raw}"'
    running = object()
    host = SimpleNamespace(window=SimpleNamespace(ui_language=code),
                           command_sequence_from_text=Mock(return_value=[raw, allowed]),
                           translate_cross_platform_command=lambda command: command,
                           output_area=Mock(), process=SimpleNamespace(state=lambda: running),
                           update_working_context_from_shell_command=Mock(), write_shell_command=Mock())
    run = method('shelldeck_terminal_widget.py', 'ShellDeckTerminalWidget', 'run_startup_command',
                 command_targets_shelldeck=lambda command: command == raw,
                 QProcess=SimpleNamespace(ProcessState=SimpleNamespace(Running=running)))
    run(host, 'stored startup sequence')
    host.command_sequence_from_text.assert_called_once_with('stored startup sequence', include_prefix=False)
    host.output_area.append.assert_called_once_with('\n[' + translate('startup.self_skipped', code).format(command=raw) + ']\n')
    host.update_working_context_from_shell_command.assert_called_once_with(allowed)
    host.write_shell_command.assert_called_once_with(allowed)
    assert STARTUP_ROWS[code][1] == translate('startup.self_skipped', code)
