"""Quick-command appearance must not alter command dispatch or language data."""
from copy import deepcopy
from unittest.mock import Mock
import pytest
from shelldeck_quick_appearance import SIDES, SYMBOLS, dock_side, color_value, symbol_value, contrasting_text
from shelldeck_quick_commands import normalized_settings, save_quick_commands, load_quick_commands
from shelldeck_quick_groups import change_group, export_group, import_group
from shelldeck_i18n import LANGUAGES, CATALOGS, translate
from shelldeck_i18n_quick_appearance import APPEARANCE_KEYS
from shelldeck_help_locale import localized_topics
from shelldeck_help_center import topics_from_plain_help
from test_shelldeck_help_center_295 import _help_text


@pytest.mark.parametrize('side', SIDES)
def test_appearance_roundtrip(tmp_path, side):
    settings = normalized_settings({'side':side, 'bar_color':'#AABBCC', 'group_colors':{'Pack':'#112233'}, 'commands':[
        {'id':'a','name':'Build','group':'Pack','command':'printf "日本語"','target_profile':'VisualEdit','clear_before':True,'shortcut':'Ctrl+Alt+9','confirm':True,'color':'#FFCC00','symbol':'⚙'},
        {'id':'b','name':'Other','group':'Pack','command':'pwd'}]})
    before = deepcopy(settings)
    path = tmp_path/'quick.json'; save_quick_commands(path, settings)
    assert load_quick_commands(path)==before==settings
    assert settings['side']==side and settings['bar_color']=='#aabbcc'
    assert settings['commands'][0]['color']=='#ffcc00' and settings['commands'][0]['symbol']=='⚙'
    renamed=change_group(settings,'Pack','Builds')
    assert renamed['group_colors']=={'Builds':'#112233'}
    assert renamed['commands'][0]=={**settings['commands'][0],'group':'Builds'}
    dissolved=change_group(renamed,'Builds','')
    assert not dissolved.get('group_colors') and len(dissolved['commands'])==2
    export=tmp_path/'group.json';export_group(export,settings['commands'],'Pack')
    imported=import_group(export,[])
    assert imported[0]['color']=='#ffcc00' and imported[0]['symbol']=='⚙'
    assert not imported[0].get('target_profile') and imported[0]['confirm']


@pytest.mark.parametrize('value',[None,True,{},'red','#12345','#123456; color: red','url(x)'])
def test_invalid_colors_are_ignored(value):
    assert color_value(value)==''
    assert contrasting_text(value)==''
    assert 'bar_color' not in normalized_settings({'bar_color':value})


def test_visual_metadata_validation():
    assert dock_side('invalid')=='left'
    assert symbol_value('arbitrary text')==''
    assert all(symbol_value(s)==s for s in SYMBOLS)
    assert contrasting_text('#ffffff')=='#000000'
    assert contrasting_text('#000000')=='#ffffff'


@pytest.mark.parametrize('language', LANGUAGES)
def test_new_ui_and_integrated_help(language):
    assert all(key in CATALOGS[language] and translate(key,language).strip() for key in APPEARANCE_KEYS)
    assert all(translate('view.'+side,language).strip() for side in SIDES)
    topics, fallback=localized_topics(topics_from_plain_help(_help_text()),language)
    topic=next(t for t in topics if t.key.startswith('schnellbefehle-ansicht'))
    assert topic.key not in fallback
    assert translate('qa.help',language) in topic.body
    if language!='de':
        assert translate('qa.help',language)!=translate('qa.help','de')


@pytest.mark.parametrize('side', SIDES)
def test_qt_dock_orientations_preserve_terminal(side):
    pytest.importorskip('PySide6')
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QMainWindow, QTextEdit, QListView
    from shelldeck_quick_commands_ui import QuickCommandsDock
    from shelldeck_test_qt import get_test_application, dispose_widget
    app=get_test_application(); owner=QMainWindow()
    owner.quick_commands_data=normalized_settings({'side':side,'commands':[{'id':'a','name':'A','command':'pwd','symbol':'▶','color':'#ffcc00'}]})
    terminal=QTextEdit();terminal.setPlainText('Original\n日本語');document=terminal.document();owner.setCentralWidget(terminal)
    dock=QuickCommandsDock(owner); requested=Mock();dock.commandRequested.connect(requested)
    try:
        areas=dict(left=Qt.DockWidgetArea.LeftDockWidgetArea,right=Qt.DockWidgetArea.RightDockWidgetArea,top=Qt.DockWidgetArea.TopDockWidgetArea,bottom=Qt.DockWidgetArea.BottomDockWidgetArea)
        owner.addDockWidget(areas[side],dock);owner.resize(900,600);owner.show();dock.populate(owner.quick_commands_data['commands'],'bash');app.processEvents()
        for target in SIDES:
            owner.removeDockWidget(dock);dock.configure_side(target);owner.addDockWidget(areas[target],dock);dock.show();app.processEvents()
            assert dock.buttons.flow()==(QListView.Flow.LeftToRight if target in ('top','bottom') else QListView.Flow.TopToBottom)
            item=next(dock.buttons.item(i) for i in range(dock.buttons.count()) if dock.buttons.item(i).data(Qt.ItemDataRole.UserRole)=='a')
            assert item.text()=='▶ A' and item.background().color().name()=='#ffcc00'
            assert terminal.document() is document and terminal.toPlainText()=='Original\n日本語'
        requested.assert_not_called()
    finally:dispose_widget(owner)
