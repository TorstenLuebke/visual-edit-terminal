"""Selection follows the same glyph spans as painting, in logical text order."""
from copy import deepcopy
from types import SimpleNamespace

import pytest
from shelldeck_unicode_cells import selection_span_bounds
from test_shelldeck_unicode_cells_21682 import cells
from shelldeck_vt_screen import VtScreen


@pytest.mark.parametrize('first,last,expected', [
    (0, 0, (0, 0)), (1, 1, (1, 2)), (2, 2, (1, 2)),
    (2, 3, (1, 3)), (0, 1, (0, 2)), (3, 3, (3, 3)),
])
def test_wide_glyph_selection_bounds(first, last, expected):
    row = cells('A', '日', '', 'Z')
    original = deepcopy(row)
    assert selection_span_bounds(row, first, last) == expected
    assert row == original


@pytest.mark.parametrize('first,last,expected', [
    (0, 0, (0, 0)), (1, 1, (1, 9)), (5, 5, (1, 9)),
    (9, 10, (1, 10)), (0, 2, (0, 9)), (10, 10, (10, 10)),
])
def test_rtl_selection_is_whole_shaped_phrase(first, last, expected):
    row = cells('A', *'سلام دنیا', 'Z')
    original = deepcopy(row)
    assert selection_span_bounds(row, first, last) == expected
    assert row == original


def test_selection_does_not_cross_style_boundary():
    row = cells(*'سلام دنیا')
    for cell in row[5:]:
        cell['fg'] = 'red'
    assert selection_span_bounds(row, 2, 2) == (0, 3)
    assert selection_span_bounds(row, 4, 4) == (4, 4)
    assert selection_span_bounds(row, 6, 6) == (5, 8)


def test_sparse_stored_cells_preserve_attributes_without_creating_cells():
    model = SimpleNamespace(_cols=4)
    row = {1: SimpleNamespace(data='日', fg='red', bold=True),
           2: SimpleNamespace(data='', fg='red', bold=True)}
    before = dict(row)
    result = VtScreen.stored_row_cells(model, row)
    assert [c['char'] for c in result] == [' ', '日', ' ', ' ']
    assert result[1]['fg'] == 'red' and result[1]['bold']
    assert result[2]['continuation']
    assert not result[0]['continuation'] and result[0]['fg'] == 'default'
    assert selection_span_bounds(result, 2, 2) == (1, 2)
    assert row == before
