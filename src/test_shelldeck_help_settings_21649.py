"""Regression: offline view, settings, backend and notes chapter translations."""
from dataclasses import replace
from pathlib import Path
import ast

import pytest
from shelldeck_help_center import topics_from_plain_help, search_topics, topic_html
from shelldeck_help_locale import CHAPTERS, localized_topics, source_digest
from shelldeck_help_translations_settings import SETTINGS_CHAPTERS
from shelldeck_i18n import LANGUAGES
from test_shelldeck_help_center_295 import _help_text

KEYS = {'ansicht-menu', 'einstellungen-menu', 'backends-und-terminal-engine', 'hinweise'}


@pytest.fixture(scope='module')
def base():
    return topics_from_plain_help(_help_text())


def test_settings_inventory_and_revision(base):
    assert set(SETTINGS_CHAPTERS) == KEYS
    originals = {topic.key: topic for topic in base}
    for key in KEYS:
        digest, entries = SETTINGS_CHAPTERS[key]
        assert CHAPTERS[key] == SETTINGS_CHAPTERS[key]
        assert digest == source_digest(originals[key])
        assert set(entries) == set(LANGUAGES) - {'de'}
    assert len(set(CHAPTERS) & set(originals)) >= 15


@pytest.mark.parametrize('code', [code for code in LANGUAGES if code != 'de'])
def test_settings_complete_and_searchable(base, code):
    originals = {topic.key: topic for topic in base}
    topics, fallback = localized_topics(base, code)
    localized = {topic.key: topic for topic in topics}
    for key in KEYS:
        old, new = originals[key], localized[key]
        assert key not in fallback
        assert new.title.strip() and new.body.strip()
        assert new.body != old.body
        assert new.category == old.category
        assert len(new.body.splitlines()) == len(old.body.splitlines())
        assert all(line.startswith('- ') and line[2:].strip() for line in new.body.splitlines())
        assert new in search_topics(topics, new.title, code)
        assert '[DE]' not in topic_html(new, topics, code, fallback)
        changed = replace(old, body=old.body + '\n- Neue Sicherheitswarnung')
        assert localized_topics((changed,), code) == ((changed,), frozenset({key}))
    # Check technical literals in their corresponding paragraphs, not just anywhere.
    for key, checks in {
        'einstellungen-menu': {3: ('Python', 'PTY', 'Bash', 'Linux/macOS', 'QProcess', 'SSH', 'Windows ConPTY', 'ShellDeck', 'ANSI', '~/.bashrc', '~/.profile')},
        'backends-und-terminal-engine': {
            0: ('CMD', 'PowerShell', 'PowerShell 7', 'Git Bash', 'WSL', 'Bash', 'Zsh', 'Fish', 'sh'),
            4: ('POSIX-PTY', 'Linux/macOS', 'ConPTY', 'Windows', 'ShellDeck', 'QProcess'),
            5: ('PTY/ConPTY', 'vim', 'nano', 'htop', 'pywinpty', 'pyte', 'Windows', 'VT'),
            6: ('QProcess', 'PTY/ConPTY'), 7: ('cd',),
        },
        'hinweise': {0: ('PTY/ConPTY', 'QProcess'), 1: ('Ollama',), 2: ('ShellDeck', 'mkdir'), 3: ('Linux', 'PySide6', 'bash', 'zsh', 'fish', 'sh')},
    }.items():
        lines = localized[key].body.splitlines()
        for index, literals in checks.items():
            for literal in literals:
                assert literal in lines[index], (key, code, index, literal)


def test_catalog_is_static_offline_data():
    path = Path(__file__).with_name('shelldeck_help_translations_settings.py')
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Call))
                   for n in ast.walk(ast.parse(path.read_text(encoding='utf-8'))))
