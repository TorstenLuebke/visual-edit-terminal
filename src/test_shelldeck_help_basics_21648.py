"""Regression: fully translated basics, unchanged commands and shortcut order."""
from dataclasses import replace
from pathlib import Path
import ast

import pytest
from shelldeck_help_center import topics_from_plain_help, search_topics, topic_html
from shelldeck_help_locale import CHAPTERS, localized_topics, source_digest
from shelldeck_help_translations_basics import BASIC_CHAPTERS
from shelldeck_i18n import LANGUAGES
from test_shelldeck_help_center_295 import _help_text

KEYS = {'ubersicht', 'grundbedienung', 'profile-menu', 'tastenkurzel'}


@pytest.fixture(scope='module')
def base():
    return topics_from_plain_help(_help_text())


def test_basics_inventory_and_revision(base):
    assert set(BASIC_CHAPTERS) == KEYS
    originals = {topic.key: topic for topic in base}
    for key in KEYS:
        digest, entries = BASIC_CHAPTERS[key]
        assert CHAPTERS[key] == BASIC_CHAPTERS[key]
        assert digest == source_digest(originals[key])
        assert set(entries) == set(LANGUAGES) - {'de'}
    assert len(set(CHAPTERS) & set(originals)) >= 11


@pytest.mark.parametrize('code', [code for code in LANGUAGES if code != 'de'])
def test_basics_complete_and_searchable(base, code):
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
        assert all(line.startswith('- ') for line in new.body.splitlines())
        assert new in search_topics(topics, new.title, code)
        assert '[DE]' not in topic_html(new, topics, code, fallback)
        changed = replace(old, body=old.body + '\n- Neue Sicherheitswarnung')
        assert localized_topics((changed,), code) == ((changed,), frozenset({key}))
    for key, literals in {
        'ubersicht': ('ShellDeck Terminal', 'Ollama', 'F1', 'Enter'),
        'grundbedienung': ('cls; dir; git status', 'Ctrl+Enter', 'Ctrl+C', 'Ctrl+Shift+E', 'clear', 'Enter'),
        'profile-menu': ('Linux', 'Ollama', 'Python', 'REPL', 'Node', 'SQL'),
    }.items():
        assert all(literal in localized[key].body for literal in literals)
    old_shortcuts = originals['tastenkurzel'].body.splitlines()
    new_shortcuts = localized['tastenkurzel'].body.splitlines()
    for old, new in zip(old_shortcuts[:14], new_shortcuts[:14]):
        assert new.startswith(old.split(':', 1)[0] + ': ')
    assert len(set(new_shortcuts)) == 17


def test_catalog_is_static_offline_data():
    path = Path(__file__).with_name('shelldeck_help_translations_basics.py')
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Call))
                   for n in ast.walk(ast.parse(path.read_text(encoding='utf-8'))))
