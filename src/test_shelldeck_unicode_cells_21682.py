"""Unicode width, exact cursor boundaries and shaping plans without Qt."""
import pytest
from shelldeck_unicode_cells import paint_spans, readline_cell_map
from shelldeck_bash_click import encode_click_request, visible_bash_click
from test_shelldeck_bash_click_21626 import MultilineModel


def cells(*values):
    return [{'char': c or ' ', 'continuation': c == ''} for c in values]


def test_wide_glyph_reserves_both_cells_without_consuming_neighbor():
    row = cells('A', '日', '', '本', '', 'Z')
    assert paint_spans(row) == {1: (1, 2, '日'), 2: (1, 2, '日'),
                                3: (3, 2, '本'), 4: (3, 2, '本')}
    assert paint_spans(cells('日', 'X')) == {}
    assert readline_cell_map(row) == ('A日本Z', {0: 0, 1: 1, 3: 2, 5: 3, 6: 4})
    assert readline_cell_map(cells('日', 'X')) is None
    assert readline_cell_map(cells('', 'X')) is None


@pytest.mark.parametrize('word', ['سلام', 'مرحبا', 'دنیا'])
def test_rtl_words_shaped_without_mutating_cells(word):
    row = cells('A', *word, ' ', 'Z')
    assert paint_spans(row) == {i: (1, len(word), word) for i in range(1, len(word)+1)}
    assert ''.join(c['char'] for c in row) == 'A' + word + ' Z'
    assert readline_cell_map(row) is None


def test_combining_sequence_has_no_intermediate_click_boundary():
    assert readline_cell_map(cells('e\u0301', 'x')) == ('e\u0301x', {0: 0, 1: 2, 2: 3})
    assert readline_cell_map(cells('\u0301')) is None
    assert readline_cell_map(cells('a\u202e')) is None


def test_bash_visible_cjk_mapping_and_exact_utf8_request():
    model = MultilineModel(['bash-5.3$ echo 日 本 Z'], cursor=(0, 20), cols=30)
    original = model.row_cells
    def row_cells(y):
        result = original(y)
        if y == 0:
            for i in (15, 17):
                assert result[i]['char'] in ('日', '本')
                result[i+1]['continuation'] = True
        return result
    model.row_cells = row_cells
    line = 'echo 日本Z'
    assert visible_bash_click(model, 0, 15) == (line, 8, 5)
    assert visible_bash_click(model, 0, 16) is None
    assert visible_bash_click(model, 0, 17) == (line, 8, 6)
    assert encode_click_request(line, 8, 6) == ('8\n6\n8\n'+line+'\0').encode('utf-8')
    with pytest.raises(ValueError):
        encode_click_request('echo \x1b', 0, 1)


def test_real_vt_wide_cell_metadata():
    import shelldeck_vt_screen as vt
    if not vt.is_available():
        pytest.skip('pyte not installed')
    screen = vt.VtScreen(rows=5, cols=20)
    screen.feed('A日本Z')
    row = screen.row_cells(0)
    assert row[2]['continuation'] and row[4]['continuation']
    assert paint_spans(row)[1] == (1, 2, '日')
    assert paint_spans(row)[3] == (3, 2, '本')
