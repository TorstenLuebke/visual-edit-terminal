"""Final checks for direct catalog sinks, including actual dynamic key providers."""
import ast
from collections import Counter
from functools import lru_cache
from string import Formatter

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate
from shelldeck_help_locale import UI, help_label
from test_shelldeck_i18n_audit_21666 import ROOT, _scanner


def fields(text):
    return {field for _, field, _, _ in Formatter().parse(text) if field is not None}


def function_nodes(filename, name):
    tree = ast.parse((ROOT / 'src' / filename).read_text(encoding='utf-8'))
    return next(node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == name)


def loop_keys(function, index):
    """The key comes from the actual literal tuple of button mappings."""
    loops = [n for n in ast.walk(function) if isinstance(n, ast.For)
             and isinstance(n.target, ast.Tuple) and isinstance(n.iter, ast.Tuple)
             and len(n.target.elts) > index and isinstance(n.target.elts[index], ast.Name)
             and n.target.elts[index].id == 'key']
    assert len(loops) == 1
    return {ast.literal_eval(row.elts[index]) for row in loops[0].iter.elts}


@lru_cache(maxsize=1)
def direct_contracts():
    scanner = _scanner()
    candidates = [r for r in scanner.scan_tree(ROOT)['candidates'] if r['kind'] == 'translated']
    result = []
    dynamic = Counter()
    for row in candidates:
        for call in ast.walk(ast.parse(row['expression'], mode='eval')):
            if not isinstance(call, ast.Call) or scanner.call_name(call.func) not in ('translate', 'help_label'):
                continue
            name = scanner.call_name(call.func)
            assert call.args, row
            key = call.args[0]
            if isinstance(key, ast.Constant):
                assert isinstance(key.value, str), row
                keys = {key.value}
            else:
                assert isinstance(key, ast.Name) and key.id == 'key', row
                scope = (row['file'], row['scope'], name)
                dynamic[scope] += 1
                if scope == ('src/shelldeck_help_dialog.py', 'ShellDeckHelpDialog._refresh_chrome', 'help_label'):
                    keys = loop_keys(function_nodes('shelldeck_help_dialog.py', '_refresh_chrome'), 1)
                elif scope == ('src/shelldeck_i18n_dialogs.py', 'localize_dialog_buttons', 'translate'):
                    keys = loop_keys(function_nodes('shelldeck_i18n_dialogs.py', 'localize_dialog_buttons'), 1)
                elif scope == ('src/shelldeck_terminal_widget.py', 'ShellDeckTerminalWidget._bash_click_status', 'translate'):
                    tree = ast.parse((ROOT / row['file']).read_text(encoding='utf-8'))
                    callers = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
                               and scanner.call_name(n.func) == '_bash_click_status']
                    assert callers
                    keys = {ast.literal_eval(n.args[0]) for n in callers}
                elif scope == ('src/shelldeck_command_editor.py', 'CommandEditorPanel.set_status', 'translate'):
                    tree = ast.parse((ROOT / row['file']).read_text(encoding='utf-8'))
                    value = next(n.value for n in tree.body if isinstance(n, ast.Assign)
                                 and any(isinstance(t, ast.Name) and t.id == 'EDITOR_STATUS_KEYS' for t in n.targets))
                    keys = ast.literal_eval(value.args[0])
                    assert 'key in EDITOR_STATUS_KEYS' in ast.unparse(function_nodes('shelldeck_command_editor.py', 'set_status'))
                else:
                    pytest.fail(f'Unreviewed dynamic direct translation: {scope}')
            assert len(call.args) <= 2 and not any(kw.arg is None for kw in call.keywords), row
            kwargs = {kw.arg for kw in call.keywords} - {'language'}
            result.append((name, keys, kwargs, row['file'], row['scope']))
    assert len(candidates) == 565
    assert len(result) == 573
    assert sum(dynamic.values()) == 4
    return result


@pytest.mark.parametrize('code', LANGUAGES)
def test_every_direct_surface_translation_has_a_real_key_and_format_contract(code):
    for name, keys, kwargs, file, scope in direct_contracts():
        catalog = CATALOGS if name == 'translate' else UI
        for key in keys:
            assert key in catalog[code], (code, key, file, scope)
            expected = fields(catalog[code][key])
            if name == 'translate':
                # Direct (unformatted) calls must never expose template fields.
                assert not kwargs and not expected, (code, key, file, scope)
                assert translate(key, code) == catalog[code][key]
            else:
                assert expected == kwargs, (code, key, file, scope)
                values = {field: 42 for field in kwargs}
                assert help_label(key, code, **values) == catalog[code][key].format(**values)
