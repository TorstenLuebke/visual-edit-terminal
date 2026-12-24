"""Cross-catalog terminology, formatting and technical examples (no Qt needed)."""
from collections import Counter
import re
from string import Formatter

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate
from shelldeck_help_locale import UI, CHAPTERS, localized_topics
from shelldeck_help_center import topics_from_plain_help
from test_shelldeck_help_center_295 import _help_text

# Explicitly reviewed prose inside backticks. Every other inline span is a
# technical example and must remain byte-for-byte identical, including count.
PROSE = {
    'Erkläre mir den Unterschied zwischen cd und pwd.',
    'Antworte knapp auf Deutsch und gib Befehle nur mit Erklärung aus.',
    'Erkläre mögliche Fehler in dieser Datei.',
}
LABELS = {
    'Einstellungen → Standardeinstellungen → KI-Menü / Ollama aktivieren':
        ('menu.settings', 'settings.defaults', 'settings.ai'),
    'KI': ('menu.ai',),
    'KI → Neuer Ollama-Chat': ('menu.ai', 'ai.new'),
    'KI → Ollama-Modell wählen': ('menu.ai', 'ai.model'),
    'KI → Ollama-Kontext löschen': ('menu.ai', 'ai.clear_context'),
    'KI → Ollama-Gespräch löschen': ('menu.ai', 'ai.clear_chat'),
    'KI → Ollama-Systemprompt setzen': ('menu.ai', 'ai.system'),
    'KI → Ollama-Antwort stoppen': ('menu.ai', 'ai.stop'),
    'Datei → Datei an aktuellen Prompt anhängen': ('menu.file', 'file.attach'),
    'KI → Ollama-Chat als Markdown speichern': ('menu.ai', 'ai.markdown'),
    'An Ollama senden': ('client_ui.send_ollama',),
}
# These two labels use dynamic names / a separate phrase in the client guide.
CLIENT_PROSE = {'An Python senden', 'Client-Modus beenden'}


def format_signature(text):
    return Counter((field, spec, conversion) for _, field, spec, conversion
                   in Formatter().parse(text) if field is not None)


def inline_spans(body):
    return re.findall(r'`([^`\n]+)`', body)


@pytest.fixture(scope='module')
def topics():
    return topics_from_plain_help(_help_text())


@pytest.mark.parametrize('code', LANGUAGES)
def test_format_contract_and_language_intro(code):
    for catalog in (CATALOGS, UI):
        assert set(catalog[code]) == set(catalog['de'])
        for key, original in catalog['de'].items():
            value = catalog[code][key]
            assert format_signature(value) == format_signature(original), (code, key)
            assert '\ufffd' not in value and '\x00' not in value, (code, key)
    intro = translate('help.language_body', code).split('\n\n', 1)[0]
    assert '13' in intro and '22' in intro
    assert translate('menu.settings', code).replace('&', '') in intro
    assert translate('menu.language', code) in intro
    assert '\n\n' in translate('help.language_body', code)


@pytest.mark.parametrize('code', LANGUAGES)
def test_inline_examples_and_menu_terminology(code, topics):
    localized, fallback = localized_topics(topics, code)
    assert not fallback
    for original, target in zip(topics, localized, strict=True):
        source = inline_spans(original.body)
        translated = inline_spans(target.body)
        assert len(source) == len(translated), (code, original.key)
        expected = Counter(span for span in source if span not in PROSE | CLIENT_PROSE and span not in LABELS)
        # Counter checks preserve multiplicity without requiring word order.
        assert not expected - Counter(translated), (code, original.key, expected - Counter(translated))
        for span in set(source) & LABELS.keys():
            label = ' → '.join(translate(key, code).replace('&', '') for key in LABELS[span])
            assert translated.count(label) == source.count(span), (code, original.key, label)


@pytest.mark.parametrize('bad_entry', [None, (), ('digest',), ('digest', None),
                                     ('digest', {'en': None})])
def test_invalid_chapter_entry_uses_complete_original(monkeypatch, topics, bad_entry):
    source = topics[0]
    digest, _ = CHAPTERS[source.key]
    if isinstance(bad_entry, tuple) and len(bad_entry) == 2:
        bad_entry = (digest, bad_entry[1])
    monkeypatch.setitem(CHAPTERS, source.key, bad_entry)
    assert localized_topics((source,), 'en') == ((source,), {source.key})


@pytest.mark.parametrize('bad_row', [None, (), ('title',), ('title', 'body', 'extra'),
                                   (None, 'body'), ('title', None), ('title', ' ')])
def test_invalid_chapter_translation_uses_complete_original(monkeypatch, topics, bad_row):
    source = topics[0]
    digest, rows = CHAPTERS[source.key]
    monkeypatch.setitem(CHAPTERS, source.key, (digest, {**rows, 'en': bad_row}))
    assert localized_topics((source,), 'en') == ((source,), {source.key})
