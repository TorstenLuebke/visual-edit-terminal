"""One visible glyph can be selected with an actual short mouse drag."""
import pytest
from shelldeck_unicode_cells import selection_drag_started


@pytest.mark.parametrize('a,b,width,row_changed,expected', [
    (20, 20, 10, False, False), (20, 20.25, 10, False, False),
    (20, 21, 10, False, True), (24, 21, 10, False, True),
    (20, 20, 10, True, True), (1, 1.5, 2, False, True),
    (1, 1.2, 2, False, False), (0, 3, 0, False, False),
    (0, float('nan'), 10, False, False),
])
def test_drag_threshold(a, b, width, row_changed, expected):
    assert selection_drag_started(a, b, width, row_changed=row_changed) is expected


@pytest.fixture
def grid():
    pytest.importorskip('PySide6')
    from shelldeck_vt_screen import is_available
    if not is_available():
        pytest.skip('pyte not installed')
    from shelldeck_test_qt import get_test_application, dispose_widget
    from shelldeck_terminal_grid import TerminalGridView
    from PySide6.QtGui import QFont
    app = get_test_application()
    view = TerminalGridView(rows=5, cols=80)
    view.setFont(QFont('DejaVu Sans', 20))
    sent = []
    view.dataReady.connect(sent.append)
    try:
        yield app, view, sent
    finally:
        dispose_widget(view)


def mouse(view, kind, x, row=0):
    from PySide6.QtCore import QEvent, QPointF, Qt
    from PySide6.QtGui import QMouseEvent
    from PySide6.QtWidgets import QApplication
    types = {'press': QEvent.Type.MouseButtonPress, 'move': QEvent.Type.MouseMove,
             'release': QEvent.Type.MouseButtonRelease}
    pos = QPointF(x, (row + .5) * view._cell_h)
    button = Qt.MouseButton.NoButton if kind == 'move' else Qt.MouseButton.LeftButton
    buttons = Qt.MouseButton.NoButton if kind == 'release' else Qt.MouseButton.LeftButton
    event = QMouseEvent(types[kind], pos, pos, button, buttons, Qt.KeyboardModifier.NoModifier)
    QApplication.sendEvent(view, event)


@pytest.mark.parametrize('reverse', [False, True])
@pytest.mark.parametrize('move_event', [False, True])
@pytest.mark.parametrize('text,col,expected,bounds', [
    ('printf', 1, 'r', (1, 1)), ('ÄÖÜ', 1, 'Ö', (1, 1)),
    ('A日Z', 2, '日', (1, 2)),
])
def test_single_visible_glyph_including_release_endpoint(grid, reverse, move_event,
                                                         text, col, expected, bounds):
    app, view, sent = grid
    view.feed(text)
    cw = view._cell_w
    first, last = (col + .15) * cw, (col + .85) * cw
    if reverse:
        first, last = last, first
    mouse(view, 'press', first)
    assert not view.has_selection()
    if move_event:
        mouse(view, 'move', last)
        assert view.selected_text() == expected
    mouse(view, 'release', last)
    assert view.has_selection()
    assert view.selected_text() == expected
    assert view._normalized_selection() == ((0, bounds[0]), (0, bounds[1]))
    assert [i for i in range(5) if view._is_selected(i, 0)] == list(range(bounds[0], bounds[1]+1))
    view.copy_selection()
    assert app.clipboard().text() == expected
    assert not sent


def test_stationary_click_and_drag_back_do_not_select(grid):
    _, view, sent = grid
    view.feed('abc')
    cw = view._cell_w
    mouse(view, 'press', .25*cw)
    mouse(view, 'release', .25*cw)
    assert not view.has_selection()
    mouse(view, 'press', .25*cw)
    mouse(view, 'move', .75*cw)
    assert view.selected_text() == 'a'
    mouse(view, 'move', .25*cw)
    mouse(view, 'release', .25*cw)
    assert not view.has_selection()
    assert not sent


@pytest.mark.parametrize('reverse', [False, True])
def test_rtl_single_letter_via_mouse_events(grid, reverse):
    app, view, sent = grid
    view.feed('بتثن')
    from shelldeck_unicode_cells import paint_spans
    cells = view._model.row_cells(0)
    span = paint_spans(cells)[0]
    run = view._rtl_run(cells, span)
    assert run.ranges, 'Simple Arabic letters must provide a visual mapping'
    left, right = run.selection_rect(0, 1)
    first, last = left + .15*(right-left), left + .85*(right-left)
    if reverse:
        first, last = last, first
    mouse(view, 'press', first)
    mouse(view, 'move', last)
    mouse(view, 'release', last)
    assert view.has_selection()
    assert view._rtl_partial[2:] == (0, 1)
    assert view.selected_text() == 'ب'
    view.copy_selection()
    assert app.clipboard().text() == 'ب'
    assert not sent
