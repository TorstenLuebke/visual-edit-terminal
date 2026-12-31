"""Offline classification, transactions, language and native preview contracts."""
from copy import deepcopy
import pytest
from shelldeck_quick_commands import normalized_settings, save_quick_commands, load_quick_commands, make_default_commands
from shelldeck_quick_autogroup import classify, command_evidence, proposals, apply_grouping, undo_candidate, NAME_RULES
from shelldeck_i18n import translate, LANGUAGES, CATALOGS
from shelldeck_i18n_autogroup import AUTO_KEYS
from shelldeck_quick_groups import managed_group_names
from shelldeck_help_locale import localized_topics
from shelldeck_help_center import topics_from_plain_help
from test_shelldeck_help_center_295 import _help_text

LABELS = {key: translate('ag.'+key, 'de') for key in NAME_RULES}
ALIASES = {key: tuple(translate('ag.'+key, code) for code in LANGUAGES) for key in NAME_RULES}


def data(tmp_path):
    return normalized_settings({'declared_groups':['Appstart','Packen','Privat','Leer'],
        'group_projects':{'Privat':str(tmp_path/'private')}, 'group_colors':{'Appstart':'#123456'},
        'commands':[
            {'id':'a','name':'VisualEdit-Starten','command':'cd ~/app && python main.py', 'target_profile':'VisualEdit', 'shortcut':'F6', 'confirm':True, 'clear_before':True,'color':'#123abc','symbol':'▶'},
            {'id':'b','name':'Packen','command':'npm run build','use_precommand':True},
            {'id':'c','name':'Tests','command':'python -m pytest'},
            {'id':'d','name':'Unbekannt','command':'echo "&& git status"'},
            {'id':'e','name':'Git','command':'git status','group':'Privat'},
            {'id':'f','name':'RAM','command':'free -h','group':'Leer'},
            {'id':'g','name':'Git Tests','command':'pytest && git status'},
            {'id':'h','name':'Navigation','command':'pwd','variants':{'posix':'pwd','cmd':'cd'}}]})


@pytest.mark.parametrize('name,command,mode,expected',[
    ('VisualEdit-Starten','python main.py','combined','launch'),
    ('Testen','git status','name','test'),
    ('Testen','git status','command','git'),
    ('Testen','git status','combined',None),
    ('Testen','git status','name_first','test'),
    ('Testen','git status','command_first','git'),
    ('Unbekannt','pytest','name_first','test'),
    ('Tests','echo hello','command_first','test'),
    ('Git Tests','pytest','name_first','test'),
    ('Git Tests','echo hi','name_first',None),
    ('','source .venv/bin/activate && pytest','combined','test'),
    ('','cd x && python main.py','combined','launch'),
    ('','npm run build && pytest','combined',None),
    ('','echo "&& git status"','combined',None),
    ('','echo \\; git status','combined',None),
    ('','free -h','combined','system'),
    ('','history | tail -n 30','combined','terminal'),
    ('','source .venv/bin/activate','combined','environment'),
    ('','pwd','combined','navigation'),
    ('','cd x && .venv/bin/python3.12 src/main.py','combined','launch'),
    ('','uv run pytest -q','combined','test'),
    ('','poetry run python -m build','combined','build'),
    ('测试','echo hi','name','test'),
])
def test_classifier(name,command,mode,expected):
    assert classify({'name':name,'command':command},mode,ALIASES)==expected


def test_default_templates_have_expected_categories():
    expected=['navigation','navigation','navigation','navigation','terminal','terminal','system','system','system','git']
    assert [classify(i,'combined',ALIASES) for i in make_default_commands()]==expected


def test_preview_default_preference_and_ambiguity(tmp_path):
    original=data(tmp_path); before=deepcopy(original)
    rows=proposals(original,LABELS,ALIASES)
    assert original==before
    assert {i:(old,new,why) for i,old,new,why in rows}=={
        'a':('','Appstart','match'),'b':('','Packen','match'),'c':('','Tests','new'),
        'd':('','','unclear'),'g':('','','unclear'),'h':('','Navigation','new')}
    no_create=proposals(original,LABELS,ALIASES,create=False)
    assert ('c','','','missing') in no_create
    assert ('a','','Anwendungsstart','new') in proposals(original,LABELS,ALIASES,prefer_existing=False)
    assert ('e','Privat','Privat','binding') in proposals(original,LABELS,ALIASES,include_grouped=True)
    assert ('f','Leer','Systemüberwachung','new') in proposals(original,LABELS,ALIASES,include_grouped=True)


def test_conflicting_existing_project_group_never_suggested(tmp_path):
    original=data(tmp_path); original['group_projects']['Appstart']=str(tmp_path/'app')
    assert ('a','','','binding') in proposals(original,LABELS,ALIASES)
    with pytest.raises(ValueError): apply_grouping(original,{'a':'Appstart'})
    with pytest.raises(ValueError): apply_grouping(original,{'e':''})
    assert original['commands'][0].get('group') is None


def test_apply_save_undo_and_manual_correction(tmp_path):
    original=data(tmp_path); before=deepcopy(original)
    rows=proposals(original,LABELS,ALIASES)
    assignments={i:new for i,old,new,why in rows}; assignments['c']='Packen'; assignments['d']='Navigation'
    candidate=apply_grouping(original,assignments,{'Tests','Navigation'},color_new=True)
    assert original==before
    assert 'Tests' not in managed_group_names(candidate)
    assert 'Navigation' in managed_group_names(candidate)
    assert candidate['group_colors']['Appstart']=='#123456'
    assert set(candidate['group_colors'])=={'Appstart','Navigation'}
    assert candidate['group_projects']==original['group_projects']
    for old,new in zip(original['commands'],candidate['commands'],strict=True):
        assert {k:v for k,v in old.items() if k!='group'}=={k:v for k,v in new.items() if k!='group'}
    path=tmp_path/'quick.json'; save_quick_commands(path,candidate)
    assert load_quick_commands(path)==normalized_settings(candidate)
    restored=undo_candidate(candidate,(before,deepcopy(candidate)))
    save_quick_commands(path,restored); assert load_quick_commands(path)==before
    changed=deepcopy(candidate); changed['commands'][0]['command']='new command'
    with pytest.raises(ValueError): undo_candidate(changed,(before,candidate))
    assert changed['commands'][0]['command']=='new command'


@pytest.mark.parametrize('assignments,allowed',[({'bad':'Appstart'},()),({'a':'Unknown'},()),({'a':'a\nb'},('a\nb',))])
def test_invalid_plan_does_not_mutate(tmp_path,assignments,allowed):
    original=data(tmp_path); before=deepcopy(original)
    with pytest.raises(ValueError): apply_grouping(original,assignments,allowed)
    assert original==before


def test_no_change_and_group_limit(tmp_path):
    original=data(tmp_path); assert apply_grouping(original,{},color_new=True)==original
    original=normalized_settings({'declared_groups':[str(n) for n in range(250)],'commands':[{'id':'a','name':'Git','command':'git status'}]})
    with pytest.raises(ValueError): apply_grouping(original,{'a':'Git'},('Git',))
    assert len(managed_group_names(original))==250


@pytest.mark.parametrize('language',LANGUAGES)
def test_catalog_and_complete_help(language):
    assert all(translate(key,language).strip() and key in CATALOGS[language] for key in AUTO_KEYS)
    topics,fallback=localized_topics(topics_from_plain_help(_help_text()),language)
    assert not fallback
    topic=next(t for t in topics if t.key.startswith('schnellbefehle-ansicht'))
    assert translate('ag.help',language) in topic.body
    assert all(len(translate('ag.'+key,language))<=60 for key in NAME_RULES)


def test_native_preview_cancel_and_manual_apply(tmp_path):
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QDialog
    from shelldeck_test_qt import get_test_application, dispose_widget
    from shelldeck_quick_autogroup_ui import AutoGroupingDialog
    app=get_test_application(); original=data(tmp_path); before=deepcopy(original)
    dialog=AutoGroupingDialog(None,original,'de')
    try:
        assert dialog.table.rowCount()==6
        dialog.reject(); assert dialog.result_data is None and original==before
        dialog.choices['a'].setCurrentIndex(dialog.choices['a'].findData('Packen'))
        dialog.colors.setChecked(True); dialog.accept()
        assert dialog.result()==QDialog.DialogCode.Accepted
        assert dialog.result_data['commands'][0]['group']=='Packen'
        assert original==before
        dialog.include.setChecked(True)
        assert not dialog.choices['e'].isEnabled()
    finally: dispose_widget(dialog)


def test_native_manager_commit_cancel_and_undo(tmp_path, monkeypatch):
    pytest.importorskip('PySide6')
    from unittest.mock import Mock
    from PySide6.QtWidgets import QMainWindow, QDialog
    import shelldeck_settings_center as center
    from shelldeck_quick_autogroup_ui import AutoGroupingDialog
    from shelldeck_test_qt import get_test_application, dispose_widget
    app=get_test_application(); owner=QMainWindow(); owner.ui_language='de'
    original=data(tmp_path); owner.quick_commands_data=deepcopy(original)
    owner.quick_commands_store_file=tmp_path/'quick.json'
    owner.refresh_quick_commands=Mock(); owner.refresh_quick_command_shortcuts=Mock()
    owner.run_quick_command=Mock()
    save_quick_commands(owner.quick_commands_store_file,original)
    manager=center.QuickCommandManager(owner)
    try:
        monkeypatch.setattr(AutoGroupingDialog,'exec',lambda dialog: QDialog.DialogCode.Rejected)
        manager.auto_group()
        assert load_quick_commands(owner.quick_commands_store_file)==original
        assert not manager.undo_group_button.isEnabled()
        def accept(dialog):
            dialog.choices['a'].setCurrentIndex(dialog.choices['a'].findData('Packen'))
            dialog.colors.setChecked(True)
            dialog.accept()
            return dialog.result()
        monkeypatch.setattr(AutoGroupingDialog,'exec',accept)
        manager.auto_group()
        assert manager.undo_group_button.isEnabled()
        assert load_quick_commands(owner.quick_commands_store_file)['commands'][0]['group']=='Packen'
        monkeypatch.setattr(center,'localized_question',lambda *args,**kwargs: True)
        manager.undo_group()
        assert not manager.undo_group_button.isEnabled()
        assert owner.quick_commands_data==original
        assert load_quick_commands(owner.quick_commands_store_file)==original
        assert owner.refresh_quick_commands.call_count==2
        assert owner.refresh_quick_command_shortcuts.call_count==2
        owner.run_quick_command.assert_not_called()
    finally: dispose_widget(owner)
