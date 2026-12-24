"""Zoom numeric limits, real Qt events and isolation without starting a shell."""
import pytest
from types import SimpleNamespace
from shelldeck_terminal_zoom import wheel_steps, zoom_size


@pytest.mark.parametrize('remainder,delta,expected', [
    (0, 120, (1, 0)), (0, -240, (-2, 0)), (0, 60, (0, 60)),
    (60, 60, (1, 0)), (60, -30, (0, -30)), (-90, -60, (-1, -30)),
    (0, 12000, (8, 0)), (60, 0, (0, 60)),
])
def test_wheel_steps(remainder, delta, expected):
    assert wheel_steps(remainder, delta) == expected


@pytest.mark.parametrize('size,steps,pixels,expected', [
    (10, 1, False, 11), (10, -1, False, 9), (47, 8, False, 48),
    (6, -8, False, 6), (12.5, 1, False, 13.5), (14, 2, True, 16),
    (96, 1, True, 96), (8, -1, True, 8), (60, -1, False, 59),
    (60, 1, False, 60), (4, 1, False, 5), (4, -1, False, 4),
])
def test_zoom_size(size, steps, pixels, expected):
    assert zoom_size(size, steps, pixels=pixels) == expected


@pytest.fixture
def tabs():
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QWidget, QTextEdit, QPlainTextEdit, QLineEdit
    from PySide6.QtGui import QFont
    from shelldeck_terminal_widget import ShellDeckTerminalWidget
    from shelldeck_test_qt import get_test_application, dispose_widget
    get_test_application()

    class Tab(ShellDeckTerminalWidget):
        def __init__(self, host):
            QWidget.__init__(self)
            self.window = host
            self.output_area = QTextEdit(self)
            self.output_area.setReadOnly(True)
            self.input_line = QPlainTextEdit(self)
            self.input_prompt_label = QLineEdit(self)
            self.terminal_grid = None
            self.set_terminal_font(host.terminal_font)
            for widget in (self.output_area, self.output_area.viewport(), self.input_line,
                           self.input_line.viewport(), self.input_prompt_label):
                widget.installEventFilter(self)
            self.output_area.setPlainText('old output 日本語')
            self.input_line.setPlainText('echo unsubmitted')

        def update_command_task_table_height(self):
            pass

        def closeEvent(self, event):
            QWidget.closeEvent(self, event)

    host = SimpleNamespace(terminal_font=QFont('Monospace', 10))
    first, second = Tab(host), Tab(host)
    yield first, second
    dispose_widget(first)
    dispose_widget(second)


def test_classic_wheel_key_reset_and_tab_isolation(tabs):
    from PySide6.QtCore import Qt, QEvent, QPoint, QPointF
    from PySide6.QtGui import QWheelEvent, QKeyEvent
    from PySide6.QtWidgets import QApplication
    first, second = tabs
    ctrl = Qt.KeyboardModifier.ControlModifier
    def wheel(delta, mods):
        event = QWheelEvent(QPointF(5, 5), QPointF(5, 5), QPoint(), QPoint(0, delta),
                            Qt.MouseButton.NoButton, mods, Qt.ScrollPhase.NoScrollPhase, False)
        QApplication.sendEvent(first.output_area.viewport(), event)
    wheel(60, ctrl)
    assert first._effective_terminal_font().pointSizeF() == 10
    wheel(60, ctrl)
    assert first._effective_terminal_font().pointSizeF() == 11
    assert first.output_area.document().defaultFont().pointSizeF() == 11
    assert first.input_line.font().pointSizeF() == 11
    assert second._effective_terminal_font().pointSizeF() == 10
    assert first.window.terminal_font.pointSizeF() == 10
    wheel(120, Qt.KeyboardModifier.NoModifier)
    assert first._effective_terminal_font().pointSizeF() == 11
    for key, size in [(Qt.Key.Key_Plus, 12), (Qt.Key.Key_Minus, 11), (Qt.Key.Key_0, 10)]:
        event = QKeyEvent(QEvent.Type.KeyPress, key, ctrl)
        QApplication.sendEvent(first.input_line, event)
        assert first._effective_terminal_font().pointSizeF() == size
    assert first.output_area.toPlainText() == 'old output 日本語'
    assert first.input_line.toPlainText() == 'echo unsubmitted'
    assert first._effective_terminal_font().family() == second._effective_terminal_font().family()


def test_vt_zoom_changes_geometry_without_writing_input(tabs):
    from PySide6.QtCore import Qt, QEvent
    from PySide6.QtGui import QKeyEvent
    from PySide6.QtWidgets import QApplication
    import shelldeck_vt_screen as vt
    if not vt.is_available():
        pytest.skip('pyte not installed')
    from shelldeck_terminal_grid import TerminalGridView
    first, _ = tabs
    grid = TerminalGridView(parent=first, font=first._effective_terminal_font())
    first.terminal_grid = grid
    grid.installEventFilter(first)
    grid.resize(800, 400)
    grid._model.feed('retained output')
    before = grid.cell_size()
    sent = []
    grid.dataReady.connect(sent.append)
    ctrl = Qt.KeyboardModifier.ControlModifier
    event = QKeyEvent(QEvent.Type.KeyPress, Qt.Key.Key_Plus, ctrl)
    QApplication.sendEvent(grid, event)
    assert grid.cell_size()[0] > before[0]
    assert 'retained output' in grid._model.transcript_text()
    assert not sent
    grid._model.feed('\x1b[?1049h')
    event = QKeyEvent(QEvent.Type.ShortcutOverride, Qt.Key.Key_Plus, ctrl)
    assert not first._handle_terminal_zoom_event(grid, event)
    grid._model.feed('\x1b[?1049l')
    assert 'retained output' in grid._model.transcript_text()
