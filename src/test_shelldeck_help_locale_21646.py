"""Localized offline help: preserve source revisions, content and navigation."""
from dataclasses import replace
from html import escape
from string import Formatter

import pytest
import re
from shelldeck_i18n import LANGUAGES, translate
from shelldeck_help_locale import CHAPTERS, UI, KEYS, help_label, localized_topics, source_digest
from shelldeck_help_center import (category_label, home_html, results_html, search_topics,
                                  topic_html, topics_from_plain_help)
from test_shelldeck_help_center_295 import _help_text


@pytest.fixture(scope='module')
def base():
    return topics_from_plain_help(_help_text())


def _markup_structure(body):
    """The catalog stores complete sections, not only summaries or lists."""
    def kind(line):
        if not line.strip():
            return 'blank'
        if line.startswith('- '):
            return 'bullet'
        if line.startswith('## '):
            return 'heading'
        if re.match(r'^\d+\. ', line):
            return 'step'
        return 'paragraph'
    return [kind(line) for line in body.splitlines()]


def test_catalog_source_revisions_and_complete_chapter_coverage(base):
    topics = {t.key: t for t in base}
    assert len(topics) == len(base) == 32
    assert set(UI) == set(LANGUAGES)
    for key, (digest, entries) in CHAPTERS.items():
        source = topics[key]
        assert digest == source_digest(source), f'{key}: German source changed; review translation'
        assert set(entries) == set(LANGUAGES) - {'de'}
        for code, (title, body) in entries.items():
            assert title.strip() and body.strip(), (key, code)
            assert _markup_structure(body) == _markup_structure(source.body), (key, code)
            for literal in ('Ctrl+Shift+P', 'Ollama', 'Python', 'venv', 'JSON',
                            'ShellDeckTerminal', 'pre_command.json'):
                if literal in source.body:
                    assert literal in body, (key, code, literal)


@pytest.mark.parametrize('code', LANGUAGES)
def test_help_chrome_topics_and_fallback_are_consistent(code, base):
    assert set(UI[code]) == set(KEYS)
    for key in KEYS:
        fields = lambda value: {f for _, f, _, _ in Formatter().parse(value) if f is not None}
        assert fields(UI[code][key]) == fields(UI['de'][key])
        assert UI[code][key].strip()
    topics, fallback = localized_topics(base, code)
    assert [t.key for t in topics] == [t.key for t in base]
    assert [t.category for t in topics] == [t.category for t in base]
    assert fallback == (frozenset(t.key for t in base if t.key not in CHAPTERS)
                        if code != 'de' else frozenset())
    home = home_html(topics, 'ShellDeck <2.16.46>', code, fallback)
    assert '&lt;2.16.46&gt;' in home
    assert escape(help_label('welcome', code)) in home
    for original, topic in zip(base, topics):
        html = topic_html(topic, topics, code, fallback)
        assert f'help://topic/{topic.key}' in home
        assert escape(category_label(topic.category, code)) in html
        assert 'help://home' in html
        if topic.key in fallback:
            assert topic == original
            assert escape(help_label('fallback', code)) in html
            assert '[DE]' in html
        elif code != 'de':
            assert (topic.title, topic.body) == CHAPTERS[topic.key][1][code]
            assert topic in search_topics(topics, topic.title, code)
            assert '[DE]' not in html
        else:
            assert topic == original
    results = results_html(topics, '<not-a-tag>', code, fallback)
    assert '<not-a-tag>' not in results and '&lt;not-a-tag&gt;' in results
    assert escape(help_label('empty', code)) in results


def test_changed_source_never_displays_outdated_translation(base):
    topic = next(t for t in base if t.key == 'befehlspalette')
    changed = replace(topic, body=topic.body + '\n- Neue Sicherheitswarnung!')
    result, fallback = localized_topics((changed,), 'es')
    assert result == (changed,) and fallback == {topic.key}
    html = topic_html(result[0], result, 'es', fallback)
    assert 'Neue Sicherheitswarnung!' in html
    assert escape(help_label('fallback', 'es')) in html
    assert 'Paleta de comandos' not in html
    assert localized_topics((changed,), 'de') == ((changed,), frozenset())


def test_missing_translation_is_simulated_independently_of_catalog_progress(base, monkeypatch):
    # Use an already translated chapter, so this test stays valid when all
    # original help chapters have been translated.
    topic = next(t for t in base if t.key == 'befehlspalette')
    translated, fallback = localized_topics((topic,), 'zh')
    assert not fallback
    assert (translated[0].title, translated[0].body) == CHAPTERS[topic.key][1]['zh']
    with monkeypatch.context() as missing:
        missing.delitem(CHAPTERS, topic.key)
        assert localized_topics((topic,), 'zh') == ((topic,), frozenset({topic.key}))
        html = topic_html(topic, (topic,), 'zh', {topic.key})
        assert escape(help_label('fallback', 'zh')) in html
        assert '[DE]' in html
    assert localized_topics((topic,), 'zh') == (translated, fallback)


def test_real_help_live_switch_keeps_key_query_and_original_content(base, monkeypatch):
    pytest.importorskip('PySide6')
    from shelldeck_help_dialog import ShellDeckHelpDialog
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    get_test_application()
    dialog = ShellDeckHelpDialog(_help_text())
    try:
        key = 'befehlspalette'
        dialog.navigate(key)
        dialog.search_edit.setText('Ollama')
        for code in LANGUAGES:
            dialog.set_ui_language(code)
            assert dialog.search_edit.text() == 'Ollama'
            assert dialog._history[dialog._history_position] == key
            assert dialog.windowTitle() == 'ShellDeck – ' + help_label('title', code)
            assert dialog._close_button.text() == translate('dialog.close', code)
            assert dialog.search_edit.placeholderText() == help_label('search', code)
            assert dialog._base_topics == base
        dialog.search_edit.clear()
        assert CHAPTERS[key][1]['zh'][0] in dialog.page.toPlainText()
        notes_key = 'hinweise'
        original = next(t for t in base if t.key == notes_key)
        dialog.navigate(notes_key)
        # Since 2.16.49, this chapter really is translated. Verify that first.
        title, body = CHAPTERS[notes_key][1]['zh']
        assert dialog._by_key[notes_key] == replace(original, title=title, body=body)
        assert title in dialog.page.toPlainText()
        assert help_label('fallback', 'zh') not in dialog.page.toPlainText()
        assert '[DE]' not in dialog._items[notes_key].text(0)
        # Simulate a missing translation rather than depend on any chapter
        # remaining untranslated. Restore the catalog before continuing.
        with monkeypatch.context() as missing:
            missing.delitem(CHAPTERS, notes_key)
            dialog.set_ui_language('zh')
            assert dialog._history[dialog._history_position] == notes_key
            assert dialog._by_key[notes_key] == original
            assert notes_key in dialog._fallback_keys
            assert help_label('fallback', 'zh') in dialog.page.toPlainText()
            assert '[DE]' in dialog._items[notes_key].text(0)
        dialog.set_ui_language('zh')
        assert dialog._history[dialog._history_position] == notes_key
        assert dialog._by_key[notes_key] == replace(original, title=title, body=body)
        assert notes_key not in dialog._fallback_keys
        assert help_label('fallback', 'zh') not in dialog.page.toPlainText()
        assert '[DE]' not in dialog._items[notes_key].text(0)
        dialog.go_back()
        assert dialog._history[dialog._history_position] == key
        dialog.set_ui_language('de')
        assert dialog._by_key[key] == next(t for t in base if t.key == key)
        assert not dialog._fallback_keys
    finally:
        dispose_widget(dialog)
        collect_test_objects()
