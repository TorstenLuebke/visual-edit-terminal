"""Localization of terminal notices must not change prompt or command routing."""
import ast
import os
import re
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_i18n import LANGUAGES, translate
from shelldeck_i18n_process import PROCESS_KEYS, PROCESS_ROWS

SOURCE = Path(__file__).with_name('shelldeck_terminal_widget.py')
TREE = ast.parse(SOURCE.read_text(encoding='utf-8'))
CLASS = next(n for n in TREE.body if isinstance(n, ast.ClassDef) and n.name == 'ShellDeckTerminalWidget')


def method(name, **extra):
    node = next(n for n in CLASS.body if isinstance(n, ast.FunctionDef) and n.name == name)
    env = dict(translate=translate, re=re, os=os,
               QProcess=SimpleNamespace(ProcessState=SimpleNamespace(Running=1)), **extra)
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(SOURCE), 'exec'), env)
    return env[name]


def host(code):
    return SimpleNamespace(window=SimpleNamespace(ui_language=code), output_area=Mock(),
                           process=Mock(), client_mode_active=False, password_prompt_active=False,
                           interaction_prompt_active=False)


@pytest.mark.parametrize('code', LANGUAGES)
def test_catalog_and_help(code):
    assert set(PROCESS_ROWS) == set(LANGUAGES)
    assert len(PROCESS_KEYS) == len(set(PROCESS_KEYS))
    assert len(PROCESS_ROWS[code]) == len(PROCESS_KEYS) + 1
    for key, text, german in zip(PROCESS_KEYS, PROCESS_ROWS[code][:-1], PROCESS_ROWS['de'][:-1], strict=True):
        assert translate(key, code) == text
        if code != 'de':
            assert text != german
    assert PROCESS_ROWS[code][-1] in translate('help.language_body', code)
    assert 'Esc' in PROCESS_ROWS[code][-1]
    command = "echo '日本語 {raw} فارسی'"
    for key in ('restore_blocked', 'restore_execute'):
        assert command in translate('process_ui.' + key, code).format(command=command)
    for backend in ('ConPTY', 'POSIX-PTY'):
        assert backend in translate('process_ui.pty_active', code).format(backend=backend)


@pytest.mark.parametrize('code', LANGUAGES)
def test_continuation_and_external_prompt_routing(code):
    tab = host(code)
    tab.output_contains_password_prompt = Mock(return_value=False)
    tab.output_ends_with_shell_prompt = Mock(return_value=False)
    tab.output_ends_with_continuation_prompt = Mock(return_value=True)
    tab.terminal_output_text_for_state_checks = lambda: '> '
    tab.activate_interaction_prompt_mode = Mock()
    tab.compact_interactive_prompt_text = lambda s: s.strip()
    tab.output_line_looks_like_progress = Mock(return_value=False)
    tab.interactive_prompt_patterns = lambda: [re.compile(r'\?$')]
    method('update_command_completion_state_from_output')(tab)
    prompt = translate('process_ui.continuation', code)
    tab.activate_interaction_prompt_mode.assert_called_once_with(
        prompt, clear_input=False, status_message=translate('process_ui.continuation_wait', code))
    assert method('extract_interactive_prompt_from_output')(tab, '> ') == prompt
    tab.output_ends_with_continuation_prompt.return_value = False
    external = 'External 日本語 {raw} فارسی?'
    assert method('extract_interactive_prompt_from_output')(tab, external) == external
    cmd_prompt = method('extract_interactive_prompt_from_command')
    assert cmd_prompt(tab, 'read -p "' + external + '" answer') == external
    assert cmd_prompt(tab, 'read answer') == translate('process_ui.command_wait', code)
    assert cmd_prompt(tab, 'echo hello') == ''
    tab.extract_interactive_prompt_from_command = lambda cmd: ''
    tab.command_appears_to_be_running = lambda: True
    tab.activate_interaction_prompt_mode.reset_mock()
    method('refresh_process_input_mode_hint')(tab)
    tab.activate_interaction_prompt_mode.assert_called_once_with(
        translate('process_ui.process_accepts', code), clear_input=False,
        status_message=translate('terminal_ui.process_active', code))
    tab.activate_interaction_prompt_mode.reset_mock()
    tab.password_prompt_active = True
    method('refresh_process_input_mode_hint')(tab)
    tab.activate_interaction_prompt_mode.assert_not_called()
    tab.process.write.assert_not_called()


@pytest.mark.parametrize('code', LANGUAGES)
def test_restore_and_inactive_input_do_not_change_bytes(code):
    tab = host(code)
    tab.shell_type = 'bash'
    tab.normalize_venv_path = lambda value: ''
    tab.process_uses_pty_engine = lambda: False
    tab.is_safe_restore_command = Mock(return_value=False)
    tab.encode_process_input = lambda value: value.encode('utf-8')
    tab.update_working_context_from_shell_command = Mock()
    tab.update_input_prompt_label = Mock()
    tab.reset_interaction_prompt_mode = Mock()
    tab.input_line = Mock()
    timer = Mock()
    restore = method('run_restore_command', QTimer=timer)
    cmd = ". '/tmp/日本語 {raw}/.venv/bin/activate'"
    assert restore(tab, cmd) is False
    tab.output_area.append.assert_called_with('\n[' + translate('process_ui.restore_blocked', code).format(command=cmd) + ']\n')
    tab.process.write.assert_not_called()
    tab.is_safe_restore_command.return_value = True
    tab.process.state.return_value = 0
    assert restore(tab, cmd) is False
    tab.output_area.append.assert_called_with('\n[' + translate('process_ui.restore_inactive', code) + f'] {cmd}\n')
    method('send_interactive_input', QTimer=timer)(tab, 'secret-ish {raw}')
    tab.output_area.append.assert_called_with('\n' + translate('process_ui.input_not_sent', code) + '\n')
    tab.reset_interaction_prompt_mode.assert_called_once_with()
    method('interrupt_current_command')(tab)
    tab.output_area.append.assert_called_with(translate('process_ui.nothing_to_interrupt', code))
    tab.process.write.assert_not_called()
    tab.process.state.return_value = 1
    assert restore(tab, cmd) is True
    tab.process.write.assert_called_once_with(cmd.encode('utf-8') + b'\n')
    tab.update_working_context_from_shell_command.assert_called_once_with(cmd)
    tab.output_area.append.assert_called_with('\n[Restore] ' + translate('process_ui.restore_execute', code).format(command=cmd) + '\n')
    tab.process.write.reset_mock()
    tab.remember_pending_interactive_response_echo = Mock()
    tab.refresh_interaction_prompt_state_after_output = Mock()
    method('send_interactive_input', QTimer=timer)(tab, '日本語 {raw} فارسی')
    tab.process.write.assert_called_once_with('日本語 {raw} فارسی\n'.encode('utf-8'))
    tab.process.write.reset_mock()
    method('send_interactive_input', QTimer=timer)(tab, '')
    tab.process.write.assert_called_once_with(b'\n')


@pytest.mark.parametrize('code', LANGUAGES)
@pytest.mark.parametrize('platform,backend', [('win32', 'ConPTY'), ('linux', 'POSIX-PTY')])
def test_pty_activation_notice(code, platform, backend):
    tab = host(code)
    tab.shell_type = 'bash'
    tab.window.normalize_terminal_engine = lambda engine: engine
    tab.window.should_use_pty_backend = lambda *a, **k: True
    factory = Mock()
    result = method('create_shell_process', PtyTerminalProcess=factory,
                    sys=SimpleNamespace(platform=platform))(tab)
    assert result is factory.return_value
    factory.assert_called_once_with(tab)
    tab.output_area.append.assert_called_once_with('[' + translate('process_ui.pty_active', code).format(backend=backend) + ']\n')


def test_all_process_keys_are_used_and_escape_route_keeps_guard():
    calls = {n.args[0].value for n in ast.walk(CLASS) if isinstance(n, ast.Call)
             and isinstance(n.func, ast.Name) and n.func.id == 'translate'
             and n.args and isinstance(n.args[0], ast.Constant)}
    assert set(PROCESS_KEYS) <= calls
    event = next(n for n in CLASS.body if isinstance(n, ast.FunctionDef) and n.name == 'eventFilter')
    assert any(isinstance(n, ast.Call) and getattr(n.func, 'attr', '') == 'reset_interaction_prompt_mode'
               and n.args and "process_ui.reply_exit" in ast.unparse(n.args[0]) for n in ast.walk(event))
