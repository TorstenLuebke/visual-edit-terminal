"""Dynamic review inventory and fail-closed program help localization."""
from collections import Counter
from dataclasses import replace
import json
from types import SimpleNamespace

import pytest
from shelldeck_i18n import LANGUAGES, translate
from shelldeck_i18n_program_fallback import PROGRAM_FALLBACK_ROWS
from shelldeck_program_assist import GUIDES
from shelldeck_program_help import PROGRAM_HELP, help_sections_for, program_help_content
from shelldeck_program_help_translations import PROGRAM_TRANSLATIONS
from test_shelldeck_i18n_audit_21666 import _scanner, ROOT


@pytest.mark.parametrize('code', LANGUAGES)
def test_custom_help_heading_preserves_user_content(code):
    heading, note = PROGRAM_FALLBACK_ROWS[code]
    assert heading == translate('program_ui.custom_heading', code)
    assert note in translate('help.language_body', code)
    guide = SimpleNamespace(name='custom', help_text='echo {raw} 日本語 فارسی\n<script>user text</script>')
    base = help_sections_for(guide)
    result, fallback = program_help_content(guide, code)
    assert not fallback
    assert result == (replace(base[0], title=heading),)
    assert result[0].entries == base[0].entries
    structured = SimpleNamespace(name='custom', help_text='unchanged',
                                 help_sections=(('Bedienhinweise', (('q', 'Eigener Text', 'Details {raw}'),)),))
    assert program_help_content(structured, code) == (help_sections_for(structured), False)
    assert program_help_content(None, code) == ((), False)


@pytest.mark.parametrize('name', tuple(PROGRAM_HELP))
@pytest.mark.parametrize('invalid', [None, 42, 'not a record', (), ('digest',),
                                     ('digest', {}, 'extra'), ('digest', None), ('digest', [])])
def test_invalid_program_catalog_outer_record_preserves_complete_source(name, invalid, monkeypatch):
    guide = GUIDES[name]
    original = help_sections_for(guide)
    digest, rows = PROGRAM_TRANSLATIONS[name]
    if isinstance(invalid, tuple) and len(invalid) == 2:
        invalid = (digest, invalid[1])
    with monkeypatch.context() as m:
        m.setitem(PROGRAM_TRANSLATIONS, name, invalid)
        for code in ('en', 'ar', 'fa', 'zh'):
            assert program_help_content(guide, code) == (original, True)
        assert program_help_content(guide, 'de') == (original, False)
    assert not program_help_content(guide, 'fa')[1]


def test_new_form_and_progress_surfaces():
    rows = _scanner().scan_source('''
class Window:
    def build(self):
        form.addRow('Untranslated label', field)
        form.addRow(translate('label', language), field)
        form.addRow(widget)
        bar.setFormat('Untranslated status')
        bar.setFormat(translate('progress', language))
        highlighter.setFormat(start, length, style)
''', 'fixture.py')
    assert Counter(row['kind'] for row in rows) == {'literal': 2, 'translated': 2}
    assert {row['call'] for row in rows} == {'addRow', 'setFormat'}
    assert all(row['scope'] == 'Window.build' for row in rows)


def test_dynamic_review_detects_new_changed_removed_and_duplicate_candidates():
    scanner = _scanner()
    source = 'def f():\n    widget.setText(f"{value}")\n'
    row = scanner.scan_source(source, 'fixture.py')[0]
    record = {**row, 'status': 'pending_trace', 'note': 'Caller not traced'}
    shifted = scanner.scan_source('\n\n' + source, 'fixture.py')
    result = scanner.compare_dynamic_review(shifted, [record])
    assert result['counts'] == {'pending_trace': 1}
    assert not result['new'] and not result['stale']
    changed = scanner.scan_source(source.replace('{value}', 'German {value}'), 'fixture.py')
    result = scanner.compare_dynamic_review(changed, [record])
    assert result['new'] == changed and result['stale'] == [record]
    duplicate = scanner.scan_source(source + '    widget.setText(f"{value}")\n', 'fixture.py')
    result = scanner.compare_dynamic_review(duplicate, [record])
    assert len(result['matched']) == 1 and len(result['new']) == 1
    assert scanner.compare_dynamic_review([], [record])['stale'] == [record]
    renamed = scanner.scan_source(source.replace('def f', 'def g'), 'fixture.py')
    assert scanner.compare_dynamic_review(renamed, [record])['new'] == renamed
    with pytest.raises(ValueError):
        scanner.compare_dynamic_review(shifted, [{**record, 'status': 'pretend_complete'}])


def test_review_ledger_covers_current_inventory_without_claiming_completeness():
    scanner = _scanner()
    review = json.loads((ROOT / 'docs/i18n_dynamic_review.json').read_text(encoding='utf-8'))
    candidates = scanner.scan_tree(ROOT)['candidates']
    result = scanner.compare_dynamic_review(candidates, review)
    assert not result['new'], result['new']
    assert not result['stale'], result['stale']
    assert len(result['matched']) == 507
    assert result['counts'] == {'fragment_reviewed': 52, 'catalog_reviewed': 109,
                                'action_reviewed': 143, 'nontext_parent': 25,
                                'traced_helper': 56, 'data_reviewed': 98, 'forwarding_reviewed': 24}
    assert all(row['literal_fragments'] for row in result['matched'] if row['status'] == 'fragment_reviewed')
    assert all(row['translation_keys'] for row in result['matched'] if row['status'] == 'catalog_reviewed')
    assert all(row['call'] == 'addAction' for row in result['matched'] if row['status'] == 'action_reviewed')
