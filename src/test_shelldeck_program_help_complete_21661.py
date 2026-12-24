"""Final offline help coverage and multiplexer safety regression."""
from dataclasses import replace
from types import SimpleNamespace

import pytest
from shelldeck_i18n import LANGUAGES, translate
from shelldeck_help_center import topics_from_plain_help
from shelldeck_help_locale import CHAPTERS, localized_topics, source_digest
from shelldeck_program_assist import GUIDES
from shelldeck_program_help import (PROGRAM_HELP, filter_help_sections,
                                    help_sections_for, program_help_content,
                                    program_source_digest)
from shelldeck_program_help_translations import PROGRAM_TRANSLATIONS
from test_shelldeck_help_center_295 import _help_text


@pytest.mark.parametrize('code', LANGUAGES)
def test_complete_offline_help_in_every_language(code):
    base_topics = topics_from_plain_help(_help_text())
    assert len(base_topics) == 32
    assert set(CHAPTERS) == {topic.key for topic in base_topics}
    topics, fallback = localized_topics(base_topics, code)
    assert not fallback
    for source, target in zip(base_topics, topics, strict=True):
        digest, catalog = CHAPTERS[source.key]
        assert digest == source_digest(source)
        assert set(catalog) == set(LANGUAGES) - {'de'}
        assert target.key == source.key
        assert target.title.strip() and target.body.strip()
        assert (target == source) == (code == 'de')
    assert set(PROGRAM_TRANSLATIONS) == set(PROGRAM_HELP)
    assert len(PROGRAM_HELP) == 13
    assert sum(len(s.entries) for v in PROGRAM_HELP.values() for s in v) == 144
    assert sum(len(catalog) for _, catalog in CHAPTERS.values()) == 672
    assert sum(len(rows) * sum(len(s.entries) for s in PROGRAM_HELP[name])
               for name, (_, rows) in PROGRAM_TRANSLATIONS.items()) == 3024
    for name in PROGRAM_HELP:
        guide = GUIDES[name]
        base = help_sections_for(guide)
        digest, catalog = PROGRAM_TRANSLATIONS[name]
        assert digest == program_source_digest(base)
        assert set(catalog) == set(LANGUAGES) - {'de'}
        local, fallback = program_help_content(guide, code)
        assert not fallback
        assert (local == base) == (code == 'de')
        for original, localized in zip(base, local, strict=True):
            assert localized.title.strip()
            for source, target in zip(original.entries, localized.entries, strict=True):
                assert target.description.strip()
                assert bool(target.detail.strip()) == bool(source.detail.strip())
                if name in ('tmux', 'screen'):
                    expected = source.keys if code == 'de' else (
                        source.keys.replace('Strg+', 'Ctrl+').replace(', dann ', ', then ')
                        .replace('Pfeiltaste', 'Arrow key').replace('Prefix geaendert?', 'Prefix changed?'))
                    assert target.keys == expected
                    assert any(target in section.entries for section in filter_help_sections(local, target.keys))
                    for token in ('~/.tmux.conf', '~/.screenrc'):
                        if token in source.description:
                            assert token in target.description
                    if 'ShellDeck' in source.detail:
                        assert 'ShellDeck' in target.detail
        assert help_sections_for(guide) == base


def test_english_multiplexer_safety_and_examples():
    for name, prefix, path in (('tmux', 'Ctrl+B', '~/.tmux.conf'), ('screen', 'Ctrl+A', '~/.screenrc')):
        local, fallback = program_help_content(GUIDES[name], 'en')
        assert not fallback
        assert local[0].entries[-1].detail == 'Closes the programs running in it!'
        assert local[1].entries[0].keys == prefix + ', then d'
        assert 'remain active' in local[1].entries[0].detail
        assert path in local[2].entries[0].description
        assert local[2].entries[0].detail == 'The ShellDeck detach button uses the default prefix.'
        assert 'programs' in local[2].entries[-1].detail
    tmux, _ = program_help_content(GUIDES['tmux'], 'en')
    screen, _ = program_help_content(GUIDES['screen'], 'en')
    assert tmux[0].entries[-1].keys == 'tmux kill-session -t arbeit'
    assert screen[0].entries[-1].keys == 'screen -S arbeit -X quit'
    assert 'confirmation prompt' in tmux[-1].entries[-1].detail
    assert screen[-1].entries[-1].detail.startswith('Warning:')


def test_multiplexer_fallback_preserves_complete_source(monkeypatch):
    for name in ('tmux', 'screen'):
        guide = GUIDES[name]
        base = help_sections_for(guide)
        digest, rows = PROGRAM_TRANSLATIONS[name]
        with monkeypatch.context() as m:
            m.setitem(PROGRAM_TRANSLATIONS, name, (digest, {k: v for k, v in rows.items() if k != 'zh'}))
            assert program_help_content(guide, 'zh') == (base, True)
        with monkeypatch.context() as m:
            modified = (replace(base[0], title='Changed source'), *base[1:])
            m.setitem(PROGRAM_HELP, name, modified)
            assert program_help_content(guide, 'zh') == (modified, True)
        with monkeypatch.context() as m:
            title, records = rows['zh'][0]
            missing_warning = (title, (*records[:-1], (records[-1][0], '')))
            m.setitem(PROGRAM_TRANSLATIONS, name, (digest, {**rows, 'zh': (missing_warning, *rows['zh'][1:])}))
            assert program_help_content(guide, 'zh') == (base, True)
        assert not program_help_content(guide, 'zh')[1]


def test_real_multiplexer_dialogs_read_only_and_fallback(monkeypatch):
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QWidget, QLabel
    from shelldeck_program_help_dialog import ProgramHelpDialog
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    get_test_application()
    parent = QWidget()
    parent.window = SimpleNamespace(ui_language='zh')
    try:
        for name in ('tmux', 'screen'):
            guide = GUIDES[name]
            local, _ = program_help_content(guide, 'zh')
            dialog = ProgramHelpDialog(guide, parent)
            try:
                assert dialog._sections == local
                assert dialog.details.isReadOnly()
                assert not any(label.text().startswith('[DE]') for label in dialog.findChildren(QLabel))
                entry = local[0].entries[-1]
                dialog.search_edit.setText(entry.keys)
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
