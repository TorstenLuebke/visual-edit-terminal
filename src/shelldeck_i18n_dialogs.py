"""Localized Qt dialogs, keeping user input and confirmation semantics intact."""
from PySide6.QtCore import QCoreApplication, Qt
from PySide6.QtWidgets import (QDialog, QInputDialog, QMessageBox, QComboBox,
                               QDialogButtonBox, QFormLayout, QLabel, QAbstractButton, QGroupBox)

from shelldeck_i18n import translate
from shelldeck_rtl import apply_ui_direction


def localized_text_input(parent, title, prompt, language, *, items=None,
                         editable=False, text=""):
    """Return (value, accepted), equivalent to the corresponding QInputDialog helper."""
    dialog = QInputDialog(parent)
    dialog.setWindowTitle(title)
    dialog.setLabelText(prompt)
    dialog.setInputMode(QInputDialog.InputMode.TextInput)
    if items is not None:
        dialog.setComboBoxItems(list(items))
        dialog.setComboBoxEditable(editable)
        if items:
            dialog.setTextValue(items[0])
    else:
        dialog.setTextValue(text)
    dialog.setOkButtonText(translate("dialog.ok", language))
    dialog.setCancelButtonText(translate("qc.cancel", language))
    try:
        accepted = dialog.exec() == QDialog.DialogCode.Accepted
        return dialog.textValue(), accepted
    finally:
        dialog.deleteLater()


def localized_warning(parent, title, text, language):
    dialog = QMessageBox(parent)
    apply_ui_direction(dialog, language)
    dialog.setIcon(QMessageBox.Icon.Warning)
    dialog.setWindowTitle(title)
    dialog.setTextFormat(Qt.TextFormat.PlainText)
    dialog.setText(text)
    dialog.setStandardButtons(QMessageBox.StandardButton.Ok)
    dialog.button(QMessageBox.StandardButton.Ok).setText(translate("dialog.ok", language))
    try:
        dialog.exec()
    finally:
        dialog.deleteLater()


def localized_information(parent, title, text, language):
    dialog = QMessageBox(parent)
    apply_ui_direction(dialog, language)
    dialog.setIcon(QMessageBox.Icon.Information)
    dialog.setWindowTitle(title)
    dialog.setTextFormat(Qt.TextFormat.PlainText)
    dialog.setText(text)
    dialog.setStandardButtons(QMessageBox.StandardButton.Ok)
    dialog.button(QMessageBox.StandardButton.Ok).setText(translate("dialog.ok", language))
    try:
        dialog.exec()
    finally:
        dialog.deleteLater()


def localized_question(parent, title, text, language, *, default_no=True, warning=False):
    dialog = QMessageBox(parent)
    dialog.setIcon(QMessageBox.Icon.Warning if warning else QMessageBox.Icon.Question)
    dialog.setWindowTitle(title)
    dialog.setTextFormat(Qt.TextFormat.PlainText)
    dialog.setText(text)
    dialog.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
    dialog.button(QMessageBox.StandardButton.Yes).setText(translate("qc.yes", language))
    dialog.button(QMessageBox.StandardButton.No).setText(translate("qc.no", language))
    if default_no:
        dialog.setDefaultButton(QMessageBox.StandardButton.No)
    dialog.setEscapeButton(QMessageBox.StandardButton.No)
    try:
        return dialog.exec() == QMessageBox.StandardButton.Yes
    finally:
        dialog.deleteLater()


def localized_int_input(parent, title, prompt, value, minimum, maximum, step, *, language):
    """Integer dialog with the same limits and cancellation semantics as getInt."""
    dialog = QInputDialog(parent)
    dialog.setWindowTitle(title)
    dialog.setLabelText(prompt)
    dialog.setInputMode(QInputDialog.InputMode.IntInput)
    dialog.setIntRange(minimum, maximum)
    dialog.setIntStep(step)
    dialog.setIntValue(value)
    dialog.setOkButtonText(translate("dialog.ok", language))
    dialog.setCancelButtonText(translate("qc.cancel", language))
    try:
        accepted = dialog.exec() == QDialog.DialogCode.Accepted
        return dialog.intValue(), accepted
    finally:
        dialog.deleteLater()


def localize_dialog_buttons(dialog, language):
    """Localize standard confirmation buttons without changing their roles."""
    for box in dialog.findChildren(QDialogButtonBox):
        for role, key in ((QDialogButtonBox.StandardButton.Ok, "dialog.ok"),
                          (QDialogButtonBox.StandardButton.Cancel, "qc.cancel")):
            button = box.button(role)
            if button is not None:
                button.setText(translate(key, language))


def localized_choice_input(parent, title, prompt, items, current, language):
    """Select a stable identifier, never a translated display string."""
    dialog = QDialog(parent)
    dialog.setWindowTitle(title)
    layout = QFormLayout(dialog)
    combo = QComboBox(dialog)
    for identifier, label in items:
        combo.addItem(label, identifier)
    index = combo.findData(current)
    if index >= 0:
        combo.setCurrentIndex(index)
    label = QLabel(prompt, dialog)
    label.setWordWrap(True)
    layout.addRow(label)
    layout.addRow(combo)
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                               QDialogButtonBox.StandardButton.Cancel, dialog)
    layout.addRow(buttons)
    localize_dialog_buttons(dialog, language)
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    try:
        accepted = dialog.exec() == QDialog.DialogCode.Accepted
        return combo.currentData(), accepted
    finally:
        dialog.deleteLater()


def standard_dialog_labels(context, language):
    """Known Qt 6 label sources; translate display text, not font/color data."""
    if context == "QColorDialog":
        return (
            ("&Basic colors", translate("standard.color_basic", language)),
            ("&Custom colors", translate("standard.color_custom", language)),
            ("&Add to Custom Colors", translate("standard.color_add", language)),
            ("&Pick Screen Color", translate("standard.color_pick", language)),
            ("Hu&e:", translate("standard.hue", language)),
            ("&Sat:", translate("standard.saturation", language)),
            ("&Val:", translate("standard.value", language)),
            ("&Red:", translate("standard.red", language)),
            ("&Green:", translate("standard.green", language)),
            ("Bl&ue:", translate("standard.blue", language)),
            ("A&lpha channel:", translate("standard.alpha", language)),
            ("&HTML:", translate("standard.html", language)),
        )
    if context == "QFontDialog":
        return (
            ("&Font", translate("standard.font", language)),
            ("Font st&yle", translate("standard.style", language)),
            ("&Size", translate("standard.size", language)),
            ("Effects", translate("standard.effects", language)),
            ("Stri&keout", translate("standard.strikeout", language)),
            ("&Underline", translate("standard.underline", language)),
            ("Sample", translate("standard.sample", language)),
            ("Wr&iting System", translate("standard.writing_system", language)),
        )
    raise ValueError(f"Unsupported standard dialog: {context}")


def _with_mnemonic(source, label, used):
    """Keep the original Qt keyboard mnemonic, also in non-Latin scripts."""
    if "&" not in source:
        return label
    preferred = source[source.index("&") + 1:source.index("&") + 2].casefold()
    if preferred in used or not preferred.isascii() or not preferred.isalpha():
        return label
    used.add(preferred)
    for i, char in enumerate(label):
        if char.casefold() == preferred:
            return label[:i] + "&" + label[i:]
    return f"{label} (&{preferred.upper()})"

def localize_standard_dialog(dialog, context, language):
    """Localize only this dialog's labels; never install a global QTranslator.

    Match both Qt's English source and its current translation, so this also
    works when ShellDeck shares a QApplication with another program.
    Font names, editable fields, writing-system data and color values are not
    inspected or changed. Native OS dialogs are deliberately not scanned.
    """
    replacements = {}
    used = set()
    for source, label in standard_dialog_labels(context, language):
        text = _with_mnemonic(source, label, used)
        replacements[source] = text
        replacements[QCoreApplication.translate(context, source)] = text
    for widget_type in (QLabel, QAbstractButton):
        for widget in dialog.findChildren(widget_type):
            if widget.text() in replacements:
                widget.setText(replacements[widget.text()])
    for group in dialog.findChildren(QGroupBox):
        if group.title() in replacements:
            group.setTitle(replacements[group.title()])
    localize_dialog_buttons(dialog, language)


def localized_multiline_input(parent, title, prompt, text, language):
    """Edit arbitrary multi-line input without changing the text on cancellation."""
    dialog = QInputDialog(parent)
    dialog.setWindowTitle(title)
    dialog.setLabelText(prompt)
    dialog.setInputMode(QInputDialog.InputMode.TextInput)
    dialog.setOption(QInputDialog.InputDialogOption.UsePlainTextEditForTextInput)
    dialog.setTextValue(text)
    dialog.setOkButtonText(translate("dialog.ok", language))
    dialog.setCancelButtonText(translate("qc.cancel", language))
    try:
        accepted = dialog.exec() == QDialog.DialogCode.Accepted
        return dialog.textValue(), accepted
    finally:
        dialog.deleteLater()
