"""Mixed-direction caret proofs: numeric tokens remain in forward visual order."""
import pytest
from shelldeck_rtl_layout import GlyphRange, complex_rtl_carets, nearest_complex_rtl_caret
from shelldeck_unicode_cells import paint_spans, rtl_cursor_boundaries
from shelldeck_bash_click import visible_bash_click
from test_shelldeck_bash_click_21626 import Model
from test_shelldeck_unicode_cells_21682 import cells


@pytest.mark.parametrize('digits', ['123', '۱۲۳', '١٢٣', '۱۲٫۵', '١٬٢٣٤'])
def test_exact_numeric_and_word_edges(digits):
    text = 'بتثن ' + digits + ' بتثن'
    n = len(text)
    # Fixed independent expected visual order: reverse the words and spaces,
    # but preserve the number. These are synthetic metrics, not a Qt claim.
    visual = list(range(n-1, n-6, -1)) + list(range(5, 5+len(digits))) + list(range(4, -1, -1))
    ranges = tuple(GlyphRange(i, i+1, 10*visual.index(i), 10*(visual.index(i)+1))
                   for i in range(n))
    expected = {1:(n-1)*10, 2:(n-2)*10, 3:(n-3)*10,
                n-3:30, n-2:20, n-1:10}
    expected.update({5+i:50+10*i for i in range(1,len(digits))})
    # Before/after each RTL blank refer to its right/left edge, not to
    # the remote start/end of the adjacent forward numeric token.
    expected.update({4:(n-4)*10, 5:(n-5)*10,
                     5+len(digits):50, 6+len(digits):40})
    assert complex_rtl_carets(text, ranges, n*10) == expected
    for index, edge in expected.items():
        assert nearest_complex_rtl_caret(text, ranges, n*10, edge) == index
        assert nearest_complex_rtl_caret(text, ranges, n*10, edge+1) == index
    for x in set(range(0,n*10+1,10))-set(expected.values()):
        assert nearest_complex_rtl_caret(text, ranges, n*10, x) is None
    for x in range(5,n*10,10):
        midpoint = {45: 5+len(digits), (n-4)*10-5:4}.get(x)
        assert nearest_complex_rtl_caret(text, ranges, n*10, x) == midpoint
    # Reject a Qt layout that reverses digits or overlaps cells.
    wrong = tuple(GlyphRange(i,i+1,10*(n-i-1),10*(n-i)) for i in range(n))
    assert not complex_rtl_carets(text, wrong, n*10)
    assert not complex_rtl_carets(text, ranges[:-1], n*10)
    row = cells(*text)
    span = paint_spans(row)[0]
    assert rtl_cursor_boundaries(row,span) == {i:i for i in expected}
    line = 'echo "'+text+'"'
    model = Model(line,cols=80)
    start = 16
    span = paint_spans(model.row_cells(0))[start]
    for i in range(n+1):
        candidate = visible_bash_click(model,0,start,rtl_target=(span,i))
        assert candidate == ((line,len(line),6+i) if i in expected else None)
    assert visible_bash_click(model,0,start) is None


@pytest.mark.parametrize('text', ['بتثن، بتثن','بتثن؛ بتثن','بتثن؟ بتثن'])
def test_punctuation_edges_are_not_cursor_candidates(text):
    n=len(text)
    rs=tuple(GlyphRange(i,i+1,10*(n-i-1),10*(n-i)) for i in range(n))
    expected={i:10*(n-i) for i in (1,2,3,7,8,9)}
    assert complex_rtl_carets(text,rs,n*10)==expected
    for i in (4,5,6):
        assert nearest_complex_rtl_caret(text,rs,n*10,10*(n-i)) is None


@pytest.mark.parametrize('text', ['بت12ثن','بت  12 ثن','بت 12  ثن','بت A ثن',
    'بت 12| ثن','بت ١٫ ثن','بت\u202eثن','بت 1\u0301 ثن','بتثن بتثن'])
def test_reject_unbounded_or_noncomplex_phrase(text):
    rs=tuple(GlyphRange(i,i+1,10*(len(text)-i-1),10*(len(text)-i)) for i in range(len(text)))
    assert not complex_rtl_carets(text,rs,10*len(text))


@pytest.mark.parametrize("digits", ["123", "۱۲۳", "١٢٣", "۱۲٫۵"])
def test_qt_numeric_and_word_cursor_same_visual_edge(digits):
    pytest.importorskip('PySide6')
    from shelldeck_vt_screen import is_available
    if not is_available():
        pytest.skip('pyte not installed')
    from math import ceil
    from PySide6.QtGui import QFont
    from PySide6.QtWidgets import QWidget
    from PySide6.QtCore import QPointF, Qt
    from shelldeck_terminal_grid import TerminalGridView
    from shelldeck_test_qt import get_test_application, dispose_widget
    app=get_test_application()
    host=QWidget()
    host.shell_type='bash'
    view=TerminalGridView(parent=host,rows=5,cols=80)
    sent, requests = [], []
    view.dataReady.connect(sent.append)
    def move(model,row,col,*,rtl_target=None):
        candidate=visible_bash_click(model,row,col,rtl_target=rtl_target)
        requests.append(candidate)
        return candidate is not None
    host.move_bash_grid_cursor=move
    try:
        view.setFont(QFont('DejaVu Sans',20))
        cw,ch=view.cell_size()
        view.resize(ceil(80*cw),ceil(5*ch))
        view._apply_grid_from_size()
        phrase='بتثن '+digits+' بتثن'
        line='echo "'+phrase+'"'
        prefix='\x1b[?2004h\x1b[38;2;1;2;3mbash-5.3$ \x1b[0m'
        view.feed(prefix+line)
        assert view._model.cursor['x']==10+len(line) and view._model.cursor['y']==0
        start=16
        row=view._model.row_cells(0)
        spans=paint_spans(row)
        span=spans[start]
        assert span == (start, len(phrase), phrase), (span, phrase)
        run=view._rtl_run(row,span)
        indices=(1,2,6,7,7+len(digits),8+len(digits))
        edges=[run.internal_caret_x(i) for i in indices]
        assert all(x is not None for x in edges), (
            digits, indices, edges, run.advance, run.ranges,
            run._cursor_starts, run._reported_edges, run._caret_ranges)
        assert edges[0]>edges[1] and edges[2]<edges[3] and edges[4]>edges[5]
        for index,edge in zip(indices,edges):
            pixel=start*cw+edge
            class Event:
                def position(self): return QPointF(pixel,ch/2)
                def button(self): return Qt.MouseButton.LeftButton
                def modifiers(self): return Qt.KeyboardModifier.ControlModifier
                def accept(self): pass
            assert view._rtl_cursor_target(0,int(pixel//cw),pixel)==(span,index)
            view.mousePressEvent(Event())
            assert requests[-1]==(line,len(line),6+index)
        assert len(requests)==6 and not sent
        from PySide6.QtGui import QTextLine
        for index in (4, 5+len(digits)):
            right, left = run.internal_caret_x(index), run.internal_caret_x(index+1)
            assert right is not None and left is not None and right > left
            # Independently confirm the interior belongs to the actual Qt blank.
            for fraction, target in ((0.25,index+1),(0.5,index),(0.75,index)):
                x = left + fraction*(right-left)
                assert run.line.xToCursor(x/run.scale, QTextLine.CursorPosition.CursorOnCharacter) == index
                pixel = start*cw+x
                assert view._rtl_cursor_target(0,int(pixel//cw),pixel)==(span,target)
                class SpaceEvent:
                    def position(self): return QPointF(pixel,ch/2)
                    def button(self): return Qt.MouseButton.LeftButton
                    def modifiers(self): return Qt.KeyboardModifier.ControlModifier
                    def accept(self): pass
                view.mousePressEvent(SpaceEvent())
                assert requests[-1] == (line,len(line),6+target)
            # Real mouse events carry integer widget coordinates on common
            # platforms. Check both rounded neighbours of the visual midpoint.
            from math import floor, ceil
            midpoint = start*cw + (left+right)/2
            for px in {floor(midpoint), ceil(midpoint)}:
                assert start*cw+left < px < start*cw+right
                target = index if px >= midpoint-0.01*run.scale else index+1
                assert view._rtl_cursor_target(0,int(px//cw),px)==(span,target)
            for target, edge in ((index,right),(index+1,left)):
                view.feed('\x1b[%dG'%(start+target+1))
                assert view._rtl_cursor_x(row,spans,0,start+target)==pytest.approx(start*cw+edge)
            view.feed('\x1b[%dG'%(10+len(line)+1))
        assert len(requests)==12 and not sent
        for index,edge in zip(indices,edges):
            view.feed('\x1b[%dG'%(start+index+1))
            assert view._rtl_cursor_x(row,spans,0,start+index)==pytest.approx(start*cw+edge)
    finally:
        dispose_widget(view)
        dispose_widget(host)


@pytest.mark.parametrize('digits', ['123', '۱۲۳', '١٢٣', '۱۲٫۵'])
def test_recover_geometry_with_ambiguous_direction_edges(digits):
    from shelldeck_rtl_layout import recover_complex_ranges, validated_ranges
    phrase = 'بتثن ' + digits + ' بتثن'
    n = len(phrase)
    order = list(range(n-1, n-6, -1)) + list(range(5, 5+len(digits))) + list(range(4, -1, -1))
    # Model actual nonuniform glyph advances; direction-boundary cursorToX
    # reports the opposite side of the numeric run, not the glyph edge.
    positions = [0.0]
    for i in order:
        positions.append(positions[-1] + 8.0 + (i % 3)*1.25)
    real = [GlyphRange(i, i+1, positions[j], positions[j+1]) for j,i in enumerate(order)]
    logical = sorted(real, key=lambda g: g.start)
    advance = positions[-1]
    expected = complex_rtl_carets(phrase, logical, advance)
    assert len(expected) == 10 + len(digits)-1
    bad = list(logical)
    bad[5] = GlyphRange(5, 6, logical[5].right, logical[4].left)
    assert validated_ranges(phrase, bad, advance) is None
    reported = [x for g in bad for x in (g.left,g.right)]
    # The lost edge is recovered from independent visual hit testing.
    # Only the blank affinity may use this measured edge, not a number edge.
    reported = [x for x in reported if x != logical[5].left]

    def hit(x):
        assert 0 < x < advance
        return next(g.start for g in real if g.left <= x < g.right)

    result = recover_complex_ranges(phrase, tuple(range(n+1)), advance, reported, hit)
    assert result is not None
    actual = complex_rtl_carets(phrase, result, advance)
    assert actual.keys() == expected.keys()
    for i, x in expected.items():
        # Only the independently measured blank edge may differ by the
        # bisection resolution (0.002 px); all other edges stay exact.
        if i == 5+len(digits):
            assert actual[i] == pytest.approx(x, abs=0.002)
        else:
            assert actual[i] == x
    for index, edge in expected.items():
        assert nearest_complex_rtl_caret(phrase, result, advance, edge) == index
    for i in (4,5,5+len(digits),6+len(digits)):
        assert i in complex_rtl_carets(phrase, result, advance)
    for i in (4,5+len(digits)):
        blank = logical[i]
        middle = (blank.left + blank.right) / 2
        assert nearest_complex_rtl_caret(phrase,result,advance,middle) == i
        assert nearest_complex_rtl_caret(phrase,result,advance,middle-0.1) == i+1
        assert nearest_complex_rtl_caret(phrase,result,advance,middle+0.1) == i
    # A missing independent edge at a permitted numeric position must block.
    assert recover_complex_ranges(phrase, tuple(range(n+1)), advance,
                                  [x for x in reported if x != expected[6]], hit) is None
    # Wrong numeric direction and non-glyph returns are never accepted.
    def wrong_hit(x):
        i = hit(x)
        return 9+len(digits)-i if 5 <= i < 5+len(digits) else i
    assert recover_complex_ranges(phrase, tuple(range(n+1)), advance, reported, wrong_hit) is None
    assert recover_complex_ranges(phrase, tuple(range(n+1)), advance, reported, lambda x: None) is None


@pytest.mark.parametrize('digit', ['1', '۱', '١'])
def test_single_digit_has_two_distinct_verified_blank_affinities(digit):
    text = 'بت ' + digit + ' ثن'
    n = len(text)
    ranges = tuple(GlyphRange(i,i+1,10*(n-i-1),10*(n-i)) for i in range(n))
    assert complex_rtl_carets(text,ranges,70) == {
        1:60, 2:50, 3:40, 4:30, 5:20, 6:10}
    for pixel, index in ((21,5),(25,4),(29,4),(41,3),(45,2),(49,2)):
        assert nearest_complex_rtl_caret(text,ranges,70,pixel) == index
    assert nearest_complex_rtl_caret(text,ranges,70,35) is None
    assert nearest_complex_rtl_caret(text,ranges,70,0) is None
    assert nearest_complex_rtl_caret(text,ranges,70,70) is None


@pytest.mark.parametrize('digits', ['123', '۱۲۳', '١٢٣', '۱۲٫۵'])
def test_rounded_pixels_in_verified_blank(digits):
    from math import floor, ceil
    text = 'بتثن ' + digits + ' بتثن'
    n = len(text)
    order = list(range(n-1,n-6,-1)) + list(range(5,5+len(digits))) + list(range(4,-1,-1))
    edges = [0.0]
    for i in order:
        edges.append(edges[-1]+7.13+(i%3)*1.17)
    ranges = tuple(GlyphRange(i,i+1,edges[order.index(i)],edges[order.index(i)+1])
                   for i in range(n))
    for i in (4,5+len(digits)):
        blank = ranges[i]
        for scale in (0.73,1.0):
            origin = 117.35
            midpoint = (blank.left+blank.right)/2
            absolute = origin + scale*midpoint
            for px in {floor(absolute),ceil(absolute)}:
                local = (px-origin)/scale
                assert blank.left < local < blank.right
                target = i if local >= midpoint-0.01 else i+1
                assert nearest_complex_rtl_caret(text,ranges,edges[-1],local)==target
