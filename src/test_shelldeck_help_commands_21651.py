"""Offline quick-command and pre-command help: coverage, revision and technical terms."""
from dataclasses import replace
from pathlib import Path
import ast

import pytest
from shelldeck_help_center import topics_from_plain_help, search_topics, topic_html
from shelldeck_help_locale import CHAPTERS, localized_topics, source_digest
from shelldeck_help_translations_commands import COMMAND_CHAPTERS
from shelldeck_i18n import LANGUAGES
from test_shelldeck_help_center_295 import _help_text

QUICK = 'schnellbefehle-ansicht-schnellbefehle-leiste-anzeigen-buttons-ve'
PRE = 'vorbefehl-leiste-oben-rechts'
KEYS = {QUICK, PRE}


@pytest.fixture(scope='module')
def base():
    return topics_from_plain_help(_help_text())


def test_command_inventory_and_revision(base):
    originals = {topic.key: topic for topic in base}
    assert set(COMMAND_CHAPTERS) == KEYS
    for key in KEYS:
        digest, entries = COMMAND_CHAPTERS[key]
        assert CHAPTERS[key] == COMMAND_CHAPTERS[key]
        assert digest == source_digest(originals[key])
        assert set(entries) == set(LANGUAGES) - {'de'}
    assert len(set(CHAPTERS) & set(originals)) >= 19
    assert localized_topics(base, 'de') == (tuple(base), frozenset())


@pytest.mark.parametrize('code', [code for code in LANGUAGES if code != 'de'])
def test_command_chapters_complete_and_preserve_technical_terms(base, code):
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
    for key, checks in {
        QUICK: {1: ('Linux', 'macOS', 'Windows', 'PowerShell', 'CMD'),
                2: ('+/−',), 4: ('F8',), 5: ('📌', 'F8'),
                8: ('Bash', 'VT', 'Readline', 'cd', 'source', 'export'),
                9: ('PTY', 'VT'), 10: ('ShellDeckTerminal/quick_commands.json',)},
        PRE: {3: ('cls', 'dir', '->'),
              4: ('QProcess', 'Bash', 'PTY', 'Readline', 'Enter'),
              7: ('Python', 'SQL', 'Node', 'Ollama'),
              10: ('QProcess', 'PTY/ConPTY', 'Ctrl+R'),
              12: ('PTY/ConPTY', 'ShellDeck', 'VT', 'pyte', 'QProcess')},
    }.items():
        lines = localized[key].body.splitlines()
        for index, literals in checks.items():
            for literal in literals:
                assert literal in lines[index], (key, code, index, literal)


def test_catalog_is_static_offline_data():
    path = Path(__file__).with_name('shelldeck_help_translations_commands.py')
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Call))
                   for n in ast.walk(ast.parse(path.read_text(encoding='utf-8'))))
