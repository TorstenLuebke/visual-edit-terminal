"""Grouped drag/drop: model, persistence and Qt event route (no execution)."""
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_quick_commands import normalized_settings, save_quick_commands, load_quick_commands
from shelldeck_quick_groups import move_grouped_command, group_sections, group_preferences
from test_shelldeck_quick_groups_216109 import main_method


def data():
    return normalized_settings({'commands': [
        {'id':'a','name':'A','command':'pwd','shortcut':'Ctrl+Alt+1'},
        {'id':'x','name':'X','command':'pwd','group':'Packen'},
        {'id':'hidden','name':'Hidden','command':'pwd'},
        {'id':'b','name':'B','command':'echo 日本語','shortcut':'Ctrl+Alt+2'},
        {'id':'y','name':'Y','command':'echo y','group':'Packen'},
        {'id':'c','name':'C','command':'echo c'},
    ], 'collapsed_groups':['Packen'], 'expanded_width':240})


def sections(commands):
    return {group: [item['id'] for item in entries] for group, entries in group_sections(commands)}


@pytest.mark.parametrize('target,after,expected', [
    ('b',True,['b','a','c']), ('c',False,['b','a','c']),
    ('c',True,['b','c','a']), ('',False,['b','c','a']),
])
def test_sort_visible_slots(target,after,expected):
    settings=data(); old=deepcopy(settings); visible=['a','b','c','x','y']
    result=move_grouped_command(settings,visible,'a','',target,after)
    assert [i['id'] for i in result if i['id'] in {'a','b','c'}]==expected
    assert result[1]==old['commands'][1] and result[2]==old['commands'][2] and result[4]==old['commands'][4]
    assert {i['id']:i for i in result}=={i['id']:i for i in old['commands']}
    assert settings==old


@pytest.mark.parametrize('target,after,expected', [('x',False,['a','x','y']),('x',True,['x','a','y']),('',False,['x','y','a'])])
def test_cross_group_and_collapsed_heading(tmp_path,target,after,expected):
    settings=data(); old=deepcopy(settings)
    result=move_grouped_command(settings,['a','x','b','y','c'],'a','Packen',target,after)
    assert sections(result)['Packen']==expected
    assert sections(result)['']==['hidden','b','c']
    moved=next(i for i in result if i['id']=='a')
    assert moved=={**old['commands'][0],'group':'Packen'}
    assert settings==old
    path=tmp_path/'quick.json'; candidate={**settings,'commands':result}
    save_quick_commands(path,candidate)
    assert load_quick_commands(path)==candidate


@pytest.mark.parametrize('source,group,target', [('missing','','b'),('hidden','','b'),('a','Missing',''),('a','','a'),('a','Packen','b'),('a','','hidden')])
def test_invalid_or_hidden_targets_are_inert(source,group,target):
    settings=data(); old=deepcopy(settings)
    assert move_grouped_command(settings,['a','x','b','y','c'],source,group,target,False) is None
    assert settings==old


def test_project_binding_cannot_change_via_drag(tmp_path):
    settings=data(); settings['group_projects']={'Packen':str(tmp_path)}
    visible=[i['id'] for i in settings['commands']]
    assert move_grouped_command(settings,visible,'a','Packen','x') is None
    assert move_grouped_command(settings,visible,'x','','b') is None
    assert sections(move_grouped_command(settings,visible,'x','Packen','y',True))['Packen']==['y','x']


def test_main_commit_persists_only_successful_move(tmp_path):
    settings=data(); old=deepcopy(settings); path=tmp_path/'commands.json'
    visible=[i['id'] for i in settings['commands']]
    dock=SimpleNamespace(grouped_move_candidate=lambda *args: move_grouped_command(settings,visible,*args))
    host=SimpleNamespace(quick_commands_dock=dock,quick_commands_data=settings,quick_commands_store_file=path,
                         _quick_commands_updated=Mock(),ui_language='de')
    warning=Mock()
    run=main_method('move_grouped_quick_command',group_preferences=group_preferences,
                    save_quick_commands=save_quick_commands,localized_warning=warning,translate=lambda key,lang:key)
    run(host,'a','Packen','',False)
    assert sections(host.quick_commands_data['commands'])['Packen']==['x','y','a']
    assert load_quick_commands(path)==host.quick_commands_data
    assert settings==old
    host._quick_commands_updated.assert_called_once(); warning.assert_not_called()
    host._quick_commands_updated.reset_mock(); run(host,'missing','Packen','',False)
    host._quick_commands_updated.assert_not_called()
    failed=main_method('move_grouped_quick_command',group_preferences=group_preferences,
                    save_quick_commands=Mock(side_effect=OSError),localized_warning=warning,translate=lambda key,lang:key)
    previous=host.quick_commands_data; failed(host,'b','Packen','x',False)
    assert host.quick_commands_data is previous
    warning.assert_called_once(); host._quick_commands_updated.assert_not_called()


@pytest.mark.parametrize('cancel',[False,True])
def test_qt_group_drag_route_no_execution(monkeypatch,cancel):
    pytest.importorskip('PySide6')
    from PySide6.QtCore import Qt, QPointF
    from PySide6.QtWidgets import QMainWindow, QAbstractItemView
    from shelldeck_test_qt import get_test_application, dispose_widget
    import shelldeck_quick_commands_ui as ui
    app=get_test_application(); window=QMainWindow(); window.quick_commands_data=data()
    window.focus_active_terminal=Mock()
    try:
        dock=ui.QuickCommandsDock(window); window.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea,dock)
        dock.populate(window.quick_commands_data['commands'],'bash'); window.resize(800,600); window.show(); app.processEvents()
        view=dock.buttons
        assert view.dragDropMode()==QAbstractItemView.DragDropMode.DragDrop
        source=next(view.item(i) for i in range(view.count()) if view.item(i).data(Qt.ItemDataRole.UserRole)=='a')
        heading=next(view.item(i) for i in range(view.count()) if view.item(i).data(Qt.ItemDataRole.UserRole+1)=='Packen')
        assert source.flags() & Qt.ItemFlag.ItemIsDragEnabled
        assert not heading.flags() & Qt.ItemFlag.ItemIsDragEnabled
        dispatch=Mock(); moved=Mock(); dock.commandRequested.connect(dispatch); dock.groupedCommandMoved.connect(moved)
        class Drag:
            def __init__(self,parent): self.parent=parent
            def setMimeData(self,mime): self.mime=mime
            def setPixmap(self,pixmap): pass
            def deleteLater(self): pass
            def exec(self,action):
                event=SimpleNamespace(source=lambda:view,mimeData=lambda:self.mime,
                    position=lambda:QPointF(view.visualItemRect(heading).center()),
                    setDropAction=Mock(),accept=Mock(),ignore=Mock())
                view.dragEnterEvent(event); view.dragMoveEvent(event)
                if not cancel: view.dropEvent(event); event.accept.assert_called()
                return Qt.DropAction.IgnoreAction if cancel else Qt.DropAction.MoveAction
        monkeypatch.setattr(ui,'QDrag',Drag)
        view.setCurrentItem(source); view.startDrag(Qt.DropAction.MoveAction)
        if cancel: moved.assert_not_called()
        else: moved.assert_called_once_with('a','Packen','',False)
        dock.request_selected(source); dock.request_selected(heading); app.processEvents()
        dispatch.assert_not_called(); assert window.quick_commands_data['collapsed_groups']==['Packen']
        assert view.count()==6
        from PySide6.QtTest import QTest
        QTest.mouseClick(view.viewport(),Qt.MouseButton.LeftButton,pos=view.visualItemRect(source).center())
        dispatch.assert_called_once_with('a')
    finally: dispose_widget(window)
