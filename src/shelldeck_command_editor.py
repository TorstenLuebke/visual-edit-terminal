"""Lazy, tab-owned command editor; the terminal and draft are independent."""
from pathlib import Path

from PySide6.QtCore import QTimer, Qt
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import (QCheckBox, QFileDialog, QHBoxLayout, QLabel, QPlainTextEdit,
                               QPushButton, QVBoxLayout, QWidget)

from shelldeck_command_draft import DraftAutosave, DraftError, load_draft, normalize_draft, save_draft
from shelldeck_editor_dispatch import EditorDispatch
from shelldeck_i18n import translate
from shelldeck_i18n_dialogs import localized_question
from shelldeck_rtl import RightAlignedMenu, apply_ui_direction, keep_technical_ltr


# Dynamic status lookup is restricted to this reviewed set, never shell text.
EDITOR_STATUS_KEYS = frozenset({
    'editor.busy', 'editor.unsupported', 'editor.pending', 'editor.cancelled',
    'editor.staged', 'editor.submitted', 'editor.invalid', 'editor.too_large',
    'editor.file_error', 'editor.saved', 'editor.loaded', 'shell_diag.empty',
    'editor.autosave_conflict',
})


class CommandEditorPanel(QWidget):
    def __init__(self, tab):
        super().__init__(tab)
        self.tab = tab
        self.dispatch = EditorDispatch(tab)
        self._saved_text = ''
        self._status_key = ''
        self._autosave = DraftAutosave()
        self._autosave_timer = QTimer(self)
        self._autosave_timer.setSingleShot(True)
        self._autosave_timer.setInterval(750)
        self._autosave_timer.timeout.connect(self.flush_autosave)
        self._timer = QTimer(self)
        self._timer.setInterval(25)
        self._timer.timeout.connect(self._poll)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        self.editor = QPlainTextEdit(self)
        keep_technical_ltr(self.editor)
        self.editor.setMinimumHeight(110)
        self.editor.setUndoRedoEnabled(True)
        self.editor.setTabChangesFocus(False)
        self.editor.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.editor.customContextMenuRequested.connect(self.show_editor_context_menu)
        self.editor.setFont(tab.window.terminal_font)
        self.editor.setStyleSheet(tab.input_line.styleSheet())
        layout.addWidget(self.editor)

        tools = QHBoxLayout()
        self.undo_button = QPushButton(parent=self)
        self.redo_button = QPushButton(parent=self)
        self.cut_button = QPushButton(parent=self)
        self.copy_button = QPushButton(parent=self)
        self.paste_button = QPushButton(parent=self)
        self.load_button = QPushButton(parent=self)
        self.save_button = QPushButton(parent=self)
        for button, callback in ((self.undo_button, self.editor.undo),
                                 (self.redo_button, self.editor.redo),
                                 (self.cut_button, self.editor.cut),
                                 (self.copy_button, self.copy_text),
                                 (self.paste_button, self.editor.paste),
                                 (self.load_button, self.load_file),
                                 (self.save_button, self.save_file)):
            tools.addWidget(button)
            button.clicked.connect(callback)
        self.autosave_checkbox = QCheckBox(parent=self)
        tools.addWidget(self.autosave_checkbox)
        self.autosave_checkbox.toggled.connect(self.toggle_autosave)
        self.editor.textChanged.connect(self.schedule_autosave)
        self.quick_save_button = QPushButton(parent=self)
        self.quick_save_button.clicked.connect(self.save_as_quick_command)
        self.quick_save_button.setVisible(callable(getattr(tab.window, "save_editor_as_quick_command", None)))
        tools.addWidget(self.quick_save_button)
        tools.addStretch(1)
        layout.addLayout(tools)
        self.undo_button.setEnabled(False)
        self.redo_button.setEnabled(False)
        self.cut_button.setEnabled(False)
        self.editor.undoAvailable.connect(self.undo_button.setEnabled)
        self.editor.redoAvailable.connect(self.redo_button.setEnabled)
        self.editor.copyAvailable.connect(self.cut_button.setEnabled)

        actions = QHBoxLayout()
        self.prefix = QCheckBox(parent=self)
        self.stage_button = QPushButton(parent=self)
        self.run_button = QPushButton(parent=self)
        self.discard_button = QPushButton(parent=self)
        self.close_button = QPushButton(parent=self)
        actions.addWidget(self.prefix)
        actions.addStretch(1)
        for button, callback in ((self.stage_button, self.stage), (self.run_button, self.run),
                                 (self.discard_button, self.discard), (self.close_button, self.hide)):
            actions.addWidget(button)
            button.clicked.connect(callback)
        layout.addLayout(actions)
        self.status = QLabel(parent=self)
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.refresh_language()

    def save_as_quick_command(self):
        callback = getattr(self.tab.window, "save_editor_as_quick_command", None)
        if callable(callback):
            callback(self)

    def language(self):
        return getattr(self.tab.window, 'ui_language', 'de')

    def create_editor_context_menu(self):
        """Use the current ShellDeck language, not the system Qt translator."""
        language = self.language()
        editor = self.editor
        menu = RightAlignedMenu(editor)
        apply_ui_direction(menu, language)
        editable = not editor.isReadOnly()
        selected = editor.textCursor().hasSelection()
        keys = QKeySequence.StandardKey
        undo = QAction(translate('editor.undo', language), menu)
        redo = QAction(translate('editor.redo', language), menu)
        cut = QAction(translate('classic.cut', language), menu)
        copy = QAction(translate('classic.copy', language), menu)
        paste = QAction(translate('classic.paste', language), menu)
        delete = QAction(translate('editor.delete_selection', language), menu)
        select_all = QAction(translate('classic.select_all', language), menu)
        groups = (
            ((undo, keys.Undo, editor.undo, editable and editor.document().isUndoAvailable()),
             (redo, keys.Redo, editor.redo, editable and editor.document().isRedoAvailable())),
            ((cut, keys.Cut, editor.cut, editable and selected),
             (copy, keys.Copy, editor.copy, selected),
             (paste, keys.Paste, editor.paste, editable and editor.canPaste()),
             (delete, keys.Delete, self.delete_editor_selection, editable and selected)),
            ((select_all, keys.SelectAll, editor.selectAll, not editor.document().isEmpty()),),
        )
        for index, group in enumerate(groups):
            if index:
                menu.addSeparator()
            for action, standard_key, callback, enabled in group:
                # Display the platform shortcut; QPlainTextEdit still handles
                # its own key events outside this transient menu.
                action.setShortcuts(standard_key)
                action.setEnabled(enabled)
                action.triggered.connect(callback)
                menu.addAction(action)
        return menu

    def delete_editor_selection(self):
        if not self.editor.isReadOnly():
            cursor = self.editor.textCursor()
            if cursor.hasSelection():
                cursor.removeSelectedText()
                self.editor.setTextCursor(cursor)

    def show_editor_context_menu(self, pos):
        menu = self.create_editor_context_menu()
        try:
            # QAbstractScrollArea supplies viewport-relative coordinates.
            menu.exec(self.editor.viewport().mapToGlobal(pos))
        finally:
            menu.deleteLater()

    def text(self):
        # toPlainText() also replaces NBSP with spaces. Preserve literal text
        # while converting Qt's document paragraph boundaries back to LF.
        return self.editor.document().toRawText().replace('\u2029', '\n')

    def dirty(self):
        return self.text() != self._saved_text

    def refresh_language(self):
        language = self.language()
        self.editor.setAccessibleName(translate('editor.title', language))
        self.undo_button.setText(translate('editor.undo', language))
        self.redo_button.setText(translate('editor.redo', language))
        self.cut_button.setText(translate('classic.cut', language))
        self.copy_button.setText(translate('classic.copy', language))
        self.paste_button.setText(translate('classic.paste', language))
        self.load_button.setText(translate('editor.load', language))
        self.save_button.setText(translate('qc.save', language))
        self.quick_save_button.setText(translate('qg.save_draft', language))
        self.autosave_checkbox.setText(translate('editor.autosave', language))
        self.autosave_checkbox.setToolTip(translate('editor.autosave_tip', language))
        self.prefix.setText(translate('editor.prefix', language))
        self.stage_button.setText(translate('editor.stage', language))
        self.run_button.setText(translate('client_ui.execute', language))
        self.discard_button.setText(translate('editor.discard', language))
        self.close_button.setText(translate('dialog.close', language))
        self.editor.setPlaceholderText(translate('editor.placeholder', language))
        self.set_status(self._status_key)

    def set_status(self, key):
        self._status_key = key if key in EDITOR_STATUS_KEYS else ''
        key = self._status_key
        if key:
            self.status.setText(translate(key, self.language()))
        else:
            self.status.clear()

    def copy_text(self):
        from PySide6.QtWidgets import QApplication
        cursor = self.editor.textCursor()
        if cursor.hasSelection():
            self.editor.copy()
        else:
            QApplication.clipboard().setText(self.text())

    def confirm_discard(self):
        self.cancel_pending()
        self.flush_autosave()
        if not self.dirty():
            return True
        language = self.language()
        return localized_question(self, translate('editor.title', language),
                                  translate('editor.confirm_discard', language), language)

    def discard(self):
        if self.dispatch.pending:
            self.cancel_pending()
        if self.text() and not localized_question(self, translate('editor.title', self.language()),
                                                  translate('editor.confirm_discard', self.language()), self.language()):
            return
        self.disable_autosave()
        self.editor.clear()
        self._saved_text = ''
        self.set_status('')

    def load_file(self):
        if self.dispatch.pending or not self.confirm_discard():
            return
        path, _ = QFileDialog.getOpenFileName(self, translate('editor.load', self.language()))
        if not path:
            return
        try:
            text = load_draft(Path(path))
        except DraftError as exc:
            self.set_status(str(exc))
            return
        except (OSError, UnicodeError):
            self.set_status('editor.file_error')
            return
        self.disable_autosave()
        self.editor.setPlainText(text)
        self._saved_text = self.text()
        self.set_status('editor.loaded')

    def disable_autosave(self):
        self._autosave_timer.stop()
        self._autosave.disable()
        self.autosave_checkbox.setChecked(False)

    def toggle_autosave(self, enabled):
        if not enabled:
            self.disable_autosave()
            return
        # QFileDialog explicitly confirms the destination (including overwrite).
        if not self.save_file():
            self.disable_autosave()

    def schedule_autosave(self):
        if self._autosave.path is not None:
            self._autosave_timer.start()

    def flush_autosave(self):
        self._autosave_timer.stop()
        try:
            if self._autosave.flush(self.text()):
                self._saved_text = self._autosave.saved
                self.set_status('editor.saved')
        except DraftError as exc:
            self.disable_autosave()
            self.set_status(str(exc))

    def save_file(self):
        # Prevent a pending autosave while a modal file chooser is open.
        self._autosave_timer.stop()
        path, _ = QFileDialog.getSaveFileName(self, translate('qc.save', self.language()))
        if not path:
            if self._autosave.path is not None and self.dirty():
                self.schedule_autosave()
            return False
        try:
            text = normalize_draft(self.text())
            if self.autosave_checkbox.isChecked():
                self._autosave.enable(Path(path), text)
            else:
                save_draft(Path(path), text)
        except DraftError as exc:
            self.disable_autosave()
            self.set_status(str(exc))
            return False
        except (OSError, UnicodeError):
            self.disable_autosave()
            self.set_status('editor.file_error')
            return False
        self._saved_text = text
        self.set_status('editor.saved')
        return True

    def _set_pending(self, pending):
        self.stage_button.setEnabled(not pending)
        self.run_button.setEnabled(not pending)
        self.load_button.setEnabled(not pending)
        if pending:
            self._timer.start()
        else:
            self._timer.stop()

    def _start(self, text, *, run=False, prefix=''):
        result = self.dispatch.start(text, run=run, prefix=prefix)
        self._set_pending(self.dispatch.pending)
        self.set_status(result or 'editor.pending')

    def stage(self):
        self._start(self.text())

    def run(self):
        if self.dispatch.pending:
            return
        text = self.text()
        if not text.strip():
            self.set_status('shell_diag.empty')
            return
        language = self.language()
        prefix = self.tab.window.active_pre_command_text() if self.prefix.isChecked() else ''
        # Confirm with the exact prefix snapshot that will be sent, never read
        # a potentially changed global prefix after the confirmation.
        message = translate('editor.confirm_run', language)
        if prefix:
            message += '\n\n' + prefix
        if localized_question(self, translate('editor.title', language), message, language):
            self._start(text, run=True, prefix=prefix)

    def _poll(self):
        result = self.dispatch.poll()
        if result is not None:
            self.set_status(result)
        self._set_pending(self.dispatch.pending)

    def cancel_pending(self):
        result = self.dispatch.cancel()
        if result is not None:
            self.set_status(result)
            self._set_pending(False)
            return True
        return False
