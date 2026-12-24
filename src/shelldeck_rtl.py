"""Per-window RTL policy. Never change QApplication layout direction."""
from PySide6.QtCore import QEvent, QObject, QRect, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPalette
from PySide6.QtWidgets import (QApplication, QDialog, QMenu, QStyle,
                               QStyleOptionMenuItem, QWidgetAction)

from shelldeck_i18n import text_direction


def apply_ui_direction(widget, language):
    direction = (Qt.LayoutDirection.RightToLeft if text_direction(language) == 'rtl'
                 else Qt.LayoutDirection.LeftToRight)
    widget.setLayoutDirection(direction)


def keep_technical_ltr(widget):
    """Pin the editor/viewport without changing its text or document options."""
    widget.setLayoutDirection(Qt.LayoutDirection.LeftToRight)


class WindowDirectionScope(QObject):
    """Owned popup windows do not reliably inherit QWidget layout direction.

    Observe only Show events for ShellDeck-owned menus/dialogs; never change
    other application windows or global Qt settings. QObject ownership removes
    the filter on destruction. Native OS dialogs may use system direction.
    """

    def __init__(self, root, language):
        super().__init__(root)
        self.language = language
        QApplication.instance().installEventFilter(self)
        self.set_language(language)

    def set_language(self, language):
        self.language = language
        root = self.parent()
        apply_ui_direction(root, language)
        for kind in (QDialog, QMenu):
            for popup in root.findChildren(kind):
                if popup.isVisible():
                    apply_ui_direction(popup, language)

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.Show and isinstance(watched, (QDialog, QMenu)):
            root = self.parent()
            owner = watched.parentWidget()
            while owner is not None:
                if owner is root:
                    apply_ui_direction(watched, self.language)
                    break
                owner = owner.parentWidget()
        return False


class RightAlignedMenu(QMenu):
    """Keep native QMenu actions and painting, align only their RTL labels.

    Qt's styled CE_MenuItem can use AlignLeft even with a RTL option.
    Let Qt paint selection, checks, icons and arrows, but replace the label
    for fully visible ordinary rows. Scrollable/custom rows stay native.
    Never change QAction text, shortcuts, connections or input handling.
    """

    def initStyleOption(self, option, action):
        super().initStyleOption(option, action)
        labels = getattr(self, "_rtl_paint_labels", None)
        if labels is None or action not in labels:
            return
        # Keep the original data for the second paint pass. The option is
        # only modified during paintEvent, never during size calculation.
        text, _, shortcut = option.text.partition("\t")
        rect = labels[action][0]
        fm = QFontMetrics(option.font)
        style = self.style()
        icon_space = max(option.maxIconWidth, style.pixelMetric(
            QStyle.PixelMetric.PM_IndicatorWidth, option, self) if option.menuHasCheckableItems else 0)
        # ShellDeck's menu stylesheet uses 22 px horizontal padding.
        # Leave space for the mirrored check/icon column and submenu arrow.
        left = 22 + (style.pixelMetric(QStyle.PixelMetric.PM_SmallIconSize, option, self)
                     if option.menuItemType == QStyleOptionMenuItem.MenuItemType.SubMenu else 0)
        right = 22 + icon_space
        area = rect.adjusted(left, 0, -right, 0)
        shortcut_width = fm.horizontalAdvance(shortcut) + 10 if shortcut else 0
        label_rect = area.adjusted(shortcut_width, 0, 0, 0)
        if label_rect.width() < fm.horizontalAdvance(text):
            # Never clip or suppress a label that does not fit.
            return
        flags = option.state
        group = (QPalette.ColorGroup.Active if flags & QStyle.StateFlag.State_Enabled
                 else QPalette.ColorGroup.Disabled)
        role = (QPalette.ColorRole.HighlightedText if flags & QStyle.StateFlag.State_Selected
                else QPalette.ColorRole.ButtonText)
        mnemonic = (Qt.TextFlag.TextShowMnemonic if style.styleHint(
            QStyle.StyleHint.SH_UnderlineShortcut, option, self) else Qt.TextFlag.TextHideMnemonic)
        # initStyleOption is called from native QMenu painting with a temporary
        # C++ QStyleOptionMenuItem. Its font wrapper can become invalid as soon
        # as that call returns. Keep independent value copies for the second
        # pass; never retain wrappers owned by the temporary style option.
        labels[action] = (QRect(rect), QRect(label_rect), QRect(area), text,
                          shortcut, QFont(option.font),
                          QColor(option.palette.color(group, role)), mnemonic,
                          shortcut_width)
        option.text = ""

    def paintEvent(self, event):
        # QMenu itself owns scrolling, keyboard navigation and hit testing.
        # In a constrained popup use its original painting rather than
        # risking overpainting scroll arrows or partially visible actions.
        if self.layoutDirection() != Qt.LayoutDirection.RightToLeft or self.isTearOffEnabled():
            return super().paintEvent(event)
        actions = [a for a in self.actions() if a.isVisible()]
        geometries = {a: self.actionGeometry(a) for a in actions}
        if (self.sizeHint().height() > self.height() or self.columnCount() > 1
                or any(not r.isEmpty() and not self.rect().contains(r) for r in geometries.values())):
            return super().paintEvent(event)
        self._rtl_paint_labels = {
            a: (r,) for a, r in geometries.items()
            if not a.isSeparator() and not isinstance(a, QWidgetAction)
            and not r.isEmpty() and event.rect().intersects(r)
        }
        try:
            super().paintEvent(event)
            labels = list(self._rtl_paint_labels.values())
        finally:
            self._rtl_paint_labels = None
        painter = QPainter(self)
        try:
            for record in labels:
                if len(record) == 1:
                    continue  # the native style kept this label
                rect, label_rect, area, text, shortcut, font, color, mnemonic, width = record
                painter.save()
                try:
                    painter.setClipRect(rect)
                    painter.setFont(font)
                    painter.setPen(color)
                    painter.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
                    common = (Qt.AlignmentFlag.AlignAbsolute | Qt.AlignmentFlag.AlignVCenter).value
                    flags = common | Qt.TextFlag.TextSingleLine.value | mnemonic.value
                    painter.drawText(label_rect, flags | Qt.AlignmentFlag.AlignRight.value, text)
                    if shortcut:
                        painter.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
                        shortcut_rect = area.adjusted(0, 0, -(area.width() - width), 0)
                        painter.drawText(shortcut_rect, flags | Qt.AlignmentFlag.AlignLeft.value, shortcut)
                finally:
                    painter.restore()
        finally:
            painter.end()
