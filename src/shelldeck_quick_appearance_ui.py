"""Small reusable Qt controls for optional quick-command appearance."""
from PySide6.QtGui import QColor, QBrush
from PySide6.QtWidgets import QColorDialog, QDialog, QHBoxLayout, QPushButton, QWidget
from shelldeck_i18n import translate
from shelldeck_i18n_dialogs import localize_standard_dialog
from shelldeck_rtl import apply_ui_direction
from shelldeck_quick_appearance import color_value, contrasting_text


def paint_item(item, color, foreground=None):
    color = color_value(color)
    foreground = color_value(foreground) or contrasting_text(color)
    if color:
        item.setBackground(QBrush(QColor(color)))
    if foreground:
        item.setForeground(QBrush(QColor(foreground)))
    item.setData(COLOR_ROLE, [color, foreground])


class ColorChoice(QWidget):
    def __init__(self, value, language, parent=None):
        super().__init__(parent)
        self.language = language
        self.value = color_value(value)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.pick = QPushButton(self)
        self.reset = QPushButton("↻", self)
        self.reset.setToolTip(translate("qa.reset_color", language))
        self.pick.setAccessibleName(translate("settings.colors", language))
        self.pick.setAutoDefault(False)
        self.reset.setAutoDefault(False)
        self.pick.clicked.connect(self.choose)
        self.reset.clicked.connect(self.clear)
        layout.addWidget(self.pick, 1)
        layout.addWidget(self.reset)
        self.refresh()

    def refresh(self):
        if self.value:
            self.pick.setText(self.value)
        else:
            self.pick.setText(translate("settings.colors", self.language))
        self.pick.setStyleSheet("" if not self.value else
            f"QPushButton {{ background: {self.value}; color: {contrasting_text(self.value)}; }}")
        self.reset.setEnabled(bool(self.value))

    def clear(self):
        self.value = ""
        self.refresh()

    def choose(self):
        picker = QColorDialog(QColor(self.value or "#4477aa"), self)
        picker.setOption(QColorDialog.ColorDialogOption.DontUseNativeDialog, True)
        picker.setWindowTitle(translate("settings.colors", self.language))
        apply_ui_direction(picker, self.language)
        localize_standard_dialog(picker, "QColorDialog", self.language)
        try:
            if picker.exec() == QDialog.DialogCode.Accepted:
                self.value = color_value(picker.selectedColor().name())
                self.refresh()
        finally:
            picker.deleteLater()


# Explicit painting is needed: the application's QListWidget::item QSS can
# override Qt's BackgroundRole/ForegroundRole. Keep custom colors even when
# selected; show selection/focus by a contrasting border instead.
from PySide6.QtCore import Qt
from PySide6.QtGui import QPen
from PySide6.QtWidgets import QStyledItemDelegate, QStyle, QStyleOptionViewItem, QComboBox, QFormLayout, QDialogButtonBox
from shelldeck_quick_appearance import SYMBOLS

COLOR_ROLE = int(Qt.ItemDataRole.UserRole) + 10


class AppearanceDelegate(QStyledItemDelegate):
    def paint(self, painter, option, index):
        colors = index.data(COLOR_ROLE)
        if not colors or not any(colors):
            super().paint(painter, option, index)
            return
        opt = QStyleOptionViewItem(option)
        self.initStyleOption(opt, index)
        bg, fg = colors
        palette = opt.palette
        background = QColor(bg) if bg else palette.base().color()
        foreground = QColor(fg) if fg else palette.text().color()
        selected = bool(opt.state & (QStyle.StateFlag.State_Selected | QStyle.StateFlag.State_MouseOver))
        rect = opt.rect.adjusted(1, 1, -2, -2)
        painter.save()
        try:
            painter.setClipRect(opt.rect)
            painter.setBrush(background)
            border = QColor(contrasting_text(background.name())) if selected else palette.mid().color()
            painter.setPen(QPen(border, 2 if selected else 1))
            painter.drawRoundedRect(rect, 3, 3)
            painter.setFont(opt.font)
            painter.setPen(foreground)
            content = rect.adjusted(4, 0, -4, 0)
            text = opt.fontMetrics.elidedText(opt.text, opt.textElideMode, max(0, content.width()))
            painter.drawText(content, int(QStyle.visualAlignment(opt.direction, opt.displayAlignment)), text)
        finally:
            painter.restore()


def appearance_dialog(parent, language, title, background, foreground, symbol):
    dialog = QDialog(parent)
    apply_ui_direction(dialog, language)
    dialog.setWindowTitle(title)
    form = QFormLayout(dialog)
    bg = ColorChoice(background, language, dialog)
    fg = ColorChoice(foreground, language, dialog)
    icons = QComboBox(dialog)
    for value in SYMBOLS:
        icons.addItem(value or '—', value)
    icons.setCurrentIndex(max(0, icons.findData(symbol)))
    form.addRow(translate('qa.background', language), bg)
    form.addRow(translate('qa.foreground', language), fg)
    form.addRow(translate('qa.symbol', language), icons)
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, dialog)
    buttons.button(QDialogButtonBox.StandardButton.Ok).setText(translate('dialog.ok', language))
    buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(translate('qc.cancel', language))
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    form.addRow(buttons)
    try:
        if dialog.exec() == QDialog.DialogCode.Accepted:
            return bg.value, fg.value, icons.currentData()
        return None
    finally:
        dialog.deleteLater()


def edit_appearance(owner, parent, language, *, group=None, command_id=None):
    from shelldeck_quick_commands import save_quick_commands
    from shelldeck_i18n_dialogs import localized_warning
    data = owner.quick_commands_data
    if group is not None:
        keys = ('group_colors', 'group_text_colors', 'group_symbols')
        values = [data.get(key, {}).get(group) for key in keys]
        choice = appearance_dialog(parent, language, translate('qa.group_color', language), *values)
        if choice is None:
            return False
        candidate = dict(data)
        for key, value in zip(keys, choice):
            values = dict(data.get(key, {}))
            if value:
                values[group] = value
            else:
                values.pop(group, None)
            candidate[key] = values
    else:
        item = next((entry for entry in data['commands'] if entry['id'] == command_id), None)
        if item is None:
            return False
        keys = ('color', 'text_color', 'symbol')
        choice = appearance_dialog(parent, language, translate('qa.command_color', language),
                                   *(item.get(key) for key in keys))
        if choice is None:
            return False
        updated = dict(item)
        for key, value in zip(keys, choice):
            if value:
                updated[key] = value
            else:
                updated.pop(key, None)
        candidate = {**data, 'commands': [updated if entry is item else entry for entry in data['commands']]}
    try:
        save_quick_commands(owner.quick_commands_store_file, candidate)
    except OSError:
        localized_warning(parent, translate('view.manage', language), translate('qg.file_error', language), language)
        return False
    owner.quick_commands_data = candidate
    owner.refresh_quick_commands()
    return True
