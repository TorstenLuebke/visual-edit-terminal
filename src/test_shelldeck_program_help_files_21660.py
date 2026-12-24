"""Micro and Midnight Commander help: offline, complete, safe and revision-pinned."""
from dataclasses import replace
from types import SimpleNamespace

import pytest
from shelldeck_i18n import LANGUAGES, translate
from shelldeck_program_assist import GUIDES
from shelldeck_program_help import (PROGRAM_HELP, filter_help_sections,
                                    help_sections_for, program_help_content,
                                    program_source_digest)
from shelldeck_program_help_translations import PROGRAM_TRANSLATIONS

PROGRAMS = {'micro': 10, 'mc': 9}


@pytest.mark.parametrize('code', LANGUAGES)
def test_file_editor_help_complete_and_searchable(code):
    for name, count in PROGRAMS.items():
        guide = GUIDES[name]
        base = help_sections_for(guide)
        fingerprint, catalog = PROGRAM_TRANSLATIONS[name]
        assert fingerprint == program_source_digest(base)
        assert set(catalog) == set(LANGUAGES) - {'de'}
        local, fallback = program_help_content(guide, code)
        assert not fallback
        assert sum(len(s.entries) for s in local) == count
        for original, localized in zip(base, local, strict=True):
            assert localized.title.strip()
            for source, target in zip(original.entries, localized.entries, strict=True):
                assert target.description.strip()
                assert bool(target.detail.strip()) == bool(source.detail.strip())
                if code == 'de':
                    assert target == source
                else:
                    assert target.keys == source.keys.replace('Strg+', 'Ctrl+').replace('Pfeiltasten', 'Arrow keys')
                assert any(target in section.entries for section in filter_help_sections(local, target.description))
                if 'open datei' in source.detail:
                    assert all(command in target.detail for command in ('help', 'quit', 'open datei'))
        assert (local == base) == (code == 'de')
        assert help_sections_for(guide) == base
    micro, _ = program_help_content(GUIDES['micro'], code)
    mc, _ = program_help_content(GUIDES['mc'], code)
    assert micro[-1].entries[-1].detail.strip()
    assert mc[1].entries[-1].keys == 'F8'
    assert mc[1].entries[-1].detail.strip()


def test_english_safety_and_examples():
    micro, _ = program_help_content(GUIDES['micro'], 'en')
    mc, _ = program_help_content(GUIDES['mc'], 'en')
    assert micro[0].entries[1].detail == 'Depends on clipboard settings.'
    assert micro[1].entries[1].detail == 'Example: help, quit or open datei.'
    assert micro[1].entries[2].detail == 'Bindings can be configured.'
    assert micro[-1].entries[-1].detail == 'Pay attention to the prompt if there are unsaved changes.'
    assert micro[-1].entries[-1].keys == 'Ctrl+Q'
    assert mc[0].entries[-1].detail == 'When the subshell is active.'
    assert mc[1].entries[-1].detail == 'Check the destination and selection carefully beforehand.'
    assert mc[1].entries[-1].keys == 'F8'
    assert mc[-1].entries[-1].keys == 'F10'


def test_missing_stale_or_incomplete_file_editor_help_fallback(monkeypatch):
    for name in PROGRAMS:
        guide = GUIDES[name]
        base = help_sections_for(guide)
        fingerprint, rows = PROGRAM_TRANSLATIONS[name]
        with monkeypatch.context() as m:
            m.setitem(PROGRAM_TRANSLATIONS, name, (fingerprint, {k: v for k, v in rows.items() if k != 'zh'}))
            assert program_help_content(guide, 'zh') == (base, True)
        with monkeypatch.context() as m:
            altered = (replace(base[0], title='Changed source'), *base[1:])
            m.setitem(PROGRAM_HELP, name, altered)
            assert program_help_content(guide, 'zh') == (altered, True)
        # Dropping a safety detail invalidates the entire translation.
        si, ei = (2, 2) if name == 'micro' else (1, 3)
        translated = list(rows['zh'])
        title, section = translated[si]
        section = list(section)
        section[ei] = (section[ei][0], '')
        translated[si] = (title, tuple(section))
        with monkeypatch.context() as m:
            m.setitem(PROGRAM_TRANSLATIONS, name, (fingerprint, {**rows, 'zh': tuple(translated)}))
            assert program_help_content(guide, 'zh') == (base, True)
        assert not program_help_content(guide, 'zh')[1]


def test_real_file_editor_dialogs_show_safety_text_and_fallback(monkeypatch):
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QWidget, QLabel
    from shelldeck_program_help_dialog import ProgramHelpDialog
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    get_test_application()
    parent = QWidget()
    parent.window = SimpleNamespace(ui_language='zh')
    try:
        for name, shortcut in (('micro', 'Ctrl+Q'), ('mc', 'F8')):
            guide = GUIDES[name]
            local, _ = program_help_content(guide, 'zh')
            dialog = ProgramHelpDialog(guide, parent)
            try:
                assert dialog._sections == local
                assert dialog.details.isReadOnly()
                assert not any(label.text().startswith('[DE]') for label in dialog.findChildren(QLabel))
                entry = next(e for s in local for e in s.entries if e.keys == shortcut)
                dialog.search_edit.setText(shortcut)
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
