"""Shell help: exact German revision, commands, integration labels and offline fallback."""
from collections import Counter
from dataclasses import replace
from pathlib import Path
import ast
import re

import pytest
from shelldeck_help_center import topics_from_plain_help, search_topics, topic_html
from shelldeck_help_locale import CHAPTERS, localized_topics, source_digest
from shelldeck_help_translations_shell import SHELL_CHAPTERS
from shelldeck_i18n import LANGUAGES, translate
from test_shelldeck_help_center_295 import _help_text

SHELL = 'shelldeck-shell-befehle-und-diagnose'
CLI = 'kommandozeile'
INTEGRATION = 'systemintegration-einstellungen-systemintegration'
KEYS = {SHELL, CLI, INTEGRATION}


@pytest.fixture(scope='module')
def base():
    return topics_from_plain_help(_help_text())


def test_shell_help_inventory_and_revision(base):
    originals = {topic.key: topic for topic in base}
    assert set(SHELL_CHAPTERS) == KEYS
    for key in KEYS:
        digest, entries = SHELL_CHAPTERS[key]
        assert CHAPTERS[key] == SHELL_CHAPTERS[key]
        assert digest == source_digest(originals[key])
        assert set(entries) == set(LANGUAGES) - {'de'}
    assert len(set(CHAPTERS) & set(originals)) >= 30
    assert localized_topics(base, 'de') == (tuple(base), frozenset())


@pytest.mark.parametrize('code', [code for code in LANGUAGES if code != 'de'])
def test_shell_help_full_content_and_technical_examples(base, code):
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
            assert line.startswith('- ') and line[2:].strip()
            # Natural-language word order may change, but every code span,
            # including repeated spans, must survive in its original section.
            assert Counter(re.findall(r'`([^`]+)`', original)) == Counter(re.findall(r'`([^`]+)`', line)), (code, key, original, line)
            assert not re.search(r'\{[a-z][a-z0-9_]*\}', line)
            for literal in ('ShellDeck', 'Bash', 'Zsh', 'Fish', 'Linux', 'macOS', 'Windows',
                            'Python', 'venv', 'PATH', 'Ctrl+C', 'Rust', 'NAME=WERT programm',
                            'NAME="mit Leerzeichen" python -m pytest', 'shell host error: No such file or directory',
                            'shelldeck --working-directory PFAD', 'shelldeck --new-tab PFAD',
                            'shelldeck -e BEFEHL', 'shelldeck --execute BEFEHL', '--working-directory',
                            'x-terminal-emulator', 'sudo update-alternatives --config x-terminal-emulator',
                            'Caja/MATE', 'Windows 11'):
                if literal in original:
                    assert literal in line, (code, key, literal)
        assert new in search_topics(topics, new.title, code)
        assert '[DE]' not in topic_html(new, topics, code, fallback)
        changed = replace(old, body=old.body + '\n- Neue Sicherheitswarnung')
        assert localized_topics((changed,), code) == ((changed,), frozenset({key}))
    # The example line must preserve all three original command strings, not
    # substitute translated paths or rewrite execution flags.
    examples = originals[CLI].body.splitlines()[-1].split('Beispiele: ', 1)[1]
    assert localized[CLI].body.splitlines()[-1].endswith(examples)
    assert translate('integration.win_label', code) in localized[INTEGRATION].body.splitlines()[3]
    assert translate('menu.settings', code).replace('&', '') in localized[INTEGRATION].title
    assert translate('settings.integration', code) in localized[INTEGRATION].title
    # Shell commands remain text in HTML, including the quotes of the example.
    html = topic_html(localized[SHELL], topics, code, fallback)
    assert 'NAME=&quot;mit Leerzeichen&quot; python -m pytest' in html


def test_shell_help_catalog_is_static_offline_data():
    path = Path(__file__).with_name('shelldeck_help_translations_shell.py')
    assert not any(isinstance(n, (ast.Import, ast.ImportFrom, ast.Call))
                   for n in ast.walk(ast.parse(path.read_text(encoding='utf-8'))))
