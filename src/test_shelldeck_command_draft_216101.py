import pytest
from shelldeck_command_draft import (DraftError, MAX_DRAFT_BYTES, MAX_SUBMIT_BYTES,
                                     load_draft, normalize_draft, save_draft, submission_text)


def test_exact_multiline_quoting_and_unicode():
    text = '  printf "%s\\n" "日本語 سلام"  \n\t# comment\n\n'
    assert submission_text(text) == text
    assert submission_text(text, 'cd /tmp\nexport X=1') == 'cd /tmp\nexport X=1\n' + text
    assert submission_text(text, 'cd /tmp\n') == 'cd /tmp\n' + text
    assert submission_text(text, '  ') == text


@pytest.mark.parametrize('bad', ['\0', '\x1b', '\x03', '\x7f', '\x9b', '\u2028', '\u2029', '\ud800'])
def test_control_text_rejected(bad):
    with pytest.raises(DraftError):
        submission_text('echo ' + bad)


@pytest.mark.parametrize('text', ['', ' \t\n'])
def test_empty_draft_never_runs_even_with_prefix(text):
    with pytest.raises(DraftError, match='shell_diag.empty'):
        submission_text(text, 'echo prefix')


def test_limits_are_utf8_bytes():
    with pytest.raises(DraftError):
        submission_text('日' * (MAX_SUBMIT_BYTES // 3 + 1))
    with pytest.raises(DraftError):
        normalize_draft('x' * (MAX_DRAFT_BYTES + 1))


def test_explicit_file_roundtrip_and_lf(tmp_path):
    path = tmp_path / 'draft.txt'
    assert not path.exists()
    save_draft(path, '  echo "سلام"\r\n\r\n')
    assert path.read_bytes() == '  echo "سلام"\n\n'.encode()
    assert load_draft(path) == '  echo "سلام"\n\n'
    save_draft(path, 'new\n')
    assert load_draft(path) == 'new\n'
    assert list(tmp_path.iterdir()) == [path]


def test_failed_save_preserves_previous_file(tmp_path):
    path = tmp_path / 'draft.txt'
    save_draft(path, 'old')
    with pytest.raises(DraftError):
        save_draft(path, '\0')
    assert load_draft(path) == 'old'


def test_autosave_is_opt_in_and_per_instance(tmp_path):
    from shelldeck_command_draft import DraftAutosave
    first, second = DraftAutosave(), DraftAutosave()
    path = tmp_path / 'draft.txt'
    assert not first.flush('not saved')
    assert not path.exists()
    first.enable(path, 'echo 日本語\n')
    assert first.flush('echo سلام\n\n')
    assert not first.flush('echo سلام\n\n')
    assert not second.flush('different tab')
    first.disable()
    assert not first.flush('after disable')
    assert path.read_text() == 'echo سلام\n\n'


@pytest.mark.parametrize('change', ['external', 'removed', 'symlink'])
def test_autosave_conflict_never_overwrites(tmp_path, change):
    from shelldeck_command_draft import DraftAutosave
    path = tmp_path / 'draft.txt'
    auto = DraftAutosave()
    auto.enable(path, 'original')
    if change == 'external':
        path.write_text('external change')
    elif change == 'removed':
        path.unlink()
    else:
        other = tmp_path / 'other.txt'
        other.write_text('external change')
        path.unlink()
        try:
            path.symlink_to(other)
        except OSError:
            pytest.skip('symlink not available')
    with pytest.raises(DraftError, match='editor.autosave_conflict'):
        auto.flush('new editor content')
    assert auto.saved == 'original'
    if change == 'removed':
        assert not path.exists()
    else:
        assert path.read_text() == 'external change'


def test_autosave_invalid_text_preserves_file(tmp_path):
    from shelldeck_command_draft import DraftAutosave
    auto = DraftAutosave()
    path = tmp_path / 'draft.txt'
    auto.enable(path, 'safe')
    with pytest.raises(DraftError, match='editor.invalid'):
        auto.flush('bad\0')
    assert path.read_text() == 'safe'
    assert auto.saved == 'safe'
