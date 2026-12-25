"""Groups, filtered ordering, safe exchange, and optional GUI integration."""
import ast
from copy import deepcopy
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_quick_commands import normalized_command, normalized_settings, save_quick_commands, load_quick_commands
from shelldeck_quick_groups import group_name, group_names, matching_commands, reorder_visible, import_group, export_group, MAX_EXCHANGE_BYTES
from shelldeck_command_draft import normalize_draft, DraftError
from shelldeck_quick_commands import resolved_command
from shelldeck_i18n import translate, LANGUAGES


def entries():
    return [normalized_command(dict(id=key, name=name, command=command, group=group, shortcut=shortcut))
            for key, name, command, group, shortcut in (
                ('a', 'Build', 'cd /tmp\nmake', 'Projekt A', 'Ctrl+Alt+1'),
                ('b', 'Git', 'git status', '', 'Ctrl+Alt+2'),
                ('c', 'Prüfung', 'pytest', 'Projekt A', ''),
                ('d', 'Backup', 'echo 保存', 'Projekt B', 'Ctrl+Alt+3'))]


def test_legacy_and_group_persistence(tmp_path):
    items = entries(); items[1].pop('group', None)
    settings = normalized_settings({'commands': items, 'pinned': False})
    assert settings['commands'] == items
    assert group_names(items) == ['Projekt A', 'Projekt B']
    path = tmp_path / 'settings.json'; save_quick_commands(path, settings)
    assert load_quick_commands(path) == settings
    assert group_name('  فارسی\u200cزبان  ') == 'فارسی\u200cزبان'
    assert group_name('a\nb') == 'ab'


@pytest.mark.parametrize('group,query,wanted', [
    (None, '', ['a','b','c','d']), ('', '', ['b']), ('Projekt A', '', ['a','c']),
    (None, 'PRÜFUNG', ['c']), ('Projekt A', 'make', ['a']),
    ('Projekt B', '保存', ['d']), ('Projekt B', 'make', [])])
def test_combined_group_and_search_filter(group, query, wanted):
    items = entries(); original = deepcopy(items)
    assert [i['id'] for i in matching_commands(items, group, query)] == wanted
    assert items == original


def test_search_in_platform_variants():
    item = normalized_command({'name':'Clear', 'command':'clear', 'variants':{'cmd':'cls'}})
    assert matching_commands([item], None, 'CLS') == [item]


def test_reordering_filtered_preserves_hidden_slots_and_data():
    items = entries(); original = deepcopy(items)
    reordered = reorder_visible(items, ['c', 'a'])
    assert [i['id'] for i in reordered] == ['c', 'b', 'a', 'd']
    assert reordered[1] == original[1] and reordered[3] == original[3]
    assert items == original
    assert reorder_visible(items, ['a','a']) is items
    assert reorder_visible(items, ['unknown']) is items
    assert reorder_visible(items, []) is items


def test_group_exchange_roundtrip_import_is_inert_and_preserves_multiline(tmp_path):
    items = entries(); items[0]['new_tab'] = True; items[0]['use_precommand'] = True
    items[0]['variants'] = {'posix': 'cd /tmp\nmake', 'cmd': 'dir'}
    original = deepcopy(items)
    path = tmp_path / 'group.json'; export_group(path, items, 'Projekt A')
    data = json.loads(path.read_text()); assert len(data['commands']) == 2
    assert all('id' not in x and 'shortcut' not in x for x in data['commands'])
    imported = import_group(path, items)
    assert all(x['group'] == 'Projekt A' and x['confirm'] and not x['shortcut']
               and not x['new_tab'] and not x['use_precommand'] for x in imported)
    assert len({i['id'] for i in items + imported}) == len(items + imported)
    assert imported[0]['command'] == original[0]['command']
    assert imported[0]['variants'] == original[0]['variants']
    assert items == original


@pytest.mark.parametrize('bad', [None, [], {'command': 'x'},
    {'name':'bad', 'command':'echo\x1b[2J'}, {'name':'bad', 'command':'a\rb'},
    {'name':'bad', 'command':'pwd', 'variants':{'posix': 5}},
    {'name':'bad', 'command':'pwd', 'variants':{'unknown':'pwd'}},
    {'name':'bad\nname', 'command':'pwd'}])
def test_malformed_exchange_rejected_as_a_whole(tmp_path, bad):
    path = tmp_path / 'group.json'; items = entries(); original = deepcopy(items)
    payload = {'schema':1, 'kind':'shelldeck-quick-group','group':'Projekt A',
               'commands':[{'name':'ok','command':'pwd'}, bad]}
    path.write_text(json.dumps(payload))
    with pytest.raises(ValueError): import_group(path, items)
    assert items == original


def test_import_limits_and_unselected_export(tmp_path):
    path = tmp_path / 'group.json'; items = entries()
    with pytest.raises(ValueError): export_group(path, items, None)
    assert not path.exists()
    export_group(path, items, '')
    assert import_group(path, [items[0]] * 249)
    with pytest.raises(ValueError): import_group(path, [items[0]] * 250)
    path.write_bytes(b' ' * (MAX_EXCHANGE_BYTES + 1))
    with pytest.raises(ValueError): import_group(path, items)


def test_import_cannot_restore_shortcuts_or_opt_out_of_confirmation(tmp_path):
    path = tmp_path / 'group.json'
    path.write_text(json.dumps({'schema':1, 'kind':'shelldeck-quick-group','group':'X',
                'commands':[{'id':'a','name':'x','command':'pwd','shortcut':'Ctrl+C',
                             'confirm':False,'use_precommand':True,'new_tab':True}]}))
    item = import_group(path, entries())[0]
    assert item['id'] != 'a' and item['confirm'] and not item['shortcut']
    assert not item['new_tab'] and not item['use_precommand']


def main_method(name, **env):
    tree = ast.parse(Path(__file__).with_name('main.py').read_text(encoding='utf-8'))
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == 'TerminalWindow')
    method = next(node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name == name)
    exec(compile(ast.Module(body=[method], type_ignores=[]), '<main method>', 'exec'), env)
    return env[name]


@pytest.mark.parametrize('draft,pending,autosave,expected', [('',False,False,True),
    ('old',False,False,False), ('',True,False,False), ('',False,True,False)])
def test_editor_transfer_never_dispatches_or_overwrites(draft,pending,autosave,expected):
    class Terminal: shell_type='bash'
    tab = Terminal(); panel = SimpleNamespace(text=lambda:draft, dispatch=SimpleNamespace(pending=pending),
        autosave_checkbox=SimpleNamespace(isChecked=lambda:autosave), editor=SimpleNamespace(setPlainText=Mock()),
        prefix=SimpleNamespace(setChecked=Mock()))
    tab.command_editor=panel; tab.open_command_editor=Mock(); tab.execute_saved_shell_command=Mock()
    host = SimpleNamespace(ui_language='de', quick_commands_data={'commands':entries()}, current_terminal=lambda:tab)
    warning=Mock(); method=main_method('quick_command_to_editor', TerminalTab=Terminal, translate=translate,
        normalize_draft=normalize_draft, resolved_command=resolved_command, DraftError=DraftError, localized_warning=warning)
    method(host,'a'); tab.execute_saved_shell_command.assert_not_called()
    if expected:
        panel.editor.setPlainText.assert_called_once_with('cd /tmp\nmake')
        warning.assert_not_called()
    else:
        panel.editor.setPlainText.assert_not_called(); warning.assert_called_once()


def test_22_language_help_matches_catalog():
    from shelldeck_i18n_quick_groups import GROUP_KEYS, GROUP_ROWS
    from shelldeck_help_locale import localized_topics
    from shelldeck_help_center import topics_from_plain_help
    from test_shelldeck_help_center_295 import _help_text
    base = topics_from_plain_help(_help_text())
    assert len(GROUP_ROWS) == len(LANGUAGES) == 22
    for code, (labels, help_text) in GROUP_ROWS.items():
        assert [translate(key, code) for key in GROUP_KEYS] == labels.split('|')
        topics, fallback = localized_topics(base, code)
        assert not fallback
        chapter = next(t for t in topics if t.key.startswith('schnellbefehle-ansicht'))
        assert help_text in chapter.body


def test_qt_dock_filters_and_group_edit_without_execution():
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QMainWindow
    from shelldeck_test_qt import get_test_application, dispose_widget
    from shelldeck_quick_commands_ui import QuickCommandsDock, QuickCommandDialog
    get_test_application(); window = QMainWindow(); window.ui_language='de'
    items = entries(); window.quick_commands_data = {'commands': items}
    try:
        dock = QuickCommandsDock(window); emitted = Mock(); dock.commandRequested.connect(emitted)
        dock.populate(items,'bash'); assert dock.buttons.count() == 4
        dock.group_filter='Projekt A'; dock.populate(items,'bash'); assert dock.buttons.count() == 2
        assert dock.filter_button.isChecked()
        dock.search_filter='pytest'; dock.populate(items,'bash'); assert dock.buttons.count() == 1
        assert dock.buttons.item(0).text() == 'Prüfung'
        dock.set_ui_language('fa'); assert dock.filter_button.toolTip() == translate('qg.filter','fa')
        dialog = QuickCommandDialog(items[0], 'bash', window)
        try:
            assert dialog.group.currentText() == 'Projekt A'
            dialog.group.setCurrentText('新しいグループ'); dialog.accept()
            result = dialog.result_command(items[0]); assert result['group'] == '新しいグループ'
            assert result['command'] == items[0]['command'] and result['shortcut'] == items[0]['shortcut']
        finally: dispose_widget(dialog)
        emitted.assert_not_called()
    finally: dispose_widget(window)
