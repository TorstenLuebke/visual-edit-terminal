"""Real Bash/PTY: preparation, verification and explicit accept are distinct."""
import os
import shutil
import pytest
import test_shelldeck_quick_command_same_tab_294 as harness


@pytest.fixture
def bash_editor():
    if os.name != 'posix' or not shutil.which('bash'):
        pytest.skip('POSIX Bash required')
    case = harness.ReadlineSameTabTests('test_source_cd_and_export_persist_in_same_process')
    case.setUp()
    try:
        yield case
    finally:
        case.tearDown()


def request(case, mode, text):
    token = 'b' * 24
    case.ack.write_text('')
    case.quick.write_bytes((token + '\n' + mode + '\n' + text).encode('utf-8'))
    os.write(case.fd, b'\x18\x07')
    return token


def test_stage_exact_multiline_then_verify_and_execute(bash_editor):
    case = bash_editor
    assert case.quick.with_name(case.quick.name + '_editor_ready').read_text() == 'ready'
    # The prefix must not run when staging or when using the private accept.
    case.prefix.write_text('EDITOR_PREFIX=unexpected')
    text = 'EDITOR_VALUE="日本語 سلام"\n  printf "RESULT:%s:%s\\n" "$EDITOR_VALUE" "${EDITOR_PREFIX-unset}"\n\n'
    token = request(case, 'editor-insert', text)
    case.wait_ack('ready:' + token)
    # Wrong complete text must be rejected, including a lost final LF.
    token = request(case, 'editor-verify', text.rstrip('\n'))
    case.wait_ack('busy:' + token)
    token = request(case, 'editor-verify', text)
    case.wait_ack('verified:' + token)
    # Only now accept. The expected value does not appear literally in the draft.
    os.write(case.fd, b'\x18\x1e')
    case.until('RESULT:日本語 سلام:unset'.encode())
    case.until(b' \x1b[0m')


def test_refuses_overwrite_of_typed_line(bash_editor):
    case = bash_editor
    os.write(case.fd, b'echo original')
    case.until(b'echo original')
    token = request(case, 'editor-insert', 'echo replacement')
    case.wait_ack('busy:' + token)
    token = request(case, 'editor-verify', 'echo original')
    case.wait_ack('verified:' + token)


def test_cancelled_stage_is_not_executed(bash_editor):
    case = bash_editor
    text = 'EDITOR_CANCELLED=executed'
    token = request(case, 'editor-insert', text)
    case.wait_ack('ready:' + token)
    os.write(case.fd, b'\x03')
    case.until(b'^C')
    case.until(b' \x1b[0m')
    token = request(case, 'editor-insert', 'printf "CANCEL:%s\\n" "${EDITOR_CANCELLED-unset}"')
    case.wait_ack('ready:' + token)
    os.write(case.fd, b'\x18\x1e')
    case.until(b'CANCEL:unset')


def test_multiline_prefix_and_heredoc_in_same_shell(bash_editor):
    from shelldeck_command_draft import submission_text
    case = bash_editor
    text = submission_text('EDITOR_TEXT=$(cat <<\'EOF\'\n  quoted $HOME\nEOF\n)\nprintf "<%s>|%s\\n" "$EDITOR_TEXT" "$EDITOR_PREFIX"', 'EDITOR_PREFIX=chosen')
    token = request(case, 'editor-insert', text)
    case.wait_ack('ready:' + token)
    token = request(case, 'editor-verify', text)
    case.wait_ack('verified:' + token)
    os.write(case.fd, b'\x18\x1e')
    case.until(b'<  quoted $HOME>|chosen')


def test_dispatch_to_real_readline_without_qt(bash_editor):
    """Use the production dispatcher with real foreground/tty and protocol checks."""
    from types import SimpleNamespace
    import time
    from shelldeck_editor_dispatch import EditorDispatch
    from shelldeck_bash_click import posix_readline_idle
    case = bash_editor
    deadline = time.monotonic() + 2
    while not posix_readline_idle(case.pid, case.fd) and time.monotonic() < deadline:
        time.sleep(.01)
    assert posix_readline_idle(case.pid, case.fd)
    writes = []
    def write(payload):
        writes.append(payload)
        return os.write(case.fd, payload)
    process = SimpleNamespace(_pty=SimpleNamespace(pid=case.pid, fd=case.fd), write=write)
    model = SimpleNamespace(screen=SimpleNamespace(), cursor={'hidden': False},
                            in_alternate_screen=lambda: False, bracketed_paste=lambda: True,
                            sgr_mouse_tracking_level=lambda: 0)
    tab = SimpleNamespace(process=process, process_is_running=lambda p: p is process,
        real_terminal_active=True, process_uses_pty_engine=lambda: True,
        shell_type='bash', _vt_grid_at_empty_bash_prompt=lambda: True,
        _shelldeck_grid_quick_command_file=str(case.quick), _shelldeck_grid_quick_ack_file=str(case.ack),
        terminal_grid=SimpleNamespace(_model=model), input_line=SimpleNamespace(toPlainText=lambda: ''),
        inline_mode_active=lambda: False, visible_output_waits_for_password=lambda: False,
        visible_output_waits_for_interaction=lambda: False, command_appears_to_be_running=lambda: False)
    dispatch = EditorDispatch(tab)
    text = 'EDITOR_CHECK="日本語"\nprintf "CHECK:%s:%s\\n" "$EDITOR_CHECK" "$EDITOR_PREFIX"\n'
    assert dispatch.start(text, run=True, prefix='EDITOR_PREFIX=chosen') is None
    result = None
    while dispatch.pending and result is None:
        result = dispatch.poll()
        time.sleep(.01)
    assert result == 'editor.submitted'
    assert writes == [b'\x18\x07', b'\x18\x07', b'\x18\x1e']
    case.until('CHECK:日本語:chosen'.encode())
    case.until(b' \x1b[0m')
    # Now an external foreground job is live: no private key may be sent.
    os.write(case.fd, b'sleep 20\r')
    deadline = time.monotonic() + 2
    while posix_readline_idle(case.pid, case.fd) and time.monotonic() < deadline:
        time.sleep(.01)
    assert not posix_readline_idle(case.pid, case.fd)
    writes.clear()
    assert dispatch.start('echo no', run=True) == 'editor.busy'
    assert not writes
    os.write(case.fd, b'\x03')
    case.until(b' \x1b[0m')
