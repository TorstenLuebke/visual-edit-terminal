"""Appearance metadata, rendered pixels and system-key conflict regression."""
from copy import deepcopy
import pytest
from shelldeck_quick_appearance import effective_colors, automatic_colors, contrasting_text
from shelldeck_quick_commands import normalized_settings, load_quick_commands, save_quick_commands
from shelldeck_quick_groups import change_group, export_group, import_group
from shelldeck_shortcut_policy import DEFAULTS, normalize_shortcuts, validate_shortcuts
from shelldeck_quick_shortcuts import system_shortcut_conflict
from shelldeck_i18n import LANGUAGES, translate


def settings():
    return normalized_settings({'group_colors': {'Pack':'#226644'}, 'group_text_colors': {'Pack':'#eeeeee'},
        'group_symbols': {'Pack':'★'}, 'commands':[
        {'id':'a','name':'A','group':'Pack','command':'pwd','confirm':True,'target_profile':'Dev','shortcut':'Ctrl+F7'},
        {'id':'b','name':'B','group':'Pack','command':'echo B','color':'#ffffff','text_color':'#123456'},
        {'id':'c','name':'C','command':'echo C'}]})


def test_appearance_roundtrip_and_group_rename(tmp_path):
    data = settings()
    assert effective_colors(data, 'Pack', data['commands'][0]) == ('#226644','#eeeeee')
    assert effective_colors(data, 'Pack', data['commands'][1]) == ('#ffffff','#123456')
    assert effective_colors(data, 'Pack', {'color':'#ffffff'}) == ('#ffffff','#000000')
    path = tmp_path/'quick.json'
    save_quick_commands(path, data)
    assert load_quick_commands(path) == data
    renamed = change_group(data, 'Pack', 'Build')
    assert renamed['group_text_colors'] == {'Build':'#eeeeee'}
    assert renamed['group_symbols'] == {'Build':'★'}
    dissolved = change_group(renamed,'Build','')
    assert not dissolved['group_text_colors'] and not dissolved['group_symbols']
    path = tmp_path/'export.json'
    export_group(path, data['commands'], 'Pack')
    imported = import_group(path, [])
    assert imported[1]['text_color'] == '#123456'
    assert imported[0]['shortcut'] == '' and imported[0]['confirm']


@pytest.mark.parametrize('scope', ['groups','commands','both'])
@pytest.mark.parametrize('palette',['muted','vivid','pastel'])
@pytest.mark.parametrize('overwrite',[False,True])
def test_automatic_color_scope_preserves_execution(scope,palette,overwrite):
    original = settings(); snapshot = deepcopy(original)
    result = automatic_colors(original,scope,overwrite,palette)
    assert original == snapshot
    assert result == automatic_colors(original,scope,overwrite,palette)
    for before, after in zip(original['commands'],result['commands']):
        assert {k:v for k,v in before.items() if k not in ('color','text_color')} == {k:v for k,v in after.items() if k not in ('color','text_color')}
    if scope == 'groups':
        assert result['commands'] == original['commands']
    else:
        assert all(item.get('color') for item in result['commands'])
        assert result['commands'][1].get('color') == '#ffffff' if not overwrite else result['commands'][1].get('color') != '#ffffff'
    if scope == 'commands':
        assert result['group_colors'] == original['group_colors']
    else:
        assert '' in result['group_colors'] and 'Pack' in result['group_colors']
        if not overwrite:
            assert result['group_colors']['Pack'] == '#226644'
    assert result['group_symbols'] == original['group_symbols']


@pytest.mark.parametrize('platform,key',[('linux','Alt+Tab'),('win32','Alt+Tab'),('darwin','Alt+Tab'),('linux','Ctrl+Alt+F3'),('win32','Alt+F4'),('darwin','Alt+F4')])
def test_known_system_reservations(platform,key):
    assert system_shortcut_conflict(key,platform=platform,gn_bindings=set())
    assert validate_shortcuts({**DEFAULTS,'editor':key},[],lambda k:system_shortcut_conflict(k,platform=platform,gn_bindings=set()))


def test_function_keys_configurable_and_existing_bindings_retained():
    assert normalize_shortcuts({'previous':'Ctrl+PgUp'})['help']=='F1'
    assert normalize_shortcuts({'previous':'Ctrl+PgUp'})['quick_bar']=='F8'
    mapping = {**DEFAULTS,'help':'F6','quick_bar':'','editor':'F1','next':'Alt+Shift+F9'}
    assert normalize_shortcuts(mapping)==mapping
    assert validate_shortcuts(mapping,[],lambda _:False) is None
    assert validate_shortcuts(mapping,['F6'],lambda _:False)[1]=='duplicate'
    assert validate_shortcuts({**mapping,'editor':'Ctrl+C'},[],lambda _:False)[1]=='invalid'
    assert system_shortcut_conflict('Ctrl+F9',platform='linux',gn_bindings={'CTRL+F9'})


@pytest.mark.parametrize('language',LANGUAGES)
def test_extended_help_is_available(language):
    from shelldeck_help_locale import localized_topics
    from shelldeck_help_center import topics_from_plain_help
    from test_shelldeck_help_center_295 import _help_text
    topics, fallback=localized_topics(topics_from_plain_help(_help_text()),language)
    topic=next(t for t in topics if t.key.startswith('schnellbefehle-ansicht'))
    assert topic.key not in fallback and translate('qa.help_extended',language) in topic.body
    assert 'einstellungen-menu' not in fallback
    assert translate('keys.help',language) in next(t for t in topics if t.key=='einstellungen-menu').body


@pytest.mark.parametrize('selected',[False,True])
def test_actual_dock_pixels_override_item_stylesheet(selected):
    pytest.importorskip('PySide6')
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QMainWindow
    from shelldeck_quick_commands_ui import QuickCommandsDock
    from shelldeck_test_qt import get_test_application, dispose_widget
    app=get_test_application(); owner=QMainWindow();owner.quick_commands_data=settings()
    dock=QuickCommandsDock(owner)
    try:
        owner.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea,dock);owner.resize(800,500);owner.show()
        dock.buttons.setStyleSheet('QListWidget::item { background: #000000; color: #ffffff; } QListWidget::item:selected { background: #0000ff; }')
        dock.populate(owner.quick_commands_data['commands'],'bash');app.processEvents()
        item=next(dock.buttons.item(i) for i in range(dock.buttons.count()) if dock.buttons.item(i).data(Qt.ItemDataRole.UserRole)=='a')
        if selected:
            dock.buttons.setCurrentItem(item)
        else:
            dock.buttons.clearSelection()
        app.processEvents()
        rect=dock.buttons.visualItemRect(item)
        image=dock.buttons.viewport().grab().toImage()
        ratio=image.devicePixelRatio()
        assert rect.isValid()
        assert image.pixelColor(round((rect.right()-8)*ratio),round(rect.center().y()*ratio)).name()=='#226644'
    finally:dispose_widget(owner)
