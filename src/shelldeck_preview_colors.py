"""Bounded, escaped color preview; no image capture or terminal mutation."""
from html import escape
from itertools import groupby
import re


def color_html(rows, foreground, background):
    def safe(value, fallback):
        return value if re.fullmatch(r'#[0-9a-fA-F]{6}', value or '') else fallback
    foreground = safe(foreground, '#d0d0d0')
    background = safe(background, '#1e1e1e')
    rendered = []
    for row in rows:
        spans = []
        for (fg, bg), cells in groupby(row, key=lambda cell: cell[1:]):
            value = ''.join(cell[0] for cell in cells)
            spans.append(f'<span style="color:{safe(fg, foreground)};background-color:{safe(bg, background)}">{escape(value)}</span>')
        rendered.append(''.join(spans))
    return (f'<pre style="margin:0;color:{foreground};background-color:{background}">'
            + '\n'.join(rendered) + '</pre>')


def grid_color_rows(model, resolve, default_fg, default_bg):
    """Last 24 nonblank viewport rows, at most 100 terminal cells each."""
    rows = []
    for y in range(model.rows - 1, -1, -1):
        cells = model.row_cells(y)[:100]
        if not rows and not any(c['char'].strip() or c['reverse'] or c['bg'] != 'default' for c in cells):
            continue
        row = []
        for cell in cells:
            if cell['continuation']:
                continue
            fg = resolve(cell['fg'], default_fg).name()
            bg = resolve(cell['bg'], default_bg).name()
            if cell['reverse']:
                fg, bg = bg, fg
            row.append((cell['char'], fg, bg))
        while row and row[-1][0] == ' ' and row[-1][2] == default_bg.name():
            row.pop()
        rows.append(row)
        if len(rows) == 24:
            break
    return list(reversed(rows))
