"""Read-only inventory and locale-aware Explorer registration, without Windows/Qt."""
from collections import Counter
from copy import deepcopy
import importlib.util
from pathlib import Path
from string import Formatter
import sys

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate
from shelldeck_i18n_explorer import EXPLORER_ROWS
import shelldeck_system_integration as integration
from shelldeck_help_center import topics_from_plain_help
from shelldeck_help_locale import localized_topics
from test_shelldeck_help_center_295 import _help_text
from test_shelldeck_system_integration import FakeWinreg

ROOT = Path(__file__).resolve().parents[1]
KEY = 'systemintegration-einstellungen-systemintegration'


def test_catalog_placeholder_inventory_all_keys():
    formatter = Formatter()
    def fields(text):
        return Counter(field for _, field, _, _ in formatter.parse(text) if field is not None)
    for key, original in CATALOGS['de'].items():
        expected = fields(original)
        for code in LANGUAGES:
            assert fields(CATALOGS[code][key]) == expected, (code, key)


@pytest.mark.parametrize('code', LANGUAGES)
def test_explorer_label_and_full_help(code):
    label, stale, help_text = EXPLORER_ROWS[code]
    assert translate('integration.win_label', code) == label
    assert translate('integration.win_label_stale', code) == stale
    assert help_text in translate('help.language_body', code)
    assert 'ShellDeck' in label
    assert (label == integration.WINDOWS_MENU_LABEL) == (code == 'de')
    chapters, fallback = localized_topics(topics_from_plain_help(_help_text()), code)
    chapter = next(topic for topic in chapters if topic.key == KEY)
    assert KEY not in fallback
    assert label in chapter.body.splitlines()[3]
    assert help_text in chapter.body
    assert 'In ShellDeck öffnen' not in translate('integration.win_current', code)


@pytest.mark.parametrize('code', LANGUAGES)
@pytest.mark.parametrize('drives', [False, True])
def test_registry_writes_only_explicitly_and_preserves_commands(monkeypatch, code, drives):
    fake = FakeWinreg()
    monkeypatch.setitem(sys.modules, 'winreg', fake)
    monkeypatch.setattr(integration, 'is_windows', lambda: True)
    exe = r'C:\Some Path\ShellDeck.exe'
    foreign = r'HKCU\Software\Classes\Directory\shell\OtherProgram'
    fake.store[foreign] = {'': 'Other program'}
    label = translate('integration.win_label', code)
    baseline = integration.build_windows_registry_entries(exe, include_drives=drives)
    translated = integration.build_windows_registry_entries(exe, include_drives=drives, menu_label=label)
    assert len(baseline) == len(translated) == (6 if drives else 4)
    for original, localized in zip(baseline, translated, strict=True):
        assert (original.hive, original.path) == (localized.hive, localized.path)
        expected = dict(original.values)
        if 'Icon' in expected:
            expected[''] = label
        assert localized.values == expected
    assert integration.install_windows_explorer_integration(exe, include_drives=drives).success
    before = deepcopy(fake.store)
    result = integration.get_windows_explorer_integration_status(exe, menu_label=label)
    assert result.message_key == ('integration.win_current' if code == 'de' else 'integration.win_label_stale')
    assert not result.changed and fake.store == before
    result = integration.install_windows_explorer_integration(exe, include_drives=drives, menu_label=label)
    assert result.success and result.changed
    assert integration.get_windows_explorer_integration_status(exe, menu_label=label).message_key == 'integration.win_current'
    for entry in translated:
        assert fake.store[f'HKCU\\{entry.path}'] == entry.values
    assert fake.store[foreign] == {'': 'Other program'}
    before = deepcopy(fake.store)
    # Looking at a different language must never change system configuration.
    other = translate('integration.win_label', 'en' if code == 'de' else 'de')
    assert integration.get_windows_explorer_integration_status(exe, menu_label=other).message_key == 'integration.win_label_stale'
    assert fake.store == before
    assert integration.remove_windows_explorer_integration().success
    assert fake.store == {foreign: {'': 'Other program'}}


def test_status_detects_mixed_labels_and_missing_required_entry(monkeypatch):
    fake = FakeWinreg()
    monkeypatch.setitem(sys.modules, 'winreg', fake)
    monkeypatch.setattr(integration, 'is_windows', lambda: True)
    exe = r'C:\ShellDeck.exe'
    label = translate('integration.win_label', 'fa')
    integration.install_windows_explorer_integration(exe, True, menu_label=label)
    paths = integration.windows_registry_key_paths()
    fake.store['HKCU\\' + paths[2]][''] = integration.WINDOWS_MENU_LABEL
    assert integration.get_windows_explorer_integration_status(exe, menu_label=label).message_key == 'integration.win_label_stale'
    del fake.store['HKCU\\' + paths[2]]['']
    assert integration.get_windows_explorer_integration_status(exe, menu_label=label).message_key == 'integration.win_label_stale'
    integration.install_windows_explorer_integration(exe, False, menu_label=label)
    del fake.store['HKCU\\' + paths[1]]
    assert integration.get_windows_explorer_integration_status(exe, menu_label=label).message_key == 'integration.win_label_stale'


def _scanner():
    spec = importlib.util.spec_from_file_location('audit_i18n_surface', ROOT / 'tools/audit_i18n_surface.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_scanner_reports_literal_translated_and_dynamic_candidates(tmp_path):
    src = tmp_path / 'src'
    src.mkdir()
    (src / 'surface.py').write_text('''QLabel("Hardcoded")
QAction(QIcon("icon"), "With icon", parent)
widget.setText(translate("key", language))
widget.setToolTip(text=user_text)
QMessageBox.warning(parent, "Title", f"Error: {error}")
combo.addItems(["A", "B"])
''', encoding='utf-8')
    (src / 'test_fixture.py').write_text('QLabel("Test only")', encoding='utf-8')
    result = _scanner().scan_tree(tmp_path)
    assert result['files_scanned'] == 1
    assert Counter(row['kind'] for row in result['candidates']) == {'literal': 4, 'translated': 1, 'expression': 2}
    assert any(row['expression'] == "'With icon'" for row in result['candidates'])
    assert all(row['file'] == 'src/surface.py' for row in result['candidates'])


def test_scanner_real_inventory_and_ui_explicit_install_route():
    report = _scanner().scan_tree(ROOT)
    assert report['files_scanned'] >= 90
    rows = report['candidates']
    assert any(r['file'] == 'src/main.py' and r['kind'] == 'translated' for r in rows)
    assert any(r['file'] == 'src/shelldeck_terminal_widget.py' and r['kind'] == 'expression' for r in rows)
    import ast
    main = ast.parse((ROOT / 'src/main.py').read_text(encoding='utf-8'))
    calls = [node for node in ast.walk(main) if isinstance(node, ast.Call)
             and getattr(node.func, 'attr', '') == 'install_windows_explorer_integration']
    assert len(calls) == 1
    assert any(kw.arg == 'menu_label' and ast.unparse(kw.value) == "translate('integration.win_label', language)" for kw in calls[0].keywords)


def test_scanner_includes_indirect_status_and_output_notices():
    result = _scanner().scan_source("""
self.activate_interaction_prompt_mode(translate('prompt', language), clear_input=False, status_message='Raw status')
self.reset_interaction_prompt_mode('Raw exit')
self.output_area.append('Raw output')
self.queue_terminal_output('Buffered output')
items.append('Internal list data')
""", 'src/sample.py')
    assert Counter(row['kind'] for row in result) == {'literal': 4, 'translated': 1}
    assert any(row['argument'] == 'status_message' and row['expression'] == "'Raw status'" for row in result)
    assert any(row['call'] == 'queue_terminal_output' and row['expression'] == "'Buffered output'" for row in result)
    assert not any('Internal list data' in row['expression'] for row in result)


def test_dynamic_inventory_distinguishes_nested_keys_and_literal_fragments():
    rows = _scanner().scan_source("""
widget.setText(translate('message', language).format(name=user_name))
widget.setText('Notice: ' + translate('detail', language) + f' at {path}')
widget.setText(f'{user_name}')
widget.setText('Result: {}'.format(value))
widget.setText('A' if flag else 'B')
""", 'src/sample.py')
    assert all(row['kind'] == 'expression' for row in rows)
    assert rows[0]['translation_keys'] == ['message']
    assert rows[0]['literal_fragments'] == []
    assert rows[1]['translation_keys'] == ['detail']
    assert rows[1]['literal_fragments'] == ['Notice: ', ' at ']
    assert rows[2]['translation_keys'] == rows[2]['literal_fragments'] == []
    assert rows[3]['literal_fragments'] == ['Result: {}']
    assert rows[4]['literal_fragments'] == ['A', 'B']
