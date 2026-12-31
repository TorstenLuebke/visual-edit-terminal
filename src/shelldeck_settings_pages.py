"""Direct settings forms for the standalone window; existing stores remain authoritative."""
from pathlib import Path

from PySide6.QtGui import QFont
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QFileDialog,
                               QFontDialog, QFormLayout, QHBoxLayout, QLabel,
                               QLineEdit, QPushButton, QSpinBox, QWidget)

from shelldeck_i18n import LANGUAGES, translate
from shelldeck_i18n_dialogs import localize_standard_dialog
from shelldeck_rtl import keep_technical_ltr
from shelldeck_tab_activity import tab_activity_enabled
from shelldeck_quick_commands import save_quick_commands
from shelldeck_quick_appearance_ui import ColorChoice
from shelldeck_quick_appearance import SIDES
from shelldeck_scrollback import (MIN_SCROLLBACK_BLOCKS, MAX_SCROLLBACK_BLOCKS,
    MIN_VT_SCROLLBACK_LINES, MAX_VT_SCROLLBACK_LINES,
    normalize_scrollback_blocks, normalize_vt_scrollback_lines)


class SettingsForms:
    def __init__(self, owner):
        self.owner = owner
        self.language = owner.ui_language

    def label(self, key):
        return translate(key, self.language).replace('&', '')

    def categories(self):
        o = self.owner
        a = o._settings_actions
        # Stable category keys are independent of labels and search results.
        return [
            ('general', self.label('center.general'), [
                (self.label('menu.language'), self.language_form),
                (a['command'].text(), self.command_form),
                (a['folder'].text(), self.folder_form)]),
            ('appearance', self.label('center.appearance'), [
                (a['font'].text(), self.font_form),
                (a['color'].text() + ' / ' + a['theme'].text(), self.theme_form),
                (a['zoom'].text(), lambda page: o.show_terminal_zoom_dialog(page=page))]),
            ('terminal', self.label('settings.defaults'), [
                (a['defaults'].text(), lambda page: o.show_personal_defaults_dialog(page=page)),
                (a['pre'].text(), lambda page: o.show_pre_command_settings_dialog(page=page)),
                (a['history'].text() + ' / ' + a['scrollback'].text() + ' / ' + a['vt_scrollback'].text(), self.history_form)]),
            ('current', self.label('settings.current'), [
                (a['shell'].text() + ' / ' + a['engine'].text(), self.current_form)]),
            ('tabs', self.label('center.tabs'), [
                (self.label('tabwatch.preview'), self.tabs_form)]),
            ('quick', self.label('view.quick'), [
                (self.label('view.manage'), self.quick_manager),
                (self.label('view.quick_show'), self.quick_form)]),
            ('keys', self.label('keys.title'), [
                (self.label('keys.title'), lambda page: o.shortcut_manager.show_dialog(page=page))]),
            ('profiles', self.label('menu.profiles'), [
                (self.label('menu.profiles'), self.profiles_form)]),
            ('workspaces', self.label('menu.workspaces'), [
                (self.label('menu.workspaces'), self.workspaces_form)]),
            ('ai', self.label('menu.ai'), [
                (self.label('menu.ai'), self.ai_form)]),
            ('system', self.label('settings.integration'), [
                (a['integration'].text(), lambda page: o.show_system_integration_dialog(page=page)),
                (a['packages'].text(), lambda page: self.operations(page, [(a['packages'].text(), o.install_missing_backend_package)]))]),
        ]

    @staticmethod
    def form(page):
        layout = QFormLayout(page)
        layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        layout.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        return layout

    @staticmethod
    def combo(page, entries, value):
        combo = QComboBox(page)
        for identifier, text in entries:
            combo.addItem(text, identifier)
        combo.setCurrentIndex(max(0, combo.findData(value)))
        return combo

    @staticmethod
    def check(page, value):
        check = QCheckBox(page)
        check.setChecked(bool(value))
        return check

    @staticmethod
    def spin(page, value, low, high, step):
        field = QSpinBox(page)
        field.setRange(low, high)
        field.setSingleStep(step)
        field.setValue(value)
        return field

    @staticmethod
    def row(layout, text, field):
        label = QLabel(text)
        label.setWordWrap(True)
        label.setBuddy(field)
        layout.addRow(label, field)

    def operations(self, page, entries, layout=None):
        if layout is None:
            layout = self.form(page)
        for title, callback in entries:
            button = QPushButton(title.replace('&', ''), page)
            button.setAutoDefault(False)
            button.clicked.connect(lambda checked=False, cb=callback: cb())
            layout.addRow(button)
        return layout

    def language_form(self, page):
        o = self.owner
        field = self.combo(page, LANGUAGES.items(), o.ui_language)
        self.row(self.form(page), self.label('menu.language'), field)
        def save():
            o.change_ui_language(field.currentData())
            return o.ui_language == field.currentData()
        page.register(save, field.currentData, priority=100)

    def command_form(self, page):
        o = self.owner
        field = QLineEdit(o.default_command, page)
        keep_technical_ltr(field)
        self.row(self.form(page), self.label('settings_dialog.startup_prompt'), field)
        def save():
            o.default_command = field.text().strip()
            return o.save_settings()
        page.register(save, field.text)

    def folder_form(self, page):
        o = self.owner
        row = QWidget(page)
        line = QHBoxLayout(row)
        line.setContentsMargins(0, 0, 0, 0)
        field = QLineEdit(o.default_start_directory, row)
        field.setReadOnly(True)
        keep_technical_ltr(field)
        choose = QPushButton(self.label('settings.start_folder'), row)
        reset = QPushButton(self.label('settings.reset_folder'), row)
        def browse():
            directory = QFileDialog.getExistingDirectory(page, self.label('settings_dialog.folder_title'),
                field.text() or str(Path.home()), QFileDialog.Option.ShowDirsOnly)
            if directory:
                field.setText(directory)
        choose.clicked.connect(browse)
        reset.clicked.connect(field.clear)
        for widget in (field, choose, reset):
            line.addWidget(widget)
        self.form(page).addRow(row)
        def save():
            if field.text():
                o.set_default_start_directory(field.text())
            else:
                o.clear_default_start_directory()
        page.register(save, field.text)

    def font_form(self, page):
        o = self.owner
        draft = QFont(o.terminal_font)
        choose = QPushButton(page)
        def display():
            choose.setText(f'{draft.family()} · {draft.pointSizeF():g}')
        def pick():
            nonlocal draft
            dialog = QFontDialog(draft, page)
            dialog.setOption(QFontDialog.FontDialogOption.DontUseNativeDialog, True)
            dialog.setWindowTitle(self.label('settings_dialog.font_title'))
            localize_standard_dialog(dialog, 'QFontDialog', self.language)
            try:
                if dialog.exec() == QDialog.DialogCode.Accepted:
                    draft = dialog.selectedFont()
                    display()
            finally:
                dialog.deleteLater()
        choose.clicked.connect(pick)
        display()
        self.form(page).addRow(choose)
        def save():
            o.terminal_font = QFont(draft)
            for _, _, tab in o.all_terminal_tabs():
                tab.set_terminal_font(o.terminal_font)
            return o.save_settings()
        page.register(save, lambda: draft.toString())

    def theme_form(self, page):
        self.owner.show_theme_dialog(page=page)
        # Reset is staged in the same form; the existing theme editor owns it.

    def history_form(self, page):
        o = self.owner
        layout = self.form(page)
        history = self.spin(page, o.max_history_size, 1, 10000, 1)
        classic = self.spin(page, normalize_scrollback_blocks(o.scrollback_blocks), MIN_SCROLLBACK_BLOCKS, MAX_SCROLLBACK_BLOCKS, 1000)
        vt = self.spin(page, normalize_vt_scrollback_lines(o.vt_scrollback_lines), MIN_VT_SCROLLBACK_LINES, MAX_VT_SCROLLBACK_LINES, 100)
        self.row(layout, self.label('settings_dialog.history_limit'), history)
        self.row(layout, self.label('settings_dialog.classic_limit'), classic)
        self.row(layout, self.label('settings_dialog.vt_limit'), vt)
        def save_history():
            o.max_history_size = history.value()
            o.history = o.history[-o.max_history_size:]
            for _, _, tab in o.all_terminal_tabs():
                tab.command_history = tab.command_history[-o.max_history_size:]
            o.save_history()
            return o.save_settings()
        def save_classic():
            o.scrollback_blocks = normalize_scrollback_blocks(classic.value())
            for _, _, tab in o.all_terminal_tabs():
                tab.set_scrollback_blocks(o.scrollback_blocks)
            return o.save_settings()
        def save_vt():
            o.vt_scrollback_lines = normalize_vt_scrollback_lines(vt.value())
            for _, _, tab in o.all_terminal_tabs():
                grid = getattr(tab, 'terminal_grid', None)
                if grid is not None:
                    grid.set_history_lines(o.vt_scrollback_lines)
            return o.save_settings()
        page.register(save_history, history.value)
        page.register(save_classic, classic.value)
        page.register(save_vt, vt.value)

    def current_form(self, page):
        o = self.owner
        layout = self.form(page)
        # Restart-sensitive changes are explicit operations, not batch-applied.
        controls = []
        def sync():
            o.update_view_menu_state()
            for action, check in controls:
                check.setChecked(action.isChecked())
                check.setEnabled(action.isEnabled())
        def invoke(action):
            action.trigger()
            sync()
        def operation(callback):
            callback()
            sync()
        self.operations(page, [(o._settings_actions['shell'].text(), lambda: operation(o.select_shell)),
                               (o._settings_actions['engine'].text(), lambda: operation(o.select_terminal_engine))], layout)
        for action in (o.pure_terminal_view_action, o.real_terminal_view_action,
                       o.command_task_panel_action, o.command_task_expand_action):
            check = self.check(page, action.isChecked())
            check.setEnabled(action.isEnabled())
            self.row(layout, action.text().replace('&', ''), check)
            controls.append((action, check))
            check.clicked.connect(lambda checked=False, a=action: invoke(a))
        tab = o.current_terminal()
        if tab is not None:
            activity = self.check(page, tab_activity_enabled(tab))
            self.row(layout, self.label('tabwatch.activity'), activity)
            activity.clicked.connect(lambda checked: o.tab_monitor.set_tab_activity(tab, checked))

    def tabs_form(self, page):
        o = self.owner
        monitor = o.tab_monitor
        layout = self.form(page)
        enabled = self.check(page, monitor.prefs['preview'])
        colors = self.check(page, monitor.prefs['preview_colors'])
        colors.setEnabled(enabled.isChecked())
        enabled.toggled.connect(colors.setEnabled)
        self.row(layout, self.label('tabwatch.preview'), enabled)
        self.row(layout, self.label('tabwatch.preview_colors'), colors)
        def save():
            monitor.set_preferences({'preview': enabled.isChecked(), 'preview_colors': colors.isChecked()})
            return o.save_settings()
        page.register(save, lambda: (enabled.isChecked(), colors.isChecked()))

    def quick_manager(self, page):
        from shelldeck_settings_center import QuickCommandManager
        from PySide6.QtWidgets import QVBoxLayout
        layout = QVBoxLayout(page)
        manager = QuickCommandManager(self.owner, parent=page)
        manager.setMinimumHeight(365)
        layout.addWidget(manager)

    def quick_form(self, page):
        o = self.owner
        layout = self.form(page)
        dock = o.quick_commands_dock
        visible = self.check(page, o.quick_commands_data['visible'])
        pinned = self.check(page, dock._pinned)
        compact = self.check(page, dock._compact)
        side = self.combo(page, [(name, self.label('view.' + name)) for name in SIDES], o.quick_commands_data['side'])
        self.row(layout, self.label('view.quick_show'), visible)
        self.row(layout, self.label('view.quick_pin'), pinned)
        self.row(layout, self.label('view.compact'), compact)
        self.row(layout, self.label('view.position'), side)
        bar_color = ColorChoice(o.quick_commands_data.get('bar_color'), self.language, page)
        self.row(layout, self.label('qa.bar_color'), bar_color)
        grouped = self.check(page, o.quick_commands_data.get('grouped_view'))
        automatic = self.check(page, o.quick_commands_data.get('auto_project_groups'))
        self.row(layout, self.label('qg.grouped'), grouped)
        self.row(layout, self.label('qg.automatic'), automatic)
        def save_groups():
            candidate = {**o.quick_commands_data, 'grouped_view': grouped.isChecked(),
                         'auto_project_groups': automatic.isChecked(), 'bar_color': bar_color.value}
            try:
                save_quick_commands(o.quick_commands_store_file, candidate)
            except OSError:
                return False
            o.quick_commands_data = candidate
            o.refresh_quick_commands()
            return True
        page.register(save_groups, lambda: (grouped.isChecked(), automatic.isChecked(), bar_color.value))
        for field, setter in ((visible, o.set_quick_commands_visible), (pinned, o.pin_quick_commands), (compact, o.set_quick_commands_compact)):
            page.register(lambda f=field, cb=setter: cb(f.isChecked()), field.isChecked)
        page.register(lambda: o.set_quick_commands_side(side.currentData()), side.currentData)

    def profiles_form(self, page):
        o = self.owner
        layout = self.form(page)
        carry = self.check(page, o.carry_over_profiles_on_exit)
        self.row(layout, self.label('settings.carry_profiles'), carry)
        page.register(lambda: o.set_carry_over_profiles_on_exit(carry.isChecked()), carry.isChecked)
        self.operations(page, [(self.label('profiles.save'), o.save_current_tab_as_profile),
                               (self.label('profiles.edit'), o.edit_profile_dialog),
                               (self.label('profiles.delete'), o.delete_profile_dialog)], layout)

    def workspaces_form(self, page):
        o = self.owner
        layout = self.form(page)
        carry = self.check(page, o.carry_over_workspaces_on_exit)
        self.row(layout, self.label('settings.carry_workspaces'), carry)
        page.register(lambda: o.set_carry_over_workspaces_on_exit(carry.isChecked()), carry.isChecked)
        self.operations(page, [(self.label('workspaces.save'), o.save_current_workspace),
                               (self.label('workspaces.delete'), o.delete_workspace_dialog)], layout)

    def ai_form(self, page):
        o = self.owner
        enabled = self.check(page, o.ai_features_enabled)
        self.row(self.form(page), self.label('settings.ai'), enabled)
        page.register(lambda: o.set_ai_features_enabled(enabled.isChecked()), enabled.isChecked)
