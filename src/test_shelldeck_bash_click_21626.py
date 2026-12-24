from types import SimpleNamespace

from shelldeck_bash_click import visible_bash_click


class Model:
    def __init__(self, line, *, cols=20, point=None):
        prompt = 'bash-5.3$ '
        full = prompt + line
        self.cols, self.rows = cols, 6
        self.lines = [full[i:i + cols] for i in range(0, len(full), cols)]
        self.lines += [''] * (self.rows - len(self.lines))
        self.lines = [row.ljust(cols) for row in self.lines]
        cells = [object() for _ in self.lines]
        wraps = {id(cells[i]): cells[i] for i in range((len(full)-1)//cols)}
        self.screen = SimpleNamespace(normal=SimpleNamespace(buffer=cells, _shelldeck_softwrap_rows=wraps),
                                      history=None)
        y, x = divmod(len(prompt) + (len(line) if point is None else point), cols)
        self.cursor = {'y': y, 'x': x, 'hidden': False}
        self.alt = False
        self.mouse = 0

    def row_cells(self, y):
        return [{'char': c, 'fg': '010203' if y == 0 and i < 10 else 'default'}
                for i, c in enumerate(self.lines[y])]

    def in_alternate_screen(self):
        return self.alt

    def bracketed_paste(self):
        return True

    def sgr_mouse_tracking_level(self):
        return self.mouse


def test_wrapped_command_click_both_directions():
    line = 'cd /home/user/Programme/GitDesk && echo ok'
    model = Model(line)
    assert visible_bash_click(model, 0, 13) == (line, len(line), 3)
    model = Model(line, point=3)
    assert visible_bash_click(model, 1, 5) == (line, 3, 15)


def test_reject_prompt_and_old_output():
    model = Model('echo abc')
    assert visible_bash_click(model, 0, 4) is None
    assert visible_bash_click(model, 2, 4) is None
    assert visible_bash_click(model, 0, 19) is None


def test_reject_other_app_and_history():
    model = Model('echo abc')
    model.alt = True
    assert visible_bash_click(model, 0, 12) is None
    model.alt = False
    model.mouse = 1000
    assert visible_bash_click(model, 0, 12) is None
    model.mouse = 0
    model.screen.history = SimpleNamespace(bottom=['x'], position=4, size=5)
    assert visible_bash_click(model, 0, 12) is None


def test_unicode_latin_and_reject_unknown_wrap():
    model = Model('echo äbc')
    assert visible_bash_click(model, 0, 12) == ('echo äbc', 8, 2)
    model = Model('cd /home/user/Programme/GitDesk')
    model.screen.normal._shelldeck_softwrap_rows.clear()
    assert visible_bash_click(model, 0, 12) is None


class MultilineModel(Model):
    """Physical rows, with optional soft wraps, as produced by a pasted command."""
    def __init__(self, physical, *, cursor, soft=(), cols=80):
        super().__init__('')
        self.cols, self.rows = cols, len(physical) + 3
        self.lines = [line.ljust(cols) for line in physical] + [' ' * cols] * 3
        cells = [object() for _ in self.lines]
        self.screen.normal.buffer = cells
        self.screen.normal._shelldeck_softwrap_rows = {id(cells[i]): cells[i] for i in soft}
        self.cursor = {'y': cursor[0], 'x': cursor[1], 'hidden': False}


def test_real_line_breaks_indentation_blank_lines_and_reverse_click():
    command = "(\n    cd /tmp || exit 1\n\n    printf '%s\\n' ABCDEF\n)"
    physical = ['bash-5.3$ ' + command.split('\n')[0]] + command.split('\n')[1:]
    target = command.index('/tmp')
    model = MultilineModel(physical, cursor=(4, 1))
    assert visible_bash_click(model, 1, 7) == (command, len(command), target)
    model.cursor.update(y=1, x=7)
    assert visible_bash_click(model, 4, 1) == (command, target, len(command))
    assert visible_bash_click(model, 2, 0) == (command, target, command.index('\n\n') + 1)
    assert visible_bash_click(model, 2, 5) is None
    assert visible_bash_click(model, 0, 3) is None
    assert visible_bash_click(model, 7, 0) is None


def test_mixed_soft_and_hard_line_breaks():
    first = 'echo 1234567890123456789'
    second = '  echo done'
    model = MultilineModel(['bash-5.3$ ' + first[:10], first[10:], '', second],
                           cursor=(3, len(second)), soft=(0,), cols=20)
    expected = first + '\n\n' + second
    assert visible_bash_click(model, 1, 3) == (expected, len(expected), 13)


def test_request_preserves_every_hard_break_including_terminal_newline():
    from shelldeck_bash_click import encode_click_request
    assert encode_click_request('a\n\n b\n', 6, 2) == b'6\n2\n6\na\n\n b\n\0'


def test_macos_idle_check_uses_process_list_and_fails_closed(monkeypatch):
    import os
    import sys
    from types import SimpleNamespace
    import subprocess
    from shelldeck_bash_click import posix_readline_idle
    monkeypatch.setattr(sys, 'platform', 'darwin')
    monkeypatch.setattr(os, 'tcgetpgrp', lambda fd: 123, raising=False)
    monkeypatch.setattr(os, 'getpgid', lambda pid: 123, raising=False)
    monkeypatch.setitem(sys.modules, 'termios', SimpleNamespace(
        ICANON=2, ECHO=8, error=OSError, tcgetattr=lambda fd: [0, 0, 0, 0]))
    monkeypatch.setattr(subprocess, 'run', lambda *args, **kwargs: SimpleNamespace(stdout='1\n10\n'))
    assert posix_readline_idle(123, 4)
    monkeypatch.setattr(subprocess, 'run', lambda *args, **kwargs: SimpleNamespace(stdout='1\n123\n'))
    assert not posix_readline_idle(123, 4)
    monkeypatch.setattr(os, 'tcgetpgrp', lambda fd: 456)
    assert not posix_readline_idle(123, 4)


def test_click_at_current_point_is_a_valid_candidate_not_unknown():
    model = Model('echo äbc', point=6)
    assert visible_bash_click(model, 0, 16) == ('echo äbc', 6, 6)
    assert visible_bash_click(model, 0, 9) is None
