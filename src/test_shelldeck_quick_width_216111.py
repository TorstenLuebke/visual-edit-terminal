"""Width persistence and drag integration; GUI tests require PySide6."""
from copy import deepcopy
from unittest.mock import Mock

import pytest
from shelldeck_quick_commands import (
    load_quick_commands, save_quick_commands, normalized_settings,
    normalized_dock_width, dock_width_key,
)


@pytest.mark.parametrize('value,normal,compact', [
    (None, 150, 94), (True, 150, 94), ('230', 150, 94),
    (20, 84, 84), (900, 600, 600), (230, 230, 230),
])
def test_width_normalization(value, normal, compact):
    assert normalized_dock_width(value) == normal
    assert normalized_dock_width(value, True) == compact


def test_widths_persist_without_mutating_commands_or_groups(tmp_path):
    data = normalized_settings({'commands': [{'id': 'a', 'name': 'A', 'command': 'pwd',
                                              'group': 'Test', 'shortcut': 'Ctrl+Alt+9'}],
                                'collapsed_groups': ['Test'], 'compact': True})
    assert data['expanded_width'] == 150 and data['compact_width'] == 94
    original = deepcopy(data)
    data[dock_width_key(False)] = 310
    data[dock_width_key(True)] = 180
    path = tmp_path / 'quick_commands.json'
    save_quick_commands(path, data)
    loaded = load_quick_commands(path)
    assert loaded == data
    assert {k: v for k, v in loaded.items() if not k.endswith('_width')} == {
        k: v for k, v in original.items() if not k.endswith('_width')}


@pytest.mark.parametrize('side', ['left', 'right'])
def test_qt_drag_resize_preserves_terminal_and_persists_on_release(tmp_path, side):
    pytest.importorskip('PySide6')
    from PySide6.QtCore import Qt, QEvent, QPointF
    from PySide6.QtGui import QMouseEvent
    from PySide6.QtWidgets import QMainWindow, QTextEdit, QApplication
    from shelldeck_quick_commands_ui import QuickCommandsDock
    from shelldeck_test_qt import get_test_application, dispose_widget
    app = get_test_application()
    window = QMainWindow()
    window.quick_commands_data = normalized_settings({'side': side, 'expanded_width': 160})
    terminal = QTextEdit()
    terminal.setPlainText('Lange Ausgabe ' * 60 + '\n' + 'Historie\n' * 40)
    text, document = terminal.toPlainText(), terminal.document()
    window.setCentralWidget(terminal)
    dock = QuickCommandsDock(window)
    area = Qt.DockWidgetArea.LeftDockWidgetArea if side == 'left' else Qt.DockWidgetArea.RightDockWidgetArea
    window.addDockWidget(area, dock)
    dock.populate(window.quick_commands_data['commands'], 'bash')
    window.resize(1000, 650)
    window.show()
    app.processEvents()
    path = tmp_path / 'quick.json'
    changed = Mock(side_effect=lambda: save_quick_commands(path, window.quick_commands_data))
    dock.changed.connect(changed)
    commands = Mock(); dock.commandRequested.connect(commands)
    try:
        grip = dock.resize_grip
        assert grip.isVisible() and dock.width() == 160
        x = grip.mapToGlobal(grip.rect().center()).x()
        center = dock.mapToGlobal(dock.rect().center()).x()
        assert (x > center) == (side == 'left')
        start = QPointF(grip.mapToGlobal(grip.rect().center()))
        sign = 1 if side == 'left' else -1
        end = QPointF(start.x() + sign * 95, start.y())

        def send(kind, pos, button, buttons):
            local = QPointF(grip.mapFromGlobal(pos.toPoint()))
            event = QMouseEvent(kind, local, pos, button, buttons, Qt.KeyboardModifier.NoModifier)
            QApplication.sendEvent(grip, event)
            app.processEvents()

        send(QEvent.Type.MouseButtonPress, start, Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton)
        send(QEvent.Type.MouseMove, end, Qt.MouseButton.NoButton, Qt.MouseButton.LeftButton)
        assert dock.width() == 255
        assert window.quick_commands_data['expanded_width'] == 160
        changed.assert_not_called()
        send(QEvent.Type.MouseButtonRelease, end, Qt.MouseButton.LeftButton, Qt.MouseButton.NoButton)
        changed.assert_called_once()
        assert load_quick_commands(path)['expanded_width'] == 255
        assert load_quick_commands(path)['compact_width'] == 94
        # A second drag narrows the dock again.
        changed.reset_mock()
        start = QPointF(grip.mapToGlobal(grip.rect().center()))
        end = QPointF(start.x() - sign * 45, start.y())
        send(QEvent.Type.MouseButtonPress, start, Qt.MouseButton.LeftButton, Qt.MouseButton.LeftButton)
        send(QEvent.Type.MouseMove, end, Qt.MouseButton.NoButton, Qt.MouseButton.LeftButton)
        send(QEvent.Type.MouseButtonRelease, end, Qt.MouseButton.LeftButton, Qt.MouseButton.NoButton)
        changed.assert_called_once()
        assert load_quick_commands(path)['expanded_width'] == 210
        # Construct a second dock from the saved preferences, as on restart.
        reopened = QMainWindow()
        try:
            reopened.quick_commands_data = load_quick_commands(path)
            restored = QuickCommandsDock(reopened)
            assert restored.minimumWidth() == restored.maximumWidth() == 210
        finally:
            dispose_widget(reopened)
        dock.set_compact(True); app.processEvents(); assert dock.width() == 94
        dock.set_compact(False); app.processEvents(); assert dock.width() == 210
        dock.set_pinned(False); dock.collapse(); app.processEvents()
        assert dock.width() == 27 and not grip.isVisible()
        dock.expand(); app.processEvents(); assert dock.width() == 210
        assert terminal.document() is document and terminal.toPlainText() == text
        commands.assert_not_called()
        for language in ('de', 'fa', 'ja'):
            dock.set_ui_language(language)
            from shelldeck_i18n import translate
            assert grip.toolTip() == translate('qc.resize', language)
    finally:
        dispose_widget(window)
