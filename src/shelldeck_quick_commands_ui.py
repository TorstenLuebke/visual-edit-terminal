"""Schnellbefehle-Seitenleiste: Qt-Oberfläche ohne Änderungen am Terminalrenderer."""
from __future__ import annotations

from time import monotonic

from PySide6.QtCore import Qt, QEvent, QTimer, Signal, QSize, QMimeData
from PySide6.QtGui import QCursor, QKeySequence, QDrag, QPalette
from PySide6.QtWidgets import (
    QApplication, QAbstractItemView, QCheckBox, QComboBox, QDialog,
    QDialogButtonBox, QDockWidget, QFormLayout, QHBoxLayout, QLabel,
    QLineEdit, QListWidget, QListWidgetItem, QMenu, QMessageBox,
    QPushButton, QTextEdit, QVBoxLayout, QWidget, QKeySequenceEdit, QSizePolicy, QFrame, QBoxLayout, QListView,
)

from shelldeck_i18n import translate
from shelldeck_i18n_dialogs import localized_warning
from shelldeck_rtl import apply_ui_direction, keep_technical_ltr
from shelldeck_quick_commands import (normalized_command, resolved_command,
                                     normalized_dock_width, dock_width_key)
from shelldeck_profiles import normalize_profiles
from shelldeck_quick_appearance import SIDES, SYMBOLS, dock_side, item_caption, color_value, contrasting_text, effective_colors
from shelldeck_quick_appearance_ui import ColorChoice, paint_item, AppearanceDelegate, edit_appearance
from shelldeck_quick_commands import profile_target
from shelldeck_quick_groups import group_names, matching_commands, group_sections, project_commands, move_grouped_command, managed_group_names, ordered_group_sections


def quick_question(parent, title, text, language):
    box = QMessageBox(parent)
    box.setIcon(QMessageBox.Icon.Question)
    box.setWindowTitle(title)
    box.setTextFormat(Qt.TextFormat.PlainText)
    box.setText(text)
    box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
    box.button(QMessageBox.StandardButton.Yes).setText(translate("qc.yes", language))
    box.button(QMessageBox.StandardButton.No).setText(translate("qc.no", language))
    box.setDefaultButton(QMessageBox.StandardButton.No)
    box.setEscapeButton(QMessageBox.StandardButton.No)
    try:
        return box.exec() == QMessageBox.StandardButton.Yes
    finally:
        box.deleteLater()


class QuickCommandDialog(QDialog):
    def __init__(self, command: dict, shell_type: str, parent=None, shortcut_validator=None):
        super().__init__(parent)
        self._language = getattr(parent, "ui_language", "de")
        apply_ui_direction(self, self._language)
        self._shortcut_validator = shortcut_validator
        self._accepted_shortcut = ""
        self.setWindowTitle(translate("qc.edit_title", self._language))
        self.resize(620, 460)
        form = QFormLayout(self)
        self.name = QLineEdit(self)
        self.name.setText(command.get("name", ""))
        form.addRow(translate("qc.button_name", self._language), self.name)
        self.group = QComboBox(self)
        self.group.setEditable(True)
        self.group.addItem(translate("qg.ungrouped", self._language), "")
        for name in managed_group_names(getattr(parent, "quick_commands_data", {})):
            self.group.addItem(name, name)
        current_group = command.get("group", "")
        index = self.group.findData(current_group)
        if index >= 0:
            self.group.setCurrentIndex(index)
        else:
            self.group.setEditText(current_group)
        self.group.lineEdit().setMaxLength(60)
        form.addRow(translate("qg.group", self._language), self.group)
        self.number_label = QCheckBox(translate("qc.number_label", self._language), self)
        self.number_label.setChecked(bool(command.get("number_label", False)))
        form.addRow(translate("qc.label", self._language), self.number_label)
        self.appearance_color = ColorChoice(command.get("color"), self._language, self)
        form.addRow(translate("qa.background", self._language), self.appearance_color)
        self.appearance_text = ColorChoice(command.get("text_color"), self._language, self)
        form.addRow(translate("qa.foreground", self._language), self.appearance_text)
        self.symbol = QComboBox(self)
        for symbol in SYMBOLS:
            self.symbol.addItem(symbol or "—", symbol)
        self.symbol.setCurrentIndex(max(0, self.symbol.findData(command.get("symbol", ""))))
        form.addRow(translate("qa.symbol", self._language), self.symbol)
        self.command = QTextEdit(self)
        self.command.setAcceptRichText(False)
        self.command.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        selected = next((p for p in normalize_profiles(getattr(parent, "tab_profiles", []))
                         if p["name"].lower() == profile_target(command).lower()), None)
        self.command.setPlainText(resolved_command(command, selected["shell_type"] if selected else shell_type) if command.get("variants")
                                  else command.get("command", ""))
        self._original_command = self.command.document().toRawText().replace("\u2029", "\n")
        form.addRow(translate("qc.shell_command", self._language), self.command)
        info = QLabel(translate("qc.template_info", self._language), self)
        info.setWordWrap(True)
        form.addRow(info)
        self.confirm = QCheckBox(translate("qc.confirm", self._language), self)
        self.confirm.setChecked(bool(command.get("confirm", False)))
        form.addRow(translate("qc.confirm_label", self._language), self.confirm)
        self.use_precommand = QCheckBox(translate("qc.apply_pre", self._language), self)
        self.use_precommand.setChecked(bool(command.get("use_precommand", False)))
        form.addRow(translate("qc.pre_label", self._language), self.use_precommand)
        self.target = QComboBox(self)
        self.target.addItem(translate("qc.current_tab", self._language), ("current", ""))
        self.target.addItem(translate("qc.new_tab", self._language), ("new", ""))
        selected_profile = profile_target(command)
        for profile in normalize_profiles(getattr(parent, "tab_profiles", [])):
            self.target.addItem(profile["name"], ("profile", profile["name"]))
        index = 1 if command.get("new_tab") else 0
        if selected_profile:
            index = next((i for i in range(2, self.target.count())
                          if self.target.itemData(i)[1].lower() == selected_profile.lower()), -1)
            if index < 0:
                self.target.addItem(selected_profile + " — " + translate("qc.profile_missing", self._language),
                                    ("profile", selected_profile))
                index = self.target.count() - 1
        self.target.setCurrentIndex(index)
        self.target.setToolTip(translate("qc.profile_tip", self._language))
        form.addRow(translate("qc.target", self._language), self.target)
        self.clear_before = QCheckBox(translate("qc.clear_before", self._language), self)
        self.clear_before.setChecked(command.get("clear_before") is True)
        form.addRow(self.clear_before)
        # The application theme may leave the native indicator invisible.
        # Give all four switches explicit, contrasting checked/unchecked states.
        for checkbox in (self.number_label, self.confirm, self.use_precommand, self.clear_before):
            checkbox.setStyleSheet(
                "QCheckBox { spacing: 7px; }"
                "QCheckBox::indicator { width: 16px; height: 16px; border: 2px solid #8795a5;"
                " border-radius: 3px; background: palette(base); }"
                "QCheckBox::indicator:checked { background: #1677c8; border: 2px solid #a9ddff; }"
                "QCheckBox::indicator:focus { border-color: #45aaff; }"
            )
        shortcut_row = QWidget(self)
        shortcut_layout = QHBoxLayout(shortcut_row)
        shortcut_layout.setContentsMargins(0, 0, 0, 0)
        self.shortcut = QKeySequenceEdit(shortcut_row)
        keep_technical_ltr(self.shortcut)
        self.shortcut.setKeySequence(QKeySequence(str(command.get("shortcut", "") or "")))
        self.shortcut.setToolTip(translate("qc.shortcut_tip", self._language))
        self.shortcut.setAccessibleName(translate("qc.shortcut_access", self._language))
        shortcut_layout.addWidget(self.shortcut, 1)
        self.clear_shortcut = QPushButton(translate("qc.clear_shortcut", self._language), shortcut_row)
        self.clear_shortcut.setToolTip(translate("qc.clear_tip", self._language))
        self.clear_shortcut.clicked.connect(self.shortcut.clear)
        shortcut_layout.addWidget(self.clear_shortcut)
        form.addRow(translate("qc.shortcut", self._language), shortcut_row)
        shortcut_info = QLabel(translate("qc.shortcut_info", self._language), self)
        shortcut_info.setWordWrap(True)
        form.addRow(shortcut_info)
        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel, self
        )
        buttons.button(QDialogButtonBox.StandardButton.Save).setText(translate("qc.save", self._language))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(translate("qc.cancel", self._language))
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        form.addRow(buttons)

    def accept(self):
        sequence = self.shortcut.keySequence()
        if sequence.count() > 1:
            localized_warning(self, translate("qc.shortcut", self._language).rstrip(":"),
                              translate("qc.single_shortcut", self._language), self._language)
            self.shortcut.setFocus()
            return
        key = sequence.toString(QKeySequence.SequenceFormat.PortableText).strip()
        if key and self._shortcut_validator is not None:
            message = self._shortcut_validator(key)
            if message:
                localized_warning(self, translate("qc.unavailable", self._language), message, self._language)
                self.shortcut.setFocus()
                return
        self._accepted_shortcut = key
        super().accept()

    def result_command(self, original: dict) -> dict:
        item = dict(original)
        value = self.command.document().toRawText().replace("\u2029", "\n")
        mode, profile = self.target.currentData()
        item.update(color=self.appearance_color.value, text_color=self.appearance_text.value, symbol=self.symbol.currentData(),
                    target_profile=profile if mode == "profile" else "",
                    clear_before=self.clear_before.isChecked(),
                    name=self.name.text().strip(), confirm=self.confirm.isChecked(),
                    use_precommand=self.use_precommand.isChecked(),
                    new_tab=mode == "new", shortcut=self._accepted_shortcut,
                    number_label=self.number_label.isChecked(),
                    group=("" if self.group.currentIndex() == 0 and
                           self.group.currentText() == self.group.itemText(0)
                           else self.group.currentText()))
        if value != self._original_command:
            item["command"] = value
            item.pop("variants", None)
        return normalized_command(item)


class QuickCommandList(QListWidget):
    """Own the grouped drag transaction; never move/delete Qt model rows in it."""
    groupedMove = Signal(str, str, str, bool)
    dragFinished = Signal()
    MIME = 'application/x-shelldeck-quick-command'

    def __init__(self, dock, parent):
        super().__init__(parent)
        self.dock = dock
        self.grouped = False
        self.dragging = False
        self.suppress_activation = False
        self._source = ''
        self._pending = None

    def mousePressEvent(self, event):
        self.suppress_activation = False
        super().mousePressEvent(event)

    def keyPressEvent(self, event):
        self.suppress_activation = False
        super().keyPressEvent(event)

    def invalidate_drag(self):
        self._source = ''
        self._pending = None

    def startDrag(self, supported_actions):
        if not self.grouped:
            super().startDrag(supported_actions)
            return
        self.suppress_activation = True
        item = self.currentItem()
        source = str(item.data(Qt.ItemDataRole.UserRole) or '') if item else ''
        if not source or self.dragging:
            return
        self.dragging = True
        self._source = source
        self._pending = None
        self.dock._hide_timer.stop()
        drag = QDrag(self)
        mime = QMimeData()
        mime.setData(self.MIME, source.encode('utf-8'))
        drag.setMimeData(mime)
        drag.setPixmap(self.viewport().grab(self.visualItemRect(item)))
        try:
            action = drag.exec(Qt.DropAction.MoveAction)
            pending = self._pending if action == Qt.DropAction.MoveAction else None
        finally:
            self.dragging = False
            self.invalidate_drag()
            drag.deleteLater()
            self.dragFinished.emit()
        if pending is not None:
            self.groupedMove.emit(*pending)

    def _drop_target(self, event):
        if (not self.dragging or not self._source or event.source() is not self
                or not event.mimeData().hasFormat(self.MIME)
                or bytes(event.mimeData().data(self.MIME)) != self._source.encode('utf-8')):
            return None
        point = event.position().toPoint()
        item = self.itemAt(point)
        if item is None:
            return None
        group = item.data(Qt.ItemDataRole.UserRole + 1)
        target = str(item.data(Qt.ItemDataRole.UserRole) or '')
        if group is None:
            if not target:
                return None
            entry = next((entry for entry in self.dock._commands if entry['id'] == target), None)
            if entry is None:
                return None
            group = entry.get('group', '')
        center = self.visualItemRect(item).center()
        if self.dock.horizontal:
            after = point.x() > center.x()
            if self.layoutDirection() == Qt.LayoutDirection.RightToLeft:
                after = not after
        else:
            after = point.y() > center.y()
        spec = (self._source, group, target, after)
        if self.dock.grouped_move_candidate(*spec) is None:
            return None
        return spec

    def dragEnterEvent(self, event):
        if not self.grouped:
            super().dragEnterEvent(event)
        elif self.dragging and event.source() is self and event.mimeData().hasFormat(self.MIME):
            event.setDropAction(Qt.DropAction.MoveAction)
            event.accept()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        if not self.grouped:
            super().dragMoveEvent(event)
            return
        # Scroll only while actually dragging near an edge; the native drag
        # loop delivers move events, no additional polling timer is needed.
        spec = self._drop_target(event)
        if spec is None:
            event.ignore()
            return
        point = event.position().toPoint()
        self.setCurrentItem(self.itemAt(point))
        event.setDropAction(Qt.DropAction.MoveAction)
        event.accept()
        if self.dock.horizontal:
            bar = self.horizontalScrollBar()
            direction = -1 if point.x() < 12 else (1 if point.x() >= self.viewport().width() - 12 else 0)
            if self.layoutDirection() == Qt.LayoutDirection.RightToLeft:
                direction = -direction
            bar.setValue(bar.value() + direction * bar.singleStep())
            return
        bar = self.verticalScrollBar()
        if point.y() < 12:
            bar.setValue(bar.value() - bar.singleStep())
        elif point.y() >= self.viewport().height() - 12:
            bar.setValue(bar.value() + bar.singleStep())

    def dropEvent(self, event):
        if not self.grouped:
            super().dropEvent(event)
            return
        self._pending = self._drop_target(event)
        if self._pending is None:
            event.ignore()
        else:
            event.setDropAction(Qt.DropAction.MoveAction)
            event.accept()


class QuickCommandsDock(QDockWidget):
    """Schmale Kante im Auto-Hide-Modus; ein QDockWidget ändert nur das Layout.

    Weder QTextDocument noch TerminalGridView/PTY werden hier berührt. Qt darf
    die Terminalfläche verkleinern; deren bestehende Resize/Reflow-Pfade bleiben
    verantwortlich für den vollständigen Erhalt der Terminalausgabe.
    """
    changed = Signal()
    commandRequested = Signal(str)
    commandsReordered = Signal(list)
    groupedCommandMoved = Signal(str, str, str, bool)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._language = getattr(parent, "ui_language", "de")
        self.setObjectName("ShellDeckQuickCommandsDock")
        self.setAllowedAreas(Qt.DockWidgetArea.AllDockWidgetAreas)
        self._side = dock_side(self.group_settings().get("side"))
        self.setFeatures(QDockWidget.DockWidgetFeature.NoDockWidgetFeatures)
        # Native Dock-Titel reservieren oft 150+ px Mindestbreite. Der eigene
        # Header sitzt im Panel, so kann die angedockte Auto-Hide-Kante schmal sein.
        self._empty_title_bar = QWidget(self)
        self._empty_title_bar.setFixedHeight(0)
        self.setTitleBarWidget(self._empty_title_bar)
        self._pinned = True
        self._compact = False
        self._expanded = True
        self._widths = {dock_width_key(compact): normalized_dock_width(
            self.group_settings().get(dock_width_key(compact)), compact)
            for compact in (False, True)}
        self._resize_drag = None
        self._commands = []
        self.group_filter = None
        self.search_filter = ""
        self._project_directory = ""
        self._group_timer = QTimer(self)
        self._group_timer.setInterval(1000)
        self._group_timer.timeout.connect(self.refresh_project_context)
        self.visibilityChanged.connect(self.sync_group_timer)
        self._shell_type = "bash"
        self._ignore_reorder = False
        self._last_requested = ("", -1.0)
        self._hide_timer = QTimer(self)
        self._hide_timer.setSingleShot(True)
        self._hide_timer.setInterval(450)
        self._hide_timer.timeout.connect(self.collapse_if_unfocused)

        self.container = QWidget(self)
        self.setWidget(self.container)
        self.outer = QHBoxLayout(self.container)
        self.outer.setContentsMargins(0, 0, 0, 0)
        self.outer.setSpacing(0)
        self.handle = QPushButton("❯", self.container)
        self.handle.setFixedWidth(27)
        self.handle.clicked.connect(self.expand)
        self.outer.addWidget(self.handle)

        self.panel = QWidget(self.container)
        self.panel.setObjectName("QuickCommandsPanel")
        self.panel_layout = QVBoxLayout(self.panel)
        self.panel_layout.setContentsMargins(3, 2, 3, 3)
        self.panel_layout.setSpacing(2)
        header = QHBoxLayout()
        self.title = QLabel(self.panel)
        self.title.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        header.addWidget(self.title, 1)
        self.pin = QPushButton("📌", self.panel)
        self.pin.setFixedSize(27, 22)
        self.pin.clicked.connect(self.toggle_pin)
        header.addWidget(self.pin)
        self.filter_button = QPushButton("⌕", self.panel)
        self.filter_button.setFixedSize(27, 22)
        self.filter_button.setCheckable(True)
        self.filter_button.clicked.connect(self.show_filter_dialog)
        header.addWidget(self.filter_button)
        self.panel_layout.addLayout(header)

        self.buttons = QuickCommandList(self, self.panel)
        self.buttons.setObjectName("QuickCommandsButtonList")
        self.buttons.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.buttons.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.buttons.setResizeMode(QListWidget.ResizeMode.Adjust)
        self.buttons.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.buttons.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.buttons.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.buttons.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.buttons.setStyleSheet(
            "QListWidget::item { border: 1px solid palette(mid); border-radius: 3px; "
            "padding: 1px 3px; margin: 1px; }"
            "QListWidget::item:hover { background: palette(highlight); color: palette(highlighted-text); }"
            "QListWidget::item:selected { background: palette(highlight); "
            "color: palette(highlighted-text); }"
        )
        self.buttons.setItemDelegate(AppearanceDelegate(self.buttons))
        self.buttons.setSpacing(0)
        self.buttons.itemClicked.connect(self.request_selected)
        self.buttons.itemActivated.connect(self.request_selected)
        self.buttons.customContextMenuRequested.connect(self.context_menu)
        self.buttons.model().rowsMoved.connect(self.reordered)
        self.buttons.groupedMove.connect(self.groupedCommandMoved.emit)
        self.buttons.dragFinished.connect(self.schedule_collapse)
        self.panel_layout.addWidget(self.buttons, 1)

        bottom = QHBoxLayout()
        self.add_button = QPushButton("+", self.panel)
        self.add_button.clicked.connect(self.add_requested)
        self.add_button.setMinimumWidth(0)
        self.add_button.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.add_button.setFixedHeight(23)
        bottom.addWidget(self.add_button)
        self.remove_button = QPushButton("−", self.panel)
        self.remove_button.setMinimumWidth(0)
        self.remove_button.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.remove_button.setFixedHeight(23)
        self.remove_button.clicked.connect(self.remove_requested)
        bottom.addWidget(self.remove_button)
        self.manager_button = QPushButton("⚙", self.panel)
        self.manager_button.setFixedSize(23, 23)
        self.manager_button.clicked.connect(self.open_manager)
        bottom.addWidget(self.manager_button)
        self.panel_layout.addLayout(bottom)
        self.outer.addWidget(self.panel)
        # Explicit drag handle: do not infer a user resize from window/layout changes.
        self.resize_grip = QFrame(self.container)
        self.resize_grip.setFixedWidth(5)
        self.resize_grip.setFrameShape(QFrame.Shape.VLine)
        self.resize_grip.setFrameShadow(QFrame.Shadow.Sunken)
        self.resize_grip.setCursor(Qt.CursorShape.SizeHorCursor)
        self.outer.addWidget(self.resize_grip)
        self.dockLocationChanged.connect(self._position_resize_grip)
        for part in (self, self.container, self.handle, self.panel, self.buttons, self.resize_grip):
            part.installEventFilter(self)
        QApplication.instance().focusChanged.connect(self._focus_changed)
        self.configure_side(self._side)
        self.set_pinned(True, emit=False)
        self.set_ui_language(self._language)

    def open_manager(self):
        manager = getattr(self.parent(), "show_quick_commands_manager", None)
        if callable(manager):
            self._hide_timer.stop()
            manager()
            self.schedule_collapse()

    def set_ui_language(self, language):
        """Change presentation only; keep selection, list items and dock state."""
        self._language = language
        title = translate("view.quick", language)
        self.setWindowTitle(title)
        self.title.setText(title)
        self.handle.setToolTip(translate("qc.open", language))
        if hasattr(self, "resize_grip"):
            self.resize_grip.setToolTip(translate("qc.resize", language))
        self.add_button.setToolTip(translate("qc.add", language))
        self.remove_button.setToolTip(translate("qc.remove_selected", language))
        self.manager_button.setToolTip(translate("view.manage", language))
        self.manager_button.setAccessibleName(translate("view.manage", language))
        if hasattr(self, "filter_button"):
            self.filter_button.setToolTip(translate("qg.filter", language))
            self.filter_button.setAccessibleName(translate("qg.filter", language))
        self._refresh_pin_tooltip()
        by_id = {entry.get("id"): entry for entry in self._commands}
        for index in range(self.buttons.count()):
            button = self.buttons.item(index)
            item = by_id.get(button.data(Qt.ItemDataRole.UserRole))
            if item is None and button.data(Qt.ItemDataRole.UserRole + 1) == "":
                marker = "▸ " if "" in self.group_settings().get("collapsed_groups", []) else "▾ "
                button.setText(marker + translate("qg.ungrouped", language))
                button.setToolTip(translate("qg.ungrouped", language))
            if item is not None:
                button.setToolTip(button.text() + "\n" + (resolved_command(item, self._shell_type)
                                  or translate("qc.no_command", language)))
        if getattr(self, "_side", None) in ("top", "bottom"):
            self.resize_items()

    def _refresh_pin_tooltip(self):
        self.pin.setToolTip(translate("qc.pin_auto", self._language) if self._pinned
                            else translate("qc.pin_fixed", self._language))

    def group_settings(self):
        return getattr(self.parent(), "quick_commands_data", {})

    def sync_group_timer(self, *_):
        active = (self.group_settings().get("auto_project_groups", False)
                  and self.group_settings().get("group_projects")
                  and self.isVisible() and self._expanded)
        if active and not self._group_timer.isActive():
            self._group_timer.start()
        elif not active:
            self._group_timer.stop()

    def refresh_project_context(self):
        if self.buttons.dragging:
            return
        getter = getattr(self.parent(), "quick_project_directory", None)
        directory = getter() if callable(getter) else ""
        if directory != self._project_directory:
            self.populate(self._commands, self._shell_type)

    def visible_commands(self, commands):
        settings = self.group_settings()
        scoped = project_commands(commands, settings.get("group_projects", {}),
                                  self._project_directory, settings.get("auto_project_groups", False))
        return matching_commands(scoped, self.group_filter, self.search_filter)

    def populate(self, commands: list[dict], shell_type: str):
        self.buttons.invalidate_drag()
        self._commands = list(commands)
        self._shell_type = str(shell_type or "bash")
        settings = self.group_settings()
        getter = getattr(self.parent(), "quick_project_directory", None)
        self._project_directory = getter() if callable(getter) and settings.get("auto_project_groups") else ""
        if self.group_filter not in (None, "") and self.group_filter not in managed_group_names({**settings, "commands": commands}):
            self.group_filter = None
        self.filter_button.setChecked(self.group_filter is not None or bool(self.search_filter.strip())
                                      or bool(settings.get("auto_project_groups")))
        self._ignore_reorder = True
        selected = self.selected_id()
        self.buttons.clear()
        color = color_value(settings.get("bar_color"))
        self.container.setStyleSheet("" if not color else
            f"QWidget#QuickCommandsPanel {{ background: {color}; color: {contrasting_text(color)}; }}"
            f"QListWidget#QuickCommandsButtonList {{ background: {color}; color: {contrasting_text(color)}; }}")
        visible = self.visible_commands(commands)
        grouped = settings.get("grouped_view", False)
        self.buttons.grouped = grouped
        self.buttons.setDragDropMode(QAbstractItemView.DragDropMode.DragDrop if grouped
                                     else QAbstractItemView.DragDropMode.InternalMove)
        sections = ordered_group_sections(visible, settings) if grouped else [(None, visible)]
        numbers = {item["id"]: n for n, item in enumerate(commands, 1)}
        collapsed = settings.get("collapsed_groups", [])
        for group, entries in sections:
            if group is not None:
                title = group or translate("qg.ungrouped", self._language)
                marker = "▸ " if group in collapsed else "▾ "
                header = QListWidgetItem(marker + item_caption(title, settings.get("group_symbols", {}).get(group)))
                header.setData(Qt.ItemDataRole.UserRole + 1, group)
                header.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
                header.setToolTip(title)
                font = self.buttons.font()
                font.setBold(True)
                header.setFont(font)
                palette = self.buttons.palette()
                header.setBackground(palette.brush(QPalette.ColorRole.Button))
                header.setForeground(palette.brush(QPalette.ColorRole.ButtonText))
                paint_item(header, *effective_colors(settings, group))
                header.setSizeHint(self.item_size(header, True))
                self.buttons.addItem(header)
                if group in collapsed:
                    continue
            for item in entries:
                n = numbers[item["id"]]
                label = str(n) if item.get("number_label") else (item.get("name") or str(n))
                button = QListWidgetItem(item_caption(label, item.get("symbol")))
                button.setData(Qt.ItemDataRole.UserRole, item.get("id"))
                if grouped:
                    button.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable | Qt.ItemFlag.ItemIsDragEnabled)
                command = resolved_command(item, self._shell_type)
                button.setToolTip(button.text() + "\n" + (command or translate("qc.no_command", self._language)))
                button.setTextAlignment(Qt.AlignmentFlag.AlignLeading | Qt.AlignmentFlag.AlignVCenter)
                paint_item(button, *effective_colors(settings, item.get("group", ""), item))
                button.setSizeHint(self.item_size(button, False))
                self.buttons.addItem(button)
        if selected:
            for i in range(self.buttons.count()):
                if self.buttons.item(i).data(Qt.ItemDataRole.UserRole) == selected:
                    self.buttons.setCurrentRow(i)
                    break
        self._ignore_reorder = False
        self.sync_group_timer()

    def toggle_group(self, group):
        settings = self.group_settings()
        collapsed = set(settings.get("collapsed_groups", []))
        if group in collapsed:
            collapsed.remove(group)
        else:
            collapsed.add(group)
        settings["collapsed_groups"] = sorted(collapsed)
        self.populate(self._commands, self._shell_type)
        self.changed.emit()

    def show_filter_dialog(self):
        self._hide_timer.stop()
        dialog = QDialog(self)
        language = self._language
        apply_ui_direction(dialog, language)
        dialog.setWindowTitle(translate("qg.filter", language))
        dialog.resize(420, 160)
        form = QFormLayout(dialog)
        groups = QComboBox(dialog)
        groups.addItem(translate("qg.all", language), None)
        groups.addItem(translate("qg.ungrouped", language), "")
        for name in managed_group_names({**self.group_settings(), "commands": self._commands}):
            groups.addItem(name, name)
        index = groups.findData(self.group_filter)
        groups.setCurrentIndex(max(0, index))
        form.addRow(translate("qg.group", language), groups)
        search = QLineEdit(self.search_filter, dialog)
        form.addRow(translate("qg.search", language), search)
        grouped = QCheckBox(translate("qg.grouped", language), dialog)
        grouped.setChecked(bool(self.group_settings().get("grouped_view")))
        form.addRow(grouped)
        automatic = QCheckBox(translate("qg.automatic", language), dialog)
        automatic.setChecked(bool(self.group_settings().get("auto_project_groups")))
        form.addRow(automatic)
        manage = QPushButton(translate("qg.manage", language), dialog)
        manage.setEnabled(groups.currentIndex() > 1)
        groups.currentIndexChanged.connect(lambda index: manage.setEnabled(index > 1))
        manage.clicked.connect(lambda: dialog.done(4))
        form.addRow(manage)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                                   QDialogButtonBox.StandardButton.Cancel, dialog)
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText(translate("dialog.ok", language))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(translate("qc.cancel", language))
        import_button = buttons.addButton(translate("qg.import", language), QDialogButtonBox.ButtonRole.ActionRole)
        export_button = buttons.addButton(translate("qg.export", language), QDialogButtonBox.ButtonRole.ActionRole)
        export_button.setEnabled(groups.currentIndex() > 0)
        groups.currentIndexChanged.connect(lambda index: export_button.setEnabled(index > 0))
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        import_button.clicked.connect(lambda: dialog.done(2))
        export_button.clicked.connect(lambda: dialog.done(3))
        form.addRow(buttons)
        try:
            result = dialog.exec()
            if result == QDialog.DialogCode.Accepted:
                self.group_filter = groups.currentData()
                self.search_filter = search.text()
                self.group_settings()["grouped_view"] = grouped.isChecked()
                self.group_settings()["auto_project_groups"] = automatic.isChecked()
                self.populate(self._commands, self._shell_type)
                self.changed.emit()
            elif result == 4:
                self.parent().manage_quick_group(groups.currentData())
            elif result == 2:
                self.parent().import_quick_group()
            elif result == 3:
                self.parent().export_quick_group(groups.currentData())
        finally:
            dialog.deleteLater()
            self.filter_button.setChecked(self.group_filter is not None or bool(self.search_filter.strip())
                                          or bool(self.group_settings().get("auto_project_groups")))
            self.schedule_collapse()

    def selected_id(self):
        item = self.buttons.currentItem()
        return str(item.data(Qt.ItemDataRole.UserRole) or "") if item else ""

    def request_selected(self, item):
        if self.buttons.suppress_activation or self.buttons.dragging:
            return
        if item is not None and item.data(Qt.ItemDataRole.UserRole + 1) is not None:
            group = item.data(Qt.ItemDataRole.UserRole + 1)
            identity = ("group", group)
            previous_id, previous_time = self._last_requested
            now = monotonic()
            if previous_id != identity or now - previous_time >= 0.4:
                self._last_requested = (identity, now)
                # Avoid destroying the clicked item during Qt signal delivery.
                QTimer.singleShot(0, lambda: self.toggle_group(group))
            return
        command_id = str(item.data(Qt.ItemDataRole.UserRole) or "") if item else ""
        if command_id:
            # Click + DoubleClick/Activated duerfen denselben Befehl nicht
            # unmittelbar zweimal ausfuehren (z.B. Backup-Erstellung).
            previous_id, previous_time = self._last_requested
            now = monotonic()
            if previous_id == command_id and now - previous_time < 0.4:
                return
            self._last_requested = (command_id, now)
            self.commandRequested.emit(command_id)
            # Nach dem Klick liegt der Fokus noch auf der Liste. Sonst wird
            # im Auto-Hide-Modus nie ein Fokusverlust erkannt.
            QTimer.singleShot(0, self.parent().focus_active_terminal)

    def grouped_move_candidate(self, source, group, target, after):
        settings = self.group_settings()
        if not settings.get("grouped_view"):
            return None
        visible = self.visible_commands(settings["commands"])
        return move_grouped_command(settings, [item["id"] for item in visible],
                                    source, group, target, after)

    def reordered(self, *_):
        if not self._ignore_reorder and not self.group_settings().get("grouped_view"):
            self.commandsReordered.emit([
                str(self.buttons.item(i).data(Qt.ItemDataRole.UserRole))
                for i in range(self.buttons.count())
            ])

    def context_menu(self, point):
        item = self.buttons.itemAt(point)
        if item is None:
            return
        group = item.data(Qt.ItemDataRole.UserRole + 1)
        if group is not None:
            menu = QMenu(self)
            language = getattr(self.parent(), "ui_language", "de")
            appearance = menu.addAction(translate("qa.group_color", language))
            manage = menu.addAction(translate("qg.manage", language)) if group else None
            self._hide_timer.stop()
            try:
                action = menu.exec(self.buttons.mapToGlobal(point))
                if action is appearance:
                    edit_appearance(self.parent(), self, language, group=group)
                elif manage is not None and action is manage:
                    self.parent().manage_quick_group(group)
            finally:
                menu.deleteLater()
                self.schedule_collapse()
            return
        self.buttons.setCurrentItem(item)
        menu = QMenu(self)
        language = getattr(self.parent(), "ui_language", "de")
        run = menu.addAction(translate("quick.run", language))
        edit = menu.addAction(translate("quick.edit", language))
        draft = menu.addAction(translate("qg.to_editor", language))
        duplicate = menu.addAction(translate("quick.duplicate", language))
        remove = menu.addAction(translate("quick.remove", language))
        appearance = menu.addAction(translate("qa.command_color", language))
        self._hide_timer.stop()
        try:
            action = menu.exec(self.buttons.mapToGlobal(point))
            if action is run:
                self.request_selected(item)
            elif action is edit:
                self.parent().edit_quick_command(self.selected_id())
            elif action is draft:
                self.parent().quick_command_to_editor(self.selected_id())
            elif action is duplicate:
                self.parent().duplicate_quick_command(self.selected_id())
            elif action is remove:
                self.remove_requested()
            elif action is appearance:
                edit_appearance(self.parent(), self, language, command_id=self.selected_id())
        finally:
            menu.deleteLater()
            self.schedule_collapse()

    def add_requested(self):
        self._hide_timer.stop()
        self.parent().add_quick_command()
        self.schedule_collapse()

    def remove_requested(self):
        self._hide_timer.stop()
        command_id = self.selected_id()
        if not command_id and self.buttons.currentItem() is None and self.buttons.count():
            command_id = self.buttons.item(self.buttons.count() - 1).data(Qt.ItemDataRole.UserRole)
        if command_id:
            self.parent().remove_quick_command(command_id)
        self.schedule_collapse()

    def toggle_pin(self):
        self.set_pinned(not self._pinned)
        if not self._pinned:
            # Ein QPushButton behaelt nach dem Klick den Tastaturfokus.
            # Ohne diese Rueckgabe ans Terminal klappt die Leiste beim
            # anschliessenden Mausverlassen niemals automatisch ein.
            QTimer.singleShot(0, self.parent().focus_active_terminal)

    def set_pinned(self, pinned: bool, *, emit=True):
        self._pinned = bool(pinned)
        self.pin.setText("📌" if self._pinned else "○")
        self._refresh_pin_tooltip()
        if self._pinned:
            self.expand()
        else:
            self.schedule_collapse()
        if emit:
            self.changed.emit()

    def set_compact(self, compact: bool):
        self._compact = bool(compact)
        self._apply_width()
        self.resize_items()

    @property
    def horizontal(self):
        return self._side in ("top", "bottom")

    def item_size(self, item, header):
        height = (26 if self._compact else 30) if header else (23 if self._compact else 25)
        width = max(60, min(320, self.buttons.fontMetrics().horizontalAdvance(item.text()) + 18)) if self.horizontal else 42
        return QSize(width, height)

    def resize_items(self):
        for index in range(self.buttons.count()):
            item = self.buttons.item(index)
            item.setSizeHint(self.item_size(item, item.data(Qt.ItemDataRole.UserRole + 1) is not None))

    def configure_side(self, side):
        self._side = dock_side(side)
        horizontal = self.horizontal
        self.outer.setDirection(QBoxLayout.Direction.TopToBottom if horizontal else QBoxLayout.Direction.LeftToRight)
        self.panel_layout.setDirection(QBoxLayout.Direction.LeftToRight if horizontal else QBoxLayout.Direction.TopToBottom)
        self.buttons.setFlow(QListView.Flow.LeftToRight if horizontal else QListView.Flow.TopToBottom)
        self.buttons.setWrapping(False)
        self.buttons.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded if horizontal else Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.buttons.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff if horizontal else Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.handle.setText({"left": "❯", "right": "❮", "top": "▼", "bottom": "▲"}[self._side])
        self.handle.setMinimumSize(0, 0)
        self.handle.setMaximumSize(16777215, 16777215)
        if horizontal:
            self.handle.setFixedHeight(27)
        else:
            self.handle.setFixedWidth(27)
        for button in (self.add_button, self.remove_button):
            button.setMinimumWidth(0)
            button.setMaximumWidth(16777215)
            if horizontal:
                button.setFixedWidth(27)
        self.resize_grip.setMinimumSize(0, 0)
        self.resize_grip.setMaximumSize(16777215, 16777215)
        self.resize_grip.setFixedWidth(5)
        self._position_resize_grip(None)
        self._apply_width()
        self.resize_items()

    def _position_resize_grip(self, area):
        self.outer.removeWidget(self.resize_grip)
        if self._side in ("right", "bottom"):
            self.outer.insertWidget(0, self.resize_grip)
        else:
            self.outer.addWidget(self.resize_grip)

    def _apply_width(self):
        self._resize_drag = None
        self.setMinimumSize(0, 0)
        self.setMaximumSize(16777215, 16777215)
        self.panel.setVisible(self._expanded)
        self.handle.setVisible(not self._expanded)
        self.resize_grip.setVisible(self._expanded and not self.horizontal)
        self.title.setVisible(not self._compact and not self.horizontal)
        if self.horizontal:
            self.setFixedHeight((66 if self._compact else 76) if self._expanded else 27)
        else:
            width = self._widths[dock_width_key(self._compact)] if self._expanded else 27
            self.setFixedWidth(width)
            self.setMinimumHeight(24)

    def _resize_from_mouse(self, event):
        kind = event.type()
        if kind == QEvent.Type.MouseButtonPress and event.button() == Qt.MouseButton.LeftButton:
            if not self._expanded or self.horizontal:
                return False
            self._hide_timer.stop()
            x = event.globalPosition().x()
            grip_x = self.resize_grip.mapToGlobal(self.resize_grip.rect().center()).x()
            center_x = self.mapToGlobal(self.rect().center()).x()
            direction = 1 if grip_x >= center_x else -1
            key = dock_width_key(self._compact)
            self._resize_drag = (x, self.width(), direction, key)
            return True
        if self._resize_drag is None:
            return False
        start_x, start_width, direction, key = self._resize_drag
        if kind in (QEvent.Type.MouseMove, QEvent.Type.MouseButtonRelease):
            if kind == QEvent.Type.MouseButtonRelease and event.button() != Qt.MouseButton.LeftButton:
                return False
            width = normalized_dock_width(start_width + round(direction * (event.globalPosition().x() - start_x)), self._compact)
            if kind == QEvent.Type.MouseMove:
                if event.buttons() & Qt.MouseButton.LeftButton:
                    self.setFixedWidth(width)
                return True
            self._resize_drag = None
            self.setFixedWidth(width)
            if width != self._widths[key]:
                self._widths[key] = width
                self.group_settings()[key] = width
                self.changed.emit()
            self.schedule_collapse()
            return True
        if kind in (QEvent.Type.UngrabMouse, QEvent.Type.Hide):
            self._resize_drag = None
            self._apply_width()
            self.schedule_collapse()
        return False

    def expand(self):
        self._hide_timer.stop()
        if not self.isVisible():
            self.show()
        self._expanded = True
        self._apply_width()
        if self.group_settings().get("auto_project_groups") and self.group_settings().get("group_projects"):
            self.refresh_project_context()
        self.sync_group_timer()
        self.changed.emit()

    def collapse(self):
        if self._pinned:
            return
        self._expanded = False
        self._apply_width()
        self.sync_group_timer()
        self.changed.emit()

    def collapse_if_unfocused(self):
        if self._pinned or not self._expanded or not self.isVisible() or self._resize_drag is not None or self.buttons.dragging:
            return
        at_mouse = QApplication.widgetAt(QCursor.pos())
        in_dock = at_mouse is not None and (at_mouse is self or self.isAncestorOf(at_mouse))
        active_focus = QApplication.focusWidget()
        in_focus = active_focus is not None and (active_focus is self or self.isAncestorOf(active_focus))
        if not in_dock and not in_focus and QApplication.activeModalWidget() is None and QApplication.activePopupWidget() is None:
            self.collapse()

    def schedule_collapse(self):
        if not self._pinned and self._expanded and self._resize_drag is None and not self.buttons.dragging:
            self._hide_timer.start()

    def _focus_changed(self, *_):
        self.schedule_collapse()

    def eventFilter(self, watched, event):
        if watched is self.resize_grip and self._resize_from_mouse(event):
            return True
        if event.type() in (QEvent.Type.Enter, QEvent.Type.HoverEnter):
            self._hide_timer.stop()
            if watched is self.handle and not self._expanded:
                self.expand()
        elif event.type() in (QEvent.Type.Leave, QEvent.Type.HoverLeave):
            self.schedule_collapse()
        return super().eventFilter(watched, event)
