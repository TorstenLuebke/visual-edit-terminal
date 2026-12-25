"""Conservative mapping of a visible local Bash edit line to Readline points.

The display is only a candidate, never the source of truth: the Bash hook
checks the complete line AND its current point before moving the cursor.
"""
from __future__ import annotations

import re
from pathlib import Path

from shelldeck_prompt import PROMPT_ROLE_RGB
from shelldeck_unicode_cells import (ambiguous_rtl_click, readline_cell_map,
                                     safe_readline_buffer, rtl_cursor_boundaries, paint_spans)

CLICK_KEY = b"\x18\x0b"
_PROMPT = re.compile(r"bash-[0-9]+(?:\.[0-9]+)*[#$] ")


def visible_bash_click(model, row, col, *, rtl_target=None):
    """Return a candidate (buffer, current point, target) or None.

    Hard line breaks and blank lines are part of Readline's buffer. Only
    known VT soft wraps are joined without a newline. The candidate must
    still match the complete real buffer and point in Bash before moving.
    """
    if (model.in_alternate_screen() or not model.bracketed_paste()
            or model.sgr_mouse_tracking_level()):
        return None
    history = getattr(model.screen, 'history', None)
    if history is not None and (history.bottom or history.position != history.size):
        return None
    cursor = model.cursor
    if cursor.get('hidden'):
        return None
    y, x = int(cursor['y']), int(cursor['x'])
    cols, rows = model.cols, model.rows
    if not (0 <= y < rows and 0 <= x <= cols and 0 <= row < rows and 0 <= col < cols):
        return None
    normal = model.screen.normal
    wraps = getattr(normal, '_shelldeck_softwrap_rows', {})

    def wrapped(index):
        return id(normal.buffer[index]) in wraps

    role = PROMPT_ROLE_RGB[1:].lower()

    def prompt_end(cells):
        i = 0
        while i < cols:
            if cells[i]['fg'].lower() != role:
                i += 1
                continue
            j = i + 1
            while j < cols and cells[j]['fg'].lower() == role:
                j += 1
            if _PROMPT.fullmatch(''.join(c['char'] for c in cells[i:j])):
                return j
            i = j
        return None

    # Find the most recent visible ShellDeck PS1, not just the current
    # soft-wrap group. A pasted multiline buffer has real CR/LF boundaries.
    first, start = None, None
    for r in range(y, -1, -1):
        start = prompt_end(model.row_cells(r))
        if start is not None:
            first = r
            break
    if first is None or row < first or (row == first and col < start):
        return None
    if first == 0 and history is not None and history.top and id(history.top[-1]) in wraps:
        return None

    # The cursor may already be in the middle of the buffer. Include all
    # visible nonempty rows below it (including intermediate blank lines).
    # If any unrelated display remains there, Bash rejects the candidate.
    last = y
    for r in range(y + 1, rows):
        if any(c['char'] != ' ' for c in model.row_cells(r)):
            last = r
    while last + 1 < rows and wrapped(last):
        last += 1
    if row > last or wrapped(last):
        return None

    chunks, origin, target, offset = [], None, None, 0
    for r in range(first, last + 1):
        left = start if r == first else 0
        cells = model.row_cells(r)[left:]
        mapped = readline_cell_map(cells, allow_rtl=True)
        if mapped is None:
            return None
        raw, boundaries = mapped
        soft = r < last and wrapped(r)
        if soft:
            length = len(cells)
        else:
            length = len(cells)
            while length and cells[length - 1]['char'] == ' ' and not cells[length - 1].get('continuation'):
                length -= 1
            if r == y:
                length = max(length, x - left)
            if r < last and length == len(cells):
                return None
        if length not in boundaries:
            return None
        if r == y:
            if x - left not in boundaries or not 0 <= x - left <= length:
                return None
            origin = offset + boundaries[x - left]
        if r == row:
            if rtl_target is not None:
                # The grid supplies a visual hit from the same shaped layout.
                # Revalidate the exact span against the current row and the
                # reconstructed input, not a stale or prompt-crossing span.
                span, index = rtl_target
                absolute, width, text = span
                relative = absolute - left
                local_span = (relative, width, text)
                if (relative < 0 or relative + width > length
                        or not relative <= col - left < relative + width
                        or paint_spans(cells).get(col - left) != local_span):
                    return None
                word = rtl_cursor_boundaries(cells, local_span)
                if word is None or index not in word.values():
                    return None
                target = offset + boundaries[relative] + index
            else:
                if (col - left not in boundaries or not 0 <= col - left <= length
                        or ambiguous_rtl_click(cells, col - left)):
                    return None
                target = offset + boundaries[col - left]
        chunks.append(raw[:boundaries[length]])
        offset += boundaries[length]
        if r < last and not soft:
            chunks.append('\n')
            offset += 1
    if origin is None or target is None or offset > 65536:
        return None
    return ''.join(chunks), origin, target


def encode_click_request(line, origin, target):
    """Include character count to reject a nonmatching Bash locale.

    NUL terminates the exact multiline buffer, including final newlines.
    """
    if (not isinstance(line, str)
            or not 0 <= origin <= len(line) <= 65536
            or not 0 <= target <= len(line)
            or not safe_readline_buffer(line)):
        raise ValueError('Invalid Readline cursor request')
    return f'{origin}\n{target}\n{len(line)}\n{line}\0'.encode('utf-8')


def _has_children(pid):
    """Use procfs children when available; some Linux kernels omit it."""
    try:
        return bool(Path(f'/proc/{pid}/task/{pid}/children').read_text().strip())
    except FileNotFoundError:
        for entry in Path('/proc').iterdir():
            if not entry.name.isdecimal():
                continue
            try:
                # comm can contain spaces and parentheses; PPID follows state.
                fields = (entry / 'stat').read_text().rsplit(')', 1)[1].split()
                if int(fields[1]) == pid:
                    return True
            except (FileNotFoundError, ProcessLookupError):
                continue  # process exited while enumerating
        return False


def _mac_has_children(pid):
    """macOS has no procfs; query the kernel process list via system ps."""
    import subprocess
    result = subprocess.run(['/bin/ps', '-axo', 'ppid='], capture_output=True,
                            text=True, timeout=0.5, check=True)
    return any(int(value) == pid for value in result.stdout.split())


def posix_readline_idle(pid, fd):
    """Only a local idle Bash may receive the private Readline key sequence."""
    import os
    import subprocess
    import sys
    if sys.platform not in ('linux', 'darwin') or pid <= 0 or fd < 0:
        return False
    import termios
    try:
        if os.tcgetpgrp(fd) != os.getpgid(pid):
            return False
        flags = termios.tcgetattr(fd)[3]
        if flags & (termios.ICANON | termios.ECHO):
            return False
        has_children = _mac_has_children if sys.platform == 'darwin' else _has_children
        return not has_children(pid)
    except (OSError, ValueError, IndexError, termios.error, subprocess.SubprocessError):
        return False


# Compatibility for existing imports/tests.
linux_readline_idle = posix_readline_idle
