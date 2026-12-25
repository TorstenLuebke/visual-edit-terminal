"""Blink invalidation follows the visual RTL caret, not the logical cell."""
import ast
from pathlib import Path
from types import SimpleNamespace

import pytest
from shelldeck_unicode_cells import paint_spans, rtl_word_cell
from test_shelldeck_unicode_cells_21682 import cells
from test_shelldeck_rtl_phrase_caret_21694 import reversed_ranges
from shelldeck_rtl_layout import nearest_internal_rtl_caret


def methods():
    path = Path(__file__).with_name('shelldeck_terminal_grid.py')
    cls = next(node for node in ast.parse(path.read_text(encoding='utf-8')).body
               if isinstance(node, ast.ClassDef) and node.name == 'TerminalGridView')
    names = {'_update_cursor_region', '_toggle_cursor_phase', '_restart_cursor_blink'}
    nodes = [node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name in names]
    namespace = {'QRect': lambda *args: args, 'paint_spans': paint_spans,
                 'rtl_word_cell': rtl_word_cell}
    exec(compile(ast.Module(body=nodes, type_ignores=[]), str(path), 'exec'), namespace)
    return namespace


def fake_view(text, x, *, focused=True, blink=True):
    updates, starts = [], []
    view = SimpleNamespace(_model=SimpleNamespace(cursor={'x':x, 'y':1}, rows=3,
                                    row_cells=lambda y: cells(*text)),
                           _cell_w=10.0, _cell_h=20.0, width=lambda: 800,
                           update=lambda *args: updates.append(args),
                           _cursor_visible_phase=True, cursor_blink=blink,
                           hasFocus=lambda: focused,
                           _blink_timer=SimpleNamespace(start=lambda: starts.append(True)))
    ns = methods()
    view._update_cursor_region = lambda: ns['_update_cursor_region'](view)
    return view, updates, starts, ns


@pytest.mark.parametrize('point', [2,3,4,5,6,7,8,9])
def test_rtl_blink_invalidates_full_row_in_both_phases(point):
    view, updates, _, ns = fake_view('Aبتثن بتثنZ', point)
    ns['_toggle_cursor_phase'](view)
    assert not view._cursor_visible_phase
    ns['_toggle_cursor_phase'](view)
    assert view._cursor_visible_phase
    assert updates == [(0,20,800,21), (0,20,800,21)]


def test_ascii_blink_still_invalidates_only_cursor_cell():
    view, updates, _, ns = fake_view('ABC', 1)
    ns['_toggle_cursor_phase'](view)
    assert updates == [((10,20,11,21),)]


@pytest.mark.parametrize('focused,blink', [(True,True),(False,True),(True,False)])
def test_click_restart_respects_focus_and_blink_setting(focused, blink):
    view, updates, starts, ns = fake_view('AبتثنZ', 2, focused=focused, blink=blink)
    view._cursor_visible_phase = False
    ns['_restart_cursor_blink'](view)
    assert view._cursor_visible_phase == (focused and blink)
    assert starts == ([True] if focused and blink else [])
    assert updates == ([(0,20,800,21)] if focused and blink else [])


@pytest.mark.parametrize('text', ['بت  ثن', 'بت ۱۲۳ ثن', 'بت، ثن'])
def test_space_policy_does_not_unlock_unsupported_phrases(text):
    assert nearest_internal_rtl_caret(text, reversed_ranges(text), len(text)*10,
                                      len(text)*5) is None


def test_qt_rtl_blink_update_covers_visual_boundary():
    pytest.importorskip('PySide6')
    from shelldeck_vt_screen import is_available
    if not is_available():
        pytest.skip('pyte not installed')
    from math import ceil
    from PySide6.QtGui import QFont
    from PySide6.QtWidgets import QWidget
    from PySide6.QtCore import QRect
    from shelldeck_terminal_grid import TerminalGridView
    from shelldeck_test_qt import get_test_application, dispose_widget
    app = get_test_application()
    host = QWidget()
    host.shell_type = 'bash'

    class RecordingGrid(TerminalGridView):
        def update(self, *args):
            if hasattr(self, 'updates'):
                self.updates.append(args)
            return super().update(*args)

    view = RecordingGrid(parent=host,rows=5,cols=80)
    try:
        view.setFont(QFont('DejaVu Sans',20))
        cw,ch = view.cell_size()
        view.resize(ceil(80*cw),ceil(5*ch))
        view._apply_grid_from_size()
        line = 'echo "بتثن بتثن"'
        view.feed('\x1b[?2004h\x1b[38;2;1;2;3mbash-5.3$ \x1b[0m'+line)
        start = 10 + line.index('ب')
        # An asymmetric point ensures the visual caret and logical cell differ.
        view.feed('\x1b[%dG'%(start+1+1))
        row = view._model.row_cells(0)
        pixel = view._rtl_cursor_x(row,paint_spans(row),0,start+1)
        assert pixel is not None
        assert not (start+1)*cw <= pixel <= (start+2)*cw
        view.updates=[]
        view._cursor_visible_phase=True
        for phase in (False,True):
            view._toggle_cursor_phase()
            assert view._cursor_visible_phase is phase
            rect = QRect(*view.updates[-1])
            assert rect.left() <= pixel-1 and rect.right() >= pixel+1
    finally:
        dispose_widget(view)
        dispose_widget(host)
