"""Profile quick command routing, persistent settings and localized controls."""
import ast
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
import sys

import pytest
from shelldeck_quick_commands import (normalized_command, save_quick_commands, load_quick_commands,
                                      matching_profile_tab, profile_target, command_for_target)
from shelldeck_quick_groups import export_group, import_group
from shelldeck_profiles import normalize_profiles
from shelldeck_i18n import translate, LANGUAGES


def test_options_roundtrip_and_exchange(tmp_path):
    item = normalized_command(dict(id='x', name='Start', command='python visual_edit.py', group='A',
                                   new_tab=True, target_profile=' VisualEdit ', clear_before=True))
    assert item['target_profile'] == 'VisualEdit' and not item['new_tab'] and item['clear_before']
    assert not profile_target(normalized_command({'target_profile': 123}))
    path = tmp_path / 'settings.json'
    save_quick_commands(path, {'commands': [item]})
    assert load_quick_commands(path)['commands'] == [item]
    export_group(path, [item], 'A')
    assert 'target_profile' not in path.read_text() and 'clear_before' not in path.read_text()
    imported = import_group(path, [])[0]
    assert not imported.get('target_profile') and not imported.get('clear_before') and imported['confirm']
    legacy = normalized_command({'command': 'pwd', 'new_tab': True})
    assert legacy['new_tab'] and 'target_profile' not in legacy and 'clear_before' not in legacy


@pytest.mark.parametrize('shell,prefix', [('bash','clear; '), ('zsh','clear; '), ('shelldeck','clear; '),
                                        ('cmd','cls & '), ('powershell','cls; '), ('pwsh','cls; ')])
def test_clear_is_shell_specific_and_opt_in(shell, prefix):
    item = {'command': 'echo "$HOME"\nprintf second', 'clear_before': True}
    assert command_for_target(item, shell) == prefix + item['command']
    assert command_for_target({**item, 'clear_before': False}, shell) == item['command']
    assert command_for_target({'command': '', 'clear_before': True}, shell) == ''
    assert command_for_target({'command': 'pwd', 'variants': {'cmd': 'cd'}, 'clear_before': True}, 'cmd') == 'cls & cd'


class Terminal:
    shell_type = 'bash'
    _shell_generation = 2
    source_profile_name = 'VisualEdit'
    _terminal_cleaned_up = False


def test_profile_provenance_and_current_preference():
    a, b, closed, unrelated = Terminal(), Terminal(), Terminal(), Terminal()
    closed._terminal_cleaned_up = True
    unrelated.source_profile_name = 'Other'; unrelated.title = 'VisualEdit'
    rows = [('w', i, t) for i, t in enumerate((closed, unrelated, a, b))]
    assert matching_profile_tab(rows, 'visualedit') == rows[2]
    assert matching_profile_tab(rows, 'VisualEdit', b) == rows[3]
    assert matching_profile_tab(rows[:2], 'VisualEdit') is None


# Execute the actual production methods in isolation, not a second routing implementation.
def methods():
    tree = ast.parse(Path(__file__).with_name('main.py').read_text(encoding='utf-8'))
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'TerminalWindow')
    selected = [n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name in
                {'run_profile_quick_command', '_wait_profile_quick_command'}]
    ns = dict(TerminalTab=Terminal, profile_target=profile_target, normalize_profiles=normalize_profiles,
              command_for_target=command_for_target, matching_profile_tab=matching_profile_tab,
              translate=translate, quick_question=Mock(return_value=True), Path=Path, os=__import__('os'),
              QTimer=SimpleNamespace(singleShot=Mock()))
    exec(compile(ast.Module(body=selected, type_ignores=[]), 'main.py', 'exec'), ns)
    return ns


def host(tmp_path, existing=True, startup='', profile=True):
    tab = Terminal(); widget = Mock()
    profiles = [{'name':'VisualEdit','shell_type':'bash','working_directory':str(tmp_path),'startup_command':startup}] if profile else []
    return SimpleNamespace(ui_language='de', tab_profiles=profiles, quick_commands_data={},
                           all_terminal_tabs=lambda: [(widget, 0, tab)] if existing else [],
                           current_terminal=lambda: tab if existing else None,
                           quick_group_permitted=Mock(return_value=True), tab_widget_for_tab=lambda t:(widget,0),
                           set_active_tab_widget=Mock(), detached_window_for_tab_widget=lambda w:None,
                           focus_active_terminal=Mock(), show_status=Mock(), _dispatch_quick_command=Mock(),
                           open_profile_in_new_tab=Mock(return_value=tab), _wait_profile_quick_command=Mock()), tab, widget


@pytest.mark.parametrize('existing,startup,profile,expected', [
    (True,'',True,'reuse'), (False,'',True,'create'), (False,'source .venv/bin/activate',True,'startup'),
    (True,'',False,'missing'), (False,'',False,'missing')])
def test_actual_profile_route(tmp_path, existing, startup, profile, expected):
    h, tab, widget = host(tmp_path, existing, startup, profile)
    ns = methods(); item = dict(name='Start', target_profile='VisualEdit', command='python visual_edit.py', clear_before=True)
    ns['run_profile_quick_command'](h,item)
    if expected == 'reuse':
        widget.setCurrentIndex.assert_called_once_with(0)
        h._dispatch_quick_command.assert_called_once_with(tab,'clear; python visual_edit.py',False)
        h.open_profile_in_new_tab.assert_not_called()
    elif expected == 'create':
        h.open_profile_in_new_tab.assert_called_once(); assert tab._profile_quick_pending
        h._wait_profile_quick_command.assert_called_once_with(tab,item,'clear; python visual_edit.py',2,60)
        h._dispatch_quick_command.assert_not_called()
    else:
        h._dispatch_quick_command.assert_not_called(); h._wait_profile_quick_command.assert_not_called()
        if expected == 'startup':
            h.open_profile_in_new_tab.assert_called_once()
        else:
            h.open_profile_in_new_tab.assert_not_called()
        h.show_status.assert_called_once()


def test_confirmation_project_and_pending_guards(tmp_path):
    h, tab, _ = host(tmp_path); ns = methods(); run = ns['run_profile_quick_command']
    item = dict(name='Start', target_profile='VisualEdit', command='echo ok', confirm=True)
    ns['quick_question'].return_value=False
    run(h,item); h._dispatch_quick_command.assert_not_called()
    ns['quick_question'].return_value=True; h.quick_group_permitted.side_effect=[True,False]
    run(h,item); h._dispatch_quick_command.assert_not_called()
    h.quick_group_permitted.side_effect=None; h.quick_group_permitted.return_value=True; tab._profile_quick_pending=True
    run(h,item); h._dispatch_quick_command.assert_not_called()
    h2, _, _ = host(tmp_path,False); h2.quick_commands_data={'group_projects': {'A': str(tmp_path)}}
    run(h2,{**item,'group':'A'}); h2.open_profile_in_new_tab.assert_not_called()


@pytest.mark.parametrize('state', ['ready','starting','closed','busy','timeout','wrong_profile','input'])
def test_wait_only_dispatches_to_ready_original_tab(tmp_path, monkeypatch, state):
    h, tab, _ = host(tmp_path); ns = methods(); wait = ns['_wait_profile_quick_command']
    fake_qt=SimpleNamespace(QProcess=SimpleNamespace(ProcessState=SimpleNamespace(Running=1)))
    monkeypatch.setitem(sys.modules,'PySide6.QtCore',fake_qt)
    tab._profile_quick_pending=True; tab.process=SimpleNamespace(state=lambda:0 if state in ('starting','timeout') else 1)
    tab.input_line=SimpleNamespace(toPlainText=lambda:'typed' if state=='input' else '')
    tab.inline_mode_active=lambda:False; tab.output_ends_with_shell_prompt=lambda text:True
    tab.terminal_output_text_for_state_checks=lambda:'bash-5.3$ '
    tab._terminal_cleaned_up=state=='closed'; tab._awaiting_command_completion=state=='busy'
    if state=='wrong_profile': tab.source_profile_name='Other'
    item={'target_profile':'VisualEdit','command':'pwd'}
    wait(h,tab,item,'pwd',2,0 if state=='timeout' else 5)
    if state=='ready':
        h._dispatch_quick_command.assert_called_once_with(tab,'pwd',False)
    else:
        h._dispatch_quick_command.assert_not_called()
    assert tab._profile_quick_pending == (state=='starting')
    assert ns['QTimer'].singleShot.call_count == (1 if state=='starting' else 0)


def test_help_for_every_language():
    from shelldeck_i18n_profile_quick import PROFILE_QUICK_KEYS, PROFILE_QUICK_ROWS
    from shelldeck_help_locale import localized_topics
    from shelldeck_help_center import topics_from_plain_help
    from test_shelldeck_help_center_295 import _help_text
    base=topics_from_plain_help(_help_text())
    assert set(PROFILE_QUICK_ROWS)==set(LANGUAGES)
    for code, row in PROFILE_QUICK_ROWS.items():
        assert [translate(key,code) for key in PROFILE_QUICK_KEYS]==list(row)
        topics,fallback=localized_topics(base,code); assert not fallback
        body=next(t.body for t in topics if t.key.startswith('schnellbefehle-ansicht'))
        assert all(text in body for text in row[1:])


def test_qt_profile_and_clear_controls_roundtrip():
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QMainWindow
    from shelldeck_quick_commands_ui import QuickCommandDialog
    from shelldeck_test_qt import get_test_application, dispose_widget
    get_test_application(); parent=QMainWindow(); parent.tab_profiles=[{'name':'VisualEdit','shell_type':'bash'}]
    item=normalized_command({'name':'Start','command':'python visual_edit.py','target_profile':'VisualEdit','clear_before':True})
    try:
        for code in LANGUAGES:
            parent.ui_language=code; dialog=QuickCommandDialog(item,'bash',parent)
            try:
                assert tuple(dialog.target.currentData())==('profile','VisualEdit')
                assert dialog.clear_before.isChecked(); dialog.accept(); assert dialog.result_command(item)==item
                dialog.target.setCurrentIndex(0); dialog.clear_before.setChecked(False)
                result=dialog.result_command(item); assert not result.get('target_profile') and not result.get('clear_before')
            finally: dispose_widget(dialog)
    finally: dispose_widget(parent)
