"""Process-monitor help is complete, read-only and retains safety notes."""
from dataclasses import replace
from types import SimpleNamespace

import pytest
from shelldeck_i18n import LANGUAGES, translate
from shelldeck_program_assist import GUIDES
from shelldeck_program_help import (PROGRAM_HELP, filter_help_sections,
                                    help_sections_for, program_help_content,
                                    program_source_digest)
from shelldeck_program_help_translations import PROGRAM_TRANSLATIONS

MONITORS = {'htop': 11, 'top': 9, 'btop': 7}
KEYS = {'Pfeiltasten / Bild auf, ab': 'Arrow keys / Page Up, Page Down',
        'Pfeiltasten': 'Arrow keys', 'Leertaste': 'Space', 'Maus': 'Mouse',
        'Prozess auswaehlen': 'Select process', 'Menue: Optionen': 'Menu: Options',
        'Esc / Menue': 'Esc / Menu'}


@pytest.mark.parametrize('code', LANGUAGES)
def test_monitor_help_complete_and_searchable(code):
    for name, count in MONITORS.items():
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
                assert target.keys == (source.keys if code == 'de' else KEYS.get(source.keys, source.keys))
                assert any(target in section.entries for section in filter_help_sections(local, target.description))
                if 'nice' in source.description.lower():
                    assert 'nice' in target.description.lower()
                if 'PID' in source.detail:
                    assert 'PID' in target.detail
        assert (local == base) == (code == 'de')
        assert help_sections_for(guide) == base


def test_english_safety_and_version_notes():
    htop, _ = program_help_content(GUIDES['htop'], 'en')
    top, _ = program_help_content(GUIDES['top'], 'en')
    btop, _ = program_help_content(GUIDES['btop'], 'en')
    assert htop[0].entries[-1].detail == 'Tags may affect multiple actions.'
    assert htop[-1].entries[0].detail == 'Warning: terminating other processes may cause data loss.'
    assert htop[-1].entries[1].detail == 'Permissions may be required.'
    assert top[1].entries[-1].detail == 'Availability depends on the top version.'
    assert top[-1].entries[0].detail == 'You are prompted for PID and signal.'
    assert btop[0].entries[-1].detail == 'When mouse support is enabled.'
    assert btop[1].entries[0].detail == 'Keys and menus may vary by version.'


def test_monitor_missing_and_changed_source_fallback(monkeypatch):
    for name in MONITORS:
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
        assert not program_help_content(guide, 'zh')[1]


def test_real_monitor_help_read_only_search_and_fallback(monkeypatch):
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QWidget, QLabel
    from shelldeck_program_help_dialog import ProgramHelpDialog
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    get_test_application()
    parent = QWidget()
    parent.window = SimpleNamespace(ui_language='zh')
    try:
        for name in MONITORS:
            guide = GUIDES[name]
            local, _ = program_help_content(guide, 'zh')
            dialog = ProgramHelpDialog(guide, parent)
            try:
                assert dialog._sections == local
                assert dialog.details.isReadOnly()
                assert not any(label.text().startswith('[DE]') for label in dialog.findChildren(QLabel))
                entry = local[1].entries[0]
                dialog.search_edit.setText(entry.description)
                assert entry.description in dialog.details.toPlainText()
                assert entry.keys in dialog.details.toPlainText()
                if entry.detail:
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
