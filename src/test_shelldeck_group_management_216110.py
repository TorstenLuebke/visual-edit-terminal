"""Project bindings, grouped presentation and inert editor draft copies."""
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
import json
import pytest
from shelldeck_quick_commands import normalized_command, normalized_settings, load_quick_commands, save_quick_commands
from shelldeck_quick_groups import (group_allowed, project_commands, group_sections, change_group,
                                    command_from_draft, group_preferences, export_group, import_group)
from shelldeck_i18n import translate, LANGUAGES
from test_shelldeck_quick_groups_216109 import main_method


def settings(tmp_path):
    return normalized_settings({'commands': [
        normalized_command({'id':'a','name':'A','command':'pwd','group':'A','shortcut':'Ctrl+Alt+1'}),
        normalized_command({'id':'g','name':'Global','command':'pwd'}),
        normalized_command({'id':'b','name':'B','command':'pwd','group':'B','shortcut':'Ctrl+Alt+2'}),
        normalized_command({'id':'a2','name':'A2','command':'echo 日本語','group':'A'})],
        'group_projects': {'A': str(tmp_path/'a'), 'B': str(tmp_path/'b')},
        'collapsed_groups':['A'], 'grouped_view':True, 'auto_project_groups':True})


@pytest.mark.parametrize('folder,expected',[('a',['a','g','a2']),('a/src',['a','g','a2']),('ab',['g']),('b',['g','b']),('', ['g'])])
def test_project_filter_and_global_commands(tmp_path,folder,expected):
    data=settings(tmp_path)
    directory=str(tmp_path/folder) if folder else ''
    assert [i['id'] for i in project_commands(data['commands'],data['group_projects'],directory,True)]==expected
    assert project_commands(data['commands'],data['group_projects'],directory,False)==data['commands']


def test_symlink_escape_is_not_inside_project(tmp_path):
    data=settings(tmp_path)
    (tmp_path/'a').mkdir(); (tmp_path/'b').mkdir()
    try: (tmp_path/'a'/'link').symlink_to(tmp_path/'b',target_is_directory=True)
    except (OSError,NotImplementedError):
        # Path containment is also covered by sibling-prefix tests on platforms without symlink privileges.
        assert not group_allowed(data['commands'][0],data['group_projects'],str(tmp_path/'b'))
    else:
        assert not group_allowed(data['commands'][0],data['group_projects'],str(tmp_path/'a'/'link'))


def test_group_order_and_preferences_roundtrip(tmp_path):
    data=settings(tmp_path); path=tmp_path/'settings.json'; save_quick_commands(path,data)
    assert load_quick_commands(path)==data
    assert [(name,[i['id'] for i in items]) for name,items in group_sections(data['commands'])]==[('A',['a','a2']),('', ['g']),('B',['b'])]
    legacy=normalized_settings({'commands':data['commands']})
    assert legacy['grouped_view'] and not legacy['auto_project_groups']
    assert not legacy['group_projects'] and not legacy['collapsed_groups']


def test_rename_and_dissolve_are_non_destructive(tmp_path):
    data=settings(tmp_path); original=deepcopy(data)
    changed=change_group(data,'A','新しい')
    assert changed['group_projects']['新しい']==data['group_projects']['A']
    assert changed['collapsed_groups']==['新しい']
    assert [i['id'] for i in changed['commands']]==[i['id'] for i in data['commands']]
    assert [i['shortcut'] for i in changed['commands']]==[i['shortcut'] for i in data['commands']]
    dissolved=change_group(changed,'新しい','')
    assert '新しい' not in dissolved['group_projects'] and not dissolved['collapsed_groups']
    assert not dissolved['commands'][0].get('group') and not dissolved['commands'][-1].get('group')
    assert data==original


@pytest.mark.parametrize('name',['B','A','a\nb','x'*61])
def test_invalid_rename_leaves_data_unchanged(tmp_path,name):
    data=settings(tmp_path); original=deepcopy(data)
    with pytest.raises(ValueError): change_group(data,'A',name)
    assert data==original


def test_deleted_group_metadata_pruned_and_invalid_settings_ignored(tmp_path):
    data=settings(tmp_path); commands=[i for i in data['commands'] if i.get('group')!='A']
    assert group_preferences(data,commands)['group_projects']=={'B':data['group_projects']['B']}
    assert group_preferences(data,commands)['collapsed_groups']==[]
    clean=group_preferences({'group_projects':{'B':'relative'},'collapsed_groups':[{},'missing']},commands)
    assert clean['group_projects']=={} and clean['collapsed_groups']==[]


def test_project_paths_never_exported(tmp_path):
    data=settings(tmp_path); path=tmp_path/'exchange.json'; export_group(path,data['commands'],'A')
    assert str(tmp_path/'a') not in path.read_text()
    incoming=import_group(path,[])
    assert all(i['confirm'] and not i['shortcut'] for i in incoming)


@pytest.mark.parametrize('text',['echo 日本語\n  echo سلام\n\n','  printf "x\u00a0y"\n'])
def test_draft_copy_preserves_whitespace_and_requires_confirmation(text):
    item=command_from_draft(text,'Test','A',True)
    assert item['command']==text and item['group']=='A' and item['confirm'] and item['use_precommand']
    assert not item['shortcut'] and not item['new_tab']


@pytest.mark.parametrize('text',['','  \n','echo\x1b[2J'])
def test_invalid_draft_not_saved(text):
    with pytest.raises(ValueError): command_from_draft(text,'Test')


def test_scope_guard_before_dispatch_and_after_confirmation(tmp_path):
    from shelldeck_quick_commands import resolved_command
    data=settings(tmp_path); data['commands'][0]['confirm']=True
    class Terminal: shell_type='bash'
    tab=Terminal(); dispatch=Mock(); confirm=Mock(return_value=True); warning=Mock()
    host=SimpleNamespace(quick_commands_data=data,current_terminal=lambda:tab,ui_language='de',
                         _dispatch_quick_command=dispatch,quick_group_permitted=Mock(side_effect=[True,False]))
    run=main_method('run_quick_command',TerminalTab=Terminal,translate=translate,resolved_command=resolved_command,
                    quick_question=confirm,localized_warning=warning)
    run(host,'a'); confirm.assert_called_once(); dispatch.assert_not_called()
    host.quick_group_permitted=Mock(return_value=False); confirm.reset_mock(); run(host,'a')
    confirm.assert_not_called(); dispatch.assert_not_called()
    host.quick_group_permitted=Mock(return_value=True); data['commands'][0]['new_tab']=True
    run(host,'a'); warning.assert_called_once(); dispatch.assert_not_called()
    data['commands'][0]['new_tab']=False; run(host,'a'); dispatch.assert_called_once()


def test_localized_management_help():
    from shelldeck_i18n_group_management import MANAGEMENT_KEYS, MANAGEMENT_ROWS
    from shelldeck_help_locale import localized_topics
    from shelldeck_help_center import topics_from_plain_help
    from test_shelldeck_help_center_295 import _help_text
    base=topics_from_plain_help(_help_text())
    assert set(MANAGEMENT_ROWS)==set(LANGUAGES)
    for code,(labels,help_text) in MANAGEMENT_ROWS.items():
        assert [translate(key,code) for key in MANAGEMENT_KEYS]==labels.split('|')
        topics,fallback=localized_topics(base,code); assert not fallback
        assert help_text in next(t.body for t in topics if t.key.startswith('schnellbefehle-ansicht'))


def test_qt_group_header_never_executes(tmp_path):
    pytest.importorskip('PySide6')
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QMainWindow
    from shelldeck_quick_commands_ui import QuickCommandsDock
    from shelldeck_test_qt import get_test_application, dispose_widget
    app=get_test_application(); window=QMainWindow(); window.quick_commands_data=settings(tmp_path)
    window.quick_project_directory=lambda: str(tmp_path/'a')
    try:
        dock=QuickCommandsDock(window); emitted=Mock(); dock.commandRequested.connect(emitted)
        dock.populate(window.quick_commands_data['commands'],'bash')
        assert dock.buttons.count()==3  # collapsed A, ungrouped header, global item
        header=dock.buttons.item(0); assert header.data(Qt.ItemDataRole.UserRole+1)=='A'
        dock.request_selected(header); app.processEvents()
        assert dock.buttons.count()==5 and not window.quick_commands_data['collapsed_groups']
        emitted.assert_not_called()
        window.quick_project_directory=lambda: str(tmp_path/'b'); dock.refresh_project_context()
        assert [dock.buttons.item(i).data(Qt.ItemDataRole.UserRole) for i in range(dock.buttons.count()) if dock.buttons.item(i).data(Qt.ItemDataRole.UserRole)]==['g','b']
    finally: dispose_widget(window)


def test_qt_editor_copy_is_explicit_and_nonexecuting():
    pytest.importorskip('PySide6')
    from PySide6.QtGui import QFont
    from PySide6.QtWidgets import QWidget,QPlainTextEdit
    from shelldeck_command_editor import CommandEditorPanel
    from shelldeck_test_qt import get_test_application, dispose_widget
    get_test_application(); host=QWidget(); callback=Mock()
    host.window=SimpleNamespace(terminal_font=QFont(),ui_language='de',save_editor_as_quick_command=callback)
    host.input_line=QPlainTextEdit(host)
    try:
        panel=CommandEditorPanel(host); text='  echo 日本語\n\n'; panel.editor.setPlainText(text)
        panel.dispatch.start=Mock(); panel.quick_save_button.click(); callback.assert_called_once_with(panel)
        assert panel.text()==text; panel.dispatch.start.assert_not_called()
    finally: dispose_widget(host)


def test_ungrouped_default_and_explicit_flat_view(tmp_path):
    data=normalized_settings({'commands':[{'id':'one','command':'pwd'},
        {'id':'two','command':'echo two','group':'Projekt'}, {'id':'three','command':'echo three','group':'  '}]})
    assert data['grouped_view'] and not data['auto_project_groups']
    assert [(group,[i['id'] for i in items]) for group,items in group_sections(data['commands'])]==[('', ['one','three']),('Projekt',['two'])]
    assert translate('qg.ungrouped','de')=='Ungruppiert'
    assert translate('qg.ungrouped','en')=='Ungrouped'
    with pytest.raises(ValueError): change_group(data,'','X')
    dissolved=change_group(data,'Projekt','')
    assert [(group,[i['id'] for i in items]) for group,items in group_sections(dissolved['commands'])]==[('', ['one','two','three'])]
    path=tmp_path/'settings.json'; dissolved['grouped_view']=False
    save_quick_commands(path,dissolved)
    assert load_quick_commands(path)==dissolved
    assert group_allowed(dissolved['commands'][0],{'Projekt':str(tmp_path)},'')


def test_qt_default_group_selection_and_language(tmp_path):
    pytest.importorskip('PySide6')
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QMainWindow
    from shelldeck_quick_commands_ui import QuickCommandsDock, QuickCommandDialog
    from shelldeck_test_qt import get_test_application, dispose_widget
    get_test_application(); window=QMainWindow(); window.ui_language='de'
    window.quick_commands_data=normalized_settings({'commands':[{'id':'g','command':'pwd'}, {'id':'a','command':'pwd','group':'Projekt'}]})
    try:
        dock=QuickCommandsDock(window); dock.populate(window.quick_commands_data['commands'],'bash')
        header=dock.buttons.item(0)
        assert header.text()=='▾ Ungruppiert' and header.data(Qt.ItemDataRole.UserRole+1)==''
        dock.set_ui_language('en'); assert header.text()=='▾ Ungrouped'
        dock.toggle_group(''); assert dock.buttons.item(0).text()=='▸ Ungrouped'
        item=window.quick_commands_data['commands'][0]
        dialog=QuickCommandDialog(item,'bash',window)
        assert dialog.group.currentText()=='Ungruppiert'
        assert not dialog.result_command(item).get('group')
        dialog.group.setCurrentIndex(dialog.group.findData('Projekt'))
        assert dialog.result_command(item)['group']=='Projekt'
        dialog.group.setCurrentIndex(0)
        assert not dialog.result_command(item).get('group')
        dialog.group.setEditText('Neu')
        assert dialog.result_command(item)['group']=='Neu'
        dialog.deleteLater()
    finally: dispose_widget(window)
