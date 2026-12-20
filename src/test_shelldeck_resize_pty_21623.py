"""Exercise the real widget resize methods without a Qt dependency."""
import ast
from pathlib import Path
from types import MethodType, SimpleNamespace
from unittest.mock import Mock


SOURCE = Path(__file__).with_name('shelldeck_terminal_widget.py')
TREE = ast.parse(SOURCE.read_text(encoding='utf-8'))
CLASS = next(n for n in TREE.body if isinstance(n, ast.ClassDef) and n.name == 'ShellDeckTerminalWidget')


def _widget():
    widget = SimpleNamespace(_terminal_resize_timer=Mock(), _last_pty_size=None,
                             _terminal_grid_size=Mock(return_value=(24, 80)),
                             process=SimpleNamespace(_running=True, set_window_size=Mock(return_value=True)))
    for name in ('_on_terminal_grid_size', '_schedule_terminal_size_update', 'update_terminal_size'):
        node = next(n for n in CLASS.body if isinstance(n, ast.FunctionDef) and n.name == name)
        scope = {}
        exec(compile(ast.Module(body=[node], type_ignores=[]), str(SOURCE), 'exec'), scope)
        setattr(widget, name, MethodType(scope[name], widget))
    return widget


def test_drag_coalesces_grid_notifications_and_uses_final_size():
    widget = _widget()
    for rows in range(24, 2, -1):
        widget._on_terminal_grid_size(rows, 80)
    widget.process.set_window_size.assert_not_called()
    assert widget._terminal_resize_timer.start.call_count == 22
    widget._terminal_grid_size.return_value = (3, 80)
    widget.update_terminal_size()
    widget.update_terminal_size()
    widget.process.set_window_size.assert_called_once_with(3, 80)


def test_failed_resize_is_not_cached_and_can_retry():
    widget = _widget()
    widget.process.set_window_size.side_effect = [False, True]
    widget.update_terminal_size()
    assert widget._last_pty_size is None
    widget.update_terminal_size()
    assert widget._last_pty_size == (24, 80)
    assert widget.process.set_window_size.call_count == 2


def test_initial_size_and_stopped_process():
    widget = _widget()
    widget._initial_pty_shell_pending = True
    widget._schedule_initial_pty_start = Mock()
    widget._on_terminal_grid_size(8, 90)
    widget._schedule_initial_pty_start.assert_called_once_with((8, 90))
    widget._terminal_resize_timer.start.assert_not_called()
    widget._initial_pty_shell_pending = False
    widget.process._running = False
    widget.update_terminal_size()
    widget.process.set_window_size.assert_not_called()
