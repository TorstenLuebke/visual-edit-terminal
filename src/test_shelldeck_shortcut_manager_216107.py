"""Pure policy, locale, and Qt integration tests for window shortcuts."""
import pytest
from shelldeck_shortcut_policy import DEFAULTS, CUSTOM_KEYS, choices_for, normalize_shortcuts, validate_shortcuts, next_tab_index


@pytest.mark.parametrize('bad', [None, [], {'unknown': 'Ctrl+PgUp'}, {'new': 'Ctrl+C'},
    {'new': 'Ctrl+PgUp', 'next': 'Ctrl+PgUp'}, {'editor': ['Ctrl+PgUp']}, {'next': 'Alt+Tab'},
    {'previous': 'Ctrl+D'}, {'next': 'Ctrl+Shift+F1, Ctrl+Shift+F2'}])
def test_invalid_saved_mapping_falls_back_atomically(bad):
    assert normalize_shortcuts(bad) == DEFAULTS


def test_individual_disable_and_restore():
    mapping = normalize_shortcuts({'new': '', 'next': 'Ctrl+PgDown', 'previous': 'Ctrl+PgUp'})
    assert mapping == {**DEFAULTS, 'new': '', 'next': 'Ctrl+PgDown', 'previous': 'Ctrl+PgUp'}
    assert normalize_shortcuts(mapping) == mapping
    assert normalize_shortcuts({}) == DEFAULTS
    assert all('Ctrl+C' not in choices_for(action) for action in DEFAULTS)
    assert '' not in CUSTOM_KEYS


@pytest.mark.parametrize('key', ['Ctrl+PgUp', 'Control+PageUp', 'CTRL+PGUP'])
def test_existing_quick_or_fixed_action_conflict(key):
    assert validate_shortcuts({**DEFAULTS, 'previous': 'Ctrl+PgUp'}, [key], lambda _: '') == ('previous', 'duplicate')


def test_duplicate_within_new_mapping_and_known_os_conflicts():
    mapping = {**DEFAULTS, 'next': 'Ctrl+Shift+F4', 'editor': 'Ctrl+Shift+F4'}
    assert validate_shortcuts(mapping, [], lambda _: '')[1] == 'duplicate'
    assert validate_shortcuts({**DEFAULTS, 'next': 'Ctrl+Shift+F4'}, [], lambda key: key == 'Ctrl+Shift+F4') == ('next', 'system')
    # Even default keys must not be newly assigned over a known system binding.
    assert validate_shortcuts(DEFAULTS, [], lambda _: True)[1] == 'system'
    assert validate_shortcuts({**DEFAULTS, 'next': 'Ctrl+C'}, [], lambda _: '')[1] == 'invalid'


@pytest.mark.parametrize('index,count,delta,expected', [(0,3,-1,2),(2,3,1,0),(1,3,1,2),
    (1,3,-1,0),(-1,0,1,-1),(0,1,-1,0),(0,2,2,0)])
def test_cyclic_tab_navigation(index,count,delta,expected):
    assert next_tab_index(index,count,delta) == expected


def test_22_language_catalog_and_bound_help():
    from shelldeck_i18n import LANGUAGES, translate
    from shelldeck_i18n_shortcuts import SHORTCUT_KEYS, SHORTCUT_ROWS
    from shelldeck_help_locale import localized_topics
    from shelldeck_help_center import topics_from_plain_help
    from test_shelldeck_help_center_295 import _help_text
    assert len(SHORTCUT_ROWS) == len(LANGUAGES) == 22
    topics = topics_from_plain_help(_help_text())
    for code in LANGUAGES:
        assert all(translate(key, code) != key for key in SHORTCUT_KEYS)
        localized, fallback = localized_topics(topics, code)
        assert 'einstellungen-menu' not in fallback
        assert translate('keys.help', code) in next(x for x in localized if x.key == 'einstellungen-menu').body


@pytest.fixture
def manager():
    pytest.importorskip('PySide6')
    from PySide6.QtGui import QAction
    from PySide6.QtWidgets import QMainWindow, QTabWidget, QWidget
    from shelldeck_test_qt import get_test_application, dispose_widget
    from shelldeck_shortcut_manager import ShortcutManager
    app = get_test_application()
    window = QMainWindow()
    window.ui_language = 'de'
    window.view_menu = window.menuBar().addMenu('View')
    settings = window.menuBar().addMenu('Settings')
    window.tab_widget = QTabWidget(window)
    window.setCentralWidget(window.tab_widget)
    for i in range(3): window.tab_widget.addTab(QWidget(), str(i))
    window.active_tab_widget = window.tab_widget
    window.main_terminal_tab_widgets = lambda: [window.tab_widget]
    window.shortcut_preferences = {'next': 'Ctrl+PgDown'}
    window.quick_command_shortcuts = []
    window.quick_commands_data = {'commands': []}
    actions = {}
    for name in ('new','close','rename','history','editor','help','quick_bar'):
        action = QAction(name, window)
        window.view_menu.addAction(action)
        actions[name] = action
    try:
        yield app, window, ShortcutManager(window, settings, actions)
    finally:
        dispose_widget(window)


def test_qt_registration_navigation_and_runtime_language(manager):
    from PySide6.QtGui import QKeySequence
    _, window, m = manager
    assert m.next.shortcut() == QKeySequence('Ctrl+PgDown')
    m.next.trigger()
    assert window.tab_widget.currentIndex() == 1
    m.previous.trigger()
    assert window.tab_widget.currentIndex() == 0
    m.previous.trigger()
    assert window.tab_widget.currentIndex() == 2
    window.ui_language = 'fa'
    m.refresh_language()
    from shelldeck_i18n import translate
    assert m.next.text() == translate('keys.next', 'fa')
    assert m.next.shortcut() == QKeySequence('Ctrl+PgDown')
    m.apply(DEFAULTS)
    assert m.next.shortcut().isEmpty()
    assert window.shortcut_preferences == DEFAULTS


def test_qt_disabled_actions_and_quick_conflicts(manager):
    _, window, m = manager
    window.quick_commands_data = {'commands': [{'shortcut': 'Ctrl+PgUp'}]}
    assert m.check({**m.mapping, 'previous': 'Ctrl+PgUp'})[1] == 'duplicate'
    from PySide6.QtGui import QAction
    fixed = QAction(window); fixed.setShortcut('Ctrl+Shift+F4'); fixed.setEnabled(False)
    assert m.check({**m.mapping, 'editor': 'Ctrl+Shift+F4'})[1] == 'duplicate'


def test_qt_drag_lost_focus_keeps_selected_text():
    pytest.importorskip('PySide6'); pytest.importorskip('pyte')
    from PySide6.QtCore import QEvent
    from shelldeck_terminal_grid import TerminalGridView
    from shelldeck_test_qt import get_test_application, dispose_widget
    app = get_test_application()
    grid = TerminalGridView(rows=5, cols=80)
    try:
        grid.feed('alpha beta')
        grid._start_selection(0, 0, 4, explicit=True)
        grid._selection_scroll_direction = 'up'
        grid._selection_scroll_timer.start()
        app.sendEvent(grid, QEvent(QEvent.Type.UngrabMouse))
        assert not grid._selection_scroll_timer.isActive()
        assert not grid._local_mouse_selection
        assert grid.selected_text() == 'alpha'
    finally:
        dispose_widget(grid)


def test_qt_managed_key_identity(manager):
    from PySide6.QtCore import QEvent, Qt
    from PySide6.QtGui import QKeyEvent
    _, _, m = manager
    event = QKeyEvent(QEvent.Type.ShortcutOverride, Qt.Key.Key_PageDown, Qt.KeyboardModifier.ControlModifier)
    assert m.matches(event)
    event = QKeyEvent(QEvent.Type.ShortcutOverride, Qt.Key.Key_C, Qt.KeyboardModifier.ControlModifier)
    assert not m.matches(event)


@pytest.mark.parametrize('action,key,shift,wire', [
    ('previous', 'PageUp', False, b'\x1b[5;5~'),
    ('next', 'PageDown', False, b'\x1b[6;5~'),
    ('editor', 'F10', True, b'\x1b[21;6~'),
])
def test_unassigned_new_shortcuts_keep_terminal_encoding(action, key, shift, wire):
    from shelldeck_key_encoding import encode_key
    assert normalize_shortcuts({})[action] == ''
    assert encode_key(key, ctrl=True, shift=shift) == wire


@pytest.mark.parametrize('action,key_name,shift,assignment,target,wire', [
    ('previous', 'Key_PageUp', False, 'Ctrl+PgUp', 2, b'\x1b[5;5~'),
    ('next', 'Key_PageDown', False, 'Ctrl+PgDown', 1, b'\x1b[6;5~'),
    ('editor', 'Key_F10', True, 'Ctrl+Shift+F10', 0, b'\x1b[21;6~'),
])
def test_qt_keyboard_delivery_with_terminal_focus(manager, action, key_name, shift,
                                                   assignment, target, wire):
    """Use actual key events, not QAction.trigger(), and inspect PTY-bound bytes."""
    pytest.importorskip('pyte')
    from PySide6.QtCore import Qt
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QVBoxLayout
    from shelldeck_terminal_grid import TerminalGridView
    app, window, m = manager
    page = window.tab_widget.widget(0)
    layout = QVBoxLayout(page)
    grid = TerminalGridView(page)
    layout.addWidget(grid)
    sent = []
    editor_calls = []
    grid.dataReady.connect(sent.append)
    m.actions['editor'].triggered.connect(lambda: editor_calls.append(True))
    window.resize(800, 400)
    window.show()
    window.activateWindow()
    grid.setFocus()
    app.processEvents()
    assert grid.hasFocus(), 'Test requires keyboard focus in the terminal'
    key = getattr(Qt.Key, key_name)
    modifiers = Qt.KeyboardModifier.ControlModifier
    if shift:
        modifiers |= Qt.KeyboardModifier.ShiftModifier

    m.apply(DEFAULTS)
    QTest.keyClick(grid, key, modifiers)
    app.processEvents()
    assert sent == [wire]
    assert window.tab_widget.currentIndex() == 0
    assert not editor_calls

    sent.clear()
    m.apply({**DEFAULTS, action: assignment})
    QTest.keyClick(grid, key, modifiers)
    app.processEvents()
    assert not sent, 'Assigned window shortcut leaked bytes into the terminal'
    assert window.tab_widget.currentIndex() == target
    assert editor_calls == ([True] if action == 'editor' else [])


@pytest.mark.parametrize('action,key_name,shift,assignment,target,wire', [
    ('previous', 'Key_PageUp', False, 'Ctrl+PgUp', 2, b'\x1b[5;5~'),
    ('next', 'Key_PageDown', False, 'Ctrl+PgDown', 1, b'\x1b[6;5~'),
    ('editor', 'Key_F10', True, 'Ctrl+Shift+F10', 0, b'\x1b[21;6~'),
])
@pytest.mark.parametrize('state', ['assigned', 'unassigned', 'password', 'interaction',
                                   'client', 'alternate', 'mouse', 'disabled'])
def test_qt_production_terminal_filter(manager, action, key_name, shift, assignment,
                                       target, wire, state):
    """Use the production tab filter on a real VT grid without spawning a shell."""
    pytest.importorskip('pyte')
    from PySide6.QtCore import QEvent, Qt
    from PySide6.QtGui import QKeyEvent
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QVBoxLayout, QWidget
    from shelldeck_terminal_grid import TerminalGridView
    from shelldeck_terminal_widget import ShellDeckTerminalWidget

    class FilterTab(ShellDeckTerminalWidget):
        def __init__(self, host, parent):
            QWidget.__init__(self, parent)
            self.window = host
            self.terminal_grid = TerminalGridView(self)
            self.terminal_grid.installEventFilter(self)
            QVBoxLayout(self).addWidget(self.terminal_grid)

        def resizeEvent(self, event):
            QWidget.resizeEvent(self, event)

        def closeEvent(self, event):
            QWidget.closeEvent(self, event)

    app, window, m = manager
    window.shortcut_manager = m
    page = window.tab_widget.widget(0)
    tab = FilterTab(window, page)
    QVBoxLayout(page).addWidget(tab)
    grid = tab.terminal_grid
    sent, editor_calls = [], []
    grid.dataReady.connect(sent.append)
    m.actions['editor'].triggered.connect(lambda: editor_calls.append(True))
    m.apply(DEFAULTS if state == 'unassigned' else {**DEFAULTS, action: assignment})
    if state == 'password':
        tab.password_prompt_active = True
    elif state == 'interaction':
        tab.interaction_prompt_active = True
    elif state == 'client':
        tab.client_mode_active = True
    elif state == 'alternate':
        grid.feed('\x1b[?1049h')
        assert grid._model.in_alternate_screen()
    elif state == 'mouse':
        grid.feed('\x1b[?1000h\x1b[?1006h')
        assert grid._mouse_tracking_level()
    elif state == 'disabled':
        m.actions[action].setEnabled(False)
    window.resize(800, 400)
    window.show()
    window.activateWindow()
    grid.setFocus()
    app.processEvents()
    assert grid.hasFocus()
    key = getattr(Qt.Key, key_name)
    modifiers = Qt.KeyboardModifier.ControlModifier
    if shift:
        modifiers |= Qt.KeyboardModifier.ShiftModifier
    # The real filter must claim the override for assigned and protected
    # shortcuts, even if Qt's ordinary menu shortcut registration is absent.
    override = QKeyEvent(QEvent.Type.ShortcutOverride, key, modifiers)
    claimed = tab.eventFilter(grid, override)
    assert claimed == (state not in ('unassigned', 'disabled'))
    QTest.keyClick(grid, key, modifiers)
    app.processEvents()
    if state == 'assigned':
        assert sent == []
        assert window.tab_widget.currentIndex() == target
        assert editor_calls == ([True] if action == 'editor' else [])
    else:
        assert sent == [wire]
        assert window.tab_widget.currentIndex() == 0
        assert editor_calls == []
