"""Exact logical buffer verification with only unambiguous visual targets."""
import pytest
from shelldeck_bash_click import encode_click_request, visible_bash_click
from shelldeck_unicode_cells import ambiguous_rtl_click, readline_cell_map
from test_shelldeck_unicode_cells_21682 import cells
from test_shelldeck_bash_click_21626 import Model, MultilineModel


@pytest.mark.parametrize('phrase', ['سلام دنیا', 'مرحبا بالعالم'])
def test_mixed_line_accepts_only_unambiguous_targets(phrase):
    line = 'echo ' + phrase + ' XYZ'
    model = Model(line, cols=80)
    assert visible_bash_click(model, 0, 10) == (line, len(line), 0)
    for i in range(5, 5 + len(phrase)):
        assert visible_bash_click(model, 0, 10 + i) is None
    target = line.index('X')
    assert visible_bash_click(model, 0, 10 + target) == (line, len(line), target)
    model.cursor['x'] = 16
    assert visible_bash_click(model, 0, 10 + target) == (line, 6, target)
    assert encode_click_request(line, 6, target) == (
        f'6\n{target}\n{len(line)}\n{line}\0'.encode('utf-8'))


def test_multiline_phrase_does_not_block_safe_target_on_another_row():
    line = 'echo سلام\nXYZ'
    model = MultilineModel(['bash-5.3$ echo سلام', 'XYZ'], cursor=(1, 3))
    assert visible_bash_click(model, 0, 10) == (line, len(line), 0)
    assert visible_bash_click(model, 0, 16) is None
    assert visible_bash_click(model, 1, 1) == (line, len(line), len(line)-2)


@pytest.mark.parametrize('text', ['\u202e', '\u2067', '\u200d', 'א', '١', 'سA'])
def test_complex_or_invisible_cells_remain_rejected(text):
    assert readline_cell_map(cells(text), allow_rtl=True) is None
    if text != 'سA':
        with pytest.raises(ValueError):
            encode_click_request('echo '+text, 0, 0)


def test_combining_marks_and_single_rtl_letters_keep_safe_boundaries():
    row = cells('A', 'س\u064e', ' ', 'م', 'Z')
    assert readline_cell_map(row) is None
    assert readline_cell_map(row, allow_rtl=True) == (
        'Aسَ مZ', {0: 0, 1: 1, 2: 3, 3: 4, 4: 5, 5: 6})
    assert [ambiguous_rtl_click(row, i) for i in range(5)] == [False, True, True, True, False]
    assert ambiguous_rtl_click(cells('A', 'س', 'Z'), 1)


def test_style_boundaries_still_match_rendering():
    row = cells(*'سلام دنیا')
    row[4]['fg'] = 'red'
    assert not ambiguous_rtl_click(row, 4)
    assert ambiguous_rtl_click(row, 5)


def test_real_vt_mixed_rtl_and_cjk_logical_cell_positions():
    import shelldeck_vt_screen as vt
    if not vt.is_available():
        pytest.skip('pyte not installed')
    screen = vt.VtScreen(rows=6, cols=80)
    line = 'echo 日本語 سلام دنیا ABC'
    screen.feed('\x1b[?2004h\x1b[38;2;1;2;3mbash-5.3$ \x1b[0m'+line)
    row = screen.row_cells(0)
    assert row[16]['continuation']  # second cell of the first CJK glyph
    assert visible_bash_click(screen, 0, 16) is None
    target = line.index('A')
    # Three CJK characters use three additional terminal columns.
    assert visible_bash_click(screen, 0, 10+target+3) == (line, len(line), target)
    rtl_start = 10 + line.index('س') + 3
    assert visible_bash_click(screen, 0, rtl_start) is None
    assert visible_bash_click(screen, 0, rtl_start+4) is None
