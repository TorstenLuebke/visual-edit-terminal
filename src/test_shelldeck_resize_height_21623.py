"""Height resize of the live VT screen; fake backend deliberately clips rows."""
from collections import defaultdict, deque
from types import SimpleNamespace

from shelldeck_vt_screen import VtScreen


def _model(lines, rows=12, cursor=None):
    normal = SimpleNamespace(
        buffer=defaultdict(dict), margins=None, dirty=set(),
        cursor=SimpleNamespace(x=0, y=0),
        history=SimpleNamespace(top=deque(maxlen=100), bottom=deque()),
        _shelldeck_softwrap_rows={},
    )
    for i, line in enumerate(lines):
        normal.buffer[i] = {j: SimpleNamespace(data=c) for j, c in enumerate(line)}
    normal.cursor.y, normal.cursor.x = cursor or (len(lines)-1, len(lines[-1]))
    screen = SimpleNamespace(normal=normal, alternate_active=False, dirty=set())
    def destructive_resize(r, c):
        # Simulate a backend that clips top rows and changes cursor position.
        if r < model._previous_rows:
            shift = model._previous_rows - r
            keep = [normal.buffer[y] for y in range(shift, model._previous_rows)]
            normal.buffer.clear()
            normal.buffer.update(enumerate(keep))
            normal.cursor.y = max(0, normal.cursor.y-shift)
        model._previous_rows = r
    screen.resize = destructive_resize
    model = VtScreen.__new__(VtScreen)
    model.screen, model._rows, model._cols = screen, rows, 100
    model._previous_rows = rows
    return model, normal


def _content(model):
    return [s for s in model.transcript_lines() if s]


def test_shrinking_unused_space_does_not_move_prompt():
    lines = ['command', 'output', 'bash$ ']
    model, screen = _model(lines)
    model.resize(4, 100)
    assert _content(model) == [s.rstrip() for s in lines]
    assert (screen.cursor.y, screen.cursor.x) == (2, 6)
    assert not screen.history.top


def test_repeated_shrink_and_grow_preserves_rows_and_wrap_metadata():
    lines = ['line %d' % i for i in range(8)] + ['bash$ ']
    model, screen = _model(lines)
    original_row = screen.buffer[4]
    screen._shelldeck_softwrap_rows[id(original_row)] = original_row
    for _ in range(20):
        model.resize(2, 100)
        assert _content(model) == [s.rstrip() for s in lines]
        assert (screen.cursor.y, screen.cursor.x) == (1, 6)
        model.resize(12, 100)
        assert _content(model) == [s.rstrip() for s in lines]
        assert screen.buffer[4] is original_row
        assert id(original_row) in screen._shelldeck_softwrap_rows
        assert (screen.cursor.y, screen.cursor.x) == (8, 6)


def test_identical_output_is_not_deduplicated():
    model, _ = _model(['same', 'same', 'bash$ '])
    model.resize(1, 100)
    assert _content(model) == ['same', 'same', 'bash$']
    model.resize(12, 100)
    assert _content(model) == ['same', 'same', 'bash$']


def test_paged_history_returns_to_live_before_resize():
    model, screen = _model(['older', 'bash$ '])
    screen.history.bottom.extend([{}, {}])
    calls = []
    def next_page():
        calls.append(True)
        screen.history.bottom.popleft()
    screen.next_page = next_page
    model.resize(4, 100)
    assert len(calls) == 2
    assert not screen.history.bottom


def test_hidden_normal_screen_preserves_output_on_height_change():
    model, screen = _model(['first', 'second', 'bash$ '])
    model.screen.alternate_active = True
    model.resize(1, 100)
    model.resize(12, 100)
    assert _content(model) == ['first', 'second', 'bash$']
    assert screen.cursor.y == 2
