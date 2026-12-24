"""Offline-Dokumentationsbrowser fuer das ShellDeck-F1-Handbuch.

Verwendet ausschliesslich QtWidgets und lokales HTML. Keine QtWebEngine-,
Java-, Netzwerk- oder JavaScript-Abhaengigkeit; niemals Shell-Operationen.
"""
from __future__ import annotations

from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QColor, QPalette, QTextCharFormat, QTextCursor
from PySide6.QtWidgets import (
    QApplication, QDialog, QDialogButtonBox, QHBoxLayout, QLabel, QLineEdit,
    QPushButton,
    QSplitter, QTextBrowser, QTreeWidget, QTreeWidgetItem, QVBoxLayout,
)

from shelldeck_i18n import normalize_language, translate, text_direction
from shelldeck_rtl import apply_ui_direction
from shelldeck_help_locale import help_label, localized_topics
from shelldeck_i18n_dialogs import localized_information
from shelldeck_help_center import (
    HelpTopic, category_order, category_label, display_title, home_html, results_html, search_topics,
    topic_html, topics_from_plain_help, help_link_color,
)


class HelpTextBrowser(QTextBrowser):
    """Recolor only links, preserving the help document and its navigation."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.viewport().installEventFilter(self)

    def eventFilter(self, watched, event):
        if event.type() in (QEvent.Type.PaletteChange, QEvent.Type.StyleChange) and watched is self.viewport():
            self._refresh_link_colors()
        return super().eventFilter(watched, event)

    def setHtml(self, html):
        super().setHtml(html)
        self._refresh_link_colors()

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() in (QEvent.Type.PaletteChange, QEvent.Type.StyleChange):
            self._refresh_link_colors()

    def showEvent(self, event):
        super().showEvent(event)
        self._refresh_link_colors()

    def _refresh_link_colors(self):
        document = self.document()
        viewport = self.viewport()
        if document is None or viewport is None:
            return
        bg = viewport.palette().color(QPalette.ColorRole.Base)
        color = QColor(*help_link_color((bg.red(), bg.green(), bg.blue())))
        ranges = []
        block = document.begin()
        while block.isValid():
            fragment_it = block.begin()
            while not fragment_it.atEnd():
                fragment = fragment_it.fragment()
                fmt = fragment.charFormat()
                if (fragment.isValid() and fmt.isAnchor() and fmt.anchorHref()
                        and (fmt.foreground().color() != color or not fmt.fontUnderline())):
                    ranges.append((fragment.position(), fragment.length()))
                fragment_it += 1
            block = block.next()
        if not ranges:
            return
        # Gather ranges first because formatting changes may split fragments.
        fmt = QTextCharFormat()
        fmt.setForeground(color)
        fmt.setFontUnderline(True)
        cursor = QTextCursor(document)
        scroll = self.verticalScrollBar().value()
        cursor.beginEditBlock()
        try:
            for pos, length in ranges:
                cursor.setPosition(pos)
                cursor.setPosition(pos + length, QTextCursor.MoveMode.KeepAnchor)
                cursor.mergeCharFormat(fmt)
        finally:
            cursor.endEditBlock()
        self.verticalScrollBar().setValue(scroll)


class ShellDeckHelpDialog(QDialog):
    """Nicht-modales Handbuch als eigenes Fenster, ohne Shell-Eingriffe."""

    def __init__(self, plain_help: str, parent=None):
        super().__init__(parent)
        self._source = str(plain_help or "")
        self._base_topics = topics_from_plain_help(self._source)
        self._topics = self._base_topics
        self._language = "de"
        self._fallback_keys = frozenset()
        self._by_key = {topic.key: topic for topic in self._topics}
        self._history = ["home"]
        self._history_position = 0
        self._syncing_index = False
        self._items = {}

        # Qt.Window bewirkt ein eigenständiges Fenster statt eines modalen Dialogs.
        # Es bleibt im Besitz des Hauptfensters und wird beim Schließen nur verborgen.
        self.setWindowFlag(Qt.WindowType.Window, True)
        self.setWindowModality(Qt.WindowModality.NonModal)
        self.setModal(False)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)
        self.setAttribute(Qt.WidgetAttribute.WA_QuitOnClose, False)
        self.resize(1050, 720)
        self.setMinimumSize(650, 420)

        layout = QVBoxLayout(self)
        toolbar = QHBoxLayout()
        self.back_button = QPushButton()
        self.next_button = QPushButton()
        self.home_button = QPushButton()
        self.arrange_button = QPushButton()
        self.arrange_button.setEnabled(parent is not None)
        for button in (self.back_button, self.next_button, self.home_button, self.arrange_button):
            toolbar.addWidget(button)
        toolbar.addStretch(1)
        self.search_edit = QLineEdit(self)
        self.search_edit.setClearButtonEnabled(True)
        toolbar.addWidget(self.search_edit, 2)
        layout.addLayout(toolbar)

        splitter = QSplitter(Qt.Orientation.Horizontal, self)
        self.index = QTreeWidget(splitter)
        self.index.setHeaderHidden(True)
        self.index.setMinimumWidth(180)
        self.page = HelpTextBrowser(splitter)
        self.page.setOpenExternalLinks(False)
        self.page.setOpenLinks(False)
        self.page.setReadOnly(True)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)
        splitter.setSizes([270, 780])
        layout.addWidget(splitter, 1)

        self.status = QLabel(self)
        layout.addWidget(self.status)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, self)
        self._close_button = buttons.button(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self.accept)
        layout.addWidget(buttons)

        self.back_button.clicked.connect(self.go_back)
        self.next_button.clicked.connect(self.go_forward)
        self.home_button.clicked.connect(lambda: self.navigate("home"))
        self.arrange_button.clicked.connect(self.arrange_next_to_terminal)
        self.search_edit.textChanged.connect(self._filter_index)
        self.index.itemActivated.connect(self._index_activated)
        self.index.itemClicked.connect(self._index_activated)
        self.page.anchorClicked.connect(self._link_clicked)

        self._refresh_chrome()
        self._build_index()
        self._render()

    def _refresh_chrome(self) -> None:
        language = self._language
        apply_ui_direction(self, language)
        rtl = text_direction(language) == "rtl"
        self.setWindowTitle("ShellDeck – " + help_label("title", language))
        for button, key, prefix, suffix in (
            (self.back_button, "back", "" if rtl else "← ", " →" if rtl else ""),
            (self.next_button, "forward", "← " if rtl else "", "" if rtl else " →"),
            (self.home_button, "home", "⌂ ", ""),
            (self.arrange_button, "arrange", "▥ ", ""),
        ):
            button.setText(prefix + help_label(key, language) + suffix)
            button.setToolTip(help_label(key, language))
        self.arrange_button.setToolTip(help_label("arrange_tip", language))
        self.search_edit.setPlaceholderText(help_label("search", language))
        self.search_edit.setAccessibleName(help_label("search", language))
        self.index.setAccessibleName(help_label("index", language))
        self.page.setAccessibleName(help_label("page", language))
        self._close_button.setText(translate("dialog.close", language))

    def set_ui_language(self, language: str) -> None:
        """Keep navigation, query and all original chapters during retranslation."""
        self._language = normalize_language(language)
        language_topic = HelpTopic(
            "shelldeck-language-settings", translate("help.language_title", self._language),
            translate("help.language_body", self._language), "Erste Schritte",
        )
        topics, self._fallback_keys = localized_topics(self._base_topics, self._language)
        self._topics = (language_topic, *topics)
        self._by_key = {topic.key: topic for topic in self._topics}
        self._refresh_chrome()
        self._build_index()
        self._filter_index(self.search_edit.text())

    def arrange_next_to_terminal(self) -> bool:
        """Ordnet beide Fenster auf ausdrücklichen Wunsch nebeneinander an.

        Die Shell- und VT-Scrollback-Daten werden nicht verändert. Nur das
        normale Qt-Fensterlayout passt die Terminalbreite an.
        """
        terminal = self.parentWidget()
        if terminal is None or not terminal.isWindow():
            return False
        screen = terminal.screen() or QApplication.primaryScreen()
        if screen is None:
            return False
        area = screen.availableGeometry()
        gap = 8
        min_terminal = max(600, terminal.minimumWidth())
        min_help = max(650, self.minimumWidth())
        if area.width() < min_terminal + min_help + gap:
            localized_information(self, help_label("arrange", self._language),
                                  help_label("narrow", self._language), self._language)
            return False

        terminal_width = max(min_terminal, int((area.width() - gap) * 0.55))
        help_width = area.width() - gap - terminal_width
        if help_width < min_help:
            help_width = min_help
            terminal_width = area.width() - gap - help_width

        # showNormal() ist für ein maximiertes Hauptfenster nötig. Wir tun das
        # nur nach Klick auf Nebeneinander, nicht bei jedem F1-Aufruf.
        terminal.showNormal()
        self.showNormal()
        terminal.setGeometry(area.x(), area.y(), terminal_width, area.height())
        self.setGeometry(area.x() + terminal_width + gap, area.y(),
                         help_width, area.height())
        self.raise_()
        return True

    def _build_index(self) -> None:
        self._items.clear()
        self.index.clear()
        start = QTreeWidgetItem(self.index, ["⌂ " + help_label("home", self._language)])
        start.setData(0, Qt.ItemDataRole.UserRole, "home")
        self._items["home"] = start
        for category in category_order(self._topics):
            parent = QTreeWidgetItem(self.index, [category_label(category, self._language)])
            parent.setExpanded(True)
            for topic in self._topics:
                if topic.category == category:
                    child = QTreeWidgetItem(parent, [display_title(topic, self._fallback_keys)])
                    child.setData(0, Qt.ItemDataRole.UserRole, topic.key)
                    child.setToolTip(0, help_label("fallback", self._language)
                                     if topic.key in self._fallback_keys else topic.title)
                    self._items[topic.key] = child

    def _index_activated(self, item: QTreeWidgetItem, column: int = 0) -> None:
        if self._syncing_index:
            return
        key = item.data(0, Qt.ItemDataRole.UserRole)
        if key:
            self.navigate(key)

    def _link_clicked(self, url) -> None:
        # Keine externen Links: nur interne help://topic/<id> oder help://home.
        if url.scheme() != "help":
            return
        if url.host() == "home" and url.path() in ("", "/"):
            self.navigate("home")
        elif url.host() == "topic":
            key = url.path().lstrip("/")
            if key in self._by_key:
                self.navigate(key)

    def navigate(self, key: str) -> None:
        if key != "home" and key not in self._by_key:
            return
        if self._history[self._history_position] == key:
            self._render()
            return
        del self._history[self._history_position + 1:]
        self._history.append(key)
        self._history_position += 1
        self._render()

    def go_back(self) -> None:
        if self._history_position > 0:
            self._history_position -= 1
            self._render()

    def go_forward(self) -> None:
        if self._history_position + 1 < len(self._history):
            self._history_position += 1
            self._render()

    def _filter_index(self, query: str) -> None:
        matches = search_topics(self._topics, query, self._language)
        keys = {topic.key for topic in matches}
        for key, item in self._items.items():
            if key != "home":
                item.setHidden(bool(query.strip()) and key not in keys)
        root = self.index.invisibleRootItem()
        for i in range(root.childCount()):
            item = root.child(i)
            if item is not self._items["home"]:
                item.setHidden(all(item.child(j).isHidden() for j in range(item.childCount())))
        if query.strip():
            self.page.setHtml(results_html(self._topics, query, self._language, self._fallback_keys))
            self.status.setText(help_label("found", self._language, matches=len(matches), total=len(self._topics)))
        else:
            self._render()

    def _render(self) -> None:
        key = self._history[self._history_position]
        if key == "home":
            title = self._source.splitlines()[0].strip() if self._source else "ShellDeck"
            html = home_html(self._topics, title, self._language, self._fallback_keys)
        else:
            html = topic_html(self._by_key[key], self._topics, self._language, self._fallback_keys)
        self.page.setHtml(html)
        self.page.verticalScrollBar().setValue(0)
        self.back_button.setEnabled(self._history_position > 0)
        self.next_button.setEnabled(self._history_position + 1 < len(self._history))
        if not self.search_edit.text().strip():
            self.status.setText(help_label("offline", self._language, total=len(self._topics)))
        self._syncing_index = True
        try:
            item = self._items.get(key)
            if item is not None and not item.isHidden():
                self.index.setCurrentItem(item)
        finally:
            self._syncing_index = False
