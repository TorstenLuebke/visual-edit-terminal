"""Check complete offline Ollama help, technical literals and actual UI paths."""
from dataclasses import replace
from pathlib import Path
import ast
import re
import pytest
from shelldeck_help_center import topics_from_plain_help, search_topics, topic_html
from shelldeck_help_locale import CHAPTERS, localized_topics, source_digest
from shelldeck_help_translations_ollama import OLLAMA_CHAPTERS
from shelldeck_i18n import LANGUAGES, translate
from test_shelldeck_help_center_295 import _help_text

FIRST = 'ollama-erster-chat-schritt-fur-schritt'
FILES = 'ollama-dateien-und-code-im-chat'
ERRORS = 'ollama-haufige-fehler-und-losungen'
KEYS = {FIRST, FILES, ERRORS}

@pytest.fixture(scope='module')
def base():
    return topics_from_plain_help(_help_text())


def test_ollama_help_inventory_and_revision(base):
    originals = {topic.key: topic for topic in base}
    assert set(OLLAMA_CHAPTERS) == KEYS
    for key in KEYS:
        digest, entries = OLLAMA_CHAPTERS[key]
        assert CHAPTERS[key] == OLLAMA_CHAPTERS[key]
        assert digest == source_digest(originals[key])
        assert set(entries) == set(LANGUAGES) - {'de'}
    assert len(set(CHAPTERS) & set(originals)) >= 24
    assert localized_topics(base, 'de') == (tuple(base), frozenset())


@pytest.mark.parametrize('code', [code for code in LANGUAGES if code != 'de'])
def test_ollama_help_complete_and_technical_values(base, code):
    originals = {topic.key: topic for topic in base}
    topics, fallback = localized_topics(base, code)
    localized = {topic.key: topic for topic in topics}
    def tr(key):
        return translate(key, code).replace('&', '')
    def path(*keys):
        return '`' + ' → '.join(map(tr, keys)) + '`'
    for key in KEYS:
        old, new = originals[key], localized[key]
        assert key not in fallback
        assert new.title.strip() and new.body.strip()
        assert new.body != old.body
        assert new.category == old.category
        before, after = old.body.splitlines(), new.body.splitlines()
        assert len(after) == len(before)
        for original, line in zip(before, after):
            prefix = re.match(r'^(## |- |\d+\. )', original).group()
            assert line.startswith(prefix) and line[len(prefix):].strip()
            assert line.count('`') == original.count('`')
            for literal in ('ollama --version', 'ollama list', 'ollama pull gemma3:1b',
                            'ollama pull <modell>', 'ollama serve', 'gemma3:1b',
                            'http://127.0.0.1:11434/api/generate', '127.0.0.1:11434',
                            'ollama run <modell>', '` /bye`', '`exit`', '`quit`',
                            '`.py`', '`.txt`', '`.md`', '`.json`', '`.sql`', '`.csv`',
                            'PATH', 'SSH', 'ShellDeck', 'Markdown', 'API', 'HTTP', 'PTY', 'VT'):
                # Localized menu names may differ, but these technical strings must survive
                # wherever they occur in the original prose (not in a menu name).
                if literal in original:
                    assert literal in line, (code, key, literal, line)
        assert new in search_topics(topics, new.title, code)
        assert '[DE]' not in topic_html(new, topics, code, fallback)
        changed = replace(old, body=old.body + '\n- Neue Sicherheitswarnung')
        assert localized_topics((changed,), code) == ((changed,), frozenset({key}))
    first = localized[FIRST].body.splitlines()
    files = localized[FILES].body.splitlines()
    errors = localized[ERRORS].body.splitlines()
    settings = path('menu.settings', 'settings.defaults', 'settings.ai')
    new_chat = path('menu.ai', 'ai.new')
    assert settings in first[6] and settings in errors[1]
    assert path('menu.ai') in first[6]
    for index in (7, 11, 13):
        assert new_chat in first[index]
    assert path('client_ui.send_ollama') in first[8]
    assert 'cd' in first[8] and 'pwd' in first[8]
    assert path('menu.file', 'file.attach') in files[2]
    assert path('menu.ai', 'ai.markdown') in files[8]
    assert re.search(r'(?<!\d)200[.,\s]?000(?!\d)', files[4])
    assert new_chat in errors[11]
    assert re.search(r'(?<!\d)180(?!\d)', errors[13])
    assert path('menu.ai', 'ai.stop') in errors[14]


def test_ollama_help_catalog_is_static_offline_data():
    path = Path(__file__).with_name('shelldeck_help_translations_ollama.py')
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Call))
                   for n in ast.walk(ast.parse(path.read_text(encoding='utf-8'))))
