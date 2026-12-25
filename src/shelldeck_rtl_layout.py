"""Conservative visual ranges for one shaped RTL run, never shell input.

Qt uses UTF-16 cursor offsets; terminal cells and Python strings do not.
Only accept a layout whose grapheme intervals tile the visible advance without
ambiguities. If that is not possible, keep whole-phrase selection.
"""
from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class GlyphRange:
    start: int
    end: int
    left: float
    right: float


def utf16_offsets(text):
    offsets = [0]
    for char in text:
        offsets.append(offsets[-1] + (2 if ord(char) > 0xffff else 1))
    return offsets


def validated_ranges(text, ranges, advance):
    """Validate complete logical coverage and disjoint visual intervals."""
    if not text or not isfinite(advance) or advance <= 0 or not ranges:
        return None
    logical = sorted(ranges, key=lambda item: item.start)
    pos = 0
    for item in logical:
        if (item.start != pos or not item.start < item.end <= len(text)
                or not isfinite(item.left) or not isfinite(item.right)
                or item.right - item.left <= 1e-6):
            return None
        pos = item.end
    if pos != len(text):
        return None
    visual = sorted(logical, key=lambda item: item.left)
    # Qt fixed-point font metrics can differ at shared boundaries by 1/64 px.
    tolerance = 0.02
    edge = 0.0
    for item in visual:
        if abs(item.left - edge) > tolerance:
            return None
        edge = item.right
    if abs(edge - advance) > tolerance:
        return None
    return tuple(logical)


def visual_selection(ranges, first, last, advance):
    """Return a contiguous logical slice for a contiguous visual drag.

    Mixed-direction text can produce a discontinuous logical selection. Never
    silently copy unrelated letters: the caller falls back to the whole run.
    """
    if (not ranges or not all(isfinite(x) for x in (first, last, advance))
            or first == last or min(first, last) < 0 or max(first, last) > advance):
        return None
    left, right = sorted((first, last))
    chosen = [g for g in ranges if g.left < right and g.right > left]
    if not chosen:
        return None
    start, end = chosen[0].start, chosen[-1].end
    if sum(g.end - g.start for g in chosen) != end - start:
        return None
    return start, end


def logical_selection_rect(ranges, start, end):
    """Return a single visual interval only if the logical slice is contiguous."""
    if not ranges or start >= end:
        return None
    chosen = [g for g in ranges if g.start >= start and g.end <= end]
    if not chosen or chosen[0].start != start or chosen[-1].end != end:
        return None
    left, right = min(g.left for g in chosen), max(g.right for g in chosen)
    if any(g.start < start or g.end > end for g in ranges
           if g.left < right - 0.02 and g.right > left + 0.02):
        return None
    return left, right


def _strict_rtl_edges(text, ranges, advance):
    """Prove all glyph intervals of a plain RTL word/phrase are reversed.

    A single ordinary space between Arabic words is permitted. The entire
    layout must still tile the advance in strictly reversed logical order.
    Numbers, punctuation, controls and mixed directions are not accepted.
    """
    from unicodedata import bidirectional, category
    if (not text or text.startswith(' ') or text.endswith(' ') or '  ' in text
            or any(not word or not category(word[0]).startswith('L')
                   or not all((category(c).startswith('L') and bidirectional(c) == 'AL')
                              or (category(c).startswith('M') and bidirectional(c) == 'NSM')
                              for c in word) for word in text.split(' '))):
        return {}
    logical = validated_ranges(text, ranges, advance)
    if not logical or len(logical) < 2:
        return {}
    # A blank is a separate interval, never part of a letter cluster.
    if any(' ' in text[g.start:g.end] and text[g.start:g.end] != ' ' for g in logical):
        return {}
    result = {}
    for a, b in zip(logical, logical[1:]):
        if abs(a.left - b.right) > 0.02 or a.left <= b.left:
            return {}
        result[a.end] = (a.left + b.right) / 2
    return result


def internal_rtl_carets(text, ranges, advance):
    """Expose proven internal boundaries, including both sides of single spaces."""
    return _strict_rtl_edges(text, ranges, advance)


def nearest_internal_rtl_caret(text, ranges, advance, pixel):
    """Choose the closest proven internal edge, including space edges.

    At a proven single space midpoint, prefer its visual right edge.
    Reject other ties, outer edges and padding.
    """
    if not isfinite(pixel) or not isfinite(advance) or not 0 < pixel < advance:
        return None
    edges = _strict_rtl_edges(text, ranges, advance)
    if not edges:
        return None
    candidates = sorted((abs(pixel - x), index) for index, x in
                        {**edges, 0: advance, len(text): 0.0}.items())
    distance, index = candidates[0]
    if index not in edges:
        return None
    if candidates[1][0] - distance <= 0.02:
        other = candidates[1][1]
        # A normal space has two known insertion points, not an ambiguous
        # shaping boundary. Define an explicit visual-right tie policy only
        # for that gap. All other ties (including outer edges) stay blocked.
        first, last = sorted((index, other))
        if (other in edges and last == first + 1 and text[first:last] == ' '
                and edges[last] < edges[first]
                and edges[last] <= pixel <= edges[first]):
            return first
        return None
    return index


def _complex_order(text, parts):
    """The existing bounded terminal phrase grammar and expected visual order."""
    from shelldeck_unicode_cells import rtl_caret_kind, rtl_cursor_boundaries
    if ''.join(parts) != text or not parts:
        return None
    kinds = [rtl_caret_kind(part) for part in parts]
    if None in kinds or not any(k == 'number' or (k == 'separator' and p != ' ')
                                for k, p in zip(kinds, parts)):
        return None
    cells = [{'char': part} for part in parts]
    candidates = rtl_cursor_boundaries(cells, (0, len(cells), text))
    if not candidates:
        return None
    groups = []
    for i, kind in enumerate(kinds):
        if kind == 'number' and i and kinds[i-1] == 'number':
            groups[-1].append(i)
        else:
            groups.append([i])
    return kinds, candidates, [i for group in reversed(groups) for i in group]


def complex_rtl_carets(text, ranges, advance):
    """Prove mixed RTL runs with bounded numbers/native punctuation.

    Accept only the renderer's existing phrase grammar, one terminal cell per
    grapheme interval and the actual visual order: RTL runs reversed, numeric
    subruns forward. An isolated space has explicit RTL affinity at both
    edges, even next to a numeric run. Direct transitions stay blocked.
    """
    logical = validated_ranges(text, ranges, advance)
    if not logical:
        return {}
    from shelldeck_unicode_cells import rtl_space_boundary
    parts = [text[g.start:g.end] for g in logical]
    proof = _complex_order(text, parts)
    if not proof:
        return {}
    kinds, candidates, expected = proof
    actual = sorted(range(len(logical)), key=lambda i: logical[i].left)
    if actual != expected:
        return {}
    result = {}
    for i, index in candidates.items():
        space = rtl_space_boundary(parts, kinds, i)
        if space is not None:
            # The blank belongs to the RTL base direction, not to the
            # adjacent LTR numeric run. Anchor before/after to its own
            # right/left edge, not the far end of the numeric token.
            blank = logical[space]
            result[index] = blank.right if i == space else blank.left
            continue
        a, b = logical[i-1], logical[i]
        left, right = (a.right, b.left) if kinds[i-1] == 'number' else (a.left, b.right)
        if abs(left - right) > 0.02:
            return {}
        result[index] = (left + right) / 2
    # No two logical insertion points may share a visual edge.
    positions = sorted(result.values())
    if any(b - a <= 0.02 for a, b in zip(positions, positions[1:])):
        return {}
    return result


def recover_complex_ranges(text, starts, advance, reported_edges, hit_character):
    """Recover a mixed-run geometry if Qt's logical edge pairs are ambiguous.

    CursorOnCharacter supplies the actual visual character, independently of
    cursorToX's direction-dependent edge choice. Locate each visual transition
    and require a matching reported Qt edge for every permitted non-space caret.
    Verified blank intervals use explicit RTL affinity instead. The
    unchanged grammar/order/tiling proof is applied again to the result.
    This is a bounded, on-demand fallback, not a per-cell rendering loop.
    """
    if (not isfinite(advance) or advance <= 0 or len(starts) < 3
            or len(starts) > 257 or starts[0] != 0 or starts[-1] != len(text)
            or any(a >= b for a, b in zip(starts, starts[1:]))):
        return None
    parts = [text[a:b] for a, b in zip(starts, starts[1:])]
    proof = _complex_order(text, parts)
    if not proof:
        return None
    kinds, candidates, order = proof
    from shelldeck_unicode_cells import rtl_space_boundary
    # Qt uses fixed-point font metrics. Probe inside the visible advance,
    # never exactly at an outer edge (which can return the end of the line).
    epsilon = 0.04
    if advance <= 2 * epsilon:
        return None
    ranks = {starts[i]: rank for rank, i in enumerate(order)}

    def rank_at(x):
        return ranks.get(hit_character(x))

    left, right = epsilon, advance - epsilon
    if rank_at(left) != 0 or rank_at(right) != len(order) - 1:
        return None
    known_edges = sorted({x for x in reported_edges if isfinite(x) and 0 < x < advance})
    allowed = set(candidates.values())
    boundaries = [0.0]
    for rank in range(1, len(order)):
        # Find the transition independently using Qt's visual hit testing.
        lo, hi = left, right
        for _ in range(48):
            if hi - lo <= 0.002:
                break
            mid = (lo + hi) / 2
            value = rank_at(mid)
            if value is None:
                return None
            if value < rank:
                lo = mid
            else:
                hi = mid
        if hi - lo > 0.002 or rank_at(lo) != rank - 1 or rank_at(hi) != rank:
            return None
        edge = (lo + hi) / 2
        a, b = order[rank-1], order[rank]
        # A usable same-direction boundary must also be reported by cursorToX.
        # Blocked direction changes may be located by hit testing alone.
        permitted = (abs(a-b) == 1 and starts[max(a,b)] in allowed
                     and rtl_space_boundary(parts, kinds, max(a,b)) is None)
        # Space affinity is defined by the proven visual blank interval;
        # cursorToX may instead report the remote numeric-run boundary.
        # Both adjacent character hits and all interval probes must agree.
        matches = [x for x in known_edges if abs(x-edge) <= epsilon
                   and epsilon < x < advance-epsilon
                   and rank_at(x-epsilon) == rank-1 and rank_at(x+epsilon) == rank]
        if matches:
            if max(matches)-min(matches) > 0.02:
                return None
            edge = min(matches, key=lambda x: abs(x-edge))
        elif permitted:
            return None
        if edge <= boundaries[-1] + 2 * epsilon:
            return None
        boundaries.append(edge)
        left = hi
    boundaries.append(advance)
    if boundaries[-1] <= boundaries[-2] + 2 * epsilon:
        return None
    ranges = []
    for rank, index in enumerate(order):
        lo, hi = boundaries[rank:rank+2]
        if any(rank_at(lo+(hi-lo)*f) != rank for f in (0.25, 0.5, 0.75)):
            return None
        ranges.append(GlyphRange(starts[index], starts[index+1], lo, hi))
    result = validated_ranges(text, ranges, advance)
    return result if complex_rtl_carets(text, result, advance) else None


def nearest_complex_rtl_caret(text, ranges, advance, pixel):
    """Do not snap across a blocked edge, even if a legal edge is nearby."""
    if not isfinite(pixel) or not isfinite(advance) or not 0 < pixel < advance:
        return None
    carets = complex_rtl_carets(text, ranges, advance)
    if not carets:
        return None
    visual = sorted(ranges, key=lambda g: g.left)
    edges = [0.0] + [(a.right + b.left) / 2 for a, b in zip(visual, visual[1:])] + [advance]
    distances = sorted((abs(pixel - edge), edge) for edge in edges)
    if distances[1][0] - distances[0][0] <= 0.02:
        # A tie in an isolated blank uses the same visual-right rule as
        # simple RTL phrases. No tie at a digit, letter or punctuation.
        for blank in visual:
            if (text[blank.start:blank.end] == ' '
                    and blank.left <= pixel <= blank.right
                    and blank.start in carets and blank.end in carets
                    and abs(carets[blank.start] - blank.right) <= 0.02
                    and abs(carets[blank.end] - blank.left) <= 0.02
                    and all(abs(a-b) <= 0.02 for a, b in zip(
                        sorted(edge for _, edge in distances[:2]),
                        (blank.left, blank.right)))):
                return blank.start
        return None
    matches = [index for index, edge in carets.items() if abs(edge - distances[0][1]) <= 0.02]
    return matches[0] if len(matches) == 1 else None


class ShapedRun:
    """Use exactly the same Qt layout for rendering and hit-testing."""
    def __init__(self, text, font, available, device=None):
        from PySide6.QtCore import Qt, QPointF
        from PySide6.QtGui import QTextLayout, QTextOption, QTextLine
        self.text = text
        self.layout = QTextLayout(text, font, device) if device is not None else QTextLayout(text, font)
        self.layout.setCacheEnabled(True)
        self.ranges = None
        self._caret_ranges = None
        self._caret_fallback_checked = False
        self._cursor_starts = ()
        self._reported_edges = ()
        self.advance = 0.0
        self.scale = 1.0
        option = QTextOption()
        option.setWrapMode(QTextOption.WrapMode.NoWrap)
        option.setTextDirection(Qt.LayoutDirection.RightToLeft)
        option.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignAbsolute)
        self.layout.setTextOption(option)
        self.layout.beginLayout()
        try:
            self.line = self.layout.createLine()
            if not self.line.isValid():
                return
            self.line.setLineWidth(1e6)
            self.line.setLineWidth(self.line.naturalTextWidth())
            self.line.setPosition(QPointF(0, 0))
        finally:
            self.layout.endLayout()
        self.advance = self.line.horizontalAdvance()
        if not isfinite(self.advance) or self.advance <= 0 or not isfinite(available) or available <= 0:
            return
        self.scale = min(1.0, available / self.advance)
        offsets = utf16_offsets(text)
        starts = [i for i, offset in enumerate(offsets)
                  if self.layout.isValidCursorPosition(offset)]
        if not starts or starts[0] != 0:
            return
        if starts[-1] != len(text):
            starts.append(len(text))
        def edge(index, kind):
            result = self.line.cursorToX(offsets[index], kind)
            if isinstance(result, tuple):
                return result[0] if result[1] == offsets[index] else float("nan")
            return result
        ranges = []
        reported_edges = []
        for start, end in zip(starts, starts[1:]):
            a = edge(start, QTextLine.Edge.Leading)
            b = edge(start, QTextLine.Edge.Trailing)
            reported_edges.extend((a, b))
            ranges.append(GlyphRange(start, end, min(a, b), max(a, b)))
        self.ranges = validated_ranges(text, ranges, self.advance)
        self._cursor_starts = tuple(starts)
        self._reported_edges = tuple(reported_edges)

    def _complex_caret_ranges(self):
        if not self._caret_fallback_checked:
            self._caret_fallback_checked = True
            if complex_rtl_carets(self.text, self.ranges, self.advance):
                self._caret_ranges = self.ranges
            elif self._cursor_starts:
                from PySide6.QtGui import QTextLine
                offsets = utf16_offsets(self.text)
                indices = {offsets[i]: i for i in self._cursor_starts[:-1]}

                def hit(x):
                    offset = self.line.xToCursor(x, QTextLine.CursorPosition.CursorOnCharacter)
                    return indices.get(offset)

                self._caret_ranges = recover_complex_ranges(
                    self.text, self._cursor_starts, self.advance, self._reported_edges, hit)
        return self._caret_ranges

    def select(self, first, last):
        if self.scale <= 0:
            return None
        return visual_selection(self.ranges, first / self.scale, last / self.scale, self.advance)

    def selection_rect(self, start, end):
        result = logical_selection_rect(self.ranges, start, end)
        return tuple(x * self.scale for x in result) if result else None

    def internal_caret_at(self, pixel):
        if self.scale <= 0:
            return None
        pixel /= self.scale
        if internal_rtl_carets(self.text, self.ranges, self.advance):
            return nearest_internal_rtl_caret(self.text, self.ranges, self.advance, pixel)
        return nearest_complex_rtl_caret(self.text, self._complex_caret_ranges(), self.advance, pixel)

    def internal_caret_x(self, index):
        edges = (internal_rtl_carets(self.text, self.ranges, self.advance)
                 or complex_rtl_carets(self.text, self._complex_caret_ranges(), self.advance))
        pos = edges.get(index)
        return pos * self.scale if pos is not None else None

    def draw(self, painter):
        from PySide6.QtCore import QPointF
        self.layout.draw(painter, QPointF(0, -self.line.ascent()))
