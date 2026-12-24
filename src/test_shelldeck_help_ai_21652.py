"""Offline AI help: coverage, revision, markup and exact localized menu paths."""
from dataclasses import replace
from pathlib import Path
import ast
import pytest
from shelldeck_help_center import topics_from_plain_help, search_topics, topic_html
from shelldeck_help_locale import CHAPTERS, localized_topics, source_digest
from shelldeck_help_translations_ai import AI_CHAPTERS
from shelldeck_i18n import LANGUAGES, translate
from test_shelldeck_help_center_295 import _help_text

MENU = 'ki-menu-und-ollama'
MODELS = 'ollama-modelle-kontext-und-systemprompt'
KEYS = {MENU, MODELS}

@pytest.fixture(scope='module')
def base():
    return topics_from_plain_help(_help_text())

def test_ai_help_inventory_and_revision(base):
    originals = {topic.key: topic for topic in base}
    assert set(AI_CHAPTERS) == KEYS
    for key in KEYS:
        digest, entries = AI_CHAPTERS[key]
        assert CHAPTERS[key] == AI_CHAPTERS[key]
        assert digest == source_digest(originals[key])
        assert set(entries) == set(LANGUAGES) - {'de'}
    assert len(set(CHAPTERS) & set(originals)) >= 21
    assert localized_topics(base, 'de') == (tuple(base), frozenset())

@pytest.mark.parametrize('code', [code for code in LANGUAGES if code != 'de'])
def test_ai_help_complete_and_uses_actual_menu_labels(base, code):
    originals = {topic.key: topic for topic in base}
    topics, fallback = localized_topics(base, code)
    localized = {topic.key: topic for topic in topics}
    def tr(key):
        return translate(key, code).replace('&', '')
    for key in KEYS:
        old, new = originals[key], localized[key]
        assert key not in fallback
        assert new.title.strip() and new.body.strip()
        assert new.body != old.body
        assert new.category == old.category
        before, after = old.body.splitlines(), new.body.splitlines()
        assert len(after) == len(before)
        for original, line in zip(before, after):
            prefix = '## ' if original.startswith('## ') else '- '
            assert line.startswith(prefix) and line[len(prefix):].strip()
            assert line.count('`') == original.count('`')
            for literal in ('ollama list', 'Ollama', 'ShellDeck', 'Markdown', 'API'):
                if literal in original:
                    assert literal in line, (code, key, literal)
        assert new in search_topics(topics, new.title, code)
        assert '[DE]' not in topic_html(new, topics, code, fallback)
        changed = replace(old, body=old.body + '\n- Neue Sicherheitswarnung')
        assert localized_topics((changed,), code) == ((changed,), frozenset({key}))
    menu = localized[MENU].body.splitlines()
    settings = ' → '.join(tr(key) for key in ('menu.settings', 'settings.defaults', 'settings.ai'))
    assert settings in menu[0]
    for i, key in enumerate(('new', 'model', 'clear_chat', 'clear_context', 'system',
                             'stop', 'markdown', 'save_output'), start=1):
        assert tr('ai.' + key) in menu[i]
    model = localized[MODELS].body.splitlines()
    for index, key in {1:'model', 3:'new', 5:'clear_context', 6:'clear_chat',
                       7:'system', 9:'stop'}.items():
        assert f'`{tr("menu.ai")} → {tr("ai." + key)}`' in model[index]
    assert model[7].count('`') == 4

def test_ai_help_catalog_is_static_offline_data():
    path = Path(__file__).with_name('shelldeck_help_translations_ai.py')
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Call))
                   for n in ast.walk(ast.parse(path.read_text(encoding='utf-8'))))
