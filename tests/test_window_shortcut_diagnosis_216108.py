"""Saved-settings diagnosis must be read-only and disclose only allowlisted keys."""
import importlib.util
import json
from pathlib import Path

import pytest

SPEC = importlib.util.spec_from_file_location('diagnose_window_shortcuts_216108',
    Path(__file__).resolve().parents[1] / 'tools' / 'diagnose_window_shortcuts_216108.py')
mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)


@pytest.mark.parametrize('content,status', [
    (None, 'missing_file'), ('{', 'unreadable_file'), ('[]', 'invalid_file'),
    ('{}', 'missing_window_shortcuts'), ('{"window_shortcuts":null}', 'invalid_mapping'),
    ('{"window_shortcuts":{"next":"Ctrl+C"}}', 'invalid_mapping'),
    ('{"window_shortcuts":{"next":"Ctrl+PgUp","previous":"Ctrl+PgUp"}}', 'invalid_mapping'),
])
def test_fallback(tmp_path, content, status):
    path = tmp_path / 'settings.json'
    if content is not None:
        path.write_text(content, encoding='utf-8')
    result = mod.inspect_settings(path)
    assert result['settings_status'] == status
    assert result['normalized_assignments'] == mod.DEFAULTS
    assert set(result['expected_test_assignments'].values()) == {'unassigned'}
    assert path.exists() == (content is not None)
    if content is not None:
        assert path.read_text(encoding='utf-8') == content


def test_saved_assignments(tmp_path):
    path = tmp_path / 'settings.json'
    path.write_text(json.dumps({'window_shortcuts': mod.EXPECTED}), encoding='utf-8')
    result = mod.inspect_settings(path)
    assert result['settings_status'] == 'ok'
    assert set(result['expected_test_assignments'].values()) == {'matches'}


def test_cli_excludes_private_data_and_invalid_values(tmp_path, capsys):
    path = tmp_path / 'settings.json'
    content = json.dumps({'window_shortcuts': {'next': 'PRIVATE_INVALID'},
                          'tabs': ['PRIVATE_COMMAND']})
    path.write_text(content, encoding='utf-8')
    assert mod.main(['--settings', str(path)]) == 0
    out = capsys.readouterr().out
    assert 'PRIVATE' not in out
    assert json.loads(out)['scope'] == 'saved_settings_only_not_live_qt'
    assert path.read_text(encoding='utf-8') == content


def test_partial_assignment(tmp_path):
    path = tmp_path / 'settings.json'
    path.write_text(json.dumps({'window_shortcuts': {'next': 'Ctrl+Shift+F9'}}), encoding='utf-8')
    result = mod.inspect_settings(path)
    assert result['expected_test_assignments'] == {'previous': 'unassigned',
        'next': 'different', 'editor': 'unassigned'}
