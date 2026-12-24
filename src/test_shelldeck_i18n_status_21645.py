"""Localization of status messages without changing shell or tab operations."""
import ast
import sys
from pathlib import Path
from string import Formatter
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate
from shelldeck_i18n_status import STATUS_KEYS, STATUS_ROWS
from test_shelldeck_i18n_21628 import _method
from test_shelldeck_i18n_ai_21642 import _tab_method


def _fields(s):
    return sorted(f for _, f, _, _ in Formatter().parse(s) if f is not None)


@pytest.mark.parametrize('code', LANGUAGES)
def test_status_catalog_preserves_fields_and_technical_terms(code):
    assert set(STATUS_ROWS) == set(LANGUAGES)
    assert len(STATUS_KEYS) == len(set(STATUS_KEYS)) == 65
    raw = STATUS_ROWS[code]
    for key, de, text in zip(STATUS_KEYS, STATUS_ROWS['de'], raw, strict=True):
        assert text.strip() and _fields(text) == _fields(de)
        if key.startswith('help.'):
            assert text in CATALOGS[code]['help.language_body']
        else:
            assert translate(key, code) == text
    assert 'pip install pyte' in translate('status.vt_requires', code)
    assert 'cargo build --release' in translate('status.shell_missing', code)
    assert 'rust/shelldeck-shell' in translate('status.shell_build_help', code)
    assert 'SIGINT' in translate('status.sigint_sent', code)
    assert 'SIGTSTP' in translate('status.signal_pause', code)
    assert 'Bash' in translate('status.bash_restart_consent', code)
    assert '\n\n' in translate('status.bash_restart_consent', code)
    assert translate('status.bash_restarted_log', code).endswith('\n')
    raw_command = 'echo "${HOME}/你好 {name}"'
    assert raw_command in translate('status.relaunch_block', code).format(command=raw_command)


@pytest.mark.parametrize('code', LANGUAGES)
def test_precommand_and_layout_use_same_settings_and_localized_feedback(code):
    status = Mock()
    host = SimpleNamespace(ui_language=code, pre_command_enabled=False,
                           active_pre_command_text=Mock(return_value=''), save_settings=Mock(),
                           update_pre_command_ui=Mock(), apply_view_layout=Mock(), show_status=status)
    enable = _method('set_pre_command_enabled', {'translate': translate})
    enable(host, True)
    assert host.pre_command_enabled is True
    status.assert_called_with(translate('status.pre_empty', code))
    enable(host, False)
    assert host.pre_command_enabled is False
    status.assert_called_with(translate('status.pre_disabled', code))
    host.active_pre_command_text.return_value = 'clear; echo "${HOME}"'
    enable(host, True)
    status.assert_called_with(translate('status.pre_enabled', code))
    assert host.active_pre_command_text.return_value == 'clear; echo "${HOME}"'
    bar = _method('set_pre_command_bar_visible', {'translate': translate})
    bar(host, True)
    assert host.pre_command_visible
    status.assert_called_with(translate('status.bar_shown', code))
    bar(host, False)
    assert not host.pre_command_visible
    status.assert_called_with(translate('status.bar_hidden', code))
    layout = _method('set_view_layout_mode', {'translate': translate})
    for mode in ('single', 'horizontal', 'vertical', 'quad', 'invalid'):
        layout(host, mode, move_tabs=False)
        expected = 'single' if mode == 'invalid' else mode
        assert host.view_layout_mode == expected
        host.apply_view_layout.assert_called_with(move_tabs=False)
        status.assert_called_with(translate('status.layout_active', code).format(view=translate('view.' + expected, code)))
    pane_label = _method('logical_pane_label', {'translate': translate})
    assert pane_label(host, 'top_right') == translate('view.top_right', code)
    assert pane_label(host, 'detached') == translate('view.detached_label', code)
    assert pane_label(host, 'unknown') == 'unknown'


@pytest.mark.parametrize('code', ('de', 'en', 'ar', 'fa', 'zh', 'tr'))
def test_folder_and_backend_status_preserve_user_values(code):
    path = '/tmp/我的项目 {path}'
    tab = SimpleNamespace(refresh_current_working_directory=Mock(return_value=path))
    status = Mock()
    host = SimpleNamespace(ui_language=code, current_terminal=lambda: tab,
                           statusBar=lambda: SimpleNamespace(showMessage=status), save_settings=Mock())
    _method('update_current_tab_directory', {'TerminalTab': SimpleNamespace, 'translate': translate})(host)
    status.assert_called_once_with(translate('status.folder_saved', code).format(path=path))
    host.save_settings.assert_called_once_with()
    window = SimpleNamespace(ui_language=code, shell_backend_label=lambda *_: 'Bash',
                             terminal_engine_label_for_process=lambda *_: 'POSIX-PTY',
                             update_tab_title=Mock(), statusBar=lambda: SimpleNamespace(showMessage=status))
    term = SimpleNamespace(window=window, custom_title='项目 {name}', shell_type='bash', process=object())
    _tab_method('display_shell_status')(term)
    assert term.title == '项目 {name}'
    status.assert_called_with(translate('status.backend', code).format(backend='Bash', engine='POSIX-PTY'))
    engine = _method('terminal_engine_label', {'translate': translate, 'sys': SimpleNamespace(platform='linux')})
    assert engine(host, 'auto') == translate('toolbar.engine_auto', code)
    assert engine(host, 'qprocess') == translate('toolbar.engine_qprocess', code)
    assert engine(host, 'pty') == 'POSIX-PTY'
    engine = _method('terminal_engine_label', {'translate': translate, 'sys': SimpleNamespace(platform='win32')})
    assert engine(host, 'pty') == 'ConPTY'


@pytest.mark.parametrize('code', ('de', 'en', 'ar', 'fa', 'zh', 'tr'))
def test_restart_consent_is_localized_and_no_action_without_yes(code, monkeypatch):
    question = Mock(return_value=False)
    monkeypatch.setitem(sys.modules, 'shelldeck_i18n_dialogs', SimpleNamespace(localized_question=question))
    host = SimpleNamespace(ui_language=code, show_status=Mock())
    tab = SimpleNamespace(window=host, _batch_shell_lost_state=True, process=object(),
                          process_is_running=Mock(return_value=True), restart_shell=Mock(), queue_terminal_output=Mock())
    restart = _tab_method('restart_lost_batch_shell')
    assert restart(tab) is False
    host.show_status.assert_called_with(translate('status.restart_blocked', code))
    question.assert_not_called()
    tab.restart_shell.assert_not_called()
    tab.process_is_running.return_value = False
    assert restart(tab) is False
    question.assert_called_once_with(tab, translate('status.bash_restart_title', code),
                                     translate('status.bash_restart_consent', code), code, default_no=True)
    tab.restart_shell.assert_not_called()
    tab.queue_terminal_output.assert_not_called()
    question.return_value = True
    assert restart(tab) is True
    tab.restart_shell.assert_called_once_with()
    tab.queue_terminal_output.assert_called_once_with(translate('status.bash_restarted_log', code))
    host.show_status.assert_called_with(translate('status.restart_done', code))


def test_direct_status_calls_have_no_untranslated_literals():
    # Indirect messages and external error details are deliberately NOT translated
    # by scanning runtime strings. Only literal message arguments are covered here.
    for filename in ('main.py', 'shelldeck_terminal_widget.py', 'shelldeck_terminal_grid.py'):
        source = Path(__file__).with_name(filename).read_text(encoding='utf-8')
        for n in ast.walk(ast.parse(source)):
            if not isinstance(n, ast.Call) or not n.args:
                continue
            name = getattr(n.func, 'attr', getattr(n.func, 'id', ''))
            if name not in {'show_status', 'showMessage'}:
                continue
            arg = n.args[0]
            text = ast.get_source_segment(source, arg)
            if isinstance(arg, ast.Name) or text == 'str(message or "")':
                continue
            assert 'translate(' in text, (filename, n.lineno, text)
            assert not isinstance(arg, (ast.Constant, ast.JoinedStr)), (filename, n.lineno)


def test_signal_labels_do_not_change_control_bytes():
    source = Path(__file__).with_name('shelldeck_terminal_widget.py').read_text(encoding='utf-8')
    tree = ast.parse(source)
    method = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef) and n.name == 'show_terminal_context_menu')
    signals = [n.args[0].value for n in ast.walk(method) if isinstance(n, ast.Call)
               and getattr(n.func, 'attr', '') == 'send_control_character'
               and isinstance(n.args[0], ast.Constant)]
    assert set(signals) == {b'\x03', b'\x1a', b'\x04', b'\x1c'}
