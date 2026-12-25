"""Qt-Renderer für das VT-Bildschirmmodell (ShellDeck).

``TerminalGridView`` zeichnet das in ``shelldeck_vt_screen.VtScreen`` gepflegte
Zellgitter monospaced: Hintergrundfarben, Vorder-/Attributdarstellung
(fett, kursiv, unterstrichen, durchgestrichen, invertiert) und einen echten
Cursor. In dieser Ausbaustufe ist es reine Anzeige — Tastatur-/Mauseingabe
folgt in einem eigenen Schritt.

Die Terminalgröße ist an dieses Widget gekoppelt: Aus Widgetgröße und
Schriftmetrik werden Zeilen/Spalten berechnet, das Modell entsprechend
skaliert und über das Signal ``sizeChanged(rows, cols)`` gemeldet, damit der
Host die PTY-Fenstergröße (TIOCSWINSZ) nachziehen kann.

Der Import ist so gestaltet, dass er ohne pyte nicht scheitert; ``is_usable()``
zeigt an, ob echte Terminaldarstellung möglich ist.
"""

from __future__ import annotations
import re

from collections import deque
from time import monotonic
from functools import lru_cache
from typing import Dict, Optional

from PySide6.QtCore import Qt, QRect, QRectF, QSize, QTimer, Signal, QEvent
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QPainter
from PySide6.QtWidgets import (
    QApplication, QFileDialog, QMenu, QWidget,
    QFrame, QHBoxLayout, QLabel, QPushButton,
)

from shelldeck_i18n import translate
from shelldeck_rtl import keep_technical_ltr, apply_ui_direction, RightAlignedMenu
from shelldeck_i18n_dialogs import localized_question, localized_warning, localized_information
from shelldeck_scrollback import normalize_vt_scrollback_lines
from shelldeck_resize_audit_288 import ResizeAudit
from shelldeck_prompt import PROMPT_ROLE_RGB, ENVIRONMENT_ROLE_RGB

import shelldeck_key_encoding as keyenc
from shelldeck_mouse_protocol import encode_sgr_mouse
from shelldeck_unicode_cells import (paint_spans, selection_span_bounds, rtl_word_cell,
                                     selection_drag_started, rtl_cursor_boundaries)
from shelldeck_rtl_layout import ShapedRun
import shelldeck_vt_screen as vt
from shelldeck_vt_feed_control import FeedCounters, terminal_feed_chunks


def _build_key_name_map():
    """Qt.Key -> abstrakter Tastenname für den Qt-freien Encoder."""
    K = Qt.Key
    names = {
        K.Key_Up: "Up", K.Key_Down: "Down", K.Key_Left: "Left", K.Key_Right: "Right",
        K.Key_Home: "Home", K.Key_End: "End", K.Key_PageUp: "PageUp",
        K.Key_PageDown: "PageDown", K.Key_Insert: "Insert", K.Key_Delete: "Delete",
        K.Key_Return: "Enter", K.Key_Enter: "Enter", K.Key_Backspace: "Backspace",
        K.Key_Tab: "Tab", K.Key_Backtab: "Backtab", K.Key_Escape: "Escape",
    }
    for i in range(1, 13):
        names[getattr(K, "Key_F%d" % i)] = "F%d" % i
    return names


_KEY_NAMES = _build_key_name_map()


# Standard-xterm-Palette (16 Farben). pyte liefert Farbnamen wie "red" oder
# "brightred"; 256-/Truecolor kommt als 6-stelliger Hex-String an.
_ANSI_PALETTE = {
    "black": "#000000", "red": "#cd0000", "green": "#00cd00",
    "brown": "#cdcd00", "yellow": "#cdcd00", "blue": "#6c9fff",
    "magenta": "#cd00cd", "cyan": "#00cdcd", "white": "#e5e5e5",
    "brightblack": "#7f7f7f", "brightred": "#ff0000", "brightgreen": "#00ff00",
    "brightbrown": "#ffff00", "brightyellow": "#ffff00", "brightblue": "#9fc2ff",
    "brightmagenta": "#ff00ff", "brightcyan": "#00ffff", "brightwhite": "#ffffff",
}
_HEXDIGITS = set("0123456789abcdefABCDEF")


@lru_cache(maxsize=256)
def _cached_terminal_color(value: str) -> QColor:
    """Cache limited to 256 explicit colors, including RGB/ANSI palette values.

    Truecolor input can contain millions of unique values, so the cache must
    not grow without bound. Default/theme colors are handled by the widget.
    """
    hexname = _ANSI_PALETTE.get(value.lower())
    if hexname:
        return QColor(hexname)
    if len(value) == 6 and all(c in _HEXDIGITS for c in value):
        return QColor("#" + value)
    return QColor(value)


def _coalesce_dirty_rows(rows, row_count: int):
    """Combine changed VT rows into inclusive intervals, ignoring invalid rows."""
    valid = sorted({int(y) for y in rows if 0 <= int(y) < row_count})
    if not valid:
        return []
    spans = []
    start = end = valid[0]
    for y in valid[1:]:
        if y == end + 1:
            end = y
        else:
            spans.append((start, end))
            start = end = y
    spans.append((start, end))
    return spans


class TerminalGridView(QWidget):
    """Rendert ein VtScreen-Modell als monospaced Terminalgitter."""

    # (rows, cols) – wird bei jeder Größenänderung des Gitters gemeldet.
    sizeChanged = Signal(int, int)
    # An das PTY zu sendende Eingabebytes (Tastatur/Paste). Der Host verbindet
    # dieses Signal mit dem Schreiben in den Terminal-Prozess.
    dataReady = Signal(object)

    def __init__(self, parent=None, rows: int = 24, cols: int = 80,
                 font: Optional[QFont] = None, enable_history: bool = True,
                 history: int = 2000, startup_capture_eligible: bool = True):
        super().__init__(parent)
        keep_technical_ltr(self)
        self._model = vt.VtScreen(rows=rows, cols=cols,
                                  enable_history=enable_history, history=history) \
            if vt.is_available() else None
        self._resize_audit = ResizeAudit.from_environment()

        base_font = font or QFont("Monospace", 11)
        base_font.setStyleHint(QFont.StyleHint.TypeWriter)
        base_font.setFixedPitch(True)
        self._font = base_font
        # Only 16 combinations of bold/italic/underline/strikethrough exist.
        # Avoid constructing a new QFont for every printed character.
        self._glyph_fonts = {}

        # Farbschema (kann vom ShellDeck-Theme gesetzt werden).
        self.default_fg = QColor("#d0d0d0")
        self.default_bg = QColor("#1e1e1e")
        self.selection_bg = QColor("#264f78")
        self.prompt_role_colors = {
            PROMPT_ROLE_RGB[1:].lower(): QColor("#86EFAC"),
            ENVIRONMENT_ROLE_RGB[1:].lower(): QColor("#67E8F9"),
        }

        # Auswahlzustand (Zeile, Spalte), jeweils inklusive.
        self._sel_anchor = None
        self._sel_head = None
        self._rtl_drag_anchor = None
        self._rtl_partial = None
        self._local_mouse_selection = False
        self._selection_explicit = False
        self._mouse_drag_origin = None
        self._mouse_dragged = False
        self._editor_mouse_press = False
        self._double_click = None
        self._selection_scroll_timer = QTimer(self)
        self._selection_scroll_timer.setInterval(150)
        self._selection_scroll_timer.timeout.connect(self._scroll_selection)
        self._selection_scroll_direction = None
        self._selection_scroll_column = 0
        # VT escape sequences can straddle PTY reader chunks.
        self._selection_control_tail = b""
        # Reedline asks the terminal for the cursor position (CSI 6 n) before
        # painting its first prompt. Keep a tiny tail so the query is also
        # recognized when PTY reads split the control sequence.
        self._cursor_query_tail = b""

        self._cell_w = 1.0
        self._cell_h = 1.0
        self._ascent = 0.0
        self._last_cursor = None
        # Bounded, content-free startup cursor transitions for VT diagnostics.
        self._cursor_diagnostics = deque(maxlen=80)
        self._cursor_diagnostics_start = monotonic()

        from shelldeck_vt_trace import VtRawTrace
        self._vt_raw_trace = VtRawTrace()
        self._vt_trace_start_snapshot = None
        self._vt_trace_start_geometry = None
        self._vt_trace_destination = None
        # Standalone grids retain the old opt-in default. ShellDeck tabs
        # explicitly select only the originating restored tab.
        self._startup_capture_eligible = bool(startup_capture_eligible)
        self._cursor_visible_phase = True
        self.cursor_blink = True
        self._blink_timer = QTimer(self)
        self._blink_timer.setInterval(530)
        self._blink_timer.timeout.connect(self._toggle_cursor_phase)

        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent, True)
        self._recompute_metrics()
        # This floating badge is a child overlay, NOT a layout item. Showing or
        # hiding it cannot change terminal rows/cols or trigger PTY SIGWINCH.
        self._build_trace_badge()
        self._start_explicit_startup_trace()

    def _diagnostic_language(self):
        return getattr(getattr(self.parentWidget(), "window", None), "ui_language", "de")

    def _build_trace_badge(self):
        language = self._diagnostic_language()
        self._trace_badge = QFrame(self)
        apply_ui_direction(self._trace_badge, language)
        self._trace_badge.setObjectName("ShellDeckVtTraceBadge")
        self._trace_badge.setStyleSheet(
            "QFrame#ShellDeckVtTraceBadge { background: #491c21; "
            "border: 1px solid #f87171; border-radius: 6px; } "
            "QLabel { color: #fecaca; font-weight: bold; } "
            "QPushButton { color: white; background: #8b1e2a; "
            "padding: 3px 7px; border: 1px solid #f87171; border-radius: 4px; } "
            "QPushButton:hover { background: #b91c1c; }"
        )
        bar = QHBoxLayout(self._trace_badge)
        bar.setContentsMargins(7, 3, 5, 3)
        bar.setSpacing(7)
        self._trace_label = QLabel("● REC", self._trace_badge)
        self._trace_button = QPushButton(translate("diag.stop", language), self._trace_badge)
        self._trace_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._trace_button.setToolTip(
            translate("diag.badge_tip", language)
        )
        self._trace_button.clicked.connect(self.toggle_vt_raw_trace)
        bar.addWidget(self._trace_label)
        bar.addWidget(self._trace_button)
        self._trace_badge.hide()

    def _position_trace_badge(self):
        self._trace_badge.adjustSize()
        self._trace_badge.move(max(0, self.width() - self._trace_badge.width() - 8), 8)
        self._trace_badge.raise_()

    def _sync_trace_badge(self):
        trace = self._vt_raw_trace
        started = self._vt_trace_start_snapshot is not None
        self._trace_badge.setVisible(started)
        self.refresh_diagnostic_language()

    def _refresh_overlay_direction(self, language):
        apply_ui_direction(self._trace_badge, language)

    def refresh_diagnostic_language(self):
        """Refresh only the overlay; never start, stop or clear a recording."""
        language = self._diagnostic_language()
        trace = self._vt_raw_trace
        refresh_direction = getattr(self, "_refresh_overlay_direction", None)
        if callable(refresh_direction):
            refresh_direction(language)
        search_dialog = getattr(self, "_search_dialog", None)
        if search_dialog is not None:
            search_dialog.setWindowTitle(translate("status.snapshot_search", language))
        self._trace_label.setText("● REC" if trace.active else translate("diag.ended", language))
        self._trace_button.setText(translate("diag.stop", language) if trace.active else translate("qc.save", language))
        self._trace_button.setToolTip(translate("diag.badge_tip", language))
        if self._vt_trace_start_snapshot is not None:
            self._position_trace_badge()
        if self._model is None:
            self.update()  # Repaint only the localized fallback notice.

    def _start_explicit_startup_trace(self):
        """Start *before* the first child PTY is spawned, never by default."""
        from shelldeck_vt_startup_capture_274 import claim_startup_trace_directory
        try:
            directory = claim_startup_trace_directory(
                eligible=self._startup_capture_eligible)
        except (OSError, ValueError) as exc:
            # A broken opt-in must not prevent terminal startup.
            import sys
            print(translate("diag.startup_disabled", self._diagnostic_language()).format(error=exc),
                  file=sys.stderr)
            return
        if directory is None or self._model is None:
            return
        from shelldeck_vt_diagnostic import model_snapshot
        self._vt_trace_destination = directory
        self._vt_trace_start_snapshot = model_snapshot(self._model)
        self._vt_trace_start_geometry = (self._model.rows, self._model.cols)
        self._vt_raw_trace.start()
        self.trace_event("trace_started", rows=self._model.rows,
                         cols=self._model.cols)
        self._sync_trace_badge()

    # --- Verfügbarkeit ----------------------------------------------------
    def is_usable(self) -> bool:
        """True, wenn ein echtes VT-Modell vorhanden ist (pyte installiert)."""
        return self._model is not None

    def model(self) -> Optional[vt.VtScreen]:
        return self._model

    def set_history_lines(self, lines: int) -> bool:
        """Aendert die Scrollback-Grenze, ohne das sichtbare Gitter zu loeschen."""
        if self._model is None or not self._model.has_history():
            return False
        changed = self._model.set_history_lines(normalize_vt_scrollback_lines(lines))
        if changed:
            self.update()
        return changed

    # --- Schrift/Metrik ---------------------------------------------------
    def setFont(self, font: QFont) -> None:  # noqa: N802 (Qt-Namenskonvention)
        font.setFixedPitch(True)
        super().setFont(font)
        self._font = font
        self._glyph_fonts.clear()
        self._recompute_metrics()
        self._apply_grid_from_size()
        self.update()

    def _recompute_metrics(self) -> None:
        metrics = QFontMetricsF(self._font)
        # Monospace: horizontalAdvance("M") ist die Zellbreite.
        self._cell_w = max(1.0, metrics.horizontalAdvance("M") or metrics.averageCharWidth() or 8.0)
        self._cell_h = max(1.0, metrics.lineSpacing() or metrics.height() or 16.0)
        self._ascent = metrics.ascent()

    def cell_size(self):
        return self._cell_w, self._cell_h

    def cursor_diagnostic(self):
        """Content-free cursor geometry snapshot for VT/UI debugging.

        Never record surrounding terminal text or user input. This reports
        only the parser coordinates and pixel location used by the painter.
        """
        if self._model is None:
            return None
        state = self._model.cursor
        x, y = int(state["x"]), int(state["y"])
        return {
            "x": x, "y": y,
            "rows": int(self._model.rows), "cols": int(self._model.cols),
            "cell_width": float(self._cell_w),
            "cell_height": float(self._cell_h),
            "paint_x": int(x * self._cell_w),
            "paint_y": int(y * self._cell_h),
            "focus": bool(self.hasFocus()),
            "hidden": bool(state.get("hidden", False)),
        }

    def _record_cursor_transition(self, reason: str, before=None, **details):
        """Record only coordinates/geometry, never terminal input or output."""
        if self._model is None:
            return
        cursor = self._model.cursor
        after = (int(cursor.get("x", 0)), int(cursor.get("y", 0)))
        stamp = round(monotonic() - self._cursor_diagnostics_start, 3)
        self._cursor_diagnostics.append((stamp, str(reason), before, after,
                                         int(self._model.rows), int(self._model.cols),
                                         tuple(sorted(details.items()))))

    def _cursor_diagnostic_text(self):
        lines = ["Cursor transitions (seconds since grid creation; no input or screen contents):"]
        for stamp, reason, before, after, rows, cols, details in self._cursor_diagnostics:
            lines.append(f"{stamp:.3f}s {reason}: {before} -> {after} "
                         f"grid={rows}x{cols} {dict(details)}")
        return "\n".join(lines) + "\n"

    # --- Datenzufuhr ------------------------------------------------------
    def feed(self, data) -> None:
        """Rohbytes/Text in das Modell geben und betroffene Zeilen neu zeichnen."""
        if self._model is None:
            return
        self._vt_raw_trace.append(data)
        if (self._vt_trace_start_snapshot is not None
                and not self._vt_raw_trace.active):
            # Reaching the bounded trace limit ends recording automatically,
            # but the Save button must remain visible until export succeeds.
            self._sync_trace_badge()
        self._invalidate_selection_on_screen_erase(data)
        # Die bereits vorhandene Reader-ACK-Sperre bleibt unverändert.
        # Einzelne GUI-Slots übergeben dem VT-Modell kleinere Teilstücke,
        # ohne Bytes wegzulassen, Terminalsequenzen zu interpretieren oder
        # zwischenzeitlich die Bildschirmdarstellung zu verändern.
        counters = getattr(self, "_vt_feed_counters", None)
        if counters is None:
            counters = self._vt_feed_counters = FeedCounters()
        before_cursor = self._model.cursor
        before_position = (int(before_cursor.get("x", 0)), int(before_cursor.get("y", 0)))
        piece_count = 0
        for part in terminal_feed_chunks(data):
            self._model.feed(part)
            piece_count += 1
        counters.record(len(data), piece_count)
        raw = data if isinstance(data, bytes) else str(data).encode("utf-8", "replace")
        self._reply_to_cursor_position_queries(raw)
        after_cursor = self._model.cursor
        after_position = (int(after_cursor.get("x", 0)), int(after_cursor.get("y", 0)))
        if before_position != after_position or len(self._cursor_diagnostics) < 5:
            self._record_cursor_transition("pty_feed", before_position, bytes=len(data),
                                           controls=self._control_sequence_summary(data))
        # Readline may erase a longer command with CSI K after moving the
        # cursor. Repaint the whole shell grid for erasure sequences only;
        # ordinary output keeps the fast, sparse dirty-row updates.
        redraw_with_erase = b"\x1b[K" in raw or any(
            b"\x1b[" + n + b"K" in raw for n in (b"0", b"1", b"2")
        )
        # ShellDeck's foreground progress writers use CSI K to replace one
        # line. Keep the established full repaint workaround for line editors
        # and other shells, but not for every native-shell download update.
        native_shell = str(getattr(self.parentWidget(), "shell_type", "")).lower() == "shelldeck"
        self._repaint_dirty(force_shell_full=redraw_with_erase and (
            not native_shell or self._shelldeck_line_editor_active()))

    def _invalidate_selection_on_screen_erase(self, data) -> None:
        """Drop stale highlights only for explicit whole-screen erasures.

        Detect CSI 2J/3J (including private parameter variants with optional
        preceding zeros) and RIS. A small tail handles an escape split between
        PTY reads; normal scroll or line erase CSI K retains the selection.
        """
        raw = bytes(data) if isinstance(data, (bytes, bytearray)) else str(data).encode("utf-8", "replace")
        combined = self._selection_control_tail + raw
        # A minimal bounded detector, not a second VT terminal parser.
        erase = bool(re.search(rb"\x1b\[[0;]*[23]J|\x1bc", combined))
        self._selection_control_tail = combined[-16:]
        if erase and self.has_selection():
            self.clear_selection()

    def _reply_to_cursor_position_queries(self, raw: bytes) -> None:
        """Answer terminal CPR queries so line editors can anchor at the cursor.

        Reedline uses CSI 6 n to learn the prompt origin. Without the reply,
        its safe fallback is the bottom terminal row, which makes a new
        ShellDeck Shell prompt appear at the bottom of an otherwise empty view.
        """
        tail = self._cursor_query_tail
        combined = tail + raw
        tail_length = len(tail)
        matches = [match for match in re.finditer(rb"\x1b\[(\?)?6n", combined)
                   if match.end() > tail_length]
        self._cursor_query_tail = combined[-4:]
        if not matches or self._model is None:
            return

        cursor = self._model.cursor
        row = int(cursor.get("y", 0)) + 1
        col = int(cursor.get("x", 0)) + 1
        for match in matches:
            private = b"?" if match.group(1) else b""
            self.dataReady.emit(b"\x1b[" + private + str(row).encode("ascii")
                                + b";" + str(col).encode("ascii") + b"R")

    def reset(self) -> None:
        self.clear_selection()
        self._selection_control_tail = b""
        self._cursor_query_tail = b""
        if self._model is not None:
            self._model.reset()
        self.update()

    @staticmethod
    def _control_sequence_summary(data) -> str:
        """Nur VT-Steuerklassen protokollieren, niemals Terminalinhalt."""
        raw = data if isinstance(data, bytes) else str(data).encode("utf-8", "replace")
        names = []
        for match in re.finditer(rb"\x1b\[[0-?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)|[\r\n\b]", raw):
            token = match.group()
            if token.startswith(b"\x1b["):
                # Parameterwerte vermeiden: nur CSI-Endkennung und Privatmodus.
                names.append("CSI:" + chr(token[-1]) + ("?" if b"?" in token[:4] else ""))
            elif token.startswith(b"\x1b]"):
                names.append("OSC")
            else:
                names.append({13: "CR", 10: "LF", 8: "BS"}.get(token[0], "CTRL"))
        return ",".join(names[:48]) + (",..." if len(names) > 48 else "")

    def _repaint_dirty(self, *, force_shell_full: bool = False) -> None:
        if self._model is None:
            return
        dirty = set(self._model.dirty_lines())
        cursor = self._model.cursor
        cursor_state = (cursor.get("x", 0), cursor.get("y", 0),
                        cursor.get("hidden", False))
        if cursor_state != self._last_cursor:
            # Even pure cursor-movement sequences must redraw the old/new
            # cursor cells, including movement within the same row.
            dirty.add(cursor_state[1])
            if self._last_cursor is not None:
                dirty.add(self._last_cursor[1])
        self._last_cursor = cursor_state
        self._model.clear_dirty()
        if force_shell_full and not self._model.in_alternate_screen():
            # Erasing a long Readline entry must not leave old glyphs in
            # regions missed by sparse Qt updates. Keep this exceptional.
            self.update()
            return
        if self._model.in_alternate_screen():
            # Vollbildprogramme (htop/vim/mc) zeichnen viele getrennte Bereiche
            # eines Frames gleichzeitig um, teils mit DECSTBM-Scrollregionen.
            # pytes Dirty-Zeilen beschreiben nicht in allen Faellen den ganzen
            # sichtbaren Veraenderungsbereich. Ein unvollstaendiger Qt-Repaint
            # laesst sonst alte Glyphen mitten in der Prozessliste stehen.
            # QWidget.update() fasst Aufrufe bis zum naechsten Paint-Event
            # zusammen. Der schnelle partielle Pfad fuer Shell/Scrollback
            # bleibt unten unveraendert.
            self.update()
            return
        spans = _coalesce_dirty_rows(dirty, self._model.rows)
        if not spans:
            return
        # Avoid a storm of repaint requests for heavily fragmented updates.
        if len(spans) > 8 or sum(end - start + 1 for start, end in spans) > self._model.rows // 2:
            spans = [(spans[0][0], spans[-1][1])]
        for top, bottom in spans:
            y_px = int(top * self._cell_h)
            h_px = int((bottom - top + 1) * self._cell_h) + 1
            self.update(0, y_px, self.width(), h_px)

    # --- Geometrie --------------------------------------------------------
    def _grid_size_for(self, width: int, height: int):
        cols = max(1, int(width // self._cell_w))
        rows = max(1, int(height // self._cell_h))
        return rows, cols

    def _audit_grid_resize(self, event):
        audit = getattr(self, "_resize_audit", None)
        if audit is None or not audit.enabled or self._model is None:
            return
        screen = self._model.screen.normal
        history = getattr(screen, "history", None)
        visible = [screen.buffer.get(y) for y in range(self._model.rows)]
        cursor = self._model.cursor
        audit.record(event, width=self.width(), height=self.height(),
                     rows=self._model.rows, cols=self._model.cols,
                     visible_lines=sum(bool(line) for line in visible),
                     visible_cells=sum(len(line) for line in visible if line),
                     history_lines=(len(history.top) + len(history.bottom))
                     if history is not None else 0,
                     cursor_x=int(cursor["x"]), cursor_y=int(cursor["y"]))

    def _apply_grid_from_size(self) -> None:
        if self._model is None:
            return
        rows, cols = self._grid_size_for(self.width(), self.height())
        old_rows, old_cols = self._model.rows, self._model.cols
        old_cursor = self._model.cursor
        before_position = (int(old_cursor.get("x", 0)), int(old_cursor.get("y", 0)))
        if (rows, cols) != (old_rows, old_cols):
            self._audit_grid_resize("vt_resize_before")
        if self._model.resize(rows, cols):
            self._audit_grid_resize("vt_resize_after")
            self._record_cursor_transition("grid_resize", before_position,
                                           old_rows=old_rows, old_cols=old_cols)
            self.trace_event("grid_cells_changed", old_rows=old_rows, old_cols=old_cols,
                             rows=rows, cols=cols)
            # Bei einer veraenderten Zellgeometrie sind alle Zeilen neu zu
            # zeichnen, nicht nur die von Qt neu freigelegte Fensterregion.
            self._last_cursor = None
            self.update()
            self.sizeChanged.emit(rows, cols)

    def resizeEvent(self, event) -> None:
        self.trace_event("grid_widget_resize", width=self.width(), height=self.height())
        super().resizeEvent(event)
        self._apply_grid_from_size()
        self._position_trace_badge()

    def sizeHint(self) -> QSize:
        if self._model is None:
            return QSize(640, 384)
        return QSize(int(self._model.cols * self._cell_w),
                     int(self._model.rows * self._cell_h))

    # --- Fokus/Cursor-Blinken --------------------------------------------
    def focusInEvent(self, event) -> None:
        self.trace_event("grid_focus_in")
        super().focusInEvent(event)
        if self.cursor_blink:
            self._cursor_visible_phase = True
            self._blink_timer.start()
        self.update()

    def focusOutEvent(self, event) -> None:
        self.trace_event("grid_focus_out")
        self._finish_local_drag()
        super().focusOutEvent(event)
        self._blink_timer.stop()
        self._cursor_visible_phase = True
        self.update()

    def _toggle_cursor_phase(self) -> None:
        self._cursor_visible_phase = not self._cursor_visible_phase
        self._update_cursor_region()

    def _update_cursor_region(self) -> None:
        """Invalidate the visual caret, not just its logical terminal cell."""
        if self._model is None:
            return
        cur = self._model.cursor
        x, y = cur["x"], cur["y"]
        if 0 <= y < self._model.rows:
            cells = self._model.row_cells(y)
            span = paint_spans(cells).get(x)
            if span is not None and rtl_word_cell(cells[span[0]]["char"]):
                # The shaped caret can be several cells away from the logical
                # position. Repaint the row in BOTH blink phases, including
                # its background, so the narrow caret disappears cleanly.
                self.update(0, int(y * self._cell_h), self.width(),
                            int(self._cell_h) + 1)
                return
        rect = QRect(int(x * self._cell_w), int(y * self._cell_h),
                     int(self._cell_w) + 1, int(self._cell_h) + 1)
        self.update(rect)

    def _restart_cursor_blink(self) -> None:
        if self.cursor_blink and self.hasFocus():
            self._cursor_visible_phase = True
            self._blink_timer.start()
            self._update_cursor_region()

    # --- Scrollback (Mausrad) --------------------------------------------
    def wheelEvent(self, event) -> None:
        # In einem TUI mit aktivierter xterm-Maussteuerung gehoert das Rad
        # dem Programm, nicht dem pyte-Verlauf. Umschalt erzwingt Scrollback.
        delta = event.angleDelta().y()
        if (
            not self._local_mouse_selection
            and self._mouse_tracking_level()
            and not self._shelldeck_line_editor_active()
            and not (event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
        ):
            if delta:
                count = min(8, max(1, abs(delta) // 120))
                kind = "wheel_up" if delta > 0 else "wheel_down"
                for _ in range(count):
                    self._send_sgr_mouse(kind, event)
            event.accept()
            return
        if self._model is not None and self._model.in_alternate_screen():
            # A TUI renders its own viewport. Paging pyte.HistoryScreen here
            # would mix saved shell lines with htop/vim's live screen.
            # Xterm 1007 may instead request cursor keys for wheel events.
            if delta and self._model.alternate_scroll_mode() and not (
                event.modifiers() & Qt.KeyboardModifier.ShiftModifier
            ):
                key = b"\x1b[A" if delta > 0 else b"\x1b[B"
                steps = min(8, max(1, abs(delta) // 120))
                self.dataReady.emit(key * steps)
            event.accept()
            return
        if self._model is None or not self._model.has_history():
            super().wheelEvent(event)
            return
        if delta > 0:
            self._model.scroll_history("up")
        elif delta < 0:
            self._model.scroll_history("down")
        if self._local_mouse_selection:
            pos = event.position()
            self._extend_selection(*self._cell_at(pos), pixel_x=pos.x())
        self.update()
        event.accept()

    def set_prompt_role_colors(self, colors):
        """Nur ShellDeck-eigene SGR-Rollen neu zeichnen; VT bleibt unverändert."""
        self.prompt_role_colors = {
            PROMPT_ROLE_RGB[1:].lower(): QColor(colors.get("prompt", "#86EFAC")),
            ENVIRONMENT_ROLE_RGB[1:].lower(): QColor(colors.get("environment", "#67E8F9")),
        }
        self.update()

    # --- Farbauflösung ----------------------------------------------------
    def _resolve_color(self, value, default: QColor) -> QColor:
        if not value or value == "default":
            return default
        role = self.prompt_role_colors.get(str(value).lstrip("#").lower())
        if role is not None and role.isValid():
            return role
        color = _cached_terminal_color(str(value))
        return color if color.isValid() else default

    def _font_for_cell(self, cell: Dict) -> QFont:
        """Return a reused font for the four terminal text attributes."""
        key = (bool(cell["bold"]), bool(cell["italics"]),
               bool(cell["underscore"]), bool(cell["strikethrough"]))
        result = self._glyph_fonts.get(key)
        if result is None:
            result = QFont(self._font)
            result.setBold(key[0])
            result.setItalic(key[1])
            result.setUnderline(key[2])
            result.setStrikeOut(key[3])
            self._glyph_fonts[key] = result
        return result

    # --- Tastatureingabe --------------------------------------------------
    def keyPressEvent(self, event) -> None:
        if self._model is None:
            super().keyPressEvent(event)
            return
        mods = event.modifiers()
        ctrl = bool(mods & Qt.KeyboardModifier.ControlModifier)
        alt = bool(mods & Qt.KeyboardModifier.AltModifier)
        shift = bool(mods & Qt.KeyboardModifier.ShiftModifier)
        meta = bool(mods & Qt.KeyboardModifier.MetaModifier)
        key = event.key()

        # Copy/Paste-Kurzbefehle zuerst (Terminal-Konvention: Ctrl+Shift+C/V).
        if ctrl and shift and key == Qt.Key.Key_C:
            self.copy_selection()
            event.accept()
            return
        if ctrl and shift and key == Qt.Key.Key_V:
            self.paste_clipboard()
            event.accept()
            return
        # Verbreitete zusaetzliche Terminal-Kuerzel. Ctrl+V bleibt beim
        # laufenden Programm (z. B. vim: Literal-Insert).
        if ctrl and not shift and key == Qt.Key.Key_Insert:
            self.copy_selection()
            event.accept()
            return
        if shift and not ctrl and key == Qt.Key.Key_Insert:
            self.paste_clipboard()
            event.accept()
            return

        # Reine Modifiertasten erzeugen keine Ausgabe.
        if key in (Qt.Key.Key_Control, Qt.Key.Key_Shift, Qt.Key.Key_Alt,
                   Qt.Key.Key_Meta, Qt.Key.Key_AltGr):
            super().keyPressEvent(event)
            return

        name = _KEY_NAMES.get(key, "")
        text = event.text()
        # Manche Plattformen liefern bei Ctrl+Buchstabe keinen Text -> aus der
        # Taste rekonstruieren, damit die Ctrl-Codierung greift.
        if not name and ctrl and not text and Qt.Key.Key_A <= key <= Qt.Key.Key_Z:
            text = chr(key)

        data = keyenc.encode_key(
            name, text, ctrl=ctrl, alt=alt, shift=shift, meta=meta,
            application_cursor=self._model.application_cursor_keys(),
        )
        if data:
            self.dataReady.emit(bytes(data))
            event.accept()
        else:
            super().keyPressEvent(event)

    # --- xterm-SGR-Mausereignisse (nur nach ausdruecklicher Anforderung) --
    def _mouse_tracking_level(self) -> int:
        if self._model is None:
            return 0
        return self._model.sgr_mouse_tracking_level()

    def _shelldeck_line_editor_active(self) -> bool:
        """True while Reedline owns the editable ShellDeck prompt."""
        if self._model is None or self._model.in_alternate_screen():
            return False
        host = self.parentWidget()
        if str(getattr(host, "shell_type", "")).strip().lower() != "shelldeck":
            return False
        # Native GUI shell marks its editor explicitly; foreground programs
        # using ordinary bracketed paste are not mistaken for Reedline.
        return self._model.shelldeck_editor_active()

    @staticmethod
    def _button_name(button):
        if button == Qt.MouseButton.LeftButton:
            return "left"
        if button == Qt.MouseButton.MiddleButton:
            return "middle"
        if button == Qt.MouseButton.RightButton:
            return "right"
        return None

    @staticmethod
    def _drag_button(buttons):
        for qt_button, name in ((Qt.MouseButton.LeftButton, "left"),
                                (Qt.MouseButton.MiddleButton, "middle"),
                                (Qt.MouseButton.RightButton, "right")):
            if buttons & qt_button:
                return name
        return None

    def _send_sgr_mouse(self, kind, event, button="left", *, editor_click=False) -> None:
        row, col = self._cell_at(event.position().toPoint())
        mods = event.modifiers()
        self.dataReady.emit(encode_sgr_mouse(
            kind, row, col, button=button,
            shift=bool(mods & Qt.KeyboardModifier.ShiftModifier),
            alt=bool(mods & Qt.KeyboardModifier.AltModifier),
            ctrl=not editor_click and bool(mods & Qt.KeyboardModifier.ControlModifier),
        ))

    # --- Mausauswahl / Zwischenablage ------------------------------------
    def _cell_at(self, pos):
        col = int(pos.x() // self._cell_w)
        row = int(pos.y() // self._cell_h)
        cols = self._model.cols if self._model else 1
        rows = self._model.rows if self._model else 1
        col = max(0, min(cols - 1, col))
        row = max(0, min(rows - 1, row))
        return row, col

    def _application_mouse_active(self, event):
        return (self._mouse_tracking_level() and not self._shelldeck_line_editor_active()
                and not (event.modifiers() & Qt.KeyboardModifier.ShiftModifier))

    def _start_selection(self, row, first, last, *, explicit=False):
        self._local_mouse_selection = True
        self._selection_explicit = explicit
        self._mouse_drag_origin = None
        self._mouse_dragged = False
        self._rtl_drag_anchor = None
        self._rtl_partial = None
        self._sel_anchor = (row, first)
        self._sel_head = (row, last)
        self._sel_anchor_row_id = self._selection_row_id(row)
        self._sel_head_row_id = self._sel_anchor_row_id
        self._selection_frozen_text = None
        self.update()

    @staticmethod
    def _cursor_click_modifier(mods):
        """Qt maps ControlModifier to Cmd on macOS, Ctrl on Linux/Windows.

        Use the native shortcut convention: physical Ctrl+click on a Mac
        may be interpreted by the window system as a right click.
        """
        return mods == Qt.KeyboardModifier.ControlModifier

    def mousePressEvent(self, event) -> None:
        self.setFocus()
        button = self._button_name(event.button())
        mods = event.modifiers()
        self._editor_mouse_press = False
        if (button == "left" and self._shelldeck_line_editor_active()
                and self._cursor_click_modifier(mods)):
            # Ctrl+click retains Reedline's click-to-cursor without stealing
            # normal terminal text selection. Do not send the Ctrl modifier.
            self.clear_selection()
            self._editor_mouse_press = True
            self._send_sgr_mouse("press", event, "left", editor_click=True)
            event.accept()
            return
        if (button == "left" and self._model is not None
                and self._cursor_click_modifier(mods)
                and not self._application_mouse_active(event)):
            host = self.parentWidget()
            move = getattr(host, "move_bash_grid_cursor", None)
            shell = str(getattr(host, "shell_type", "")).lower()
            pos = event.position()
            row, col = self._cell_at(pos)
            if shell == "bash" and callable(move):
                target = self._rtl_cursor_target(row, col, pos.x())
                moved = (move(self._model, row, col, rtl_target=target) if target is not None
                         else move(self._model, row, col))
                if moved:
                    self.clear_selection()
                    self._restart_cursor_blink()
                    self._editor_mouse_press = True
                    event.accept()
                    return
            if shell and shell not in {"bash", "shelldeck"}:
                status = getattr(getattr(host, "window", None), "show_status", None)
                if callable(status):
                    status(translate("shell_diag.cursor_unsupported",
                                     getattr(getattr(host, "window", None), "ui_language", "de")))
        if button and self._application_mouse_active(event):
            self.clear_selection()
            self._send_sgr_mouse("press", event, button)
            event.accept()
            return
        if button == "left" and self._model is not None:
            pos = event.position()
            row, col = self._cell_at(pos)
            previous = self._double_click
            self._double_click = None
            triple = (previous is not None
                      and monotonic() - previous[0] <= QApplication.doubleClickInterval() / 1000
                      and previous[1] == self._selection_row_id(row)
                      and abs(previous[2] - col) <= 1)
            if triple:
                self._start_selection(row, 0, self._model.cols - 1, explicit=True)
            else:
                self._start_selection(row, col, col)
                self._mouse_drag_origin = (self._sel_anchor_row_id, pos.x())
                if mods == Qt.KeyboardModifier.NoModifier:
                    self._begin_rtl_drag(row, col, pos.x())
            event.accept()
            return
        if button == "middle" and self._model is not None:
            self.paste_clipboard(selection=True)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event) -> None:
        if (event.button() != Qt.MouseButton.LeftButton or self._model is None
                or self._application_mouse_active(event)
                or self._cursor_click_modifier(event.modifiers())):
            self.mousePressEvent(event)
            return
        row, col = self._cell_at(event.position().toPoint())
        cells = self._model.row_cells(row)
        span = paint_spans(cells).get(col)
        if span is not None:
            first, width, _ = span
            self._start_selection(row, first, first + width - 1, explicit=True)
            self._double_click = (monotonic(), self._selection_row_id(row), col)
            event.accept()
            return
        def category(index):
            value = cells[index]["char"]
            if value.isspace():
                return "space"
            return "word" if value.isalnum() or value == "_" else "punctuation"
        kind = category(col)
        first = last = col
        if kind != "punctuation":
            while first > 0 and category(first - 1) == kind:
                first -= 1
            while last + 1 < len(cells) and category(last + 1) == kind:
                last += 1
        self._start_selection(row, first, last, explicit=True)
        self._double_click = (monotonic(), self._selection_row_id(row), col)
        event.accept()

    def _rtl_run(self, cells, span):
        if span is None or not rtl_word_cell(cells[span[0]]["char"]):
            return None
        start, width, text = span
        return ShapedRun(text, self._font_for_cell(cells[start]), width * self._cell_w, self)

    def _rtl_cursor_target(self, row, col, pixel_x):
        cells = self._model.row_cells(row)
        span = paint_spans(cells).get(col)
        if span is None or not rtl_cursor_boundaries(cells, span):
            return None
        run = self._rtl_run(cells, span)
        if run is None:
            return None
        index = run.internal_caret_at(pixel_x - span[0] * self._cell_w)
        return (span, index) if index is not None else None

    def _rtl_cursor_x(self, cells, spans, row, col):
        """Paint an internal logical Bash point at its actual visual edge."""
        if (str(getattr(self.parentWidget(), "shell_type", "")).lower() != "bash"
                or self._model is None or self._model.in_alternate_screen()
                or not self._model.bracketed_paste() or self._mouse_tracking_level()):
            return None
        span = spans.get(col)
        if span is None:
            return None
        word = rtl_cursor_boundaries(cells, span)
        index = word.get(col - span[0]) if word else None
        if index is None:
            return None
        run = self._rtl_run(cells, span)
        edge = run.internal_caret_x(index) if run is not None else None
        if edge is None:
            return None
        from shelldeck_bash_click import visible_bash_click
        candidate = visible_bash_click(self._model, row, col, rtl_target=(span, index))
        if candidate is None or candidate[1] != candidate[2]:
            return None
        return span[0] * self._cell_w + edge

    def _begin_rtl_drag(self, row, col, pixel_x):
        cells = self._model.row_cells(row)
        span = paint_spans(cells).get(col)
        run = self._rtl_run(cells, span)
        if run is not None and run.ranges:
            self._rtl_drag_anchor = (self._selection_row_id(row), span,
                                     pixel_x - span[0] * self._cell_w,
                                     self._cell_w, self._font_for_cell(cells[span[0]]).toString())

    def _update_rtl_drag(self, row, col, pixel_x):
        self._rtl_partial = None
        anchor = self._rtl_drag_anchor
        if anchor is None or pixel_x is None or self._selection_row_id(row) != anchor[0]:
            return
        cells = self._model.row_cells(row)
        span = paint_spans(cells).get(col)
        if (span != anchor[1] or self._cell_w != anchor[3]
                or self._font_for_cell(cells[span[0]]).toString() != anchor[4]):
            return
        run = self._rtl_run(cells, span)
        result = run.select(anchor[2], pixel_x - span[0] * self._cell_w) if run else None
        if result is not None and run.selection_rect(*result) is not None:
            self._rtl_partial = (anchor[0], span, *result)

    def _extend_selection(self, row, col, *, pixel_x=None):
        head_id = self._selection_row_id(row)
        origin = self._mouse_drag_origin
        if origin is not None:
            if pixel_x is None:
                self._mouse_dragged = (head_id != origin[0] or col != self._sel_anchor[1])
            else:
                self._mouse_dragged = selection_drag_started(
                    origin[1], pixel_x, self._cell_w, row_changed=head_id != origin[0])
        if origin is None or self._mouse_dragged:
            self._update_rtl_drag(row, col, pixel_x)
        else:
            self._rtl_partial = None
        self._sel_head = (row, col)
        self._sel_head_row_id = head_id
        self._selection_frozen_text = None
        self.update()

    def _finish_local_drag(self):
        """Stop selection autoscroll even when Qt loses the mouse release."""
        if not getattr(self, "_local_mouse_selection", False):
            return
        self._selection_scroll_timer.stop()
        self._selection_scroll_direction = None
        self._local_mouse_selection = False
        self._rtl_drag_anchor = None
        if self.has_selection():
            self._selection_frozen_text = self._selection_text_visible()
        else:
            self.clear_selection()

    def event(self, event):
        if event.type() in (QEvent.Type.UngrabMouse, QEvent.Type.Hide):
            self._finish_local_drag()
        return super().event(event)

    def _scroll_selection(self):
        if not self._local_mouse_selection or self._model is None:
            self._selection_scroll_timer.stop()
            return
        if (not self.isVisible() or
                not QApplication.mouseButtons() & Qt.MouseButton.LeftButton):
            self._finish_local_drag()
            return
        direction = self._selection_scroll_direction
        if direction and self._model.scroll_history(direction):
            row = 0 if direction == "up" else self._model.rows - 1
            self._extend_selection(row, self._selection_scroll_column)

    def mouseMoveEvent(self, event) -> None:
        if self._local_mouse_selection and event.buttons() & Qt.MouseButton.LeftButton:
            pos = event.position()
            row, col = self._cell_at(pos)
            self._extend_selection(row, col, pixel_x=pos.x())
            self._selection_scroll_column = col
            self._selection_scroll_direction = ("up" if pos.y() < 0 else
                                                "down" if pos.y() >= self.height() else None)
            if self._selection_scroll_direction:
                if not self._selection_scroll_timer.isActive():
                    self._selection_scroll_timer.start()
            else:
                self._selection_scroll_timer.stop()
            event.accept()
            return
        if self._editor_mouse_press:
            event.accept()
            return
        level = self._mouse_tracking_level()
        if self._application_mouse_active(event):
            pressed = self._drag_button(event.buttons())
            if level == 1003 or (level == 1002 and pressed):
                self._send_sgr_mouse("drag" if pressed else "move", event,
                                     pressed or "left")
                event.accept()
                return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event) -> None:
        button = self._button_name(event.button())
        if button == "left" and self._local_mouse_selection:
            self._selection_scroll_timer.stop()
            # The release may be the only event at the final position. Keep
            # fractional coordinates and do not alter explicit word/line picks.
            if self._mouse_drag_origin is not None:
                pos = event.position()
                self._extend_selection(*self._cell_at(pos), pixel_x=pos.x())
            self._finish_local_drag()
            event.accept()
            return
        if button == "left" and self._editor_mouse_press:
            self._editor_mouse_press = False
            event.accept()
            return
        if button and self._application_mouse_active(event):
            self._send_sgr_mouse("release", event, button)
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def _create_context_menu(self) -> QMenu:
        """Kontextmenue nur fuer die VT-Ansicht; Shell-Tasten bleiben intakt."""
        menu = RightAlignedMenu(self)
        host = self.parentWidget()
        language = getattr(getattr(host, "window", None), "ui_language", "de")
        # The grid stays LTR; its UI menu must not inherit that direction.
        apply_ui_direction(menu, language)
        copy_action = menu.addAction(translate("vt.copy", language))
        copy_action.setEnabled(self.has_selection())
        copy_action.triggered.connect(self.copy_selection)
        paste_action = menu.addAction(translate("vt.paste", language))
        paste_action.setEnabled(bool(QApplication.clipboard().text()))
        paste_action.triggered.connect(self.paste_clipboard)
        menu.addSeparator()
        select_action = menu.addAction(translate("vt.select_visible", language))
        select_action.setEnabled(self._model is not None)
        select_action.triggered.connect(self.select_all_visible)
        all_action = menu.addAction(translate("vt.select_history", language))
        all_action.setEnabled(self._model is not None)
        all_action.triggered.connect(self.select_all_history)
        clear_action = menu.addAction(translate("vt.clear_selection", language))
        clear_action.setEnabled(self.has_selection())
        clear_action.triggered.connect(self.clear_selection)
        if host is not None and hasattr(host, "populate_vt_context_menu"):
            host.populate_vt_context_menu(menu)
        menu.addSeparator()
        diagnostic = menu.addAction(translate("vt.diagnostic", language))
        diagnostic.setEnabled(self._model is not None)
        diagnostic.triggered.connect(self.save_vt_diagnostic)
        trace_action = menu.addAction(
            translate("vt.trace_stop", language) if self._vt_raw_trace.active
            else (translate("vt.trace_save", language)
                  if self._vt_trace_start_snapshot is not None
                  else translate("vt.trace_start", language))
        )
        trace_action.setEnabled(self._model is not None)
        trace_action.triggered.connect(self.toggle_vt_raw_trace)
        if (host is not None
                and hasattr(host, "restart_shelldeck_with_vt_startup_trace")
                and callable(getattr(getattr(host, "window", None), "close", None))):
            menu.addSeparator()
            restart = menu.addAction(translate("vt.restart", language))
            restart.triggered.connect(host.restart_shelldeck_with_vt_startup_trace)
        return menu

    def trace_event(self, event, **fields):
        trace = getattr(self, "_vt_raw_trace", None)
        if trace is not None:
            trace.event(event, **fields)

    def toggle_vt_raw_trace(self) -> None:
        """Record incoming PTY bytes only after an explicit privacy warning.

        Start recording before launching htop, so the trace contains its entire
        alternate-screen setup. Stop/export via Shift+right click. Raw data
        may contain secrets and must be inspected before sharing.
        """
        language = self._diagnostic_language()
        trace = self._vt_raw_trace
        if not trace.active and self._vt_trace_start_snapshot is None:
            answer = localized_question(self, translate("diag.privacy_title", language),
                                        translate("diag.raw_consent", language), language,
                                        default_no=True, warning=True)
            if answer:
                from shelldeck_vt_diagnostic import model_snapshot
                trace.start()
                self._vt_trace_start_snapshot = model_snapshot(self._model)
                self._vt_trace_start_geometry = (self._model.rows, self._model.cols)
                trace.event("trace_started", rows=self._model.rows, cols=self._model.cols,
                            width=self.width(), height=self.height(),
                            alternate=self._model.in_alternate_screen())
                self._sync_trace_badge()
            return
        if trace.active:
            trace.event("trace_stopped", rows=self._model.rows, cols=self._model.cols,
                        alternate=self._model.in_alternate_screen())
        data = trace.stop()
        self._sync_trace_badge()
        if self._vt_trace_destination is not None:
            from shelldeck_vt_diagnostic import model_snapshot
            from shelldeck_vt_startup_capture_274 import export_startup_trace
            try:
                result = export_startup_trace(
                    self._vt_trace_destination, trace,
                    start_model=self._vt_trace_start_snapshot or "",
                    end_model=model_snapshot(self._model),
                    geometry=self._vt_trace_start_geometry or
                             (self._model.rows, self._model.cols),
                    session_generation=getattr(self.parentWidget(), "_shell_generation", 0),
                )
            except (OSError, ValueError) as exc:
                localized_warning(self, translate("diag.startup_title", language), translate("diag.save_error", language).format(error=exc), language)
                return
            self._clear_completed_trace()
            localized_information(self, translate("diag.startup_saved", language),
                                  translate("diag.startup_saved_body", language).format(path=result.parent), language)
            return
        filename, _ = QFileDialog.getSaveFileName(
            self, translate("diag.raw_save", language), "ShellDeck_VT_Rohdaten.bin",
            translate("diag.binary", language) + " (*.bin)",
        )
        if not filename:
            # Keep the stopped trace in memory for an explicit later export.
            return
        from pathlib import Path
        path = Path(filename)
        try:
            path.write_bytes(data)
            start_geometry = self._vt_trace_start_geometry
            info = (f"bytes={len(data)}\ntruncated={trace.truncated}\n"
                    f"rows={self._model.rows}\ncols={self._model.cols}\n"
                    f"start_rows={start_geometry[0] if start_geometry else 'unknown'}\n"
                    f"start_cols={start_geometry[1] if start_geometry else 'unknown'}\n")
            path.with_suffix('.meta.txt').write_text(info, encoding='utf-8')
            path.with_name(path.stem + '_Ereignisse.jsonl').write_text(
                trace.events_jsonl(), encoding='utf-8'
            )
            if self._vt_trace_start_snapshot is not None:
                path.with_name(path.stem + '_Startmodell.txt').write_text(
                    self._vt_trace_start_snapshot, encoding='utf-8'
                )
        except Exception as exc:
            localized_warning(self, translate("diag.raw_save", language), translate("diag.save_error", language).format(error=exc), language)
            return
        self._clear_completed_trace()
        localized_information(self, translate("diag.raw_saved", language),
                              translate("diag.raw_saved_body", language), language)

    def _clear_completed_trace(self):
        trace = self._vt_raw_trace
        trace._chunks.clear()
        trace._size = 0
        trace.events.clear()
        self._vt_trace_start_snapshot = None
        self._vt_trace_start_geometry = None
        self._vt_trace_destination = None
        self._sync_trace_badge()

    def save_vt_diagnostic(self) -> None:
        """Explicit one-shot capture; never write terminal contents implicitly."""
        if self._model is None:
            return
        language = self._diagnostic_language()
        reply = localized_question(self, translate("diag.snapshot_privacy", language),
                                   translate("diag.snapshot_consent", language), language,
                                   default_no=True, warning=True)
        if not reply:
            return
        filename, _ = QFileDialog.getSaveFileName(
            self, translate("diag.snapshot_save", language), "ShellDeck_VT_Diagnose.txt",
            translate("terminal_ui.text_files", language) + " (*.txt)",
        )
        if not filename:
            return
        from pathlib import Path
        from shelldeck_vt_diagnostic import model_snapshot
        path = Path(filename)
        try:
            # Snapshot is taken before rendering/grabbing to compare the same frame.
            snapshot = model_snapshot(self._model)
            screenshot = self.grab()
            if screenshot.isNull() or not screenshot.save(str(path.with_suffix(".png")), "PNG"):
                raise OSError(translate("diag.png_error", language))
            path.write_text(snapshot + "\n" + self._cursor_diagnostic_text(),
                            encoding="utf-8")
        except Exception as exc:
            localized_warning(self, translate("diag.snapshot_save", language), translate("diag.save_error", language).format(error=exc), language)
            return
        localized_information(self, translate("diag.snapshot_saved", language),
                              translate("diag.snapshot_saved_body", language).format(
                                  text=path.name, image=path.with_suffix('.png').name), language)

    def contextMenuEvent(self, event) -> None:
        # Rechtsklick ist im Mausmodus eine Eingabe an die Anwendung.
        # Im eigenen Shell-Prompt bleibt das Kontextmenue auch bei Reedlines
        # aktivem Mausmodus erreichbar; in Vollbild-TUIs gilt weiter deren
        # Mausprotokoll. Shift+Rechtsklick erzwingt das Menue immer.
        if (
            self._mouse_tracking_level()
            and not self._shelldeck_line_editor_active()
            and not (event.modifiers() & Qt.KeyboardModifier.ShiftModifier)
        ):
            event.accept()
            return
        if self._model is None:
            super().contextMenuEvent(event)
            return
        menu = self._create_context_menu()
        try:
            menu.exec(event.globalPos())
        finally:
            menu.deleteLater()
        event.accept()

    def select_all_visible(self) -> None:
        """Nur die sichtbare VT-Seite markieren, nicht unbemerkt Scrollback."""
        if self._model is None:
            return
        self._selection_explicit = True
        self._mouse_drag_origin = None
        self._mouse_dragged = False
        self._rtl_drag_anchor = self._rtl_partial = None
        self._sel_anchor = (0, 0)
        self._sel_head = (self._model.rows - 1, self._model.cols - 1)
        self._sel_anchor_row_id = self._selection_row_id(0)
        self._sel_head_row_id = self._selection_row_id(self._model.rows - 1)
        self._selection_frozen_text = self._selection_text_visible()
        self.update()

    def select_all_history(self) -> None:
        if self._model is None:
            return
        rows, _ = self._selection_rows()
        if not rows:
            return
        self._selection_explicit = True
        self._mouse_drag_origin = None
        self._mouse_dragged = False
        self._rtl_drag_anchor = self._rtl_partial = None
        self._sel_anchor = (0, 0)
        self._sel_head = (len(rows) - 1, self._model.cols - 1)
        self._sel_anchor_row_id = id(rows[0])
        self._sel_head_row_id = id(rows[-1])
        self._selection_frozen_text = self._selection_text_visible()
        self.update()

    def clear_selection(self) -> None:
        self._local_mouse_selection = False
        self._selection_explicit = False
        self._mouse_drag_origin = None
        self._mouse_dragged = False
        self._rtl_drag_anchor = self._rtl_partial = None
        self._selection_scroll_timer.stop()
        if self._sel_anchor is not None or self._sel_head is not None:
            self._sel_anchor = None
            self._sel_head = None
            self._sel_anchor_row_id = None
            self._sel_head_row_id = None
            self._selection_frozen_text = None
            self.update()

    def has_selection(self) -> bool:
        if self._sel_anchor is None or self._sel_head is None:
            return False
        if getattr(self, "_selection_explicit", False):
            return True
        if getattr(self, "_mouse_drag_origin", None) is not None:
            return self._mouse_dragged
        return (getattr(self, "_rtl_partial", None) is not None
                or self._sel_anchor != self._sel_head
                or self._sel_anchor_row_id != self._sel_head_row_id)

    def _selection_row_id(self, row):
        """Identität der pyte-Verlaufszeile, nicht ihrer Viewport-Position."""
        if self._model is None:
            return None
        try:
            return id(self._model.screen.buffer[int(row)])
        except (IndexError, KeyError, TypeError):
            return None

    def _selection_rows(self):
        screen = self._model.screen
        visible = [screen.buffer[y] for y in range(self._model.rows)]
        if self._model.in_alternate_screen():
            return visible, 0
        history = getattr(screen, "history", None)
        top = list(history.top) if history is not None else []
        bottom = list(history.bottom) if history is not None else []
        return top + visible + bottom, len(top)

    def _selection_bounds(self, rows):
        indices = {id(row): i for i, row in enumerate(rows)}
        a = indices.get(getattr(self, "_sel_anchor_row_id", None))
        b = indices.get(getattr(self, "_sel_head_row_id", None))
        if a is None or b is None:
            return None
        ends = ((a, self._sel_anchor[1]), (b, self._sel_head[1]))
        (r0, c0), (r1, c1) = sorted(ends)
        # Painting and clipboard use the same boundaries, including when
        # one of the selected rows has moved into retained scrollback.
        first_cells = self._model.stored_row_cells(rows[r0])
        if r0 == r1:
            c0, c1 = selection_span_bounds(first_cells, c0, c1)
        else:
            c0, _ = selection_span_bounds(first_cells, c0, c0)
            last_cells = self._model.stored_row_cells(rows[r1])
            _, c1 = selection_span_bounds(last_cells, c1, c1)
        return ((r0, c0), (r1, c1))

    def _normalized_selection(self):
        if getattr(self, "_rtl_partial", None) is not None:
            return None
        if not self.has_selection() or self._model is None:
            return None
        # Fast path for ordinary viewport selections.
        visible = [self._model.screen.buffer[y] for y in range(self._model.rows)]
        bounds = self._selection_bounds(visible)
        if bounds is not None:
            return bounds
        rows, offset = self._selection_rows()
        bounds = self._selection_bounds(rows)
        if bounds is None:
            return None
        (a, c0), (b, c1) = bounds
        end = offset + self._model.rows - 1
        if b < offset or a > end:
            return None
        return ((max(a, offset) - offset, c0 if a >= offset else 0),
                (min(b, end) - offset, c1 if b <= end else self._model.cols - 1))

    @staticmethod
    def _cell_inside_selection(x: int, y: int, selection) -> bool:
        if selection is None:
            return False
        (r0, c0), (r1, c1) = selection
        return r0 <= y <= r1 and (y != r0 or x >= c0) and (y != r1 or x <= c1)

    def _is_selected(self, x: int, y: int) -> bool:
        return self._cell_inside_selection(x, y, self._normalized_selection())

    def selected_text(self) -> str:
        frozen = getattr(self, "_selection_frozen_text", None)
        if frozen is not None:
            return frozen
        return self._selection_text_visible()

    def _selection_text_visible(self) -> str:
        if not self.has_selection() or self._model is None:
            return ""
        rows, _ = self._selection_rows()
        partial = getattr(self, "_rtl_partial", None)
        if partial is not None:
            row_id, span, start, end = partial
            for row in rows:
                if id(row) == row_id:
                    cells = self._model.stored_row_cells(row)
                    if paint_spans(cells).get(span[0]) == span:
                        return span[2][start:end]
                    break
            return ""
        bounds = self._selection_bounds(rows)
        if bounds is None:
            return ""
        (r0, c0), (r1, c1) = bounds
        screen = self._model.screen
        active = screen.alternate if self._model.in_alternate_screen() else screen.normal
        wraps = getattr(active, "_shelldeck_softwrap_rows", {})
        parts = []
        for y in range(r0, r1 + 1):
            row = rows[y]
            start = c0 if y == r0 else 0
            end = c1 + 1 if y == r1 else self._model.cols
            text = "".join(getattr(row.get(x), "data", " ") for x in range(start, end))
            soft_wrap = y < r1 and id(row) in wraps
            parts.append(text if soft_wrap else text.rstrip())
            if y < r1 and not soft_wrap:
                parts.append("\n")
        return "".join(parts)

    def find_transcript_text(self, query: str, backward=False, restart=False) -> bool:
        """Search retained normal-screen history without scrolling the live VT model.

        Search result is displayed in a read-only dialog so historical matches
        are inspectable, including those outside the currently visible grid.
        """
        from PySide6.QtWidgets import QDialog, QVBoxLayout, QPlainTextEdit
        from PySide6.QtGui import QTextCursor, QTextDocument
        text = self.transcript_text()
        if not query or not text:
            return False
        dialog = getattr(self, "_search_dialog", None)
        if dialog is None:
            dialog = QDialog(self)
            dialog.resize(840, 540)
            layout = QVBoxLayout(dialog)
            view = QPlainTextEdit(dialog)
            keep_technical_ltr(view)
            view.setReadOnly(True)
            layout.addWidget(view)
            self._search_dialog = dialog
            self._search_view = view
            self._search_offset = None
        dialog.setWindowTitle(translate("status.snapshot_search", self._diagnostic_language()))
        view = self._search_view
        if view.toPlainText() != text:
            view.setPlainText(text)
            self._search_offset = None
        if restart:
            self._search_offset = None
        length = len(query)
        pos = self._search_offset
        if backward:
            before = len(text) if pos is None else pos
            found = text.lower().rfind(query.lower(), 0, before)
            if found < 0:
                found = text.lower().rfind(query.lower())
        else:
            after = 0 if pos is None else pos + length
            found = text.lower().find(query.lower(), after)
            if found < 0:
                found = text.lower().find(query.lower())
        if found < 0:
            return False
        self._search_offset = found
        cursor = view.textCursor()
        cursor.setPosition(found)
        cursor.setPosition(found + length, QTextCursor.MoveMode.KeepAnchor)
        view.setTextCursor(cursor)
        view.ensureCursorVisible()
        dialog.show()
        dialog.raise_()
        return True

    def transcript_text(self) -> str:
        return self._model.transcript_text() if self._model is not None else ""

    def copy_all_output(self) -> None:
        text = self.transcript_text()
        if text:
            QApplication.clipboard().setText(text)

    def copy_selection(self) -> None:
        text = self.selected_text()
        if text:
            QApplication.clipboard().setText(text)

    def paste_clipboard(self, selection: bool = False) -> None:
        if self._model is None:
            return
        clipboard = QApplication.clipboard()
        mode = clipboard.Mode.Selection if selection and clipboard.supportsSelection() \
            else clipboard.Mode.Clipboard
        text = clipboard.text(mode)
        if not text:
            return
        data = keyenc.encode_paste(text, bracketed=self._model.bracketed_paste())
        self.dataReady.emit(bytes(data))

    # --- Zeichnen ---------------------------------------------------------
    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        try:
            self._paint_terminal(painter, event)
        finally:
            # Ein Painter muss auch nach Python-Fehlern beendet werden,
            # sonst kann Qt beim Aufraeumen nativ abstuerzen.
            painter.end()

    def _paint_terminal(self, painter: QPainter, event) -> None:
        painter.fillRect(event.rect(), self.default_bg)
        if self._model is None:
            painter.setPen(self.default_fg)
            painter.setFont(self._font)
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter,
                             translate("diag.pyte_fallback", self._diagnostic_language()))
            return

        cw, ch = self._cell_w, self._cell_h
        rows, cols = self._model.rows, self._model.cols
        first = max(0, int(event.rect().top() // ch))
        last = min(rows - 1, int(event.rect().bottom() // ch))

        cursor = self._model.cursor
        show_cursor = (
            self.hasFocus()
            and not cursor.get("hidden", False)
            and (not self.cursor_blink or self._cursor_visible_phase)
        )
        cur_x, cur_y = cursor.get("x", 0), cursor.get("y", 0)
        last_font = None
        last_pen = None
        # Die Zuordnung der logischen Markierungszeilen ist unabhaengig
        # von der Zelle. Einmal pro Frame ermitteln statt pro Zeichen.
        selection = self._normalized_selection()
        partial = getattr(self, "_rtl_partial", None)

        for y in range(first, last + 1):
            cells = self._model.row_cells(y)
            y_px = y * ch
            # Glyphs must never paint into another terminal row. This is
            # especially relevant for italic fonts and extended graphemes.
            painter.save()
            painter.setClipRect(QRectF(0, y_px, cols * cw, ch),
                                Qt.ClipOperation.IntersectClip)
            try:
                self._paint_cells_in_row(painter, cells, y, cols, cw, ch,
                                         y_px, show_cursor, cur_x, cur_y,
                                         last_font, last_pen, selection,
                                         partial if partial and self._selection_row_id(y) == partial[0] else None)
            finally:
                painter.restore()

    def _paint_cells_in_row(self, painter, cells, y, cols, cw, ch, y_px,
                            show_cursor, cur_x, cur_y, last_font, last_pen,
                            selection=None, partial=None):
        """Paint one terminal row, clipping oversized glyphs to their cell."""
        selected_bounds = selection
        spans = paint_spans(cells)
        runs = {}
        visual_caret = (self._rtl_cursor_x(cells, spans, y, cur_x)
                        if show_cursor and y == cur_y else None)
        for x in range(cols):
            cell = cells[x]
            selected = self._cell_inside_selection(x, y, selected_bounds)
            is_cursor_cell = visual_caret is None and show_cursor and x == cur_x and y == cur_y
            # Leerzellen mit Standardhintergrund wurden bereits durch den
            # zeilenweisen fillRect geloescht. Kein QColor/QFont/Painter-Aufruf.
            # Sonderhintergruende, inverse Farben und Auswahl bleiben erhalten.
            if (cell["char"] in ("", " ") and x not in spans and not selected
                    and not is_cursor_cell and not cell["reverse"]
                    and cell["bg"] == "default"):
                continue
            fg = self._resolve_color(cell["fg"], self.default_fg)
            bg = self._resolve_color(cell["bg"], self.default_bg)
            if cell["reverse"]:
                fg, bg = bg, fg
            if selected:
                bg = self.selection_bg
            if is_cursor_cell:
                fg, bg = bg, fg  # Blockcursor: Zelle invertieren

            x_px = x * cw
            rect = QRect(int(x_px), int(y_px), int(cw) + 1, int(ch) + 1)
            if bg != self.default_bg or is_cursor_cell:
                painter.fillRect(rect, bg)

            span = spans.get(x)
            run = None
            if span is not None:
                if span[0] not in runs:
                    candidate = self._rtl_run(cells, span)
                    runs[span[0]] = candidate if candidate is not None and candidate.ranges else None
                run = runs[span[0]]
            if run is not None and partial is not None and span == partial[1] and not is_cursor_cell:
                bounds = run.selection_rect(partial[2], partial[3])
                if bounds is not None:
                    left = max(x_px, span[0] * cw + bounds[0])
                    right = min(x_px + cw, span[0] * cw + bounds[1])
                    if right > left:
                        painter.fillRect(QRectF(left, y_px, right - left, ch), self.selection_bg)
            char = span[2] if span else cell["char"]
            if char and char != " ":
                glyph_font = self._font_for_cell(cell)
                if glyph_font is not last_font:
                    painter.setFont(glyph_font)
                    last_font = glyph_font
                if fg != last_pen:
                    painter.setPen(fg)
                    last_pen = fg
                # pyte normally stores one character per cell, but combining
                # sequences or a wider glyph can reach the next cell. Do not
                # allow a stale fragment to be painted over another column.
                # Keep the common ASCII path fast (htop can redraw thousands
                # of cells per frame). Non-ASCII, combined and italic glyphs
                # may extend beyond a cell and need an explicit boundary.
                needs_clip = (span is not None or len(char) != 1 or ord(char) > 127 or
                              cell["italics"])
                if needs_clip:
                    painter.save()
                    painter.setClipRect(QRectF(x_px, y_px, cw, ch),
                                        Qt.ClipOperation.IntersectClip)
                if span:
                    # Draw the same shaped run in each occupied cell, clipped
                    # to that cell so backgrounds, selection and cursor remain
                    # independent. Fit fallback fonts to the available span.
                    start, width, _ = span
                    if run is not None:
                        scale = run.scale
                    else:
                        advance = QFontMetricsF(glyph_font).horizontalAdvance(char)
                        available = width * cw
                        scale = min(1.0, available / advance) if advance > 0 else 1.0
                    painter.translate(start * cw, y_px + self._ascent)
                    painter.scale(scale, 1.0)
                    if run is not None:
                        run.draw(painter)
                    else:
                        painter.drawText(0, 0, char)
                else:
                    painter.drawText(int(x_px), int(y_px + self._ascent), char)
                if needs_clip:
                    painter.restore()
        if visual_caret is not None:
            # Keep the insertion boundary visible without inverting an
            # unrelated logical cell or a different shaped glyph.
            width = min(2.0, cw / 3)
            painter.fillRect(QRectF(visual_caret - width / 2, y_px, width, ch),
                             self.default_fg)

__all__ = ["TerminalGridView"]
