"""Plain RTL phrase mapping: prove internal boundaries without guessing mixed-script points."""
import pytest
from shelldeck_rtl_layout import GlyphRange, internal_rtl_carets, nearest_internal_rtl_caret
from shelldeck_unicode_cells import paint_spans, rtl_phrase_boundaries
from shelldeck_bash_click import visible_bash_click
from test_shelldeck_bash_click_21626 import Model
from test_shelldeck_unicode_cells_21682 import cells


def reversed_ranges(text):
    n = len(text)
    return tuple(GlyphRange(i, i+1, 10*(n-i-1), 10*(n-i)) for i in range(n))


@pytest.mark.parametrize('text', ['بتثن بتثن', 'سلام دنیا', 'مرحبا بالعالم'])
def test_plain_phrase_carets_include_spaces(text):
    n = len(text)
    rs = reversed_ranges(text)
    expected = {i: (n-i)*10 for i in range(1,n)}
    assert internal_rtl_carets(text,rs,n*10) == expected
    for i in range(1,n):
        x = (n-i)*10
        assert nearest_internal_rtl_caret(text,rs,n*10,x) == i
    row = cells(*text)
    span = paint_spans(row)[0]
    assert rtl_phrase_boundaries(row,span) == {i:i for i in expected}


@pytest.mark.parametrize('pixel,expected', [(39,5),(40,5),(41,5),(44,5),
                                             (45,4),(46,4),(49,4),(50,4),(51,4)])
def test_space_halves_and_midpoint_choose_defined_edge(pixel,expected):
    text = 'بتثن بتثن'
    assert nearest_internal_rtl_caret(text,reversed_ranges(text),90,pixel) == expected


@pytest.mark.parametrize('text', ['ب12 ن','بت  ثن','بت، ثن','بت\tثن','بت Aثن',
                                  'بت\u202eثن',' بتثن','بتثن ','بت \u064eثن'])
def test_invalid_phrase_geometry_stays_blocked(text):
    assert not internal_rtl_carets(text,reversed_ranges(text),10*len(text))


def test_nonmonotonic_and_cluster_crossing_space_stay_blocked():
    text = 'بت ثن'
    rs = list(reversed_ranges(text))
    rs[0],rs[1] = (GlyphRange(0,1,30,40),GlyphRange(1,2,40,50))
    assert not internal_rtl_carets(text,rs,50)
    assert not internal_rtl_carets(text,(GlyphRange(0,1,40,50),GlyphRange(1,3,20,40),
                                        GlyphRange(3,4,10,20),GlyphRange(4,5,0,10)),50)


def test_combining_cluster_offsets_are_codepoints_not_cells():
    text = 'بَت ثن'
    rs = (GlyphRange(0,2,40,50),GlyphRange(2,3,30,40),GlyphRange(3,4,20,30),
          GlyphRange(4,5,10,20),GlyphRange(5,6,0,10))
    assert internal_rtl_carets(text,rs,50) == {2:40,3:30,4:20,5:10}
    row = cells('بَ','ت',' ','ث','ن')
    span = paint_spans(row)[0]
    assert rtl_phrase_boundaries(row,span) == {1:2,2:3,3:4,4:5}


@pytest.mark.parametrize('phrase', ['بت  ثن','بت ۱۲۳ ثن','بت، ثن'])
def test_unsupported_span_is_not_extended(phrase):
    row = cells(*phrase)
    span = (0,len(row),phrase)
    assert rtl_phrase_boundaries(row,span) is None


def test_verified_phrase_point_and_unchanged_unverified_protection():
    line = 'echo "بتثن بتثن"'
    model = Model(line,cols=80)
    start = 10 + line.index('ب')
    span = paint_spans(model.row_cells(0))[start]
    for i in (0,9):
        assert visible_bash_click(model,0,start,rtl_target=(span,i)) is None
    for i in (4,5):
        assert visible_bash_click(model,0,start,rtl_target=(span,i)) == (line,len(line),start-10+i)
    assert visible_bash_click(model,0,start) is None
    assert visible_bash_click(model,0,start+4) is None
    assert visible_bash_click(model,0,start,rtl_target=(span,7)) == (line,len(line),start-10+7)
    assert visible_bash_click(model,0,start-1,rtl_target=(span,7)) is None
    assert visible_bash_click(model,0,start,rtl_target=((start,9,'بتثن بثتن'),7)) is None
    model.alt = True
    assert visible_bash_click(model,0,start,rtl_target=(span,7)) is None
    model.alt = False
    model.mouse = 1
    assert visible_bash_click(model,0,start,rtl_target=(span,7)) is None
