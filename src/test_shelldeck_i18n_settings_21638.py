"""Verify settings translations, data preservation, and localized modal controls."""
from string import Formatter
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate
from shelldeck_i18n_settings import SETTINGS_DIALOG_KEYS, SETTINGS_DIALOG_ROWS
from test_shelldeck_i18n_21628 import _method


@pytest.mark.parametrize('code', LANGUAGES)
def test_settings_catalog_and_startup_preservation(code):
    assert set(SETTINGS_DIALOG_ROWS) == set(LANGUAGES)
    assert len(SETTINGS_DIALOG_KEYS) == len(set(SETTINGS_DIALOG_KEYS)) == 26
    for key, text, german in zip(SETTINGS_DIALOG_KEYS, SETTINGS_DIALOG_ROWS[code], SETTINGS_DIALOG_ROWS['de']):
        assert text.strip()
        assert sorted(f for _, f, _, _ in Formatter().parse(text) if f) == sorted(f for _, f, _, _ in Formatter().parse(german) if f)
        if key == 'help.settings_dialog_update':
            assert text in CATALOGS[code]['help.language_body']
        else:
            assert translate(key, code) == text
    command = 'echo "${HOME}/你好 {path}"'
    old = 'clear'
    dialog = Mock(return_value=(command, False))
    host = SimpleNamespace(ui_language=code, default_command=old, save_settings=Mock())
    method = _method('show_command_dialog', dict(translate=translate, localized_text_input=dialog))
    method(host)
    assert host.default_command == old
    host.save_settings.assert_not_called()
    dialog.assert_called_once_with(host, translate('settings.command', code),
                                   translate('settings_dialog.startup_prompt', code), code, text=old)
    dialog.return_value = (command, True)
    method(host)
    assert host.default_command == command
    host.save_settings.assert_called_once_with()


@pytest.mark.parametrize('code', LANGUAGES)
def test_default_folder_and_history_values(code):
    path = '/tmp/我的项目 {path}'
    status = Mock()
    host = SimpleNamespace(ui_language=code, default_start_directory='',
                           rebuild_saved_paths_menu=Mock(), save_settings=Mock(),
                           statusBar=lambda: SimpleNamespace(showMessage=status))
    namespace = dict(translate=translate)
    _method('set_default_start_directory', namespace)(host, path)
    assert host.default_start_directory == path
    status.assert_called_once_with(translate('settings_dialog.folder_set', code).format(path=path))
    _method('clear_default_start_directory', namespace)(host)
    assert host.default_start_directory == ''
    assert host.save_settings.call_count == 2
    tab = SimpleNamespace(command_history=['a', 'b', 'c'])
    history = SimpleNamespace(ui_language=code, max_history_size=3, history=['a', 'b', 'c'],
                              all_terminal_tabs=lambda: [(None, 0, tab)], save_history=Mock(), save_settings=Mock())
    dialog = Mock(return_value=(2, False))
    method = _method('show_history_dialog', dict(translate=translate, localized_int_input=dialog))
    method(history)
    assert history.history == tab.command_history == ['a', 'b', 'c']
    history.save_settings.assert_not_called()
    dialog.assert_called_once_with(history, translate('settings.history', code),
                                   translate('settings_dialog.history_limit', code), 3, 1, 10000, 1, language=code)
    dialog.return_value = (2, True)
    method(history)
    assert history.max_history_size == 2
    assert history.history == tab.command_history == ['b', 'c']
    history.save_history.assert_called_once_with()
    history.save_settings.assert_called_once_with()


def test_real_qt_integer_dialog_preserves_limits_and_buttons():
    pytest.importorskip('PySide6')
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QMainWindow, QInputDialog
    from shelldeck_i18n_dialogs import localized_int_input
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    app = get_test_application()
    host = QMainWindow()
    errors = []
    def run(accept):
        def inspect():
            dialog = app.activeModalWidget()
            try:
                assert isinstance(dialog, QInputDialog)
                assert dialog.intMinimum() == 100
                assert dialog.intMaximum() == 1000
                assert dialog.intStep() == 100
                assert dialog.intValue() == 500
                assert dialog.okButtonText() == translate('dialog.ok', 'es')
                assert dialog.cancelButtonText() == translate('qc.cancel', 'es')
                dialog.setIntValue(700)
                (dialog.accept if accept else dialog.reject)()
            except BaseException as exc:
                errors.append(exc)
                if dialog is not None:
                    dialog.reject()
        QTimer.singleShot(0, inspect)
        result = localized_int_input(host, 'test', 'test', 500, 100, 1000, 100, language='es')
        if errors:
            raise errors.pop(0)
        return result
    try:
        assert run(True) == (700, True)
        assert run(False)[1] is False
    finally:
        dispose_widget(host)
        collect_test_objects()


def test_real_defaults_dialog_uses_ids_and_precommand_preserves_text():
    pytest.importorskip('PySide6')
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QMainWindow, QComboBox, QDialogButtonBox, QLineEdit
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    from main import TerminalWindow
    app = get_test_application()
    host = QMainWindow()
    host.ui_language = 'es'
    host.shell_type = 'bash'
    host.available_shell_backends = lambda: [{'id': 'bash', 'label': 'Bash'}]
    host.shell_backend_label = lambda value: value
    defaults = {'shell_type': 'bash', 'terminal_engine': 'auto',
                'terminal_view_mode': 'classic', 'view_layout_mode': 'single'}
    host.normalize_personal_defaults = lambda values=None: dict(defaults if values is None else values)
    host.normalize_terminal_view_mode = lambda value: value
    host.normalize_terminal_engine = lambda value: value
    host.save_settings = Mock()
    host.apply_view_layout = Mock()
    host.show_status = Mock()
    host.pre_command_enabled = True
    host.pre_command_visible = True
    host.pre_command_history = ['clear']
    host.current_pre_command_widget_text = lambda: 'echo "$HOME"'
    host.pre_command_input = Mock()
    host.normalize_pre_command_text = lambda text: text
    host.normalize_pre_command_history = lambda values: list(values)
    host.update_pre_command_ui = Mock()
    errors = []

    def run(inspect, call):
        def check():
            dialog = app.activeModalWidget()
            try:
                assert dialog is not None
                inspect(dialog)
            except BaseException as exc:
                errors.append(exc)
                if dialog is not None:
                    dialog.reject()
        QTimer.singleShot(0, check)
        call(host)
        if errors:
            raise errors.pop(0)

    def inspect_defaults(dialog):
        assert dialog.windowTitle() == translate('settings_dialog.defaults_title', 'es')
        shell, engine, view, layout = dialog.findChildren(QComboBox)
        assert shell.currentData() == 'bash'
        assert engine.itemText(engine.findData('pty')) == translate('toolbar.engine_pty', 'es')
        assert layout.itemText(layout.findData('quad')) == translate('view.quad', 'es')
        view.setCurrentIndex(view.findData('real'))
        assert engine.currentData() == 'pty' and not engine.isEnabled()
        buttons = dialog.findChild(QDialogButtonBox)
        assert buttons.button(QDialogButtonBox.StandardButton.Cancel).text() == translate('qc.cancel', 'es')
        dialog.reject()

    def inspect_pre(dialog):
        assert dialog.windowTitle() == translate('settings_dialog.pre_title', 'es')
        edit = dialog.findChild(QLineEdit)
        assert edit.text() == 'echo "$HOME"'
        edit.setText('echo "你好 ${HOME}"')
        dialog.accept()

    try:
        run(inspect_defaults, TerminalWindow.show_personal_defaults_dialog)
        host.save_settings.assert_not_called()
        host.apply_view_layout.assert_not_called()
        run(inspect_pre, TerminalWindow.show_pre_command_settings_dialog)
        assert host.pre_command_text == 'echo "你好 ${HOME}"'
        host.pre_command_input.setEditText.assert_called_once_with(host.pre_command_text)
        host.save_settings.assert_called_once_with()
    finally:
        dispose_widget(host)
        collect_test_objects()
