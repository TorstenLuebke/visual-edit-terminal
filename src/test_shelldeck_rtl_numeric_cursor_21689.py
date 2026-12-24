"""Bounded RTL numbers must not disable verified clicks outside the run."""
import pytest
from shelldeck_unicode_cells import readline_cell_map
from shelldeck_bash_click import encode_click_request, visible_bash_click
from test_shelldeck_unicode_cells_21682 import cells
from test_shelldeck_bash_click_21626 import Model

@pytest.mark.parametrize('phrase', [
    'سلام ۱۲۳ دنیا', 'مرحبا ١٢٣ بالعالم', 'قیمت ۱۲٫۵ تومان',
    'عدد ١٬٢٣٤ صحيح', 'سلام، دنیا',
])
def test_exact_logical_buffer_and_safe_outside_clicks(phrase):
    line = 'echo '+phrase+' ABCDEF'
    row = cells(*line)
    assert readline_cell_map(row, allow_rtl=True) == (line, dict(enumerate(range(len(line)+1))))
    model = Model(line, cols=80)
    target = line.index('D')
    assert visible_bash_click(model, 0, 10+target) == (line, len(line), target)
    assert visible_bash_click(model, 0, 10) == (line, len(line), 0)
    assert all(visible_bash_click(model, 0, 15+i) is None for i in range(len(phrase)))
    assert encode_click_request(line, len(line), target) == f'{len(line)}\n{target}\n{len(line)}\n{line}\0'.encode()


def test_combined_rtl_letter_in_numeric_phrase():
    phrase = 'سَلام ١٢ دنیا'
    assert readline_cell_map(cells('سَ', *phrase[2:]), allow_rtl=True)[0] == phrase
    assert encode_click_request(phrase, len(phrase), 0).endswith(phrase.encode()+b'\0')

@pytest.mark.parametrize('phrase', [
    '١', 'سلام ١', '١ دنیا', 'سلام  ١ دنیا', 'سلام ١  دنیا',
    'سلام ١| دنیا', 'سلام ١٫ دنیا', 'سلام ٫١ دنیا',
    'سلام ١\nدنیا', 'سلام ١\u202e دنیا', 'سلام ١\u200d دنیا',
    'سلام ١\u0301 دنیا', 'سلام ١\tدنیا', 'سلام ١ A دنیا',
])
def test_unbounded_or_ambiguous_numbers_remain_rejected(phrase):
    with pytest.raises(ValueError):
        encode_click_request(phrase, len(phrase), 0)
    if '\n' not in phrase:
        assert readline_cell_map(cells(*phrase), allow_rtl=True) is None

@pytest.mark.parametrize('index', [4, 5, 6, 8, 9])
def test_style_changes_do_not_authorize_numeric_cells(index):
    row = cells(*'سلام ١٢٣ دنیا')
    row[index]['fg'] = 'red'
    assert readline_cell_map(row, allow_rtl=True) is None


def test_real_vt_cjk_and_numeric_rtl_candidate():
    import shelldeck_vt_screen as vt
    if not vt.is_available():
        pytest.skip('pyte not installed')
    screen = vt.VtScreen(rows=6, cols=80)
    line = 'echo 日本語 قیمت ۱۲٫۵ تومان ABCDEF'
    screen.feed('\x1b[?2004h\x1b[38;2;1;2;3mbash-5.3$ \x1b[0m'+line)
    target = line.index('D')
    assert visible_bash_click(screen, 0, 10+target+3) == (line, len(line), target)
    for i in range(line.index('ق'), line.index(' ABC')):
        assert visible_bash_click(screen, 0, 13+i) is None
