"""Bounded RTL punctuation/numeric runs, logical clipboard and click safety."""
from copy import deepcopy

import pytest
from shelldeck_unicode_cells import (ambiguous_rtl_click, paint_spans,
                                     selection_span_bounds)
from shelldeck_bash_click import visible_bash_click
from test_shelldeck_unicode_cells_21682 import cells
from test_shelldeck_bash_click_21626 import Model


@pytest.mark.parametrize('phrase', [
    'سلام 123 دنیا', 'سلام ۱۲۳ دنیا', 'مرحبا ١٢٣ بالعالم',
    'قیمت ۱۲٫۵ تومان', 'عدد ١٬٢٣٤ صحيح', 'سلام، دنیا',
    'مرحبا؛ بالعالم', 'سلام؟ دنیا', 'سلام 12 دنیا، امروز 34 خوب',
])
def test_internal_numeric_and_punctuation_run(phrase):
    row = cells('A', ' ', *phrase, ' ', 'Z')
    before = deepcopy(row)
    span = (2, len(phrase), phrase)
    assert paint_spans(row) == {col: span for col in range(2, 2+len(phrase))}
    for col in range(2, 2+len(phrase)):
        assert ambiguous_rtl_click(row, col)
        assert selection_span_bounds(row, col, col) == (2, len(phrase)+1)
    assert not ambiguous_rtl_click(row, 0)
    assert not ambiguous_rtl_click(row, len(row)-1)
    assert row == before


@pytest.mark.parametrize('separator', [
    ' 123  ', '  123 ', ' 123 | ', ' 123; ', ' 123 A ', ' 123.5 ',
    ' ١٫ ', '،  ', ' 123', '123 ', '،', ' | ', ' / ', ' 123 456 ',
    ' 123\\x1b ',
])
def test_no_crossing_of_shell_or_table_boundaries(separator):
    row = cells(*('سلام'+separator+'دنیا'))
    spans = paint_spans(row)
    assert spans[0] == (0, 4, 'سلام')
    start = 4+len(separator)
    assert spans[start] == (start, 4, 'دنیا')
    assert all(i not in spans for i in range(4, start))


@pytest.mark.parametrize('col', [4, 5, 6, 8, 9])
def test_style_changes_break_new_runs(col):
    row = cells(*'سلام 123 دنیا')
    row[col]['fg'] = 'red'
    spans = paint_spans(row)
    assert spans[0] == (0, 4, 'سلام')
    if col == 9:
        assert 9 not in spans
        assert spans[10] == (10, 3, 'نیا')
    else:
        assert spans[9] == (9, 4, 'دنیا')
    assert all(i not in spans for i in range(4, 9))


def test_safe_click_outside_new_numeric_run():
    line = 'echo سلام 123 دنیا XYZ'
    model = Model(line, cols=80)
    assert visible_bash_click(model, 0, 10) == (line, len(line), 0)
    for i in range(line.index('س'), line.index(' XYZ')):
        assert visible_bash_click(model, 0, 10+i) is None
    target = line.index('X')
    assert visible_bash_click(model, 0, 10+target) == (line, len(line), target)


def test_real_vt_selection_and_clipboard_preserve_logical_phrase():
    from shelldeck_vt_screen import is_available
    if not is_available():
        pytest.skip('pyte not installed')
    qt = pytest.importorskip('PySide6.QtWidgets')
    from shelldeck_terminal_grid import TerminalGridView
    app = qt.QApplication.instance() or qt.QApplication([])
    view = TerminalGridView(rows=5, cols=80)
    phrase = 'سلام ۱۲۳ دنیا، امروز'
    try:
        view._model.feed('A '+phrase+' Z')
        view._start_selection(0, 7, 7, explicit=True)
        assert view.selected_text() == phrase
        view.copy_selection()
        assert app.clipboard().text() == phrase
        assert view._normalized_selection() == ((0, 2), (0, len(phrase)+1))
    finally:
        view.close()
        view.deleteLater()
