"""Complete client help, command preservation, UI vocabulary and offline fallback."""
from dataclasses import replace
from pathlib import Path
import ast
import re

import pytest
from shelldeck_help_center import topics_from_plain_help, search_topics, topic_html
from shelldeck_help_locale import CHAPTERS, localized_topics, source_digest
from shelldeck_help_translations_clients import CLIENT_CHAPTERS
from shelldeck_i18n import LANGUAGES, translate
from test_shelldeck_help_center_295 import _help_text

MODE = 'interaktiver-client-modus'
CLIENTS = 'clients-python-node-js-und-datenbanken'
PITFALLS = 'clients-typische-stolperfallen'
KEYS = {MODE, CLIENTS, PITFALLS}


@pytest.fixture(scope='module')
def base():
    return topics_from_plain_help(_help_text())


def test_client_help_inventory_and_revision(base):
    originals = {topic.key: topic for topic in base}
    assert set(CLIENT_CHAPTERS) == KEYS
    for key in KEYS:
        digest, entries = CLIENT_CHAPTERS[key]
        assert CHAPTERS[key] == CLIENT_CHAPTERS[key]
        assert digest == source_digest(originals[key])
        assert set(entries) == set(LANGUAGES) - {'de'}
    assert len(set(CHAPTERS) & set(originals)) >= 27
    assert localized_topics(base, 'de') == (tuple(base), frozenset())


@pytest.mark.parametrize('code', [code for code in LANGUAGES if code != 'de'])
def test_client_help_complete_commands_and_labels(base, code):
    originals = {topic.key: topic for topic in base}
    topics, fallback = localized_topics(base, code)
    localized = {topic.key: topic for topic in topics}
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
            expected = re.findall(r'`([^`]+)`', original)
            actual = re.findall(r'`([^`]+)`', line)
            # UI labels follow the same catalog as the terminal widget.
            expected = [translate('client_ui.send_named', code).format(name='Python')
                        if value == 'An Python senden' else
                        translate('classic.stop_client', code)
                        if value == 'Client-Modus beenden' else value
                        for value in expected]
            assert actual == expected, (code, key, original, line)
            for literal in ('ShellDeck', 'PTY/VT', 'PATH', 'Ollama', 'Python', 'Node.js',
                            'PostgreSQL', 'MySQL/MariaDB', 'SQL Server', 'SQLite', 'REPL'):
                if literal in original:
                    assert literal in line, (code, key, literal)
        assert new in search_topics(topics, new.title, code)
        assert '[DE]' not in topic_html(new, topics, code, fallback)
        changed = replace(old, body=old.body + '\n- Neue Sicherheitswarnung')
        assert localized_topics((changed,), code) == ((changed,), frozenset({key}))
    lines = localized[MODE].body.splitlines()
    for i, literals in enumerate((('ollama run <modell>', 'Ollama', 'API'),
                                  ('python', 'py', 'python3', 'python -i'),
                                  ('node', 'Node.js'),
                                  ('sqlite3', 'psql', 'mysql', 'mariadb', 'sqlcmd', 'SQL'),
                                  (), (translate('client_ui.send', code),),
                                  ('/bye', '/exit', 'exit', 'quit', '.exit'), ('cls/clear',))):
        for literal in literals:
            assert literal in lines[i], (code, i, literal)
    # Check that the argument is displayed as text, not interpreted as HTML.
    html = topic_html(localized[MODE], topics, code, fallback)
    assert 'ollama run &lt;modell&gt;' in html


def test_client_help_catalog_is_static_offline_data():
    path = Path(__file__).with_name('shelldeck_help_translations_clients.py')
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Call))
                   for n in ast.walk(ast.parse(path.read_text(encoding='utf-8'))))
