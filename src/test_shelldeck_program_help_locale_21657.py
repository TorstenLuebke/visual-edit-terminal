"""Offline program help must be complete, revision-pinned and read-only."""
from dataclasses import replace
from types import SimpleNamespace

import pytest
from shelldeck_i18n import LANGUAGES, translate
from shelldeck_program_assist import GUIDES
from shelldeck_program_help import (PROGRAM_HELP, filter_help_sections, help_sections_for,
                                    program_help_content, program_source_digest)
from shelldeck_program_help_translations import PROGRAM_TRANSLATIONS

FIRST = ('less', 'more', 'man', 'watch')
DISPLAY_KEYS = {'Leertaste': 'Space', 'Leertaste / b': 'Space / b', 'Strg+C': 'Ctrl+C'}
EDITOR_DISPLAY_KEYS = {'Normalmodus': 'Normal mode',
 'v / V / Strg+V': 'v / V / Ctrl+V',
 'h j k l / Pfeiltasten': 'h j k l / Arrow keys',
 'Strg+F / Strg+B': 'Ctrl+F / Ctrl+B',
 'u / Strg+R': 'u / Ctrl+R',
 'Strg+W, dann w': 'Ctrl+W, then w',
 'Pfeiltasten': 'Arrow keys',
 'Strg+A / Strg+E': 'Ctrl+A / Ctrl+E',
 'Strg+Y / Strg+V': 'Ctrl+Y / Ctrl+V',
 'Strg+_': 'Ctrl+_',
 'Strg+K': 'Ctrl+K',
 'Strg+U': 'Ctrl+U',
 'Strg+W': 'Ctrl+W',
 'Strg+\\': 'Ctrl+\\',
 'Strg+O': 'Ctrl+O',
 'Strg+R': 'Ctrl+R',
 'Strg+G': 'Ctrl+G',
 'Strg+X': 'Ctrl+X'}

MONITOR_DISPLAY_KEYS = {'Pfeiltasten / Bild auf, ab': 'Arrow keys / Page Up, Page Down',
 'Pfeiltasten': 'Arrow keys',
 'Leertaste': 'Space',
 'Maus': 'Mouse',
 'Prozess auswaehlen': 'Select process',
 'Menue: Optionen': 'Menu: Options',
 'Esc / Menue': 'Esc / Menu'}

FILE_EDITOR_DISPLAY_KEYS = {'Pfeiltasten': 'Arrow keys',
 'Pfeiltasten / Enter': 'Arrow keys / Enter',
 'Strg+C / Strg+V': 'Ctrl+C / Ctrl+V',
 'Strg+Z / Strg+Y': 'Ctrl+Z / Ctrl+Y',
 'Strg+A': 'Ctrl+A',
 'Strg+F': 'Ctrl+F',
 'Strg+E': 'Ctrl+E',
 'Strg+G': 'Ctrl+G',
 'Strg+S': 'Ctrl+S',
 'Strg+O': 'Ctrl+O',
 'Strg+Q': 'Ctrl+Q'}

MULTIPLEXER_DISPLAY_KEYS = {'Strg+B, dann d': 'Ctrl+B, then d',
 'Strg+B, dann c': 'Ctrl+B, then c',
 'Strg+B, dann n / p': 'Ctrl+B, then n / p',
 'Strg+B, dann % / "': 'Ctrl+B, then % / "',
 'Strg+B, dann Pfeiltaste': 'Ctrl+B, then Arrow key',
 'Strg+B, dann ?': 'Ctrl+B, then ?',
 'Prefix geaendert?': 'Prefix changed?',
 'Strg+B, dann x': 'Ctrl+B, then x',
 'Strg+A, dann d': 'Ctrl+A, then d',
 'Strg+A, dann c': 'Ctrl+A, then c',
 'Strg+A, dann n / p': 'Ctrl+A, then n / p',
 'Strg+A, dann "': 'Ctrl+A, then "',
 'Strg+A, dann ?': 'Ctrl+A, then ?',
 'Strg+A, dann k': 'Ctrl+A, then k'}

@pytest.mark.parametrize('code', LANGUAGES)
def test_program_translation_coverage_and_original_examples(code):
    assert set(FIRST) <= set(PROGRAM_TRANSLATIONS) <= set(PROGRAM_HELP)
    for name in PROGRAM_TRANSLATIONS:
        guide = GUIDES[name]
        base = help_sections_for(guide)
        fingerprint, catalog = PROGRAM_TRANSLATIONS[name]
        assert fingerprint == program_source_digest(base)
        assert set(catalog) == set(LANGUAGES) - {'de'}
        local, fallback = program_help_content(guide, code)
        assert not fallback
        if code == 'de':
            assert local == base
            continue
        assert len(local) == len(base)
        assert local != base
        for original, translated, data in zip(base, local, catalog[code], strict=True):
            assert translated.title == data[0] and translated.title.strip()
            assert len(translated.entries) == len(original.entries)
            for source, target, row in zip(original.entries, translated.entries, data[1], strict=True):
                if name in ("vim", "nano"):
                    key_labels = EDITOR_DISPLAY_KEYS
                elif name in ("htop", "top", "btop"):
                    key_labels = MONITOR_DISPLAY_KEYS
                elif name in ("micro", "mc"):
                    key_labels = FILE_EDITOR_DISPLAY_KEYS
                elif name in ("tmux", "screen"):
                    key_labels = MULTIPLEXER_DISPLAY_KEYS
                else:
                    key_labels = DISPLAY_KEYS
                assert target.keys == key_labels.get(source.keys, source.keys)
                assert (target.description, target.detail) == row
                assert target.description.strip()
                assert bool(target.detail.strip()) == bool(source.detail.strip())
                assert target in tuple(e for s in filter_help_sections(local, target.keys) for e in s.entries)
        assert help_sections_for(guide) == base


def test_english_reference_and_safety_text():
    more, _ = program_help_content(GUIDES['more'], 'en')
    assert more[0].entries[2].detail == 'Confirm with Enter; options depend on the implementation.'
    less, _ = program_help_content(GUIDES['less'], 'en')
    assert less[-1].entries[-1].keys == 'less -N datei'
    assert 'do not type it' in less[-1].entries[-1].detail
    man, _ = program_help_content(GUIDES['man'], 'en')
    assert man[0].entries[1].keys == 'man 5 passwd'
    assert 'default pager' in man[1].entries[0].detail
    watch, _ = program_help_content(GUIDES['watch'], 'en')
    assert watch[0].entries[1].keys == 'watch -n 2 BEFEHL'
    assert 'two seconds' in watch[0].entries[1].description
    assert 'not necessarily terminate' in watch[-1].entries[0].detail


def test_missing_stale_and_incomplete_catalog_uses_whole_german_original(monkeypatch):
    guide = GUIDES['less']
    base = help_sections_for(guide)
    digest, rows = PROGRAM_TRANSLATIONS['less']
    localized = program_help_content(guide, 'zh')
    with monkeypatch.context() as m:
        m.delitem(PROGRAM_TRANSLATIONS, 'less')
        assert program_help_content(guide, 'zh') == (base, True)
    with monkeypatch.context() as m:
        m.setitem(PROGRAM_HELP, 'less', (replace(base[0], title='Changed source'), *base[1:]))
        assert program_help_content(guide, 'zh') == (PROGRAM_HELP['less'], True)
    with monkeypatch.context() as m:
        m.setitem(PROGRAM_TRANSLATIONS, 'less', (digest, {**rows, 'zh': rows['zh'][:-1]}))
        assert program_help_content(guide, 'zh') == (base, True)
    with monkeypatch.context() as m:
        title, section_rows = rows['zh'][0]
        bad = (title, (*section_rows[:-1], (section_rows[-1][0], '')))
        m.setitem(PROGRAM_TRANSLATIONS, 'less', (digest, {**rows, 'zh': (bad, *rows['zh'][1:])}))
        assert program_help_content(guide, 'zh') == (base, True)
    assert program_help_content(guide, 'zh') == localized


def test_custom_and_unknown_guide_remain_unchanged():
    guide = SimpleNamespace(name='myviewer', help_text='<script>raw user text</script>')
    base = help_sections_for(guide)
    for code in LANGUAGES:
        localized, fallback = program_help_content(guide, code)
        assert not fallback
        assert localized == (replace(base[0], title=translate('program_ui.custom_heading', code)),)
        assert localized[0].entries == base[0].entries
        assert program_help_content(None, code) == ((), False)
    assert program_help_content(GUIDES['more'], 'not-a-language') == (help_sections_for(GUIDES['more']), False)


def test_real_program_help_localized_search_and_fallback(monkeypatch):
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QWidget, QLabel
    from shelldeck_program_help_dialog import ProgramHelpDialog
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    get_test_application()
    parent = QWidget()
    parent.window = SimpleNamespace(ui_language='zh')
    try:
        guide = GUIDES['less']
        local, _ = program_help_content(guide, 'zh')
        dialog = ProgramHelpDialog(guide, parent)
        try:
            assert dialog._sections == local
            assert not any(label.text().startswith('[DE]') for label in dialog.findChildren(QLabel))
            assert local[0].title in dialog.details.toPlainText()
            dialog.search_edit.setText(local[1].entries[0].description)
            assert dialog.topic_list.count() == 1
            assert local[1].entries[0].keys in dialog.details.toPlainText()
        finally:
            dispose_widget(dialog)
        with monkeypatch.context() as m:
            m.delitem(PROGRAM_TRANSLATIONS, 'less')
            fallback = ProgramHelpDialog(guide, parent)
            try:
                assert fallback._sections == help_sections_for(guide)
                assert any(label.text() == '[DE] ' + translate('program_ui.german_only', 'zh')
                           for label in fallback.findChildren(QLabel))
            finally:
                dispose_widget(fallback)
    finally:
        dispose_widget(parent)
        collect_test_objects()
