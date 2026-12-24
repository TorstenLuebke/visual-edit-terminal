import pytest
from shelldeck_terminal_zoom import zoom_preferences, saved_zoom_size
from test_shelldeck_terminal_zoom_21681 import tabs
from shelldeck_i18n import LANGUAGES, translate
from shelldeck_i18n_zoom import ZOOM_KEYS, ZOOM_ROWS


def test_zoom_defaults_and_corrupt_preferences():
    assert zoom_preferences(None) == dict(enabled=True, step=1, all_tabs=False, persist=False, indicator=True)
    assert zoom_preferences(dict(step=99, enabled=False, all_tabs=True, persist='yes')) == dict(
        enabled=False, step=5, all_tabs=True, persist=False, indicator=True)
    assert zoom_preferences({'step': True})['step'] == 1
    assert zoom_preferences({'step': -1})['step'] == 1
    assert zoom_preferences({'step': '4'})['step'] == 1


@pytest.mark.parametrize('value', [None, True, '12', float('nan'), float('inf'), -1, 99, 10**400])
def test_invalid_saved_size(value):
    assert saved_zoom_size(value) is None


@pytest.mark.parametrize('code', LANGUAGES)
def test_zoom_controls_and_help_all_languages(code):
    assert tuple(translate(key, code) for key in ZOOM_KEYS) == ZOOM_ROWS[code][:-1]
    assert ZOOM_ROWS[code][-1] in translate('help.language_body', code)


def test_step_all_tabs_restore_and_disabled(tabs):
    first, second = tabs
    host = first.window
    host.all_terminal_tabs = lambda: [(None, 0, first), (None, 1, second)]
    host.terminal_zoom_preferences = {'step': 3, 'all_tabs': True, 'persist': True, 'indicator': False}
    saved = []
    host.save_settings = lambda: saved.append((first.terminal_zoom_size(), second.terminal_zoom_size()))
    first.zoom_terminal_font(1)
    assert saved == [(13, 13)]
    assert host.terminal_font.pointSizeF() == 10
    first.zoom_terminal_font(reset=True)
    assert saved[-1] == (10, 10)
    second.restore_terminal_zoom(16.5)
    assert second.terminal_zoom_size() == 16.5
    host.terminal_zoom_preferences['enabled'] = False
    first.zoom_terminal_font(1)
    assert first.terminal_zoom_size() == 10
    assert second.terminal_zoom_size() == 16.5
    assert first.input_line.toPlainText() == 'echo unsubmitted'


def test_disabled_classic_wheel_and_pixel_touchpad(tabs):
    from PySide6.QtCore import Qt, QPoint, QPointF
    from PySide6.QtGui import QWheelEvent
    from PySide6.QtWidgets import QApplication
    first, _ = tabs
    host = first.window
    def send(angle, pixel):
        event = QWheelEvent(QPointF(5, 5), QPointF(5, 5), QPoint(0, pixel),
                            QPoint(0, angle), Qt.MouseButton.NoButton,
                            Qt.KeyboardModifier.ControlModifier,
                            Qt.ScrollPhase.NoScrollPhase, False)
        QApplication.sendEvent(first.output_area.viewport(), event)
    host.terminal_zoom_preferences = {'enabled': False}
    send(120, 0)
    assert first.output_area.font().pointSizeF() == 10
    assert first.terminal_zoom_size() == 10
    host.terminal_zoom_preferences = {'enabled': True, 'step': 2}
    send(0, 20)
    assert first.terminal_zoom_size() == 10
    send(0, 20)
    assert first.terminal_zoom_size() == 12
    assert first.output_area.document().defaultFont().pointSizeF() == 12


def test_verified_cursor_ack_clears_only_its_own_warning(tabs, tmp_path):
    from types import SimpleNamespace
    first, _ = tabs
    host = first.window
    bar = SimpleNamespace(message='')
    bar.currentMessage = lambda: bar.message
    bar.clearMessage = lambda: setattr(bar, 'message', '')
    host.statusBar = lambda: bar
    host.show_status = lambda message: setattr(bar, 'message', message)
    first.process = object()
    first._shell_generation = 1
    path = tmp_path / 'grid_bash_click'
    ack = path.with_name(path.name + '_ack')
    ack.write_text('moved', encoding='ascii')
    first._bash_click_status('shell_diag.cursor_unknown')
    assert bar.message
    first._shelldeck_bash_click_pending = True
    first._check_bash_click_ack(first.process, 1, path)
    assert not bar.message and not first._shelldeck_bash_click_pending
    first._bash_click_status('shell_diag.cursor_unknown')
    bar.message = 'different notification'
    first._check_bash_click_ack(first.process, 1, path)
    assert bar.message == 'different notification'
    ack.write_text('rejected', encoding='ascii')
    first._check_bash_click_ack(first.process, 1, path)
    assert bar.message == translate('shell_diag.cursor_mismatch', 'de')
