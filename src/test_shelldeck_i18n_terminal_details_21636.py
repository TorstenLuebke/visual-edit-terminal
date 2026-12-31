"""All languages use the same terminal callbacks and fail-closed shell guards."""
import ast
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate
from shelldeck_i18n_terminal_details import DETAIL_KEYS, DETAIL_ROWS, DIAG_KEYS, DIAG_ROWS
from test_shelldeck_i18n_context_21633 import host_for, method, COMMAND, TASK
from test_shelldeck_i18n_terminal_21632 import _terminal_method


def terminal_method(name, **extra):
    return _terminal_method('shelldeck_terminal_widget.py', 'ShellDeckTerminalWidget',
                            name, dict(translate=translate, Path=Path, **extra))


@pytest.mark.parametrize('code', LANGUAGES)
def test_catalog_and_all_detailed_tooltips(code):
    assert len(DETAIL_KEYS) == 31 and len(DIAG_KEYS) == 32
    assert set(DETAIL_ROWS) == set(DIAG_ROWS) == set(LANGUAGES)
    for keys, rows in ((DETAIL_KEYS, DETAIL_ROWS), (DIAG_KEYS, DIAG_ROWS)):
        assert len(rows[code]) == len(keys)
        for key, text, german in zip(keys, rows[code], rows['de']):
            assert text.strip()
            if code != 'de':
                assert text != german, (code, key)
            if key.startswith('help.'):
                assert text in CATALOGS[code]['help.language_body']
            else:
                assert translate(key, code) == text
            for literal in ('Markdown', 'Ollama', 'Ctrl+Shift+E', 'Return/Enter', 'Bash', 'Readline', 'ShellDeck', '4.4'):
                if literal in german:
                    assert literal in text, (code, key, literal)
    clipboard = SimpleNamespace(text=lambda: COMMAND, setText=Mock())
    host = host_for(code)
    classic = method('show_terminal_context_menu', clipboard)
    host.sender = lambda: host.output_area
    classic(host, 1)
    menu = host.last_menu
    for index, key in zip((0, 1, *range(3, 16)), DETAIL_KEYS[:15]):
        assert menu.actions[index + 1].tooltip == translate(key, code)
    assert menu.submenus[0][1].actions[0].tooltip == translate('terminal.tip_send_enter', code)
    assert menu.actions[-1].tooltip == translate('terminal.tip_pure', code)
    host.sender = lambda: host.input_line
    classic(host, 2)
    menu = host.last_menu
    for index, key in zip((0, 1, 3, 4), DETAIL_KEYS[15:19]):
        assert menu.actions[index + 1].tooltip == translate(key, code)
    method('show_command_task_context_menu', clipboard)(host, 3)
    for index, key in zip((0, *range(5, 13)), DETAIL_KEYS[21:30]):
        assert host.last_menu.actions[index].tooltip == translate(key, code)
    assert host.command_tasks == [TASK]
    host.rerun_command_task.assert_not_called()
    host.paste_and_execute_command.assert_not_called()
    clipboard.setText.assert_not_called()


@pytest.mark.parametrize('code', LANGUAGES)
def test_rejected_shell_transfer_and_ack_keep_input_untouched(code, tmp_path):
    window = SimpleNamespace(ui_language=code, show_status=Mock())
    process = SimpleNamespace(write=Mock(), state=lambda: 1)
    host = SimpleNamespace(window=window, process=process,
                           shell_type='bash', _shell_generation=1,
                           input_line=SimpleNamespace(toPlainText=lambda: '', setPlainText=Mock()),
                           visible_output_waits_for_password=lambda: False,
                           visible_output_waits_for_interaction=lambda: False,
                           command_appears_to_be_running=lambda: False,
                           inline_mode_active=lambda: False,
                           execute_command=Mock(),
                           _vt_grid_at_empty_native_prompt=lambda: False)
    dispatch = terminal_method('execute_saved_shell_command', QProcess=SimpleNamespace(ProcessState=SimpleNamespace(Running=1)))
    for attr, value, key in (('client_mode_active', True, 'client'),
                             ('password_prompt_active', True, 'password'),
                             ('interaction_prompt_active', True, 'interaction'),
                             ('_terminal_cleaned_up', True, 'closed')):
        setattr(host, attr, value)
        assert dispatch(host, COMMAND) == (False, translate('shell_diag.' + key, code))
        setattr(host, attr, False)
    assert dispatch(host, '') == (False, translate('shell_diag.empty', code))
    host.input_line.toPlainText = lambda: COMMAND
    assert dispatch(host, 'pwd') == (False, translate('shell_diag.prepared', code))
    host.input_line.toPlainText = lambda: ''
    native = terminal_method('_run_quick_command_in_current_native_vt')
    assert native(host, COMMAND, False) == (False, translate('shell_diag.native_prompt', code))
    host._vt_grid_at_empty_native_prompt = lambda: True
    assert native(host, 'pwd\x00', False) == (False, translate('shell_diag.native_control', code))
    bash = terminal_method('_run_quick_command_in_current_vt_bash')
    assert bash(host, COMMAND, False) == (False, translate('shell_diag.bridge_unavailable', code))
    ack_path = tmp_path / 'ack'
    host._shelldeck_grid_quick_ack_file = str(ack_path)
    ack = terminal_method('_quick_command_ack_check')
    for text, key in (('busy:token', 'ack_busy'), ('', 'ack_timeout')):
        ack_path.write_text(text, encoding='ascii')
        host._shelldeck_grid_quick_pending = 'token'
        ack(host, 'token', process, 1, attempt=80)
        assert host._shelldeck_grid_quick_pending is None
        window.show_status.assert_called_with(translate('shell_diag.' + key, code))
    cursor_status = terminal_method('_bash_click_status')
    for key in DIAG_KEYS[:6]:
        cursor_status(host, key)
        window.show_status.assert_called_with(translate(key, code))
    # No write or execute even after a timeout, mismatch or occupied input.
    process.write.assert_not_called()
    host.execute_command.assert_not_called()
    host.input_line.setPlainText.assert_not_called()


def test_every_diagnostic_key_is_used_and_remaining_menu_tooltips_are_localized():
    folder = Path(__file__).parent
    tree = ast.parse((folder / 'shelldeck_terminal_widget.py').read_text(encoding='utf-8'))
    functions = {n.name: n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    for name in ('show_terminal_context_menu', 'show_command_task_context_menu'):
        for n in ast.walk(functions[name]):
            if isinstance(n, ast.Call) and getattr(n.func, 'attr', '') == 'setToolTip':
                assert isinstance(n.args[0], ast.Call) and n.args[0].func.id == 'translate'
    sources = '\n'.join((folder / name).read_text(encoding='utf-8') for name in
                        ('shelldeck_terminal_widget.py', 'shelldeck_terminal_grid.py'))
    assert all(f'"{key}"' in sources for key in (*DETAIL_KEYS[:-1], *DIAG_KEYS[:-1]))
