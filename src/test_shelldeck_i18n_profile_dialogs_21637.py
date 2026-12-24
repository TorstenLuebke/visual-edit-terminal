"""Profile/workspace translation contracts and real Qt dialog smoke tests."""
from copy import deepcopy
from string import Formatter
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate
from shelldeck_i18n_profile_dialogs import PROFILE_DIALOG_KEYS, PROFILE_DIALOG_ROWS
from shelldeck_profiles import normalize_profile, normalize_profiles, profile_display_label
from shelldeck_workspaces import normalize_workspaces, workspace_display_label
from test_shelldeck_i18n_21628 import _method


@pytest.mark.parametrize('code', LANGUAGES)
def test_profile_workspace_catalog_and_selection(code):
    assert set(PROFILE_DIALOG_ROWS) == set(LANGUAGES)
    assert len(PROFILE_DIALOG_KEYS) == len(set(PROFILE_DIALOG_KEYS)) == 48
    for key, text, german in zip(PROFILE_DIALOG_KEYS, PROFILE_DIALOG_ROWS[code], PROFILE_DIALOG_ROWS['de']):
        assert text.strip()
        assert sorted(f for _, f, _, _ in Formatter().parse(text) if f) == sorted(f for _, f, _, _ in Formatter().parse(german) if f)
        if key == 'help.profile_dialog_update':
            assert text in CATALOGS[code]['help.language_body']
        else:
            assert text == translate(key, code)
    profiles = normalize_profiles([{'name': 'Projekt {name} <b>你好</b>', 'working_directory': '/tmp/A {path}', 'startup_command': 'echo ${HOME}', 'shell_type': 'bash', 'terminal_engine': 'pty'}, {'name': 'Zweites Profil'}])
    workspaces = normalize_workspaces([{'name': 'Workspace {name}', 'tabs': [{'shell_type': 'bash', 'working_directory': '/tmp/A {path}', 'restore_command': 'echo ${HOME}'}]}])
    baseline = deepcopy((profiles, workspaces))
    choose = Mock(side_effect=lambda *a, **k: (k['items'][0], True))
    host = SimpleNamespace(ui_language=code, tab_profiles=profiles, workspaces=workspaces, show_status=Mock())
    namespace = dict(translate=translate, normalize_profiles=normalize_profiles, normalize_workspaces=normalize_workspaces, profile_display_label=profile_display_label, workspace_display_label=workspace_display_label, localized_text_input=choose)
    profile_method = _method('profile_choice', namespace)
    workspace_method = _method('workspace_choice', namespace)
    assert profile_method(host, 'test title') == profiles[0]
    args, kwargs = choose.call_args
    assert args[2] == translate('profile_dialog.choose', code)
    assert kwargs['items'][0] == profile_display_label(profiles[0], startup_label=translate('profiles.startup', code))
    assert workspace_method(host, 'test title') == workspaces[0]
    args, kwargs = choose.call_args
    assert args[2] == translate('profile_dialog.workspace_choose', code)
    assert kwargs['items'][0] == workspace_display_label(workspaces[0], count_template=translate('workspaces.tab_count', code))
    choose.side_effect = lambda *a, **k: (k['items'][0], False)
    assert profile_method(host, 'test title') is None
    assert workspace_method(host, 'test title') is None
    assert (profiles, workspaces) == baseline


@pytest.mark.parametrize('existing', [False, True])
@pytest.mark.parametrize('accepted', [False, True])
def test_workspace_name_choice_preserves_input(existing, accepted):
    name = '我的项目 {name}'
    workspace = normalize_workspaces([{'name': name}]) if existing else []
    choose = Mock(return_value=(name, accepted))
    host = SimpleNamespace(ui_language='es', workspaces=workspace)
    method = _method('choose_workspace_save_name', dict(translate=translate, normalize_workspaces=normalize_workspaces, localized_text_input=choose))
    assert method(host, 'ShellDeck Workspace') == (name if accepted else '')
    args, kwargs = choose.call_args
    assert args[1] == translate('profile_dialog.workspace_save_title', 'es')
    if existing:
        assert kwargs == {'items': [name], 'editable': True}
    else:
        assert kwargs == {'text': 'ShellDeck Workspace'}


def test_real_localized_dialogs_preserve_values_and_default_no():
    pytest.importorskip('PySide6')
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QMainWindow, QInputDialog, QMessageBox, QComboBox, QDialogButtonBox, QLabel
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    from shelldeck_i18n_dialogs import localized_text_input, localized_question, localized_warning
    from main import TerminalWindow
    app = get_test_application()
    host = QMainWindow()
    host.ui_language = 'zh'
    host.tab_profiles = normalize_profiles([{'name': 'Existing'}])
    host.ai_features_enabled = False
    host.available_shell_backends = lambda: [{'id': 'bash', 'label': 'Bash'}]
    host.shell_backend_label = lambda name: name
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
        result = call()
        if errors:
            raise errors.pop(0)
        return result

    try:
        def input_check(dialog):
            assert isinstance(dialog, QInputDialog)
            assert dialog.okButtonText() == translate('dialog.ok', 'zh')
            assert dialog.cancelButtonText() == translate('qc.cancel', 'zh')
            assert dialog.textValue() == 'A {name}'
            combo = dialog.findChild(QComboBox)
            assert combo is not None
            combo.setCurrentIndex(1)
            dialog.accept()
        assert run(input_check, lambda: localized_text_input(host, 'title', 'prompt', 'zh', items=['A {name}', 'B 你好'])) == ('B 你好', True)

        def question_check(dialog):
            assert dialog.button(QMessageBox.StandardButton.No).text() == translate('qc.no', 'zh')
            assert dialog.defaultButton() == dialog.button(QMessageBox.StandardButton.No)
            assert dialog.text() == '<b>{name}</b>'
            dialog.button(QMessageBox.StandardButton.No).click()
        assert run(question_check, lambda: localized_question(host, 'title', '<b>{name}</b>', 'zh')) is False

        def warning_check(dialog):
            assert dialog.button(QMessageBox.StandardButton.Ok).text() == translate('dialog.ok', 'zh')
            dialog.button(QMessageBox.StandardButton.Ok).click()
        run(warning_check, lambda: localized_warning(host, 'title', 'warning', 'zh'))

        profile = normalize_profile({'name': 'My {name}', 'title': 'Shell title', 'working_directory': '', 'shell_type': 'bash', 'terminal_engine': 'pty', 'terminal_view_mode': 'real', 'startup_command': 'echo ${HOME}'})
        def editor_check(dialog):
            assert dialog.windowTitle() == translate('profiles.edit', 'zh')
            assert translate('profile_dialog.folder', 'zh') in [label.text() for label in dialog.findChildren(QLabel)]
            assert any(combo.currentData() == 'real' for combo in dialog.findChildren(QComboBox))
            dialog.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Save).click()
        assert run(editor_check, lambda: TerminalWindow.profile_editor_dialog(host, profile, editing=True)) == profile
    finally:
        dispose_widget(host)
        collect_test_objects()
