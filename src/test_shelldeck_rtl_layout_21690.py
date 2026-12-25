"""Visual RTL selection: exact logical text, conservative fallback, no input."""
import pytest
from shelldeck_rtl_layout import (GlyphRange, utf16_offsets, validated_ranges,
                                  visual_selection, logical_selection_rect)


def test_utf16_offsets_are_not_python_indices():
    assert utf16_offsets('سَ日😀م') == [0, 1, 2, 3, 5, 6]


def test_rtl_visual_order_and_combining_mark():
    text = 'سَلام'
    ranges = [GlyphRange(0, 2, 30, 40), GlyphRange(2, 3, 20, 30),
              GlyphRange(3, 4, 10, 20), GlyphRange(4, 5, 0, 10)]
    checked = validated_ranges(text, ranges, 40)
    assert checked == tuple(ranges)
    assert visual_selection(checked, 32, 38, 40) == (0, 2)
    assert visual_selection(checked, 19, 2, 40) == (3, 5)
    assert logical_selection_rect(checked, 0, 2) == (30, 40)
    assert logical_selection_rect(checked, 1, 2) is None
    assert text[slice(*visual_selection(checked, 32, 38, 40))] == 'سَ'


def test_mixed_direction_only_contiguous_logical_slices():
    # Logical A12B, visual B12A. A visual drag through B and 1 is disjoint.
    checked = validated_ranges('A12B', [GlyphRange(0, 1, 30, 40),
        GlyphRange(1, 2, 10, 20), GlyphRange(2, 3, 20, 30), GlyphRange(3, 4, 0, 10)], 40)
    assert checked
    assert visual_selection(checked, 12, 28, 40) == (1, 3)
    assert visual_selection(checked, 2, 15, 40) is None
    assert logical_selection_rect(checked, 0, 2) is None
    assert logical_selection_rect(checked, 1, 3) == (10, 30)
    assert visual_selection(checked, 0, 40, 40) == (0, 4)


@pytest.mark.parametrize('bad', [
    GlyphRange(0, 1, 0, 0), GlyphRange(0, 1, 0, 11),
    GlyphRange(0, 1, 0, 9), GlyphRange(0, 1, -2, 10),
    GlyphRange(0, 1, float('nan'), 10), GlyphRange(0, 1, 0, float('inf')),
    GlyphRange(1, 1, 0, 10), GlyphRange(0, 2, 0, 10),
])
def test_reject_ambiguous_intervals(bad):
    assert validated_ranges('اب', [bad, GlyphRange(1, 2, 10, 20)], 20) is None


@pytest.mark.parametrize('first,last', [(0, 0), (-1, 5), (5, 21), (float('nan'), 5), (0, float('inf'))])
def test_reject_bad_drag(first, last):
    ranges = (GlyphRange(0, 1, 10, 20), GlyphRange(1, 2, 0, 10))
    assert visual_selection(ranges, first, last, 20) is None


def test_real_qt_shaped_run_and_grid_partial_copy():
    pytest.importorskip('PySide6')
    from shelldeck_vt_screen import is_available
    if not is_available():
        pytest.skip('pyte not installed')
    from PySide6.QtGui import QFont, QImage, QPainter
    from shelldeck_test_qt import get_test_application, dispose_widget
    from shelldeck_terminal_grid import TerminalGridView
    from shelldeck_unicode_cells import paint_spans
    app = get_test_application()
    view = TerminalGridView(rows=5, cols=80)
    sent = []
    view.dataReady.connect(sent.append)
    try:
        view.setFont(QFont('DejaVu Sans', 20))
        view._model.feed('A بتثن Z')
        cells = view._model.row_cells(0)
        span = paint_spans(cells)[2]
        run = view._rtl_run(cells, span)
        assert run.ranges, 'Ordinary Arabic letters must provide a visual mapping'
        first = run.ranges[0]
        assert (first.start, first.end) == (0, 1)
        assert first.left > run.ranges[-1].left
        cw, ch = view.cell_size()
        left, right = run.selection_rect(0, 1)
        a, b = [span[0] * cw + left + (right-left)*f for f in (0.25, 0.75)]
        view._start_selection(0, int(a // cw), int(a // cw))
        view._begin_rtl_drag(0, int(a // cw), a)
        view._extend_selection(0, int(b // cw), pixel_x=b)
        assert view.has_selection()
        assert view._rtl_partial[2:] == (0, 1)
        assert view.selected_text() == 'ب'
        view.copy_selection()
        assert app.clipboard().text() == 'ب'
        # Exercise the real painter with the same layout and a partial highlight.
        image = QImage(int(cw*view._model.cols)+1, int(ch)+1, QImage.Format.Format_ARGB32)
        image.fill(view.default_bg)
        painter = QPainter(image)
        try:
            view._paint_cells_in_row(painter, cells, 0, view._model.cols, cw, ch, 0,
                                     False, 0, 0, None, None, None, view._rtl_partial)
        finally:
            painter.end()
        assert image.pixelColor(int((a+b)/2), 0) == view.selection_bg
        assert not sent
        # A drag leaving the phrase falls back to the existing whole-span rule.
        view._extend_selection(0, 0, pixel_x=0.5*cw)
        assert view._rtl_partial is None
        assert view.selected_text() == 'A بتثن'
        view.clear_selection()
        assert not view.has_selection() and not view.selected_text()
    finally:
        dispose_widget(view)
