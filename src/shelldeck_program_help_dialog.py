"""Durchsuchbarer Hilfedialog fuer ein bereits sicher erkanntes PTY-Programm.

Keine Prozessaktionen, keine Ausfuehrung von Dokumentation. Der Hilfetext wird
vor HTML-Darstellung escaped; Benutzer-Guides bleiben rein deklarativ.
"""

from html import escape

from PySide6.QtCore import Qt
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import (
    QDialog, QDialogButtonBox, QHBoxLayout, QLabel, QLineEdit,
    QListWidget, QSplitter, QTextBrowser, QVBoxLayout, QWidget,
)

from shelldeck_program_help import filter_help_sections, program_help_content
from shelldeck_i18n import translate, text_direction
from shelldeck_rtl import apply_ui_direction


class ProgramHelpDialog(QDialog):
    """Lesende Programmhilfe mit Kategorien und Volltextsuche.

    Die Anzeige erhaelt eine Momentaufnahme des beim Klick erkannten Guides;
    Wechsel in andere Tabs veraendern weder den Dialog noch den PTY-Prozess.
    """

    def __init__(self, guide, parent=None):
        super().__init__(parent)
        self.ui_language = getattr(getattr(parent, "window", None), "ui_language", "de")
        apply_ui_direction(self, self.ui_language)
        self._sections, german_fallback = program_help_content(guide, self.ui_language)
        self._content_direction = "ltr" if german_fallback else text_direction(self.ui_language)
        self._filtered = self._sections
        self.setWindowTitle(f"{guide.label} – {translate('program_ui.title', self.ui_language)}")
        self.resize(940, 620)
        self.setMinimumSize(620, 420)

        layout = QVBoxLayout(self)
        heading = QLabel(f"<h2>{escape(guide.label)} – {escape(translate('program_ui.title', self.ui_language))}</h2>")
        heading.setTextFormat(Qt.TextFormat.RichText)
        layout.addWidget(heading)
        subtitle = QLabel(
            translate("program_ui.subtitle", self.ui_language)
        )
        subtitle.setWordWrap(True)
        layout.addWidget(subtitle)
        if german_fallback:
            notice = QLabel("[DE] " + translate("program_ui.german_only", self.ui_language), self)
            notice.setWordWrap(True)
            layout.addWidget(notice)

        self.search_edit = QLineEdit(self)
        self.search_edit.setPlaceholderText(translate("program_ui.search", self.ui_language))
        self.search_edit.setClearButtonEnabled(True)
        self.search_edit.setAccessibleName(translate("program_ui.search", self.ui_language))
        layout.addWidget(self.search_edit)

        splitter = QSplitter(Qt.Orientation.Horizontal, self)
        self.topic_list = QListWidget()
        splitter.addWidget(self.topic_list)
        self.topic_list.setAccessibleName(translate("program_ui.topics", self.ui_language))
        self.topic_list.setMinimumWidth(190)
        self.details = QTextBrowser()
        splitter.addWidget(self.details)
        self.details.setOpenExternalLinks(False)
        self.details.setOpenLinks(False)
        self.details.setReadOnly(True)
        self.details.setAccessibleName(translate("program_ui.content", self.ui_language))
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 3)
        splitter.setSizes([230, 680])
        layout.addWidget(splitter, 1)

        self.counter = QLabel("")
        layout.addWidget(self.counter)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, self)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText(translate("dialog.close", self.ui_language))
        buttons.rejected.connect(self.reject)
        buttons.accepted.connect(self.accept)
        layout.addWidget(buttons)

        self.search_edit.textChanged.connect(self._apply_search)
        self.topic_list.currentRowChanged.connect(self._show_topic)
        self._apply_search("")

    def _apply_search(self, query):
        """Liste + Trefferanzeige aktualisieren, ohne Quellkatalog zu veraendern."""
        selected = self.topic_list.currentItem()
        previous_title = selected.text() if selected else ""
        self._filtered = filter_help_sections(self._sections, query)
        self.topic_list.blockSignals(True)
        self.topic_list.clear()
        self.topic_list.addItems([section.title for section in self._filtered])
        self.topic_list.blockSignals(False)
        total = sum(len(section.entries) for section in self._filtered)
        self.counter.setText(translate("program_ui.counter", self.ui_language).format(topics=len(self._filtered), entries=total))
        if not self._filtered:
            self.details.setHtml(f"<p dir='{text_direction(self.ui_language)}'>" + escape(translate("program_ui.no_results", self.ui_language)) + "</p>")
            return
        titles = [section.title for section in self._filtered]
        index = titles.index(previous_title) if previous_title in titles else 0
        self.topic_list.setCurrentRow(index)
        self._show_topic(index)

    def _show_topic(self, index):
        if not 0 <= index < len(self._filtered):
            return
        section = self._filtered[index]
        parts = [f"<h3>{escape(section.title)}</h3>"]
        for entry in section.entries:
            shortcut = escape(entry.keys)
            body = escape(entry.description)
            if shortcut and self._content_direction == "rtl":
                parts.append(f"<p dir='ltr'><b>{shortcut}</b></p><p>{body}")
            elif shortcut:
                parts.append(f"<p><b>{shortcut}</b><br/>{body}")
            else:
                parts.append(f"<p>{body}")
            if entry.detail:
                parts.append(f"<br/><small>{escape(entry.detail)}</small>")
            parts.append("</p>")
        self.details.setHtml(f"<div dir='{self._content_direction}'>" + "".join(parts) + "</div>")
        self.details.moveCursor(QTextCursor.MoveOperation.Start)
