"""Installer, palette and integration localization, with no real system writes."""
from copy import deepcopy
from string import Formatter
from types import SimpleNamespace
from unittest.mock import Mock
import sys

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate
from shelldeck_i18n_install import INSTALL_KEYS, INSTALL_ROWS
from shelldeck_i18n_integration import INTEGRATION_KEYS, INTEGRATION_ROWS
from shelldeck_i18n_backend_ui import backend_package_text
from shelldeck_i18n_integration_ui import integration_result_text
from shelldeck_backend_manager import BackendPackage
from shelldeck_profiles import normalize_profiles, profile_display_label
from shelldeck_workspaces import normalize_workspaces, workspace_display_label
import shelldeck_system_integration as si
from test_shelldeck_system_integration import FakeWinreg, _FakeCompleted
from test_shelldeck_i18n_21628 import _method


PACKAGES = (
    BackendPackage('pywinpty', 'ConPTY-Unterstützung (pywinpty)', 'für interaktive Windows-Terminals', 'python', ('-m', 'pip', 'install', 'pywinpty')),
    BackendPackage('Microsoft.PowerShell', 'PowerShell 7', 'modernes PowerShell-Backend', 'winget', ('install', '--id', 'Microsoft.PowerShell')),
    BackendPackage('Git.Git', 'Git Bash', 'Bash- und Git-Kompatibilität unter Windows', 'winget', ('install', '--id', 'Git.Git')),
    BackendPackage('Microsoft.WSL', 'Windows-Subsystem für Linux', 'Linux-Shells unter Windows', 'winget', ('install', '--id', 'Microsoft.WSL')),
    BackendPackage('zsh', 'Z Shell', 'zusätzliches interaktives Shell-Backend', 'pkexec', ('apt-get', 'install', '-y', 'zsh')),
    BackendPackage('fish', 'Fish Shell', 'zusätzliches interaktives Shell-Backend', 'pkexec', ('apt-get', 'install', '-y', 'fish')),
)


def fields(text):
    return sorted(field for _, field, _, _ in Formatter().parse(text) if field is not None)


@pytest.mark.parametrize('code', LANGUAGES)
def test_catalogs_and_backend_metadata(code):
    for keys, rows in ((INSTALL_KEYS, INSTALL_ROWS), (INTEGRATION_KEYS, INTEGRATION_ROWS)):
        assert set(rows) == set(LANGUAGES)
        assert len(set(keys)) == len(keys) == len(rows[code])
        for key, source, value in zip(keys, rows['de'], rows[code], strict=True):
            assert value.strip()
            assert fields(value) == fields(source)
            if key.startswith('help.'):
                assert value in CATALOGS[code]['help.language_body']
            else:
                assert translate(key, code) == value
    before = deepcopy(PACKAGES)
    expected = ('winpty', 'pwsh', 'git', 'wsl', 'shell', 'shell')
    for package, suffix in zip(PACKAGES, expected, strict=True):
        label, reason = backend_package_text(package, code)
        assert reason == translate('backend.reason_' + suffix, code)
        if suffix in ('winpty', 'wsl'):
            assert label == translate('backend.label_' + suffix, code)
        else:
            assert label == package.label
    assert PACKAGES == before
    result = si.IntegrationResult(False, False, 'original', 'original detail',
                                  message_key='integration.register_failed',
                                  detail_output='raw <error> 日本語',
                                  detail_command='sudo command /path with spaces')
    message, detail = integration_result_text(result, code)
    assert message == translate('integration.register_failed', code)
    assert detail == 'raw <error> 日本語\n\n' + translate('integration.permissions', code).format(command=result.detail_command)
    assert integration_result_text(si.IntegrationResult(False, False, 'external', 'raw'), code) == ('external', 'raw')


PALETTE_ACTIONS = ('new_tab select_shell search_current_output find_next_current_output '
                   'find_previous_current_output clear_current_output toggle_current_pure_terminal_mode '
                   'save_current_output attach_file_to_current_prompt show_theme_dialog show_help_dialog '
                   'save_current_tab_as_profile open_profile_dialog delete_profile_dialog save_current_workspace '
                   'load_workspace_dialog delete_workspace_dialog show_quick_commands_manager run_quick_command '
                   'new_ollama_chat_tab select_ollama_model clear_current_ollama_chat clear_current_ollama_context '
                   'set_current_ollama_system_prompt stop_current_ollama_response save_current_ollama_chat_markdown '
                   'copy_last_ollama_code_block new_tab_with_backend open_saved_path open_saved_path_in_new_tab '
                   'open_profile_in_new_tab load_workspace').split()


@pytest.mark.parametrize('code', LANGUAGES)
def test_palette_preserves_callbacks_and_user_data(code):
    host = SimpleNamespace(**{name: Mock() for name in PALETTE_ACTIONS})
    host.ui_language = code
    host.quick_commands_data = {'commands': [{'id': 'qc-1', 'name': 'My & 日本語', 'command': 'echo unchanged'}]}
    host.ai_features_enabled = True
    host.available_shell_backends = lambda: [{'id': 'bash', 'label': 'Bash'}]
    host.saved_paths = [{'name': 'P & فارسی', 'path': '/tmp/path with spaces'}]
    host.tab_profiles = [{'name': 'Custom profile', 'working_directory': '/tmp/profile', 'start_command': 'echo unchanged'}]
    host.workspaces = [{'name': 'Custom workspace', 'tabs': []}]
    method = _method('command_palette_entries', dict(translate=translate, normalize_profiles=normalize_profiles,
                     profile_display_label=profile_display_label, normalize_workspaces=normalize_workspaces,
                     workspace_display_label=workspace_display_label))
    before = deepcopy((host.quick_commands_data, host.saved_paths, host.tab_profiles, host.workspaces))
    entries = method(host)
    assert entries[0] == (translate('file.new', code), host.new_tab)
    assert (translate('ai.new', code), host.new_ollama_chat_tab) in entries
    assert not any(getattr(host, name).called for name in PALETTE_ACTIONS)
    for label, callback in entries:
        if label == translate('qc.noun', code) + ': My & 日本語': callback()
        if label == translate('file.new', code) + ': Bash': callback()
        if label == translate('paths.open_current', code) + ': P & فارسی': callback()
        if label == translate('paths.open_new', code) + ': P & فارسی': callback()
        if label.startswith(translate('profile_dialog.open_title', code) + ': Custom profile'): callback()
        if label.startswith(translate('workspaces.load', code) + ': Custom workspace'): callback()
    host.run_quick_command.assert_called_once_with('qc-1')
    host.new_tab_with_backend.assert_called_once_with('bash')
    host.open_saved_path.assert_called_once_with('/tmp/path with spaces')
    host.open_saved_path_in_new_tab.assert_called_once_with('/tmp/path with spaces')
    host.open_profile_in_new_tab.assert_called_once_with(normalize_profiles(host.tab_profiles)[0])
    host.load_workspace.assert_called_once_with(normalize_workspaces(host.workspaces)[0])
    assert before == (host.quick_commands_data, host.saved_paths, host.tab_profiles, host.workspaces)
    host.ai_features_enabled = False
    assert (translate('ai.new', code), host.new_ollama_chat_tab) not in method(host)


def test_backend_cancel_and_mocked_process_completion():
    # Qt-shaped doubles: no package manager is ever launched.
    process = Mock()
    process.readAllStandardOutput.return_value = b'raw package output\n'
    qprocess = Mock(return_value=process)
    qprocess.ProcessState = SimpleNamespace(NotRunning=0)
    qprocess.ProcessChannelMode = SimpleNamespace(MergedChannels=1)
    qprocess.ProcessError = SimpleNamespace(FailedToStart=1)
    qprocess.ExitStatus = SimpleNamespace(NormalExit=0)
    widgets = {name: Mock() for name in ('QDialog', 'QVBoxLayout', 'QLabel', 'QProgressBar', 'QPlainTextEdit', 'QDialogButtonBox')}
    widgets['QDialogButtonBox'].StandardButton = SimpleNamespace(Close=1)
    choice = Mock(return_value=('Git.Git', False))
    host = SimpleNamespace(ui_language='es', show_status=Mock())
    technical_ltr = Mock()
    env = dict(**widgets, translate=translate, localized_choice_input=choice,
               keep_technical_ltr=technical_ltr,
               missing_backend_packages=lambda: PACKAGES, QProcess=qprocess,
               Qt=SimpleNamespace(WindowModality=SimpleNamespace(NonModal=0), WidgetAttribute=SimpleNamespace(WA_DeleteOnClose=1)),
               QTextCursor=SimpleNamespace(MoveOperation=SimpleNamespace(End=0)))
    method = _method('install_missing_backend_package', env)
    method(host)
    qprocess.assert_not_called()
    choice.return_value = ('unknown', True)
    method(host)
    qprocess.assert_not_called()
    choice.return_value = ('Git.Git', True)
    method(host)
    process.start.assert_called_once_with('winget', ['install', '--id', 'Git.Git'])
    technical_ltr.assert_called_once_with(widgets['QPlainTextEdit'].return_value)
    callback = process.finished.connect.call_args.args[0]
    callback(1, 0)
    host.show_status.assert_called_with(translate('backend.exit_failed', 'es').format(package='Git Bash', code=1))
    widgets['QPlainTextEdit'].return_value.insertPlainText.assert_called_with('raw package output\n')
    process.deleteLater.assert_called_once_with()
    assert host._backend_install_process is None
    # Duplicate exit notifications are ignored.
    callback(0, 0)
    process.deleteLater.assert_called_once_with()
    method(host)
    process.finished.connect.call_args.args[0](0, 0)
    host.show_status.assert_called_with(translate('backend.success', 'es').format(package='Git Bash'))
    method(host)
    process.errorString.return_value = 'external error'
    process.errorOccurred.connect.call_args.args[0](1)
    host.show_status.assert_called_with(translate('backend.start_failed', 'es').format(error='external error'))


def test_linux_integration_stable_keys_and_arguments(monkeypatch):
    monkeypatch.setattr(si, 'is_linux', lambda: True)
    monkeypatch.setattr(si, 'find_update_alternatives', lambda: 'ua')
    run = Mock(return_value=_FakeCompleted(1, '', 'Permission denied'))
    monkeypatch.setattr(si, '_run_process', run)
    launcher = '/tmp/ShellDeck'
    result = si.install_linux_terminal_alternative(launcher)
    run.assert_called_once_with(si.build_install_alternative_command(launcher, 40, 'ua'))
    assert result.message_key == 'integration.register_failed'
    assert result.detail_command == 'sudo ' + ' '.join(si.build_install_alternative_command(launcher, 40))
    assert 'Permission denied' in integration_result_text(result, 'ja')[1]
    run.reset_mock()
    result = si.remove_linux_terminal_alternative(launcher)
    run.assert_called_once_with(si.build_remove_alternative_command(launcher, 'ua'))
    assert result.message_key == 'integration.remove_failed'
    for text, key in [('Value: /tmp/ShellDeck\nAlternative: /tmp/ShellDeck\n', 'selected'),
                      ('Value: /tmp/other\nAlternative: /tmp/ShellDeck\n', 'registered'),
                      ('Value: /tmp/other\n', 'not_registered')]:
        run.return_value = _FakeCompleted(0, text)
        result = si.get_linux_terminal_alternative_status(launcher)
        assert result.message_key == 'integration.' + key
        assert integration_result_text(result, 'es') == (translate(result.message_key, 'es'), text.strip())
    run.return_value = _FakeCompleted(0, 'raw')
    assert si.install_linux_terminal_alternative(launcher).message_key == 'integration.registered_ok'
    assert si.remove_linux_terminal_alternative(launcher).message_key == 'integration.removed_ok'


def test_windows_integration_registry_unchanged(monkeypatch):
    fake = FakeWinreg()
    monkeypatch.setitem(sys.modules, 'winreg', fake)
    monkeypatch.setattr(si, 'is_windows', lambda: True)
    exe = r'C:\Some Path\ShellDeck.exe'
    assert si.get_windows_explorer_integration_status(exe).message_key == 'integration.win_missing'
    for drives in (False, True):
        result = si.install_windows_explorer_integration(exe, include_drives=drives)
        assert result.message_key == ('integration.win_installed_drives' if drives else 'integration.win_installed')
        expected = deepcopy(fake.store)
        for code in LANGUAGES:
            assert integration_result_text(result, code)[1] == exe
            assert fake.store == expected
        assert si.get_windows_explorer_integration_status(exe).message_key == 'integration.win_current'
        assert si.get_windows_explorer_integration_status(r'C:\other.exe').message_key == 'integration.win_stale'
    assert si.remove_windows_explorer_integration().message_key == 'integration.win_removed'
    assert si.remove_windows_explorer_integration().message_key == 'integration.win_absent'
    assert not fake.store


def test_real_qt_palette_and_integration_dialog(monkeypatch):
    pytest.importorskip('PySide6')
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QMainWindow, QLineEdit, QListWidget, QDialogButtonBox, QPushButton, QLabel
    from main import TerminalWindow
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    app = get_test_application()
    host = QMainWindow()
    host.ui_language = 'es'
    callback = Mock()
    host.command_palette_entries = lambda: [(translate('file.new', 'es'), callback)]
    errors = []
    def inspect_palette():
        dialog = app.activeModalWidget()
        try:
            assert dialog.windowTitle() == translate('vt.palette', 'es')
            assert dialog.findChild(QLineEdit).placeholderText() == translate('palette.search', 'es')
            assert dialog.findChild(QListWidget).item(0).text() == translate('file.new', 'es')
            assert dialog.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Cancel).text() == translate('qc.cancel', 'es')
        except BaseException as exc:
            errors.append(exc)
        finally:
            if dialog is not None: dialog.reject()
    def inspect_integration():
        dialog = app.activeModalWidget()
        try:
            assert dialog.windowTitle() == translate('integration.title', 'es')
            labels = {w.text() for w in dialog.findChildren(QLabel)}
            assert any(translate('integration.unsupported', 'es') in label for label in labels)
            assert any(translate('dialog.close', 'es') == w.text() for w in dialog.findChildren(QPushButton))
        except BaseException as exc:
            errors.append(exc)
        finally:
            if dialog is not None: dialog.reject()
    monkeypatch.setattr(si, 'detect_platform_integration', lambda: {'platform': 'test', 'executable_path': '/tmp/test'})
    try:
        QTimer.singleShot(0, inspect_palette)
        TerminalWindow.show_command_palette(host)
        callback.assert_not_called()
        QTimer.singleShot(0, inspect_integration)
        TerminalWindow.show_system_integration_dialog(host)
        if errors: raise errors[0]
    finally:
        dispose_widget(host)
        collect_test_objects()
