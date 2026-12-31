"""Standalone tab indicators and one bounded, noninteractive hover preview."""
from __future__ import annotations

import os
import weakref

from PySide6.QtCore import QEvent, QObject, QPoint, Qt, QTimer
from PySide6.QtGui import QColor, QCursor, QFont, QIcon, QPainter, QPen, QPixmap, QPalette
from PySide6.QtWidgets import QApplication, QFrame, QLabel, QVBoxLayout
from shiboken6 import isValid

from shelldeck_i18n import translate
from shelldeck_preview_colors import color_html, grid_color_rows
from shelldeck_tab_activity import Activity, UNKNOWN, TabObservation, bounded_preview, preferences, read_activity, tab_activity_enabled


def observe_shell(tab):
    """Use explicit local shell evidence. Never infer exit success from output."""
    worker = getattr(tab, 'ollama_worker', None)
    if worker is not None and worker.isRunning():
        return Activity('running')
    client = getattr(tab, 'client_process', None)
    if client is not None and tab.process_is_running(client):
        return Activity('running')
    process = getattr(tab, 'process', None)
    if getattr(tab, '_initial_pty_shell_pending', False) or process is None:
        return UNKNOWN
    if not tab.process_is_running(process):
        from PySide6.QtCore import QProcess
        return Activity('ended') if process.state() == QProcess.ProcessState.NotRunning else UNKNOWN
    if getattr(tab, 'client_mode_active', False):
        return UNKNOWN
    # A different foreground process group is positive running evidence,
    # including non-Bash POSIX PTYs. It cannot establish an exit code.
    if os.name == 'posix' and tab.process_uses_pty_engine():
        child = getattr(process, '_pty', None)
        try:
            foreground = os.tcgetpgrp(child.fd)
            if foreground > 0 and foreground != os.getpgid(child.pid):
                return Activity('running')
        except (AttributeError, OSError, TypeError, ValueError):
            pass
        if str(getattr(tab, 'shell_type', '')).lower() == 'bash':
            rc = getattr(tab, '_shelldeck_prompt_rc', None)
            return read_activity(getattr(rc, 'name', None))
    task = getattr(tab, 'active_command_task', None)
    if isinstance(task, dict) and task.get('status') == 'läuft':
        return Activity('running')
    return UNKNOWN


def status_label(activity, unread, language):
    if activity.kind == 'running':
        text = translate('tabwatch.running', language)
    elif activity.kind == 'idle':
        text = translate('tabwatch.idle', language)
    elif activity.kind == 'success':
        text = translate('tabwatch.success', language)
    elif activity.kind == 'failure':
        text = translate('tabwatch.failure', language)
    elif activity.kind == 'ended':
        text = translate('tabwatch.ended', language)
    else:
        text = translate('tabwatch.unknown', language)
    if activity.code is not None:
        text += f' ({activity.code})'
    if unread:
        text += ' · ' + translate('tabwatch.unread', language)
    return text


def preview_content(tab):
    """No grab(), screen recording, full transcript, terminal resize or focus change."""
    grid = getattr(tab, 'terminal_grid', None)
    model = getattr(grid, '_model', None)
    if getattr(tab, 'real_terminal_active', False) and model is not None:
        return bounded_preview(model.display())
    area = getattr(tab, 'output_area', None)
    if area is None:
        return ''
    # The classic widget can contain a huge transcript. Read at most 24 blocks.
    block = area.document().lastBlock()
    lines = []
    while block.isValid() and len(lines) < 24:
        lines.append(block.text()[:100])
        block = block.previous()
    return bounded_preview(reversed(lines))


def colored_preview_content(tab):
    grid = getattr(tab, 'terminal_grid', None)
    model = getattr(grid, '_model', None)
    if getattr(tab, 'real_terminal_active', False) and model is not None:
        rows = grid_color_rows(model, grid._resolve_color, grid.default_fg, grid.default_bg)
        return color_html(rows, grid.default_fg.name(), grid.default_bg.name())
    area = getattr(tab, 'output_area', None)
    if area is None:
        return None
    palette = area.palette()
    fg = palette.color(QPalette.ColorRole.Text).name()
    bg = palette.color(QPalette.ColorRole.Base).name()
    block = area.document().lastBlock()
    rows = []
    while block.isValid() and len(rows) < 24:
        iterator = block.begin()
        row = []
        remaining = 100
        while not iterator.atEnd() and remaining > 0:
            fragment = iterator.fragment()
            if fragment.isValid():
                fmt = fragment.charFormat()
                front, back = fmt.foreground(), fmt.background()
                value = fragment.text()[:remaining]
                colors = (front.color().name() if front.style() != Qt.BrushStyle.NoBrush else fg,
                          back.color().name() if back.style() != Qt.BrushStyle.NoBrush else bg)
                row.append((value, *colors))
                remaining -= len(value)
            iterator += 1
        if rows or any(cell[0].strip() or cell[2] != bg for cell in row):
            rows.append(row)
        block = block.previous()
        # Unlike the VT viewport, classic scrollback is potentially huge.
        if not rows:
            rows.append([])
    return color_html(reversed(rows), fg, bg)


class TabMonitor(QObject):
    """One shared status/animation timer, one hover timer, no per-tab captures."""

    def __init__(self, owner, menu):
        super().__init__(owner)
        self.owner = owner
        self.prefs = preferences()
        self.preview_action = menu.addAction(translate('tabwatch.preview', owner.ui_language))
        self.preview_action.setCheckable(True)
        self.preview_action.triggered.connect(self._change_preferences)
        self.preview_colors_action = menu.addAction(translate('tabwatch.preview_colors', owner.ui_language))
        self.preview_colors_action.setCheckable(True)
        self.preview_colors_action.setEnabled(False)
        self.preview_colors_action.triggered.connect(self._change_preferences)
        self._states = weakref.WeakKeyDictionary()
        self._shown = weakref.WeakKeyDictionary()
        self._icons = {}
        self._bars = weakref.WeakKeyDictionary()
        self._phase = 0
        self._stopped = False
        self._hover_bar = None
        self._hover_tab = None
        self._popup = None
        self._preview_key = None
        self._status_timer = QTimer(self)
        self._status_timer.setInterval(250)
        self._status_timer.timeout.connect(self.refresh)
        self._hover_timer = QTimer(self)
        self._hover_timer.setSingleShot(True)
        self._hover_timer.timeout.connect(self._show_hover)
        self._preview_timer = QTimer(self)
        self._preview_timer.setInterval(250)
        self._preview_timer.timeout.connect(self._show_hover)

    def attach(self, tabs):
        bar = tabs.tabBar()
        self._bars[bar] = weakref.ref(tabs)
        tabs._shelldeck_monitor_bar = bar
        bar.setMouseTracking(True)
        bar.installEventFilter(self)
        tabs.currentChanged.connect(self._tab_changed)

    def _change_preferences(self, _checked=False):
        self.set_preferences({'preview': self.preview_action.isChecked(),
                              'preview_colors': self.preview_colors_action.isChecked()})
        self.owner.save_settings()

    def set_preferences(self, value):
        # Old global activity preferences never opt tabs in implicitly.
        self.prefs = preferences(value)
        self.prefs['activity'] = False
        self.close_preview()
        self.preview_action.setChecked(self.prefs['preview'])
        self.preview_colors_action.setChecked(self.prefs['preview_colors'])
        self.preview_colors_action.setEnabled(self.prefs['preview'])
        self.refresh()

    def add_activity_action(self, menu, tab):
        """The action targets the clicked tab, not the current tab."""
        action = menu.addAction(translate('tabwatch.activity', self.owner.ui_language))
        action.setCheckable(True)
        action.setChecked(tab_activity_enabled(tab))
        action.triggered.connect(lambda checked: self.set_tab_activity(tab, checked))
        return action

    def set_tab_activity(self, tab, enabled):
        if not isValid(tab) or not any(t is tab for _, _, t in self.owner.all_terminal_tabs()):
            return
        tab._tab_activity_enabled = enabled is True
        self.refresh()
        self.owner.save_settings()

    def refresh_language(self):
        self.preview_action.setText(translate('tabwatch.preview', self.owner.ui_language))
        self.preview_colors_action.setText(translate('tabwatch.preview_colors', self.owner.ui_language))
        self.refresh()
        self.close_preview()

    def shutdown(self):
        self._stopped = True
        self._status_timer.stop()
        self.close_preview()
        self._shown.clear()
        self._states.clear()

    def _tab_changed(self, _index):
        self.close_preview()
        self.refresh()

    def _icon(self, kind, unread, phase):
        key = (kind, unread, phase if kind == 'running' else 0)
        if key in self._icons:
            return self._icons[key]
        pixmap = QPixmap(18, 18)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        colors = {'running': '#439fff', 'idle': '#8b969e', 'success': '#32b96b',
                  'failure': '#e05252', 'ended': '#7b7b7b', 'unknown': '#b3a36a'}
        pen = QPen(QColor(colors[kind]), 2)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(pen)
        if kind == 'running':
            painter.drawArc(3, 3, 12, 12, phase * 90 * 16, 250 * 16)
        elif kind == 'success':
            painter.drawLine(4, 9, 8, 13)
            painter.drawLine(8, 13, 14, 5)
        elif kind == 'failure':
            painter.drawLine(5, 5, 13, 13)
            painter.drawLine(13, 5, 5, 13)
        elif kind == 'ended':
            painter.drawRect(5, 5, 8, 8)
        elif kind == 'unknown':
            painter.drawText(pixmap.rect(), Qt.AlignmentFlag.AlignCenter, '?')
        else:
            painter.drawEllipse(6, 6, 6, 6)
        if unread:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor('#ffc247'))
            painter.drawEllipse(12, 0, 6, 6)
        painter.end()
        icon = QIcon(pixmap)
        self._icons[key] = icon
        return icon

    def refresh(self):
        if self._stopped:
            return
        self._phase = (self._phase + 1) % 4
        language = self.owner.ui_language
        live = set()
        for widget, index, tab in self.owner.all_terminal_tabs():
            if not tab_activity_enabled(tab):
                if tab in self._shown:
                    widget.setTabIcon(index, QIcon())
                    widget.setTabToolTip(index, '')
                continue
            live.add(tab)
            state = self._states.setdefault(tab, TabObservation())
            generation = (id(getattr(tab, 'process', None)), getattr(tab, '_shell_generation', 0))
            viewed = (widget.currentWidget() is tab and widget.isVisible()
                      and not widget.window().isMinimized())
            activity, unread = state.observe(generation, observe_shell(tab),
                getattr(tab, '_tab_output_revision', 0), viewed)
            phase = self._phase if activity.kind == 'running' else 0
            # Index/widget changes matter when moving, closing or detaching tabs.
            key = (id(widget), index, activity, unread, phase, language)
            if self._shown.get(tab) != key:
                self._shown[tab] = key
                widget.setTabIcon(index, self._icon(activity.kind, unread, phase))
                widget.setTabToolTip(index, status_label(activity, unread, language))
        for tab in list(self._states):
            if tab not in live:
                self._states.pop(tab, None)
                self._shown.pop(tab, None)
        if live:
            if not self._status_timer.isActive():
                self._status_timer.start()
        else:
            self._status_timer.stop()

    def eventFilter(self, source, event):
        if source not in self._bars or not self.prefs['preview']:
            return False
        kind = event.type()
        if kind == QEvent.Type.MouseMove:
            tabs = self._bars[source]()
            index = source.tabAt(event.position().toPoint())
            tab = tabs.widget(index) if tabs is not None and index >= 0 else None
            if tab is not None and hasattr(tab, 'process_is_running'):
                if self._hover_tab is None or self._hover_tab() is not tab:
                    self.close_preview()
                    self._hover_bar = weakref.ref(source)
                    self._hover_tab = weakref.ref(tab)
                    self._hover_timer.start(500)
            else:
                self.close_preview()
        elif kind in (QEvent.Type.Leave, QEvent.Type.Hide, QEvent.Type.MouseButtonPress,
                       QEvent.Type.Wheel, QEvent.Type.ContextMenu):
            self.close_preview()
        elif kind == QEvent.Type.ToolTip:
            # Avoid duplicate native tooltip over the live preview.
            return self._hover_tab is not None
        return False

    def _show_hover(self):
        bar = self._hover_bar() if self._hover_bar is not None else None
        tab = self._hover_tab() if self._hover_tab is not None else None
        if (not self.prefs['preview'] or bar is None or tab is None or
                not isValid(bar) or not isValid(tab) or not bar.isVisible() or
                not bar.window().isActiveWindow()):
            self.close_preview()
            return
        tabs = self._bars.get(bar, lambda: None)()
        index = bar.tabAt(bar.mapFromGlobal(QCursor.pos()))
        if tabs is None or not isValid(tabs) or index < 0 or tabs.widget(index) is not tab:
            self.close_preview()
            return
        activity = observe_shell(tab)
        language = self.owner.ui_language
        title = tabs.tabText(index)
        header = status_label(activity, False, language)
        colored = colored_preview_content(tab) if self.prefs['preview_colors'] else None
        contents = colored if colored is not None else preview_content(tab)
        key = (title, header, contents, colored is not None)
        if key != self._preview_key:
            if self._popup is None:
                self._create_popup()
            self._preview_key = key
            self._preview_title.setText(title + ' · ' + header)
            self._preview_text.setTextFormat(Qt.TextFormat.RichText if colored is not None else Qt.TextFormat.PlainText)
            self._preview_text.setText(contents)
            self._popup.adjustSize()
        if self._popup is None:
            return
        anchor = bar.mapToGlobal(bar.tabRect(index).bottomLeft() + QPoint(0, 4))
        screen = QApplication.screenAt(anchor) or bar.screen()
        if screen is not None:
            rect = screen.availableGeometry()
            x = max(rect.left(), min(anchor.x(), rect.right() - self._popup.width() + 1))
            y = max(rect.top(), min(anchor.y(), rect.bottom() - self._popup.height() + 1))
            self._popup.move(x, y)
        self._popup.show()
        if not self._preview_timer.isActive():
            self._preview_timer.start()

    def _create_popup(self):
        popup = QFrame(self.owner, Qt.WindowType.ToolTip | Qt.WindowType.WindowDoesNotAcceptFocus)
        popup.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        popup.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        popup.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        popup.setObjectName('shellDeckTabPreview')
        popup.setFrameShape(QFrame.Shape.StyledPanel)
        popup.setStyleSheet('QFrame#shellDeckTabPreview { background-color: palette(window); '
                            'border: 2px solid #8795a5; border-radius: 3px; }')
        popup.setAutoFillBackground(True)
        layout = QVBoxLayout(popup)
        self._preview_title = QLabel(parent=popup)
        self._preview_text = QLabel(parent=popup)
        for label in (self._preview_title, self._preview_text):
            label.setTextFormat(Qt.TextFormat.PlainText)
            label.setStyleSheet("background: transparent; border: none;")
            label.setMaximumWidth(640)
        self._preview_text.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        font = QFont('Monospace', 8)
        font.setStyleHint(QFont.StyleHint.TypeWriter)
        self._preview_text.setFont(font)
        layout.addWidget(self._preview_title)
        layout.addWidget(self._preview_text)
        self._popup = popup

    def close_preview(self):
        self._hover_timer.stop()
        self._preview_timer.stop()
        self._hover_bar = self._hover_tab = None
        self._preview_key = None
        if self._popup is not None:
            self._popup.hide()
            self._preview_text.clear()
            self._preview_title.clear()
            self._popup.deleteLater()
            self._popup = None
            self._preview_text = self._preview_title = None
