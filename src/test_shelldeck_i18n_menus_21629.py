"""Exercise real menu-building methods without starting a terminal process."""
from copy import deepcopy
from string import Formatter
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate, update_labels
from shelldeck_i18n_menus import MENU_KEYS, MENU_ROWS
from shelldeck_profiles import normalize_profile, profile_display_label
from shelldeck_workspaces import normalize_workspaces, workspace_display_label
from test_shelldeck_i18n_21628 import _method


class Action:
    def __init__(self, text, parent):
        self.text = text
        self.parent = parent
        self.triggered = SimpleNamespace(connect=self.connect)
        self.enabled = True
        self.tooltip = None

    def connect(self, callback):
        self.callback = callback

    def menu(self):
        return None

    def setEnabled(self, enabled):
        self.enabled = enabled

    def setToolTip(self, text):
        self.tooltip = text


class Menu:
    def __init__(self, title=''):
        self.title = title
        self.items = []

    def clear(self):
        self.items.clear()

    def actions(self):
        return self.items

    def addAction(self, action):
        assert action.parent is self
        self.items.append(action)

    def addSeparator(self):
        self.items.append(Action('', self))

    def menu(self):
        return self

    def deleteLater(self):
        self.disposed = True

    def addMenu(self, title):
        menu = Menu(title)
        self.items.append(menu)
        return menu

    def setToolTipsVisible(self, enabled):
        pass

    def setToolTip(self, text):
        self.tooltip = text


METHODS = ('rebuild_saved_paths_menu', 'rebuild_profiles_menu',
           'rebuild_workspaces_menu', 'rebuild_new_backend_tab_menu')
CALLBACKS = ('save_current_path', 'save_manual_path', 'delete_saved_path',
             'clear_default_start_directory', 'open_saved_path', 'open_saved_path_in_new_tab',
             'set_default_start_directory', 'save_current_tab_as_profile', 'open_profile_dialog',
             'edit_profile_dialog', 'delete_profile_dialog', 'open_profile_in_new_tab',
             'save_current_workspace', 'load_workspace_dialog', 'delete_workspace_dialog',
             'load_workspace', 'new_tab_with_backend')


def make_window(code, action_type=Action, menu_type=Menu):
    fake = SimpleNamespace(ui_language=code, paths_menu=menu_type(), profiles_menu=menu_type(),
                           workspaces_menu=menu_type(), new_backend_tab_menu=menu_type(),
                           saved_paths=[], tab_profiles=[], workspaces=[], default_start_directory='',
                           available_shell_backends=lambda: [{'id': 'bash', 'label': 'Bash'}],
                           shell_backend_icon=lambda _: '', shell_backend_label=lambda name: name)
    for name in CALLBACKS:
        setattr(fake, name, Mock())
    namespace = dict(QAction=action_type, translate=translate, normalize_profile=normalize_profile,
                     profile_display_label=profile_display_label, normalize_workspaces=normalize_workspaces,
                     workspace_display_label=workspace_display_label)
    for name in METHODS:
        method = _method(name, namespace)
        setattr(fake, name, lambda method=method: method(fake))
    return fake


def build(fake):
    for name in METHODS:
        getattr(fake, name)()


def populate(fake):
    # Names deliberately coincide with UI source labels: never translate user data.
    fake.saved_paths = [{'name': 'Profil bearbeiten', 'path': '/tmp/Projekt {path}/你好'}]
    fake.default_start_directory = fake.saved_paths[0]['path']
    fake.tab_profiles = [{'name': 'Profil bearbeiten', 'shell_type': 'bash',
                          'working_directory': fake.default_start_directory,
                          'startup_command': 'echo test'}]
    fake.workspaces = [{'name': 'Workspace laden', 'tabs': [{'shell_type': 'bash'}]}]


def test_catalog_placeholders_and_help():
    assert set(MENU_ROWS) == set(LANGUAGES)
    assert len(MENU_KEYS) == len(set(MENU_KEYS)) == 45
    for code, values in MENU_ROWS.items():
        assert len(values) == len(MENU_KEYS)
        for key, text, base in zip(MENU_KEYS, values, MENU_ROWS['de']):
            assert text.strip()
            assert [v[1] for v in Formatter().parse(text) if v[1] is not None] == [
                v[1] for v in Formatter().parse(base) if v[1] is not None], (code, key)
        assert values[MENU_KEYS.index('help.menu_update')] in CATALOGS[code]['help.language_body']
    assert translate('profiles.edit', 'en') == 'Edit profile'
    assert translate('profiles.edit', 'zh') == '编辑配置文件'
    assert translate('settings.defaults', 'fa') == 'تنظیمات پیش‌فرض'


@pytest.mark.parametrize('code', LANGUAGES)
def test_empty_and_populated_dynamic_menus(code):
    fake = make_window(code)
    build(fake)
    for menu, key in [(fake.paths_menu, 'paths.empty'), (fake.profiles_menu, 'profiles.empty'),
                      (fake.workspaces_menu, 'workspaces.empty')]:
        assert menu.items[-1].text == translate(key, code)
        assert not menu.items[-1].enabled
    assert not fake.profiles_menu.items[1].enabled
    fake.available_shell_backends = lambda: []
    fake.rebuild_new_backend_tab_menu()
    assert fake.new_backend_tab_menu.items[0].text == translate('file.no_backends', code)
    assert not fake.new_backend_tab_menu.items[0].enabled
    fake.available_shell_backends = lambda: [{'id': 'bash', 'label': 'Bash'}]
    populate(fake)
    data = deepcopy((fake.saved_paths, fake.tab_profiles, fake.workspaces))
    build(fake)
    assert fake.paths_menu.items[0].text == translate('paths.save', code)
    assert fake.paths_menu.items[5].text == translate('paths.default', code).format(path=fake.default_start_directory)
    submenu = fake.paths_menu.items[-1]
    assert submenu.title == 'Profil bearbeiten'
    assert submenu.items[0].text == translate('paths.open_current', code)
    assert submenu.items[2].title == translate('paths.open_backend', code)
    submenu.items[2].items[0].callback(False)
    fake.open_saved_path_in_new_tab.assert_called_once_with(fake.default_start_directory, shell_type='bash')
    assert fake.profiles_menu.items[2].text == translate('profiles.edit', code)
    assert fake.profiles_menu.items[2].enabled
    assert fake.profiles_menu.items[-1].text == profile_display_label(fake.tab_profiles[0], startup_label=translate('profiles.startup', code))
    fake.profiles_menu.items[2].callback()
    fake.edit_profile_dialog.assert_called_once_with()
    assert fake.workspaces_menu.items[-1].text == 'Workspace laden (' + translate('workspaces.tab_count', code).format(count=1) + ')'
    assert data == (fake.saved_paths, fake.tab_profiles, fake.workspaces)
    assert fake.new_backend_tab_menu.items[0].text == 'Bash'


def test_live_refresh_rebuilds_only_initialized_menus():
    fake = make_window('de')
    populate(fake)
    fake._language_targets = (('settings.defaults', Mock()),)
    fake.language_actions = {code: Mock() for code in LANGUAGES}
    fake._help_window = Mock()
    fake.rebuild_move_view_menu = Mock()
    refresh = _method('refresh_language_labels', dict(update_labels=update_labels, translate=translate))
    refresh(fake)
    assert not fake.paths_menu.items
    fake.rebuild_move_view_menu.assert_not_called()
    fake._localized_menus_ready = True
    previous_submenu = None
    for code in ('en', 'ar', 'zh', 'de'):
        fake.ui_language = code
        refresh(fake)
        assert fake.profiles_menu.items[2].text == translate('profiles.edit', code)
        assert fake.paths_menu.items[-1].title == 'Profil bearbeiten'
        if previous_submenu is not None:
            assert previous_submenu.disposed
        previous_submenu = fake.paths_menu.items[-1]
        assert len(fake.profiles_menu.items) == 6
        fake.language_actions[code].setChecked.assert_called_with(True)
        fake._help_window.set_ui_language.assert_called_with(code)
    assert fake.rebuild_move_view_menu.call_count == 4


def test_real_qt_menu_rebuild_and_trigger():
    pytest.importorskip('PySide6')
    from PySide6.QtGui import QAction
    from PySide6.QtWidgets import QWidget, QMenu
    from shelldeck_test_qt import (get_test_application, dispose_widget,
                                  flush_deferred_deletes, collect_test_objects)
    get_test_application()
    root = QWidget()
    try:
        fake = make_window('de', QAction, lambda: QMenu(root))
        populate(fake)
        for code in LANGUAGES:
            fake.ui_language = code
            build(fake)
            assert fake.profiles_menu.actions()[2].text() == translate('profiles.edit', code)
            assert fake.paths_menu.actions()[-1].menu().title() == 'Profil bearbeiten'
            assert len(fake.profiles_menu.actions()) == 6
        fake.profiles_menu.actions()[2].trigger()
        assert fake.edit_profile_dialog.call_count == 1
        assert fake.edit_profile_dialog.call_args.args in ((), (False,))
        flush_deferred_deletes()
        assert len(fake.paths_menu.findChildren(QMenu)) == 2
        # No accumulation of actions from earlier language switches.
        assert len(fake.profiles_menu.findChildren(QAction)) <= 7
    finally:
        dispose_widget(root)
        fake = None
        collect_test_objects()
