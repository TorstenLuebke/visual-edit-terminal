"""Modal preview for automatic grouping; committing is owned by the manager."""
from copy import deepcopy
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QGridLayout, QLabel, QComboBox,
    QCheckBox, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
    QDialogButtonBox)
from shelldeck_i18n import translate, LANGUAGES
from shelldeck_i18n_dialogs import localized_warning
from shelldeck_rtl import apply_ui_direction
from shelldeck_quick_groups import managed_group_names
from shelldeck_quick_autogroup import NAME_RULES, proposals, apply_grouping


class AutoGroupingDialog(QDialog):
    def __init__(self, parent, settings, language):
        super().__init__(parent)
        self.language = language
        self.original = deepcopy(settings)
        self.result_data = None
        self.labels = {key: translate('ag.' + key, language) for key in NAME_RULES}
        self.aliases = {key: tuple(translate('ag.' + key, code) for code in LANGUAGES)
                        for key in NAME_RULES}
        apply_ui_direction(self, language)
        self.setWindowTitle(translate('ag.title', language))
        self.resize(1040, 620)
        layout = QVBoxLayout(self)
        self.mode = QComboBox(self)
        self.mode.addItem(translate('ag.combined', language), 'combined')
        self.mode.addItem(translate('ag.name', language), 'name')
        self.mode.addItem(translate('ag.command', language), 'command')
        self.mode.addItem(translate('ag.name_first', language), 'name_first')
        self.mode.addItem(translate('ag.command_first', language), 'command_first')
        layout.addWidget(self.mode)
        self.include = QCheckBox(translate('ag.include', language), self)
        self.create = QCheckBox(translate('ag.create', language), self)
        self.prefer = QCheckBox(translate('ag.prefer', language), self)
        self.colors = QCheckBox(translate('ag.colors', language), self)
        self.create.setChecked(True)
        self.prefer.setChecked(True)
        options = QGridLayout()
        for index, box in enumerate((self.include, self.create, self.prefer, self.colors)):
            options.addWidget(box, index // 2, index % 2)
        layout.addLayout(options)
        note = QLabel(translate('ag.help', language), self)
        note.setWordWrap(True)
        layout.addWidget(note)
        self.table = QTableWidget(0, 4, self)
        self.table.setHorizontalHeaderLabels([translate('qc.noun', language),
            translate('ag.current', language), translate('ag.target', language),
            translate('ag.match', language)])
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table, 1)
        self.buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                                        QDialogButtonBox.StandardButton.Cancel, self)
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setText(translate('dialog.ok', language))
        self.buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(translate('qc.cancel', language))
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        layout.addWidget(self.buttons)
        self.mode.currentIndexChanged.connect(self.rebuild)
        for box in (self.include, self.create, self.prefer):
            box.toggled.connect(self.rebuild)
        self.rebuild()

    def rebuild(self, *_):
        data, language = self.original, self.language
        self.rows = proposals(data, self.labels, self.aliases, mode=self.mode.currentData(),
                              include_grouped=self.include.isChecked(), create=self.create.isChecked(),
                              prefer_existing=self.prefer.isChecked())
        existing = managed_group_names(data)
        self.new_groups = {target for _, _, target, reason in self.rows if reason == 'new'}
        roots = data.get('group_projects', {})
        entries = {item['id']: item for item in data['commands']}
        self.table.setRowCount(0)
        self.table.setRowCount(len(self.rows))
        self.choices = {}
        for index, (identity, old, target, reason) in enumerate(self.rows):
            item = entries[identity]
            title = QTableWidgetItem(item.get('name') or translate('qc.noun', language))
            title.setToolTip(item.get('command', ''))
            self.table.setItem(index, 0, title)
            self.table.setItem(index, 1, QTableWidgetItem(old or translate('qg.ungrouped', language)))
            combo = QComboBox(self.table)
            combo.addItem(translate('qg.ungrouped', language), '')
            if roots.get(old):
                # No automatic change of a bound command, even in manual preview.
                combo.clear()
                combo.addItem(old, old)
                combo.setEnabled(False)
            else:
                for name in sorted(set(existing) | self.new_groups, key=str.casefold):
                    if not roots.get(name):
                        combo.addItem(name, name)
            combo.setCurrentIndex(combo.findData(target))
            self.table.setCellWidget(index, 2, combo)
            self.choices[identity] = combo
            status = {'match': translate('ag.match', language), 'new': translate('ag.new', language),
                      'unclear': translate('ag.unclear', language), 'binding': translate('ag.binding', language),
                      'missing': translate('ag.missing', language)}[reason]
            self.table.setItem(index, 3, QTableWidgetItem(status))
        self.buttons.button(QDialogButtonBox.StandardButton.Ok).setEnabled(bool(self.rows))

    def accept(self):
        try:
            self.result_data = apply_grouping(self.original,
                {identity: combo.currentData() for identity, combo in self.choices.items()},
                self.new_groups, color_new=self.colors.isChecked())
        except ValueError:
            localized_warning(self, translate('ag.title', self.language),
                              translate('ag.stale', self.language), self.language)
            return
        super().accept()
