from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
import shelldeck_editor_dispatch as module
from shelldeck_editor_dispatch import EditorDispatch, INSERT_KEY, ACCEPT_KEY


@pytest.fixture
def tab(tmp_path, monkeypatch):
    monkeypatch.setattr(module, 'readline_ready', lambda tab, process: True)
    monkeypatch.setattr(module, 'posix_supported', lambda: True)
    request = tmp_path / 'request'
    request.write_bytes(b'')
    request.with_name('request_editor_ready').write_text('ready')
    ack = tmp_path / 'ack'
    ack.write_bytes(b'')
    process = SimpleNamespace(write=Mock(side_effect=len))
    return SimpleNamespace(process=process, process_is_running=lambda p: p is process,
        real_terminal_active=True, shell_type='bash', _vt_grid_at_empty_bash_prompt=lambda: True,
        _shelldeck_grid_quick_command_file=str(request), _shelldeck_grid_quick_ack_file=str(ack),
        input_line=SimpleNamespace(toPlainText=lambda: '', isVisible=lambda: True, setPlainText=Mock()),
        inline_mode_active=lambda: False, visible_output_waits_for_password=lambda: False,
        visible_output_waits_for_interaction=lambda: False, command_appears_to_be_running=lambda: False)


def acknowledge(dispatch, word):
    dispatch.ack.write_text(word + ':' + dispatch.token)


def test_stage_never_accepts(tab):
    dispatch = EditorDispatch(tab)
    assert dispatch.start('echo one\necho two\n') is None
    assert dispatch.path.read_bytes().endswith(b'echo one\necho two\n')
    acknowledge(dispatch, 'ready')
    assert dispatch.poll() == 'editor.staged'
    tab.process.write.assert_called_once_with(INSERT_KEY)
    assert not dispatch.pending


def test_execution_requires_two_acknowledgements(tab):
    dispatch = EditorDispatch(tab)
    assert dispatch.start('echo one\necho two', run=True, prefix='export X=1') is None
    assert dispatch.poll() is None
    acknowledge(dispatch, 'ready')
    assert dispatch.poll() is None
    assert dispatch.path.read_bytes().endswith(b'editor-verify\nexport X=1\necho one\necho two')
    assert dispatch.poll() is None
    acknowledge(dispatch, 'verified')
    assert dispatch.poll() == 'editor.submitted'
    assert [call.args[0] for call in tab.process.write.call_args_list] == [INSERT_KEY, INSERT_KEY, ACCEPT_KEY]


@pytest.mark.parametrize('attr', ['password_prompt_active', 'interaction_prompt_active', 'client_mode_active', '_bash_completion_pending', '_terminal_cleaned_up'])
def test_busy_blocks_all_writes(tab, attr):
    setattr(tab, attr, True)
    assert EditorDispatch(tab).start('echo one', run=True) == 'editor.busy'
    tab.process.write.assert_not_called()


def test_nonempty_existing_input_blocked(tab):
    tab.input_line.toPlainText = lambda: ' '
    assert EditorDispatch(tab).start('echo one', run=True) == 'editor.busy'
    tab.process.write.assert_not_called()


def test_non_bash_does_not_send_raw_multiline(tab):
    tab.shell_type = 'pwsh'
    assert EditorDispatch(tab).start('one\ntwo', run=True) == 'editor.unsupported'
    tab.process.write.assert_not_called()


def test_classic_preparation_does_not_send(tab):
    tab.real_terminal_active = False
    dispatch = EditorDispatch(tab)
    assert dispatch.start('one\ntwo\n') == 'editor.staged'
    tab.input_line.setPlainText.assert_called_once_with('one\ntwo\n')
    assert dispatch.start('one\ntwo', run=True) == 'editor.unsupported'
    tab.process.write.assert_not_called()


@pytest.mark.parametrize('reason', ['busy', 'timeout', 'generation', 'cancel', 'not_idle'])
def test_no_accept_if_verification_interrupted(tab, monkeypatch, reason):
    dispatch = EditorDispatch(tab)
    assert dispatch.start('echo run', run=True) is None
    acknowledge(dispatch, 'ready')
    assert dispatch.poll() is None
    if reason == 'busy':
        acknowledge(dispatch, 'busy')
    elif reason == 'timeout':
        dispatch.deadline = 0
    elif reason == 'generation':
        tab._shell_generation = 1
    elif reason == 'cancel':
        assert dispatch.cancel() == 'editor.cancelled'
    elif reason == 'not_idle':
        acknowledge(dispatch, 'verified')
        monkeypatch.setattr(module, 'readline_ready', lambda *args: False)
        assert dispatch.poll() is None
        dispatch.deadline = 0
    dispatch.poll()
    assert not dispatch.pending
    assert ACCEPT_KEY not in [call.args[0] for call in tab.process.write.call_args_list]


def test_no_second_dispatch_while_pending(tab):
    dispatch = EditorDispatch(tab)
    assert dispatch.start('echo one', run=True) is None
    assert EditorDispatch(tab).start('echo two', run=True) == 'editor.pending'
    assert dispatch.cancel() == 'editor.cancelled'
    assert Path(tab._shelldeck_grid_quick_command_file).read_bytes() == b''


@pytest.mark.parametrize('shell', ['zsh', 'fish', 'pwsh', 'powershell', 'cmd', 'sh'])
@pytest.mark.parametrize('run', [False, True])
def test_unverified_native_shells_never_receive_automatic_editor_input(tab, shell, run):
    tab.shell_type = shell
    assert EditorDispatch(tab).start('echo one\necho two', run=run) == 'editor.unsupported'
    tab.process.write.assert_not_called()


@pytest.mark.parametrize('busy_probe', ['command_appears_to_be_running',
                                       'visible_output_waits_for_password',
                                       'visible_output_waits_for_interaction'])
def test_editor_rechecks_busy_before_accept(tab, busy_probe):
    dispatch = EditorDispatch(tab)
    assert dispatch.start('echo one', run=True) is None
    acknowledge(dispatch, 'ready')
    assert dispatch.poll() is None
    setattr(tab, busy_probe, lambda: True)
    acknowledge(dispatch, 'verified')
    assert dispatch.poll() == 'editor.cancelled'
    assert ACCEPT_KEY not in [call.args[0] for call in tab.process.write.call_args_list]
