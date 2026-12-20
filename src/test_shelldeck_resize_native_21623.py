"""Real pyte and Qt regression for the reported splitter drag."""
import os
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PySide6.QtWidgets import QApplication, QWidget
from shelldeck_vt_screen import VtScreen
from shelldeck_terminal_grid import TerminalGridView


def _content(model):
    return [line for line in model.transcript_lines() if line]


def test_readline_redraw_after_height_change():
    model = VtScreen(rows=15, cols=100, history=200)
    model.feed(b'command\r\nline one\r\nline two\r\nline two\r\nbash$ ')
    expected = _content(model)
    for _ in range(10):
        for height in (10, 4, 2, 1, 6, 15):
            model.resize(height, 100)
            # Bytes observed from interactive Bash on a POSIX PTY during
            # SIGWINCH: erase current line and repaint the same prompt.
            model.feed(b'\r\x1b[K\rbash$ ')
            assert _content(model) == expected
            assert model.cursor['x'] == 6


def test_alternate_screen_keeps_saved_normal_lines_on_height_resize():
    model = VtScreen(rows=12, cols=80, history=200)
    model.feed(b'first\r\nsecond\r\nbash$ ')
    expected = _content(model)
    model.feed(b'\x1b[?1049hTUI')
    model.resize(2, 80)
    model.resize(12, 80)
    model.feed(b'\x1b[?1049l')
    assert _content(model) == expected


def test_grid_splitter_resize_with_prompt_redraw():
    app = QApplication.instance() or QApplication([])
    host = QWidget()
    host.shell_type = 'bash'
    grid = TerminalGridView(parent=host, rows=12, cols=80)
    try:
        width = int(grid._cell_w * 100 + .5)
        grid.resize(width, int(grid._cell_h * 12 + .5))
        grid._apply_grid_from_size()
        grid.feed(b'command\r\noutput A\r\noutput B\r\nbash$ ')
        expected = _content(grid.model())
        for height in (8, 4, 2, 1, 7, 12) * 3:
            grid.resize(width, int(grid._cell_h * height + .5))
            grid._apply_grid_from_size()
            grid.feed(b'\r\x1b[K\rbash$ ')
            assert _content(grid.model()) == expected
        app.processEvents()
    finally:
        host.close()
