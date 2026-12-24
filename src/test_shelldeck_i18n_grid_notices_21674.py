"""Localization of painted VT fallback and startup-recording failures."""
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_i18n import LANGUAGES, translate
from shelldeck_i18n_grid_notices import GRID_NOTICE_KEYS, GRID_NOTICE_ROWS
from test_shelldeck_i18n_diagnostics_21644 import _grid_method
from test_shelldeck_i18n_audit_21666 import _scanner, ROOT
import shelldeck_vt_startup_capture_274 as startup


@pytest.mark.parametrize('code', LANGUAGES)
def test_grid_fallback_and_startup_failure(code, monkeypatch, capsys):
    row = GRID_NOTICE_ROWS[code]
    for key, text in zip(GRID_NOTICE_KEYS, row[:-1], strict=True):
        assert translate(key, code) == text
    assert row[-1] in translate('help.language_body', code)
    assert 'pyte' in row[0]
    painter, event = Mock(), Mock()
    grid = SimpleNamespace(_model=None, default_bg='bg', default_fg='fg',
                           _font='font', rect=Mock(return_value='rect'),
                           _diagnostic_language=lambda: code,
                           _startup_capture_eligible=True, _vt_raw_trace=Mock(),
                           _vt_trace_start_snapshot=None)
    qt = SimpleNamespace(AlignmentFlag=SimpleNamespace(AlignCenter='center'))
    _grid_method('_paint_terminal', QPainter=Mock, Qt=qt)(grid, painter, event)
    painter.fillRect.assert_called_once_with(event.rect(), 'bg')
    painter.drawText.assert_called_once_with('rect', 'center', row[0])
    painter.setFont.assert_called_once_with('font')
    native = 'raw {error} /tmp/日本語 فارسی'
    claim = Mock(side_effect=ValueError(native))
    monkeypatch.setattr(startup, 'claim_startup_trace_directory', claim)
    _grid_method('_start_explicit_startup_trace')(grid)
    claim.assert_called_once_with(eligible=True)
    assert capsys.readouterr().err == row[1].format(error=native) + '\n'
    assert grid._vt_trace_start_snapshot is None
    assert not grid._vt_raw_trace.mock_calls


def test_audit_finds_painted_text_and_stderr_without_counting_stdout():
    rows = _scanner().scan_source('''
painter.drawText(rect, flags, "Fallback")
painter.drawText(point, "Point")
painter.drawText(x, y, w, h, flags, "Box")
painter.drawText(x, y, glyph)
print(translate('notice', language).format(error=exc), file=sys.stderr)
print('raw stdout')
''', 'src/sample.py')
    assert [row['kind'] for row in rows] == ['literal'] * 3 + ['expression'] * 2
    assert rows[-1]['translation_keys'] == ['notice']
    assert rows[-2]['expression'] == 'glyph'
    assert all('raw stdout' not in row['expression'] for row in rows)
    report = _scanner().scan_tree(ROOT)
    grid_rows = [row for row in report['candidates'] if row['file'] == 'src/shelldeck_terminal_grid.py']
    for key, call in [('diag.pyte_fallback', 'drawText'), ('diag.startup_disabled', 'print')]:
        assert any(row['call'] == call and key in row['translation_keys'] for row in grid_rows)
