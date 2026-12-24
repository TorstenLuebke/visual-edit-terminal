"""Reference chapters: revision, structure and literal preservation."""
from dataclasses import replace
from pathlib import Path

import pytest
from shelldeck_help_center import topics_from_plain_help, search_topics, topic_html
from shelldeck_help_locale import CHAPTERS, localized_topics, source_digest
from shelldeck_help_translations_reference import REFERENCE_CHAPTERS
from shelldeck_i18n import LANGUAGES
from test_shelldeck_help_center_295 import _help_text

KEYS = {'datei-menu', 'pfade-menu', 'workspaces-menu', 'modulare-dateien'}


@pytest.fixture(scope='module')
def base():
    return topics_from_plain_help(_help_text())


def test_reference_inventory_and_source_revision(base):
    assert set(REFERENCE_CHAPTERS) == KEYS
    by_key = {topic.key: topic for topic in base}
    for key in KEYS:
        digest, entries = REFERENCE_CHAPTERS[key]
        assert CHAPTERS[key] == REFERENCE_CHAPTERS[key]
        assert digest == source_digest(by_key[key])
        assert set(entries) == set(LANGUAGES) - {'de'}
    assert len(set(CHAPTERS) & set(by_key)) >= 7


@pytest.mark.parametrize('code', [code for code in LANGUAGES if code != 'de'])
def test_reference_chapters_complete_and_searchable(base, code):
    topics, fallback = localized_topics(base, code)
    originals = {topic.key: topic for topic in base}
    by_key = {topic.key: topic for topic in topics}
    for key in KEYS:
        original, translated = originals[key], by_key[key]
        assert key not in fallback
        assert translated.title.strip() and translated.body.strip()
        assert translated.body != original.body
        assert len(translated.body.splitlines()) == len(original.body.splitlines())
        assert all(line.startswith('- ') for line in translated.body.splitlines())
        assert translated.category == original.category
        assert translated in search_topics(topics, translated.title, code)
        assert '[DE]' not in topic_html(translated, topics, code, fallback)
        changed = replace(original, body=original.body + '\n- Neue Warnung')
        assert localized_topics((changed,), code) == ((changed,), frozenset({key}))
    assert all(literal in by_key['datei-menu'].body for literal in (
        'CMD', 'PowerShell', 'PowerShell 7', 'Git Bash', 'WSL', 'Bash', 'Zsh', 'Fish', 'sh', 'Ollama'))
    assert all(literal in by_key['pfade-menu'].body for literal in ('WSL', 'Git Bash', 'Windows'))
    assert all(literal in by_key['workspaces-menu'].body for literal in ('venv', 'Ollama', 'Visual Edit'))
    original_files = [line.split()[1] for line in originals['modulare-dateien'].body.splitlines()]
    for name, line in zip(original_files, by_key['modulare-dateien'].body.splitlines()):
        assert line.startswith('- ' + name)
    assert all(literal in by_key['modulare-dateien'].body for literal in (
        '--working-directory', '--new-tab', '-e/--execute', 'update-alternatives', 'Markdown', 'Ollama', 'Linux', 'Windows'))


def test_reference_catalog_is_imported_without_runtime_services():
    module = Path(__file__).with_name('shelldeck_help_translations_reference.py').read_text(encoding='utf-8')
    import ast
    tree = ast.parse(module)
    assert not any(isinstance(node, (ast.Import, ast.ImportFrom, ast.Call)) for node in ast.walk(tree))
