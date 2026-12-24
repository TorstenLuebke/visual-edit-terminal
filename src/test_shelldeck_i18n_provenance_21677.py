"""Explicit producer evidence must be invalidated when its source changes."""
import json
import pytest
from test_shelldeck_i18n_audit_21666 import ROOT, _scanner


def test_producer_change_is_visible_even_when_sink_stays_identical(tmp_path):
    scanner = _scanner()
    path = tmp_path / 'fixture.py'
    source = ('def producer(language):\n'
              '    return translate("label", language)\n\n'
              'def display(widget, language):\n'
              '    widget.setText(producer(language))\n')
    path.write_text(source, encoding='utf-8')
    row = scanner.scan_source(source, 'fixture.py')[0]
    ref = {'file': 'fixture.py', 'scope': 'producer',
           'fingerprint': scanner.review_source_fingerprint(tmp_path, 'fixture.py', 'producer')}
    record = {**row, 'status': 'traced_helper', 'note': 'Producer inspected', 'sources': [ref]}
    assert not scanner.review_source_changes(tmp_path, [record])
    path.write_text('\n# comment\n' + source, encoding='utf-8')
    assert not scanner.review_source_changes(tmp_path, [record])
    changed = source.replace('translate("label", language)', '"Untranslated"')
    path.write_text(changed, encoding='utf-8')
    result = scanner.compare_dynamic_review(scanner.scan_source(changed, 'fixture.py'), [record])
    assert not result['new'] and not result['stale']
    changes = scanner.review_source_changes(tmp_path, [record])
    assert len(changes) == 1 and changes[0]['source'] == ref
    assert changes[0]['current_fingerprint'] != ref['fingerprint']
    path.write_text(changed.replace('def producer(', 'def renamed('), encoding='utf-8')
    assert scanner.review_source_changes(tmp_path, [record])[0]['current_fingerprint'] is None
    path.unlink()
    assert scanner.review_source_changes(tmp_path, [record])[0]['current_fingerprint'] is None


@pytest.mark.parametrize('name', ('../outside.py', '/outside.py', 'data.txt'))
def test_source_reference_stays_inside_project(tmp_path, name):
    with pytest.raises(ValueError):
        _scanner().review_source_fingerprint(tmp_path, name, 'producer')


def test_reviewed_producers_match_actual_source():
    scanner = _scanner()
    records = json.loads((ROOT / 'docs/i18n_dynamic_review.json').read_text(encoding='utf-8'))
    evidence = [row for row in records if row.get('sources')]
    assert len(evidence) == 334
    assert sum(row['status'] == 'traced_helper' for row in evidence) == 33
    assert sum(row['status'] == 'data_reviewed' for row in evidence) == 29
    assert all(any(ref['file'] == row['file'] and ref['scope'] == row['scope']
                   for ref in row['sources']) for row in evidence)
    assert not scanner.review_source_changes(ROOT, records)
    assert sum(row['status'] == 'pending_trace' for row in records) == 0
    assert sum(row['status'] == 'action_reference' for row in records) == 0
    assert sum(row['status'] == 'action_reviewed' for row in evidence) == 140
    assert sum(row['status'] == 'translation_reference' for row in records) == 0
    assert sum(row['status'] == 'catalog_reviewed' for row in evidence) == 108
    assert sum(row['status'] == 'forwarding_reviewed' for row in evidence) == 24
