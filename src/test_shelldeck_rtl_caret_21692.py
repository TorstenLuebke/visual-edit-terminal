"""Conservative internal RTL caret mapping and exact Readline verification."""
import pytest
from shelldeck_rtl_layout import GlyphRange, internal_rtl_carets, nearest_internal_rtl_caret
from shelldeck_bash_click import visible_bash_click
from shelldeck_unicode_cells import paint_spans, rtl_word_boundaries
from test_shelldeck_bash_click_21626 import Model


def ranges():
    return tuple(GlyphRange(i, i+1, 30-10*i, 40-10*i) for i in range(4))


@pytest.mark.parametrize('pixel,expected', [(0,None),(1,None),(5,None),(9,3),
    (10,3),(15,None),(20,2),(25,None),(30,1),(39,None),(40,None),
    (41,None),(float('nan'),None)])
def test_nearest_boundary_never_guesses_edges_or_ties(pixel, expected):
    assert nearest_internal_rtl_caret('بتثن', ranges(), 40, pixel) == expected


def test_reject_mixed_direction_and_nonmonotonic_layout():
    assert internal_rtl_carets('بتثن', ranges(), 40) == {1:30,2:20,3:10}
    for text in ('ب12ن','ب  ن','بAتن','ب\u202eتن'):
        assert not internal_rtl_carets(text, ranges(),40)
    altered = (ranges()[1],ranges()[0],ranges()[2],ranges()[3])
    # Swap the visual coordinates, not only the container order.
    altered = tuple(GlyphRange(i,i+1,g.left,g.right) for i,g in enumerate(altered))
    assert not internal_rtl_carets('بتثن', altered,40)


def test_combining_cluster_has_no_internal_split():
    rs = (GlyphRange(0,2,20,30),GlyphRange(2,3,10,20),GlyphRange(3,4,0,10))
    assert internal_rtl_carets('بَتن',rs,30) == {2:20,3:10}


def test_exact_span_candidate_and_stale_or_unsafe_targets():
    line = 'echo "بتثن"'
    model = Model(line,cols=80)
    start = 10 + line.index('ب')
    span = paint_spans(model.row_cells(0))[start]
    assert rtl_word_boundaries(model.row_cells(0),span) == dict(enumerate(range(5)))
    assert visible_bash_click(model,0,start) is None
    assert visible_bash_click(model,0,start,rtl_target=(span,2)) == (line,len(line),line.index('ب')+2)
    for bad in ((span,0),(span,4),(span,5),((start,4,'بتثب'),2),((start-1,4,'بتثن'),2)):
        assert visible_bash_click(model,0,start,rtl_target=bad) is None
    assert visible_bash_click(model,0,start-1,rtl_target=(span,2)) is None
    model.alt = True
    assert visible_bash_click(model,0,start,rtl_target=(span,2)) is None
    model.alt = False
    model.mouse = 1
    assert visible_bash_click(model,0,start,rtl_target=(span,2)) is None


@pytest.mark.parametrize('phrase',['سلام دنیا','سلام ۱۲۳ دنیا','مرحبا بالعالم'])
def test_complex_phrases_keep_existing_protection(phrase):
    model = Model('echo '+phrase,cols=80)
    span = paint_spans(model.row_cells(0))[15]
    assert rtl_word_boundaries(model.row_cells(0),span) is None
    assert visible_bash_click(model,0,15) is None
    if '۱۲۳' in phrase:
        # A verified RTL space affinity provides both logical candidates,
        # but a raw grid-cell click or an outer/stale span remains blocked.
        line = 'echo '+phrase
        assert visible_bash_click(model,0,15,rtl_target=(span,1)) == (line,len(line),6)
        for index in (4, 5, 8, 9):
            assert visible_bash_click(model,0,15,rtl_target=(span,index)) == (line,len(line),5+index)
        for index in (-1, 0, len(phrase), len(phrase)+1):
            assert visible_bash_click(model,0,15,rtl_target=(span,index)) is None
        assert visible_bash_click(model,0,15,rtl_target=((15,len(phrase),phrase+'x'),4)) is None
        assert visible_bash_click(model,0,15) is None
    else:
        # The new verified plain-phrase mapping may target interior letters,
        # including both space boundaries, but neither outer edge.
        line = 'echo '+phrase
        assert visible_bash_click(model,0,15,rtl_target=(span,1)) == (line,len(line),6)
        for index in (phrase.index(' '), phrase.index(' ')+1):
            assert visible_bash_click(model,0,15,rtl_target=(span,index)) == (line,len(line),5+index)
        for index in (0, len(phrase)):
            assert visible_bash_click(model,0,15,rtl_target=(span,index)) is None


@pytest.mark.parametrize('word,index', [('بتثن',2), ('بتثن بتثن',7),
    ('بتثن بتثن',4), ('بتثن بتثن',5)])
def test_qt_mouse_target_and_visual_caret_same_boundary(word,index):
    pytest.importorskip('PySide6')
    from shelldeck_vt_screen import is_available
    if not is_available():
        pytest.skip('pyte not installed')
    from PySide6.QtGui import QFont
    from PySide6.QtWidgets import QWidget
    from PySide6.QtCore import QPointF, Qt
    from shelldeck_terminal_grid import TerminalGridView
    from shelldeck_test_qt import get_test_application, dispose_widget
    app = get_test_application()
    host = QWidget()
    host.shell_type = 'bash'
    view = TerminalGridView(parent=host,rows=5,cols=80)
    sent, requests = [], []
    view.dataReady.connect(sent.append)
    def move(model,row,col,*,rtl_target=None):
        candidate=visible_bash_click(model,row,col,rtl_target=rtl_target)
        requests.append(candidate)
        return candidate is not None
    host.move_bash_grid_cursor=move
    try:
        # A child QWidget may start at only 100x30 pixels. setFont() derives
        # VT rows/columns from that size, so the prompt can wrap before the
        # test ever exercises the RTL caret. Size by the actual font metrics
        # rather than assuming the constructor's requested rows/columns persist.
        from math import ceil
        view.setFont(QFont('DejaVu Sans',20))
        cw, ch = view.cell_size()
        view.resize(ceil(80 * cw), ceil(5 * ch))
        view._apply_grid_from_size()
        assert view._model.cols >= 80 and view._model.rows >= 5
        line=f'echo "{word}"'
        view.feed('\x1b[?2004h\x1b[38;2;1;2;3mbash-5.3$ \x1b[0m'+line)
        assert view._model.cursor['y'] == 0
        assert view._model.cursor['x'] == 10 + len(line)
        cells=view._model.row_cells(0)
        start=10+line.index('ب')
        spans=paint_spans(cells)
        span=spans[start]
        run=view._rtl_run(cells,span)
        edge=run.internal_caret_x(index)
        assert edge is not None
        pixel=start*view._cell_w+edge
        col=int(pixel//view._cell_w)
        assert view._rtl_cursor_target(0,col,pixel)==(span,index)
        if ' ' in word and index in (word.index(' '), word.index(' ')+1):
            # Both halves of the visible blank must reach their own edge.
            before=run.internal_caret_x(word.index(' '))
            after=run.internal_caret_x(word.index(' ')+1)
            assert before > after
            for fraction, expected in ((0.25,word.index(' ')+1),
                                       (0.50,word.index(' ')), (0.75,word.index(' '))):
                x=start*view._cell_w+after+(before-after)*fraction
                hit=view._rtl_cursor_target(0,int(x//view._cell_w),x)
                assert hit == ((span,expected) if expected is not None else None)
        class Event:
            def position(self): return QPointF(pixel,view._cell_h/2)
            def button(self): return Qt.MouseButton.LeftButton
            def modifiers(self): return Qt.KeyboardModifier.ControlModifier
            def accept(self): pass
        view.mousePressEvent(Event())
        target=line.index('ب')+index
        assert requests==[(line,len(line),target)]
        assert not sent
        # Place the model's logical cursor exactly at the verified point.
        view.feed('\x1b[%dG'%(start+index+1))
        assert view._rtl_cursor_x(cells,spans,0,start+index)==pytest.approx(pixel)
    finally:
        dispose_widget(view)
        dispose_widget(host)
