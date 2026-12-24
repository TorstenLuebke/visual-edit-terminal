"""Native Qt teardown is part of the regression, not just test assertions."""
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import Mock

import pytest
import shelldeck_test_qt as lifetime


def test_finalizer_does_not_initialize_qt_or_collect_after_pure_case(monkeypatch):
    collect = Mock()
    monkeypatch.setattr(lifetime, 'collect_test_objects', collect)
    monkeypatch.setattr(lifetime, '_application', None)
    monkeypatch.setattr(lifetime, '_activity', 8)
    lifetime.finalize_test_objects()
    collect.assert_not_called()
    monkeypatch.setattr(lifetime, '_application', object())
    lifetime.finalize_test_objects(since=8)
    collect.assert_not_called()
    lifetime.finalize_test_objects(since=7)
    collect.assert_called_once_with()
    lifetime.finalize_test_objects()
    assert collect.call_count == 2


def test_collect_drains_deferred_deletions_before_and_after_cycles(monkeypatch):
    calls = []
    monkeypatch.setattr(lifetime, 'flush_deferred_deletes', lambda: calls.append('delete'))
    monkeypatch.setattr(lifetime.gc, 'collect', lambda: calls.append('gc'))
    lifetime.collect_test_objects()
    assert calls == ['delete', 'gc', 'delete', 'gc', 'delete']


def test_deferred_root_and_children_are_not_accessed_after_deletion():
    qt = pytest.importorskip('PySide6.QtWidgets')
    from shiboken6 import isValid
    app = lifetime.get_test_application()
    root = qt.QWidget()
    child = qt.QWidget(root)
    child.deleteLater()
    root.deleteLater()
    lifetime.dispose_widget(root)
    assert not isValid(root) and not isValid(child)
    assert lifetime.get_test_application() is app


def test_help_history_and_standard_dialogs_exit_normally_in_fresh_process(tmp_path):
    pytest.importorskip('PySide6')
    # Keep the same real GUI tests in the main manifest too. This second run
    # adds a native process-exit assertion for a smaller group of Qt tests.
    src = Path(__file__).resolve().parent
    selections = [
        'test_shelldeck_i18n_gui_21628.py',
        'test_shelldeck_i18n_history_21634.py::test_real_history_switch_filter_and_csv',
        'test_shelldeck_i18n_standard_21640.py::test_real_qt_color_and_font_dialog_labels',
        'test_shelldeck_i18n_standard_21640.py::test_real_qt_font_dialog_cancel_does_not_save',
        'test_shelldeck_help_center_295.py::test_graphical_dialog_controls_if_pyside_available',
        'test_shelldeck_help_locale_21646.py::test_real_help_live_switch_keeps_key_query_and_original_content',
    ]
    env = dict(os.environ, QT_QPA_PLATFORM='offscreen', PYTEST_DISABLE_PLUGIN_AUTOLOAD='1',
               PYTEST_ADDOPTS='', PYTHONFAULTHANDLER='1')
    command = [sys.executable, '-X', 'faulthandler', '-m', 'pytest', '-q',
               '-p', 'no:cacheprovider', '--basetemp', str(tmp_path / 'qt-tests'),
               *[str(src / selection) for selection in selections]]
    result = subprocess.run(command, cwd=src.parent, env=env, text=True,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
    assert result.returncode == 0, result.stdout
    assert '8 passed' in result.stdout, result.stdout
    assert 'shared QObject was deleted directly' not in result.stdout, result.stdout
