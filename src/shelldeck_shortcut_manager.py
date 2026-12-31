"""Central settings for a bounded set of window actions."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QKeySequence, QShortcut
from PySide6.QtWidgets import QDialog, QVBoxLayout, QFormLayout, QKeySequenceEdit, QHBoxLayout, QLabel, QPushButton, QDialogButtonBox

from shelldeck_i18n import translate
from shelldeck_rtl import apply_ui_direction, keep_technical_ltr
from shelldeck_quick_shortcuts import shortcut_identity, system_shortcut_conflict
from shelldeck_shortcut_policy import DEFAULTS, normalize_shortcuts, validate_shortcuts, next_tab_index


class ShortcutManager:
    def __init__(self, window, settings_menu, actions):
        self.window = window
        language = window.ui_language
        self.previous = window.view_menu.addAction(translate('keys.previous', language), lambda: self.navigate(-1))
        self.next = window.view_menu.addAction(translate('keys.next', language), lambda: self.navigate(1))
        self.settings = settings_menu.addAction(translate('keys.title', language), self.show_dialog)
        self.actions = {**actions, 'previous': self.previous, 'next': self.next}
        self.mapping = normalize_shortcuts(window.shortcut_preferences)
        # On startup preserve existing application defaults. A stale/conflicting
        # custom setting must never steal a registered quick command.
        if self.check(self.mapping, include_defaults=False):
            self.mapping = {name: ('' if key and system_shortcut_conflict(key, language=language) else key)
                            for name, key in DEFAULTS.items()}
        self.apply(self.mapping)

    def refresh_language(self):
        language = self.window.ui_language
        self.previous.setText(translate('keys.previous', language))
        self.next.setText(translate('keys.next', language))
        self.settings.setText(translate('keys.title', language))

    def navigate(self, delta):
        widget = getattr(self.window, 'active_tab_widget', None)
        if widget not in self.window.main_terminal_tab_widgets():
            widget = self.window.tab_widget
        target = next_tab_index(widget.currentIndex(), widget.count(), delta)
        if target != widget.currentIndex():
            widget.setCurrentIndex(target)

    def occupied(self):
        fmt = QKeySequence.SequenceFormat.PortableText
        keys = [seq.toString(fmt) for action in self.window.findChildren(QAction)
                if action not in self.actions.values() for seq in action.shortcuts()]
        keys.extend(shortcut.key().toString(fmt) for shortcut in self.window.findChildren(QShortcut)
                    if shortcut not in self.window.quick_command_shortcuts and shortcut.isEnabled())
        keys.extend(str(item.get('shortcut', '') or '') for item in self.window.quick_commands_data['commands'])
        return keys

    def check(self, mapping, *, include_defaults=True):
        occupied = self.occupied()
        if not include_defaults:
            # Old quick-command files may contain an existing default; the
            # original application action takes precedence on startup only.
            defaults = {shortcut_identity(v) for v in DEFAULTS.values() if v}
            occupied = [key for key in occupied if shortcut_identity(key) not in defaults]
        return validate_shortcuts(mapping, occupied,
                                  lambda key: system_shortcut_conflict(key, language=self.window.ui_language))

    def apply(self, mapping):
        for action in self.actions.values():
            action.setShortcut(QKeySequence())
        for name, action in self.actions.items():
            action.setShortcut(QKeySequence(mapping[name]))
            action.setShortcutContext(Qt.ShortcutContext.WindowShortcut)
        self.mapping = dict(mapping)
        self.window.shortcut_preferences = dict(mapping)

    def action_for_event(self, event):
        identity = shortcut_identity(QKeySequence(event.keyCombination()).toString(QKeySequence.SequenceFormat.PortableText))
        if identity:
            for name, key in self.mapping.items():
                if key and identity == shortcut_identity(key):
                    return self.actions[name]
        return None

    def matches(self, event):
        return self.action_for_event(event) is not None

    def matches_quick(self, event):
        identity = shortcut_identity(QKeySequence(event.keyCombination()).toString(QKeySequence.SequenceFormat.PortableText))
        return bool(identity and any(shortcut.isEnabled() and identity == shortcut_identity(
            shortcut.key().toString(QKeySequence.SequenceFormat.PortableText))
            for shortcut in self.window.quick_command_shortcuts))

    def terminal_action(self, source, event):
        """Resolve an enabled, assigned action only inside the main window."""
        if source.window() is not self.window:
            return None
        action = self.action_for_event(event)
        if action is not None and action.isEnabled() and action.isVisible():
            return action
        return None

    def show_dialog(self, *, page=None):
        window = self.window
        language = window.ui_language
        dialog = page if page is not None else QDialog(window)
        apply_ui_direction(dialog, language)
        dialog.setWindowTitle(translate('keys.title', language))
        layout = QVBoxLayout(dialog)
        intro = QLabel(translate('keys.help', language), dialog)
        intro.setWordWrap(True)
        layout.addWidget(intro)
        form = QFormLayout()
        layout.addLayout(form)
        edits = {}
        fmt = QKeySequence.SequenceFormat.PortableText
        for name, action in self.actions.items():
            row = QHBoxLayout()
            edit = QKeySequenceEdit(QKeySequence(self.mapping[name]), dialog)
            keep_technical_ltr(edit)
            if hasattr(edit, 'setMaximumSequenceLength'):
                edit.setMaximumSequenceLength(1)
            edit.setToolTip(translate('qc.shortcut_tip', language))
            clear = QPushButton(translate('qc.clear_shortcut', language), dialog)
            clear.setAutoDefault(False)
            clear.clicked.connect(edit.clear)
            row.addWidget(edit, 1)
            row.addWidget(clear)
            form.addRow(QLabel(action.text().replace('&', ''), dialog), row)
            edits[name] = edit
        def state():
            return tuple(edit.keySequence().toString(fmt) for edit in edits.values())
        reset = QPushButton(translate('keys.reset', language), dialog)
        layout.addWidget(reset)
        def reset_fields():
            for name, edit in edits.items():
                edit.setKeySequence(QKeySequence(DEFAULTS[name]))
        reset.clicked.connect(reset_fields)
        error = QLabel(dialog)
        error.setWordWrap(True)
        layout.addWidget(error)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, dialog)
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText(translate('dialog.ok', language))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(translate('qc.cancel', language))
        layout.addWidget(buttons)
        def accept():
            candidate = {name: edit.keySequence().toString(fmt) for name, edit in edits.items()}
            if self.check(candidate):
                error.setText(translate('keys.conflict', language))
                return False
            old = self.mapping.copy()
            self.apply(candidate)
            if not window.save_settings():
                self.apply(old)
                error.setText(translate('keys.save_error', language))
                return False
            window.refresh_quick_command_shortcuts()
            if page is None:
                dialog.accept()
            error.clear()
            return True
        buttons.accepted.connect(accept)
        buttons.rejected.connect(dialog.reject)
        if page is not None:
            buttons.hide()
            page.register(accept, state)
        else:
            dialog.exec()
            dialog.deleteLater()
