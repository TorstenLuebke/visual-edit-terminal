"""Check real launch/PTY methods without requiring Qt or changing processes."""
import ast
import builtins
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_cli import parse_launch_arguments, resolve_directory
from shelldeck_i18n import LANGUAGES, translate
from shelldeck_i18n_launch import LAUNCH_KEYS, LAUNCH_ROWS

ROOT = Path(__file__).parent


@lru_cache(maxsize=None)
def source_tree(filename):
    return ast.parse((ROOT / filename).read_text(encoding='utf-8'))


def method(filename, cls, name, **scope):
    path = ROOT / filename
    tree = source_tree(filename)
    owner = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls)
    node = next(n for n in owner.body if isinstance(n, ast.FunctionDef) and n.name == name)
    node.decorator_list = []
    env = dict(translate=translate, **scope)
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(path), 'exec'), env)
    return env[name]


def pty(name, **scope):
    return method('shelldeck_terminal_widget.py', 'PtyTerminalProcess', name, **scope)


def terminal(name, **scope):
    return method('shelldeck_terminal_widget.py', 'ShellDeckTerminalWidget', name, **scope)


@pytest.mark.parametrize('code', LANGUAGES)
def test_cli_diagnostics_preserve_options_and_command_tokens(code):
    assert len(LAUNCH_ROWS[code]) == len(LAUNCH_KEYS) + 1
    assert LAUNCH_ROWS[code][-1] in translate('help.language_body', code)
    for key, text in zip(LAUNCH_KEYS, LAUNCH_ROWS[code][:-1], strict=True):
        assert translate(key, code) == text
        if code != 'de':
            assert text != translate(key, 'de')
    opts = parse_launch_arguments(['--workdir', '--unknown', '-e'], code)
    assert opts.errors == [translate('launch_ui.directory_missing', code).format(opt='--workdir'),
                           translate('launch_ui.command_missing', code).format(opt='-e')]
    assert opts.unknown == ['--unknown']
    assert opts.execute_requested and not opts.execute_command
    tokens = ['echo', '日本語 {raw} فارسی', '--flag', 'two words']
    valid = parse_launch_arguments(['--working-directory', '/tmp/中文', '-e', *tokens], code)
    assert valid.execute_command == tokens and valid.working_directory == '/tmp/中文'
    assert not valid.errors
    # The window receives localized text; invalid arguments never schedule a command.
    fake = SimpleNamespace(ui_language=code, show_status=Mock(), current_terminal=Mock(return_value=None),
                           new_tab=Mock(return_value=None), _schedule_launch_command=Mock())
    apply = method('main.py', 'TerminalWindow', 'apply_launch_options',
                   TerminalTab=type('Tab', (), {}), resolve_directory=resolve_directory)
    apply(fake, opts)
    assert [c.args[0] for c in fake.show_status.call_args_list][:2] == opts.errors
    fake._schedule_launch_command.assert_not_called()


@pytest.mark.parametrize('code', LANGUAGES)
def test_availability_diagnostics_keep_native_details_and_probe_results(code):
    missing = pty('availability_message', sys=SimpleNamespace(platform='linux'),
                  os=SimpleNamespace(name='posix'), Path=lambda _: SimpleNamespace(exists=lambda: False))
    assert missing(code) == translate('launch_ui.posix_missing', code)
    assert '/dev/ptmx' in missing(code) and '/dev/pts' in missing(code)
    available = pty('availability_message', sys=SimpleNamespace(platform='linux'),
                    os=SimpleNamespace(name='posix'), Path=lambda _: SimpleNamespace(exists=lambda: True))
    assert available(code) == ''
    unsupported = pty('availability_message', sys=SimpleNamespace(platform='other'), os=SimpleNamespace(name='other'))
    assert unsupported(code) == translate('launch_ui.pty_unsupported', code)
    raw = 'native {detail} 日本語 فارسی'
    def fake_import(name, *args, **kwargs):
        assert name == 'winpty'
        raise ImportError(raw)
    win = pty('availability_message', sys=SimpleNamespace(platform='win32'),
              __builtins__=dict(vars(builtins), __import__=fake_import))
    assert win(code) == translate('launch_ui.winpty_missing', code).format(error=raw)
    assert 'python -m pip install pywinpty' in win(code) and raw in win(code)


@pytest.mark.parametrize('code', LANGUAGES)
def test_pty_messages_follow_current_host_and_preserve_external_error(code):
    raw = 'native error {raw} 日本語 فارسی'
    host = SimpleNamespace(ui_language='de')
    reader = object()
    process = SimpleNamespace(parent=lambda: SimpleNamespace(window=host), _reader=reader,
                              sender=lambda: reader, _stderr_buffer=bytearray(), _error_string='',
                              readyReadStandardError=Mock(), errorOccurred=Mock(), _running=False, _pty=None)
    language = pty('_message_language')
    process._message_language = lambda: language(process)
    assert process._message_language() == 'de'
    host.ui_language = code
    assert process._message_language() == code
    error = pty('_handle_reader_error', QProcess=SimpleNamespace(ProcessError=SimpleNamespace(UnknownError=9)))
    error(process, raw)
    assert process._error_string == raw
    assert process._stderr_buffer.decode() == '\n[' + translate('launch_ui.pty_error', code) + '] ' + raw + '\n'
    process.errorOccurred.emit.assert_called_once_with(9)
    process.sender = lambda: object()
    before = bytes(process._stderr_buffer)
    error(process, 'stale')
    assert bytes(process._stderr_buffer) == before
    process.sender = lambda: reader
    error(process, '')
    assert process._error_string == translate('launch_ui.pty_unknown', code)
    for name in ('write', 'write_bracketed_paste'):
        assert pty(name)(process, b'not sent') == -1
        assert process._error_string == translate('launch_ui.pty_inactive', code)
    # Missing command still emits FailedToStart and never spawns a child.
    process._clear_posix_input = Mock()
    process.availability_message = Mock(return_value='')
    process._command_line = Mock(return_value='')
    timer = Mock()
    pty('start', QTimer=timer, QProcess=SimpleNamespace(ProcessError=SimpleNamespace(FailedToStart=4)))(process, '')
    process.availability_message.assert_called_once_with(code)
    assert not process._running
    assert process._error_string == translate('launch_ui.pty_command_missing', code)
    timer.singleShot.call_args.args[1]()
    process.errorOccurred.emit.assert_called_with(4)


@pytest.mark.parametrize('code', LANGUAGES)
def test_shell_error_and_exit_keep_task_status_and_native_detail(code):
    raw = 'external {error} 日本語 فارسی'
    tab = SimpleNamespace(window=SimpleNamespace(ui_language=code), sender=lambda: None,
                          process=SimpleNamespace(errorString=lambda: raw),
                          set_client_mode=Mock(), finish_active_command_task=Mock(), queue_terminal_output=Mock())
    error = terminal('handle_process_error')
    error(tab, 1)
    tab.queue_terminal_output.assert_called_once_with('\n' + translate('launch_ui.shell_start_failed', code).format(error=raw))
    tab.sender = lambda: object()
    error(tab, 1)
    assert tab.queue_terminal_output.call_count == 1
    for exit_code, status in ((0, 'erfolgreich'), (17, 'Fehler'), (-11, 'Fehler')):
        terminal('_finalize_shell_process_finished')(tab, exit_code)
        tab.finish_active_command_task.assert_called_with(status=status, exit_code=exit_code)
        tab.queue_terminal_output.assert_called_with('\n' + translate('launch_ui.process_exit', code).format(code=exit_code))
    assert tab.set_client_mode.call_count == 4


@pytest.mark.parametrize('code', LANGUAGES)
def test_batch_loss_warning_does_not_change_exit_or_shell_state(code):
    import codecs
    process = object()
    tab = SimpleNamespace(window=SimpleNamespace(ui_language=code), process=process,
                          _shell_generation=2, _qprocess_output_paused=False, _qprocess_deferred_finish=(process, 2, 17),
                          _qprocess_buffered_bytes=lambda *_: 0,
                          _qprocess_decoders={s: codecs.getincrementaldecoder('utf-8')('replace')
                                              for s in ('stdout', 'stderr')},
                          _qprocess_bash_batch=True, _awaiting_command_completion=True,
                          interaction_prompt_active=True, _batch_shell_lost_state=False,
                          queue_terminal_output=Mock(), _finalize_shell_process_finished=Mock())
    terminal('_complete_qprocess_finish_if_drained')(tab)
    assert tab._qprocess_deferred_finish is None
    assert tab._batch_shell_lost_state and not tab._awaiting_command_completion and not tab.interaction_prompt_active
    tab.queue_terminal_output.assert_called_once_with('\n[ShellDeck] ' + translate('launch_ui.batch_lost', code) + '\n')
    tab._finalize_shell_process_finished.assert_called_once_with(17)


def test_main_uses_saved_window_language_and_original_argument_snapshot():
    tree = source_tree('main.py')
    main = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'main')
    calls = [n for n in ast.walk(main) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
    parse = next(n for n in calls if n.func.id == 'parse_launch_arguments')
    qt = next(n for n in calls if n.func.id == 'QApplication')
    window = next(n for n in calls if n.func.id == 'TerminalWindow')
    assert qt.lineno < window.lineno < parse.lineno
    assert [ast.unparse(arg) for arg in parse.args] == ['launch_args', 'w.ui_language']
    snapshot = next(n for n in main.body if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == 'launch_args')
    assert snapshot.lineno < qt.lineno and ast.unparse(snapshot.value) == 'list(argv[1:])'


@pytest.mark.parametrize('code', LANGUAGES)
def test_dead_batch_input_notice_is_localized_without_sending_or_changing_state(code):
    process = Mock()
    tab = SimpleNamespace(window=SimpleNamespace(ui_language=code), process=process,
                          _qprocess_bash_batch=True, _batch_shell_lost_state=True,
                          queue_terminal_output=Mock(), restart_shell=Mock(),
                          update_working_context_from_shell_command=Mock())
    terminal('write_shell_command')(tab, 'printf "日本語 فارسی"')
    tab.queue_terminal_output.assert_called_once_with('\n[ShellDeck] ' + translate('launch_ui.batch_lost', code) + '\n')
    process.write.assert_not_called()
    tab.restart_shell.assert_not_called()
    tab.update_working_context_from_shell_command.assert_not_called()
    assert tab._batch_shell_lost_state is True
