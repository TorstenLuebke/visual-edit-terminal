"""Profile storage regression and optional offscreen dialog tests."""
import ast
from pathlib import Path
import os
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from shelldeck_i18n import translate
from shelldeck_profiles import normalize_profile, normalize_profiles, profile_from_tab
from shelldeck_workspaces import normalize_workspaces

# Extract the exact production methods for the tests that don't need Qt.
# This keeps profile storage tests runnable on minimal build machines.
source = Path(__file__).with_name('main.py')
cls = next(n for n in ast.parse(source.read_text(encoding='utf-8')).body
           if isinstance(n, ast.ClassDef) and n.name == 'TerminalWindow')
namespace = dict(translate=translate, normalize_profile=normalize_profile, normalize_profiles=normalize_profiles,
                 normalize_workspaces=normalize_workspaces, profile_from_tab=profile_from_tab)
methods = [n for n in cls.body if isinstance(n, ast.FunctionDef)
           and n.name == 'store_edited_profile']
exec(compile(ast.Module(body=methods, type_ignores=[]), str(source), 'exec'), namespace)


class StoreHost:
    store_edited_profile = namespace['store_edited_profile']

    def __init__(self):
        self.tab_profiles = normalize_profiles([{'name': 'VisualEdit', 'working_directory': '/visual'},
                                               {'name': 'GitDesk', 'working_directory': '/old'}])
        self.workspaces = normalize_workspaces([{'name': 'Development', 'tabs': [
            {'title': 'GitDesk', 'source_profile_name': 'GitDesk', 'working_directory': '/old'}]}])
        self.tab = SimpleNamespace(source_profile_name='GitDesk')
        self.save_ok = True
        self.menu_rebuilt = False
        self.workspace_saved = False
        self.status = ''

    def all_terminal_tabs(self):
        return [(None, 0, self.tab)]

    def save_settings(self):
        return self.save_ok

    def rebuild_profiles_menu(self):
        self.menu_rebuilt = True

    def save_persistent_workspaces(self):
        self.workspace_saved = True
        return True

    def show_status(self, text):
        self.status = text


class ProfileStorageTests(unittest.TestCase):
    def test_tab_snapshot_uses_refreshed_directory_and_title(self):
        tab = SimpleNamespace(custom_title='GitDesk', title='Bash', shell_type='bash',
                              current_working_directory='/visual',
                              refresh_current_working_directory=lambda: '/gitdesk')
        profile = profile_from_tab(tab)
        self.assertEqual(profile['name'], 'GitDesk')
        self.assertEqual(profile['working_directory'], '/gitdesk')

    def test_replacing_profile_preserves_other_profile_and_position(self):
        host = StoreHost()
        original = host.tab_profiles[0].copy()
        host.store_edited_profile(normalize_profile({'name': 'GitDesk', 'working_directory': '/gitdesk'}))
        self.assertEqual(host.tab_profiles[0], original)
        self.assertEqual(host.tab_profiles[1]['working_directory'], '/gitdesk')
        self.assertTrue(host.menu_rebuilt)
        self.assertFalse(host.workspace_saved)

    def test_rename_keeps_source_links_without_changing_workspace_path(self):
        host = StoreHost()
        host.store_edited_profile(normalize_profile({'name': 'GitDesk Neu', 'working_directory': '/gitdesk'}),
                                  previous_name='GitDesk')
        self.assertEqual([p['name'] for p in host.tab_profiles], ['VisualEdit', 'GitDesk Neu'])
        self.assertEqual(host.tab.source_profile_name, 'GitDesk Neu')
        self.assertEqual(host.workspaces[0]['tabs'][0]['source_profile_name'], 'GitDesk Neu')
        self.assertEqual(host.workspaces[0]['tabs'][0]['working_directory'], '/old')
        self.assertTrue(host.workspace_saved)

    def test_failed_save_restores_profiles_and_source_links(self):
        host = StoreHost()
        original, workspaces = host.tab_profiles, host.workspaces
        host.save_ok = False
        host.store_edited_profile(normalize_profile({'name': 'GitDesk Neu'}), previous_name='GitDesk')
        self.assertIs(host.tab_profiles, original)
        self.assertIs(host.workspaces, workspaces)
        self.assertEqual(host.tab.source_profile_name, 'GitDesk')
        self.assertFalse(host.menu_rebuilt)
        self.assertFalse(host.workspace_saved)


try:
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
    from PySide6.QtWidgets import QApplication, QMainWindow, QComboBox, QLineEdit, QDialogButtonBox, QMessageBox
    from PySide6.QtCore import QTimer
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
except ImportError:
    QApplication = None


@unittest.skipIf(QApplication is None, 'PySide6 is not installed')
class ProfileDialogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from main import TerminalWindow
        cls.app = get_test_application()

        class Host(QMainWindow):
            profile_editor_dialog = TerminalWindow.profile_editor_dialog
            ai_features_enabled = False

            def available_shell_backends(self):
                return [{'id': 'bash', 'label': 'Bash'}]

            def shell_backend_label(self, name):
                return name

        cls.Host = Host

    def setUp(self):
        self.host = self.Host()
        self.host.tab_profiles = normalize_profiles([{'name': 'VisualEdit'}, {'name': 'GitDesk'}])
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.addCleanup(self.dispose_host)
        self.profile = normalize_profile({'name': 'GitDesk', 'title': 'GitDesk', 'shell_type': 'bash',
                                          'working_directory': self.tmp.name, 'terminal_engine': 'pty',
                                          'terminal_view_mode': 'real', 'startup_command': 'pwd'})

    def dispose_host(self):
        dispose_widget(self.host)
        self.host = None
        collect_test_objects()

    def run_dialog(self, callback, *, editing=False):
        errors = []
        def inspect():
            dialog = self.app.activeModalWidget()
            try:
                self.assertIsNotNone(dialog)
                callback(dialog)
            except BaseException as exc:
                errors.append(exc)
                if dialog is not None:
                    dialog.reject()
        QTimer.singleShot(0, inspect)
        result = self.host.profile_editor_dialog(self.profile, editing=editing)
        if errors:
            raise errors[0]
        return result

    def test_active_tab_name_not_first_profile_and_cancel(self):
        def inspect(dialog):
            name = next(w for w in dialog.findChildren(QComboBox) if w.isEditable())
            self.assertEqual(name.itemText(0), 'VisualEdit')
            self.assertEqual(name.currentText(), 'GitDesk')
            dialog.reject()
        self.assertIsNone(self.run_dialog(inspect))

    def test_edit_existing_profile_preserves_fields(self):
        def inspect(dialog):
            name = next(w for w in dialog.findChildren(QComboBox) if w.isEditable())
            name.setEditText('GitDesk Neu')
            dialog.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Save).click()
        result = self.run_dialog(inspect, editing=True)
        self.assertEqual(result, {**self.profile, 'name': 'GitDesk Neu'})

    def test_overwrite_requires_confirmation(self):
        def inspect(dialog):
            with patch('main.localized_question', return_value=False) as confirm:
                dialog.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Save).click()
                confirm.assert_called_once()
                self.assertTrue(dialog.isVisible())
            dialog.reject()
        self.assertIsNone(self.run_dialog(inspect))


if __name__ == '__main__':
    unittest.main()
