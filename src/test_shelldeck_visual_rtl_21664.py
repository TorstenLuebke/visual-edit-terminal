"""Rendered-pixel tests, not only layoutDirection properties."""
import pytest
from shelldeck_test_qt import get_test_application, dispose_widget


@pytest.fixture
def app():
    pytest.importorskip('PySide6')
    return get_test_application()


@pytest.mark.parametrize('language, label', [('ar', 'نسخ'), ('fa', 'کپی'), ('de', 'Copy')])
def test_menu_renders_short_action_on_expected_side(app, language, label):
    from PySide6.QtCore import QPoint
    from PySide6.QtGui import QColor, QPalette
    from PySide6.QtWidgets import QWidget
    from shelldeck_rtl import RightAlignedMenu, apply_ui_direction
    root = QWidget()
    menu = RightAlignedMenu(root)
    palette = menu.palette()
    for role in (QPalette.ColorRole.ButtonText, QPalette.ColorRole.Text, QPalette.ColorRole.WindowText):
        palette.setColor(role, QColor('white'))
    for role in (QPalette.ColorRole.Window, QPalette.ColorRole.Base, QPalette.ColorRole.Button):
        palette.setColor(role, QColor('#171717'))
    menu.setPalette(palette)
    menu.setStyleSheet('QMenu { background: #171717; color: white; border: 0; padding: 4px; }'
                       'QMenu::item { padding: 5px 22px; }'
                       'QMenu::item:selected { background: #2060aa; color: white; }')
    apply_ui_direction(menu, language)
    fired = []
    short = menu.addAction(label, lambda: fired.append('short'))
    menu.addSeparator()
    menu.addAction('A very long menu action for the width of the popup')
    try:
        menu.popup(QPoint(10, 10))
        app.processEvents()
        menu.setActiveAction(None)
        app.processEvents()
        pix = menu.grab()
        image = pix.toImage()
        dpr = pix.devicePixelRatio()
        rect = menu.actionGeometry(short)
        # White text on a dark background: test actual ink position.
        points = []
        for y in range(int(rect.top()*dpr), int((rect.bottom()+1)*dpr)):
            for x in range(int(rect.left()*dpr), int((rect.right()+1)*dpr)):
                c = image.pixelColor(x, y)
                if min(c.red(), c.green(), c.blue()) > 170:
                    points.append(x/dpr)
        assert points, 'menu label is missing'
        if language in ('ar', 'fa'):
            assert min(points) > rect.center().x(), 'RTL label is not right-aligned'
        else:
            assert max(points) < rect.center().x(), 'LTR label has changed'
        assert short.text() == label and short.isEnabled()
        assert menu.actionAt(rect.center()) is short
        assert not fired, 'painting or showing a menu must not trigger actions'
        short.trigger()
        assert fired == ['short']
    finally:
        menu.hide()
        dispose_widget(root)


def test_help_link_color_updates_without_losing_links_or_content(app):
    from PySide6.QtGui import QColor, QPalette
    from shelldeck_help_dialog import HelpTextBrowser
    from shelldeck_help_center import help_link_color
    page = HelpTextBrowser()
    def anchors():
        result = []
        block = page.document().begin()
        while block.isValid():
            it = block.begin()
            while not it.atEnd():
                f = it.fragment()
                if f.isValid() and f.charFormat().isAnchor():
                    result.append((f.text(), f.charFormat()))
                it += 1
            block = block.next()
        return result
    try:
        page.setHtml('<p>Text <a href="help://topic/one">ShellDeck</a></p>')
        original = page.toPlainText()
        for bg in ('#181818', '#ffffff', '#777777'):
            pal = page.palette()
            pal.setColor(QPalette.ColorRole.Base, QColor(bg))
            page.setPalette(pal)
            app.processEvents()
            actual_bg = page.viewport().palette().color(QPalette.ColorRole.Base)
            expected = QColor(*help_link_color((actual_bg.red(), actual_bg.green(), actual_bg.blue())))
            assert actual_bg == QColor(bg)
            [(text, fmt)] = anchors()
            assert text == 'ShellDeck' and fmt.anchorHref() == 'help://topic/one'
            assert fmt.foreground().color() == expected and fmt.fontUnderline()
            assert page.toPlainText() == original
    finally:
        dispose_widget(page)


@pytest.mark.parametrize('language, label', [('ar', 'نسخ'), ('fa', 'کپی')])
def test_menu_repeated_paint_keeps_owned_style_values(app, language, label):
    """Exercise the C++ paint callback more than once, including selection.

    Holding a wrapper borrowed from the temporary QStyleOptionMenuItem
    used to raise during the second paint pass after native painting ended.
    """
    from PySide6.QtCore import QPoint
    from PySide6.QtGui import QKeySequence
    from PySide6.QtWidgets import QWidget
    from shelldeck_rtl import RightAlignedMenu, apply_ui_direction
    from shiboken6 import isValid

    class ObservedMenu(RightAlignedMenu):
        def initStyleOption(self, option, action):
            super().initStyleOption(option, action)
            records = getattr(self, '_rtl_paint_labels', None)
            if records is not None and action in records and len(records[action]) > 1:
                self.captured.append(records[action])

    root = QWidget()
    menu = ObservedMenu(root)
    menu.captured = []
    menu.setStyleSheet('QMenu { background: #171717; color: white; padding: 4px; }'
                       'QMenu::item { padding: 5px 22px; }'
                       'QMenu::item:selected { background: #2060aa; color: white; }')
    apply_ui_direction(menu, language)
    fired = []
    short = menu.addAction(label, lambda: fired.append('short'))
    short.setShortcut(QKeySequence('Ctrl+Shift+C'))
    disabled = menu.addAction(label + ' 2')
    disabled.setEnabled(False)
    menu.addAction('A very long menu action for the width of the popup')
    try:
        menu.popup(QPoint(10, 10))
        app.processEvents()
        for active in (None, short, None, short, None):
            menu.setActiveAction(active)
            app.processEvents()
            menu.captured.clear()
            assert not menu.grab().isNull()
            assert menu.captured, 'the RTL second paint pass was not exercised'
            for record in menu.captured:
                assert all(isValid(value) for value in (*record[:3], *record[5:7]))
                assert isinstance(record[5].family(), str)  # native option is already gone
                assert record[6].isValid()
            assert menu._rtl_paint_labels is None
            assert short.text() == label
            assert short.shortcut() == QKeySequence('Ctrl+Shift+C')
            assert not disabled.isEnabled()
            assert not fired
        short.trigger()
        assert fired == ['short']
    finally:
        menu.hide()
        menu.captured.clear()
        dispose_widget(root)
