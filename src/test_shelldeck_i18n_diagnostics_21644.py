"""Consent, export and diagnostic overlay invariants for the localized UI."""
import ast
import re
import shutil
import sys
from pathlib import Path
from string import Formatter
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate
from shelldeck_i18n_diagnostics import (DIAGNOSTIC_KEYS, DIAGNOSTIC_ROWS,
                                        OUTPUT_UNDO_KEYS, OUTPUT_UNDO_ROWS)
from shelldeck_vt_trace import VtRawTrace
from test_shelldeck_i18n_21628 import _method
from test_shelldeck_i18n_ai_21642 import _tab_method


def _grid_method(name, **env):
    p = Path(__file__).with_name('shelldeck_terminal_grid.py')
    cls = next(n for n in ast.parse(p.read_text()).body
               if isinstance(n, ast.ClassDef) and n.name == 'TerminalGridView')
    method = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == name)
    ns = dict(translate=translate, **env)
    exec(compile(ast.Module(body=[method], type_ignores=[]), str(p), 'exec'), ns)
    return ns[name]


def _fields(s):
    return sorted(f for _, f, _, _ in Formatter().parse(s) if f is not None)


@pytest.mark.parametrize('code', LANGUAGES)
def test_diagnostic_catalog_and_overlay(code):
    for keys, rows in ((DIAGNOSTIC_KEYS, DIAGNOSTIC_ROWS), (OUTPUT_UNDO_KEYS, OUTPUT_UNDO_ROWS)):
        assert set(rows) == set(LANGUAGES)
        assert len(keys) == len(set(keys)) == len(rows[code])
        for k, de, text in zip(keys, rows['de'], rows[code], strict=True):
            assert text.strip() and _fields(text) == _fields(de)
            if k.startswith('help.'):
                assert text in CATALOGS[code]['help.language_body']
            else:
                assert translate(k, code) == text
    assert '4 MiB' in translate('diag.raw_consent', code)
    assert '4 MiB' in translate('diag.restart_consent', code)
    assert 'htop' in translate('diag.raw_consent', code)
    trace = VtRawTrace(limit=16)
    trace.start()
    trace.append(b'raw output')
    grid = SimpleNamespace(_diagnostic_language=lambda: code, _vt_raw_trace=trace,
                           _vt_trace_start_snapshot='model', _trace_label=Mock(),
                           _trace_button=Mock(), _position_trace_badge=Mock(),
                           _model=Mock(), update=Mock())
    refresh = _grid_method('refresh_diagnostic_language')
    refresh(grid)
    grid._trace_label.setText.assert_called_with('● REC')
    grid._trace_button.setText.assert_called_with(translate('diag.stop', code))
    grid._trace_button.setToolTip.assert_called_with(translate('diag.badge_tip', code))
    assert trace.active and trace.stop() == b'raw output'
    refresh(grid)
    grid._trace_label.setText.assert_called_with(translate('diag.ended', code))
    grid._trace_button.setText.assert_called_with(translate('qc.save', code))
    assert not trace.active and grid._vt_trace_start_snapshot == 'model'
    grid.update.assert_not_called()
    grid._model = None
    refresh(grid)
    grid.update.assert_called_once_with()
    assert not trace.active and grid._vt_trace_start_snapshot == 'model'


@pytest.mark.parametrize('code', ('de', 'es', 'ar', 'ja'))
def test_refusing_recording_snapshot_or_restart_has_no_side_effects(code, monkeypatch):
    question = Mock(return_value=False)
    warning = Mock()
    picker = Mock()
    trace = VtRawTrace()
    grid = SimpleNamespace(_diagnostic_language=lambda: code, _vt_raw_trace=trace,
                           _vt_trace_start_snapshot=None, _model=Mock(), grab=Mock())
    _grid_method('toggle_vt_raw_trace', localized_question=question)(grid)
    question.assert_called_once_with(grid, translate('diag.privacy_title', code),
                                     translate('diag.raw_consent', code), code,
                                     default_no=True, warning=True)
    assert not trace.active and grid._vt_trace_start_snapshot is None
    question.reset_mock()
    _grid_method('save_vt_diagnostic', localized_question=question,
                 QFileDialog=SimpleNamespace(getSaveFileName=picker))(grid)
    question.assert_called_once_with(grid, translate('diag.snapshot_privacy', code),
                                     translate('diag.snapshot_consent', code), code,
                                     default_no=True, warning=True)
    picker.assert_not_called()
    grid.grab.assert_not_called()
    question.reset_mock()
    monkeypatch.setitem(sys.modules, 'shelldeck_i18n_dialogs',
                        SimpleNamespace(localized_question=question, localized_warning=warning))
    tab = SimpleNamespace(window=SimpleNamespace(ui_language=code, close=Mock()))
    assert _tab_method('restart_shelldeck_with_vt_startup_trace')(tab) is False
    question.assert_called_once_with(tab, translate('diag.restart_title', code),
                                     translate('diag.restart_consent', code), code,
                                     default_no=True, warning=True)
    tab.window.close.assert_not_called()
    warning.assert_not_called()


@pytest.mark.parametrize('code', ('de', 'es', 'fa', 'zh'))
def test_output_export_and_cancel_preserve_content(code, tmp_path):
    class Tab:
        client_mode_kind = ''
    tab = Tab()
    content = 'output\n日本語 {raw}\n'
    path = tmp_path / 'ä.txt'
    picker = Mock(return_value=('', ''))
    host = SimpleNamespace(ui_language=code, current_terminal=lambda: tab,
                           current_output_text=Mock(return_value=content), show_status=Mock())
    save = _method('save_current_output', dict(TerminalTab=Tab, translate=translate,
                   Path=Path, re=re, QFileDialog=SimpleNamespace(getSaveFileName=picker)))
    save(host, 'txt')
    assert not path.exists()
    assert picker.call_args.args[1] == translate('ai.save_output', code)
    assert picker.call_args.args[3].startswith(translate('terminal_ui.text_files', code) + ' (*.txt);;')
    picker.return_value = (str(path), '')
    save(host, 'txt')
    assert path.read_bytes() == content.encode('utf-8')
    host.show_status.assert_called_with(translate('output.saved', code).format(path=path))
    host.current_output_text.return_value = '  '
    save(host, 'txt')
    assert picker.call_count == 2
    host.show_status.assert_called_with(translate('output.empty', code))


@pytest.mark.parametrize('code', ('de', 'es', 'fa', 'zh'))
@pytest.mark.parametrize('nonempty', (False, True))
def test_undo_requires_consent_before_removal(code, nonempty, tmp_path, monkeypatch):
    target = tmp_path / 'test folder'
    target.mkdir()
    if nonempty:
        (target / 'keep.txt').write_text('test content')
    question = Mock(return_value=False)
    monkeypatch.setitem(sys.modules, 'shelldeck_i18n_dialogs',
                        SimpleNamespace(localized_question=question, localized_warning=Mock(),
                                        localized_information=Mock()))
    tab = SimpleNamespace(window=SimpleNamespace(ui_language=code, show_status=Mock()),
                          mkdir_undo_target_for_task=Mock(return_value=target))
    undo = _tab_method('undo_command_task', shutil=shutil)
    undo(tab, 'test mkdir')
    question.assert_called_once_with(tab, translate('undo.full_title' if nonempty else 'undo.title', code),
        translate('undo.full_question' if nonempty else 'undo.empty_question', code).format(path=target),
        code, default_no=True)
    assert target.is_dir()
    if nonempty:
        assert (target / 'keep.txt').read_text() == 'test content'
    question.return_value = True
    undo(tab, 'test mkdir')
    assert not target.exists()
    tab.window.show_status.assert_called_with(translate('undo.full_deleted' if nonempty else 'undo.deleted', code).format(path=target))


def test_actual_localized_confirmation_defaults_to_no(monkeypatch):
    qt = pytest.importorskip('PySide6.QtWidgets')
    from shelldeck_test_qt import get_test_application, flush_deferred_deletes
    from shelldeck_i18n_dialogs import localized_question
    app = get_test_application()
    captured = []
    def exec_no(dialog):
        captured.append(dialog.defaultButton().text())
        assert dialog.escapeButton() == dialog.button(qt.QMessageBox.StandardButton.No)
        assert dialog.button(qt.QMessageBox.StandardButton.Yes).text() == translate('qc.yes', 'es')
        assert dialog.text() == translate('diag.raw_consent', 'es')
        return qt.QMessageBox.StandardButton.No
    monkeypatch.setattr(qt.QMessageBox, 'exec', exec_no)
    assert not localized_question(None, translate('diag.privacy_title','es'), translate('diag.raw_consent','es'), 'es', default_no=True, warning=True)
    assert captured == [translate('qc.no','es')]
    flush_deferred_deletes()
