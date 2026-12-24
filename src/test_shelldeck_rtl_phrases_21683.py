"""Conservative Arabic/Persian phrase shaping, without changing VT data."""
from copy import deepcopy

import pytest
from shelldeck_unicode_cells import paint_spans, readline_cell_map
from test_shelldeck_unicode_cells_21682 import cells


@pytest.mark.parametrize('phrase', ['مرحبا بالعالم', 'سلام دنیا', 'سلام به شما'])
def test_phrase_is_shaped_in_one_logical_run(phrase):
    row = cells('A', ' ', *phrase, ' ', 'Z')
    before = deepcopy(row)
    expected = (2, len(phrase), phrase)
    assert paint_spans(row) == {i: expected for i in range(2, 2 + len(phrase))}
    assert row == before
    assert readline_cell_map(row) is None


@pytest.mark.parametrize('separator', ['  ', '|', '  A ', '1', '،'])
def test_no_reordering_across_terminal_columns_or_other_runs(separator):
    left, right = 'سلام', 'دنیا'
    row = cells(*left, *separator, *right)
    spans = paint_spans(row)
    start = len(left) + len(separator)
    assert spans[0] == (0, len(left), left)
    assert spans[start] == (start, len(right), right)
    assert all(i not in spans for i in range(len(left), start))


@pytest.mark.parametrize('attribute', ['fg', 'bg', 'reverse', 'bold', 'italics',
                                       'underscore', 'strikethrough', 'blink'])
def test_do_not_reorder_across_explicit_cell_styles(attribute):
    row = cells(*'سلام دنیا')
    for cell in row[5:]:
        cell[attribute] = 'red' if attribute in ('fg', 'bg') else True
    spans = paint_spans(row)
    assert spans[0] == (0, 4, 'سلام')
    assert 4 not in spans
    assert spans[5] == (5, 4, 'دنیا')


def test_wide_cells_keep_separate_occupancy():
    row = cells(*'سلام دنیا', '日', '', 'A')
    spans = paint_spans(row)
    assert spans[0] == (0, 9, 'سلام دنیا')
    assert spans[9] == spans[10] == (9, 2, '日')
    assert 11 not in spans
