"""Verify reviewed QAction origins, not only the addAction call sites."""
import ast
from collections import Counter
from functools import lru_cache
import json
from types import SimpleNamespace

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate, update_labels
from test_shelldeck_i18n_audit_21666 import ROOT, _scanner


@lru_cache(maxsize=None)
def scope_ast(filename, scope):
    node = ast.parse((ROOT / filename).read_text(encoding='utf-8'))
    for name in scope.split('.'):
        node = next(child for child in node.body
                    if isinstance(child, (ast.ClassDef, ast.FunctionDef)) and child.name == name)
    return node


def records():
    return json.loads((ROOT / 'docs/i18n_dynamic_review.json').read_text(encoding='utf-8'))


def keys_in(node):
    return {call.args[0].value for call in ast.walk(node)
            if isinstance(call, ast.Call) and isinstance(call.func, ast.Name)
            and call.func.id == 'translate' and call.args
            and isinstance(call.args[0], ast.Constant) and isinstance(call.args[0].value, str)}


def constructor_labels(node, names):
    assignments = sorted((item for item in ast.walk(node)
                          if isinstance(item, ast.Assign) and isinstance(item.value, ast.Call)
                          and isinstance(item.value.func, ast.Name) and item.value.func.id == 'QAction'
                          and any(ast.unparse(target) in names for target in item.targets)),
                         key=lambda item: item.lineno)
    return [item.value.args[0] for item in assignments]


def bound_action_keys():
    init = scope_ast('src/main.py', 'TerminalWindow.__init__')
    targets = next(item.value for item in ast.walk(init) if isinstance(item, ast.Assign)
                   and any(isinstance(target, ast.Attribute) and target.attr == '_language_targets'
                           for target in item.targets))
    return {ast.unparse(row.elts[1].value): row.elts[0].value for row in targets.elts
            if row.elts[1].attr == 'setText'}


def test_all_reviewed_actions_have_actual_constructor_and_catalog_evidence():
    reviewed = [row for row in records() if row['status'] == 'action_reviewed']
    assert len(reviewed) == 143
    assert Counter(row['scope'] for row in reviewed) == {
        'TerminalWindow.__init__': 62, 'TerminalWindow.rebuild_move_view_menu': 2,
        'TerminalWindow.rebuild_saved_paths_menu': 10, 'TerminalWindow.rebuild_profiles_menu': 6,
        'TerminalWindow.rebuild_workspaces_menu': 5, 'TerminalWindow.show_tab_context_menu': 10,
        'TerminalWindow.rebuild_new_backend_tab_menu': 2, 'CommandHistoryDialog.show_context_menu': 1,
        'ShellDeckTerminalWidget.show_terminal_context_menu': 31,
        'ShellDeckTerminalWidget.show_command_task_context_menu': 13,
        'CommandEditorPanel.create_editor_context_menu': 1,
    }
    pane_order = scope_ast('src/main.py', 'TerminalWindow.view_mode_pane_order')
    pane_keys = {'view.' + item.value for ret in ast.walk(pane_order) if isinstance(ret, ast.Return)
                 and isinstance(ret.value, ast.List) for item in ret.value.elts}
    pane_keys |= {'view.horizontal_target', 'view.vertical_target', 'view.grid_target'}
    bound = bound_action_keys()
    for row in reviewed:
        node = scope_ast(row['file'], row['scope'])
        names = {row['expression']}
        if row['scope'] == 'CommandHistoryDialog.show_context_menu':
            names = {'load_action', 'copy_action', 'delete_action', 'delete_filtered_action'}
        if row['scope'] == 'CommandEditorPanel.create_editor_context_menu':
            names = {'undo', 'redo', 'cut', 'copy', 'paste', 'delete', 'select_all'}
        labels = constructor_labels(node, names)
        assert labels and row['action_labels'] == [ast.unparse(label) for label in labels]
        expected = set().union(*(keys_in(label) for label in labels))
        if row['scope'] == 'TerminalWindow.__init__' and row['expression'] != 'action':
            expected = {bound[row['expression']]}
        if row['scope'] in {'TerminalWindow.rebuild_move_view_menu', 'TerminalWindow.show_tab_context_menu'} and row['expression'] == 'action':
            expected = pane_keys
        assert set(row['catalog_keys']) == expected
        assert any(ref['file'] == row['file'] and ref['scope'] == row['scope'] for ref in row['sources'])
        if row['scope'] == 'TerminalWindow.__init__' or row['scope'].startswith('TerminalWindow.rebuild_'):
            assert any(ref['scope'] == 'TerminalWindow.refresh_language_labels' for ref in row['sources'])
        for code in LANGUAGES:
            assert all(key in CATALOGS[code] and CATALOGS[code][key].strip() for key in expected)
    # The only keyless action rows are the two autonym insertions and one backend row.
    assert [(row['scope'], row['expression']) for row in reviewed if not row['catalog_keys']] == [
        ('TerminalWindow.__init__', 'action'), ('TerminalWindow.__init__', 'action'),
        ('TerminalWindow.rebuild_saved_paths_menu', 'action')]


@pytest.mark.parametrize('code', LANGUAGES)
def test_registered_static_action_setters_use_actual_catalog_in_each_language(code):
    actions = {name: SimpleNamespace(text=None) for name in bound_action_keys()}
    targets = [(key, lambda text, action=actions[name]: setattr(action, 'text', text))
               for name, key in bound_action_keys().items()]
    update_labels(targets, code)
    assert all(actions[name].text == translate(key, code) for name, key in bound_action_keys().items())


def test_reviewed_action_requires_evidence_and_returns_it_in_report(tmp_path):
    scanner = _scanner()
    path = tmp_path / 'fixture.py'
    original = ('def menu(language):\n'
                '    action = QAction(translate("label", language), parent)\n'
                '    parent.addAction(action)\n')
    path.write_text(original, encoding='utf-8')
    row = next(item for item in scanner.scan_source(original, 'fixture.py') if item['call'] == 'addAction')
    ref = {'file': 'fixture.py', 'scope': 'menu',
           'fingerprint': scanner.review_source_fingerprint(tmp_path, 'fixture.py', 'menu')}
    record = {**row, 'status': 'action_reviewed', 'note': 'Explicit constructor check',
              'sources': [ref], 'action_labels': ["translate('label', language)"], 'catalog_keys': ['label']}
    for field in ('sources', 'action_labels', 'catalog_keys'):
        with pytest.raises(ValueError):
            scanner.compare_dynamic_review([row], [{key: value for key, value in record.items() if key != field}])
    result = scanner.compare_dynamic_review([row], [record])
    assert result['matched'][0]['catalog_keys'] == ['label']
    assert not scanner.review_source_changes(tmp_path, [record])
    path.write_text(original.replace('translate("label", language)', '"German"'), encoding='utf-8')
    changed_row = next(item for item in scanner.scan_source(path.read_text(), 'fixture.py') if item['call'] == 'addAction')
    assert not scanner.compare_dynamic_review([changed_row], [record])['new']
    assert scanner.review_source_changes(tmp_path, [record])


def test_product_name_is_intentionally_constant_and_language_names_are_autonyms():
    tree = ast.parse((ROOT / 'src/main.py').read_text(encoding='utf-8'))
    name = next(item.value for item in tree.body if isinstance(item, ast.Assign)
                and any(isinstance(target, ast.Name) and target.id == 'APP_NAME' for target in item.targets))
    assert ast.literal_eval(name) == 'ShellDeck Terminal'
    assert len(LANGUAGES) == 22
    assert LANGUAGES['ar'] == 'العربية' and LANGUAGES['fa'] == 'فارسی'
