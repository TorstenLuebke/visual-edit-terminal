"""Conservative VT cell mapping. Rendering never changes stored terminal text."""
from unicodedata import bidirectional, category


def cell_width(text):
    if len(text) == 1 and ' ' <= text <= '~':
        return 1
    try:
        from wcwidth import wcswidth  # already a dependency of the VT backend
    except ImportError:
        return -1
    return wcswidth(text)


def rtl_word_cell(text):
    # Shape Arabic-script letters with their combining marks, not arbitrary
    # mixed-direction runs, punctuation, or terminal control characters.
    return bool(text and ord(text[0]) > 127 and bidirectional(text[0]) == 'AL'
                and all(category(c)[0] in ('L', 'M') for c in text))


# Different colors, decorations and reverse-video attributes are explicit
# terminal cell boundaries, not ordinary rich-text spans.
_RTL_STYLE = ('fg', 'bg', 'bold', 'italics', 'underscore', 'strikethrough',
              'reverse', 'blink')


def _rtl_letter(cell):
    return not cell.get('continuation') and rtl_word_cell(cell['char']) and cell_width(cell['char']) == 1


def _decimal_cell(text):
    """One visible decimal digit, including Arabic-Indic/Persian digits."""
    return (len(text) == 1 and category(text) == 'Nd'
            and bidirectional(text) in ('EN', 'AN') and cell_width(text) == 1)


def _rtl_phrase_end(cells, start):
    """Include a single ordinary space between equally styled RTL words.

    Only join decimal tokens explicitly surrounded by single spaces and RTL
    letters, or native Arabic punctuation followed by a single space and RTL
    letters. Never cross a row, column separator, shell punctuation, Latin
    text, a wide cell or an explicit attribute change.
    Let Qt shape and order the logical phrase as a whole; do not reverse
    or otherwise modify the underlying screen buffer.
    """
    style = tuple(cells[start].get(k) for k in _RTL_STYLE)

    def matches(index):
        return (index < len(cells) and not cells[index].get('continuation')
                and tuple(cells[index].get(k) for k in _RTL_STYLE) == style)

    def letter(index):
        return matches(index) and _rtl_letter(cells[index])

    def number_end(index):
        # Only decimal tokens between RTL words, not arbitrary terminal
        # syntax. Native decimal/group separators require digits on both sides.
        if not matches(index) or not _decimal_cell(cells[index]['char']):
            return index
        pos = index + 1
        while matches(pos):
            char = cells[pos]['char']
            if _decimal_cell(char):
                pos += 1
            elif (char in ('\u066b', '\u066c') and matches(pos + 1)
                  and _decimal_cell(cells[pos + 1]['char'])):
                pos += 2
            else:
                break
        return pos

    end = start + 1
    while matches(end):
        if _rtl_letter(cells[end]):
            end += 1
        elif cells[end]['char'] == ' ':
            if letter(end + 1):
                end += 2
                continue
            number = number_end(end + 1)
            if (number > end + 1 and matches(number)
                    and cells[number]['char'] == ' ' and letter(number + 1)):
                end = number + 2
                continue
            break
        elif (cells[end]['char'] in ('،', '؛', '؟') and matches(end + 1)
              and cells[end + 1]['char'] == ' ' and letter(end + 2)):
            end += 3
        else:
            break
    return end


def paint_spans(cells):
    """Map occupied visual columns to (start, width, text). Keep VT geometry."""
    spans = {}
    x = 0
    while x < len(cells):
        text = cells[x]['char']
        if cells[x].get('continuation'):
            x += 1
            continue
        if (x + 1 < len(cells) and cells[x + 1].get('continuation')
                and cell_width(text) == 2):
            spans[x] = spans[x + 1] = (x, 2, text)
            x += 2
            continue
        if _rtl_letter(cells[x]):
            end = _rtl_phrase_end(cells, x)
            if end - x > 1:
                span = (x, end - x, ''.join(c['char'] for c in cells[x:end]))
                for col in range(x, end):
                    spans[col] = span
                x = end
                continue
        x += 1
    return spans


def selection_span_bounds(cells, first, last):
    """Expand inclusive selection endpoints to whole painted glyph runs.

    A shaped RTL phrase has no trustworthy per-cell visual-to-logical mapping.
    Select the complete phrase instead of copying unrelated logical letters.
    Wide characters likewise include their continuation cell. Plain cells keep
    their existing selection boundaries; do not reorder the stored text.
    """
    spans = paint_spans(cells)
    left = spans.get(first)
    right = spans.get(last)
    return (left[0] if left else first,
            right[0] + right[1] - 1 if right else last)


def _safe_arabic_cell(text):
    """Only Arabic-script letters with nonspacing marks, no bidi controls."""
    return (rtl_word_cell(text) and cell_width(text) == 1
            and all((category(c).startswith('L') and bidirectional(c) == 'AL')
                    or (category(c).startswith('M') and bidirectional(c) == 'NSM')
                    for c in text))


def rtl_word_boundaries(cells, span):
    """Internal logical cell boundaries of a single safe Arabic-script word.

    No whitespace, numbers, mixed direction or invisible controls are allowed.
    The span must be exactly the one used by the renderer.
    """
    start, width, text = span
    if width < 2 or not 0 <= start < start + width <= len(cells):
        return None
    if paint_spans(cells).get(start) != span:
        return None
    word = cells[start:start + width]
    if not all(not c.get('continuation') and _safe_arabic_cell(c['char']) for c in word):
        return None
    offsets = {0: 0}
    for i, cell in enumerate(word, 1):
        offsets[i] = offsets[i-1] + len(cell['char'])
    return offsets if offsets[width] == len(text) else None


def rtl_phrase_boundaries(cells, span):
    """Internal boundaries in an exact, plain RTL phrase.

    This is only the logical half of the check. The grid must also prove a
    strictly reversed, complete Qt glyph layout before requesting a point.
    Both sides of single spaces are included; outer edges, numeric/punctuation
    runs and controls are excluded.
    """
    start, width, text = span
    if width < 2 or not 0 <= start < start + width <= len(cells):
        return None
    if paint_spans(cells).get(start) != span:
        return None
    run = cells[start:start + width]
    parts = [c['char'] for c in run]
    if (any(c.get('continuation') for c in run)
            or ''.join(parts) != text
            or not _safe_arabic_cell(parts[0]) or not _safe_arabic_cell(parts[-1])
            or any(t != ' ' and not _safe_arabic_cell(t) for t in parts)
            or any(a == b == ' ' for a, b in zip(parts, parts[1:]))):
        return None
    offsets = {}
    point = 0
    for i, part in enumerate(parts[:-1], 1):
        point += len(part)
        offsets[i] = point
    return offsets


def rtl_caret_kind(text):
    """Classify a single safe terminal cell for a bounded shaped phrase."""
    if _safe_arabic_cell(text):
        return 'word'
    if _decimal_cell(text) or text in ('\u066b', '\u066c'):
        return 'number'
    if text in (' ', '،', '؛', '؟'):
        return 'separator'
    return None


def rtl_space_boundary(parts, kinds, index):
    """Return the ordinary space adjacent to this logical boundary, if safe.

    Only a single blank bounded by words/numbers qualifies. In particular,
    blanks next to punctuation and outer/unknown edges stay blocked.
    """
    for space in (index - 1, index):
        if (0 < space < len(parts) - 1 and parts[space] == ' '
                and kinds[space - 1] in ('word', 'number')
                and kinds[space + 1] in ('word', 'number')):
            return space
    return None


def rtl_cursor_boundaries(cells, span):
    """Logical candidates in the exact painted run; not proof of visual order.

    Plain phrases retain their space boundaries. Complex phrases permit only
    internal word/number boundaries and both edges of an isolated space.
    Direct direction changes and punctuation remain blocked.
    The Qt layout must independently prove the visual position.
    """
    plain = rtl_phrase_boundaries(cells, span)
    if plain is not None:
        return plain
    start, width, text = span
    if width < 2 or not 0 <= start < start + width <= len(cells):
        return None
    if paint_spans(cells).get(start) != span:
        return None
    run = cells[start:start + width]
    parts = [c['char'] for c in run]
    kinds = [rtl_caret_kind(t) for t in parts]
    if (any(c.get('continuation') for c in run) or ''.join(parts) != text
            or None in kinds or kinds[0] != 'word' or kinds[-1] != 'word'):
        return None
    offsets = {}
    point = 0
    for i, (part, kind, next_kind) in enumerate(zip(parts, kinds, kinds[1:]), 1):
        point += len(part)
        if ((kind == next_kind and kind in ('word', 'number'))
                or rtl_space_boundary(parts, kinds, i) is not None):
            offsets[i] = point
    return offsets or None


def ambiguous_rtl_click(cells, column):
    """The visual positions inside a shaped RTL phrase are not logical cells."""
    span = paint_spans(cells).get(column)
    if span is not None:
        return _rtl_letter(cells[span[0]])
    return 0 <= column < len(cells) and _rtl_letter(cells[column])


def safe_readline_text(text, *, allow_rtl=False):
    # No invisible controls or standalone combining marks. RTL letters are
    # accepted only for an explicitly logical mapping, never a visual click.
    # A complete candidate and character point must still match Readline.
    if not text:
        return False
    if text == ' ':
        return True
    if allow_rtl and _safe_arabic_cell(text):
        return True
    if category(text[0])[0] not in ('L', 'N', 'P', 'S'):
        return False
    return (all(category(c)[0] in ('L', 'N', 'P', 'S', 'M') for c in text)
            and all(bidirectional(c) not in ('R', 'AL', 'AN') for c in text))


def _bounded_rtl_extra(cells, column, spans):
    """Only permit numeric cells inside an existing RTL run logically."""
    span = spans.get(column)
    text = cells[column]['char']
    return bool(span and _rtl_letter(cells[span[0]])
                and (_decimal_cell(text) or text in ('\u066b', '\u066c')))


def safe_readline_buffer(line):
    """Recheck wire text without trusting terminal attributes or coordinates."""
    for row in line.split('\n'):
        cells, extras = [], []
        for char in row:
            if category(char).startswith('M') and cells:
                cells[-1]['char'] += char
                continue
            if not safe_readline_text(char, allow_rtl=True):
                if not (_decimal_cell(char) or char in ('\u066b', '\u066c')):
                    return False
                extras.append(len(cells))
            cells.append({'char': char})
        if extras:
            spans = paint_spans(cells)
            if not all(_bounded_rtl_extra(cells, i, spans) for i in extras):
                return False
    return True


def readline_cell_map(cells, *, allow_rtl=False):
    """Return exact text and cell-boundary -> Unicode codepoint offsets.

    Reject unknown widths, orphan continuations and complex RTL. With explicit
    opt-in, Arabic letters may be included in the logical buffer; the caller
    must separately reject visual clicks in shaped RTL runs. No mapping
    exists inside a wide glyph; clicking its second cell is not a boundary.
    """
    pieces, boundaries = [], {0: 0}
    i = offset = 0
    spans = None
    while i < len(cells):
        cell = cells[i]
        text = cell['char']
        if cell.get('continuation'):
            return None
        if not safe_readline_text(text, allow_rtl=allow_rtl):
            if not allow_rtl:
                return None
            if spans is None:
                spans = paint_spans(cells)
            if not _bounded_rtl_extra(cells, i, spans):
                return None
        width = cell_width(text)
        if width not in (1, 2):
            return None
        if width == 2 and (i + 1 >= len(cells) or not cells[i + 1].get('continuation')):
            return None
        pieces.append(text)
        i += width
        offset += len(text)
        boundaries[i] = offset
    return ''.join(pieces), boundaries


def selection_drag_started(origin_x, current_x, cell_pixels, *, row_changed=False):
    """A short horizontal drag can select one cell; a stationary click cannot.

    Use a small threshold relative to the cell, not a whole-cell or desktop
    drag-and-drop threshold (which can exceed the width of a terminal glyph).
    """
    from math import isfinite
    if not all(isfinite(x) for x in (origin_x, current_x, cell_pixels)) or cell_pixels <= 0:
        return False
    return row_changed or abs(current_x - origin_x) >= min(1.0, cell_pixels / 4)
