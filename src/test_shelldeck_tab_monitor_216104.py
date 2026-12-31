"""Activity channel, observation state, privacy and optional tab preview."""
import os
import time
from types import SimpleNamespace

import pytest
from shelldeck_tab_activity import Activity, UNKNOWN, TabObservation, bounded_preview, preferences, read_activity, parse_activity


@pytest.mark.parametrize('raw,expected', [
    (b'idle\n', Activity('idle')),
    (b'running:7\n', Activity('running', 7)),
    (b'done:7:0\n', Activity('success', 7, 0)),
    (b'done:7:1\n', Activity('failure', 7, 1)),
    (b'done:7:130\n', Activity('failure', 7, 130)),
    (b'running:0\n', UNKNOWN), (b'running:1:0\n', UNKNOWN),
    (b'done:1:256\n', UNKNOWN), (b'done:1:0', UNKNOWN),
    (b'anything else\n', UNKNOWN), (b'', UNKNOWN),
])
def test_parse(raw, expected):
    assert parse_activity(raw) == expected


def test_missing_or_malformed_file(tmp_path):
    assert read_activity(tmp_path) == UNKNOWN
    path = tmp_path / 'tab_activity'
    path.write_bytes(b'done:2:0\n')
    assert read_activity(tmp_path) == Activity('success', 2, 0)
    path.write_bytes(b'x' * 100000)
    assert read_activity(tmp_path) == UNKNOWN


@pytest.mark.skipif(os.name != 'posix', reason='POSIX special file')
def test_special_file_does_not_block(tmp_path):
    os.mkfifo(tmp_path / 'tab_activity')
    assert read_activity(tmp_path) == UNKNOWN


def test_separate_preferences_and_strict_values():
    assert preferences() == {'activity': False, 'preview': False, 'preview_colors': False}
    assert preferences({'activity': True, 'preview': 'true'}) == {'activity': True, 'preview': False, 'preview_colors': False}
    assert preferences({'preview': True}) == {'activity': False, 'preview': True, 'preview_colors': False}


def test_completion_acknowledgement_and_output_are_independent():
    state = TabObservation()
    state.observe(1, Activity('idle'), 10, True)
    assert state.observe(1, Activity('running', 1), 10, False) == (Activity('running', 1), False)
    assert state.observe(1, Activity('running', 1), 11, False) == (Activity('running', 1), True)
    done = Activity('failure', 1, 7)
    assert state.observe(1, done, 11, False) == (done, True)
    assert state.observe(1, done, 11, True) == (Activity('idle'), False)
    assert state.observe(1, done, 12, False) == (Activity('idle'), True)
    assert state.observe(2, Activity('idle'), 0, False) == (Activity('idle'), False)
    assert state.observe(2, done, 0, False) == (done, False)


def test_bounded_preview_and_unicode():
    rows = ['row ' + str(i) + ' 日本語 سلام ' + 'x'*200 for i in range(50)] + [' ', '']
    result = bounded_preview(rows).splitlines()
    assert len(result) == 24
    assert result[0].startswith('row 26 日本語 سلام')
    assert result[-1].startswith('row 49')
    assert all(len(line) <= 100 for line in result)
    assert bounded_preview([' ', '']) == ''


def wait_for(case, kind, sequence, code=None, timeout=5):
    deadline = time.monotonic() + timeout
    expected = Activity(kind, sequence, code)
    while time.monotonic() < deadline:
        value = read_activity(case.directory.name)
        if value == expected:
            return
        time.sleep(.01)
    pytest.fail(f'Expected {expected}, got {value}')


@pytest.fixture
def bash_session():
    from test_shelldeck_quick_command_same_tab_294 import ReadlineSameTabTests
    import shutil
    if os.name != 'posix' or not shutil.which('bash'):
        pytest.skip('POSIX Bash required')
    case = ReadlineSameTabTests('test_source_cd_and_export_persist_in_same_process')
    case.setUp()
    try:
        if read_activity(case.directory.name) == UNKNOWN:
            pytest.skip('Bash 4.4+ activity channel required')
        yield case
    finally:
        case.tearDown()


def test_real_bash_silent_running_success_failure_and_status(bash_session):
    case = bash_session
    wait_for(case, 'idle', 0)
    os.write(case.fd, b'sleep 0.6\r')
    wait_for(case, 'running', 1)
    wait_for(case, 'success', 1, 0)
    os.write(case.fd, b'false\r')
    wait_for(case, 'failure', 2, 1)
    # The observer must not corrupt the actual shell's previous exit status.
    os.write(case.fd, b'printf "VALUE:%s\\n" "$?"\r')
    case.until(b'VALUE:1')
    wait_for(case, 'success', 3, 0)
    os.write(case.fd, b'\r')
    time.sleep(.15)
    assert read_activity(case.directory.name) == Activity('success', 3, 0)


def test_real_bash_interrupt_and_precommand(bash_session):
    case = bash_session
    os.write(case.fd, b'sleep 30\r')
    wait_for(case, 'running', 1)
    # Give the child time to enter sleep, not just the PS0 expansion.
    time.sleep(.15)
    os.write(case.fd, b'\x03')
    wait_for(case, 'failure', 1, 130)
    case.prefix.write_text('sleep 0.6')
    os.write(case.fd, b'true\r')
    wait_for(case, 'running', 2)
    wait_for(case, 'success', 2, 0)


def test_real_bash_editor_stage_does_not_signal_running(bash_session):
    case = bash_session
    from test_shelldeck_editor_readline_216101 import request
    token = request(case, 'editor-insert', 'sleep 0.6')
    case.wait_ack('ready:' + token)
    assert read_activity(case.directory.name) == Activity('idle')
    os.write(case.fd, b'\x18\x1e')
    wait_for(case, 'running', 1)
    wait_for(case, 'success', 1, 0)


def test_help_all_languages():
    from shelldeck_i18n import CATALOGS, LANGUAGES
    from shelldeck_i18n_tab_monitor import TAB_KEYS, TAB_ROWS
    from shelldeck_help_locale import localized_topics
    from shelldeck_help_center import topics_from_plain_help
    from test_shelldeck_help_center_295 import _help_text
    topics = topics_from_plain_help(_help_text())
    assert set(TAB_ROWS) == set(LANGUAGES)
    for code in LANGUAGES:
        labels, help_text = TAB_ROWS[code]
        assert [CATALOGS[code][key] for key in TAB_KEYS] == labels.split('|')
        localized, fallback = localized_topics(topics, code)
        assert not fallback
        view = next(t for t in localized if t.key == 'ansicht-menu')
        assert help_text in view.body


@pytest.fixture
def monitor_gui(monkeypatch):
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QMainWindow, QTabWidget, QWidget, QPlainTextEdit
    from shelldeck_test_qt import get_test_application, dispose_widget
    import shelldeck_tab_monitor as module
    app = get_test_application()
    class Owner(QMainWindow):
        ui_language = 'de'
        def __init__(self):
            super().__init__()
            self.tabs = QTabWidget(self)
            self.setCentralWidget(self.tabs)
            self.monitor = module.TabMonitor(self, self.menuBar().addMenu('View'))
            self.monitor.attach(self.tabs)
            for i in range(2):
                tab = QWidget()
                tab.output_area = QPlainTextEdit(tab)
                tab.output_area.setPlainText(f'Terminal {i}')
                tab.observation = Activity('idle')
                tab._tab_output_revision = 0
                tab.process_is_running = lambda _process: False
                self.tabs.addTab(tab, str(i))
        def all_terminal_tabs(self):
            return [(self.tabs, i, self.tabs.widget(i)) for i in range(self.tabs.count())]
        def save_settings(self):
            pass
    owner = Owner()
    monkeypatch.setattr(module, 'observe_shell', lambda tab: tab.observation)
    owner.show()
    app.processEvents()
    try:
        yield owner, module, app
    finally:
        owner.monitor.shutdown()
        dispose_widget(owner)


def test_gui_icons_acknowledgement_and_independent_switches(monitor_gui):
    owner, module, app = monitor_gui
    monitor, tabs = owner.monitor, owner.tabs
    assert not monitor._status_timer.isActive()
    tab = tabs.widget(1)
    monitor.set_tab_activity(tab, True)
    assert monitor._status_timer.isActive() and not monitor.preview_action.isChecked()
    assert tabs.tabIcon(0).isNull()
    tab.observation = Activity('running', 1)
    tab._tab_output_revision += 1
    monitor.refresh()
    assert not tabs.tabIcon(1).isNull()
    assert 'Aufgabe läuft' in tabs.tabToolTip(1) and 'Neue Ausgabe' in tabs.tabToolTip(1)
    tab.observation = Activity('success', 1, 0)
    monitor.refresh()
    assert 'erfolgreich' in tabs.tabToolTip(1)
    tabs.setCurrentIndex(1)
    assert 'Shell wartet' in tabs.tabToolTip(1) and 'Neue Ausgabe' not in tabs.tabToolTip(1)
    monitor.set_preferences({'preview': True})
    assert not tabs.tabIcon(1).isNull() and monitor._status_timer.isActive()
    monitor.set_tab_activity(tab, False)
    assert tabs.tabIcon(1).isNull() and not monitor._status_timer.isActive()
    assert monitor.preview_action.isChecked() and not monitor._preview_timer.isActive()


def test_gui_preview_reads_only_target_and_keeps_plain_text(monitor_gui):
    owner, module, app = monitor_gui
    monitor = owner.monitor
    target = owner.tabs.widget(1)
    target.output_area.setPlainText('<b>literal</b>\n日本語')
    assert module.preview_content(target) == '<b>literal</b>\n日本語'
    monitor._create_popup()
    monitor._preview_text.setText(module.preview_content(target))
    from PySide6.QtCore import Qt
    assert monitor._preview_text.textFormat() == Qt.TextFormat.PlainText
    assert owner.tabs.currentIndex() == 0
    monitor.close_preview()
    assert monitor._popup is None and not monitor._preview_timer.isActive()


@pytest.mark.parametrize('stored,expected', [(None, False), (False, False), (True, True),
                                            ('true', False), (1, False)])
def test_tab_opt_in_is_strict_and_workspace_roundtrip(stored, expected):
    from shelldeck_tab_activity import tab_activity_enabled
    from shelldeck_workspaces import workspace_from_tabs, normalize_workspace
    tab = SimpleNamespace(_tab_activity_enabled=stored)
    assert tab_activity_enabled(tab) is expected
    assert not tab_activity_enabled(SimpleNamespace())
    saved = workspace_from_tabs([{'title': 'same', 'tab_activity_enabled': stored},
                                 {'title': 'same'}], name='Test')
    restored = normalize_workspace(saved)['tabs']
    assert [item['tab_activity_enabled'] for item in restored] == [expected, False]


def test_gui_context_opt_in_targets_only_clicked_tab(monitor_gui, monkeypatch):
    from PySide6.QtWidgets import QMenu, QWidget
    owner, module, app = monitor_gui
    monitor, tabs = owner.monitor, owner.tabs
    first, second = tabs.widget(0), tabs.widget(1)
    calls = []
    monkeypatch.setattr(module, 'observe_shell', lambda tab: calls.append(tab) or tab.observation)
    # Migrating an old enabled global setting must leave all tabs disabled.
    monitor.set_preferences({'activity': True, 'preview': True})
    assert not calls and not monitor._status_timer.isActive()
    assert all(tabs.tabIcon(i).isNull() for i in range(2))
    menu = QMenu(owner)
    action = monitor.add_activity_action(menu, second)
    assert action.isCheckable() and not action.isChecked()
    assert action.text() == 'Tab-Aktivitätsanzeige'
    action.trigger()
    assert tabs.currentWidget() is first
    assert calls and all(tab is second for tab in calls)
    assert not tabs.tabIcon(1).isNull() and tabs.tabIcon(0).isNull()
    assert monitor._status_timer.isActive() and monitor.preview_action.isChecked()
    calls.clear()
    first_action = monitor.add_activity_action(menu, first)
    assert not first_action.isChecked()
    first_action.trigger()
    assert set(calls) == {first, second}
    tabs.tabBar().moveTab(1, 0)
    monitor.refresh()
    assert not tabs.tabIcon(tabs.indexOf(second)).isNull()
    action.trigger()
    assert tabs.tabIcon(tabs.indexOf(second)).isNull()
    assert not tabs.tabIcon(tabs.indexOf(first)).isNull()
    first_action.trigger()
    assert not monitor._status_timer.isActive()
    assert monitor.preview_action.isChecked()
    new = QWidget()
    tabs.addTab(new, 'New')
    assert tabs.tabIcon(tabs.indexOf(new)).isNull()
    assert not monitor._status_timer.isActive()
    menu.deleteLater()


def test_gui_restored_tab_and_closed_last_watched_tab(monitor_gui):
    from PySide6.QtWidgets import QWidget
    owner, module, app = monitor_gui
    monitor, tabs = owner.monitor, owner.tabs
    restored = QWidget()
    restored._tab_activity_enabled = True
    restored.observation = Activity('idle')
    tabs.addTab(restored, 'Restored')
    tabs.setCurrentWidget(restored)
    monitor.refresh()
    assert monitor._status_timer.isActive()
    assert not tabs.tabIcon(tabs.indexOf(restored)).isNull()
    tabs.removeTab(tabs.indexOf(restored))
    monitor.refresh()
    assert not monitor._status_timer.isActive()
    restored.deleteLater()
