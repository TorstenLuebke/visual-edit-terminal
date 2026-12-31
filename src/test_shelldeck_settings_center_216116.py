"""Central navigation and explicit group operations; native Qt checks are separate."""
from copy import deepcopy
from unittest.mock import Mock

import pytest
from shelldeck_i18n import LANGUAGES, translate
from shelldeck_quick_commands import normalized_settings, load_quick_commands, save_quick_commands
from shelldeck_quick_groups import (managed_group_names, add_managed_group, assign_group,
    move_group, ordered_group_sections, change_group, group_allowed)


def data(tmp_path):
    return normalized_settings({'commands': [
        {'id':'a', 'name':'Build', 'command':'make', 'group':'Dev', 'target_profile':'VisualEdit',
         'clear_before':True, 'confirm':True, 'shortcut':'Ctrl+Alt+9'},
        {'id':'b', 'name':'Test', 'command':'pytest', 'group':'Dev'},
        {'id':'c', 'name':'System', 'command':'pwd'}],
        'group_projects': {'Dev': str(tmp_path/'dev')}, 'collapsed_groups':['Dev']})


def test_empty_group_persists_and_can_be_renamed_and_dissolved(tmp_path):
    original=data(tmp_path); path=tmp_path/'quick.json'
    updated=add_managed_group(original,'空')
    save_quick_commands(path,updated); updated=load_quick_commands(path)
    assert managed_group_names(updated)==['Dev','空']
    assert updated['commands']==original['commands']
    renamed=change_group(updated,'空','New')
    assert managed_group_names(renamed)==['Dev','New']
    dissolved=change_group(renamed,'New','')
    save_quick_commands(path,dissolved)
    assert managed_group_names(load_quick_commands(path))==['Dev']
    assert original['commands']==dissolved['commands']


def test_bulk_membership_preserves_every_other_field_and_old_group(tmp_path):
    original=data(tmp_path); before=deepcopy(original)
    updated=add_managed_group(original,'Builds')
    updated=assign_group(updated,['a','b'],'Builds')
    assert original==before
    assert managed_group_names(updated)==['Builds','Dev']
    assert updated['group_projects']==before['group_projects']
    assert updated['collapsed_groups']==before['collapsed_groups']
    for old,new in zip(original['commands'],updated['commands']):
        assert {k:v for k,v in old.items() if k!='group'}=={k:v for k,v in new.items() if k!='group'}
    moved=assign_group(updated,['a'],'Dev')
    assert group_allowed(moved['commands'][0],moved['group_projects'],str(tmp_path/'dev'))
    assert not group_allowed(moved['commands'][0],moved['group_projects'],str(tmp_path))
    ungrouped=assign_group(moved,['a','b'],'')
    assert all(not item.get('group') for item in ungrouped['commands'])
    assert managed_group_names(ungrouped)==['Builds','Dev']


@pytest.mark.parametrize('ids,group', [([], 'Dev'), (['unknown'],'Dev'), (['a'],'unknown')])
def test_invalid_assignment_is_inert(tmp_path,ids,group):
    original=data(tmp_path); before=deepcopy(original)
    with pytest.raises(ValueError): assign_group(original,ids,group)
    assert original==before


@pytest.mark.parametrize('name',['','Dev','a\nb','x'*61])
def test_invalid_empty_group_names(tmp_path,name):
    original=data(tmp_path)
    with pytest.raises(ValueError): add_managed_group(original,name)


def test_group_order_persists_without_reordering_commands(tmp_path):
    original=data(tmp_path); ordered=move_group(original,'',-1)
    assert [g for g,_ in ordered_group_sections(ordered['commands'],ordered)]==['','Dev']
    assert ordered['commands']==original['commands']
    path=tmp_path/'quick.json'; save_quick_commands(path,ordered)
    loaded=load_quick_commands(path)
    assert loaded['group_order']==['','Dev']
    renamed=change_group(loaded,'Dev','Development')
    assert renamed['group_order']==['','Development']
    assert [i['id'] for i in renamed['commands']]==['a','b','c']


@pytest.mark.parametrize('code',LANGUAGES)
def test_center_strings_and_help(code):
    from shelldeck_i18n_settings_center import CENTER_KEYS
    from shelldeck_help_locale import localized_topics
    from shelldeck_help_center import topics_from_plain_help
    from test_shelldeck_help_center_295 import _help_text
    assert all(translate(key,code)!=key for key in CENTER_KEYS)
    topics,fallback=localized_topics(topics_from_plain_help(_help_text()),code)
    assert not fallback
    assert translate('center.info',code) in next(t.body for t in topics if t.key=='einstellungen-menu')
    assert translate('center.group_info',code) in next(t.body for t in topics if t.key.startswith('schnellbefehle-ansicht'))


def test_qt_settings_search_and_apply_direct_forms():
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QMainWindow, QLineEdit, QVBoxLayout
    from shelldeck_settings_center import SettingsCenter
    from shelldeck_test_qt import get_test_application, dispose_widget
    app=get_test_application(); owner=QMainWindow(); owner.ui_language='de'
    values={'a':'old', 'b':'other'}; fields={}
    def build(key):
        def form(page):
            field=QLineEdit(values[key],page); fields[key]=field
            QVBoxLayout(page).addWidget(field)
            page.register(lambda: values.update({key:field.text()}),field.text)
        return form
    dialog=SettingsCenter(owner,[('a','A',[('Schriftart',build('a'))]),('b','B',[('Schnellbefehle',build('b'))])]); app.processEvents()
    try:
        assert set(fields)=={'a'}
        fields['a'].setText('new')
        dialog.search.setText('schnell'); assert dialog.selected_key()=='b'
        fields['b'].setText('updated'); assert values=={'a':'old','b':'other'}
        assert dialog.apply_changes(); assert values=={'a':'new','b':'updated'}
        fields['b'].setText('discard'); dialog.reject()
        assert values['b']=='updated'
    finally: dispose_widget(owner)


def test_qt_manager_bulk_assignment_and_dock_presentation(tmp_path):
    pytest.importorskip('PySide6')
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QMainWindow
    from shelldeck_settings_center import QuickCommandManager
    from shelldeck_quick_commands_ui import QuickCommandsDock
    from shelldeck_test_qt import get_test_application, dispose_widget
    app=get_test_application(); owner=QMainWindow(); owner.ui_language='de'
    owner.quick_commands_data=add_managed_group(data(tmp_path),'New')
    owner.quick_commands_store_file=tmp_path/'quick.json'
    owner.refresh_quick_commands=Mock(); owner.refresh_quick_command_shortcuts=Mock()
    for name in ('add_quick_command','edit_quick_command','remove_quick_command','manage_quick_group','import_quick_group','export_quick_group','run_quick_command'):
        setattr(owner,name,Mock())
    dialog=QuickCommandManager(owner)
    try:
        for i in range(2):dialog.commands.item(i).setSelected(True)
        dialog.target.setCurrentIndex(dialog.target.findData('New'))
        dialog.assign_commands()
        assert [x.get('group','') for x in load_quick_commands(owner.quick_commands_store_file)['commands']]==['New','New','']
        owner.run_quick_command.assert_not_called()
        owner.refresh_quick_commands.assert_called_once()
        dock=QuickCommandsDock(owner); dock.populate(owner.quick_commands_data['commands'],'bash')
        assert dock.buttons.item(0).font().bold()
        assert dock.buttons.item(1).data(Qt.ItemDataRole.UserRole)=='a'
        assert dock.buttons.item(1).toolTip().startswith('Build\n')
    finally: dispose_widget(owner)


def test_direct_settings_page_labels_exist_in_every_catalog():
    import ast
    from pathlib import Path
    from shelldeck_i18n import CATALOGS
    source=Path(__file__).with_name('shelldeck_settings_pages.py').read_text(encoding='utf-8')
    tree=ast.parse(source)
    keys={node.args[0].value for node in ast.walk(tree) if isinstance(node,ast.Call)
          and isinstance(node.func,ast.Attribute) and node.func.attr=='label'
          and node.args and isinstance(node.args[0],ast.Constant)}
    assert len(keys)>=25
    assert all(keys<=set(CATALOGS[code]) for code in LANGUAGES)
