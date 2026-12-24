"""Verify actual catalog use and locally traced forwarding boundaries."""
import ast
from functools import lru_cache
import json
from string import Formatter

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate
from test_shelldeck_i18n_audit_21666 import ROOT, _scanner


@lru_cache(maxsize=1)
def records():
    return json.loads((ROOT / 'docs/i18n_dynamic_review.json').read_text(encoding='utf-8'))


@lru_cache(maxsize=1)
def catalog_rows():
    return [row for row in records() if row['status'] == 'catalog_reviewed']


def test_catalog_records_match_actual_scanned_expressions():
    scanner = _scanner()
    result = scanner.compare_dynamic_review(scanner.scan_tree(ROOT)['candidates'], records())
    assert not result['new'] and not result['stale']
    assert len(catalog_rows()) == 108
    assert result['counts']['catalog_reviewed'] == 108
    assert all(row['catalog_keys'] == row['translation_keys']
               for row in result['matched'] if row['status'] == 'catalog_reviewed')
    for row in catalog_rows():
        assert scanner.catalog_expression_evidence(row['expression']) == {
            'catalog_keys': row['catalog_keys'], 'formats': row['formats']}
        assert any(ref['file'] == row['file'] and ref['scope'] == row['scope']
                   for ref in row['sources'])
    assert not scanner.review_source_changes(ROOT, records())


@pytest.mark.parametrize('code', LANGUAGES)
def test_catalog_keys_and_actual_format_arguments_in_every_language(code):
    # Compare keyword arguments at the actual call site, not merely the
    # translated template with the German template.
    for row in catalog_rows():
        for key in row['catalog_keys']:
            assert key in CATALOGS[code] and CATALOGS[code][key].strip(), (code, key)
        for contract in row['formats']:
            key = contract['key']
            value = translate(key, code)
            fields = {field for _, field, _, _ in Formatter().parse(value) if field is not None}
            assert fields == set(contract['fields']), (code, key, fields, contract['fields'])
            # Current calls interpolate scalar strings/numbers, not expressions.
            args = {field: 42 for field in fields}
            assert value.format(**args)
    # This template is passed to the actual workspace-label producer, rather
    # than formatted directly in the scanned sink expression.
    from shelldeck_workspaces import workspace_display_label
    template = translate('workspaces.tab_count', code)
    assert {field for _, field, _, _ in Formatter().parse(template) if field is not None} == {'count'}
    assert workspace_display_label({'name': 'name {raw} 日本語', 'tabs': []}, count_template=template) == (
        'name {raw} 日本語 (' + template.format(count=0) + ')')


def test_reviewed_forwarding_callers_and_source_evidence():
    scanner = _scanner()
    expected = json.loads((ROOT / 'docs/i18n_forwarding_callers.json').read_text(encoding='utf-8'))
    actual = scanner.collect_forwarding_callers(ROOT)
    assert actual == expected
    assert set(actual) == set(scanner.FORWARDING_GROUPS)
    rows = [row for row in records() if row['status'] == 'forwarding_reviewed']
    assert len(rows) == 24
    assert set(row['caller_group'] for row in rows) == set(actual)
    for row in rows:
        scopes = {(ref['file'], ref['scope']) for ref in row['sources']}
        assert {(call['file'], call['scope']) for call in actual[row['caller_group']]} <= scopes
    for group in ('reset_password_prompt_mode', 'reset_interaction_prompt_mode'):
        for item in actual[group]:
            call = ast.parse(item['expression'], mode='eval').body
            assert not call.keywords
            if call.args:
                assert len(call.args) == 1 and isinstance(call.args[0], ast.Call)
                assert scanner.call_name(call.args[0].func) == 'translate'


def test_forwarding_inventory_detects_new_caller_duplicates_and_changed_argument(tmp_path):
    scanner = _scanner()
    src = tmp_path / 'src'; src.mkdir()
    file = src / 'a.py'
    original = 'def f():\n    host.show_status(translate("key", language))\n'
    file.write_text(original, encoding='utf-8')
    initial = scanner.collect_forwarding_callers(tmp_path)
    file.write_text('# comment\n\n' + original, encoding='utf-8')
    assert scanner.collect_forwarding_callers(tmp_path) == initial
    file.write_text(original + '    host.show_status(translate("key", language))\n', encoding='utf-8')
    assert len(scanner.collect_forwarding_callers(tmp_path)['status']) == 2
    file.write_text(original.replace('translate("key", language)', '"German"'), encoding='utf-8')
    assert scanner.collect_forwarding_callers(tmp_path)['status'] != initial['status']
    file.write_text(original, encoding='utf-8')
    (src / 'new.py').write_text('def other():\n    localized_warning(parent, "title", "new", language)\n', encoding='utf-8')
    assert scanner.collect_forwarding_callers(tmp_path)['localized_warning'] != initial['localized_warning']


def test_catalog_evidence_rejects_missing_or_invented_keys_and_format_fields():
    scanner = _scanner()
    source = 'def f():\n    widget.setText(translate("status", language).format(name=value))\n'
    row = scanner.scan_source(source, 'fixture.py')[0]
    record = {**row, 'status': 'catalog_reviewed', 'note': 'checked',
              'sources': [{'file': 'fixture.py', 'scope': 'f', 'fingerprint': 'fixture'}],
              **scanner.catalog_expression_evidence(row['expression'])}
    assert scanner.compare_dynamic_review([row], [record])['counts'] == {'catalog_reviewed': 1}
    for changes in ({'catalog_keys': ['fake']}, {'formats': [{'key': 'status', 'fields': ['other']}]}, {'sources': []}):
        with pytest.raises(ValueError):
            scanner.compare_dynamic_review([row], [{**record, **changes}])
    with pytest.raises(ValueError):
        scanner.catalog_expression_evidence('translate(dynamic_key, language)')
    with pytest.raises(ValueError):
        scanner.catalog_expression_evidence('translate("key", language).format(**values)')
    forwarded = {**row, 'status': 'forwarding_reviewed', 'note': 'checked', 'sources': record['sources']}
    with pytest.raises(ValueError):
        scanner.compare_dynamic_review([row], [forwarded])


def test_conditional_nested_scope_reference(tmp_path):
    scanner = _scanner()
    file = tmp_path / 'fixture.py'
    source = 'def f():\n    if enabled:\n        def nested():\n            return translate("key", language)\n'
    file.write_text(source, encoding='utf-8')
    original = scanner.review_source_fingerprint(tmp_path, 'fixture.py', 'f.nested')
    file.write_text(source.replace('"key"', '"other"'), encoding='utf-8')
    assert scanner.review_source_fingerprint(tmp_path, 'fixture.py', 'f.nested') != original
    with pytest.raises(ValueError):
        scanner.review_source_fingerprint(tmp_path, 'fixture.py', 'nested')


@pytest.mark.parametrize('code', LANGUAGES)
def test_forwarded_catalog_calls_and_bash_status_keys(code):
    scanner = _scanner()
    from shelldeck_help_locale import UI
    actual = json.loads((ROOT / 'docs/i18n_forwarding_callers.json').read_text(encoding='utf-8'))
    bash_calls = []
    for items in actual.values():
        for item in items:
            expr = ast.parse(item['expression'], mode='eval').body
            if scanner.call_name(expr.func) == '_bash_click_status':
                assert isinstance(expr.args[0], ast.Constant)
                bash_calls.append(expr.args[0].value)
            if item['scope'] == 'ShellDeckTerminalWidget._bash_click_status':
                # The only nonliteral key here is the argument of this
                # explicitly inventoried helper; validate all its local callers.
                assert ast.unparse(expr) == "show_status(translate(key, getattr(getattr(self, 'window', None), 'ui_language', 'de')))"
                continue
            evidence = scanner.catalog_expression_evidence(item['expression'])
            assert all(key in CATALOGS[code] for key in evidence['catalog_keys'])
            for contract in evidence['formats']:
                template = CATALOGS[code][contract['key']]
                assert {field for _, field, _, _ in Formatter().parse(template) if field is not None} == set(contract['fields'])
                assert template.format(**{field: 42 for field in contract['fields']})
            for call in ast.walk(expr):
                if isinstance(call, ast.Call) and scanner.call_name(call.func) == 'help_label':
                    assert isinstance(call.args[0], ast.Constant)
                    assert call.args[0].value in UI[code]
    assert bash_calls and all(key in CATALOGS[code] for key in bash_calls)
