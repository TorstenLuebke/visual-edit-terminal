"""One settings window with lazy, direct forms and explicit apply boundaries."""
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                               QListWidget, QListWidgetItem, QLineEdit,
                               QDialogButtonBox, QPushButton, QAbstractItemView,
                               QComboBox, QCheckBox, QSplitter, QScrollArea, QStackedWidget, QGroupBox, QWidget)

from shelldeck_i18n import translate
from shelldeck_i18n_dialogs import localized_text_input, localized_warning, localized_question
from copy import deepcopy
from shelldeck_quick_autogroup import undo_candidate
from shelldeck_rtl import apply_ui_direction
from shelldeck_quick_groups import (managed_group_names, matching_commands,
    add_managed_group, assign_group, move_group, ordered_group_sections, group_name)
from shelldeck_quick_commands import save_quick_commands
from shelldeck_quick_appearance_ui import paint_item, edit_appearance, AppearanceDelegate
from shelldeck_quick_appearance import item_caption, effective_colors, automatic_colors


class SettingsSection(QWidget):
    """Embedded form host. Existing standalone builders need no nested event loop."""
    def __init__(self, parent):
        super().__init__(parent)
        self.edits = []

    def register(self, commit, state, *, priority=0):
        self.edits.append([priority, commit, state, state()])

    # Original dialog buttons are hidden when a form is embedded. The outer
    # dialog exclusively owns accept/reject, including Escape and window close.
    def accept(self):
        pass

    def reject(self):
        pass


class SettingsCenter(QDialog):
    """Category pages remain mounted while editing, but are constructed on demand."""
    def __init__(self, owner, categories=None, selected=0):
        super().__init__(owner)
        self.owner = owner
        self._custom_categories = categories
        self.language = owner.ui_language
        self.setWindowTitle(translate('menu.settings', self.language).replace('&', ''))
        self.resize(1060, 720)
        layout = QVBoxLayout(self)
        self.info = QLabel(self)
        self.info.setWordWrap(True)
        layout.addWidget(self.info)
        self.search = QLineEdit(self)
        layout.addWidget(self.search)
        split = QSplitter(self)
        self.navigation = QListWidget(split)
        self.navigation.setMinimumWidth(150)
        self.stack = QStackedWidget(split)
        split.addWidget(self.navigation)
        split.addWidget(self.stack)
        split.setSizes([230, 810])
        layout.addWidget(split, 1)
        self.error = QLabel(self)
        self.error.setWordWrap(True)
        layout.addWidget(self.error)
        self.footer = QDialogButtonBox(QDialogButtonBox.StandardButton.Apply |
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, self)
        self.footer.button(QDialogButtonBox.StandardButton.Apply).clicked.connect(self.apply_changes)
        self.footer.accepted.connect(self.accept)
        self.footer.rejected.connect(self.reject)
        layout.addWidget(self.footer)
        self.pages = {}
        self.categories = []
        self.navigation.currentItemChanged.connect(self.show_page)
        self.search.textChanged.connect(self.filter_categories)
        self.rebuild(selected)

    def selected_key(self):
        item = self.navigation.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def rebuild(self, selected):
        if self.language != self.owner.ui_language:
            self.search.blockSignals(True)
            self.search.clear()
            self.search.blockSignals(False)
        self.language = self.owner.ui_language
        apply_ui_direction(self, self.language)
        self.setWindowTitle(translate('menu.settings', self.language).replace('&', ''))
        self.info.setText(translate('center.info', self.language))
        self.search.setPlaceholderText(translate('qg.search', self.language))
        self.footer.button(QDialogButtonBox.StandardButton.Apply).setText(translate('center.apply', self.language))
        self.footer.button(QDialogButtonBox.StandardButton.Ok).setText(translate('dialog.ok', self.language))
        self.footer.button(QDialogButtonBox.StandardButton.Cancel).setText(translate('qc.cancel', self.language))
        self.navigation.blockSignals(True)
        self.navigation.clear()
        for scroll, _ in self.pages.values():
            self.stack.removeWidget(scroll)
            scroll.deleteLater()
        self.pages.clear()
        if self._custom_categories is None:
            from shelldeck_settings_pages import SettingsForms
            self.categories = SettingsForms(self.owner).categories()
        else:
            self.categories = self._custom_categories
        if isinstance(selected, int):
            selected = self.categories[max(0, min(selected, len(self.categories)-1))][0]
        for key, title, _ in self.categories:
            item = QListWidgetItem(title)
            item.setData(Qt.ItemDataRole.UserRole, key)
            self.navigation.addItem(item)
            if key == selected:
                self.navigation.setCurrentItem(item)
        if self.navigation.currentRow() < 0 and self.navigation.count():
            self.navigation.setCurrentRow(0)
        self.navigation.blockSignals(False)
        self.filter_categories()

    def filter_categories(self, *_):
        needle = self.search.text().strip().casefold()
        first = None
        for index, (_, title, entries) in enumerate(self.categories):
            item = self.navigation.item(index)
            matches = not needle or needle in ' '.join([title, *(label for label, _ in entries)]).casefold()
            item.setHidden(not matches)
            if matches and first is None:
                first = item
        current = self.navigation.currentItem()
        if current is None or current.isHidden():
            if first is None:
                self.navigation.setCurrentRow(-1)
            else:
                self.navigation.setCurrentItem(first)
        self.show_page()

    def show_page(self, *_):
        key = self.selected_key()
        if key is None or self.navigation.currentItem().isHidden():
            self.stack.hide()
            return
        self.stack.show()
        if key not in self.pages:
            entries = next(entries for name, _, entries in self.categories if name == key)
            scroll = QScrollArea(self.stack)
            scroll.setWidgetResizable(True)
            body = QWidget(scroll)
            layout = QVBoxLayout(body)
            sections = []
            for title, build in entries:
                group = QGroupBox(title.replace('&', ''), body)
                inner = QVBoxLayout(group)
                page = SettingsSection(group)
                build(page)
                inner.addWidget(page)
                layout.addWidget(group)
                sections.append(page)
            layout.addStretch(1)
            scroll.setWidget(body)
            self.pages[key] = (scroll, sections)
            self.stack.addWidget(scroll)
        self.stack.setCurrentWidget(self.pages[key][0])

    def apply_changes(self):
        pending = []
        for key, (_, sections) in self.pages.items():
            for section in sections:
                for edit in section.edits:
                    if edit[2]() != edit[3]:
                        pending.append((key, edit))
        self.error.clear()
        # Apply language last: it rebuilds the original menu actions and labels.
        for key, edit in sorted(pending, key=lambda pair: pair[1][0]):
            if edit[1]() is False:
                self.search.clear()
                for index, (name, _, _) in enumerate(self.categories):
                    if name == key:
                        self.navigation.setCurrentRow(index)
                        break
                self.error.setText(translate('center.apply_failed', self.language))
                return False
            edit[3] = edit[2]()
        if pending:
            selected = self.selected_key()
            self.rebuild(selected)
        return True

    def accept(self):
        if self.apply_changes():
            super().accept()


class QuickCommandManager(QDialog):
    """Organize all commands, independent of the dock's current project/filter.

    Existing edit/add/import/export dialogs handle individual commands. Group
    membership/order operations use the same persistent store, atomically.
    No command execution is connected to this dialog.
    """
    def __init__(self, owner, *, parent=None):
        super().__init__(owner if parent is None else parent)
        self._embedded = parent is not None
        if self._embedded:
            self.setWindowFlags(Qt.WindowType.Widget)
        self.owner = owner
        self.language = owner.ui_language
        language = self.language
        apply_ui_direction(self, language)
        self.setWindowTitle(translate('view.manage', language))
        if parent is None:
            self.resize(950, 570)
        layout = QVBoxLayout(self)
        self.search = QLineEdit(self)
        self.search.setPlaceholderText(translate('qg.search', language))
        layout.addWidget(self.search)
        split = QSplitter(self)
        self.groups = QListWidget(split)
        self.commands = QListWidget(split)
        self.groups.setItemDelegate(AppearanceDelegate(self.groups))
        self.commands.setItemDelegate(AppearanceDelegate(self.commands))
        self.commands.setSelectionMode(QAbstractItemView.SelectionMode.ExtendedSelection)
        split.addWidget(self.groups)
        split.addWidget(self.commands)
        split.setSizes([280, 650])
        layout.addWidget(split, 1)
        group_row = QHBoxLayout()
        self.new_group = QPushButton(translate('center.new_group', language), self)
        self.manage_group = QPushButton(translate('qg.manage', language), self)
        self.group_color = QPushButton(translate('qa.group_color', language), self)
        self.up = QPushButton('↑', self)
        self.down = QPushButton('↓', self)
        self.up.setAccessibleName(translate('center.up', language))
        self.down.setAccessibleName(translate('center.down', language))
        self.import_button = QPushButton(translate('qg.import', language), self)
        self.export_button = QPushButton(translate('qg.export', language), self)
        for button in (self.new_group, self.manage_group, self.up, self.down, self.import_button, self.export_button):
            group_row.addWidget(button)
        layout.addLayout(group_row)
        layout.addWidget(self.group_color)
        auto_color = QPushButton(translate("qa.auto", language), self)
        auto_color.clicked.connect(self.auto_color)
        layout.addWidget(auto_color)
        auto_group_row = QHBoxLayout()
        self.auto_group_button = QPushButton(translate('ag.title', language), self)
        self.undo_group_button = QPushButton(translate('ag.undo', language), self)
        self.auto_group_button.clicked.connect(self.auto_group)
        self.undo_group_button.clicked.connect(self.undo_group)
        auto_group_row.addWidget(self.auto_group_button)
        auto_group_row.addWidget(self.undo_group_button)
        layout.addLayout(auto_group_row)
        command_row = QHBoxLayout()
        self.add = QPushButton(translate('qc.add', language), self)
        self.edit = QPushButton(translate('qc.edit_title', language), self)
        self.remove = QPushButton(translate('qc.remove_selected', language), self)
        for button in (self.add, self.edit, self.remove):
            command_row.addWidget(button)
        layout.addLayout(command_row)
        assignment = QHBoxLayout()
        self.target = QComboBox(self)
        self.assign = QPushButton(translate('center.assign', language), self)
        assignment.addWidget(self.target, 1)
        assignment.addWidget(self.assign)
        layout.addLayout(assignment)
        note = QLabel(translate('center.group_info', language), self)
        note.setWordWrap(True)
        layout.addWidget(note)
        close = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, self)
        close.button(QDialogButtonBox.StandardButton.Close).setText(translate('dialog.close', language))
        close.rejected.connect(self.reject)
        layout.addWidget(close)
        if self._embedded:
            close.hide()
            for button in self.findChildren(QPushButton):
                button.setAutoDefault(False)
        self.groups.currentItemChanged.connect(self.refresh_commands)
        self.commands.itemSelectionChanged.connect(self.update_buttons)
        self.search.textChanged.connect(self.refresh_commands)
        self.new_group.clicked.connect(self.create_group)
        self.manage_group.clicked.connect(self.edit_group)
        self.group_color.clicked.connect(self.edit_group_color)
        self.up.clicked.connect(lambda: self.shift_group(-1))
        self.down.clicked.connect(lambda: self.shift_group(1))
        self.add.clicked.connect(self.add_command)
        self.edit.clicked.connect(self.edit_command)
        self.remove.clicked.connect(self.remove_command)
        self.assign.clicked.connect(self.assign_commands)
        self.import_button.clicked.connect(self.import_group)
        self.export_button.clicked.connect(self.export_group)
        self.commands.itemDoubleClicked.connect(self.edit_command)
        self.reload()

    def reject(self):
        if self._embedded:
            self.parentWidget().window().reject()
        else:
            super().reject()

    def current_group(self):
        row = self.groups.currentItem()
        return row.data(Qt.ItemDataRole.UserRole) if row is not None else None

    def selected_ids(self):
        return [row.data(Qt.ItemDataRole.UserRole) for row in self.commands.selectedItems()]

    def reload(self, group=None):
        data = self.owner.quick_commands_data
        group = self.current_group() if group is None else group
        ids = set(self.selected_ids())
        names = ['', *managed_group_names(data)]
        order = list(dict.fromkeys([*data.get('group_order', []),
                                    *(name for name, _ in ordered_group_sections(data['commands'], data)), *names]))
        self.groups.blockSignals(True)
        self.groups.clear()
        self.target.clear()
        all_row = QListWidgetItem(translate('qg.all', self.language))
        self.groups.addItem(all_row)
        self.target.addItem(translate('qg.ungrouped', self.language), '')
        for name in order:
            if name not in names:
                continue
            label = name or translate('qg.ungrouped', self.language)
            count = len(matching_commands(data['commands'], name))
            row = QListWidgetItem(item_caption(f'{label} ({count})', data.get('group_symbols', {}).get(name)))
            row.setData(Qt.ItemDataRole.UserRole, name)
            paint_item(row, *effective_colors(data, name))
            self.groups.addItem(row)
            if name:
                self.target.addItem(name, name)
            if name == group:
                self.groups.setCurrentItem(row)
        if self.groups.currentRow() < 0:
            self.groups.setCurrentRow(0)
        self.groups.blockSignals(False)
        self.refresh_commands()
        for index in range(self.commands.count()):
            row = self.commands.item(index)
            row.setSelected(row.data(Qt.ItemDataRole.UserRole) in ids)
        self.update_buttons()

    def refresh_commands(self, *_):
        self.commands.clear()
        data = self.owner.quick_commands_data
        for item in matching_commands(data['commands'], self.current_group(), self.search.text()):
            group = group_name(item.get('group')) or translate('qg.ungrouped', self.language)
            name = item.get('name') or translate('qc.noun', self.language)
            row = QListWidgetItem(item_caption(f'{name} — {group}', item.get('symbol')))
            paint_item(row, *effective_colors(data, item.get('group', ''), item))
            row.setData(Qt.ItemDataRole.UserRole, item['id'])
            row.setToolTip(item.get('command', ''))
            self.commands.addItem(row)
        self.update_buttons()

    def update_buttons(self):
        count = len(self.selected_ids())
        group = self.current_group()
        history = getattr(self.owner, '_quick_group_history', None)
        self.undo_group_button.setEnabled(history is not None and self.owner.quick_commands_data == history[1])
        self.edit.setEnabled(count == 1)
        self.remove.setEnabled(count == 1)
        self.assign.setEnabled(count > 0)
        self.manage_group.setEnabled(bool(group))
        self.group_color.setEnabled(group is not None)
        self.up.setEnabled(group is not None)
        self.down.setEnabled(group is not None)
        self.export_button.setEnabled(group is not None and bool(matching_commands(self.owner.quick_commands_data['commands'], group)))

    def commit(self, candidate):
        try:
            save_quick_commands(self.owner.quick_commands_store_file, candidate)
        except OSError:
            localized_warning(self, translate('view.manage', self.language),
                              translate('qg.file_error', self.language), self.language)
            return False
        self.owner.quick_commands_data = candidate
        self.owner.refresh_quick_commands()
        self.owner.refresh_quick_command_shortcuts()
        return True

    def create_group(self):
        name, ok = localized_text_input(self, translate('center.new_group', self.language),
                                        translate('qg.group', self.language), self.language)
        if not ok:
            return
        try:
            candidate = add_managed_group(self.owner.quick_commands_data, name.strip())
        except ValueError:
            self.invalid_group()
            return
        if self.commit(candidate):
            self.reload(name.strip())

    def invalid_group(self):
        localized_warning(self, translate('qg.manage', self.language),
                          translate('qg.invalid_name', self.language), self.language)

    def edit_group(self):
        group = self.current_group()
        if group:
            self.owner.manage_quick_group(group)
            self.reload()

    def edit_group_color(self):
        group = self.current_group()
        if group is not None and edit_appearance(self.owner, self, self.language, group=group):
            self.reload(group)

    def auto_color(self):
        dialog = QDialog(self)
        apply_ui_direction(dialog, self.language)
        dialog.setWindowTitle(translate('qa.auto', self.language))
        layout = QVBoxLayout(dialog)
        scope = QComboBox(dialog)
        scope.addItem(translate('qa.groups_only', self.language), 'groups')
        scope.addItem(translate('qa.commands_only', self.language), 'commands')
        scope.addItem(translate('qa.both', self.language), 'both')
        layout.addWidget(scope)
        palette = QComboBox(dialog)
        palette.addItem(translate('qa.muted', self.language), 'muted')
        palette.addItem(translate('qa.vivid', self.language), 'vivid')
        palette.addItem(translate('qa.pastel', self.language), 'pastel')
        layout.addWidget(palette)
        overwrite = QCheckBox(translate('qa.overwrite', self.language), dialog)
        layout.addWidget(overwrite)
        preview = QListWidget(dialog)
        preview.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        preview.setItemDelegate(AppearanceDelegate(preview))
        layout.addWidget(preview)
        def candidate():
            return automatic_colors(self.owner.quick_commands_data, scope.currentData(), overwrite.isChecked(), palette.currentData())
        def update_preview(*_):
            data = candidate()
            preview.clear()
            for group in ['', *managed_group_names(data)]:
                row = QListWidgetItem(group or translate('qg.ungrouped', self.language))
                paint_item(row, *effective_colors(data, group))
                preview.addItem(row)
                for item in matching_commands(data['commands'], group):
                    row = QListWidgetItem('    ' + (item.get('name') or translate('qc.noun', self.language)))
                    paint_item(row, *effective_colors(data, group, item))
                    preview.addItem(row)
        scope.currentIndexChanged.connect(update_preview)
        palette.currentIndexChanged.connect(update_preview)
        overwrite.toggled.connect(update_preview)
        update_preview()
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, dialog)
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText(translate('dialog.ok', self.language))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(translate('qc.cancel', self.language))
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        try:
            if dialog.exec() == QDialog.DialogCode.Accepted:
                if self.commit(candidate()):
                    self.reload()
        finally:
            dialog.deleteLater()

    def auto_group(self):
        from shelldeck_quick_autogroup_ui import AutoGroupingDialog
        dialog = AutoGroupingDialog(self, self.owner.quick_commands_data, self.language)
        try:
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return
            if self.owner.quick_commands_data != dialog.original:
                self.grouping_stale()
                return
            candidate = dialog.result_data
            if candidate != dialog.original and self.commit(candidate):
                self.owner._quick_group_history = (dialog.original, deepcopy(candidate))
                self.reload()
        finally:
            dialog.deleteLater()

    def grouping_stale(self):
        localized_warning(self, translate('ag.title', self.language),
                          translate('ag.stale', self.language), self.language)

    def undo_group(self):
        history = getattr(self.owner, '_quick_group_history', None)
        if not localized_question(self, translate('ag.undo', self.language),
                                  translate('ag.undo_confirm', self.language), self.language):
            return
        try:
            candidate = undo_candidate(self.owner.quick_commands_data, history)
        except ValueError:
            self.grouping_stale()
            self.reload()
            return
        if self.commit(candidate):
            self.owner._quick_group_history = None
            self.reload()

    def shift_group(self, delta):
        group = self.current_group()
        if group is not None:
            candidate = move_group(self.owner.quick_commands_data, group, delta)
            if self.commit(candidate):
                self.reload(group)

    def assign_commands(self):
        try:
            candidate = assign_group(self.owner.quick_commands_data, self.selected_ids(), self.target.currentData())
        except ValueError:
            self.invalid_group()
            return
        if self.commit(candidate):
            self.reload()

    def add_command(self):
        # Do not change the live dock filter merely to choose a group.
        self.owner.add_quick_command(group=self.current_group() or "")
        self.reload()

    def edit_command(self, *_):
        ids = self.selected_ids()
        if len(ids) == 1:
            self.owner.edit_quick_command(ids[0])
            self.reload()

    def remove_command(self):
        ids = self.selected_ids()
        if len(ids) == 1 and any(item['id'] == ids[0] for item in self.owner.quick_commands_data['commands']):
            self.owner.remove_quick_command(ids[0])
            self.reload()

    def import_group(self):
        self.owner.import_quick_group()
        self.reload()

    def export_group(self):
        group = self.current_group()
        if group is not None:
            self.owner.export_quick_group(group)
