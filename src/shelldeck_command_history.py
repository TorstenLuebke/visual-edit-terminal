import csv
from shelldeck_i18n import translate
from datetime import datetime, timedelta
from pathlib import Path

from PySide6.QtCore import QAbstractTableModel, QDate, QSortFilterProxyModel, Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (
    QApplication, QComboBox, QDateEdit, QDialog, QFileDialog, QHBoxLayout,
    QLabel, QLineEdit, QMenu, QPushButton, QTableView, QVBoxLayout,
)


COLUMNS = ("Datum", "Zeit", "Status", "Shell", "Befehl", "Ordner", "Dauer", "Exit-Code")


def history_status_labels(language):
    return {
        "alle": translate("hist.all", language),
        "erfolgreich": translate("hist.success", language),
        "fehler": translate("hist.error", language),
        "abgebrochen": translate("hist.cancelled", language),
        "unbekannt": translate("hist.unknown", language),
        "läuft": translate("hist.running", language),
    }


def history_columns(language):
    return (
        translate("hist.date", language), translate("hist.time", language),
        translate("hist.status", language), translate("hist.shell", language),
        translate("hist.command", language), translate("hist.folder", language),
        translate("hist.duration", language), translate("hist.exit", language),
    )


def command_text(entry):
    return str(entry.get("command") or entry.get("original_command") or entry.get("sent_command") or "").strip()


def entry_timestamp(entry):
    value = entry.get("started_at")
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return datetime.fromisoformat(str(value or "")).timestamp()
    except (TypeError, ValueError):
        return 0.0


class CommandHistoryModel(QAbstractTableModel):
    def __init__(self, owner):
        super().__init__(owner)
        self.owner = owner
        self.entries = []
        self.language = "de"

    def set_entries(self, entries):
        self.beginResetModel()
        self.entries = list(entries or [])
        self.endResetModel()

    def rowCount(self, parent=None):
        return len(self.entries)

    def columnCount(self, parent=None):
        return len(COLUMNS)

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):
        if role == Qt.ItemDataRole.DisplayRole and orientation == Qt.Orientation.Horizontal:
            return history_columns(self.language)[section] if 0 <= section < len(COLUMNS) else None
        return None

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid() or not (0 <= index.row() < len(self.entries)):
            return None
        entry = self.entries[index.row()]
        timestamp = entry_timestamp(entry)
        dt = datetime.fromtimestamp(timestamp) if timestamp else None
        duration_ms = int(entry.get("duration_ms") or round(float(entry.get("duration") or 0) * 1000))
        exit_code = entry.get("exit_code")
        values = (
            dt.strftime("%d.%m.%Y") if dt else "",
            dt.strftime("%H:%M:%S") if dt else "",
            str(entry.get("status") or ""),
            str(entry.get("shell_type") or ""),
            command_text(entry),
            str(entry.get("working_directory") or ""),
            f"{duration_ms / 1000:.2f} s",
            "" if exit_code is None else str(exit_code),
        )
        if role == Qt.ItemDataRole.DisplayRole:
            if index.column() == 2:
                return history_status_labels(self.language).get(values[2].casefold(), values[2])
            return values[index.column()]
        if role == Qt.ItemDataRole.UserRole:
            if index.column() in (0, 1):
                return timestamp
            if index.column() == 6:
                return duration_ms
            if index.column() == 7:
                return -1 if exit_code is None else int(exit_code)
            return values[index.column()].casefold()
        return None


class CommandHistoryProxy(QSortFilterProxyModel):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.search_text = ""
        self.status_text = "alle"
        self.shell_text = "alle"
        self.date_from = QDate.currentDate().addDays(-30)
        self.date_to = QDate.currentDate()
        self.setSortRole(Qt.ItemDataRole.UserRole)

    def filterAcceptsRow(self, source_row, source_parent):
        model = self.sourceModel()
        entry = model.entries[source_row]
        search_space = f"{command_text(entry)} {entry.get('working_directory', '')}".casefold()
        if self.search_text and self.search_text not in search_space:
            return False
        status = str(entry.get("status") or "").casefold()
        if self.status_text != "alle" and status != self.status_text:
            return False
        shell = str(entry.get("shell_type") or "").casefold()
        if self.shell_text != "alle" and shell != self.shell_text:
            return False
        timestamp = entry_timestamp(entry)
        if timestamp:
            day = QDateTime_from_timestamp(timestamp)
            if day < self.date_from or day > self.date_to:
                return False
        return True


def QDateTime_from_timestamp(timestamp):
    dt = datetime.fromtimestamp(timestamp)
    return QDate(dt.year, dt.month, dt.day)


class CommandHistoryDialog(QDialog):
    def __init__(self, owner):
        super().__init__(owner)
        self.owner = owner
        self.resize(1100, 650)
        self.setModal(False)

        layout = QVBoxLayout(self)
        filters = QHBoxLayout()
        self.search = QLineEdit(self)
        self.status = QComboBox(self)
        for value in ("alle", "erfolgreich", "fehler", "abgebrochen"):
            self.status.addItem(value, value)
        self.shell = QComboBox(self)
        self.from_date = QDateEdit(QDate.currentDate().addDays(-30), self)
        self.to_date = QDateEdit(QDate.currentDate(), self)
        for edit in (self.from_date, self.to_date):
            edit.setCalendarPopup(True)
        filters.addWidget(self.search, 1)
        self.status_label = QLabel(self)
        filters.addWidget(self.status_label)
        filters.addWidget(self.status)
        self.shell_label = QLabel(self)
        filters.addWidget(self.shell_label)
        filters.addWidget(self.shell)
        self.from_label = QLabel(self)
        filters.addWidget(self.from_label)
        filters.addWidget(self.from_date)
        self.to_label = QLabel(self)
        filters.addWidget(self.to_label)
        filters.addWidget(self.to_date)
        layout.addLayout(filters)

        self.model = CommandHistoryModel(self)
        self.proxy = CommandHistoryProxy(self)
        self.proxy.setSourceModel(self.model)
        self.table = QTableView(self)
        self.table.setModel(self.proxy)
        self.table.setSortingEnabled(True)
        self.table.setSelectionBehavior(QTableView.SelectionBehavior.SelectRows)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        self.table.doubleClicked.connect(self.load_selected)
        layout.addWidget(self.table, 1)

        footer = QHBoxLayout()
        self.count_label = QLabel(self)
        footer.addWidget(self.count_label)
        footer.addStretch(1)
        self.export_button = QPushButton(self)
        self.export_button.clicked.connect(self.export_csv)
        footer.addWidget(self.export_button)
        layout.addLayout(footer)

        self.search.textChanged.connect(self.update_filter)
        self.status.currentIndexChanged.connect(self.update_filter)
        self.shell.currentIndexChanged.connect(self.update_filter)
        self.from_date.dateChanged.connect(self.update_filter)
        self.to_date.dateChanged.connect(self.update_filter)
        self.set_ui_language(getattr(owner, "ui_language", "de"))
        self.refresh()

    def set_ui_language(self, language):
        self.language = language
        self.setWindowTitle(translate("hist.title", language))
        self.search.setPlaceholderText(translate("hist.search", language))
        self.status_label.setText(translate("hist.status", language) + ":")
        self.shell_label.setText(translate("hist.shell", language) + ":")
        self.from_label.setText(translate("hist.from", language))
        self.to_label.setText(translate("hist.to", language))
        self.export_button.setText(translate("hist.export", language))
        labels = history_status_labels(language)
        for combo in (self.status, self.shell):
            previous = combo.blockSignals(True)
            try:
                for index in range(combo.count()):
                    value = combo.itemData(index)
                    if combo is self.status or value == "alle":
                        combo.setItemText(index, labels.get(value, value))
            finally:
                combo.blockSignals(previous)
        self.model.language = language
        self.model.headerDataChanged.emit(Qt.Orientation.Horizontal, 0, len(COLUMNS) - 1)
        if self.model.rowCount():
            self.model.dataChanged.emit(self.model.index(0, 2),
                                        self.model.index(self.model.rowCount() - 1, 2),
                                        [Qt.ItemDataRole.DisplayRole])
        self.update_filter()

    def refresh(self):
        entries = list(getattr(self.owner, "command_history_entries", []))
        self.model.set_entries(entries)
        shells = sorted({str(item.get("shell_type") or "").strip() for item in entries if str(item.get("shell_type") or "").strip()})
        current = self.shell.currentData() or "alle"
        self.shell.blockSignals(True)
        self.shell.clear()
        self.shell.addItem(translate("hist.all", self.language), "alle")
        for shell in shells:
            self.shell.addItem(shell, shell)
        self.shell.setCurrentIndex(max(0, self.shell.findData(current)))
        self.shell.blockSignals(False)
        self.update_filter()

    def update_filter(self):
        self.proxy.search_text = self.search.text().strip().casefold()
        self.proxy.status_text = str(self.status.currentData() or "alle").casefold()
        self.proxy.shell_text = str(self.shell.currentData() or "alle").casefold()
        self.proxy.date_from = self.from_date.date()
        self.proxy.date_to = self.to_date.date()
        self.proxy.invalidateFilter()
        self.count_label.setText(translate("hist.count", self.language).format(count=self.proxy.rowCount()))

    def selected_entry(self):
        index = self.table.currentIndex()
        if not index.isValid():
            return None
        source = self.proxy.mapToSource(index)
        return self.model.entries[source.row()]

    def load_selected(self, index=None):
        entry = self.selected_entry()
        tab = self.owner.current_terminal()
        if entry and tab is not None:
            tab.input_line.setPlainText(command_text(entry))
            tab.input_line.setFocus()

    def show_context_menu(self, pos):
        entry = self.selected_entry()
        menu = QMenu(self)
        language = getattr(self.owner, "ui_language", "de")
        load_action = QAction(translate("history.load", language), menu)
        copy_action = QAction(translate("history.clipboard", language), menu)
        delete_action = QAction(translate("history.delete_entry", language), menu)
        delete_filtered_action = QAction(translate("history.delete_filtered", language), menu)
        load_action.setEnabled(entry is not None)
        copy_action.setEnabled(entry is not None)
        delete_action.setEnabled(entry is not None)
        load_action.triggered.connect(self.load_selected)
        copy_action.triggered.connect(lambda: QApplication.clipboard().setText(command_text(entry)) if entry else None)
        delete_action.triggered.connect(lambda: self.delete_entries([entry]) if entry else None)
        delete_filtered_action.triggered.connect(self.delete_filtered)
        for action in (load_action, copy_action, delete_action, delete_filtered_action):
            menu.addAction(action)
        try:
            menu.exec(self.table.viewport().mapToGlobal(pos))
        finally:
            menu.deleteLater()

    def delete_entries(self, entries):
        identities = {id(item) for item in entries}
        self.owner.command_history_entries = [item for item in self.owner.command_history_entries if id(item) not in identities]
        self.owner.save_command_history()
        self.owner.refresh_command_history_views()
        self.refresh()

    def delete_filtered(self):
        entries = []
        for row in range(self.proxy.rowCount()):
            source = self.proxy.mapToSource(self.proxy.index(row, 0))
            entries.append(self.model.entries[source.row()])
        self.delete_entries(entries)

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, translate("hist.export_title", self.language), "befehlsverlauf.csv", translate("hist.export_filter", self.language))
        if not path:
            return
        try:
            with Path(path).open("w", encoding="utf-8-sig", newline="") as handle:
                writer = csv.writer(handle, delimiter=";")
                writer.writerow(COLUMNS)
                for row in range(self.proxy.rowCount()):
                    source = self.proxy.mapToSource(self.proxy.index(row, 0))
                    entry = self.model.entries[source.row()]
                    # Keep the existing CSV schema and stored status independent of UI language.
                    writer.writerow([str(entry.get("status") or "") if column == 2 else
                                     self.model.data(self.model.index(source.row(), column))
                                     for column in range(len(COLUMNS))])
        except OSError as exc:
            self.owner.show_status(translate("hist.export_error", self.language).format(error=exc))
