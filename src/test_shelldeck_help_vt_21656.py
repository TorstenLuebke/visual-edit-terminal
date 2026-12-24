"""Complete handbook coverage and faithful VT/diagnostic technical details."""
from dataclasses import replace
from pathlib import Path
import ast
import re
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_help_center import topics_from_plain_help, search_topics, topic_html
from shelldeck_help_locale import CHAPTERS, help_label, localized_topics, source_digest
from shelldeck_help_translations_vt import VT_CHAPTERS
from shelldeck_i18n import LANGUAGES, translate
from shelldeck_vt_diagnostics_help_283 import (
    localized_vt_diagnostics_help_section, vt_diagnostics_help_section,
)
from test_shelldeck_help_center_295 import _help_text
from test_shelldeck_vt_help_285 import _load_method

VT = 'echtes-terminal-vt'
DIAG = 'terminaldiagnose-und-aufzeichnungen-echtes-pty-vt-terminal'


@pytest.fixture(scope='module')
def base():
    return topics_from_plain_help(_help_text())


def test_all_original_chapters_have_exact_source_revisions(base):
    originals = {topic.key: topic for topic in base}
    assert len(base) == len(originals) == 32
    assert set(CHAPTERS) == set(originals)
    assert set(VT_CHAPTERS) == {VT, DIAG}
    for key, (digest, entries) in CHAPTERS.items():
        assert digest == source_digest(originals[key]), key
        assert set(entries) == set(LANGUAGES) - {'de'}
    assert sum(len(entries) for _, entries in CHAPTERS.values()) == 672
    assert localized_topics(base, 'de') == (tuple(base), frozenset())
    assert localized_vt_diagnostics_help_section('de') == vt_diagnostics_help_section()


@pytest.mark.parametrize('code', [code for code in LANGUAGES if code != 'de'])
def test_vt_help_complete_offline_and_consistent(base, code):
    originals = {topic.key: topic for topic in base}
    topics, fallback = localized_topics(base, code)
    assert not fallback
    assert [topic.key for topic in topics] == [topic.key for topic in base]
    local = {topic.key: topic for topic in topics}
    for key in (VT, DIAG):
        original, translated = originals[key], local[key]
        assert translated.category == original.category
        assert translated.title.strip() and translated.body.strip()
        assert translated.body != original.body
        assert CHAPTERS[key] == VT_CHAPTERS[key]
        assert len(translated.body.splitlines()) == len(original.body.splitlines())
        assert all(line.startswith('- ') and line[2:].strip() for line in translated.body.splitlines())
        assert not re.search(r'\{[a-z][a-z0-9_]*\}', translated.body)
        assert translated in search_topics(topics, translated.title, code)
        assert '[DE]' not in topic_html(translated, topics, code, fallback)
        updated = replace(original, body=original.body + '\n- Neue Sicherheitswarnung')
        assert localized_topics((updated,), code) == ((updated,), frozenset({key}))
    v = local[VT].body.splitlines()
    for line, tokens in {
        0: ('VT/ANSI', 'vim', 'htop', 'less', 'nano'),
        1: ('PTY', 'ShellDeck', 'vim', 'nano', 'htop', 'btop', 'mc', 'tmux', 'QProcess'),
        2: ('Linux/macOS', 'vim/vi/nvim', 'nano', 'htop', 'top', 'less/more', 'man', 'watch', 'btop', 'micro', 'mc', 'tmux', 'screen', 'JSON', 'Tmux/Screen', '(:q)', 'Windows/ConPTY'),
        5: ('pyte', 'pip install pyte', 'PTY'),
        6: ('xterm-SGR 1006', '1000/1002/1003', '1007', 'Ctrl+Shift+C/V', 'Ctrl+Insert/Shift+Insert', 'Ctrl+C/V'),
        7: ('ShellDeck Shell', 'Reedline', 'Rust'),
        8: ('ShellDeck Shell', 'Bash 4.4+', 'Linux/macOS', 'ASCII', 'Readline', 'PowerShell/CMD', 'Git Bash/WSL', 'Zsh', 'Fish', 'Windows/macOS'),
        9: ('Git', 'pip', 'npm', 'VT/PTY', 'ConPTY', 'Ctrl+C', 'echo $?'),
        10: ('Vim/Htop/Nano', 'DECSET 47/1047/1049'),
    }.items():
        for token in tokens:
            assert token in v[line], (code, line, token)
    assert translate('menu.view', code).replace('&', '') in v[0]
    assert translate('view.vt', code) in v[0] and translate('view.vt', code) in v[-1]
    assert translate('view.pure', code) in v[-1]
    d = local[DIAG].body.splitlines()
    for line, tokens in {
        0: ('QProcess',), 1: ('.txt', '.png'), 3: ('● REC',),
        4: ('ShellDeck', 'PTY'), 5: ('ShellDeck_Startdiagnose_…', '~/Downloads'),
        6: ('*.bin', '*.meta.txt', '*_Ereignisse.jsonl', '*_Startmodell.txt', '*_Endmodell.txt'),
        7: ('4 MiB',), 8: ('Enter',), 9: ('VisualEdit',),
        11: ('qt.qpa.wayland.textinput', 'Linux/Wayland', 'SHELLDECK_QT_WAYLAND_TEXTINPUT_LOG=1', 'SHELLDECK_FOCUS_TRACE_PATH'),
    }.items():
        for token in tokens:
            assert token in d[line], (code, line, token)
    for line, key in [(1, 'vt.diagnostic'), (2, 'vt.trace_start'), (3, 'diag.stop'),
                      (4, 'vt.restart'), (5, 'diag.stop'), (8, 'diag.stop')]:
        assert translate(key, code) in d[line], (code, key)
    assert localized_vt_diagnostics_help_section(code) == local[DIAG].title + '\n' + local[DIAG].body + '\n'
    fake = SimpleNamespace(ui_language=code, _show_read_only_help_dialog=Mock())
    _load_method('show_vt_diagnostics_help_dialog')(fake)
    fake._show_read_only_help_dialog.assert_called_once_with(
        translate('status.diag_help_title', code) + ' — ShellDeck Terminal',
        localized_vt_diagnostics_help_section(code),
    )


def test_direct_diagnostic_dialog_fallback_and_static_catalog(monkeypatch):
    with monkeypatch.context() as missing:
        missing.delitem(CHAPTERS, DIAG)
        assert localized_vt_diagnostics_help_section('en') == (
            '[DE] ' + help_label('fallback', 'en') + '\n\n' + vt_diagnostics_help_section()
        )
    path = Path(__file__).with_name('shelldeck_help_translations_vt.py')
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Call))
                   for n in ast.walk(ast.parse(path.read_text(encoding='utf-8'))))
