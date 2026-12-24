"""Vim/Nano offline guides: preserve command syntax and loss-of-data warnings."""
from dataclasses import replace
from types import SimpleNamespace

import pytest
from shelldeck_i18n import LANGUAGES, translate
from shelldeck_program_assist import GUIDES
from shelldeck_program_help import (PROGRAM_HELP, filter_help_sections,
                                    help_sections_for, program_help_content,
                                    program_source_digest)
from shelldeck_program_help_translations import PROGRAM_TRANSLATIONS


@pytest.mark.parametrize('code', LANGUAGES)
def test_editor_guides_complete_and_searchable(code):
    for name, count in (('vim', 29), ('nano', 16)):
        guide = GUIDES[name]
        original = help_sections_for(guide)
        fingerprint, catalog = PROGRAM_TRANSLATIONS[name]
        assert fingerprint == program_source_digest(original)
        assert set(catalog) == set(LANGUAGES) - {'de'}
        sections, fallback = program_help_content(guide, code)
        assert not fallback
        assert sum(len(s.entries) for s in sections) == count
        assert len(sections) == len(original)
        for source, localized in zip(original, sections, strict=True):
            assert len(source.entries) == len(localized.entries)
            assert localized.title.strip()
            for a, b in zip(source.entries, localized.entries, strict=True):
                assert b.description.strip()
                assert bool(a.detail) == bool(b.detail)
                if a.keys.startswith((':', 'Esc ', '/text')):
                    assert a.keys == b.keys
                if code != 'de':
                    assert 'Strg' not in b.keys and 'Pfeiltasten' not in b.keys
                hits = filter_help_sections(sections, b.description)
                assert any(b in hit.entries for hit in hits)
        if code == 'de':
            assert sections == original
        else:
            assert sections != original
        assert help_sections_for(guide) == original
    vim, _ = program_help_content(GUIDES['vim'], code)
    nano, _ = program_help_content(GUIDES['nano'], code)
    assert ':help visual-block' in vim[0].entries[-1].detail
    assert 'Enter' in nano[-1].entries[0].detail
    assert vim[-1].entries[3].keys == 'Esc :q! Enter'
    assert vim[-1].entries[3].detail.strip()
    assert nano[-1].entries[-1].detail.strip()


def test_english_editor_safety_and_key_notation():
    vim, _ = program_help_content(GUIDES['vim'], 'en')
    nano, _ = program_help_content(GUIDES['nano'], 'en')
    assert vim[-1].entries[1].detail == 'Vim stays open if there are unsaved changes.'
    assert vim[-1].entries[3].detail == 'Discards changes in this buffer.'
    assert vim[-1].entries[4].detail == 'Unsaved changes prevent quitting.'
    assert nano[-1].entries[-1].detail == 'If there are changes, Nano asks whether to save.'
    assert vim[0].entries[3].keys == 'v / V / Ctrl+V'
    assert vim[4].entries[2].keys == 'Ctrl+W, then w'
    assert nano[2].entries[-1].keys == 'Ctrl+\\'
    assert nano[-1].entries[-1].keys == 'Ctrl+X'


def test_editor_missing_or_stale_translation_keeps_original(monkeypatch):
    for name in ('vim', 'nano'):
        guide = GUIDES[name]
        base = help_sections_for(guide)
        with monkeypatch.context() as m:
            digest, rows = PROGRAM_TRANSLATIONS[name]
            m.setitem(PROGRAM_TRANSLATIONS, name, (digest, {k: v for k, v in rows.items() if k != 'ar'}))
            assert program_help_content(guide, 'ar') == (base, True)
        with monkeypatch.context() as m:
            altered = (replace(base[0], title='Changed source'), *base[1:])
            m.setitem(PROGRAM_HELP, name, altered)
            assert program_help_content(guide, 'ar') == (altered, True)
        assert not program_help_content(guide, 'ar')[1]


def test_real_editor_dialogs_show_translated_warning_and_fallback(monkeypatch):
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QWidget, QLabel
    from shelldeck_program_help_dialog import ProgramHelpDialog
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    get_test_application()
    parent = QWidget()
    parent.window = SimpleNamespace(ui_language='zh')
    try:
        for name, shortcut in (('vim', 'Esc :q! Enter'), ('nano', 'Ctrl+X')):
            guide = GUIDES[name]
            local, _ = program_help_content(guide, 'zh')
            dialog = ProgramHelpDialog(guide, parent)
            try:
                assert dialog._sections == local
                assert dialog.details.isReadOnly()
                assert not any(label.text().startswith('[DE]') for label in dialog.findChildren(QLabel))
                dialog.search_edit.setText(shortcut)
                entry = next(e for s in local for e in s.entries if e.keys == shortcut)
                assert entry.description in dialog.details.toPlainText()
                assert entry.detail in dialog.details.toPlainText()
            finally:
                dispose_widget(dialog)
            with monkeypatch.context() as m:
                m.delitem(PROGRAM_TRANSLATIONS, name)
                dialog = ProgramHelpDialog(guide, parent)
                try:
                    assert dialog._sections == help_sections_for(guide)
                    assert any(label.text() == '[DE] ' + translate('program_ui.german_only', 'zh')
                               for label in dialog.findChildren(QLabel))
                finally:
                    dispose_widget(dialog)
    finally:
        dispose_widget(parent)
        collect_test_objects()
