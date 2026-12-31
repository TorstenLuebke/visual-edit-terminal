"""ShellDeck Terminal-Widget.

Dieses Modul kapselt den eigentlichen Terminalbereich von ShellDeck als
wiederverwendbare PySide6-Komponente. Es enthaelt bewusst keine App-Logik
(Menues, Tabs-Verwaltung, Einstellungen, Fenster) - die liegt weiterhin in
main.py.

Einbettung in andere Anwendungen (z.B. Visual Edit):

    from shelldeck_terminal_widget import ShellDeckTerminalWidget

    terminal = ShellDeckTerminalWidget(parent=self)
    layout.addWidget(terminal)

Ohne uebergebenen Host laeuft das Widget mit DefaultTerminalHost
(neutrale Farben/Schrift, plattformabhaengige Standard-Shell). Die
ShellDeck-App uebergibt weiterhin ihr TerminalWindow als Host, wodurch
alle App-Funktionen (Profile, Workspaces, Themes, Statusleiste)
unveraendert funktionieren.
"""

import sys
import re
import os
import json
import time
import shutil
import subprocess
import shlex
import socket
import getpass
import threading
import codecs
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from shelldeck_i18n import translate
from shelldeck_rtl import WindowDirectionScope, apply_ui_direction, keep_technical_ltr, RightAlignedMenu
from shelldeck_resize_audit_288 import ResizeAudit
from shelldeck_pty_input_queue_289 import PtyInputQueue
from shelldeck_ollama import build_generate_payload, extract_generate_response, ollama_api_error_message, normalize_system_prompt
from shelldeck_markdown import extract_code_blocks, ollama_answer_to_html

# Echte VT/ANSI-Terminaldarstellung ist optional. Fehlt pyte (oder das
# Renderer-Modul), bleibt ShellDeck vollständig funktionsfähig und nutzt die
# bisherige Textdarstellung; _REAL_TERMINAL_AVAILABLE steuert die Verfügbarkeit.
try:
    import shelldeck_vt_screen as _vt_screen
    from shelldeck_terminal_grid import TerminalGridView
    _REAL_TERMINAL_AVAILABLE = _vt_screen.is_available()
except Exception:
    TerminalGridView = None
    _REAL_TERMINAL_AVAILABLE = False
from PySide6.QtWidgets import (
    QApplication, QTextEdit, QPlainTextEdit, QVBoxLayout, QHBoxLayout, QWidget,
    QPushButton, QDialog, QLabel, QInputDialog, QDialogButtonBox,
    QMenu, QLineEdit, QListWidget, QListWidgetItem, QTableWidget,
    QTableWidgetItem, QHeaderView, QAbstractItemView, QMessageBox, QToolTip
)
from PySide6.QtCore import Qt, QProcess, QProcessEnvironment, QEvent, QThread, Signal, QTimer
from shelldeck_session_state import evaluate_session_state
from shelldeck_output_buffer import TerminalOutputBuffer
from shelldeck_qprocess_bash_policy import command_allows_completion_marker
from shelldeck_qprocess_bash_batch import batch_requested, batch_for_session, wrap_batch_command
from shelldeck_qprocess_bash_protocol import (
    BashCompletionDecoder, new_completion_token, wrap_bash_command,
)
from shelldeck_scrollback import normalize_scrollback_blocks
from shelldeck_terminal_zoom import wheel_steps, zoom_size, zoom_preferences, saved_zoom_size
from shelldeck_program_assist import GUIDES, foreground_guide
from shelldeck_auto_vt import direct_vt_program
from PySide6.QtGui import (
    QTextCursor, QTextDocument, QFont, QTextCharFormat, QColor,
    QSyntaxHighlighter, QAction, QTextOption
)


def find_shelldeck_shell_executable():
    """Find the bundled or already-built ShellDeck Rust CLI without Cargo."""
    executable = "shelldeck-shell.exe" if sys.platform == "win32" else "shelldeck-shell"
    module_path = Path(__file__).resolve()
    project_root = module_path.parents[1]
    roots = []

    def add_root(value):
        if not value:
            return
        try:
            path = Path(value).expanduser().resolve()
            root = path if path.is_dir() else path.parent
        except (OSError, RuntimeError, TypeError, ValueError):
            return
        if root not in roots:
            roots.append(root)

    # A packaged ShellDeck carries the Rust CLI as a sidecar in one of these
    # app-relative folders. sys.argv[0]/sys.executable are needed for Nuitka
    # standalone builds, where __file__ can point into a compiled module tree.
    add_root(project_root)
    add_root(sys.argv[0] if sys.argv else "")
    add_root(sys.executable)
    bundled_root = getattr(sys, "_MEIPASS", None)
    add_root(bundled_root)

    # Source checkouts can be launched through a wrapper or a copied module.
    # Walk only the module's parent chain and accept a root when it clearly
    # contains this project's Rust crate; do not scan arbitrary directories.
    for ancestor in module_path.parents:
        if (ancestor / "rust" / "shelldeck-shell" / "Cargo.toml").is_file():
            project_root = ancestor
            add_root(project_root)
            break

    custom_target = os.environ.get("CARGO_TARGET_DIR", "").strip()
    target_dirs = []
    if custom_target:
        target = Path(custom_target)
        if not target.is_absolute():
            target = project_root / target
        target_dirs.append(target)

    candidates = []
    for root in roots:
        candidates.extend((
            root / "bin" / executable,
            root / "resources" / "bin" / executable,
            root / executable,
        ))
    target_dirs.append(project_root / "rust" / "shelldeck-shell" / "target")
    for target in target_dirs:
        candidates.extend((target / "release" / executable, target / "debug" / executable))
    # Also support a Rust CLI installed separately in the user's PATH.
    path_candidate = shutil.which(executable)
    if path_candidate:
        candidates.append(Path(path_candidate))

    for candidate in candidates:
        try:
            if candidate.is_file() and (sys.platform == "win32" or os.access(candidate, os.X_OK)):
                return str(candidate.resolve())
        except (OSError, RuntimeError, TypeError, ValueError):
            continue
    return ""

# Terminal-Ausgaben dürfen den Qt-UI-Thread nicht mit einem einzigen
# riesigen QTextEdit-Insert blockieren. Der zeitbudgetierte Drain laesst
# zwischen Durchlaeufen kurz Zeit fuer Eingaben und andere Tabs.
TERMINAL_OUTPUT_DRAIN_INTERVAL_MS = 2
# Kleines Zeitbudget, damit Qt zwischen den Drain-Durchlaeufen auch
# Eingaben und andere Tabs bedienen kann. Eine einzelne Qt-Einfuegung kann
# laenger dauern als der Budgetwert; daher sind die Slices ebenfalls klein.
TERMINAL_OUTPUT_DRAIN_TIME_BUDGET_MS = 5
# Pro Edit-Block maximal 8 Ki-Zeichen: Qt kann QTextDocument-Mutationen
# nicht unterbrechen. Mit 64 Ki-Zeichen waren einzelne Aufrufe merkbar lang.
TERMINAL_OUTPUT_DRAIN_SLICE_CHARS = 8192
TERMINAL_OUTPUT_LARGE_CHUNK_CHARS = 60000
TERMINAL_OUTPUT_MAX_BLOCKS = 25000
TERMINAL_OUTPUT_HARD_WRAP_COLUMN = 12000
# PTY/ConPTY: bei 1 Mi Zeichen wartender klassischer Ausgabe bremsen;
# erst nach Abbau auf 256 Ki wieder freigeben (Hysterese).
# QProcess ist davon noch nicht betroffen: dort liegt die Lesepufferung in Qt.
TERMINAL_PTY_BACKPRESSURE_HIGH_CHARS = 1_048_576
TERMINAL_PTY_BACKPRESSURE_LOW_CHARS = 262_144
# QProcess: begrenzte Leseschritte verhindern einen langen readyRead-Slot.
# Der Qt-interne Pipe-Puffer selbst ist damit NICHT hart begrenzt.
TERMINAL_QPROCESS_READ_SLICE_BYTES = 32_768
TERMINAL_QPROCESS_BACKPRESSURE_HIGH_CHARS = 1_048_576
TERMINAL_QPROCESS_BACKPRESSURE_LOW_CHARS = 262_144
# Regex-Erkennung von Shell-Prompts, Passwort-/Rückfragen betrachtet maximal
# 2.500 Zeichen. Der Sicherheitszuschlag deckt über Chunkgrenzen laufende
# Prompts ab, ohne bei jeder Ausgabe das gesamte Scrollback zu kopieren.
TERMINAL_STATE_TAIL_CHARS = 6000
TERMINAL_HIGHLIGHT_MAX_DOCUMENT_CHARS = 450000
TERMINAL_HIGHLIGHT_MAX_BLOCKS = 3500
TERMINAL_HIGHLIGHT_MAX_LINE_CHARS = 3000
OLLAMA_HTML_INLINE_RENDER_LIMIT = 180000


def command_targets_shelldeck(command):
    """Erkennt Befehle, die ShellDeck selbst (neu) starten würden.

    Solche Befehle dürfen niemals automatisch ausgeführt werden — weder beim
    App-Start noch beim Tab-/Workspace-Restore noch über Standard- oder
    Profil-Startbefehle. Sonst entsteht eine Endlosschleife aus sich selbst
    startenden Fenstern (z.B. wenn ShellDeck aus einem ShellDeck-Terminal mit
    "python src/main.py" gestartet wurde). Manuelle Eingaben des Benutzers
    bleiben davon unberührt.

    Wichtig: Geprüft wird, ob ein Token wirklich ein *Startziel* ist. Früher
    genügte das blosse Vorkommen der Zeichenkette "shelldeck" irgendwo im
    Befehl. Dadurch galten harmlose Befehle wie
    ``tar -czf ShellDeck_backup.tar.gz src`` oder
    ``Compress-Archive -Path C:\\Projekte\\ShellDeck -DestinationPath x.zip``
    als Selbststart und wurden beim Restore/Startbefehl kommentarlos
    übersprungen.
    """
    text = str(command or "").strip()
    if not text:
        return False
    try:
        app_path = Path(sys.argv[0]).resolve()
    except (OSError, RuntimeError):
        app_path = None
    normalized = text.replace("\\", "/")
    try:
        tokens = shlex.split(normalized, posix=(sys.platform != "win32"))
    except ValueError:
        tokens = normalized.split()
    cleaned_tokens = [str(token).strip("\"'") for token in tokens]
    relative_self = {"main.py", "./main.py", "src/main.py", "./src/main.py"}

    def token_is_shelldeck_launcher(value, position):
        name = Path(value).name.lower()
        stem = name.rsplit(".", 1)[0]
        if stem != "shelldeck":
            return False
        if name.endswith((".py", ".pyw", ".exe", ".bat", ".cmd", ".sh")):
            return True
        # Ein endungsloses "shelldeck" zaehlt nur in Programmposition. Sonst
        # waeren Ordner- und Archivnamen wie "C:/Projekte/ShellDeck" oder
        # "ShellDeck.zip" faelschlich ein Selbststart.
        return position == 0

    for index, cleaned in enumerate(cleaned_tokens):
        if not cleaned:
            continue
        lowered = cleaned.lower()
        # "python -m shelldeck" / "python -m shelldeck.main"
        if lowered.split(".", 1)[0] == "shelldeck" and index > 0 and cleaned_tokens[index - 1].lower() == "-m":
            return True
        if token_is_shelldeck_launcher(cleaned, index):
            return True
        if not lowered.endswith("main.py"):
            continue
        if lowered in relative_self:
            return True
        if app_path is not None:
            try:
                if Path(cleaned).resolve() == app_path:
                    return True
            except (OSError, RuntimeError):
                continue
    return False


def split_shell_command_parts(text, extra_separators=()):
    """Zerlegt eine Befehlszeile an Trennern ausserhalb von Anführungszeichen.

    ``str.split(";")`` zerschneidet sonst Pfade und Argumente, in denen ein
    Semikolon in Quotes steht (unter Windows z.B.
    ``7z a out.7z "C:/Daten/Alt; Neu"`` oder ``-mmt=on;x=9``-artige Angaben in
    Anführungszeichen). Die Teilbefehle laufen dann als zwei kaputte Zeilen.

    ``extra_separators`` erlaubt zusaetzliche mehrzeichige Trenner wie ``&&``
    und ``||``. Die werden nur fuer die Kontextauswertung (Arbeitsordner, venv)
    benutzt, nicht fuer das Absenden an die Shell.
    """
    value = str(text or "")
    separators = tuple(sorted({str(item) for item in extra_separators if item}, key=len, reverse=True))
    parts = []
    current = []
    quote = ""
    index = 0
    length = len(value)
    while index < length:
        char = value[index]
        if quote:
            current.append(char)
            if char == quote:
                quote = ""
            elif char == "\\" and quote == '"' and index + 1 < length:
                current.append(value[index + 1])
                index += 1
            index += 1
            continue
        if char in "\"'":
            quote = char
            current.append(char)
            index += 1
            continue
        matched = ""
        for separator in separators:
            if value.startswith(separator, index):
                matched = separator
                break
        if matched:
            parts.append("".join(current))
            current = []
            index += len(matched)
            continue
        if char == ";":
            parts.append("".join(current))
            current = []
            index += 1
            continue
        current.append(char)
        index += 1
    parts.append("".join(current))
    return parts


def split_on_unquoted_semicolons(text):
    """Zerlegt nur an Semikolons ausserhalb von Anführungszeichen."""
    return split_shell_command_parts(text)



class _NullStatusBar:
    """Platzhalter fuer QMainWindow.statusBar() im Standalone-Betrieb."""

    def showMessage(self, *args, **kwargs):
        return None


class DefaultTerminalHost:
    """Standalone-Host fuer ShellDeckTerminalWidget ohne ShellDeck-Hauptfenster.

    In der ShellDeck-App stellt TerminalWindow diese Schnittstelle bereit
    (Farben, Schrift, Shell-Auswahl, Statusmeldungen, App-Aktionen). Dieser
    Host liefert neutrale Standardwerte, damit das Terminal-Widget in anderen
    Anwendungen (z.B. Visual Edit) ohne ShellDeck-Fenster funktioniert.
    Eine einbettende Anwendung kann alternativ ein eigenes Host-Objekt mit
    denselben Methoden uebergeben, um Darstellung und Verhalten anzupassen.
    """

    def __init__(self):
        self.terminal_font = QFont("Courier New", 10)
        self.history = []
        self.max_history_size = 1000
        self.default_command = ""
        self.terminal_engine = "auto"
        # False = die Engine ist nur eine Vorgabe und darf plattformabhaengig
        # automatisch auf PTY angehoben werden. Einbettende Anwendungen (z.B.
        # Visual Edit) koennen True setzen, um ihre Wahl verbindlich zu machen.
        self.terminal_engine_is_user_choice = False
        self.theme_key = "dark"
        self.shell_type = self.default_shell_type()
        self._status_bar = _NullStatusBar()

    # ---- Status und App-Aktionen: im Standalone-Betrieb bewusst neutral ----

    def show_status(self, *args, **kwargs):
        return None

    def statusBar(self):
        return self._status_bar

    def save_settings(self, *args, **kwargs):
        return None

    def save_history(self, *args, **kwargs):
        return None

    def update_tab_title(self, *args, **kwargs):
        return None

    def update_current_tab_directory(self, *args, **kwargs):
        return None

    def new_tab(self, *args, **kwargs):
        return None

    def close_current_tab(self, *args, **kwargs):
        return None

    def duplicate_current_tab(self, *args, **kwargs):
        return None

    def rename_current_tab(self, *args, **kwargs):
        return None

    def show_command_palette(self, *args, **kwargs):
        return None

    def attach_file_to_current_prompt(self, *args, **kwargs):
        return None

    def stop_current_ollama_response(self, *args, **kwargs):
        return None

    def save_current_ollama_chat_markdown(self, *args, **kwargs):
        return None

    def save_current_output(self, *args, **kwargs):
        return None

    def active_pre_command_text(self):
        return ""

    def remember_pre_command_text(self, *args, **kwargs):
        return None

    # ---- Shell-Auswahl (Spiegel der TerminalWindow-Logik) ----

    def default_shell_type(self):
        if sys.platform != "win32":
            if shutil.which("bash"):
                return "bash"
            return "sh"
        if shutil.which("pwsh.exe"):
            return "pwsh"
        if shutil.which("powershell.exe"):
            return "powershell"
        return "cmd"

    def normalize_shell_type(self, shell_type=None):
        text = str(shell_type or "").strip().lower()
        known_shells = {"cmd", "powershell", "pwsh", "git_bash", "wsl", "bash", "zsh", "fish", "sh", "shelldeck"}
        if text not in known_shells:
            return self.default_shell_type()
        if sys.platform != "win32":
            if text in {"cmd", "powershell", "pwsh", "git_bash", "wsl"}:
                return self.default_shell_type()
            if text == "sh" and shutil.which("bash"):
                return "bash"
        return text

    def normalize_restore_command_for_shell(self, command, shell_type=None):
        text = str(command or "").strip()
        if not text or sys.platform == "win32":
            return text
        shell = str(shell_type or self.shell_type or "").strip().lower()
        if shell in {"fish"}:
            return text
        return re.sub(r"^\s*source\s+", ". ", text, count=1)

    def find_git_bash(self):
        candidates = [
            shutil.which("bash.exe"),
            r"C:\Program Files\Git\bin\bash.exe",
            r"C:\Program Files\Git\usr\bin\bash.exe",
            r"C:\Program Files (x86)\Git\bin\bash.exe",
            r"C:\Program Files (x86)\Git\usr\bin\bash.exe",
        ]
        for candidate in candidates:
            if candidate and Path(candidate).exists():
                return candidate
        return None

    def system_shell(self, shell_type=None) -> str:
        shell_type = self.normalize_shell_type(shell_type or self.shell_type)
        if shell_type == "shelldeck":
            return find_shelldeck_shell_executable()
        if sys.platform != "win32":
            if shell_type in ("bash", "zsh", "fish", "sh"):
                return shutil.which(shell_type) or shell_type
            return shutil.which("bash") or os.environ.get("SHELL") or shutil.which("sh") or "sh"
        shell_map = {
            "cmd": "cmd.exe",
            "powershell": "powershell.exe",
            "pwsh": "pwsh.exe",
            "wsl": "wsl.exe",
        }
        if shell_type == "git_bash":
            return self.find_git_bash() or "bash.exe"
        executable = shell_map.get(shell_type, "cmd.exe")
        if shutil.which(executable) is not None:
            return executable
        for fallback in ("pwsh.exe", "powershell.exe", "cmd.exe"):
            if shutil.which(fallback) is not None:
                return fallback
        return "cmd.exe"

    def shell_start_args(self, shell_type=None):
        lower = str(shell_type or self.shell_type or "").lower()
        if sys.platform == "win32":
            if lower in {"powershell", "pwsh"}:
                return ["-NoLogo"]
        if lower == "bash":
            return ["--noprofile", "--norc", "-i"]
        return []

    def shell_backend_label(self, shell_type=None):
        labels = {
            "cmd": "CMD",
            "powershell": "PowerShell",
            "pwsh": "PowerShell 7",
            "git_bash": "Git Bash",
            "wsl": "WSL",
            "bash": "Bash",
            "zsh": "Zsh",
            "fish": "Fish",
            "sh": "sh",
            "shelldeck": "ShellDeck Shell",
        }
        key = str(shell_type or "").strip().lower()
        return labels.get(key, key or "Shell")

    # ---- Terminal-Engine ----

    def normalize_terminal_engine(self, engine):
        value = str(engine or "auto").lower().strip()
        return value if value in {"auto", "qprocess", "pty"} else "auto"

    def terminal_engine_label(self, engine=None):
        value = str(engine or getattr(self, "terminal_engine", "auto") or "auto").lower().strip()
        if value == "auto":
            return translate("toolbar.engine_auto", getattr(self, "ui_language", "de"))
        if value == "pty":
            return "ConPTY" if sys.platform == "win32" else "POSIX-PTY"
        return translate("toolbar.engine_qprocess", getattr(self, "ui_language", "de"))

    def terminal_engine_label_for_process(self, process=None):
        engine = str(getattr(process, "_shelldeck_engine", "") or "").lower().strip()
        return self.terminal_engine_label(engine or "qprocess")

    def should_use_pty_backend(self, shell_type=None, engine=None):
        selected = self.normalize_terminal_engine(engine or getattr(self, "terminal_engine", "auto"))
        if selected == "qprocess":
            return False
        return not PtyTerminalProcess.availability_message()

    # ---- Ausgabe-Bereinigung ----

    def clean_terminal_control_sequences(self, text):
        value = str(text or "")
        value = re.sub(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)", "", value)
        value = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", value)
        value = re.sub(r"\x1b[@-Z\\-_]", "", value)
        value = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]", "", value)
        return value.replace("\r\n", "\n").replace("\r", "\n")

    def clean_output_text(self, text):
        return self.clean_terminal_control_sequences(text)

    # ---- Theme und Farben ----

    def default_theme_config(self):
        return {
            "light": {
                "accent": "#339CFF",
                "background": "#FFFFFF",
                "foreground": "#1A1C1F",
                "input_background": "#F3F3F3",
                "terminal_colors": {
                    "stdout": "#1A1C1F",
                    "stderr": "#B42318",
                    "input_text": "#1A1C1F",
                    "command": "#2563EB",
                    "path": "#15803D",
                    "number": "#7C3AED",
                    "error_word": "#B42318",
                    "selection": "#BBD7FF",
                },
                "background_opacity": 100,
                "contrast": 45,
                "transparent_sidebar": True,
            },
            "dark": {
                "accent": "#339CFF",
                "background": "#181818",
                "foreground": "#FFFFFF",
                "input_background": "#202020",
                "terminal_colors": {
                    "stdout": "#FFFFFF",
                    "stderr": "#FCA5A5",
                    "input_text": "#FFFFFF",
                    "command": "#7DD3FC",
                    "path": "#86EFAC",
                    "number": "#C084FC",
                    "error_word": "#FCA5A5",
                    "selection": "#2D5F93",
                },
                "background_opacity": 100,
                "contrast": 60,
                "transparent_sidebar": True,
            },
        }

    def current_theme_key(self):
        return "light" if str(getattr(self, "theme_key", "dark")).lower() == "light" else "dark"

    def active_theme(self):
        return self.default_theme_config()[self.current_theme_key()]

    def terminal_colors(self):
        return dict(self.active_theme().get("terminal_colors", {}))

    def terminal_color(self, key, fallback):
        return self.normalize_hex_color(self.terminal_colors().get(key), fallback)

    def normalize_hex_color(self, value, fallback):
        text = str(value or "").strip()
        if re.fullmatch(r"#[0-9a-fA-F]{6}", text):
            return text.upper()
        if re.fullmatch(r"[0-9a-fA-F]{6}", text):
            return f"#{text.upper()}"
        return fallback

    def readable_border_color(self, background):
        color = QColor(background)
        if not color.isValid():
            return "#3A3A3A"
        brightness = color.red() * 0.299 + color.green() * 0.587 + color.blue() * 0.114
        return "#D0D0D0" if brightness >= 128 else "#3A3A3A"

    def rgba_color(self, hex_color, opacity_percent):
        color = QColor(hex_color)
        if not color.isValid():
            color = QColor("#181818")
        try:
            opacity = max(0, min(100, int(opacity_percent)))
        except (TypeError, ValueError):
            opacity = 100
        return f"rgba({color.red()}, {color.green()}, {color.blue()}, {opacity / 100.0:.2f})"


class TerminalHighlighter(QSyntaxHighlighter):
    def __init__(self, parent=None, colors=None):
        super().__init__(parent)
        self.colors = dict(colors or {})
        self.rebuild_rules()

    def color_value(self, key, fallback):
        value = str(self.colors.get(key, fallback) or fallback).strip()
        return value.upper() if re.fullmatch(r"#[0-9a-fA-F]{6}", value) else fallback

    def rebuild_rules(self):
        self.highlighting_rules = []

        error_format = QTextCharFormat()
        error_format.setForeground(QColor(self.color_value("error_word", "#FCA5A5")))
        self.highlighting_rules.append((re.compile(r"error", re.IGNORECASE), error_format))

        command_format = QTextCharFormat()
        command_format.setForeground(QColor(self.color_value("command", "#7DD3FC")))
        self.highlighting_rules.append((re.compile(r"\b(cd|ls|pwd|mkdir|rm|cp|mv|grep|find|cat|echo|exit|git|python|pip|ollama)\b"), command_format))

        path_format = QTextCharFormat()
        path_format.setForeground(QColor(self.color_value("path", "#86EFAC")))
        self.highlighting_rules.append((re.compile(r"[\w\-\_/\.]+[/\\]"), path_format))

        number_format = QTextCharFormat()
        number_format.setForeground(QColor(self.color_value("number", "#C084FC")))
        self.highlighting_rules.append((re.compile(r"\b\d+\b"), number_format))

    def set_terminal_colors(self, colors, rehighlight=True):
        self.colors = dict(colors or {})
        self.rebuild_rules()
        if rehighlight:
            self.rehighlight()

    def highlightBlock(self, text):
        if len(text) > TERMINAL_HIGHLIGHT_MAX_LINE_CHARS:
            return
        for pattern, fmt in self.highlighting_rules:
            for match in pattern.finditer(text):
                start = match.start()
                length = match.end() - start
                self.setFormat(start, length, fmt)


class OllamaApiWorker(QThread):
    response_ready = Signal(str, object)
    error_ready = Signal(str)

    def __init__(self, model, prompt, context=None, system_prompt="", parent=None):
        super().__init__(parent)
        self.model = str(model or "").strip()
        self.prompt = str(prompt or "")
        self.context = context if isinstance(context, list) else []
        self.system_prompt = normalize_system_prompt(system_prompt)
        self.ui_language = getattr(getattr(parent, "window", None), "ui_language", "de")

    def run(self):
        payload = build_generate_payload(
            self.model,
            self.prompt,
            context=self.context,
            system_prompt=self.system_prompt,
        )
        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(
            "http://127.0.0.1:11434/api/generate",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=180) as response:
                raw = response.read().decode("utf-8", errors="replace")
            if self.isInterruptionRequested():
                return
            answer, context = extract_generate_response(raw, self.ui_language)
            if not self.isInterruptionRequested():
                self.response_ready.emit(answer, context)

        except Exception as exc:
            self.error_ready.emit(ollama_api_error_message(exc, self.ui_language))


class PtyReaderThread(QThread):
    output_ready = Signal(bytes)
    finished_ready = Signal(int, object)
    error_ready = Signal(str)

    def __init__(self, pty_process, parent=None):
        super().__init__(parent)
        self.pty_process = pty_process
        # Nur ein noch nicht bestaetigtes Datenpaket darf auf dem Qt-Eventloop
        # warten. Zusaetzlich kann die Anzeige den PTY-Read anhalten, statt
        # bei einer Ausgabeflut unbeschraenkt Qt-Signale zu erzeugen.
        self._delivery_ack = threading.Event()
        self._delivery_ack.set()
        self._read_permission = threading.Event()
        self._read_permission.set()

    def set_read_paused(self, paused):
        if paused:
            self._read_permission.clear()
        else:
            self._read_permission.set()

    def acknowledge_output(self):
        self._delivery_ack.set()

    def run(self):
        exit_code = 0
        try:
            while not self.isInterruptionRequested():
                # Bei vollem GUI-Puffer bleibt das PTY ungelesen. Der
                # Kernel/ConPTY bremst dadurch den schreibenden Prozess, ohne
                # dass ShellDeck Terminal-Bytes verwerfen muss.
                permission = getattr(self, "_read_permission", None)
                if permission is not None:
                    while not permission.wait(0.05):
                        if self.isInterruptionRequested():
                            break
                    if self.isInterruptionRequested():
                        break
                proc = self.pty_process
                if proc is None:
                    break
                # Zuerst auch die bereits gepufferten Restbytes lesen. Ein
                # Prozess kann beendet sein, obwohl noch Daten im PTY liegen.
                # Ein vorzeitiges isalive()-break verlor die letzte Ausgabe.
                try:
                    chunk = proc.read(4096)
                except EOFError:
                    break
                except Exception as exc:
                    if not self.isInterruptionRequested():
                        try:
                            self.error_ready.emit(str(exc))
                        except RuntimeError:
                            pass
                    exit_code = 1
                    break

                # Manche Backends liefern bei einem Timeout None statt b"";
                # pruefen wir danach ebenfalls, ob das Kind beendet ist.
                if chunk is None:
                    chunk = b""
                data = chunk if isinstance(chunk, bytes) else str(chunk).encode("utf-8", errors="replace")
                if data:
                    ack = getattr(self, "_delivery_ack", None)
                    if ack is not None:
                        ack.clear()
                    try:
                        self.output_ready.emit(data)
                    except RuntimeError:
                        break
                    # Erst wenn der GUI-Slot das Signal verarbeitet hat,
                    # darf der Reader das naechste Paket senden. So koennen
                    # auch blockierte Eventloops keine Signalflut aufbauen.
                    if ack is not None:
                        while not ack.wait(0.05):
                            if self.isInterruptionRequested():
                                break
                        if self.isInterruptionRequested():
                            break
                else:
                    # Erst nach einem leeren Read die Kind-Liveness pruefen.
                    # So bleiben letzte Ausgabezeilen nach dem Exit erhalten.
                    try:
                        is_alive = bool(proc.isalive()) if hasattr(proc, "isalive") else False
                    except Exception:
                        is_alive = False
                    if not is_alive:
                        break
                    self.msleep(20)
        except BaseException as exc:
            # Beim Qt-Shutdown können Python-Signalobjekte bereits freigegeben sein,
            # während der Reader noch aus dem PTY zurückkehrt. Das darf nicht als
            # "Error calling Python override of QThread::run()" nach außen gelangen.
            if not self.isInterruptionRequested():
                exit_code = 1
                try:
                    self.error_ready.emit(str(exc))
                except Exception:
                    pass
        finally:
            # QThread-Ende != Prozess-Exitcode: POSIX waitpid() und pywinpty
            # liefern (wenn verfuegbar) den echten Rueckgabewert des Kindes.
            proc = self.pty_process
            if proc is not None:
                try:
                    if hasattr(proc, "isalive"):
                        proc.isalive()
                    actual_exit = getattr(proc, "exitstatus", None)
                    if actual_exit is not None and (exit_code == 0 or int(actual_exit) != 0):
                        # A zero child exit must not erase a transport error.
                        exit_code = int(actual_exit)
                except (OSError, ValueError, TypeError):
                    pass
            try:
                self.finished_ready.emit(exit_code, QProcess.ExitStatus.NormalExit)
            except Exception:
                pass
            self.pty_process = None


class PosixPtyChild:
    """Kleiner POSIX-PTY-Adapter für Linux/macOS.

    Er stellt die wenigen Methoden bereit, die PtyReaderThread und
    PtyTerminalProcess bereits vom Windows-pywinpty-Objekt erwarten. Dadurch
    kann ShellDeck unter Linux eine echte Terminal-Sitzung mit Job-Control,
    TTY-Erkennung und interaktiven Programmen nutzen.
    """

    def __init__(self, pid, fd):
        self.pid = int(pid)
        self.fd = int(fd)
        self.exitstatus = None
        self._closed = False
        # Reader und GUI koennen gleichzeitig waitpid(WNOHANG) aufrufen.
        # Ohne Lock koennte der zweite Aufruf ChildProcessError ausloesen
        # und den bereits ermittelten Exit-Code ueberschreiben.
        import threading
        self._waitpid_lock = threading.Lock()
        try:
            os.set_blocking(self.fd, False)
        except Exception:
            pass

    @staticmethod
    def _set_initial_tty_size(fd, initial_size):
        """Set TIOCSWINSZ before the child can initialise Readline/PS1.

        openpty() starts at 0x0 on Linux. Sending the first SIGWINCH after
        spawn is too late for Bash's first prompt. This is confined to the
        newly allocated PTY; it never changes the host terminal.
        """
        if initial_size is None:
            return
        rows, cols = initial_size
        import fcntl
        import struct
        import termios
        fcntl.ioctl(fd, termios.TIOCSWINSZ,
                    struct.pack("HHHH", int(rows), int(cols), 0, 0))

    @classmethod
    def _spawn_with_posix_spawn(cls, args, cwd, initial_size=None):
        """Startet ein PTY ohne fork() im bereits mehrthreadigen GUI-Prozess.

        POSIX_SPAWN_OPEN oeffnet das Slave-TTY *nach* setsid() im Kind.
        Dadurch wird es sein steuerndes Terminal (Job-Control bleibt aktiv).
        Alle anderen Deskriptoren bleiben im Elternprozess unveraendert.
        """
        master_fd, slave_fd = os.openpty()
        try:
            # The child must inherit a valid size *before* exec. Qt's later
            # resize notification cannot repair a prompt already drawn.
            cls._set_initial_tty_size(slave_fd, initial_size)
            slave_name = os.ttyname(slave_fd)
            file_actions = [
                (os.POSIX_SPAWN_OPEN, 0, slave_name, os.O_RDWR, 0o600),
                (os.POSIX_SPAWN_DUP2, 0, 1),
                (os.POSIX_SPAWN_DUP2, 0, 2),
            ]
            argv = list(args)
            if cwd:
                # Python bietet fuer posix_spawn keine portable chdir-Aktion.
                # Die Shell wechselt nur den Ordner; exec ersetzt sie durch das
                # eigentliche Programm. "$@" bewahrt alle Argumentgrenzen.
                argv = [
                    "/bin/sh", "-c",
                    'cd "$1" || exit 127; shift; exec "$@"',
                    "shelldeck-cwd", os.path.abspath(cwd), *argv,
                ]
            environment = os.environ.copy()
            environment.setdefault("TERM", "xterm-256color")
            pid = os.posix_spawnp(
                argv[0], argv, environment,
                file_actions=file_actions, setsid=True,
            )
            return cls(pid, master_fd)
        except BaseException:
            os.close(master_fd)
            raise
        finally:
            os.close(slave_fd)

    @classmethod
    def _spawn_with_fork(cls, args, cwd, initial_size=None):
        """Kompatibilitaetsweg, falls POSIX_SPAWN_SETSID nicht verfuegbar ist."""
        import pty

        pid, fd = pty.fork()
        if pid == 0:
            try:
                cls._set_initial_tty_size(0, initial_size)
                if cwd:
                    os.chdir(cwd)
                os.environ.setdefault("TERM", "xterm-256color")
                os.execvp(args[0], args)
            except BaseException:
                os._exit(127)
        return cls(pid, fd)

    @classmethod
    def spawn(cls, command_line, cwd=None, initial_size=None):
        import errno

        args = shlex.split(str(command_line or ""), posix=True)
        if not args:
            raise ValueError("Kein PTY-Startbefehl angegeben.")
        if initial_size is not None:
            try:
                rows, cols = initial_size
                rows, cols = int(rows), int(cols)
                if not 1 <= rows <= 65535 or not 1 <= cols <= 65535:
                    raise ValueError()
                initial_size = (rows, cols)
            except (TypeError, ValueError):
                raise ValueError("Ungueltige initiale PTY-Groesse") from None
        # Linux unterstuetzt POSIX_SPAWN_SETSID; dort entfällt das potentiell
        # deadlockgefaehrdete forkpty() aus dem mehrthreadigen Qt-Prozess.
        # Aeltere POSIX-Systeme duerfen beim bewaehrten PTY-Weg bleiben.
        if all(hasattr(os, name) for name in
               ("posix_spawnp", "openpty", "POSIX_SPAWN_OPEN", "POSIX_SPAWN_DUP2")):
            try:
                return cls._spawn_with_posix_spawn(args, cwd, initial_size)
            except (TypeError, NotImplementedError):
                pass
            except OSError as exc:
                if exc.errno not in (errno.ENOSYS, errno.EINVAL, errno.ENOTSUP):
                    raise
        # Preserve the legacy two-argument fallback call for existing callers
        # when no initial size was provided.
        if initial_size is None:
            return cls._spawn_with_fork(args, cwd)
        return cls._spawn_with_fork(args, cwd, initial_size)

    def isalive(self):
        # Nur eine Thread-Seite darf waitpid() ausfuehren. Insbesondere beim
        # Tab-Schliessen arbeiten Reader und GUI sonst am selben Kindprozess.
        with self._waitpid_lock:
            if self.exitstatus is not None:
                return False
            try:
                pid, status = os.waitpid(self.pid, os.WNOHANG)
            except ChildProcessError:
                self.exitstatus = 0
                return False
            except OSError:
                self.exitstatus = 1
                return False
            if pid == 0:
                return True
            if os.WIFEXITED(status):
                self.exitstatus = os.WEXITSTATUS(status)
            elif os.WIFSIGNALED(status):
                self.exitstatus = 128 + os.WTERMSIG(status)
            else:
                self.exitstatus = 0
            return False

    def read(self, size=4096):
        import errno
        import select

        if self._closed or self.fd < 0:
            raise EOFError()
        # isalive() hier NICHT abfragen: nach Exit des Kindes koennen noch
        # lesbare Daten im PTY-Master liegen. EOF kommt erst bei leerem PTY.
        ready, _, _ = select.select([self.fd], [], [], 0.05)
        if not ready:
            return b""
        try:
            data = os.read(self.fd, int(size))
            if not data:
                raise EOFError()
            return data
        except BlockingIOError:
            return b""
        except OSError as exc:
            # Linux PTY masters report EIO when the last slave closes.
            # Other I/O errors are real failures, not successful EOF.
            if exc.errno == errno.EIO:
                raise EOFError() from exc
            raise

    def write(self, text):
        if self._closed or self.fd < 0 or not self.isalive():
            raise OSError("PTY-Prozess läuft nicht.")
        # POSIX-PTY ist ein Bytekanal. Escape-Sequenzen und UTF-8-Fragmente
        # duerfen nicht durch str(bytes) oder einen Zeichensatz-Fallback gehen.
        raw = bytes(text) if isinstance(text, (bytes, bytearray, memoryview)) else str(text or "").encode("utf-8")
        return os.write(self.fd, raw)

    def terminate(self):
        import signal

        if not self.isalive():
            return
        try:
            os.killpg(os.getpgid(self.pid), signal.SIGTERM)
        except Exception:
            try:
                os.kill(self.pid, signal.SIGTERM)
            except Exception:
                pass

    def kill(self):
        import signal

        if not self.isalive():
            return
        try:
            os.killpg(os.getpgid(self.pid), signal.SIGKILL)
        except Exception:
            try:
                os.kill(self.pid, signal.SIGKILL)
            except Exception:
                pass

    def set_window_size(self, rows, cols):
        """Setzt die PTY-Fenstergroesse (Zeilen/Spalten) via TIOCSWINSZ.

        Interaktive Programme (vim, htop, less) fragen die Terminalgroesse ueber
        das TTY ab; ohne korrekte Groesse brechen sie falsch um. Eine Aenderung
        loest im Kind zusaetzlich SIGWINCH aus, sodass laufende Programme sich
        sofort neu ausrichten.
        """
        if self._closed or self.fd < 0:
            return False
        try:
            rows = max(1, int(rows))
            cols = max(1, int(cols))
        except (TypeError, ValueError):
            return False
        try:
            import fcntl
            import struct
            import termios

            packed = struct.pack("HHHH", rows, cols, 0, 0)
            fcntl.ioctl(self.fd, termios.TIOCSWINSZ, packed)
            return True
        except Exception:
            return False

    def wait_for_exit(self, timeout=1.0):
        """Wartet, bis der Kindprozess wirklich beendet und eingesammelt ist.

        Wichtig fuer einen sauberen Shutdown: Erst wenn das Kind (z.B. bash)
        vollstaendig beendet ist, darf der PTY-Master geschlossen werden. Sonst
        bricht bashs eigene tcsetattr-Wiederherstellung mit
        "Inappropriate ioctl for device" ab, weil das Slave-TTY schon
        ungueltig ist. isalive() sammelt den Prozess per waitpid(WNOHANG) ein.
        """
        import time

        deadline = time.monotonic() + max(0.0, float(timeout))
        while self.isalive():
            if time.monotonic() >= deadline:
                return False
            time.sleep(0.01)
        return True

    def close(self):
        if self._closed:
            return
        self._closed = True
        fd, self.fd = self.fd, -1
        if fd < 0:
            return
        try:
            os.close(fd)
        except Exception:
            pass



class PtyTerminalProcess(QThread):
    """Optionaler PTY/ConPTY-Adapter mit QProcess-ähnlicher Oberfläche.

    Der vorhandene QProcess-Pfad bleibt Standard. Dieser Adapter wird nur
    benutzt, wenn die experimentelle Terminal-Engine gewählt wurde. Unter
    Windows nutzt er pywinpty, unter Linux/macOS ein echtes POSIX-PTY.
    """

    readyReadStandardOutput = Signal()
    readyReadStandardError = Signal()
    finished = Signal(int, object)
    errorOccurred = Signal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._pty = None
        self._reader = None
        self._stdout_buffer = bytearray()
        self._stderr_buffer = bytearray()
        self._working_directory = ""
        self._error_string = ""
        self._running = False
        self._shelldeck_engine = "pty"
        self._initial_window_size = None
        # QThread as QObject lives in its creator (GUI) thread. The reader
        # thread never touches this FIFO or its timer.
        self._input_queue = PtyInputQueue()
        self._input_bracketed_paste_pending = False
        self._input_timer = QTimer(self)
        self._input_timer.setInterval(8)
        self._input_timer.timeout.connect(self._drain_posix_input)

    def set_initial_window_size(self, rows, cols):
        """Remember geometry for PTY creation; never resize a running shell here."""
        try:
            rows, cols = int(rows), int(cols)
            if not 1 <= rows <= 65535 or not 1 <= cols <= 65535:
                return False
        except (TypeError, ValueError):
            return False
        self._initial_window_size = (rows, cols)
        return True

    def _message_language(self):
        # Read the current host preference at emission time. Do not change
        # the language or process state of an embedding application.
        return getattr(getattr(self.parent(), "window", None), "ui_language", "de")

    @staticmethod
    def availability_message(language="de"):
        if sys.platform == "win32":
            try:
                import winpty  # noqa: F401
                return ""
            except Exception as exc:
                return translate("launch_ui.winpty_missing", language).format(error=exc)
        if os.name == "posix":
            if Path("/dev/ptmx").exists() or Path("/dev/pts").exists():
                return ""
            return translate("launch_ui.posix_missing", language)
        return translate("launch_ui.pty_unsupported", language)

    @classmethod
    def is_available(cls):
        return not cls.availability_message()

    def setWorkingDirectory(self, directory):
        text = str(directory or "").strip()
        if text and Path(text).exists():
            self._working_directory = text

    def workingDirectory(self):
        return self._working_directory

    def _command_line(self, program, args):
        values = [str(program or "").strip(), *[str(arg) for arg in (args or [])]]
        values = [value for value in values if value]
        if not values:
            return ""
        if sys.platform == "win32":
            return subprocess.list2cmdline(values)
        try:
            return shlex.join(values)
        except AttributeError:
            return " ".join(shlex.quote(value) for value in values)

    def start(self, program, args=None):
        self._clear_posix_input()
        message = self.availability_message(self._message_language())
        if message:
            self._error_string = message
            self._running = False
            QTimer.singleShot(0, lambda: self.errorOccurred.emit(QProcess.ProcessError.FailedToStart))
            return

        command_line = self._command_line(program, args or [])
        if not command_line:
            self._error_string = translate("launch_ui.pty_command_missing", self._message_language())
            self._running = False
            QTimer.singleShot(0, lambda: self.errorOccurred.emit(QProcess.ProcessError.FailedToStart))
            return

        try:
            cwd = self._working_directory or None
            if sys.platform == "win32":
                from winpty import PtyProcess
                try:
                    self._pty = PtyProcess.spawn(command_line, cwd=cwd)
                except TypeError:
                    old_cwd = os.getcwd()
                    try:
                        if cwd:
                            os.chdir(cwd)
                        self._pty = PtyProcess.spawn(command_line)
                    finally:
                        os.chdir(old_cwd)
            else:
                self._pty = PosixPtyChild.spawn(
                    command_line, cwd=cwd,
                    initial_size=self._initial_window_size,
                )
            self._running = True
            self._error_string = ""
            self._reader = PtyReaderThread(self._pty, self)
            self._reader.output_ready.connect(self._append_stdout)
            self._reader.error_ready.connect(self._handle_reader_error)
            self._reader.finished_ready.connect(self._handle_reader_finished)
            self._reader.start()
        except Exception as exc:
            self._error_string = str(exc)
            self._running = False
            QTimer.singleShot(0, lambda: self.errorOccurred.emit(QProcess.ProcessError.FailedToStart))

    def _append_stdout(self, data):
        # Ein alter Reader kann noch bereits gequeue-te Qt-Signale senden,
        # nachdem eine neue Shell gestartet wurde. Niemals die neue Sitzung
        # mit Daten des alten PTYs vermischen.
        sender = self.sender()
        reader = self._reader
        if sender is not None and sender is not reader:
            return
        try:
            self._stdout_buffer.extend(bytes(data or b""))
            # handle_stdout() wird im GUI-Thread synchron aufgerufen und
            # uebernimmt die Bytes in den Ausgabepuffer/das VT-Modell.
            self.readyReadStandardOutput.emit()
        finally:
            ack = getattr(reader, "acknowledge_output", None)
            if callable(ack):
                ack()

    def set_output_paused(self, paused):
        """Backpressure nur fuer die aktuelle PTY-Reader-Generation."""
        reader = self._reader
        setter = getattr(reader, "set_read_paused", None)
        if callable(setter):
            setter(bool(paused))

    def _handle_reader_error(self, message):
        sender = self.sender()
        if sender is not None and sender is not self._reader:
            return
        language = self._message_language()
        self._error_string = str(message or translate("launch_ui.pty_unknown", language))
        label = translate("launch_ui.pty_error", language)
        self._stderr_buffer.extend(("\n[" + label + "] " + self._error_string + "\n").encode("utf-8", errors="replace"))
        self.readyReadStandardError.emit()
        self.errorOccurred.emit(QProcess.ProcessError.UnknownError)

    def _handle_reader_finished(self, exit_code, exit_status):
        sender = self.sender()
        if sender is not None and sender is not self._reader:
            return
        # shutdown() kann den Reader bereits beenden und den Prozess
        # abmelden. Ein verspaetetes finished darf nicht doppelt eintreffen.
        if not self._running:
            return
        self._running = False
        self._clear_posix_input()
        self.finished.emit(int(exit_code), exit_status)

    def readAllStandardOutput(self):
        data = bytes(self._stdout_buffer)
        self._stdout_buffer.clear()
        return data

    def readAllStandardError(self):
        data = bytes(self._stderr_buffer)
        self._stderr_buffer.clear()
        return data

    def state(self):
        return QProcess.ProcessState.Running if self._running else QProcess.ProcessState.NotRunning

    def waitForStarted(self, msecs=30000):
        return self._running

    def _clear_posix_input(self):
        self._input_timer.stop()
        self._input_queue.clear()
        self._input_bracketed_paste_pending = False

    def _drain_posix_input(self):
        """One small write per event-loop turn; retry short writes/EAGAIN.

        The delay lets Bash/Readline drain its TTY input while Qt continues
        rendering output and responding to user actions. Never block the GUI
        waiting for a full PTY write or silently discard a partial write.
        """
        if not self._running or not isinstance(self._pty, PosixPtyChild):
            self._clear_posix_input()
            return False
        try:
            self._input_queue.drain_once(self._pty.write)
        except Exception as exc:
            self._error_string = translate("launch_ui.pty_input_failed", self._message_language()).format(error=exc)
            self._clear_posix_input()
            self.errorOccurred.emit(QProcess.ProcessError.WriteError)
            return False
        if self._input_queue.pending_bytes:
            if not self._input_timer.isActive():
                self._input_timer.start()
        else:
            self._input_timer.stop()
            self._input_bracketed_paste_pending = False
        return True

    def write(self, data):
        if not self._running or self._pty is None:
            self._error_string = translate("launch_ui.pty_inactive", self._message_language())
            return -1
        raw = bytes(data or b"")
        if isinstance(self._pty, PosixPtyChild):
            if not raw:
                return 0
            input_length = len(raw)
            # Ctrl+C must interrupt a pending paste immediately. If its
            # bracket-open marker was already sent, close that bracket first:
            # otherwise Readline may swallow Ctrl+C as pasted text.
            if raw == b"\x03" and self._input_queue.pending_bytes:
                close_bracket = (b"\x1b[201~" if
                                 self._input_bracketed_paste_pending else b"")
                self._clear_posix_input()
                raw = close_bracket + raw
            if not self._input_queue.enqueue(raw):
                self._error_string = translate("launch_ui.pty_buffer_full", self._message_language())
                self.errorOccurred.emit(QProcess.ProcessError.WriteError)
                return -1
            if raw.startswith(b"\x1b[200~") and raw.endswith(b"\x1b[201~"):
                self._input_bracketed_paste_pending = True
            # Normal keystrokes are sent immediately. Big pastes are staged in
            # 256-byte pieces, and remaining bytes are sent by the Qt timer.
            if not self._input_timer.isActive():
                if not self._drain_posix_input():
                    return -1
            return input_length
        # ConPTY handling is deliberately unchanged; its API takes text.
        for encoding in ("utf-8", "cp1252", "cp850", "latin-1"):
            try:
                text = raw.decode(encoding)
                break
            except UnicodeDecodeError:
                continue
        else:
            text = raw.decode("utf-8", errors="replace")
        text = text.replace("\r\n", "\n").replace("\n", "\r")
        try:
            self._pty.write(text)
            return len(raw)
        except Exception as exc:
            self._error_string = str(exc)
            self.errorOccurred.emit(QProcess.ProcessError.WriteError)
            return -1

    def write_bracketed_paste(self, text):
        """Write a command as bracketed paste to reduce PSReadLine redraw noise.

        PowerShell/PSReadLine repaints long input lines character by character
        in a PTY. QTextEdit is not a terminal emulator, so those redraws can
        become visible. Bracketed paste lets PSReadLine receive the whole
        command as one paste operation and then execute it with Enter.
        """
        if not self._running or self._pty is None:
            self._error_string = translate("launch_ui.pty_inactive", self._message_language())
            return -1
        value = str(text or "").replace("\r\n", "\n").replace("\r", "\n")
        value = value.rstrip("\n")
        if not value:
            return 0
        payload = "\x1b[200~" + value + "\x1b[201~\r"
        try:
            self._pty.write(payload)
            return len(value.encode("utf-8", errors="replace"))
        except Exception as exc:
            self._error_string = str(exc)
            self.errorOccurred.emit(QProcess.ProcessError.WriteError)
            return -1

    def waitForBytesWritten(self, msecs=30000):
        return self._running

    def foreground_guide(self):
        """Ermittelt ausschliesslich das erkannte lokale Vordergrund-PTY-Programm.

        Fuer ConPTY besteht derzeit keine gleichwertig sichere Prozessgruppen-
        Abfrage; deshalb liefert dieses Backend dort bewusst None.
        """
        if not self._running:
            return None
        return foreground_guide(self._pty)

    def set_window_size(self, rows, cols):
        """Reicht die Terminalgroesse an das PTY/ConPTY weiter (plattformtolerant).

        POSIX-PTY nutzt TIOCSWINSZ (set_window_size), pywinpty unter Windows die
        Methode setwinsize(rows, cols). Fehlt beides, passiert nichts.
        """
        pty = self._pty
        if pty is None:
            return False
        posix_setter = getattr(pty, "set_window_size", None)
        if callable(posix_setter):
            return bool(posix_setter(rows, cols))
        win_setter = getattr(pty, "setwinsize", None)
        if callable(win_setter):
            try:
                win_setter(int(rows), int(cols))
                return True
            except Exception:
                return False
        return False

    def terminate(self):
        self._clear_posix_input()
        if not self._pty:
            self._running = False
            return
        try:
            # Erst der interaktiven Shell Gelegenheit geben, ihre eigenen
            # Terminalattribute noch auf einem gueltigen PTY wiederherzustellen.
            self._pty.write("exit\r")
        except Exception:
            self.kill()

    def _stop_reader_before_pty_close(self, wait_ms=400):
        reader = self._reader
        if reader is None:
            return True
        try:
            if reader.isRunning():
                reader.requestInterruption()
                return bool(reader.wait(max(0, int(wait_ms))))
        except RuntimeError:
            return True
        except Exception:
            return False
        return True

    def kill(self):
        self._clear_posix_input()
        # Der Reader darf den PTY-Master nicht mehr benutzen, waehrend er
        # geschlossen wird. Sein Ende ist aber NICHT das Ende des Kindes.
        self._stop_reader_before_pty_close(250)
        pty = self._pty
        if pty is None:
            self._running = False
            return self._stop_reader_before_pty_close(250)

        terminate = getattr(pty, "terminate", None)
        if callable(terminate):
            try:
                terminate()
            except Exception:
                pass
        # Auch bei bereits beendetem Reader den Kindprozess einsammeln.
        child_gone = self._wait_child_exit(pty, 250)
        if not child_gone:
            hard_kill = getattr(pty, "kill", None)
            if callable(hard_kill):
                try:
                    hard_kill()
                except Exception:
                    pass
            child_gone = self._wait_child_exit(pty, 500)

        close = getattr(pty, "close", None)
        if callable(close):
            try:
                close()
            except Exception:
                pass
        # close() kann einen noch blockierten Reader aus select/read loesen.
        reader_stopped = self._stop_reader_before_pty_close(500)
        self._running = False
        self._pty = None
        return bool(child_gone and reader_stopped)

    def waitForFinished(self, msecs=30000):
        if self._reader is None:
            return True
        try:
            return self._reader.wait(max(0, int(msecs)))
        except RuntimeError:
            return True

    def _wait_child_exit(self, pty, timeout_ms):
        """Wartet auf das Ende des Kindprozesses (reap), plattformtolerant.

        Fuer das POSIX-PTY nutzt es wait_for_exit(); fuer Objekte ohne diese
        Methode (z.B. pywinpty unter Windows) wird ersatzweise auf den Reader
        gewartet, der endet, sobald das Kind nicht mehr lebt.
        """
        if pty is None:
            return True
        waiter = getattr(pty, "wait_for_exit", None)
        if callable(waiter):
            try:
                return bool(waiter(max(0.0, timeout_ms / 1000.0)))
            except Exception:
                return False
        # Manche ConPTY-Backends besitzen nur isalive(). Ein zuvor
        # unterbrochener Reader ist kein Beleg fuer ein beendetes Kind.
        isalive = getattr(pty, "isalive", None)
        if callable(isalive):
            deadline = time.monotonic() + max(0.0, timeout_ms / 1000.0)
            while True:
                try:
                    if not isalive():
                        return True
                except Exception:
                    return False
                if time.monotonic() >= deadline:
                    return False
                time.sleep(min(0.01, max(0.0, deadline - time.monotonic())))
        return self.waitForFinished(timeout_ms)

    def shutdown(self, graceful_ms=500, force_ms=500):
        """PTY deterministisch beenden, bevor Qt Elternobjekte zerstoert.

        Reihenfolge bewusst gewaehlt:
          1. Der Shell freundlich "exit" anbieten (terminate()).
          2. Auf das tatsaechliche Ende des Kindprozesses warten (reap),
             damit bash seine Terminalmodi per tcsetattr noch auf einem
             gueltigen Slave-TTY wiederherstellen kann.
          3. Erst danach den Reader stoppen und den PTY-Master schliessen.
        Nur wenn das Kind haengt, wird auf kill() eskaliert. So entsteht im
        Normalfall weder die "tcsetattr"-Meldung von bash noch ein verwaister
        Reader-QThread.
        """
        self._clear_posix_input()
        pty = self._pty
        if pty is None and (self._reader is None or not self._reader.isRunning()):
            self._running = False
            return True

        # 1) Freundlich beenden.
        self.terminate()

        # 2) Auf das eingesammelte Ende des Kindprozesses warten.
        child_gone = self._wait_child_exit(pty, graceful_ms)

        if child_gone:
            # 3) Kind ist weg -> Reader auslaufen lassen, dann Master schliessen.
            self._stop_reader_before_pty_close(graceful_ms)
            self._pty = None
            close = getattr(pty, "close", None) if pty is not None else None
            if callable(close):
                try:
                    close()
                except Exception:
                    pass
            self._running = False
            # Nach close() erneut pruefen; ein QThread darf nicht mit seinem
            # QObject-Elternobjekt zerstoert werden, solange er noch laeuft.
            return self._stop_reader_before_pty_close(force_ms)

        # Kind haengt -> jetzt erst hart beenden (kill() sammelt es ein).
        killed = self.kill()
        finished = self.waitForFinished(force_ms)
        self._running = False
        return bool(killed and finished)

    def errorString(self):
        return self._error_string


class TerminalOutputArea(QTextEdit):
    """Ausgabefeld, dessen append() den Reines-Terminal-Modus respektiert.

    Im Reines-Terminal-Modus ist unten im Dokument ein Prompt samt aktueller
    Eingabe "gepinnt". Meldungen über append() müssen dann vor dem Prompt
    landen, damit sie nicht Teil der Eingabezeile werden.
    """

    def __init__(self, tab):
        super().__init__()
        self._terminal_tab = tab
        self._resize_audit = ResizeAudit.from_environment()
        if self._resize_audit.enabled:
            # This signal distinguishes actual document deletion from a Qt
            # repaint/viewport problem without recording text or commands.
            self.document().contentsChange.connect(self._audit_document_change)

    def _audit_document_change(self, position, removed, added):
        audit = self._resize_audit
        if audit.enabled:
            document = self.document()
            audit.record("document_change", position=int(position),
                         removed=int(removed), added=int(added),
                         chars=document.characterCount(),
                         blocks=document.blockCount())

    def clear(self):
        audit = self._resize_audit
        if audit.enabled:
            audit.record("explicit_clear", chars=self.document().characterCount(),
                         blocks=self.document().blockCount())
        return super().clear()

    def append(self, text):
        getter = getattr(self._terminal_tab, "inline_output_insert_position", None)
        position = getter() if callable(getter) else None
        if position is None:
            super().append(text)
            return
        cursor = QTextCursor(self.document())
        cursor.setPosition(position)
        cursor.insertText(str(text or "") + "\n")


class ShellDeckTerminalWidget(QWidget):
    """Der komplette ShellDeck-Terminalbereich als wiederverwendbares Widget.

    Ohne Argumente laeuft das Widget eigenstaendig mit DefaultTerminalHost.
    Die ShellDeck-App uebergibt ihr TerminalWindow als "window"-Host und
    erhaelt damit exakt das bisherige Verhalten (Tabs, Themes, Profile).
    """

    def __init__(self, window=None, title="Terminal", shell_type=None, custom_title=None, start_directory=None, command_history=None, restore_command="", venv_path="", terminal_engine=None, parent=None, startup_capture=False):
        if window is None:
            window = DefaultTerminalHost()
        if parent is None and isinstance(window, QWidget):
            parent = window
        super().__init__(parent)
        self.window = window
        language = getattr(window, "ui_language", "de")
        if getattr(window, "_direction_scope", None) is None:
            self._direction_scope = WindowDirectionScope(self, language)
        else:
            self._direction_scope = None
            apply_ui_direction(self, language)
        normalize_shell = getattr(window, "normalize_shell_type", None)
        requested_shell = shell_type or window.shell_type
        self.shell_type = normalize_shell(requested_shell) if callable(normalize_shell) else requested_shell
        self.terminal_engine = self.window.normalize_terminal_engine(terminal_engine or getattr(window, "terminal_engine", "auto"))
        self.custom_title = custom_title or ""
        self.source_profile_name = ""
        self.start_directory = self.normalize_start_directory(start_directory)
        self.current_working_directory = self.start_directory or str(Path.cwd())
        self.title = title
        self.history_index = -1
        self.current_command = ""
        self.command_history = self.normalize_command_history(command_history)
        self.restore_command = str(restore_command or "").strip()
        self.venv_path = self.normalize_venv_path(venv_path)
        self._shell_venv_badge = ""
        self._shelldeck_prompt_text_tail = ""
        # True, sobald die Shell keine aktive venv mehr meldet oder der Benutzer
        # "deactivate" ausgefuehrt hat. Sperrt die Ersatz-Erkennung in
        # active_venv_label(), damit das Praefix nicht aus dem Restore-Befehl
        # oder alten Ausgabezeilen zurueckkehrt.
        self._venv_deactivated = False
        self.client_mode_active = False
        self.client_mode_name = ""
        self.client_mode_kind = ""
        self.ollama_model = ""
        self.ollama_context = []
        self.ollama_system_prompt = ""
        self.ollama_worker = None
        self.client_process = None
        self.direct_client_exit_command = "exit"
        self.direct_client_label = "Client"
        self.direct_client_start_error_reported = False
        self.output_search_text = ""
        self.last_ollama_code_blocks = []
        self._pending_pty_command_echoes = []
        self._pending_interactive_response_echoes = []
        self.password_prompt_active = False
        self._password_dialog_open = False
        self._password_prompt_tail = ""
        # Geheimnisse niemals im sichtbaren Terminal-/History-Text halten.
        # Das ist besonders wichtig im Reines-Terminal-Modus, weil dort die
        # Eingabe sonst direkt in QTextEdit geschrieben und damit sichtbar wird.
        self._password_input_buffer = ""
        self.interaction_prompt_active = False
        self._interaction_prompt_tail = ""
        self._interaction_prompt_text = ""
        self._awaiting_command_completion = False
        self._bash_completion_decoder = None
        self._bash_completion_pending = False
        self._last_sent_shell_command = ""
        self._shelldeck_shell_precommand_dir = None
        self._shelldeck_shell_precommand_skip_file = None

        # Selbst-Cleanup: den Terminal-Prozess und den PTY-Reader auch dann
        # deterministisch beenden, wenn dieses Widget in einer Host-App (z.B.
        # VisualEdit) eingebettet ist und die App geschlossen wird. aboutToQuit
        # feuert dort zuverlaessig, waehrend ein eingebettetes Kind-Widget nicht
        # unbedingt ein closeEvent erhaelt. Ohne diesen Hook bliebe ein
        # verwaister QThread zurueck ("Error calling Python override of
        # QThread::run()") und bash koennte "tcsetattr"-Meldungen ausgeben.
        self._terminal_cleaned_up = False
        # Echter VT-Terminalmodus (optional, nur mit pyte + PTY-Engine).
        self.real_terminal_active = False
        self.terminal_grid = None
        self._startup_capture_eligible = bool(startup_capture)
        # Ein manuell deaktivierter VT-Modus bleibt fuer denselben Vordergrundjob aus.
        self._auto_vt_suppressed_identity = None
        # Zuletzt an das PTY gemeldete Fenstergroesse (Zeilen, Spalten), um
        # unnoetige TIOCSWINSZ-Aufrufe/SIGWINCH bei jedem Resize zu vermeiden.
        self._last_pty_size = None
        _app = QApplication.instance()
        if _app is not None:
            try:
                _app.aboutToQuit.connect(self._cleanup_terminal_on_exit)
            except Exception:
                pass

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(8)

        self.output_area = TerminalOutputArea(self)
        keep_technical_ltr(self.output_area)
        self.output_area.setReadOnly(True)
        self.output_area.setUndoRedoEnabled(False)
        self.output_area.setFont(self.window.terminal_font)
        self.output_area.setLineWrapMode(QTextEdit.LineWrapMode.WidgetWidth)
        self.output_area.setWordWrapMode(QTextOption.WrapMode.WrapAnywhere)
        self.set_scrollback_blocks(getattr(self.window, "scrollback_blocks", TERMINAL_OUTPUT_MAX_BLOCKS))
        self.output_area.setTextInteractionFlags(
            self.output_area.textInteractionFlags() | Qt.TextInteractionFlag.LinksAccessibleByMouse
        )
        self.output_area.viewport().installEventFilter(self)
        self.output_area.installEventFilter(self)
        self.output_area.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.output_area.customContextMenuRequested.connect(self.show_terminal_context_menu)
        # PTY-Programmbegleiter: keine Eingabe- oder Prozesssteuerung durch
        # Heuristiken; die Leiste erscheint nur fuer das gepruefte Vordergrundjob.
        self._assist_identity = None
        self._assist_process = None
        # Der Platz fuer die Hilfsleiste ist dauerhaft reserviert. Das
        # Einblenden eines Vordergrundprogramms darf weder Terminalzeilen
        # noch die PTY-Fenstergroesse aendern.
        self._assist_slot = QWidget(self)
        slot_layout = QVBoxLayout(self._assist_slot)
        slot_layout.setContentsMargins(0, 0, 0, 0)
        slot_layout.setSpacing(0)
        self._assist_panel = QWidget(self._assist_slot)
        assist_layout = QHBoxLayout(self._assist_panel)
        assist_layout.setContentsMargins(4, 2, 4, 2)
        assist_layout.setSpacing(6)
        self._assist_name = QLabel("")
        self._assist_exit = QPushButton(translate("terminal_extra.exit", getattr(getattr(self, "window", None), "ui_language", "de")))
        self._assist_exit.setToolTip(translate("terminal_extra.exit_tip", getattr(getattr(self, "window", None), "ui_language", "de")))
        self._assist_exit.clicked.connect(self._exit_detected_program)
        self._assist_help = QPushButton(translate("terminal_extra.help", getattr(getattr(self, "window", None), "ui_language", "de")))
        self._assist_help.setToolTip(translate("terminal_extra.help_tip", getattr(getattr(self, "window", None), "ui_language", "de")))
        self._assist_help.clicked.connect(self._show_detected_program_help)
        self._assist_more = QPushButton(translate("terminal_extra.more", getattr(getattr(self, "window", None), "ui_language", "de")))
        self._assist_more.clicked.connect(self._show_detected_program_actions)
        assist_layout.addWidget(self._assist_name)
        assist_layout.addStretch(1)
        assist_layout.addWidget(self._assist_exit)
        assist_layout.addWidget(self._assist_help)
        assist_layout.addWidget(self._assist_more)
        # Die Bedienhilfe ist nur ein zusaetzliches, anfangs verborgenes Widget.
        # output_area MUSS als eigenes Widget im Layout bleiben: Ohne diese
        # Zeile verschwindet die klassische Terminalanzeige vollstaendig.
        slot_layout.addWidget(self._assist_panel)
        # Ein leerer Slot bleibt im Layout, auch wenn das innere Panel
        # ausgeblendet ist. Keine dynamischen Spacer- oder Resize-Wechsel.
        self._assist_slot.setFixedHeight(max(36, self._assist_panel.sizeHint().height()))
        self._assist_panel.hide()
        layout.addWidget(self._assist_slot)
        layout.addWidget(self.output_area)
        # Zwei unabhaengige Aufgaben: Im echten VT-Modus die Bedienhilfe
        # aktualisieren, in der klassischen PTY-Ansicht neue Vordergrundjobs
        # erkennen. Die beiden Timer duerfen niemals gleichzeitig laufen.
        self._assist_timer = QTimer(self)
        self._assist_timer.setInterval(350)
        self._assist_timer.timeout.connect(self._refresh_detected_program)
        self._auto_vt_timer = QTimer(self)
        self._auto_vt_timer.setInterval(350)
        self._auto_vt_timer.timeout.connect(self._auto_vt_from_foreground)

        self.command_tasks = []
        self.active_command_task = None
        self.command_task_panel_visible = True
        self.command_task_panel_expanded = False
        self.command_task_header = QPushButton()
        self.command_task_header.setCheckable(True)
        self.command_task_header.setChecked(self.command_task_panel_expanded)
        self.command_task_header.setToolTip(
            translate("terminal_ui.recent_tip", getattr(getattr(self, "window", None), "ui_language", "de"))
        )
        self.command_task_header.clicked.connect(self.set_command_task_panel_expanded)
        layout.addWidget(self.command_task_header)

        self.command_task_list = QTableWidget(0, 5)
        self.command_task_list.setToolTip(
            translate("terminal_ui.table_tip", getattr(getattr(self, "window", None), "ui_language", "de"))
        )
        self.command_task_list.setHorizontalHeaderLabels([
            translate("hist.status", getattr(getattr(self, "window", None), "ui_language", "de")), translate("hist.command", getattr(getattr(self, "window", None), "ui_language", "de")), translate("hist.time", getattr(getattr(self, "window", None), "ui_language", "de")), translate("hist.duration", getattr(getattr(self, "window", None), "ui_language", "de")), translate("hist.folder", getattr(getattr(self, "window", None), "ui_language", "de"))
        ])
        self.update_command_task_table_height()
        self.command_task_list.setAlternatingRowColors(True)
        self.command_task_list.setShowGrid(False)
        self.command_task_list.setSortingEnabled(False)
        self.command_task_list.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.command_task_list.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.command_task_list.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.command_task_list.verticalHeader().setVisible(False)
        header = self.command_task_list.horizontalHeader()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.command_task_list.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.command_task_list.customContextMenuRequested.connect(self.show_command_task_context_menu)
        self.command_task_list.cellDoubleClicked.connect(self.rerun_command_task_from_table_cell)
        layout.addWidget(self.command_task_list)
        self.set_command_task_panel_expanded(self.command_task_panel_expanded)
        self.load_persistent_command_tasks(getattr(self.window, "command_history_entries", []))

        self.highlighter = TerminalHighlighter(self.output_area.document(), self.window.terminal_colors())
        self._output_queue = TerminalOutputBuffer()
        self._output_drain_timer = QTimer(self)
        self._output_drain_timer.setInterval(TERMINAL_OUTPUT_DRAIN_INTERVAL_MS)
        self._output_drain_timer.timeout.connect(self.drain_terminal_output_queue)
        # Der separate QProcess-Pipe-Puffer wird bei Rueckstau nur in kleinen
        # Schritten gelesen. Der Timer gehoert zur Tab-Instanz, nicht zur Shell.
        self._qprocess_output_timer = QTimer(self)
        self._qprocess_output_timer.setSingleShot(True)
        self._qprocess_output_timer.setInterval(2)
        self._qprocess_output_timer.timeout.connect(self._pump_qprocess_output)
        self._qprocess_output_paused = False
        self._qprocess_deferred_finish = None
        self._qprocess_decoders = self._new_qprocess_decoders()
        self._highlighter_restore_timer = QTimer(self)
        self._highlighter_restore_timer.setSingleShot(True)
        self._highlighter_restore_timer.timeout.connect(self.restore_terminal_highlighter_if_safe)
        # readyRead darf bei sehr grossen Logs zehntausende Male feuern. Nur
        # ein ausstehender Qt-Timer je Anzeigeaufgabe; keine singleShot-Flut.
        self._prompt_label_refresh_timer = QTimer(self)
        self._prompt_label_refresh_timer.setSingleShot(True)
        self._prompt_label_refresh_timer.setInterval(120)
        self._prompt_label_refresh_timer.timeout.connect(self.update_input_prompt_label)
        self._task_output_refresh_timer = QTimer(self)
        self._task_output_refresh_timer.setSingleShot(True)
        self._task_output_refresh_timer.setInterval(100)
        self._task_output_refresh_timer.timeout.connect(self.refresh_active_command_task_output)
        # Beim Ziehen des Fensterrands nicht fuer jedes Resize-Ereignis ein
        # SIGWINCH ausloesen: Vollbildprogramme koennen sonst die Ausgabe
        # schneller neu zeichnen, als die GUI sie verarbeiten kann.
        self._terminal_resize_timer = QTimer(self)
        self._terminal_resize_timer.setSingleShot(True)
        self._terminal_resize_timer.setInterval(100)
        self._terminal_resize_timer.timeout.connect(self.update_terminal_size)
        # Initial geometry is often 2x12 or 1x10 while Qt restores tabs.
        # Starting Readline then, followed by several SIGWINCH, can leave its
        # initial prompt repainted with the cursor at the beginning of the row.
        # Wait for a usable, stable grid before spawning the FIRST POSIX PTY.
        # Separate timers: a quiet-period timer and a bounded hidden-tab fallback.
        self._initial_pty_shell_pending = False
        self._initial_pty_size_fallback = None
        self._initial_pty_hold_small_grid = False
        self._initial_pty_start_timer = QTimer(self)
        self._initial_pty_start_timer.setSingleShot(True)
        self._initial_pty_start_timer.setInterval(180)
        self._initial_pty_start_timer.timeout.connect(self._finish_initial_pty_shell_start)
        self._initial_pty_timeout_timer = QTimer(self)
        self._initial_pty_timeout_timer.setSingleShot(True)
        self._initial_pty_timeout_timer.setInterval(1500)
        self._initial_pty_timeout_timer.timeout.connect(self._force_initial_pty_shell_start)

        # Reines-Terminal-Modus: Eingabe direkt im Ausgabebereich.
        self.pure_terminal_mode = False
        self._inline_prompt_cursor = None
        self._inline_input_cursor = None

        self.input_prompt_label = QLineEdit()
        keep_technical_ltr(self.input_prompt_label)
        self.input_prompt_label.setToolTip(translate("terminal_ui.prompt_tip", getattr(getattr(self, "window", None), "ui_language", "de")))
        self.input_prompt_label.setReadOnly(True)
        self.input_prompt_label.setFont(self.window.terminal_font)
        self.input_prompt_label.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        self.input_prompt_label.setCursorPosition(0)
        layout.addWidget(self.input_prompt_label)

        self.input_line = QPlainTextEdit()
        keep_technical_ltr(self.input_line)
        self.input_line.setToolTip(
            translate("terminal_ui.input_tip", getattr(getattr(self, "window", None), "ui_language", "de"))
        )
        self.input_line.setMaximumHeight(110)
        self.input_line.setFont(self.window.terminal_font)
        self.input_line.installEventFilter(self)
        self.input_line.viewport().installEventFilter(self)
        self.input_prompt_label.installEventFilter(self)
        self.input_line.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.input_line.customContextMenuRequested.connect(self.show_terminal_context_menu)
        layout.addWidget(self.input_line)
        self.update_input_prompt_label()

        self.execute_button = QPushButton(translate("client_ui.execute", getattr(getattr(self, "window", None), "ui_language", "de")))
        self.execute_button.setToolTip(translate("terminal_ui.execute_tip", getattr(getattr(self, "window", None), "ui_language", "de")))
        self.execute_button.clicked.connect(self.execute_command)
        layout.addWidget(self.execute_button)

        self.process = self.create_shell_process()
        self.connect_shell_process(self.process)

        self.apply_theme()
        # Explizit gewaehltes PTY/ConPTY startet direkt in der bedienbaren
        # VT-Ansicht. Nur das Ausblenden der unteren Eingabe wuerde sonst
        # jede Tastatureingabe blockieren (QTextEdit ist read-only).
        self._sync_explicit_pty_view()
        self._start_first_shell_after_layout()

        if (self.window.default_command
                and not getattr(self, "_initial_pty_shell_pending", False)
                and self.process.waitForStarted(2000)):
            self.run_startup_command(self.window.default_command)

    def open_command_editor(self):
        """One lazy editor per tab; closing the panel does not discard its draft."""
        if getattr(self, "_terminal_cleaned_up", False):
            return
        panel = getattr(self, "command_editor", None)
        if panel is None:
            from shelldeck_command_editor import CommandEditorPanel
            panel = self.command_editor = CommandEditorPanel(self)
            self.layout().addWidget(panel)
        panel.show()
        panel.editor.setFocus()

    def confirm_editor_discard(self):
        panel = getattr(self, "command_editor", None)
        return panel is None or panel.confirm_discard()

    def terminal_stdout_color(self):
        return QColor(self.window.terminal_color("stdout", "#FFFFFF"))

    def set_scrollback_blocks(self, blocks):
        """Begrenzt den angezeigten Verlauf dieses klassischen Terminal-Tabs.

        QTextDocument verwirft beim Verringern der Grenze die aeltesten
        Textbloecke. Das echte VT-Zellgitter ist davon unabhaengig.
        """
        size = normalize_scrollback_blocks(blocks)
        self.output_area.document().setMaximumBlockCount(size)
        return size

    def terminal_stderr_color(self):
        return QColor(self.window.terminal_color("stderr", "#FCA5A5"))

    def terminal_queue_split_index(self, text, limit):
        if len(text) <= limit:
            return len(text)
        newline = text.rfind("\n", 0, limit)
        if newline >= max(1, limit // 2):
            return newline + 1
        return limit

    def wrap_extremely_long_output_lines(self, text):
        """Avoid pathological single QTextDocument blocks.

        QTextEdit and QSyntaxHighlighter become very expensive when one physical
        line is hundreds of thousands of characters long, which can happen with
        escaped JSON/diagnostic blobs containing literal "\\n" sequences.
        Soft wrapping keeps normal text intact; this hard fallback only splits
        extreme single lines so the UI stays responsive.
        """
        value = str(text or "")
        limit = TERMINAL_OUTPUT_HARD_WRAP_COLUMN
        if len(value) <= limit or max((len(line) for line in value.splitlines() or [value]), default=0) <= limit:
            return value

        wrapped = []
        for line in value.splitlines(True):
            line_break = ""
            body = line
            if body.endswith("\n"):
                body = body[:-1]
                line_break = "\n"
            while len(body) > limit:
                wrapped.append(body[:limit])
                wrapped.append("\n")
                body = body[limit:]
            wrapped.append(body)
            wrapped.append(line_break)
        return "".join(wrapped)

    def prepare_terminal_output_for_display(self, text):
        return self.wrap_extremely_long_output_lines(str(text or ""))

    def terminal_document_is_small_enough_for_highlighting(self):
        document = self.output_area.document()
        return (
            document.characterCount() <= TERMINAL_HIGHLIGHT_MAX_DOCUMENT_CHARS
            and document.blockCount() <= TERMINAL_HIGHLIGHT_MAX_BLOCKS
        )

    def suspend_terminal_highlighter_for_bulk_output(self):
        if self.highlighter.document() is not None:
            self.highlighter.setDocument(None)

    def restore_terminal_highlighter_if_safe(self):
        if self._output_queue:
            return
        if self.client_mode_active and self.client_mode_kind == "ollama_api":
            return
        if not self.terminal_document_is_small_enough_for_highlighting():
            self.highlighter.set_terminal_colors(self.window.terminal_colors(), rehighlight=False)
            return
        if self.highlighter.document() is None:
            self.highlighter.setDocument(self.output_area.document())
        self.highlighter.set_terminal_colors(self.window.terminal_colors())

    def sync_pty_output_backpressure(self):
        """PTY-Reader anhalten/freigeben, ohne seine Rohbytes zu verwerfen.

        Hysterese verhindert Pendeln bei jedem GUI-Drain. QProcess hat keine
        set_output_paused()-Methode und behaelt deshalb sein altes Verhalten.
        """
        setter = getattr(getattr(self, "process", None), "set_output_paused", None)
        if not callable(setter):
            return
        pending = self._output_queue.pending_chars
        if pending >= TERMINAL_PTY_BACKPRESSURE_HIGH_CHARS:
            setter(True)
        elif pending <= TERMINAL_PTY_BACKPRESSURE_LOW_CHARS:
            setter(False)

    def queue_terminal_output(self, text, color=None):
        value = self.prepare_terminal_output_for_display(text)
        if not value:
            return
        self._tab_output_revision = getattr(self, "_tab_output_revision", 0) + 1
        qcolor = QColor(color) if color is not None else self.terminal_stdout_color()
        if len(value) >= TERMINAL_OUTPUT_LARGE_CHUNK_CHARS or self._output_queue:
            self.suspend_terminal_highlighter_for_bulk_output()
        # Nicht bei jedem readyRead erneut an einen immer groesseren String
        # anhaengen: viele kleine Chunks wuerden sonst quadratisch teuer.
        self._output_queue.append(value, qcolor)
        self.sync_pty_output_backpressure()
        self._sync_qprocess_output_backpressure()
        if not self._output_drain_timer.isActive():
            self._output_drain_timer.start()

    def drain_terminal_output_queue(self):
        if not self._output_queue:
            self._output_drain_timer.stop()
            sync = getattr(self, "sync_pty_output_backpressure", None)
            if callable(sync):
                sync()
            resume = getattr(self, "_sync_qprocess_output_backpressure", None)
            if callable(resume):
                resume()
            self._highlighter_restore_timer.start(750)
            return

        if self._output_queue.pending_chars >= TERMINAL_OUTPUT_LARGE_CHUNK_CHARS:
            self.suspend_terminal_highlighter_for_bulk_output()

        deadline = time.perf_counter() + TERMINAL_OUTPUT_DRAIN_TIME_BUDGET_MS / 1000.0
        self.output_area.setUpdatesEnabled(False)
        try:
            while self._output_queue:
                # Ein Slice bleibt zeitlich begrenzt. Die FIFO fasst beim
                # Entnehmen benachbarte Stuecke gleicher Farbe zusammen; Qt
                # muss dadurch deutlich seltener insertText() aufrufen.
                cursor = QTextCursor(self.output_area.document())
                insert_position = self.inline_output_insert_position()
                if insert_position is None:
                    cursor.movePosition(QTextCursor.MoveOperation.End)
                else:
                    cursor.setPosition(insert_position)
                cursor.beginEditBlock()
                try:
                    for part, color in self._output_queue.take(
                        TERMINAL_OUTPUT_DRAIN_SLICE_CHARS,
                        self.terminal_queue_split_index,
                    ):
                        fmt = QTextCharFormat()
                        fmt.setForeground(color)
                        cursor.insertText(part, fmt)
                finally:
                    cursor.endEditBlock()
                if time.perf_counter() >= deadline:
                    break
        finally:
            self.output_area.setUpdatesEnabled(True)
            # Auch nach einem Qt-Fehler duerfen pausierte PTY-Reader nicht
            # dauerhaft auf einen GUI-Drain warten.
            sync = getattr(self, "sync_pty_output_backpressure", None)
            if callable(sync):
                sync()
            resume = getattr(self, "_sync_qprocess_output_backpressure", None)
            if callable(resume):
                resume()

        scrollbar = self.output_area.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

        if not self._output_queue:
            self.output_area.setTextColor(self.terminal_stdout_color())
            self.output_area.moveCursor(QTextCursor.MoveOperation.End)
            self.output_area.ensureCursorVisible()
            self._output_drain_timer.stop()
            self._highlighter_restore_timer.start(750)
            if self.inline_mode_active():
                self.refresh_inline_prompt()

    # ---- Reines-Terminal-Modus: Eingabe direkt im Ausgabebereich ----

    def inline_mode_active(self):
        return bool(getattr(self, "pure_terminal_mode", False))

    def inline_markers_valid(self):
        prompt_cursor = getattr(self, "_inline_prompt_cursor", None)
        input_cursor = getattr(self, "_inline_input_cursor", None)
        return (
            prompt_cursor is not None
            and input_cursor is not None
            and not prompt_cursor.isNull()
            and not input_cursor.isNull()
            and prompt_cursor.position() <= input_cursor.position()
        )

    def inline_output_insert_position(self):
        """Einfügeposition für Ausgaben, oder None für das Dokumentende."""
        if self.inline_mode_active() and self.inline_markers_valid():
            return self._inline_prompt_cursor.position()
        return None

    def inline_prompt_display_text(self):
        if getattr(self, "password_prompt_active", False):
            return "Passwort erwartet: "
        return f"{self.input_prompt_text()} "

    def inline_prompt_context_text(self):
        """Textende vor dem Inline-Prompt einschliesslich noch offener Ausgabe."""
        end = self._inline_prompt_cursor.position() if self.inline_markers_valid() else None
        return self.output_tail_context(end_position=end)

    def inline_prompt_should_be_visible(self):
        """Eigenen Prompt nur zeigen, wenn kein echter Shell-Prompt sichtbar ist.

        Im QProcess-Pipe-Modus (und unter PTY/ConPTY) schreiben PowerShell,
        CMD & Co. ihren eigenen Prompt als normale Ausgabe. Endet die Ausgabe
        bereits mit so einem Prompt, würde der zusätzliche ShellDeck-Prompt
        doppelt erscheinen — dann dient der native Prompt als Eingabemarke.
        Die Erkennung ist dieselbe, mit der ShellDeck auch das Befehlsende
        erkennt (output_ends_with_shell_prompt); es wird keine Ausgabe
        entfernt oder verändert.
        """
        if getattr(self, "password_prompt_active", False):
            return True
        return not self.output_ends_with_shell_prompt(self.inline_prompt_context_text())

    def inline_prompt_effective_text(self):
        if self.inline_prompt_should_be_visible():
            return self.inline_prompt_display_text()
        # Unsichtbarer Anker (Zero-Width-Space): Er hält Prompt- und
        # Eingabe-Marker auseinander, während der native Shell-Prompt als
        # sichtbare Eingabemarke dient. Ohne Anker fielen beide Marker auf
        # dieselbe Position und Einfügungen würden sie überholen.
        return chr(0x200B)

    def inline_document_ends_mid_line(self, document, position):
        if position <= 0:
            return False
        return document.characterAt(position - 1) != chr(0x2029)

    def inline_prompt_char_format(self):
        fmt = QTextCharFormat()
        fmt.setForeground(QColor(self.window.terminal_color("command", "#7DD3FC")))
        return fmt

    def inline_input_char_format(self):
        fmt = QTextCharFormat()
        fmt.setForeground(self.terminal_stdout_color())
        return fmt

    def arm_inline_prompt(self):
        """Pinnt einen frischen Prompt ans Dokumentende und setzt die Marker."""
        if not self.inline_mode_active():
            return
        document = self.output_area.document()
        cursor = QTextCursor(document)
        cursor.movePosition(QTextCursor.MoveOperation.End)
        visible_prompt = self.inline_prompt_should_be_visible()
        prompt_text = self.inline_prompt_effective_text()
        cursor.beginEditBlock()
        try:
            if visible_prompt and self.inline_document_ends_mid_line(document, cursor.position()):
                cursor.insertText("\n")
            prompt_start = cursor.position()
            cursor.insertText(prompt_text, self.inline_prompt_char_format())
        finally:
            cursor.endEditBlock()
        self._inline_prompt_cursor = QTextCursor(document)
        self._inline_prompt_cursor.setPosition(prompt_start)
        self._inline_input_cursor = QTextCursor(document)
        self._inline_input_cursor.setPosition(cursor.position())
        self._inline_input_cursor.setKeepPositionOnInsert(True)
        self.output_area.setCurrentCharFormat(self.inline_input_char_format())
        self.output_area.moveCursor(QTextCursor.MoveOperation.End)
        self.output_area.ensureCursorVisible()

    def disarm_inline_prompt(self):
        self._inline_prompt_cursor = None
        self._inline_input_cursor = None

    def remove_inline_prompt_from_output(self):
        """Entfernt Prompt samt Eingabe wieder aus dem Dokument (Moduswechsel)."""
        if not self.inline_markers_valid():
            return
        document = self.output_area.document()
        start = self._inline_prompt_cursor.position()
        if start > 0 and document.characterAt(start - 1) == "\u2029":
            start -= 1
        cursor = QTextCursor(document)
        cursor.setPosition(start)
        cursor.movePosition(QTextCursor.MoveOperation.End, QTextCursor.MoveMode.KeepAnchor)
        cursor.removeSelectedText()

    def inline_input_text(self):
        if not self.inline_markers_valid():
            return ""
        cursor = QTextCursor(self.output_area.document())
        cursor.setPosition(self._inline_input_cursor.position())
        cursor.movePosition(QTextCursor.MoveOperation.End, QTextCursor.MoveMode.KeepAnchor)
        return cursor.selectedText().replace("\u2029", "\n")

    def set_inline_input_text(self, text):
        if not self.inline_markers_valid():
            return
        input_start = self._inline_input_cursor.position()
        cursor = QTextCursor(self.output_area.document())
        cursor.setPosition(input_start)
        cursor.movePosition(QTextCursor.MoveOperation.End, QTextCursor.MoveMode.KeepAnchor)
        cursor.insertText(str(text or ""), self.inline_input_char_format())
        self._inline_input_cursor.setPosition(input_start)
        self._inline_input_cursor.setKeepPositionOnInsert(True)
        self.output_area.moveCursor(QTextCursor.MoveOperation.End)
        self.output_area.ensureCursorVisible()

    def refresh_inline_prompt(self):
        """Hält den gepinnten Prompt aktuell (cwd/venv/Passwortmodus)."""
        if not (self.inline_mode_active() and self.inline_markers_valid()):
            return
        document = self.output_area.document()
        start = self._inline_prompt_cursor.position()
        end = self._inline_input_cursor.position()
        cursor = QTextCursor(document)
        cursor.setPosition(start)
        cursor.setPosition(end, QTextCursor.MoveMode.KeepAnchor)
        current = cursor.selectedText().replace(chr(0x2029), "\n")
        new_prompt = self.inline_prompt_effective_text()
        if current == new_prompt:
            return
        cursor.insertText(new_prompt, self.inline_prompt_char_format())
        self._inline_prompt_cursor.setPosition(start)
        self._inline_input_cursor.setPosition(cursor.position())
        self._inline_input_cursor.setKeepPositionOnInsert(True)

    def submit_inline_command(self):
        """Enter im Reines-Terminal-Modus: Eingabe wie gewohnt ausführen.

        Die Eingabe wird in input_line übernommen und durch execute_command()
        geschleust — damit gelten exakt dieselben Regeln wie im klassischen
        Modus (Passwort-/Interaktionsmodus, Client-Modus, Ollama, cls,
        Vorbefehle, Historie).
        """
        if not self.inline_markers_valid():
            self.arm_inline_prompt()
            return
        command_text = self.inline_input_text()
        cursor = QTextCursor(self.output_area.document())
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertText("\n")
        self.disarm_inline_prompt()
        self.input_line.setPlainText(command_text)
        self.execute_command()
        self.input_line.clear()
        self.arm_inline_prompt()

    def move_inline_cursor_into_input_region(self):
        cursor = self.output_area.textCursor()
        start = min(cursor.position(), cursor.anchor())
        if not self.inline_markers_valid() or start >= self._inline_input_cursor.position():
            return
        end_cursor = self.output_area.textCursor()
        end_cursor.movePosition(QTextCursor.MoveOperation.End)
        self.output_area.setTextCursor(end_cursor)

    def paste_into_inline_input(self):
        """Fügt die Zwischenablage in die Inline-Eingabe hinter dem Prompt ein."""
        if not (self.inline_mode_active() and self.inline_markers_valid()):
            return
        self.move_inline_cursor_into_input_region()
        clipboard_text = QApplication.clipboard().text()
        if not clipboard_text:
            return
        paste_cursor = self.output_area.textCursor()
        paste_cursor.insertText(clipboard_text, self.inline_input_char_format())
        self.output_area.moveCursor(QTextCursor.MoveOperation.End)
        self.output_area.ensureCursorVisible()

    def inline_selection_in_input_region(self):
        """True, wenn die aktuelle Auswahl vollständig in der Eingabe liegt."""
        if not (self.inline_mode_active() and self.inline_markers_valid()):
            return False
        cursor = self.output_area.textCursor()
        if not cursor.hasSelection():
            return False
        return min(cursor.position(), cursor.anchor()) >= self._inline_input_cursor.position()

    def cut_inline_selection(self):
        """Schneidet markierten Text aus der Inline-Eingabe aus.

        Nur Auswahlen innerhalb der Eingabezeile werden ausgeschnitten; die
        Ausgabe-Historie oberhalb des Prompts bleibt schreibgeschützt.
        """
        if not self.inline_selection_in_input_region():
            return
        cursor = self.output_area.textCursor()
        QApplication.clipboard().setText(cursor.selectedText().replace(chr(0x2029), "\n"))
        cursor.removeSelectedText()

    def handle_inline_terminal_key(self, event):
        """Tastenbehandlung im Reines-Terminal-Modus.

        Rückgabe True = Ereignis verbraucht/blockiert, False = normale
        QTextEdit-Verarbeitung (z.B. Zeicheneingabe am Dokumentende).
        Die Ausgabe-Historie oberhalb des Prompts bleibt schreibgeschützt.
        """
        output_area = self.output_area
        key = event.key()
        modifiers = event.modifiers()
        ctrl = bool(modifiers & Qt.KeyboardModifier.ControlModifier)

        if not self.inline_markers_valid():
            self.arm_inline_prompt()
            if not self.inline_markers_valid():
                return True

        # sudo/ssh/passphrase: niemals die normale QTextEdit-Eingabe benutzen,
        # denn diese würde das Geheimnis als Klartext in das Dokument schreiben.
        if self._handle_password_key_event(event):
            return True

        input_start = self._inline_input_cursor.position()
        cursor = output_area.textCursor()
        selection_start = min(cursor.position(), cursor.anchor())

        if ctrl and key == Qt.Key.Key_C:
            if cursor.hasSelection():
                output_area.copy()
            else:
                self.interrupt_current_command()
            return True
        if ctrl and key == Qt.Key.Key_V:
            self.paste_into_inline_input()
            return True
        if ctrl and key == Qt.Key.Key_X:
            self.cut_inline_selection()
            return True
        if ctrl and key == Qt.Key.Key_L:
            self.clear_terminal_output()
            return True
        if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.submit_inline_command()
            return True
        if key == Qt.Key.Key_Up and not ctrl:
            self.show_previous_command()
            return True
        if key == Qt.Key.Key_Down and not ctrl:
            self.show_next_command()
            return True
        if key == Qt.Key.Key_Home and not ctrl:
            move_mode = (
                QTextCursor.MoveMode.KeepAnchor
                if modifiers & Qt.KeyboardModifier.ShiftModifier
                else QTextCursor.MoveMode.MoveAnchor
            )
            home_cursor = output_area.textCursor()
            home_cursor.setPosition(input_start, move_mode)
            output_area.setTextCursor(home_cursor)
            return True
        if key == Qt.Key.Key_Backspace:
            if cursor.hasSelection():
                return selection_start < input_start
            return cursor.position() <= input_start
        if key == Qt.Key.Key_Delete:
            return selection_start < input_start
        text = event.text()
        if text and text.isprintable():
            if selection_start < input_start:
                self.move_inline_cursor_into_input_region()
            output_area.setCurrentCharFormat(self.inline_input_char_format())
            return False
        return False

    def clear_terminal_output(self):
        """Ausgabe leeren; im Reines-Terminal-Modus mit frischem Prompt."""
        was_inline = self.inline_mode_active() and self.inline_markers_valid()
        self.disarm_inline_prompt()
        self.output_area.clear()
        if was_inline or self.inline_mode_active():
            self.arm_inline_prompt()

    def set_pure_terminal_mode(self, enabled, focus=True, save=True):
        enabled = bool(enabled)
        if enabled == self.inline_mode_active():
            return
        self.pure_terminal_mode = enabled
        if enabled:
            pending = self.input_line.toPlainText()
            self.input_prompt_label.hide()
            self.input_line.hide()
            self.execute_button.hide()
            self.input_line.setFocusProxy(self.output_area)
            self.output_area.setReadOnly(False)
            self.arm_inline_prompt()
            if pending.strip():
                self.set_inline_input_text(pending)
                self.input_line.clear()
            if focus:
                self.output_area.setFocus()
        else:
            pending = self.inline_input_text()
            self.remove_inline_prompt_from_output()
            self.disarm_inline_prompt()
            self.output_area.setReadOnly(True)
            self.input_line.setFocusProxy(None)
            self.input_prompt_label.show()
            self.input_line.show()
            self.execute_button.show()
            if pending.strip():
                self.input_line.setPlainText(pending)
                self.input_line.moveCursor(QTextCursor.MoveOperation.End)
            if focus:
                self.input_line.setFocus()
        if save:
            try:
                self.window.save_settings()
            except Exception:
                pass

    def toggle_pure_terminal_mode(self):
        self.set_pure_terminal_mode(not self.inline_mode_active())

    def pending_command_text(self):
        if self.inline_mode_active() and self.inline_markers_valid():
            return self.inline_input_text()
        return self.input_line.toPlainText()

    def set_pending_command_text(self, text):
        if self.inline_mode_active() and self.inline_markers_valid():
            self.set_inline_input_text(text)
        else:
            self.input_line.setPlainText(text)
            self.input_line.moveCursor(QTextCursor.MoveOperation.End)

    def compact_display_path(self, path_text):
        text = str(path_text or "").strip()
        if not text:
            return ""
        try:
            path = Path(text).expanduser()
            home = Path.home().resolve()
            try:
                resolved = path.resolve()
            except OSError:
                resolved = path
            try:
                rel = resolved.relative_to(home)
                return "~" if not str(rel) else "~/" + str(rel)
            except ValueError:
                return str(resolved)
        except OSError:
            return text

    def terminal_user_host_label(self):
        try:
            user = getpass.getuser()
        except Exception:
            user = os.environ.get("USER") or os.environ.get("USERNAME") or "user"
        try:
            host = socket.gethostname().split(".", 1)[0]
        except Exception:
            host = os.environ.get("HOSTNAME") or "host"
        return f"{user}@{host}"

    def active_venv_label(self):
        venv_text = str(getattr(self, "venv_path", "") or "").strip()
        if venv_text:
            try:
                return Path(venv_text).name or "venv"
            except OSError:
                return "venv"
        # Nach einem bewussten "deactivate" (oder wenn die Shell VIRTUAL_ENV
        # leer meldet) darf keine der Ersatzquellen unten das Praefix wieder
        # herbeizaubern: der Restore-Befehl und alte Ausgabezeilen enthalten
        # das ".venv" naemlich weiterhin.
        if getattr(self, "_venv_deactivated", False):
            return ""
        restore = str(getattr(self, "restore_command", "") or "")
        if re.search(r"(?:^|[\\/\s])\.venv(?:[\\/\s]|$)", restore):
            return ".venv"
        if re.search(r"(?:^|[\\/\s])venv(?:[\\/\s]|$)", restore):
            return "venv"
        output = ""
        area = getattr(self, "output_area", None)
        if area is not None:
            try:
                output = area.toPlainText()
            except Exception:
                output = ""
        match = re.search(r"\(([^()\s]+venv[^()\s]*)\)", output, re.IGNORECASE)
        return match.group(1) if match else ""

    def input_prompt_text(self):
        directory = str(getattr(self, "current_working_directory", "") or "").strip()
        path_label = self.compact_display_path(directory) if directory else "ShellDeck"
        prefix = ""
        venv_name = self.active_venv_label()
        if venv_name:
            prefix = f"({venv_name}) "
        return f"{prefix}{self.terminal_user_host_label()}: {path_label} $"

    def update_input_prompt_label(self):
        prompt = getattr(self, "input_prompt_label", None)
        if prompt is not None:
            full_path = str(getattr(self, "current_working_directory", "") or "")
            if getattr(self, "password_prompt_active", False):
                prompt_text = translate("terminal_ui.pass_expected", getattr(getattr(self, "window", None), "ui_language", "de"))
                tooltip = translate("terminal_ui.pass_raw", getattr(getattr(self, "window", None), "ui_language", "de"))
            elif getattr(self, "interaction_prompt_active", False):
                question = str(getattr(self, "_interaction_prompt_text", "") or "").strip()
                if question:
                    prompt_text = translate("terminal_ui.answer_expected", getattr(getattr(self, "window", None), "ui_language", "de")).format(question=question)
                    tooltip = question
                else:
                    prompt_text = translate("terminal_ui.answer_process", getattr(getattr(self, "window", None), "ui_language", "de"))
                    tooltip = translate("terminal_ui.raw_next", getattr(getattr(self, "window", None), "ui_language", "de"))
            elif self.command_appears_to_be_running():
                prompt_text = translate("terminal_ui.process_active", getattr(getattr(self, "window", None), "ui_language", "de"))
                tooltip = translate("terminal_ui.process_tip", getattr(getattr(self, "window", None), "ui_language", "de"))
            else:
                prompt_text = self.input_prompt_text()
                tooltip = full_path
            prompt.setText(prompt_text)
            prompt.setToolTip(tooltip)
            try:
                prompt.setCursorPosition(0)
            except Exception:
                pass
        # Im Reines-Terminal-Modus auch den gepinnten Inline-Prompt
        # aktualisieren (cwd/venv/Passwortmodus).
        self.refresh_inline_prompt()

    def shell_command_words(self, command):
        text = str(command or "").strip()
        if not text:
            return []
        try:
            return shlex.split(text, posix=(sys.platform != "win32"))
        except ValueError:
            return text.split()

    def translate_cross_platform_command(self, command):
        """Translate common commands between Windows and POSIX shells.

        ShellDeck keeps the user's intent portable: commands like ``cls`` should
        clear the screen on Linux too, while ``clear`` should work in CMD. This
        is intentionally conservative and only maps small, unambiguous shell
        conveniences.
        """
        text = str(command or "").strip()
        if not text or "\n" in text or "\r" in text:
            return text
        words = self.shell_command_words(text)
        if not words:
            return text
        first = str(words[0] or "").lower()
        lower_shell = str(self.shell_type or "").lower()
        if lower_shell == "shelldeck" and first == "cls":
            return "clear"
        if sys.platform != "win32" and lower_shell in {"bash", "zsh", "fish", "sh"}:
            if first == "cls":
                return "clear"
            if first == "dir":
                rest = words[1:]
                if rest:
                    return "ls -la " + " ".join(shlex.quote(str(item)) for item in rest)
                return "ls -la"
        if sys.platform == "win32" and lower_shell == "cmd" and first == "clear":
            return "cls"
        return text

    def run_startup_command(self, command_text):
        for command in self.command_sequence_from_text(command_text, include_prefix=False):
            translated = self.translate_cross_platform_command(command)
            if command_targets_shelldeck(translated):
                self.output_area.append(
                    "\n[" + translate("startup.self_skipped", getattr(getattr(self, "window", None), "ui_language", "de")).format(command=translated) + "]\n"
                )
                continue
            if translated.lower() in {"cls", "clear"} and not self.process_uses_pty_engine():
                self.output_area.clear()
                self._awaiting_command_completion = False
                if getattr(self, "interaction_prompt_active", False):
                    self.reset_interaction_prompt_mode()
                self.update_input_prompt_label()
                continue
            if self.process.state() == QProcess.ProcessState.Running:
                self.update_working_context_from_shell_command(translated)
                self.write_shell_command(translated)

    def update_working_directory_from_cd_command(self, command):
        text = str(command or "").strip()
        if not text:
            return False
        try:
            parts = shlex.split(text, posix=(sys.platform != "win32"))
        except ValueError:
            parts = text.split()
        if not parts or str(parts[0]).lower() not in {"cd", "chdir"}:
            return False
        if len(parts) == 1:
            target = str(Path.home())
        else:
            target = str(parts[1]).strip()
        if not target:
            target = str(Path.home())
        try:
            if target == "-":
                return False
            candidate = Path(target).expanduser()
            if not candidate.is_absolute():
                candidate = Path(self.current_working_directory or Path.cwd()) / candidate
            candidate = candidate.resolve()
            if candidate.exists() and candidate.is_dir():
                self.current_working_directory = str(candidate)
                self.update_input_prompt_label()
                return True
        except OSError:
            return False
        return False

    def command_deactivates_venv(self, command):
        """True für Befehle, die eine aktive venv verlassen."""
        text = str(command or "").strip()
        if not text:
            return False
        try:
            parts = shlex.split(text, posix=(sys.platform != "win32"))
        except ValueError:
            parts = text.split()
        if not parts:
            return False
        first = Path(str(parts[0]).strip("\"'")).name.lower()
        return first in {"deactivate", "deactivate.bat", "deactivate.ps1"}

    def update_venv_path_from_activation_command(self, command):
        text = str(command or "").strip()
        if self.command_deactivates_venv(text):
            # "deactivate" ist keine Aktivierung, muss die Anzeige aber
            # zuruecksetzen. Ohne das Merkmal _venv_deactivated holte
            # active_venv_label() das "(.venv)" gleich wieder aus dem
            # gespeicherten Restore-Befehl oder aus alten Ausgabezeilen.
            self.venv_path = ""
            self._venv_deactivated = True
            self._shell_venv_badge = ""
            self.update_input_prompt_label()
            self.refresh_shell_tab_title()
            return True
        if not self.command_looks_like_venv_activation(text):
            return False
        try:
            parts = shlex.split(text, posix=(sys.platform != "win32"))
        except ValueError:
            parts = text.split()
        if not parts:
            return False

        script_text = ""
        if str(parts[0]).lower() in {"source", "."} and len(parts) >= 2:
            script_text = str(parts[1])
        elif "activate" in str(parts[0]).lower():
            script_text = str(parts[0])
        if len(script_text) >= 2 and script_text[0] == script_text[-1] and script_text[0] in {"'", '"'}:
            script_text = script_text[1:-1]
        if not script_text:
            return False

        try:
            script_path = Path(script_text).expanduser()
            if not script_path.is_absolute():
                script_path = Path(self.current_working_directory or Path.cwd()) / script_path
            script_path = script_path.resolve()
            if script_path.name.startswith("activate"):
                venv_dir = script_path.parent.parent
                if venv_dir.exists() and venv_dir.is_dir():
                    self.venv_path = str(venv_dir)
                    self._venv_deactivated = False
                    self._shell_venv_badge = venv_dir.name or "venv"
                    project_dir = venv_dir.parent
                    if project_dir.exists() and project_dir.is_dir():
                        self.current_working_directory = str(project_dir)
                    self.update_input_prompt_label()
                    self.refresh_shell_tab_title()
                    return True
        except OSError:
            return False
        return False

    def split_shell_commands_for_context(self, command):
        text = str(command or "").replace("\r\n", "\n").replace("\r", "\n")
        result = []
        for line in text.split("\n"):
            # Fuer den Kontext (Arbeitsordner, venv) zaehlen auch Verkettungen
            # mit && und ||: "mkdir -p x && cd x" wechselt den Ordner genauso.
            for part in split_shell_command_parts(line, extra_separators=("&&", "||")):
                clean = part.strip()
                if clean:
                    result.append(clean)
        return result

    def update_working_context_from_shell_command(self, command):
        changed = False
        for part in self.split_shell_commands_for_context(command):
            if self.update_working_directory_from_cd_command(part):
                changed = True
                continue
            if self.update_venv_path_from_activation_command(part):
                changed = True
        if changed:
            self.update_input_prompt_label()
        return changed

    def shell_supports_context_probe(self):
        shell_type = str(self.shell_type or "").lower()
        if shell_type == "shelldeck":
            # The Rust shell implements printf and exposes PWD, including on Windows.
            return True
        if sys.platform == "win32":
            return False
        return shell_type in {"bash", "zsh", "sh", "fish"}

    def shell_context_probe_command(self):
        # Die Ausgabe wird in consume_shell_context_markers() sofort wieder
        # aus dem Terminaltext entfernt. Sie dient nur dazu, den echten
        # Arbeitsordner nach cd/pushd/popd exakt von der laufenden Shell zu lesen.
        return "printf '__SHELLDECK_CONTEXT__%s\\t%s\\n' \"$PWD\" \"$VIRTUAL_ENV\""

    def shell_command_needs_context_probe(self, command_text):
        """Return True only for commands where a post-command cwd probe is useful.

        A probe is an extra line sent to the live shell. For commands that ask
        questions (rm -i, apt, git clean, overwrite prompts, etc.) that extra
        line can accidentally become the answer to the prompt. Therefore
        ShellDeck only appends the probe for shell-state commands where it is
        needed to keep the displayed working directory/venv in sync.
        """
        text = str(command_text or "").replace("\r\n", "\n").replace("\r", "\n")
        if not text.strip():
            return False
        for part in self.split_shell_commands_for_context(text):
            lowered = part.strip().lower()
            if not lowered:
                continue
            first = lowered.split(None, 1)[0]
            if first in {"cd", "chdir", "pushd", "popd", "deactivate"}:
                return True
            if first in {"source", "."}:
                return True
            if self.command_looks_like_venv_activation(part):
                return True
        return False

    def append_shell_context_probe(self, command_text):
        text = str(command_text or "").replace("\r\n", "\n").replace("\r", "\n")
        if not text.strip() or not self.shell_supports_context_probe():
            return text
        if "__SHELLDECK_CONTEXT__" in text:
            return text
        if not self.shell_command_needs_context_probe(text):
            return text
        # Für interaktive Clients ist der Probe-Befehl unerwünscht, weil er dort
        # als Eingabe beim Client landen könnte. Diese Fälle werden normalerweise
        # vor write_shell_command() abgefangen; die Prüfung bleibt als Schutz.
        first_line = text.strip().splitlines()[0] if text.strip() else ""
        if self.detect_client_mode_name(first_line):
            return text
        return text.rstrip("\n") + "\n" + self.shell_context_probe_command() + "\n"

    def consume_shell_context_markers(self, text):
        marker = "__SHELLDECK_CONTEXT__"
        value = str(text or "")
        if marker not in value:
            return value

        kept = []
        changed = False
        for line in value.splitlines(True):
            body = line.rstrip("\r\n")
            if marker not in body:
                kept.append(line)
                continue
            payload = body.split(marker, 1)[1]
            # Die Marker-Zeile kann zwischen zwei Lesevorgaengen zerrissen
            # ankommen. Nur eine abgeschlossene Zeile mit Tabulator enthaelt
            # wirklich beide Werte; alles andere wird nur ausgeblendet, darf
            # aber den Zustand nicht veraendern — sonst gilt eine aktive venv
            # faelschlich als deaktiviert.
            marker_line_complete = line != body and "\t" in payload
            if not marker_line_complete:
                changed = True
                continue
            parts = payload.split("\t", 1)
            pwd = parts[0].strip() if parts else ""
            venv = parts[1].strip() if len(parts) > 1 else ""
            try:
                if pwd:
                    candidate = Path(pwd).expanduser().resolve()
                    if candidate.exists() and candidate.is_dir():
                        self.current_working_directory = str(candidate)
                        changed = True
                if venv:
                    venv_path = Path(venv).expanduser().resolve()
                    if venv_path.exists() and venv_path.is_dir():
                        self.venv_path = str(venv_path)
                        self._venv_deactivated = False
                        self._shell_venv_badge = venv_path.name or "venv"
                        changed = True
                else:
                    # Eine leere VIRTUAL_ENV-Marke bedeutet: Die Shell hat keine
                    # aktive venv mehr. Der Restore-Befehl bleibt erhalten, aber
                    # die Statusanzeige soll dann kein (.venv) vortäuschen.
                    # Die Shell ist hier die verbindliche Quelle, deshalb wird
                    # auch die Ersatz-Erkennung in active_venv_label() gesperrt.
                    if not getattr(self, "_venv_deactivated", False) or str(getattr(self, "venv_path", "") or ""):
                        changed = True
                    self.venv_path = ""
                    self._venv_deactivated = True
                    if self._shell_venv_badge:
                        self._shell_venv_badge = ""
                        changed = True
            except OSError:
                pass
        if changed:
            QTimer.singleShot(0, self.update_input_prompt_label)
            QTimer.singleShot(0, self.refresh_shell_tab_title)
        return "".join(kept)

    def refresh_shell_tab_title(self):
        update_title = getattr(self.window, "update_tab_title", None)
        if callable(update_title):
            try:
                update_title(self)
            except Exception:
                pass

    def parse_shelldeck_prompt_context(self, prompt_text):
        """Return the real cwd and optional venv label from ShellDeck's prompt."""
        prompt = str(prompt_text or "").rstrip()
        if not prompt.endswith(" >"):
            return None
        displayed = prompt[:-2].rstrip()
        venv_label = ""
        if displayed.startswith("[venv: "):
            closing = displayed.find("] ")
            if closing <= len("[venv: "):
                return None
            venv_label = displayed[len("[venv: "):closing].strip()
            displayed = displayed[closing + 2:].strip()
            if not venv_label:
                return None
        elif displayed.startswith("("):
            closing = displayed.find(") ")
            if closing > 1:
                venv_label = displayed[1:closing].strip()
                displayed = displayed[closing + 2:].strip()
        if not displayed or not os.path.isabs(displayed):
            return None
        try:
            directory = Path(displayed).expanduser().resolve()
            if not directory.exists() or not directory.is_dir():
                return None
        except (OSError, RuntimeError, ValueError):
            return None
        return str(directory), venv_label

    def sync_shelldeck_context_from_prompt(self, prompt_text):
        """Use ShellDeck's exact prompt as the authority for cwd and venv state."""
        if str(getattr(self, "shell_type", "") or "").lower() != "shelldeck":
            return False
        context = self.parse_shelldeck_prompt_context(prompt_text)
        if context is None:
            return False
        directory, venv_label = context
        changed = False
        if directory != str(getattr(self, "current_working_directory", "") or ""):
            self.current_working_directory = directory
            changed = True
        old_badge = str(getattr(self, "_shell_venv_badge", "") or "")
        if old_badge != venv_label:
            self._shell_venv_badge = venv_label
            changed = True
            self.refresh_shell_tab_title()
        if venv_label:
            self._venv_deactivated = False
            if not str(getattr(self, "venv_path", "") or ""):
                candidate = Path(directory) / venv_label
                try:
                    if candidate.is_dir():
                        self.venv_path = str(candidate.resolve())
                        changed = True
                except (OSError, RuntimeError, ValueError):
                    pass
        elif old_badge or str(getattr(self, "venv_path", "") or ""):
            self.venv_path = ""
            self._venv_deactivated = True
            changed = True
        if changed:
            self.update_input_prompt_label()
        return True

    def sync_shelldeck_context_from_terminal_text(self, text):
        """Track prompts in classic output mode, where no VT grid is active."""
        if (str(getattr(self, "shell_type", "") or "").lower() != "shelldeck"
                or getattr(self, "real_terminal_active", False)):
            return False
        combined = str(getattr(self, "_shelldeck_prompt_text_tail", "") or "") + str(text or "")
        lines = combined.splitlines()
        for line in reversed(lines):
            if self.sync_shelldeck_context_from_prompt(line):
                self._shelldeck_prompt_text_tail = ""
                return True
        if combined and not combined.endswith(("\n", "\r")):
            self._shelldeck_prompt_text_tail = combined.splitlines()[-1][-4096:]
        else:
            self._shelldeck_prompt_text_tail = ""
        return False

    def sync_shelldeck_venv_badge_from_terminal_prompt(self):
        """Read the live VT prompt so direct input updates cwd and venv state."""
        if str(getattr(self, "shell_type", "") or "").lower() != "shelldeck":
            return False
        grid = getattr(self, "terminal_grid", None)
        model = getattr(grid, "_model", None)
        if model is None:
            return False
        try:
            if model.screen.alternate_active:
                return False
            cursor = model.cursor
            if cursor.get("hidden", False):
                return False
            row, column = int(cursor["y"]), int(cursor["x"])
            if not (0 <= row < model.rows and 0 <= column <= model.cols):
                return False
            # The cursor's column is a cell coordinate, not a Unicode string
            # index. Read just that row, including wide character cells.
            cells = model.screen.buffer[row]
            prefix = "".join(getattr(cells.get(x), "data", " ") for x in range(column))
            suffix = "".join(getattr(cells.get(x), "data", " ") for x in range(column, model.cols))
            if suffix.strip():
                return False
            return self.sync_shelldeck_context_from_prompt(prefix.rstrip())
        except (AttributeError, TypeError, ValueError, IndexError):
            return False

    def normalize_start_directory(self, directory):
        text = str(directory or "").strip().strip('"')
        if not text:
            return ""
        try:
            path = Path(text).expanduser()
            if path.exists() and path.is_dir():
                return str(path)
        except OSError:
            pass
        return ""

    def normalize_venv_path(self, value):
        text = str(value or "").strip().strip('"')
        if not text:
            return ""
        try:
            path = Path(text).expanduser()
            if path.exists() and path.is_dir():
                return str(path)
        except OSError:
            pass
        return ""

    def path_is_same_or_child(self, path, parent):
        try:
            candidate = Path(path).resolve()
            base = Path(parent).resolve()
            return candidate == base or base in candidate.parents
        except OSError:
            return False

    def local_project_venv_path(self, directory=None):
        base_text = str(directory or self.refresh_current_working_directory() or "").strip()
        if not base_text:
            return ""
        try:
            base = Path(base_text)
        except OSError:
            return ""
        for candidate in (base / ".venv", base / "venv"):
            if candidate.exists() and candidate.is_dir():
                return str(candidate)
        return ""

    def inherited_venv_path_for_directory(self, directory=None):
        env_path = self.normalize_venv_path(os.environ.get("VIRTUAL_ENV", ""))
        if not env_path:
            return ""
        base_text = str(directory or self.refresh_current_working_directory() or "").strip()
        if not base_text:
            return env_path
        try:
            project_root = Path(env_path).resolve().parent
            if self.path_is_same_or_child(base_text, project_root):
                return env_path
        except OSError:
            return ""
        return ""

    def restore_command_for_venv(self, venv_path, directory=None):
        venv_text = self.normalize_venv_path(venv_path)
        if not venv_text:
            return ""
        venv = Path(venv_text)
        shell = str(self.shell_type or "").lower()
        base_text = str(directory or self.refresh_current_working_directory() or "").strip()

        def relative_or_absolute(script_path, command_prefix=""):
            try:
                base = Path(base_text) if base_text else Path.cwd()
                rel = script_path.resolve().relative_to(base.resolve())
                text = str(rel).replace("/", "\\")
                if not text.startswith("."):
                    text = ".\\" + text
                return command_prefix + text
            except (OSError, ValueError):
                return command_prefix + str(script_path)

        def posix_activation_command(script_path):
            # POSIX-sh kennt kein "source". Bash/Zsh können es, aber "." ist
            # ebenfalls gültig und funktioniert auch in /bin/sh. Damit bleiben
            # Workspace-/Profil-Restore-Befehle auf Linux robust, egal ob der
            # Tab als Bash oder sh gestartet wurde.
            return relative_or_absolute(script_path, ". ").replace("\\", "/")

        def shelldeck_activation_command(script_path):
            # The Rust interpreter recognizes Python venv activation files and
            # applies PATH/VIRTUAL_ENV natively instead of parsing Bash syntax.
            try:
                base = Path(base_text) if base_text else Path.cwd()
                text = str(script_path.resolve().relative_to(base.resolve()))
                if not text.startswith((".", os.sep)):
                    text = "." + os.sep + text
            except (OSError, ValueError):
                text = str(script_path)
            return "source " + shlex.quote(text)

        if shell == "shelldeck":
            if sys.platform == "win32":
                candidates = (
                    venv / "Scripts" / "activate",
                    venv / "Scripts" / "activate.bat",
                    venv / "Scripts" / "Activate.ps1",
                )
            else:
                candidates = (
                    venv / "bin" / "activate",
                    venv / "bin" / "activate.fish",
                )
            for script in candidates:
                if script.exists():
                    return shelldeck_activation_command(script)
            return ""

        if sys.platform == "win32" and shell in {"powershell", "pwsh"}:
            script = venv / "Scripts" / "Activate.ps1"
            if script.exists():
                return relative_or_absolute(script)
            script = venv / "Scripts" / "activate"
            if script.exists():
                return relative_or_absolute(script)
        elif sys.platform == "win32" and shell == "cmd":
            script = venv / "Scripts" / "activate.bat"
            if script.exists():
                return relative_or_absolute(script)
        elif shell == "fish":
            script = venv / "bin" / "activate.fish"
            if script.exists():
                return relative_or_absolute(script, "source ").replace("\\", "/")
        else:
            script = venv / "bin" / "activate"
            if script.exists():
                return posix_activation_command(script)
            script = venv / "Scripts" / "activate"
            if script.exists():
                return posix_activation_command(script)
        return ""

    def refresh_current_working_directory(self):
        directory = self.guess_current_directory()
        if directory:
            self.current_working_directory = directory
            self.update_input_prompt_label()
        return self.current_working_directory

    def qprocess_linux_descendant_pids(self):
        """Find children of this tab's QProcess shell, never the GUI process.

        A pipe is not a terminal: writing ETX to bash's stdin does not
        interrupt its foreground child. On Linux, send SIGINT to the shell's
        descendants instead. Do not signal the process group: bash may share
        the GUI's process group in QProcess mode.
        """
        process = getattr(self, "process", None)
        if not sys.platform.startswith("linux") or process is None:
            return []
        try:
            root_pid = int(process.processId())
        except (AttributeError, RuntimeError, TypeError, ValueError):
            return []
        if root_pid <= 0:
            return []
        found = []
        visited = {root_pid}
        pending = [root_pid]
        while pending and len(visited) < 256:
            pid = pending.pop(0)
            try:
                children = Path(f"/proc/{pid}/task/{pid}/children").read_text().split()
            except OSError:
                continue
            for item in children:
                try:
                    child = int(item)
                except ValueError:
                    continue
                if child > 0 and child not in visited:
                    visited.add(child)
                    pending.append(child)
                    found.append(child)
        return found

    def send_control_character(self, byte_value):
        panel = getattr(self, "command_editor", None)
        if panel is not None and panel.cancel_pending() and bytes(byte_value) != b"\x03":
            return False
        process = getattr(self, "process", None)
        if process is None or process.state() != QProcess.ProcessState.Running:
            self.window.show_status(translate("status.no_process", getattr(getattr(self, "window", None), "ui_language", "de")))
            return False
        if self.process_uses_pty_engine():
            result = process.write(byte_value)
            process.waitForBytesWritten(1000)
            return result is not None and result >= 0
        # QProcess uses pipes, not a controlling terminal. Terminal control
        # bytes such as ETX/SUSP/EOF are just input data there.
        if bytes(byte_value) == b"\x03" and sys.platform.startswith("linux"):
            import signal
            descendants = self.qprocess_linux_descendant_pids()
            interrupted = False
            for pid in reversed(descendants):
                try:
                    os.kill(pid, signal.SIGINT)
                    interrupted = True
                except (OSError, ProcessLookupError):
                    pass
            if interrupted:
                self.window.show_status(translate("status.sigint_sent", getattr(getattr(self, "window", None), "ui_language", "de")))
                return True
        self.window.show_status(
            translate("status.qprocess_signal", getattr(getattr(self, "window", None), "ui_language", "de"))
        )
        return False

    def send_return_key(self):
        """Send a plain Return/Enter to the currently running process.

        This is useful for prompts where the process expects an empty answer,
        a confirmation with the default choice, or the final blank line of an
        interactive command. It deliberately bypasses the lower input field and
        the normal command history/task path.
        """
        panel = getattr(self, "command_editor", None)
        if panel is not None and panel.cancel_pending():
            return
        if self.process and self.process.state() == QProcess.ProcessState.Running:
            self.process.write(b"\n")
            self.process.waitForBytesWritten(1000)
            try:
                self.window.show_status(translate("status.enter_sent", getattr(getattr(self, "window", None), "ui_language", "de")))
            except Exception:
                pass

    def active_history_text(self, clean=False):
        """Unified output access. PTY reads the retained VT model, not QTextEdit."""
        grid = getattr(self, "terminal_grid", None)
        if getattr(self, "real_terminal_active", False) and grid is not None:
            text = grid.transcript_text()
        else:
            text = self.output_area.toPlainText()
            pending = getattr(self, "_output_queue", [])
            if pending:
                text += "".join(str(item[0]) for item in pending if item)
        return self.window.clean_output_text(text) if clean else text

    def restart_shelldeck_with_vt_startup_trace(self):
        """Explicitly restart the *application* and capture the first PTY bytes.

        This is opt-in, not a global recorder. The new process waits until the
        old process has saved and closed its workspace before opening tabs.
        """
        if not callable(getattr(self.window, "close", None)):
            return False  # Standalone host is not a ShellDeck application.
        from shelldeck_i18n_dialogs import localized_question, localized_warning
        language = getattr(self.window, "ui_language", "de")
        answer = localized_question(self, translate("diag.restart_title", language),
                                    translate("diag.restart_consent", language), language,
                                    default_no=True, warning=True)
        if not answer:
            return False
        from shelldeck_vt_startup_capture_274 import (
            create_private_trace_directory, launch_diagnostic_restart,
        )
        try:
            # The restore order matches collect_tab_settings(), not the first
            # VT grid constructed. Capture the tab that initiated the restart.
            target_index = next(
                i for i, (_, _, tab) in enumerate(self.window.all_terminal_tabs())
                if tab is self
            )
        except (AttributeError, StopIteration, TypeError):
            localized_warning(self, translate("diag.startup_title", language),
                              translate("diag.tab_missing", language), language)
            return False
        try:
            directory = create_private_trace_directory()
            launch_diagnostic_restart(directory, target_index=target_index)
        except (OSError, ValueError) as exc:
            localized_warning(self, translate("diag.startup_title", language), translate("diag.restart_error", language).format(error=exc), language)
            return False
        # Defer closing until the context-menu Qt event has unwound. The new
        # process does not initialize Qt until this one has exited.
        QTimer.singleShot(0, self.window.close)
        return True

    def populate_vt_context_menu(self, menu):
        """Append shared history/search/export and tab actions to VT menu."""
        grid = self.terminal_grid
        language = getattr(self.window, "ui_language", "de")
        menu.addAction(translate("editor.title", language), self.open_command_editor)
        menu.addSeparator()
        menu.addAction(translate("vt.copy_all", language), grid.copy_all_output)
        menu.addAction(translate("vt.copy_clean", language),
                       lambda: self.copy_vt_text(clean=True, selected=True)).setEnabled(grid.has_selection())
        menu.addAction(translate("vt.copy_all_clean", language),
                       lambda: self.copy_vt_text(clean=True))
        menu.addAction(translate("vt.save_output", language), lambda: self.window.save_current_output("txt"))
        menu.addAction(translate("vt.save_markdown", language),
                       lambda: self.window.save_current_output("md"))
        menu.addSeparator()
        menu.addAction(translate("vt.find", language), self.show_output_search_dialog)
        menu.addAction(translate("vt.find_next", language), lambda: self.find_output_text(backward=False))
        menu.addAction(translate("vt.find_previous", language), lambda: self.find_output_text(backward=True))
        menu.addSeparator()
        menu.addAction(translate("file.new", language), self.window.new_tab)
        menu.addAction(translate("file.duplicate", language), self.window.duplicate_current_tab)
        menu.addAction(translate("file.rename", language), self.window.rename_current_tab)
        menu.addAction(translate("context.tab_folder", language), self.window.update_current_tab_directory)
        menu.addAction(translate("vt.palette", language), self.window.show_command_palette)
        menu.addAction(translate("file.close", language), self.window.close_current_tab)

    def copy_vt_text(self, clean=False, selected=False):
        grid = getattr(self, "terminal_grid", None)
        if grid is None:
            return
        text = grid.selected_text() if selected else grid.transcript_text()
        if clean:
            text = self.window.clean_output_text(text)
        if text:
            QApplication.clipboard().setText(text)

    def show_terminal_context_menu(self, pos):
        sender = self.sender()
        if not hasattr(sender, "mapToGlobal"):
            return

        menu = RightAlignedMenu(self)
        language = getattr(self.window, "ui_language", "de")
        apply_ui_direction(menu, language)

        menu.setToolTipsVisible(True)
        menu.addAction(translate("editor.title", language), self.open_command_editor)
        menu.addSeparator()
        if sender is self.output_area:
            copy_action = QAction(translate("classic.copy", language), menu)
            copy_action.setToolTip(translate("terminal.tip_copy_output", language))
            copy_action.setEnabled(bool(self.output_area.textCursor().hasSelection()))
            copy_action.triggered.connect(self.output_area.copy)
            menu.addAction(copy_action)

            if self.inline_mode_active():
                paste_action = QAction(translate("classic.paste", language), menu)
                paste_action.setToolTip(translate("terminal.tip_paste_inline", language))
                paste_action.setEnabled(bool(QApplication.clipboard().text()))
                paste_action.triggered.connect(self.paste_into_inline_input)
                menu.addAction(paste_action)

                cut_action = QAction(translate("classic.cut", language), menu)
                cut_action.setToolTip(translate("classic.tip_cut_protected", language))
                cut_action.setEnabled(self.inline_selection_in_input_region())
                cut_action.triggered.connect(self.cut_inline_selection)
                menu.addAction(cut_action)

            copy_all_action = QAction(translate("vt.copy_all", language), menu)
            copy_all_action.setToolTip(translate("terminal.tip_copy_all", language))
            copy_all_action.triggered.connect(self.copy_all_output)
            menu.addAction(copy_all_action)

            copy_plain_action = QAction(translate("vt.copy_clean", language), menu)
            copy_plain_action.setToolTip(translate("terminal.tip_copy_clean", language))
            copy_plain_action.setEnabled(bool(self.output_area.textCursor().hasSelection()))
            copy_plain_action.triggered.connect(self.copy_output_plain_text)
            menu.addAction(copy_plain_action)

            copy_all_plain_action = QAction(translate("vt.copy_all_clean", language), menu)
            copy_all_plain_action.setToolTip(translate("terminal.tip_copy_all_clean", language))
            copy_all_plain_action.triggered.connect(self.copy_all_output_plain_text)
            menu.addAction(copy_all_plain_action)

            clear_action = QAction(translate("classic.clear", language), menu)
            clear_action.setToolTip(translate("terminal.tip_clear", language))
            clear_action.triggered.connect(self.clear_terminal_output)
            menu.addAction(clear_action)

            save_output_action = QAction(translate("vt.save_output", language), menu)
            save_output_action.setToolTip(translate("terminal.tip_save_file", language))
            save_output_action.triggered.connect(self.window.save_current_output)
            menu.addAction(save_output_action)

            save_markdown_action = QAction(translate("vt.save_markdown", language), menu)
            save_markdown_action.setToolTip(translate("terminal.tip_save_markdown", language))
            save_markdown_action.triggered.connect(lambda: self.window.save_current_output("md"))
            menu.addAction(save_markdown_action)

            save_text_action = QAction(translate("classic.save_text", language), menu)
            save_text_action.setToolTip(translate("terminal.tip_save_text", language))
            save_text_action.triggered.connect(lambda: self.window.save_current_output("txt"))
            menu.addAction(save_text_action)

            if self.client_mode_kind == "ollama_api":
                save_ollama_md_action = QAction(translate("ai.markdown", language), menu)
                save_ollama_md_action.setToolTip(translate("terminal.tip_save_ollama", language))
                save_ollama_md_action.triggered.connect(self.window.save_current_ollama_chat_markdown)
                menu.addAction(save_ollama_md_action)

                stop_ollama_action = QAction(translate("ai.stop", language), menu)
                stop_ollama_action.setToolTip(translate("terminal.tip_stop_ollama", language))
                stop_ollama_action.setEnabled(self.ollama_worker is not None and self.ollama_worker.isRunning())
                stop_ollama_action.triggered.connect(self.window.stop_current_ollama_response)
                menu.addAction(stop_ollama_action)

                copy_last_code_action = QAction(translate("classic.copy_code", language), menu)
                copy_last_code_action.setToolTip(translate("terminal.tip_copy_code", language))
                copy_last_code_action.setEnabled(bool(self.last_ollama_code_blocks))
                copy_last_code_action.triggered.connect(self.copy_last_ollama_code_block)
                menu.addAction(copy_last_code_action)

            search_action = QAction(translate("classic.search", language), menu)
            search_action.setToolTip(translate("terminal.tip_search", language))
            search_action.setShortcut("Ctrl+F")
            search_action.triggered.connect(self.show_output_search_dialog)
            menu.addAction(search_action)

            find_next_action = QAction(translate("classic.next", language), menu)
            find_next_action.setToolTip(translate("terminal.tip_next", language))
            find_next_action.setShortcut("F3")
            find_next_action.setEnabled(bool(self.output_search_text))
            find_next_action.triggered.connect(lambda: self.find_output_text(backward=False))
            menu.addAction(find_next_action)

            find_previous_action = QAction(translate("classic.previous", language), menu)
            find_previous_action.setToolTip(translate("terminal.tip_previous", language))
            find_previous_action.setShortcut("Shift+F3")
            find_previous_action.setEnabled(bool(self.output_search_text))
            find_previous_action.triggered.connect(lambda: self.find_output_text(backward=True))
            menu.addAction(find_previous_action)

            menu.addSeparator()

        elif sender is self.input_line:
            copy_action = QAction(translate("classic.copy", language), menu)
            copy_action.setToolTip(translate("terminal.tip_copy_input", language))
            copy_action.setEnabled(bool(self.input_line.textCursor().hasSelection()))
            copy_action.triggered.connect(self.input_line.copy)
            menu.addAction(copy_action)

            paste_action = QAction(translate("classic.paste", language), menu)
            paste_action.setToolTip(translate("terminal.tip_paste_input", language))
            paste_action.triggered.connect(self.input_line.paste)
            menu.addAction(paste_action)

            paste_execute_action = QAction(translate("classic.paste_execute", language), menu)
            paste_execute_action.setToolTip(translate("classic.tip_paste_execute", language))
            paste_execute_action.triggered.connect(self.paste_and_execute_command)
            menu.addAction(paste_execute_action)

            cut_action = QAction(translate("classic.cut", language), menu)
            cut_action.setToolTip(translate("terminal.tip_cut_input", language))
            cut_action.setEnabled(bool(self.input_line.textCursor().hasSelection()))
            cut_action.triggered.connect(self.input_line.cut)
            menu.addAction(cut_action)

            select_all_action = QAction(translate("classic.select_all", language), menu)
            select_all_action.setToolTip(translate("terminal.tip_select_input", language))
            select_all_action.triggered.connect(self.input_line.selectAll)
            menu.addAction(select_all_action)

            attach_file_action = QAction(translate("file.attach", language), menu)
            attach_file_action.triggered.connect(self.window.attach_file_to_current_prompt)
            menu.addAction(attach_file_action)

            menu.addSeparator()

        new_tab_action = QAction(translate("file.new", language), menu)
        new_tab_action.triggered.connect(self.window.new_tab)
        menu.addAction(new_tab_action)

        duplicate_tab_action = QAction(translate("file.duplicate", language), menu)
        duplicate_tab_action.triggered.connect(self.window.duplicate_current_tab)
        menu.addAction(duplicate_tab_action)

        rename_tab_action = QAction(translate("file.rename", language), menu)
        rename_tab_action.triggered.connect(self.window.rename_current_tab)
        menu.addAction(rename_tab_action)

        command_palette_action = QAction(translate("vt.palette", language), menu)
        command_palette_action.setShortcut("Ctrl+Shift+P")
        command_palette_action.triggered.connect(self.window.show_command_palette)
        menu.addAction(command_palette_action)

        update_directory_action = QAction(translate("context.tab_folder", language), menu)
        update_directory_action.triggered.connect(self.window.update_current_tab_directory)
        menu.addAction(update_directory_action)

        if self.client_mode_active:
            stop_client_action = QAction(translate("classic.stop_client", language), menu)
            stop_client_action.triggered.connect(self.exit_client_mode)
            menu.addAction(stop_client_action)

        # Only offer a recovery action when the QProcess batch shell has died.
        if getattr(self, "_batch_shell_lost_state", False):
            recovery_action = QAction(translate("classic.recover", language), menu)
            recovery_action.setToolTip(translate("classic.tip_recover", language))
            recovery_action.triggered.connect(self.restart_lost_batch_shell)
            menu.addAction(recovery_action)

        close_tab_action = QAction(translate("file.close", language), menu)
        close_tab_action.triggered.connect(self.window.close_current_tab)
        menu.addAction(close_tab_action)

        signal_menu = menu.addMenu(translate("classic.signal", language))
        enter_action = signal_menu.addAction("Return/Enter")
        enter_action.setToolTip(translate("terminal.tip_send_enter", language))
        enter_action.triggered.connect(self.send_return_key)
        signal_menu.addSeparator()
        sigint_action = signal_menu.addAction(translate("status.control_key", language) + "+C (SIGINT)")
        sigint_action.triggered.connect(lambda: self.send_control_character(b"\x03"))
        sigtstp_action = signal_menu.addAction(translate("status.signal_pause", language))
        sigtstp_action.triggered.connect(lambda: self.send_control_character(b"\x1a"))
        eof_action = signal_menu.addAction(translate("status.control_key", language) + "+D (EOF)")
        eof_action.triggered.connect(lambda: self.send_control_character(b"\x04"))
        sigquit_action = signal_menu.addAction(translate("status.control_key", language) + "+\\ (SIGQUIT)")
        sigquit_action.triggered.connect(lambda: self.send_control_character(b"\x1c"))

        menu.addSeparator()
        pure_terminal_action = QAction(translate("classic.pure", language), menu)
        pure_terminal_action.setCheckable(True)
        pure_terminal_action.setChecked(self.inline_mode_active())
        pure_terminal_action.setToolTip(
            translate("terminal.tip_pure", language)
        )
        pure_terminal_action.triggered.connect(self.toggle_pure_terminal_mode)
        menu.addAction(pure_terminal_action)

        try:
            menu.exec(sender.mapToGlobal(pos))
        finally:
            menu.deleteLater()

    def show_output_search_dialog(self):
        from shelldeck_i18n_dialogs import localized_text_input
        text, ok = localized_text_input(
            self,
            translate("terminal_extra.search", getattr(getattr(self, "window", None), "ui_language", "de")),
            translate("terminal_extra.search_text", getattr(getattr(self, "window", None), "ui_language", "de")),
            getattr(getattr(self, "window", None), "ui_language", "de"),
            text=self.output_search_text,
        )
        if ok and text:
            self.output_search_text = text
            self.find_output_text(backward=False, restart=True)

    def find_output_text(self, backward=False, restart=False):
        query = str(self.output_search_text or "")
        if not query:
            self.show_output_search_dialog()
            return

        grid = getattr(self, "terminal_grid", None)
        if getattr(self, "real_terminal_active", False) and grid is not None:
            result = grid.find_transcript_text(query, backward=backward, restart=restart)
            self.window.statusBar().showMessage(
                translate("terminal_extra.match", getattr(getattr(self, "window", None), "ui_language", "de")).format(query=query) if result else translate("terminal_extra.no_match", getattr(getattr(self, "window", None), "ui_language", "de")).format(query=query)
            )
            return

        flags = QTextDocument.FindFlag.FindBackward if backward else QTextDocument.FindFlag(0)
        if restart:
            cursor = self.output_area.textCursor()
            cursor.movePosition(
                QTextCursor.MoveOperation.End if backward else QTextCursor.MoveOperation.Start
            )
            self.output_area.setTextCursor(cursor)

        if self.output_area.find(query, flags):
            self.window.statusBar().showMessage(translate("terminal_extra.match", getattr(getattr(self, "window", None), "ui_language", "de")).format(query=query))
            return

        cursor = self.output_area.textCursor()
        cursor.movePosition(
            QTextCursor.MoveOperation.End if backward else QTextCursor.MoveOperation.Start
        )
        self.output_area.setTextCursor(cursor)
        if self.output_area.find(query, flags):
            self.window.statusBar().showMessage(translate("terminal_extra.wrap_match", getattr(getattr(self, "window", None), "ui_language", "de")).format(query=query))
        else:
            self.window.statusBar().showMessage(translate("terminal_extra.no_match", getattr(getattr(self, "window", None), "ui_language", "de")).format(query=query))

    def selected_output_text(self):
        cursor = self.output_area.textCursor()
        return cursor.selectedText().replace("\u2029", "\n") if cursor.hasSelection() else ""

    def output_text_for_copy(self, selected_only=False):
        if selected_only:
            return self.selected_output_text()
        return self.output_area.toPlainText()

    def copy_all_output(self):
        self.output_area.selectAll()
        self.output_area.copy()

    def copy_output_plain_text(self):
        text = self.output_text_for_copy(selected_only=True)
        if not text:
            return
        QApplication.clipboard().setText(self.window.clean_output_text(text))
        self.window.show_status(translate("status.copied_selection", getattr(getattr(self, "window", None), "ui_language", "de")))

    def copy_all_output_plain_text(self):
        text = self.output_text_for_copy(selected_only=False)
        if not text:
            return
        QApplication.clipboard().setText(self.window.clean_output_text(text))
        self.window.show_status(translate("status.copied_all", getattr(getattr(self, "window", None), "ui_language", "de")))

    def paste_and_execute_command(self):
        text = QApplication.clipboard().text().strip()
        if not text:
            return
        self.input_line.setPlainText(text)
        self.input_line.moveCursor(QTextCursor.MoveOperation.End)
        self.execute_command()



    def sync_command_task_panel_visibility(self):
        """Enforce engine-specific visibility without altering saved QProcess UI preferences."""
        classic = not self.process_uses_pty_engine() and not bool(getattr(self, "real_terminal_active", False))
        visible = classic and bool(getattr(self, "command_task_panel_visible", True))
        header = getattr(self, "command_task_header", None)
        table = getattr(self, "command_task_list", None)
        if header is not None:
            header.setVisible(visible)
        if table is not None:
            table.setVisible(visible and bool(getattr(self, "command_task_panel_expanded", False)))

    def update_command_task_header_label(self):
        header = getattr(self, "command_task_header", None)
        if header is None:
            return
        expanded = bool(getattr(self, "command_task_panel_expanded", False))
        visible = bool(getattr(self, "command_task_panel_visible", True))
        count = 0
        task_table = getattr(self, "command_task_list", None)
        if task_table is not None:
            count = task_table.rowCount()
        arrow = "▾" if expanded else "▸"
        suffix = f" ({count})" if count else ""
        hidden_suffix = " — " + translate("terminal_ui.hidden", getattr(getattr(self, "window", None), "ui_language", "de")) if not visible else ""
        recent = translate("terminal_ui.recent", getattr(getattr(self, "window", None), "ui_language", "de"))
        header.setText(f"{arrow} {recent}{suffix}{hidden_suffix}")

    def set_command_task_panel_visible(self, visible, *, save=True):
        """Show or hide the complete last-command area for this tab."""
        self.command_task_panel_visible = bool(visible)
        header = getattr(self, "command_task_header", None)
        if header is not None:
            header.setVisible(self.command_task_panel_visible)
        task_table = getattr(self, "command_task_list", None)
        if task_table is not None:
            task_table.setVisible(self.command_task_panel_visible and self.command_task_panel_expanded)
            if self.command_task_panel_visible and self.command_task_panel_expanded:
                self.update_command_task_table_height()
            else:
                task_table.setMaximumHeight(0)
        self.update_command_task_header_label()
        self.sync_command_task_panel_visibility()
        if save:
            try:
                self.window.save_settings()
            except Exception:
                pass

    def toggle_command_task_panel_visible(self):
        self.set_command_task_panel_visible(not bool(getattr(self, "command_task_panel_visible", True)))

    def set_command_task_panel_expanded(self, expanded):
        self.command_task_panel_expanded = bool(expanded)
        if self.command_task_panel_expanded and not bool(getattr(self, "command_task_panel_visible", True)):
            self.command_task_panel_visible = True
        header = getattr(self, "command_task_header", None)
        if header is not None:
            header.setVisible(bool(getattr(self, "command_task_panel_visible", True)))
            if header.isChecked() != self.command_task_panel_expanded:
                header.setChecked(self.command_task_panel_expanded)
        task_table = getattr(self, "command_task_list", None)
        if task_table is not None:
            task_table.setVisible(bool(getattr(self, "command_task_panel_visible", True)) and self.command_task_panel_expanded)
            if bool(getattr(self, "command_task_panel_visible", True)) and self.command_task_panel_expanded:
                self.update_command_task_table_height()
            else:
                task_table.setMaximumHeight(0)
        self.update_command_task_header_label()
        self.sync_command_task_panel_visibility()

    def command_task_time_label(self, value=None):
        timestamp = float(value if value is not None else time.time())
        return time.strftime("%H:%M:%S", time.localtime(timestamp))

    def command_task_datetime_label(self, value=None):
        timestamp = float(value if value is not None else time.time())
        return time.strftime("%d.%m. %H:%M", time.localtime(timestamp))

    def command_task_duration_label(self, task):
        started = float(task.get("started_at") or time.time())
        ended = task.get("ended_at")
        reference = float(ended if ended is not None else time.time())
        duration = max(0.0, reference - started)
        if duration < 10:
            return f"{duration:.1f}s"
        return f"{duration:.0f}s"

    def trim_command_task_text(self, value, limit=4000):
        text = self.window.clean_output_text(str(value or "")) if hasattr(self.window, "clean_output_text") else str(value or "")
        text = text.strip()
        if len(text) <= limit:
            return text
        return text[-limit:].lstrip()

    def command_task_status_icon(self, status):
        text = str(status or "").lower()
        if text == "läuft":
            return "▶"
        if text == "erfolgreich":
            return "✓"
        if text == "fehler":
            return "✗"
        return "?"

    def command_task_command_label(self, task, limit=140):
        command = str(task.get("original_command") or task.get("sent_command") or "").replace("\n", " ⏎ ")
        if len(command) > int(limit):
            command = command[: int(limit) - 1].rstrip() + "…"
        return command

    def command_task_table_values(self, task):
        cwd = self.compact_display_path(task.get("working_directory", ""))
        if task.get("pre_commands"):
            language = getattr(getattr(self, "window", None), "ui_language", "de")
            marker = translate("task_detail.with_pre", language)
            cwd = f"{cwd} | {marker}" if cwd else marker
        return [
            self.command_task_status_icon(task.get("status")),
            self.command_task_command_label(task),
            self.command_task_datetime_label(task.get("started_at")),
            self.command_task_duration_label(task),
            cwd,
        ]

    def command_task_row(self, task):
        if not task:
            return -1
        task_table = getattr(self, "command_task_list", None)
        if task_table is None:
            return -1
        item = task.get("item")
        if item is not None:
            try:
                row = item.row()
                if row >= 0 and row < task_table.rowCount():
                    return row
            except RuntimeError:
                pass
        for row in range(task_table.rowCount()):
            for column in range(task_table.columnCount()):
                cell = task_table.item(row, column)
                if cell is not None and cell.data(Qt.ItemDataRole.UserRole) is task:
                    return row
        return -1

    def _command_task_detail_lines(self, task):
        """Localized display only; never rewrite persisted status or command data."""
        language = getattr(getattr(self, "window", None), "ui_language", "de")
        status = task.get("status", "unbekannt")
        status_labels = {
            "läuft": translate("hist.running", language),
            "erfolgreich": translate("hist.success", language),
            "fehler": translate("hist.error", language),
            "abgebrochen": translate("hist.cancelled", language),
            "unbekannt": translate("hist.unknown", language),
        }
        lines = [
            f"{translate('hist.status', language)}: {status_labels.get(str(status).casefold(), status)}",
            f"{translate('task_detail.original', language)}: {task.get('original_command', '')}",
            f"{translate('task_detail.sent', language)}: {task.get('sent_command', '')}",
            f"{translate('task_detail.start', language)}: {self.command_task_time_label(task.get('started_at'))}",
            f"{translate('profile_dialog.folder', language)} {task.get('working_directory', '')}",
            f"{translate('hist.shell', language)}: {task.get('shell_type', '')}",
            f"{translate('profile_dialog.engine', language)} {task.get('terminal_engine', '')}",
        ]
        if task.get("pre_commands"):
            lines.append(f"{translate('qc.pre_label', language)} {task.get('pre_commands')}")
        if task.get("ended_at"):
            lines.append(f"{translate('task_detail.end', language)}: {self.command_task_time_label(task.get('ended_at'))}")
        return lines

    def command_task_tooltip_text(self, task):
        language = getattr(getattr(self, "window", None), "ui_language", "de")
        tooltip = self._command_task_detail_lines(task)
        if task.get("exit_code") is not None:
            tooltip.append(f"{translate('hist.exit', language)}: {task.get('exit_code')}")
        if task.get("stderr"):
            tooltip.append("\n" + translate("task_detail.stderr", language) + ":\n" + str(task.get("stderr")))
        elif task.get("stdout"):
            tooltip.append("\n" + translate("task_detail.stdout", language) + ":\n" + str(task.get("stdout")))
        return "\n".join(tooltip)

    def update_command_task_item(self, task):
        task_table = getattr(self, "command_task_list", None)
        if task_table is None:
            return
        row = self.command_task_row(task)
        if row < 0:
            return
        values = self.command_task_table_values(task)
        tooltip = self.command_task_tooltip_text(task)
        for column, value in enumerate(values):
            item = task_table.item(row, column)
            if item is None:
                item = QTableWidgetItem()
                task_table.setItem(row, column, item)
            item.setText(str(value))
            item.setToolTip(tooltip)
            item.setData(Qt.ItemDataRole.UserRole, task)
        task["item"] = task_table.item(row, 0)


    def update_command_task_table_height(self):
        """Begrenzt die Leiste "Letzte Befehle" auf 10 sichtbare Zeilen.

        Wird die Leiste ein- und wieder ausgeklappt, setzten
        set_command_task_panel_visible() und set_command_task_panel_expanded()
        die Hoehe zuvor fest auf 150 Pixel zurueck — das reichte nur fuer rund
        vier Zeilen. Beide Wege rufen jetzt diese Funktion auf.

        Die Kopfzeile meldet ihre Hoehe erst nach dem ersten Layout-Durchlauf
        sinnvoll; deshalb dient sizeHint() als Rueckfallwert.
        """
        table = getattr(self, "command_task_list", None)
        if table is None:
            return
        header = table.horizontalHeader()
        row_height = table.verticalHeader().defaultSectionSize()
        header_height = max(header.height(), header.sizeHint().height())
        table.setMaximumHeight(header_height + row_height * 10 + 2)

    def persistent_task_to_live_task(self, entry):
        started = entry.get("started_at")
        try:
            from datetime import datetime
            started_value = datetime.fromisoformat(str(started or "")).timestamp()
        except (TypeError, ValueError):
            started_value = float(started or 0) if isinstance(started, (int, float)) else 0.0
        return {
            "original_command": str(entry.get("command") or entry.get("sent_command") or ""),
            "sent_command": str(entry.get("sent_command") or ""),
            "pre_commands": str(entry.get("pre_commands") or ""),
            "started_at": started_value,
            "ended_at": started_value + (float(entry.get("duration_ms") or 0) / 1000.0),
            "duration": float(entry.get("duration_ms") or 0) / 1000.0,
            "working_directory": str(entry.get("working_directory") or ""),
            "shell_type": str(entry.get("shell_type") or ""),
            "terminal_engine": "",
            "exit_code": entry.get("exit_code"),
            "status": str(entry.get("status") or ""),
            "stdout": "",
            "stderr": "",
            "item": None,
            "persistent_entry": entry,
        }

    def load_persistent_command_tasks(self, entries):
        if getattr(self, "active_command_task", None) is not None:
            return
        table = getattr(self, "command_task_list", None)
        if table is None:
            return
        self.command_tasks = []
        table.setRowCount(0)
        for entry in list(entries or [])[-80:][::-1]:
            task = self.persistent_task_to_live_task(entry)
            row = table.rowCount()
            table.insertRow(row)
            for column in range(table.columnCount()):
                item = QTableWidgetItem()
                item.setData(Qt.ItemDataRole.UserRole, task)
                table.setItem(row, column, item)
            task["item"] = table.item(row, 0)
            self.command_tasks.append(task)
            self.update_command_task_item(task)
        self.update_command_task_header_label()

    def start_command_task(self, original_command, sent_command, pre_commands=""):
        # Falls ShellDeck ausnahmsweise schon einen laufenden Task hat, wird er
        # bewusst als unbekannt abgeschlossen. So hängt die UI nie dauerhaft auf
        # "läuft", wenn eine Prompt-Erkennung nicht möglich war.
        if self.active_command_task is not None and self.active_command_task.get("status") == "läuft":
            self.finish_active_command_task(status="unbekannt")

        task = {
            "original_command": str(original_command or "").strip(),
            "sent_command": str(sent_command or "").strip(),
            "pre_commands": str(pre_commands or "").strip(),
            "started_at": time.time(),
            "ended_at": None,
            "duration": None,
            "working_directory": str(getattr(self, "current_working_directory", "") or ""),
            "shell_type": str(getattr(self, "shell_type", "") or ""),
            "terminal_engine": str(self.actual_terminal_engine()),
            "exit_code": None,
            "status": "läuft",
            "stdout": "",
            "stderr": "",
            "item": None,
        }
        task_table = self.command_task_list
        task_table.insertRow(0)
        for column in range(task_table.columnCount()):
            item = QTableWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, task)
            task_table.setItem(0, column, item)
        task["item"] = task_table.item(0, 0)
        self.command_tasks.append(task)
        task_table.setCurrentCell(0, 1)
        while task_table.rowCount() > 80:
            old_row = task_table.rowCount() - 1
            old_task = self.command_task_from_table_row(old_row)
            task_table.removeRow(old_row)
            if old_task in self.command_tasks and old_task is not self.active_command_task:
                self.command_tasks.remove(old_task)
        self.update_command_task_header_label()
        self.active_command_task = task
        self.update_command_task_item(task)
        return task

    def append_active_command_task_sent_command(self, sent_command):
        task = self.active_command_task
        if task is None or task.get("status") != "läuft":
            return
        text = str(sent_command or "").strip()
        if not text:
            return
        current = str(task.get("sent_command") or "").strip()
        if not current:
            task["sent_command"] = text
        elif text not in current.split("\n"):
            task["sent_command"] = current + "\n" + text
        self.update_command_task_item(task)

    def append_command_task_output(self, stream_name, text):
        task = self.active_command_task
        if task is None or task.get("status") != "läuft":
            return
        key = "stderr" if stream_name == "stderr" else "stdout"
        task[key] = self.trim_command_task_text(str(task.get(key) or "") + str(text or ""))
        # Das Tabellen-Tooltip ist teuer (5 Zellen) und muss nicht fuer
        # jedes readyRead-Paket neu gezeichnet werden.
        if not self._task_output_refresh_timer.isActive():
            self._task_output_refresh_timer.start()

    def refresh_active_command_task_output(self):
        task = self.active_command_task
        if task is not None and task.get("status") == "läuft":
            self.update_command_task_item(task)

    def finish_active_command_task(self, status="", exit_code=None):
        task = self.active_command_task
        if task is None:
            return
        if task.get("status") != "läuft":
            return
        stderr = str(task.get("stderr") or "").strip()
        if not status:
            status = "Fehler" if stderr else "erfolgreich"
        task["status"] = status
        task["ended_at"] = time.time()
        task["duration"] = max(0.0, float(task["ended_at"]) - float(task.get("started_at") or task["ended_at"]))
        if exit_code is not None:
            task["exit_code"] = int(exit_code)
            if int(exit_code) != 0:
                task["status"] = "Fehler"
            elif status in {"", "unbekannt"}:
                task["status"] = "erfolgreich"
        # Beim Abschluss unbedingt den letzten Output-Ausschnitt und den
        # finalen Status sofort aktualisieren; der Timer darf entfallen.
        self._task_output_refresh_timer.stop()
        self.update_command_task_item(task)
        self.active_command_task = None
        callback = getattr(self.window, "register_completed_command_task", None)
        if callable(callback):
            callback(self, task)

    def finish_active_command_task_if_prompt_returned(self):
        if getattr(self, "_qprocess_bash_batch", False):
            return
        task = self.active_command_task
        if task is None or task.get("status") != "läuft":
            return
        if getattr(self, "_bash_completion_pending", False):
            return
        if self.output_ends_with_shell_prompt(self.terminal_output_text_for_state_checks()):
            self.finish_active_command_task()

    def command_task_from_item(self, item):
        if item is None:
            return None
        task = item.data(Qt.ItemDataRole.UserRole)
        return task if isinstance(task, dict) else None

    def command_task_from_table_row(self, row):
        task_table = getattr(self, "command_task_list", None)
        if task_table is None or row < 0 or row >= task_table.rowCount():
            return None
        for column in range(task_table.columnCount()):
            task = self.command_task_from_item(task_table.item(row, column))
            if task:
                return task
        return None

    def selected_command_task(self):
        task_table = getattr(self, "command_task_list", None)
        if task_table is None:
            return None
        task = self.command_task_from_item(task_table.currentItem())
        if task:
            return task
        return self.command_task_from_table_row(task_table.currentRow())

    def rerun_command_task_from_table_cell(self, row, column):
        self.rerun_command_task(self.command_task_from_table_row(row))

    def rerun_command_task(self, task=None):
        task = task or self.selected_command_task()
        if not task:
            return
        command = str(task.get("original_command") or task.get("sent_command") or "").strip()
        if not command:
            return
        self.run_text_command(command)

    def load_command_task_into_input(self, task=None):
        task = task or self.selected_command_task()
        if not task:
            return
        command = str(task.get("original_command") or task.get("sent_command") or "").strip()
        if not command:
            return
        self.input_line.setPlainText(command)
        self.input_line.moveCursor(QTextCursor.MoveOperation.End)
        self.input_line.setFocus()

    def command_task_details_text(self, task):
        if not task:
            return ""
        language = getattr(getattr(self, "window", None), "ui_language", "de")
        lines = self._command_task_detail_lines(task)
        if task.get("duration") is not None:
            lines.append(f"{translate('hist.duration', language)}: {self.command_task_duration_label(task)}")
        if task.get("exit_code") is not None:
            lines.append(f"{translate('hist.exit', language)}: {task.get('exit_code')}")
        stdout = str(task.get("stdout") or "").strip()
        stderr = str(task.get("stderr") or "").strip()
        if stdout:
            lines.extend(["", translate("task_detail.stdout", language) + ":", stdout])
        if stderr:
            lines.extend(["", translate("task_detail.stderr", language) + ":", stderr])
        return "\n".join(lines)

    def all_command_tasks_text(self):
        lines = []
        for task in self.command_tasks:
            lines.append(self.command_task_details_text(task))
        return "\n\n---\n\n".join(line for line in lines if line.strip())

    def delete_command_task(self, task=None):
        task = task or self.selected_command_task()
        if not task:
            return
        row = self.command_task_row(task)
        if row >= 0:
            self.command_task_list.removeRow(row)
        if task in self.command_tasks:
            self.command_tasks.remove(task)
        if self.active_command_task is task:
            self.active_command_task = None
        persistent_entry = task.get("persistent_entry")
        remover = getattr(self.window, "remove_command_history_entries", None)
        if persistent_entry is not None and callable(remover):
            remover([persistent_entry])
        self.update_command_task_header_label()

    def clear_command_tasks(self):
        persistent_entries = [task.get("persistent_entry") for task in self.command_tasks if task.get("persistent_entry") is not None]
        remover = getattr(self.window, "remove_command_history_entries", None)
        if persistent_entries and callable(remover):
            remover(persistent_entries)
        self.command_tasks.clear()
        self.active_command_task = None
        self.command_task_list.setRowCount(0)
        self.update_command_task_header_label()


    def shell_split_command_for_undo(self, command):
        text = str(command or "").strip()
        if not text:
            return []
        try:
            return shlex.split(text, posix=(sys.platform != "win32"))
        except ValueError:
            return text.split()

    def mkdir_undo_target_for_task(self, task):
        """Return a Path for simple mkdir/md commands that can be safely offered as undo."""
        if not task:
            return None
        command = str(task.get("original_command") or task.get("sent_command") or "").strip()
        if "\n" in command or "\r" in command or not command:
            return None
        parts = self.shell_split_command_for_undo(command)
        if len(parts) < 2:
            return None
        verb = str(parts[0] or "").lower().strip()
        if verb not in {"mkdir", "md"}:
            return None
        shell_type = str(task.get("shell_type") or getattr(self, "shell_type", "") or "").lower()
        if shell_type == "wsl" and sys.platform == "win32":
            return None
        targets = []
        skip_next = False
        for token in parts[1:]:
            token = str(token or "").strip()
            if not token:
                continue
            if skip_next:
                skip_next = False
                continue
            if token in {"--mode", "-m"}:
                skip_next = True
                continue
            if token.startswith("-"):
                continue
            targets.append(token)
        if len(targets) != 1:
            return None
        target_text = targets[0].strip().strip('"')
        if not target_text:
            return None
        target = Path(os.path.expanduser(target_text))
        if not target.is_absolute():
            cwd = str(task.get("working_directory") or getattr(self, "current_working_directory", "") or "").strip()
            if not cwd:
                return None
            target = Path(cwd) / target
        try:
            return target.resolve()
        except OSError:
            return target

    def can_undo_command_task(self, task):
        target = self.mkdir_undo_target_for_task(task)
        return bool(target and target.exists() and target.is_dir())

    def undo_command_task(self, task=None):
        from shelldeck_i18n_dialogs import localized_information, localized_warning, localized_question
        language = getattr(self.window, "ui_language", "de")
        task = task or self.selected_command_task()
        target = self.mkdir_undo_target_for_task(task)
        if target is None:
            localized_information(self, translate("undo.unavailable", language),
                                  translate("undo.unavailable_body", language), language)
            return
        if not target.exists() or not target.is_dir():
            localized_information(self, translate("undo.missing", language),
                                  translate("undo.missing_body", language).format(path=target), language)
            return

        try:
            is_empty = not any(target.iterdir())
        except OSError as exc:
            localized_warning(self, translate("undo.inspect_error", language), f"{target}\n\n{exc}", language)
            return

        if is_empty:
            answer = localized_question(self, translate("undo.title", language),
                                        translate("undo.empty_question", language).format(path=target), language,
                                        default_no=True)
            if not answer:
                return
            try:
                target.rmdir()
                self.window.show_status(translate("undo.deleted", language).format(path=target))
            except OSError as exc:
                localized_warning(self, translate("undo.delete_error", language), f"{target}\n\n{exc}", language)
            return

        answer = localized_question(self, translate("undo.full_title", language),
                                    translate("undo.full_question", language).format(path=target), language,
                                    default_no=True)
        if not answer:
            return
        try:
            shutil.rmtree(target)
            self.window.show_status(translate("undo.full_deleted", language).format(path=target))
        except OSError as exc:
            localized_warning(self, translate("undo.delete_error", language), f"{target}\n\n{exc}", language)

    def show_command_task_context_menu(self, pos):
        task_table = self.command_task_list
        item = task_table.itemAt(pos)
        if item is not None:
            task_table.setCurrentCell(item.row(), item.column())
        task = self.command_task_from_item(item) or self.command_task_from_table_row(task_table.currentRow())

        menu = RightAlignedMenu(self)
        language = getattr(self.window, "ui_language", "de")
        apply_ui_direction(menu, language)
        menu.setToolTipsVisible(True)

        rerun_action = QAction(translate("history.rerun", language), menu)
        rerun_action.setToolTip(translate("terminal.tip_rerun", language))
        rerun_action.setEnabled(bool(task))
        rerun_action.triggered.connect(lambda: self.rerun_command_task(task))
        menu.addAction(rerun_action)

        load_input_action = QAction(translate("history.load", language), menu)
        load_input_action.setToolTip(translate("history.tip_load", language))
        load_input_action.setEnabled(bool(task))
        load_input_action.triggered.connect(lambda: self.load_command_task_into_input(task))
        menu.addAction(load_input_action)

        undo_action = QAction(translate("history.undo", language), menu)
        undo_action.setToolTip(
            translate("history.tip_undo", language)
        )
        undo_action.setEnabled(bool(task and self.can_undo_command_task(task)))
        undo_action.triggered.connect(lambda: self.undo_command_task(task))
        menu.addAction(undo_action)

        delete_action = QAction(translate("history.delete", language), menu)
        delete_action.setToolTip(translate("history.tip_delete", language))
        delete_action.setEnabled(bool(task))
        delete_action.triggered.connect(lambda: self.delete_command_task(task))
        menu.addAction(delete_action)

        clear_action = QAction(translate("history.clear", language), menu)
        clear_action.setToolTip(translate("history.tip_clear", language))
        clear_action.setEnabled(bool(self.command_tasks))
        clear_action.triggered.connect(self.clear_command_tasks)
        menu.addAction(clear_action)

        menu.addSeparator()

        copy_original_action = QAction(translate("history.copy_original", language), menu)
        copy_original_action.setToolTip(translate("terminal.tip_original", language))
        copy_original_action.setEnabled(bool(task))
        copy_original_action.triggered.connect(lambda: QApplication.clipboard().setText(str(task.get("original_command") or "") if task else ""))
        menu.addAction(copy_original_action)

        copy_sent_action = QAction(translate("history.copy_sent", language), menu)
        copy_sent_action.setToolTip(translate("terminal.tip_sent", language))
        copy_sent_action.setEnabled(bool(task))
        copy_sent_action.triggered.connect(lambda: QApplication.clipboard().setText(str(task.get("sent_command") or "") if task else ""))
        menu.addAction(copy_sent_action)

        copy_details_action = QAction(translate("history.copy_details", language), menu)
        copy_details_action.setToolTip(translate("terminal.tip_details", language))
        copy_details_action.setEnabled(bool(task))
        copy_details_action.triggered.connect(lambda: QApplication.clipboard().setText(self.command_task_details_text(task)))
        menu.addAction(copy_details_action)

        copy_all_action = QAction(translate("history.copy_all", language), menu)
        copy_all_action.setToolTip(translate("terminal.tip_all_details", language))
        copy_all_action.setEnabled(bool(self.command_tasks))
        copy_all_action.triggered.connect(lambda: QApplication.clipboard().setText(self.all_command_tasks_text()))
        menu.addAction(copy_all_action)

        copy_stdout_action = QAction(translate("history.copy_stdout", language), menu)
        copy_stdout_action.setToolTip(translate("terminal.tip_stdout", language))
        copy_stdout_action.setEnabled(bool(task and str(task.get("stdout") or "").strip()))
        copy_stdout_action.triggered.connect(lambda: QApplication.clipboard().setText(str(task.get("stdout") or "") if task else ""))
        menu.addAction(copy_stdout_action)

        copy_stderr_action = QAction(translate("history.copy_stderr", language), menu)
        copy_stderr_action.setToolTip(translate("terminal.tip_stderr", language))
        copy_stderr_action.setEnabled(bool(task and str(task.get("stderr") or "").strip()))
        copy_stderr_action.triggered.connect(lambda: QApplication.clipboard().setText(str(task.get("stderr") or "") if task else ""))
        menu.addAction(copy_stderr_action)

        menu.addSeparator()

        expand_action = QAction(translate("view.expand", language), menu)
        expand_action.setToolTip(translate("terminal.tip_expand", language))
        expand_action.setEnabled(not bool(getattr(self, "command_task_panel_expanded", False)))
        expand_action.triggered.connect(lambda: self.set_command_task_panel_expanded(True))
        menu.addAction(expand_action)

        collapse_action = QAction(translate("history.collapse", language), menu)
        collapse_action.setToolTip(translate("terminal.tip_collapse", language))
        collapse_action.setEnabled(bool(getattr(self, "command_task_panel_expanded", False)))
        collapse_action.triggered.connect(lambda: self.set_command_task_panel_expanded(False))
        menu.addAction(collapse_action)

        try:
            menu.exec(task_table.viewport().mapToGlobal(pos))
        finally:
            menu.deleteLater()

    def command_sequence_from_text(self, command_text, *, include_prefix=True):
        commands = []

        def append_split_commands(text_block):
            for line in str(text_block or "").splitlines():
                for cmd in split_on_unquoted_semicolons(line):
                    text = cmd.strip()
                    if text:
                        commands.append(text)

        if include_prefix and not self.client_mode_active:
            prefix_commands = self.window.active_pre_command_text()
            if prefix_commands:
                self.window.remember_pre_command_text(prefix_commands)
                append_split_commands(prefix_commands)

        raw_command_text = str(command_text or "").strip()
        if not raw_command_text:
            return commands

        # Mehrzeilige Shell-Eingaben müssen als Block an die Shell gehen.
        # Sonst zerlegt ShellDeck z.B. PowerShell-Kommandos mit Backtick-
        # Fortsetzung in einzelne Zeilen und PowerShell bleibt im ">>"-Prompt
        # hängen. Einzeilige Befehle werden weiter wie bisher an Semikolon
        # getrennt, damit Vorbefehl und Spezialerkennung stabil bleiben.
        if "\n" in raw_command_text or "\r" in raw_command_text:
            commands.append(raw_command_text.replace("\r\n", "\n").replace("\r", "\n"))
        else:
            append_split_commands(raw_command_text)
        return commands

    def compose_pty_command_sequence(self, commands_with_origin):
        """Submit ordinary PTY precommands and the user command as ONE shell unit.

        Separate PTY writes can be consumed by an interactive foreground
        program rather than the shell. A single shell statement preserves
        ordering and shell state (for example ``cd`` and ``export``).
        Only use this for straightforward single-line shell statements;
        special ShellDeck dispatch and multi-line input retain their routes.
        """
        if not self.process_uses_pty_engine() or len(commands_with_origin) < 2:
            return None
        shell = str(self.shell_type or "").lower()
        separator = " & " if shell == "cmd" else " ; "
        if shell not in {"bash", "zsh", "sh", "fish", "powershell", "pwsh", "cmd", "shelldeck"}:
            return None
        values = []
        for raw, _is_user in commands_with_origin:
            command = self.translate_cross_platform_command(raw)
            if not command or "\n" in command or "\r" in command:
                return None
            if self.parse_ollama_run_model(command) or self.parse_direct_client_command(command):
                return None
            if command_targets_shelldeck(command):
                return None
            values.append(command)
        # Joining complete commands without escaping them changes the
        # behaviour of comments / continuations. Keep those on the old path.
        if any(value.rstrip().endswith(("\\", "`")) or value.lstrip().startswith("#") for value in values):
            return None
        return separator.join(values)

    def _bash_click_status(self, key):
        show_status = getattr(self.window, "show_status", None)
        if callable(show_status):
            show_status(translate(key, getattr(getattr(self, "window", None), "ui_language", "de")))
            self._shelldeck_bash_status_message = translate(
                key, getattr(getattr(self, "window", None), "ui_language", "de"))

    def _clear_bash_click_status(self):
        """Clear only our own still-visible warning after a verified click."""
        message = getattr(self, "_shelldeck_bash_status_message", None)
        self._shelldeck_bash_status_message = None
        status_bar = getattr(self.window, "statusBar", None)
        if message and callable(status_bar):
            bar = status_bar()
            if bar is not None and bar.currentMessage() == message:
                bar.clearMessage()

    def _check_bash_click_ack(self, process, generation, path, attempt=0):
        if (process is not self.process
                or generation != getattr(self, "_shell_generation", 0)
                or getattr(self, "_terminal_cleaned_up", False)):
            return
        ack = path.with_name(path.name + "_ack")
        try:
            result = ack.read_text(encoding="ascii")
            if result in ("moved", "rejected"):
                self._shelldeck_bash_click_pending = False
                if result == "rejected":
                    self._bash_click_status("shell_diag.cursor_mismatch")
                else:
                    self._clear_bash_click_status()
                return
            if attempt < 40:
                QTimer.singleShot(25, lambda: self._check_bash_click_ack(
                    process, generation, path, attempt + 1))
                return
            path.write_bytes(b"")
        except OSError:
            pass
        self._shelldeck_bash_click_pending = False
        self._bash_click_status("shell_diag.cursor_no_ack")

    def move_bash_grid_cursor(self, model, row, col, *, rtl_target=None):
        """Ctrl+click moves only a verified local Bash Readline input point."""
        from shelldeck_bash_click import (CLICK_KEY, encode_click_request,
                                          posix_readline_idle, visible_bash_click)
        if (str(getattr(self, "shell_type", "")).lower() != "bash"
                or not getattr(self, "real_terminal_active", False)
                or not self.process_uses_pty_engine()):
            return False
        if (getattr(self, "_shelldeck_grid_quick_pending", None)
                or getattr(self, "_shelldeck_bash_click_pending", False)):
            return False
        rc = getattr(self, "_shelldeck_prompt_rc", None)
        process = getattr(self, "process", None)
        child = getattr(process, "_pty", None)
        if (rc is None or not isinstance(child, PosixPtyChild)
                or not self.process_is_running(process)
                or getattr(getattr(process, "_input_queue", None), "pending_bytes", 0)
                or getattr(process, "_input_bracketed_paste_pending", False)
                or not posix_readline_idle(child.pid, child.fd)):
            self._bash_click_status("shell_diag.cursor_unsafe")
            return False
        try:
            path = Path(rc.name) / "grid_bash_click"
            if path.with_name(path.name + "_ready").read_text(encoding="ascii") != "ready":
                self._bash_click_status("shell_diag.cursor_version")
                return False
            candidate = visible_bash_click(model, row, col, rtl_target=rtl_target)
            if candidate is None:
                self._bash_click_status("shell_diag.cursor_unknown")
                return False
            line, origin, target = candidate
            if path.stat().st_size:
                return False  # an earlier request has not been consumed
            path.with_name(path.name + "_ack").write_bytes(b"")
            path.write_bytes(encode_click_request(line, origin, target))
            if process.write(CLICK_KEY) != len(CLICK_KEY):
                path.write_bytes(b"")
                return False
            self._shelldeck_bash_click_pending = True
            self._check_bash_click_ack(process, getattr(self, "_shell_generation", 0), path)
            return True
        except (OSError, ValueError, AttributeError, IndexError, TypeError):
            self._bash_click_status("shell_diag.cursor_transfer")
            return False

    def _vt_grid_at_empty_bash_prompt(self):
        """Conservative visual check of the *current* VT cursor line.

        This is an additional check, not a substitute for Bash/Readline guards
        or the foreground process group. Fails closed on custom/unknown prompts.
        """
        grid = getattr(self, "terminal_grid", None)
        model = getattr(grid, "_model", None)
        if model is None:
            return False
        try:
            if model.screen.alternate_active:
                return False
            cursor = model.cursor
            if cursor.get("hidden", False):
                return False
            y, x = int(cursor["y"]), int(cursor["x"])
            lines = model.display()
            if not (0 <= y < len(lines) and 0 <= x <= len(lines[y])):
                return False
            line = lines[y]
            if line[x:].strip():
                return False
            # ShellDeck's own default PS1 is: (venv) bash-5.3$ .
            # No user input must appear after the dollar/hash prompt.
            return bool(re.search(r"(?:^|\s)bash-[0-9]+(?:\.[0-9]+)*[#$]\s*$", line[:x]))
        except (AttributeError, ValueError, IndexError, TypeError):
            return False

    def _quick_command_ack_check(self, token, process, rc_generation, attempt=0):
        """Wait asynchronously for Readline; submit only its matching ACK.

        A typed line or foreground app can never be force-accepted. The
        pending state also prevents overlapping quick-button activations.
        """
        pending = getattr(self, "_shelldeck_grid_quick_pending", None)
        if pending != token:
            return
        if (getattr(self, "_terminal_cleaned_up", False)
                or process is not self.process
                or rc_generation != getattr(self, "_shell_generation", 0)):
            self._shelldeck_grid_quick_pending = None
            return
        ack = Path(self._shelldeck_grid_quick_ack_file)
        try:
            result = ack.read_text(encoding="ascii").strip()
        except OSError:
            result = ""
        if result == "ready:" + token:
            self._shelldeck_grid_quick_pending = None
            try:
                ack.write_text("", encoding="ascii")
            except OSError:
                pass
            # Readline accept-line: exactly what a manual Enter does, without
            # re-running the optional precommand via ShellDeck's Enter macro.
            if self._posix_shell_owns_pty_foreground():
                self.process.write(b"\x18\x1e")
            return
        if result == "busy:" + token:
            self._shelldeck_grid_quick_pending = None
            self.window.show_status(translate("shell_diag.ack_busy", getattr(getattr(self, "window", None), "ui_language", "de")))
            return
        if attempt >= 80:
            self._shelldeck_grid_quick_pending = None
            self.window.show_status(translate("shell_diag.ack_timeout", getattr(getattr(self, "window", None), "ui_language", "de")))
            # Never send Enter after a missing acknowledgement.
            return
        QTimer.singleShot(25, lambda: self._quick_command_ack_check(
            token, process, rc_generation, attempt + 1))

    def _vt_grid_at_empty_native_prompt(self):
        """Best-effort empty prompt recognition for Win ConPTY and POSIX zsh.

        Never submit to an unknown prompt: in that case the command can be
        explicitly configured for a new tab. This does not claim to detect
        every third-party program or custom PS1.
        """
        model = getattr(getattr(self, "terminal_grid", None), "_model", None)
        if model is None:
            return False
        try:
            if model.screen.alternate_active:
                return False
            cursor = model.cursor
            if cursor.get("hidden", False):
                return False
            y, x = int(cursor["y"]), int(cursor["x"])
            rows = model.display()
            if not (0 <= y < len(rows) and 0 <= x <= len(rows[y])):
                return False
            line = rows[y]
            if line[x:].strip():
                return False
            left = line[:x]
            shell = str(self.shell_type or "").lower()
            if shell == "shelldeck":
                # Direct `cd` in Reedline bypasses the GUI's cwd tracker. Use
                # ShellDeck's exact, empty prompt as the cwd authority instead
                # of comparing it to a stale cached path.
                return self.sync_shelldeck_context_from_prompt(left.rstrip())
            if shell in {"powershell", "pwsh", "powershell7"}:
                return bool(re.search(r"^PS (?:[^>\r\n]+)>\s*$", left))
            if shell in {"cmd", "cmd.exe"}:
                return bool(re.search(r"^[a-zA-Z]:[^>\r\n]*>\s*$", left))
            if os.name == "posix" and shell in {"zsh", "sh", "fish"}:
                if not self._posix_shell_owns_pty_foreground():
                    return False
                return bool(re.search(r"(?:^|\s)[^\r\n]*[%#$>]\s*$", left))
            return False
        except (AttributeError, TypeError, ValueError, IndexError):
            return False

    def _run_quick_command_in_current_native_vt(self, command, use_precommand):
        """Send keystrokes through the same PTY path as manual grid input.

        Unlike Bash with a private Readline bridge, Windows shells and zsh
        have no guaranteed empty-line callback here. Fail closed on unknown
        prompt geometry and never infer readiness merely from process.running.
        """
        language = getattr(getattr(self, "window", None), "ui_language", "de")
        if not self._vt_grid_at_empty_native_prompt():
            return False, translate("shell_diag.native_prompt", language)
        if "\x00" in command or "\r" in command:
            return False, translate("shell_diag.native_control", language)
        shell = str(getattr(self, "shell_type", "") or "").strip().lower()
        prefix = (str(self.window.active_pre_command_text() or "")
                  if use_precommand and shell != "shelldeck" else "")
        parts = [part for part in (prefix, command) if part.strip()]
        # Dispatch with a normal line submit on the exact active PTY; native
        # shells own their history and state, just as for typed input.
        text = "\r".join(part.replace("\n", "\r") for part in parts) + "\r"
        raw = self.encode_process_input(text)
        try:
            written = self.process.write(raw)
            if isinstance(written, int) and written != len(raw):
                return False, translate("shell_diag.native_partial", language)
            return True, ""
        except (OSError, RuntimeError):
            return False, translate("shell_diag.native_write", language)

    def _run_quick_command_in_current_vt_bash(self, command, use_precommand):
        """Insert into the active Bash Readline line, then accept normally.

        Uses a private per-shell request/ack pair, never ``eval`` of the quick
        command or an additional shell subprocess. `source`, `cd` and `export`
        therefore change the existing tab, and Bash adds normal history.
        """
        language = getattr(getattr(self, "window", None), "ui_language", "de")
        import secrets
        if str(getattr(self, "shell_type", "")).lower() != "bash":
            return False, translate("shell_diag.readline_unsupported", language)
        path = getattr(self, "_shelldeck_grid_quick_command_file", None)
        ack_path = getattr(self, "_shelldeck_grid_quick_ack_file", None)
        if not path or not ack_path or not self.process_uses_pty_engine():
            return False, translate("shell_diag.bridge_unavailable", language)
        if getattr(self, "_shelldeck_grid_quick_pending", None):
            return False, translate("shell_diag.bridge_pending", language)
        if not self._posix_shell_owns_pty_foreground():
            return False, translate("shell_diag.foreground_busy", language)
        if not self._vt_grid_at_empty_bash_prompt():
            return False, translate("shell_diag.bash_prompt", language)
        if "\x00" in command or "\r" in command:
            return False, translate("shell_diag.bash_control", language)
        token = secrets.token_hex(12)
        try:
            request = Path(path)
            if request.stat().st_size:
                return False, translate("shell_diag.previous_pending", language)
            Path(ack_path).write_text("", encoding="ascii")
            # Sync the *current* global precommand to the Bash-local rc bridge.
            self.sync_grid_precommand_file()
            request.write_text(token + "\n" + ("1" if use_precommand else "0") + "\n" + command,
                               encoding="utf-8")
            self._shelldeck_grid_quick_pending = token
            process = self.process
            generation = getattr(self, "_shell_generation", 0)
            if process.write(b"\x18\x07") != 2:
                self._shelldeck_grid_quick_pending = None
                request.write_text("", encoding="utf-8")
                return False, translate("shell_diag.bash_write", language)
            QTimer.singleShot(25, lambda: self._quick_command_ack_check(token, process, generation))
            return True, ""
        except OSError:
            self._shelldeck_grid_quick_pending = None
            return False, translate("shell_diag.bash_transfer", language)

    def execute_saved_shell_command(self, command, *, use_precommand=False, fresh_tab=False):
        """Führt einen Schnellbefehl über den normalen Befehlsweg aus.

        Vorhandene Eingaben, Dialoge und laufende Programme dürfen nicht als
        Shell-Kommando überschrieben werden. Ein brandneuer Tab kann dagegen
        sicher über die klassische Eingaberoute auch im VT-Grid gestartet
        werden. Kein direkter PTY-Write am regulären Befehlsweg vorbei.
        """
        language = getattr(getattr(self, "window", None), "ui_language", "de")
        text = str(command or "").strip()
        if not text:
            return False, translate("shell_diag.empty", language)
        if getattr(self, "_terminal_cleaned_up", False):
            return False, translate("shell_diag.closed", language)
        if self.process.state() != QProcess.ProcessState.Running:
            return False, translate("shell_diag.inactive", language)
        if getattr(self, "client_mode_active", False):
            return False, translate("shell_diag.client", language)
        if getattr(self, "password_prompt_active", False) or self.visible_output_waits_for_password():
            return False, translate("shell_diag.password", language)
        if (getattr(self, "_bash_completion_pending", False)
                or getattr(self, "interaction_prompt_active", False)
                or self.visible_output_waits_for_interaction()
                or self.command_appears_to_be_running()):
            return False, translate("shell_diag.interaction", language)
        if str(self.input_line.toPlainText() or "").strip():
            return False, translate("shell_diag.prepared", language)
        if self.inline_mode_active() and str(self.inline_input_text() or "").strip():
            return False, translate("shell_diag.unsent", language)
        if getattr(self, "real_terminal_active", False) and not fresh_tab:
            if str(getattr(self, "shell_type", "")).lower() == "bash" and os.name == "posix":
                return self._run_quick_command_in_current_vt_bash(text, use_precommand)
            shell = str(getattr(self, "shell_type", "") or "").strip().lower()
            skip_file = getattr(self, "_shelldeck_shell_precommand_skip_file", None)
            if shell == "shelldeck":
                self.sync_grid_precommand_file()
            if shell == "shelldeck" and not use_precommand and skip_file:
                try:
                    Path(skip_file).write_text(f"skip:{int(time.time() * 1000)}", encoding="ascii")
                except OSError:
                    return False, translate("shell_diag.precommand", language)
            result = self._run_quick_command_in_current_native_vt(text, use_precommand)
            if shell == "shelldeck" and not result[0] and skip_file:
                try:
                    Path(skip_file).write_text("", encoding="ascii")
                except OSError:
                    pass
            return result
        # Im echten Bash-Grid sitzt der native Vorbefehl in einer Datei, die
        # beim nächsten ENTER von Readline gelesen wird. Für Schnellbefehle
        # ohne Vorbefehl muss sie bis zum nächsten manuellen Tastendruck leer
        # bleiben; _write_terminal_grid_input synchronisiert sie erneut.
        previous = getattr(self, "_quick_command_apply_precommand", True)
        self._quick_command_apply_precommand = bool(use_precommand)
        try:
            self.sync_grid_precommand_file()
            self.input_line.setPlainText(text)
            self.execute_command()
        finally:
            self._quick_command_apply_precommand = previous
        return True, ""

    def run_text_command(self, command):
        self.input_line.setPlainText(command)
        self.input_line.moveCursor(QTextCursor.MoveOperation.End)
        self.execute_command()

    def live_shell_working_directory(self):
        """Read the local shell's cwd, never the GUI or foreground child's cwd."""
        if not sys.platform.startswith("linux"):
            return ""
        process = getattr(self, "process", None)
        try:
            if not self.process_is_running(process):
                return ""
            if isinstance(process, PtyTerminalProcess):
                child = getattr(process, "_pty", None)
                if not isinstance(child, PosixPtyChild):
                    return ""
                pid = int(child.pid)
            else:
                pid = int(process.processId())
            if pid <= 0 or pid == os.getpid():
                return ""
            directory = os.readlink(f"/proc/{pid}/cwd")
            if not self.process_is_running(process):
                return ""
            if os.path.isabs(directory) and Path(directory).is_dir():
                return directory
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError):
            pass
        return ""

    def guess_current_directory(self):
        # The shell process is authoritative, even with a pathless PS1 or old output.
        directory = self.live_shell_working_directory()
        if directory:
            return directory
        text = self.output_area.toPlainText()
        patterns = [
            r"PS\s+([^>]+)>\s*$",
            r"^([A-Za-z]:\\[^>]+)>\s*$",
            r"^([A-Za-z]:/[^>]+)>\s*$",
            r"^[^@\s]+@[^:]+:([^#$]+)[#$]\s*$",
        ]
        for line in reversed(text.splitlines()):
            stripped = line.strip()
            for pattern in patterns:
                match = re.search(pattern, stripped)
                if match:
                    candidate = match.group(1).strip().replace("\\", os.sep)
                    if candidate.startswith("~"):
                        candidate = os.path.expanduser(candidate)
                    if Path(candidate).exists():
                        return str(Path(candidate))
        # Bei PTY-Shells liefert process.workingDirectory() nur das Start-
        # verzeichnis des Adapter-Prozesses, nicht zuverlässig den aktuellen
        # Ordner der laufenden Shell. Deshalb zuerst den von ShellDeck gepflegten
        # Zustand verwenden. Sonst kann ein Speichern/Umschalten der Vorbefehle
        # die Anzeige wieder auf den Home-Ordner zurücksetzen.
        current_dir = str(getattr(self, "current_working_directory", "") or "").strip()
        if current_dir and Path(current_dir).exists():
            return current_dir
        working_dir = self.process.workingDirectory()
        if working_dir and Path(working_dir).exists():
            return working_dir
        return str(Path.cwd())

    def create_shell_process(self):
        requested_engine = self.window.normalize_terminal_engine(getattr(self, "terminal_engine", "auto"))
        # Automatisch bevorzugt auf allen unterstützten Systemen das echte
        # Terminal-Backend. Dadurch erhalten PowerShell/CMD unter Windows
        # ConPTY und interaktive POSIX-Shells ein PTY. QProcess bleibt der
        # robuste Rückfall, falls das Backend fehlt oder nicht startet.
        if self.window.should_use_pty_backend(self.shell_type, engine=requested_engine):
            process = PtyTerminalProcess(self)
            self.output_area.append("[" + translate("process_ui.pty_active", getattr(getattr(self, "window", None), "ui_language", "de")).format(
                backend="ConPTY" if sys.platform == "win32" else "POSIX-PTY") + "]\n")
            return process
        process = QProcess(self)
        process._shelldeck_engine = "qprocess"
        # Ohne TERM scheitern curses-artige Werkzeuge: "clear" meldet
        # "TERM environment variable not set.", ebenso less, top, nano.
        # Der PTY-Adapter setzt TERM bereits selbst; die QProcess-Engine hatte
        # es bisher nicht, weil sie unter Linux faktisch nie lief.
        try:
            environment = QProcessEnvironment.systemEnvironment()
            # A QProcess Bash inherits the launcher's environment, including
            # VIRTUAL_ENV and potentially a PS1 already prefixed by activate.
            # Activating that same environment again must not prefix PS1 a
            # second time. This flag is honored by Python's venv activate
            # scripts; it changes no terminal output and no PTY environment.
            if (str(self.shell_type or "").lower() == "bash"
                    and environment.contains("VIRTUAL_ENV")
                    and environment.value("VIRTUAL_ENV").strip()
                    and not environment.contains("VIRTUAL_ENV_DISABLE_PROMPT")):
                environment.insert("VIRTUAL_ENV_DISABLE_PROMPT", "1")
            if not environment.contains("TERM") or not environment.value("TERM").strip():
                environment.insert("TERM", "xterm-256color")
            # Feste Prompt-Vorgabe fuer sudo. Ueber die Umgebung statt ueber "-p",
            # damit die Befehlszeile lesbar bleibt ("sudo -S apt remove x" statt
            # "sudo -S -p '...' apt remove x") und die Erkennung trotzdem
            # unabhaengig von der Systemsprache greift.
            environment.insert("SUDO_PROMPT", self.SUDO_PIPE_PROMPT)
            process.setProcessEnvironment(environment)
        except Exception:
            pass
        return process

    def connect_shell_process(self, process):
        if process is None:
            return
        process.readyReadStandardOutput.connect(self.handle_stdout)
        process.readyReadStandardError.connect(self.handle_stderr)
        process.finished.connect(self.handle_finished)
        process.errorOccurred.connect(self.handle_process_error)

    def disconnect_shell_process(self, process):
        """Detach callbacks before replacing an engine's asynchronous process."""
        if process is None:
            return
        timer = getattr(self, "_qprocess_output_timer", None)
        if timer is not None:
            timer.stop()
        self._qprocess_deferred_finish = None
        self._qprocess_output_paused = False
        for name, callback in (
            ("readyReadStandardOutput", self.handle_stdout),
            ("readyReadStandardError", self.handle_stderr),
            ("finished", self.handle_finished),
            ("errorOccurred", self.handle_process_error),
        ):
            try:
                getattr(process, name).disconnect(callback)
            except (AttributeError, RuntimeError, TypeError):
                pass

    def actual_terminal_engine(self):
        process_engine = str(getattr(getattr(self, "process", None), "_shelldeck_engine", "") or "").lower().strip()
        if process_engine in {"qprocess", "pty"}:
            return process_engine
        return self.window.normalize_terminal_engine(getattr(self, "terminal_engine", "auto"))

    def _sync_explicit_pty_view(self):
        """Fuer die explizite PTY-Wahl die direkte Eingabe im VT-Gitter nutzen.

        Bei fehlendem VT-Backend bleiben die klassischen Bedienelemente
        erhalten: Eine versteckte Eingabe ohne Ersatz waere unbedienbar.
        Die Einstellung 'auto' behaelt ihre bisherige Ansicht.
        """
        if (self.terminal_engine == "pty" and self.process_uses_pty_engine()
                and self.real_terminal_available()):
            return self.set_real_terminal_mode(True, focus=False)
        return False

    def _posix_shell_owns_pty_foreground(self):
        """True only if the shell itself currently owns its controlling PTY.

        An idle interactive shell keeps running, but is not a foreground
        *command*. If job control transfers the terminal to e.g. htop, ping,
        or vim, tcgetpgrp differs from the shell's process group. Fail closed
        on unsupported backends and on any probe error.
        """
        if os.name != "posix" or not self.process_uses_pty_engine():
            return False
        process = getattr(self, "process", None)
        child = getattr(process, "_pty", None)
        try:
            pid = int(getattr(child, "pid", 0))
            fd = int(getattr(child, "fd", -1))
            if pid <= 0 or fd < 0 or not self.process_is_running(process):
                return False
            return os.tcgetpgrp(fd) == os.getpgid(pid)
        except (AttributeError, OSError, ValueError, TypeError):
            return False

    def set_terminal_engine(self, engine, *, restart=True, force_restart=False):
        new_engine = self.window.normalize_terminal_engine(engine)
        old_engine = self.actual_terminal_engine()
        if restart and (new_engine != old_engine or force_restart):
            # Changing the engine closes and replaces the shell. With a
            # foreground command (e.g. ping) this is destructive and previously
            # raced the PTY reader's callbacks, occasionally crashing the app.
            # Require the user to interrupt the command and wait for its prompt.
            # In der direkten VT-Ansicht kann das alte QTextEdit einen
            # veralteten Prompt enthalten. POSIX-Job-Control liefert hier
            # den verlässlicheren Befund: nur die Shell selbst im Vordergrund
            # bedeutet, dass kein externer Vordergrundprozess läuft.
            active_posix_pty = (
                os.name == "posix"
                and getattr(self, "real_terminal_active", False)
                and self.process_uses_pty_engine()
                and self.process_is_running(getattr(self, "process", None))
            )
            shell_ready = (active_posix_pty and self._posix_shell_owns_pty_foreground())
            # Ist das PTY aktiv, muss die Bash selbst im Vordergrund stehen.
            # Bei einem externen Vordergrundprozess (oder unsicherem Befund)
            # darf ein veraltetes _awaiting_command_completion=False nicht
            # zur Freigabe des Engine-Wechsels fuehren.
            foreground_command_or_unknown = active_posix_pty and not shell_ready
            if (
                foreground_command_or_unknown
                or getattr(self, "client_mode_active", False)
                or getattr(self, "password_prompt_active", False)
                or (not shell_ready and (
                    self.command_appears_to_be_running()
                    or (getattr(self, "interaction_prompt_active", False)
                        and not self.output_ends_with_shell_prompt(
                            self.terminal_output_text_for_state_checks()))))
            ):
                self.window.show_status(
                    translate("status.engine_blocked", getattr(getattr(self, "window", None), "ui_language", "de"))
                )
                return False
        self.terminal_engine = new_engine
        # Der echte VT-Modus braucht die PTY-Engine. Wird auf eine andere
        # Engine gewechselt, den echten Modus vorher sauber verlassen.
        if getattr(self, "real_terminal_active", False) and str(new_engine).lower() != "pty":
            self.set_real_terminal_mode(False, focus=False)
        if not restart or (new_engine == old_engine and not force_restart):
            self._sync_explicit_pty_view()
            self.display_shell_status()
            return True

        current_dir = self.refresh_current_working_directory()
        restore_command = self.current_restore_command()
        old_process = getattr(self, "process", None)
        self.disconnect_shell_process(old_process)
        self.stop_process(fast=False)
        self._awaiting_command_completion = False
        self.reset_interaction_prompt_mode()
        if old_process is not None:
            try:
                old_process.deleteLater()
            except Exception:
                pass
        self.output_area.clear()
        self.current_working_directory = current_dir or self.current_working_directory
        self.start_directory = current_dir or self.start_directory
        self.process = self.create_shell_process()
        self.connect_shell_process(self.process)
        self._sync_explicit_pty_view()
        self.start_shell()
        if restore_command:
            self.restore_command = restore_command
            self.schedule_restore_command(restore_command)
        return True

    def _vt_trace_event(self, event, **fields):
        grid = getattr(self, "terminal_grid", None)
        if grid is not None:
            recorder = getattr(grid, "trace_event", None)
            if callable(recorder):
                recorder(event, **fields)

    def _audit_host_resize(self, event_name):
        area = getattr(self, "output_area", None)
        audit = getattr(area, "_resize_audit", None)
        if audit is None or not audit.enabled:
            return
        document = area.document()
        audit.record(event_name, width=self.width(), height=self.height(),
                     chars=document.characterCount(),
                     blocks=document.blockCount(),
                     vt_mode=bool(getattr(self, "real_terminal_active", False)))

    def resizeEvent(self, event):
        getattr(self, "_vt_trace_event", lambda *_a, **_kw: None)("terminal_host_resize", width=self.width(), height=self.height())
        self._audit_host_resize("host_resize")
        # Groessenaenderungen zusammenfassen: bei Ziehen des Fensterrands
        # darf keine unbeschraenkte Folge von 0-ms-Timern/SIGWINCH entstehen.
        super().resizeEvent(event)
        self._schedule_terminal_size_update()
        audit = getattr(getattr(self, "output_area", None), "_resize_audit", None)
        if audit is not None and audit.enabled:
            QTimer.singleShot(0, lambda: self._audit_host_resize("host_resize_settled"))

    def _schedule_terminal_size_update(self):
        """Melde erst die letzte Fenstergroesse nach einer kurzen Ruhephase."""
        if getattr(self, "_terminal_cleaned_up", False):
            return
        timer = getattr(self, "_terminal_resize_timer", None)
        if timer is not None:
            timer.start()  # erneutes start() setzt einen laufenden Timer zurueck
        else:
            # Kompatibilitaet mit Test-Doubles / aelteren Hosts.
            QTimer.singleShot(0, self.update_terminal_size)

    def _terminal_grid_size(self):
        """Aktive Gittergroesse, sonst klassische Ansicht (Zeilen, Spalten).

        Die klassische Ausgabe wird im VT-Modus ausgeblendet. Ihre gespeicherte
        Widget-Groesse darf niemals nachtraeglich die echte PTY-Groesse
        ueberschreiben (z. B. nach Fenstergroessenaenderung mit vim).
        """
        if getattr(self, "real_terminal_active", False):
            grid = getattr(self, "terminal_grid", None)
            model = grid.model() if grid is not None else None
            if model is not None:
                return int(model.rows), int(model.cols)
        area = getattr(self, "output_area", None)
        if area is None:
            return None
        try:
            metrics = area.fontMetrics()
            char_width = metrics.horizontalAdvance("M") or metrics.averageCharWidth() or 8
            line_height = metrics.lineSpacing() or metrics.height() or 16
            viewport = area.viewport()
            width = max(1, viewport.width())
            height = max(1, viewport.height())
            cols = max(1, int(width // max(1, char_width)))
            rows = max(1, int(height // max(1, line_height)))
            return rows, cols
        except Exception:
            return None

    def update_terminal_size(self):
        """Meldet die Terminalgroesse an das PTY, sofern die Engine das kann.

        Fuer den QProcess-Pfad ohne echtes TTY ist das eine no-op, da dort keine
        set_window_size-Methode existiert.
        """
        process = getattr(self, "process", None)
        setter = getattr(process, "set_window_size", None)
        if not callable(setter):
            return
        size = self._terminal_grid_size()
        if not size:
            return
        if getattr(self, "_initial_pty_shell_pending", False):
            return
        if getattr(self, "_initial_pty_hold_small_grid", False):
            if not self._usable_initial_pty_geometry(size):
                return
            self._initial_pty_hold_small_grid = False
        if getattr(process, "_running", None) is False:
            return
        if size == getattr(self, "_last_pty_size", None):
            return
        rows, cols = size
        try:
            success = setter(rows, cols) is not False
        except Exception:
            success = False
        if success:
            self._last_pty_size = size
        getattr(self, "_vt_trace_event", lambda *_a, **_kw: None)(
            "pty_resize", rows=rows, cols=cols, success=success)

    def _reset_shell_transient_state(self):
        """Alte Echo-/Interaktionspuffer niemals in eine neue Shell übernehmen."""
        panel = getattr(self, "command_editor", None)
        if panel is not None:
            panel.cancel_pending()
        self._awaiting_command_completion = False
        self._last_sent_shell_command = ""
        self._pending_pty_command_echoes = []
        self._pending_interactive_response_echoes = []
        self._pty_echo_carry = ""
        self._pty_echo_carry_generation = int(getattr(self, "_pty_echo_carry_generation", 0)) + 1
        timer = getattr(self, "_qprocess_output_timer", None)
        if timer is not None:
            timer.stop()
        self._qprocess_output_paused = False
        self._qprocess_deferred_finish = None
        self._bash_completion_pending = False
        self._bash_completion_decoder = None
        self._batch_shell_lost_state = False
        decoder_factory = getattr(self, "_new_qprocess_decoders", None)
        if callable(decoder_factory):
            self._qprocess_decoders = decoder_factory()

    @staticmethod
    def _usable_initial_pty_geometry(size):
        """Reject transient Qt layout sizes, not intentional later resizes."""
        if size is None:
            return False
        try:
            rows, cols = map(int, size)
        except (TypeError, ValueError):
            return False
        return rows >= 8 and cols >= 40

    def _start_first_shell_after_layout(self):
        """Defer only the FIRST interactive POSIX VT shell until Qt settles.

        Other shells, QProcess and Windows ConPTY keep their original startup
        behavior. A bounded timeout also starts restored but hidden tabs.
        """
        if not (os.name == "posix" and self.process_uses_pty_engine()
                and getattr(self, "real_terminal_active", False)):
            self.start_shell()
            return
        self._initial_pty_shell_pending = True
        self._initial_pty_timeout_timer.start()
        self._schedule_initial_pty_start(self._terminal_grid_size())

    def _schedule_initial_pty_start(self, size):
        """A geometry change restarts the quiet period, before PTY exists."""
        if not getattr(self, "_initial_pty_shell_pending", False):
            return
        timer = self._initial_pty_start_timer
        if self._usable_initial_pty_geometry(size):
            timer.start()
        else:
            timer.stop()

    def _launch_initial_pty_shell(self, *, fallback=False):
        if (not getattr(self, "_initial_pty_shell_pending", False)
                or getattr(self, "_terminal_cleaned_up", False)):
            return
        self._initial_pty_shell_pending = False
        self._initial_pty_start_timer.stop()
        self._initial_pty_timeout_timer.stop()
        # Hidden tabs can have a bogus 1x10 Qt geometry indefinitely.
        # Start them at 24x80 rather than propagate that layout artefact into
        # Readline. Release this safeguard once a real grid is available.
        self._initial_pty_size_fallback = (24, 80) if fallback else None
        self._initial_pty_hold_small_grid = bool(fallback)
        try:
            self.start_shell()
            # The constructor's automatic command ran before when the shell
            # started synchronously. Preserve it after this deferred spawn.
            command = getattr(self.window, "default_command", None)
            if command and self.process.waitForStarted(2000):
                self.run_startup_command(command)
        finally:
            self._initial_pty_size_fallback = None

    def _finish_initial_pty_shell_start(self):
        if self._usable_initial_pty_geometry(self._terminal_grid_size()):
            self._launch_initial_pty_shell()

    def _force_initial_pty_shell_start(self):
        self._launch_initial_pty_shell(
            fallback=not self._usable_initial_pty_geometry(self._terminal_grid_size()))

    def _schedule_shell_callback(self, delay_ms, callback):
        """Timer strikt an Tab, Prozessobjekt und Shell-Generation binden."""
        process = getattr(self, "process", None)
        generation = getattr(self, "_shell_generation", 0)

        def invoke():
            if (getattr(self, "_terminal_cleaned_up", False)
                    or getattr(self, "process", None) is not process
                    or getattr(self, "_shell_generation", 0) != generation):
                return
            callback()

        QTimer.singleShot(int(delay_ms), invoke)

    def start_shell(self):
        # Identitaet einer gestarteten Shell, auch wenn das selbe QProcess-
        # Objekt bei einem Restart wiederverwendet wird.
        self._shell_generation = getattr(self, "_shell_generation", 0) + 1
        getattr(self, "_vt_trace_event", lambda *_a, **_kw: None)(
            "shell_start", shell_generation=self._shell_generation)
        self._reset_shell_transient_state()
        shell_path = self.window.system_shell(self.shell_type)
        if not shell_path and str(self.shell_type or "").strip().lower() == "shelldeck":
            self.output_area.append(
                "\n" + translate("status.shell_build_help", getattr(getattr(self, "window", None), "ui_language", "de")) + "\n"
            )
            show_status = getattr(self.window, "show_status", None)
            if callable(show_status):
                show_status(translate("status.shell_missing", getattr(getattr(self, "window", None), "ui_language", "de")))
            self.update_input_prompt_label()
            return
        if not shell_path:
            shell_path = self.window.system_shell("powershell" if sys.platform == "win32" else "bash")
        if self.start_directory:
            try:
                self.process.setWorkingDirectory(self.start_directory)
            except Exception:
                pass
        shell_args = self.window.shell_start_args(self.shell_type)
        # Opt-in: QProcess can use a permanent noninteractive Bash. The
        # default stays unchanged until this path is confirmed in the GUI.
        self._qprocess_bash_batch = bool(
            sys.platform != "win32" and batch_for_session(
                getattr(self.window, "qprocess_bash_mode", None))
            and isinstance(self.process, QProcess)
            and not self.process_uses_pty_engine()
            and str(self.shell_type or "").lower() == "bash"
        )
        if self._qprocess_bash_batch:
            shell_args = ["--noprofile", "--norc"]
        # Fuer lokale PTY-Bash erzeugen wir eine isolierte rc-Datei. Die
        # Readline-Vorbefehle funktionieren auch bei deaktivierter farbiger
        # ShellDeck-Prompt-Option; QProcess und andere Shells bleiben wie zuvor.
        old_prompt_rc = getattr(self, "_shelldeck_prompt_rc", None)
        old_shelldeck_precommand_dir = getattr(self, "_shelldeck_shell_precommand_dir", None)
        self._shelldeck_prompt_rc = None
        self._shelldeck_shell_precommand_dir = None
        self._shelldeck_shell_precommand_skip_file = None
        self._shelldeck_grid_precommand_file = None
        self._shelldeck_grid_precommand_last = None
        self._shelldeck_grid_quick_command_file = None
        self._shelldeck_grid_quick_ack_file = None
        self._shelldeck_grid_quick_pending = None
        self._shelldeck_bash_click_pending = False
        if (os.name == "posix" and self.process_uses_pty_engine()
                and str(self.shell_type or "").lower() == "bash"):
            from shelldeck_prompt import create_bash_prompt_rc
            try:
                prompt_colors = self.window.terminal_colors()
                self._shelldeck_prompt_rc, rc_path = create_bash_prompt_rc(
                    prompt_colors,
                    include_prompt=getattr(self.window, "terminal_prompt_enabled", lambda: True)(),
                )
                self._shelldeck_grid_precommand_file = str(Path(rc_path).with_name("grid_precommand"))
                self._shelldeck_grid_quick_command_file = str(Path(rc_path).with_name("grid_quick_command"))
                self._shelldeck_grid_quick_ack_file = str(Path(rc_path).with_name("grid_quick_ack"))
                self.sync_grid_precommand_file()
                shell_args = ["--noprofile", "--rcfile", rc_path, "-i"]
            except (OSError, ValueError):
                self._shelldeck_prompt_rc = None
        if str(self.shell_type or "").strip().lower() == "shelldeck":
            try:
                self._shelldeck_shell_precommand_dir = tempfile.TemporaryDirectory(
                    prefix="shelldeck-shell-"
                )
                precommand_path = Path(self._shelldeck_shell_precommand_dir.name) / "precommand"
                skip_path = Path(self._shelldeck_shell_precommand_dir.name) / "precommand_skip"
                precommand_path.write_text("", encoding="utf-8")
                skip_path.write_text("", encoding="utf-8")
                self._shelldeck_grid_precommand_file = str(precommand_path)
                self._shelldeck_shell_precommand_skip_file = str(skip_path)
                self._shelldeck_grid_precommand_last = None
                shell_args.extend([
                    "--precommand-file", str(precommand_path),
                    "--precommand-skip-file", str(skip_path),
                ])
                self.sync_grid_precommand_file()
            except OSError as exc:
                self._shelldeck_shell_precommand_dir = None
                self._shelldeck_grid_precommand_file = None
                self._shelldeck_shell_precommand_skip_file = None
                show_status = getattr(self.window, "show_status", None)
                if callable(show_status):
                    show_status(translate("status.pre_error", getattr(getattr(self, "window", None), "ui_language", "de")).format(error=exc))
        # Vorherige rc-Datei erst freigeben, nachdem die alte Shell beendet
        # wurde. Neue Datei bleibt bis zum naechsten Start/Tab-Abbau erhalten.
        if old_prompt_rc is not None:
            old_prompt_rc.cleanup()
        if old_shelldeck_precommand_dir is not None:
            try:
                old_shelldeck_precommand_dir.cleanup()
            except Exception:
                pass
        if self.process_uses_pty_engine() and str(self.shell_type or "").lower() in {"powershell", "pwsh"}:
            # PSReadLine repaints long input lines in a real terminal using
            # carriage-return redraws. QTextEdit is not a terminal emulator and
            # would show those intermediate redraws as duplicated fragments.
            # In ShellDeck the lower input widget already handles editing and
            # history, so disabling PSReadLine only for the experimental PTY
            # PowerShell path keeps command output readable without affecting
            # the standard QProcess engine.
            shell_args = [
                "-NoLogo",
                "-NoProfile",
                "-NoExit",
                "-Command",
                "try { Remove-Module PSReadLine -ErrorAction SilentlyContinue } catch {}",
            ]
        # A newly opened POSIX PTY starts with 0 rows / 0 columns. Bash may
        # already have painted PS1 before the subsequent Qt resize callback.
        # Prime the *new* PTY from the active terminal grid before spawning.
        # QProcess has no such hook and retains its existing start path.
        prime_pty_size = getattr(self.process, "set_initial_window_size", None)
        initial_pty_size = None
        if callable(prime_pty_size):
            size = (getattr(self, "_initial_pty_size_fallback", None)
                    or self._terminal_grid_size())
            if size and prime_pty_size(*size) is not False:
                initial_pty_size = size
        self.process.start(shell_path, shell_args)
        self._auto_vt_suppressed_identity = None
        self._update_auto_vt_timer()
        # The POSIX slave already has this exact size before Bash executes.
        # Do not send a redundant SIGWINCH during its very first prompt.
        # Grid geometry changes still invalidate the cache normally.
        self._last_pty_size = initial_pty_size if os.name == "posix" else None
        QTimer.singleShot(0, self.update_terminal_size)
        self.display_shell_status(shell_path)

    def restart_lost_batch_shell(self):
        """Recover an unexpectedly terminated QProcess Bash with consent."""
        if not getattr(self, "_batch_shell_lost_state", False):
            return False
        if self.process_is_running(getattr(self, "process", None)):
            self.window.show_status(translate("status.restart_blocked", getattr(getattr(self, "window", None), "ui_language", "de")))
            return False
        from shelldeck_i18n_dialogs import localized_question
        language = getattr(getattr(self, "window", None), "ui_language", "de")
        if not localized_question(self, translate("status.bash_restart_title", language),
                                  translate("status.bash_restart_consent", language), language,
                                  default_no=True):
            return False
        self.restart_shell()
        self.queue_terminal_output(translate("status.bash_restarted_log", language))
        self.window.show_status(translate("status.restart_done", getattr(getattr(self, "window", None), "ui_language", "de")))
        return True

    def restart_shell(self):
        if self.process.state() == QProcess.ProcessState.Running:
            self.stop_process(fast=False)
        self.output_area.clear()
        self.start_shell()

    def get_session_state(self):
        """Liest den Zustand dieses Tabs (ohne neue GUI-/Prozess-Flags).

        Im Gegensatz zu process.state() unterscheidet dies laufende Shell,
        laufenden Befehl und interaktive Eingabe. Bereits zurückgekehrte
        Prompts in der Ausgabewarteschlange zählen als READY.
        """
        process = getattr(self, "process", None)
        try:
            process_state = process.state() if process is not None else QProcess.ProcessState.NotRunning
        except (AttributeError, RuntimeError):
            process_state = QProcess.ProcessState.NotRunning
        pending = bool(getattr(self, "_awaiting_command_completion", False))
        interactive = bool(getattr(self, "client_mode_active", False)
                           or getattr(self, "password_prompt_active", False)
                           or getattr(self, "interaction_prompt_active", False))
        if pending or interactive:
            # Kein Seiteneffekt: anders als command_appears_to_be_running()
            # werden die internen Flags bei dieser Abfrage nicht geändert.
            output = self.terminal_output_text_for_state_checks()
            if self.output_ends_with_shell_prompt(output) and not getattr(self, "client_mode_active", False):
                pending = False
                interactive = False
        return evaluate_session_state(
            process_state=process_state,
            running_state=QProcess.ProcessState.Running,
            starting_state=QProcess.ProcessState.Starting,
            command_pending=pending,
            interactive=interactive,
            closed=bool(getattr(self, "_terminal_cleaned_up", False)),
            engine=self.actual_terminal_engine(),
            generation=getattr(self, "_shell_generation", 0),
        )

    def process_is_running(self, process):
        return process is not None and process.state() == QProcess.ProcessState.Running

    def finish_process_quickly(self, process, fast=False):
        if process is None:
            return

        # Ein PTY kann bereits NotRunning melden, waehrend sein Python-Reader
        # noch ausläuft. Beim App-Shutdown deshalb immer deterministisch warten.
        if isinstance(process, PtyTerminalProcess):
            process.shutdown(
                graceful_ms=250 if fast else 1200,
                force_ms=250 if fast else 800,
            )
            return

        if process.state() == QProcess.ProcessState.NotRunning:
            return

        terminate_timeout = 250 if fast else 1200
        kill_timeout = 250 if fast else 800

        process.terminate()
        if process.waitForFinished(terminate_timeout):
            return

        QApplication.processEvents()
        if process.state() == QProcess.ProcessState.NotRunning:
            return

        process.kill()
        process.waitForFinished(kill_timeout)
        QApplication.processEvents()

    def stop_ollama_worker(self, fast=False):
        worker = self.ollama_worker
        if worker is None:
            return
        if worker.isRunning():
            worker.requestInterruption()
            worker.terminate()
            worker.wait(250 if fast else 1200)
        worker.deleteLater()
        self.ollama_worker = None

    def _cleanup_terminal_on_exit(self):
        """Idempotentes Aufraeumen beim Schliessen/App-Ende.

        Wird sowohl von closeEvent als auch von QApplication.aboutToQuit
        aufgerufen. Fehler duerfen den Shutdown nicht stoeren.
        """
        if getattr(self, "_terminal_cleaned_up", False):
            return
        self._terminal_cleaned_up = True
        panel = getattr(self, "command_editor", None)
        if panel is not None:
            panel.cancel_pending()
        for timer_name in ("_prompt_label_refresh_timer", "_task_output_refresh_timer",
                           "_qprocess_output_timer", "_terminal_resize_timer", "_assist_timer",
                           "_auto_vt_timer"):
            timer = getattr(self, timer_name, None)
            if timer is not None:
                timer.stop()
        app = QApplication.instance()
        if app is not None:
            try:
                app.aboutToQuit.disconnect(self._cleanup_terminal_on_exit)
            except (TypeError, RuntimeError):
                pass
        try:
            self.stop_process(fast=True)
        except Exception:
            pass
        precommand_dir = getattr(self, "_shelldeck_shell_precommand_dir", None)
        if precommand_dir is not None:
            try:
                precommand_dir.cleanup()
            except Exception:
                pass
            self._shelldeck_shell_precommand_dir = None

    def closeEvent(self, event):
        # Auch eingebettet sicher aufraeumen, falls dieses Widget als eigenes
        # Fenster/Tab geschlossen wird.
        if not getattr(self, "_terminal_cleaned_up", False) and not self.confirm_editor_discard():
            event.ignore()
            return
        self._cleanup_terminal_on_exit()
        super().closeEvent(event)

    def stop_process(self, fast=False):
        self.stop_ollama_worker(fast=fast)
        self.stop_client_process(fast=fast)
        if self.process is not None:
            # Auch bereits beendete PTYs koennen noch einen Reader-QThread
            # besitzen. finish_process_quickly entscheidet selbst, ob Arbeit noetig ist.
            self.finish_process_quickly(self.process, fast=fast)

    def interrupt_current_command(self):
        if self.client_mode_active and self.client_mode_kind == "ollama_api":
            self.output_area.append("\n[" + translate("ai_ui.api_ended", getattr(getattr(self, "window", None), "ui_language", "de")) + "]\n")
            self.set_client_mode(False)
            return
        if self.client_mode_active and self.client_mode_kind == "direct_process":
            self.output_area.append("\n[" + translate("client_ui.interrupt", getattr(getattr(self, "window", None), "ui_language", "de")).format(name=self.client_mode_name or "Client") + "]\n")
            self.stop_client_process()
            self.set_client_mode(False)
            return
        if self.process and self.process.state() == QProcess.ProcessState.Running:
            if self.send_control_character(b"\x03") and self.client_mode_active:
                self.set_client_mode(False)
        else:
            self.output_area.append(translate("process_ui.nothing_to_interrupt", getattr(getattr(self, "window", None), "ui_language", "de")))

    def exit_client_mode(self):
        if not self.client_mode_active:
            return

        if self.client_mode_kind in {"ollama_prompt", "ollama_api"}:
            self.output_area.append("\n[" + translate("ai_ui.ended", getattr(getattr(self, "window", None), "ui_language", "de")) + "]\n")
            self.set_client_mode(False)
            return

        if self.client_mode_kind == "direct_process":
            if self.client_process is not None and self.client_process.state() == QProcess.ProcessState.Running:
                exit_command = getattr(self, "direct_client_exit_command", "exit") or "exit"
                self.client_process.write(exit_command.encode() + b"\n")
                self.client_process.waitForBytesWritten(1000)
            else:
                self.set_client_mode(False)
            return

        label = self.client_mode_name.lower()
        exit_command = "exit"
        if "sqlite" in label or "node" in label:
            exit_command = ".exit"
        elif "postgres" in label or "psql" in label:
            exit_command = "\\q"
        elif "sql" in label and "sqlcmd" in label:
            exit_command = "exit"

        if self.process and self.process.state() == QProcess.ProcessState.Running:
            self.process.write(self.encode_process_input(exit_command) + b"\n")
            self.process.waitForBytesWritten(1000)

        self.set_client_mode(False)

    def display_shell_status(self, shell_path=None):
        backend_label = self.window.shell_backend_label(self.shell_type)
        engine_label = self.window.terminal_engine_label_for_process(getattr(self, "process", None))
        self.title = self.custom_title or backend_label
        self.window.update_tab_title(self)
        self.window.statusBar().showMessage(translate("status.backend", getattr(getattr(self, "window", None), "ui_language", "de")).format(backend=backend_label, engine=engine_label))

    def eventFilter(self, source, event):
        """Handle terminal/input events safely during widget construction.

        Qt can already deliver events while a TerminalTab is still being
        constructed. At that point output_area may exist while input_line does
        not yet exist. Access both widgets through getattr() so startup never
        fails with AttributeError.
        """
        output_area = getattr(self, "output_area", None)
        input_line = getattr(self, "input_line", None)

        # Route assigned window shortcuts at the terminal's own event filter.
        # Claim ShortcutOverride first so Qt cannot also trigger the QAction.
        # On protected input, claim only the override and let KeyPress reach
        # the ordinary terminal handler. Unassigned keys are never claimed.
        kind = event.type()
        if kind in (QEvent.Type.ShortcutOverride, QEvent.Type.KeyPress):
            manager = getattr(getattr(self, "window", None), "shortcut_manager", None)
            grid = getattr(self, "terminal_grid", None)
            model = getattr(grid, "_model", None)
            protected = (getattr(self, "password_prompt_active", False)
                         or getattr(self, "interaction_prompt_active", False)
                         or getattr(self, "client_mode_active", False)
                         or (source is grid and model is not None and
                             (model.in_alternate_screen() or
                              (grid._mouse_tracking_level() and not grid._shelldeck_line_editor_active()))))
            if manager is not None:
                if (protected and kind == QEvent.Type.ShortcutOverride
                        and (manager.matches(event) or manager.matches_quick(event))):
                    event.accept()
                    return True
                terminal_sources = (grid, output_area, input_line,
                                    output_area.viewport() if output_area is not None else None,
                                    input_line.viewport() if input_line is not None else None)
                if not protected and source in terminal_sources:
                    action = manager.terminal_action(source, event)
                    if action is not None:
                        event.accept()
                        if kind == QEvent.Type.KeyPress and (not event.isAutoRepeat() or action.autoRepeat()):
                            action.trigger()
                        return True

        if self._handle_terminal_zoom_event(source, event):
            return True

        if (
            output_area is not None
            and source is output_area.viewport()
            and event.type() == QEvent.Type.MouseButtonRelease
        ):
            if getattr(event, "button", lambda: None)() == Qt.MouseButton.LeftButton:
                try:
                    pos = event.position().toPoint()
                except AttributeError:
                    pos = event.pos()
                anchor = output_area.anchorAt(pos)
                if str(anchor).startswith("shelldeck-copy-code:"):
                    index_text = str(anchor).split(":", 1)[1]
                    self.copy_ollama_code_block(index_text)
                    return True

        if (
            output_area is not None
            and source is output_area
            and event.type() == QEvent.Type.KeyPress
            and self.inline_mode_active()
        ):
            if self.handle_inline_terminal_key(event):
                return True

        if (
            input_line is not None
            and source is input_line
            and event.type() == QEvent.Type.KeyPress
        ):
            # Auch im klassischen Eingabefeld Passwortzeichen ausschließlich
            # maskiert anzeigen und nie in den normalen Command-Pfad/History geben.
            if self._handle_password_key_event(event):
                return True
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and not (event.modifiers() & Qt.KeyboardModifier.ControlModifier):
                self.execute_command()
                return True
            if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and event.modifiers() & Qt.KeyboardModifier.ControlModifier:
                input_line.insertPlainText("\n")
                return True
            if event.key() == Qt.Key.Key_Up:
                self.show_previous_command()
                return True
            if event.key() == Qt.Key.Key_Down:
                self.show_next_command()
                return True
            if event.key() == Qt.Key.Key_Escape and getattr(self, "interaction_prompt_active", False):
                # Notausstieg aus dem Antwortmodus. Wenn ShellDeck den Prompt
                # einer Shell einmal nicht erkennt, kommt man sonst nicht mehr
                # in den normalen Befehlsmodus zurueck.
                self._awaiting_command_completion = False
                self.reset_interaction_prompt_mode(translate("process_ui.reply_exit", getattr(getattr(self, "window", None), "ui_language", "de")))
                return True
        return super().eventFilter(source, event)


    def normalize_command_history(self, history):
        if not isinstance(history, list):
            return []
        result = []
        for item in history:
            text = str(item or "").strip()
            if text and (not result or result[-1] != text):
                result.append(text)
        return result[-max(1, int(getattr(self.window, "max_history_size", 1000))):]

    def tab_history(self):
        return self.command_history

    def command_history_text(self, command):
        text = str(command or "").strip()
        marker = "\n\n---\nAngehängte Datei als Kontext:"
        if marker in text:
            text = text.split(marker, 1)[0].strip() or "[Prompt mit angehängter Datei]"
        if len(text) > 2000:
            text = text[:2000].rstrip() + " …"
        return text

    def add_command_history(self, command):
        text = self.command_history_text(command)
        if not text:
            return
        if not self.command_history or self.command_history[-1] != text:
            self.command_history.append(text)
        limit = max(1, int(getattr(self.window, "max_history_size", 1000)))
        self.command_history = self.command_history[-limit:]
        if text and (not self.window.history or self.window.history[-1] != text):
            self.window.history.append(text)
            self.window.history = self.window.history[-limit:]
            self.window.save_history()
        self.window.save_settings()

    def command_looks_like_venv_activation(self, command):
        text = str(command or "").strip()
        lower = text.lower().replace("/", "\\")
        if "activate" not in lower:
            return False
        return (
            "venv" in lower
            or ".venv" in lower
            or "scripts\\activate" in lower
            or "bin\\activate" in lower
        )

    def update_restore_command_from_command(self, command):
        text = str(command or "").strip()
        if self.command_looks_like_venv_activation(text):
            normalizer = getattr(self.window, "normalize_restore_command_for_shell", None)
            self.restore_command = normalizer(text, self.shell_type) if callable(normalizer) else text
            detected = self.local_project_venv_path() or self.inherited_venv_path_for_directory()
            if detected:
                self.venv_path = detected

    def infer_venv_restore_command(self):
        for command in reversed(self.command_history):
            if self.command_looks_like_venv_activation(command):
                detected = self.local_project_venv_path() or self.inherited_venv_path_for_directory()
                if detected:
                    self.venv_path = detected
                return str(command).strip()

        directory = self.refresh_current_working_directory()
        if not directory:
            return ""

        candidates = [
            self.venv_path,
            self.inherited_venv_path_for_directory(directory),
        ]

        output = self.output_area.toPlainText()
        prompt_looks_active = "(.venv)" in output or "(venv)" in output
        if prompt_looks_active or bool(os.environ.get("VIRTUAL_ENV")):
            candidates.append(self.local_project_venv_path(directory))

        # Workspace restore should restore project state, not only a title/path.
        # If a saved tab points at a project root containing .venv/venv, derive the
        # matching activation command after the old shell process has gone away.
        candidates.append(self.local_project_venv_path(directory))

        for candidate in candidates:
            normalized = self.normalize_venv_path(candidate)
            if not normalized:
                continue
            command = self.restore_command_for_venv(normalized, directory)
            if command:
                self.venv_path = normalized
                return command
        return ""

    def current_restore_command(self):
        explicit = str(self.restore_command or "").strip()
        if explicit:
            normalizer = getattr(self.window, "normalize_restore_command_for_shell", None)
            normalized = normalizer(explicit, self.shell_type) if callable(normalizer) else explicit
            # A saved relative activate command belongs to the original venv,
            # not to the shell's current directory (which may now be /tmp).
            # Prefer the validated saved venv path, if one is available.
            saved_venv = self.normalize_venv_path(getattr(self, "venv_path", ""))
            if saved_venv and self.command_looks_like_venv_activation(normalized):
                absolute = self.restore_command_for_venv(saved_venv)
                if absolute:
                    normalized = absolute
            if normalized != explicit:
                self.restore_command = normalized
            return normalized
        inferred = self.infer_venv_restore_command()
        if inferred:
            normalizer = getattr(self.window, "normalize_restore_command_for_shell", None)
            inferred = normalizer(inferred, self.shell_type) if callable(normalizer) else inferred
            self.restore_command = inferred
        return inferred

    def current_venv_path(self):
        if self.venv_path:
            return self.venv_path
        self.current_restore_command()
        return self.venv_path

    def schedule_restore_command(self, command=None, delay_ms=650):
        text = str(command or "").strip() or self.current_restore_command()
        if not text:
            return False
        # Restore-Timer gehoeren zu EINER Shell-Generation in EINEM Tab.
        # Nach Restart, Engine-Wechsel oder Tab-Schliessung darf ein alter
        # Callback keinen Befehl in eine neue Sitzung senden.
        process = getattr(self, "process", None)
        generation = getattr(self, "_shell_generation", 0)

        def restore_if_current():
            if (getattr(self, "_terminal_cleaned_up", False)
                    or getattr(self, "process", None) is not process
                    or getattr(self, "_shell_generation", 0) != generation):
                return
            self.run_restore_command(text)

        QTimer.singleShot(int(delay_ms), restore_if_current)
        return True

    def is_safe_restore_command(self, command):
        """Beim Restore werden nur venv-Aktivierungen automatisch ausgeführt.

        Gespeicherte letzte Befehle sind reine Historie/Anzeige. Alles, was
        keine venv-Aktivierung ist — insbesondere Befehle, die auf ShellDeck
        selbst zeigen (z.B. "python src/main.py") — wird beim Start, Tab- oder
        Workspace-Restore niemals automatisch erneut ausgeführt.
        """
        text = str(command or "").strip()
        if not text:
            return False
        if command_targets_shelldeck(text):
            return False
        return bool(self.command_looks_like_venv_activation(text))

    def run_restore_command(self, command=None):
        text = str(command or "").strip() or self.current_restore_command()
        if not text:
            return False
        normalizer = getattr(self.window, "normalize_restore_command_for_shell", None)
        if callable(normalizer):
            text = normalizer(text, self.shell_type)
        saved_venv = self.normalize_venv_path(getattr(self, "venv_path", ""))
        if saved_venv and self.command_looks_like_venv_activation(text):
            absolute = self.restore_command_for_venv(saved_venv)
            if absolute:
                text = absolute
        # PTY-Bash erbt VIRTUAL_ENV aus ShellDecks Startumgebung. Ist die
        # identische venv bereits beim Bash-Start aktiv, wuerde die zeitversetzte
        # Restore-Aktivierung nur eine weitere, ueberfluessige Prompt-Zeile
        # erzeugen. Andere Shells/Engines und andere venvs bleiben unberuehrt.
        if (self.process_uses_pty_engine()
                and os.name == "posix"
                and str(self.shell_type or "").lower() == "bash"
                and self.command_looks_like_venv_activation(text)):
            from shelldeck_restore_guard import inherited_venv_already_active
            if inherited_venv_already_active(
                    saved_venv, os.environ.get("VIRTUAL_ENV", "")):
                return False
        if not self.is_safe_restore_command(text):
            self.output_area.append(
                "\n[" + translate("process_ui.restore_blocked", getattr(getattr(self, "window", None), "ui_language", "de")).format(command=text) + "]\n"
            )
            return False
        self.restore_command = text
        if self.client_mode_active:
            return False
        if self.process.state() != QProcess.ProcessState.Running:
            self.process.waitForStarted(2500)
        if self.process.state() != QProcess.ProcessState.Running:
            self.output_area.append("\n[" + translate("process_ui.restore_inactive", getattr(getattr(self, "window", None), "ui_language", "de")) + f"] {text}\n")
            return False
        self.update_working_context_from_shell_command(text)
        self.output_area.append("\n[Restore] " + translate("process_ui.restore_execute", getattr(getattr(self, "window", None), "ui_language", "de")).format(command=text) + "\n")
        self.process.write(self.encode_process_input(text) + b"\n")
        self.process.waitForBytesWritten(1000)
        QTimer.singleShot(250, self.update_input_prompt_label)
        return True

    def show_previous_command(self):
        history = self.tab_history()
        if not history:
            return
        if self.history_index == -1:
            self.current_command = self.pending_command_text()
            self.history_index = len(history) - 1
        elif self.history_index > 0:
            self.history_index -= 1
        self.set_pending_command_text(history[self.history_index])

    def show_next_command(self):
        history = self.tab_history()
        if not history:
            return
        if self.history_index < len(history) - 1:
            self.history_index += 1
            self.set_pending_command_text(history[self.history_index])
        elif self.history_index == len(history) - 1:
            self.history_index = -1
            self.set_pending_command_text(self.current_command)

    def parse_ollama_run_model(self, command):
        text = str(command or "").strip()
        if not text:
            return ""
        try:
            parts = shlex.split(text, posix=False)
        except ValueError:
            parts = text.split()
        if len(parts) == 3 and Path(str(parts[0]).strip('"')).name.lower() == "ollama" and str(parts[1]).lower() == "run":
            return str(parts[2]).strip('"')
        return ""

    def parse_direct_client_command(self, command):
        text = str(command or "").strip()
        if not text:
            return None
        try:
            parts = shlex.split(text, posix=False)
        except ValueError:
            parts = text.split()
        if not parts:
            return None

        executable_text = str(parts[0]).strip('"')
        executable_name = Path(executable_text).name.lower()
        args = [str(part).strip('"') for part in parts[1:]]

        def resolved_program(name):
            return shutil.which(executable_text) or shutil.which(name) or executable_text

        python_names = {"python", "python.exe", "python3", "python3.exe", "py", "py.exe"}
        if executable_name in python_names:
            interactive = len(args) == 0 or any(arg.lower() == "-i" for arg in args)
            if not interactive:
                return None
            normalized_args = list(args)
            if not any(arg.lower() == "-i" for arg in normalized_args):
                normalized_args.insert(0, "-i")
            if executable_name not in {"py", "py.exe"} and not any(arg.lower() == "-u" for arg in normalized_args):
                normalized_args.insert(0, "-u")
            return {
                "program": resolved_program(executable_name),
                "args": normalized_args,
                "label": "Python",
                "exit_command": "exit()",
            }

        if executable_name in {"node", "node.exe"}:
            # Node.js erkennt bei QProcess-Pipes nicht immer automatisch einen
            # interaktiven REPL. Mit -i wird der REPL-Modus erzwungen, damit
            # Eingaben sofort ausgeführt werden und .exit zuverlässig beendet.
            normalized_args = list(args)
            if normalized_args and not all(str(arg).lower() in {"-i", "--interactive"} for arg in normalized_args):
                return None
            if not any(str(arg).lower() in {"-i", "--interactive"} for arg in normalized_args):
                normalized_args.insert(0, "-i")
            return {
                "program": resolved_program(executable_name),
                "args": normalized_args,
                "label": "Node.js",
                "exit_command": ".exit",
            }

        sql_clients = {
            "sqlite3": ("SQLite", ".exit"),
            "sqlite3.exe": ("SQLite", ".exit"),
            "psql": ("PostgreSQL", "\\q"),
            "psql.exe": ("PostgreSQL", "\\q"),
            "mysql": ("MySQL", "quit"),
            "mysql.exe": ("MySQL", "quit"),
            "mariadb": ("MariaDB", "quit"),
            "mariadb.exe": ("MariaDB", "quit"),
            "sqlcmd": ("SQLCMD", "exit"),
            "sqlcmd.exe": ("SQLCMD", "exit"),
        }
        if executable_name in sql_clients:
            label, exit_command = sql_clients[executable_name]
            return {
                "program": resolved_program(executable_name),
                "args": args,
                "label": label,
                "exit_command": exit_command,
            }

        return None

    def start_direct_client_process(self, client_info):
        if not isinstance(client_info, dict):
            return False
        program = str(client_info.get("program", "") or "").strip()
        args = list(client_info.get("args", []) or [])
        label = str(client_info.get("label", "Client") or "Client")
        if not program:
            return False

        if self.client_process is not None:
            self.stop_client_process()

        self.direct_client_label = label
        self.direct_client_start_error_reported = False
        self.client_process = QProcess(self)
        self.client_process.readyReadStandardOutput.connect(self.handle_client_stdout)
        self.client_process.readyReadStandardError.connect(self.handle_client_stderr)
        self.client_process.finished.connect(self.handle_client_finished)
        self.client_process.errorOccurred.connect(self.handle_client_error)
        working_dir = self.refresh_current_working_directory()
        if working_dir and Path(working_dir).exists():
            self.client_process.setWorkingDirectory(working_dir)

        self.client_process.start(program, args)
        if not self.client_process.waitForStarted(2500):
            error_text = self.client_process.errorString() if self.client_process is not None else translate("client_ui.unknown", getattr(getattr(self, "window", None), "ui_language", "de"))
            self.direct_client_start_error_reported = True
            self.output_area.append(self.direct_client_start_error_message(label, program, error_text))
            self.client_process.deleteLater()
            self.client_process = None
            return False

        self.direct_client_exit_command = str(client_info.get("exit_command", "exit") or "exit")
        self.output_area.append(
            "\n[" + translate("client_ui.started", getattr(getattr(self, "window", None), "ui_language", "de")).format(name=label) + "]\n"
        )
        self.set_client_mode(True, label, kind="direct_process")
        return True

    def direct_client_start_error_message(self, label, program, error_text):
        label = str(label or "Client").strip() or "Client"
        program = str(program or "").strip()
        error_text = str(error_text or translate("client_ui.unknown", getattr(getattr(self, "window", None), "ui_language", "de"))).strip()
        lower_label = label.lower()
        lower_program = Path(program).name.lower()

        hint = ""
        if lower_label == "sqlite" or lower_program in {"sqlite3", "sqlite3.exe"}:
            hint = "\n" + translate("client_ui.sqlite_hint", getattr(getattr(self, "window", None), "ui_language", "de"))
        elif lower_label == "python" or lower_program in {"python", "python.exe", "python3", "python3.exe", "py", "py.exe"}:
            hint = "\n" + translate("client_ui.python_hint", getattr(getattr(self, "window", None), "ui_language", "de"))
        elif lower_label == "node.js" or lower_program in {"node", "node.exe"}:
            hint = "\n" + translate("client_ui.node_hint", getattr(getattr(self, "window", None), "ui_language", "de"))

        return "\n[" + translate("client_ui.error", getattr(getattr(self, "window", None), "ui_language", "de")) + "] " + translate("client_ui.start_error", getattr(getattr(self, "window", None), "ui_language", "de")).format(name=label, error=error_text) + hint + "\n"

    def stop_client_process(self, fast=False):
        if self.client_process is None:
            return
        if self.client_process.state() == QProcess.ProcessState.Running:
            self.finish_process_quickly(self.client_process, fast=fast)
        self.client_process.deleteLater()
        self.client_process = None

    def send_direct_client_input(self, text):
        payload = str(text or "").rstrip("\n")
        if not payload:
            return
        if self.client_process is None or self.client_process.state() != QProcess.ProcessState.Running:
            self.output_area.append("\n[" + translate("client_ui.ended_process", getattr(getattr(self, "window", None), "ui_language", "de")) + "]\n")
            self.set_client_mode(False)
            return

        if self.is_client_exit_command(payload):
            exit_command = getattr(self, "direct_client_exit_command", "exit") or "exit"
            self.client_process.write(exit_command.encode() + b"\n")
            self.client_process.waitForBytesWritten(1000)
            self.input_line.clear()
            return

        self.add_command_history(payload)
        self.update_restore_command_from_command(payload)
        self.history_index = -1
        self.current_command = ""
        self.client_process.write(payload.encode() + b"\n")
        self.client_process.waitForBytesWritten(1000)
        self.input_line.clear()

    def handle_client_stdout(self):
        if self.client_process is None:
            return
        data = self._decode_process_output(self.client_process.readAllStandardOutput())
        self.queue_terminal_output(data)

    def handle_client_stderr(self):
        if self.client_process is None:
            return
        data = self._decode_process_output(self.client_process.readAllStandardError())
        self.queue_terminal_output(data, self.terminal_stderr_color())

    def handle_client_finished(self, exit_code, exit_status):
        label = self.client_mode_name or "Client"
        self.queue_terminal_output("\n[" + translate("client_ui.finished", getattr(getattr(self, "window", None), "ui_language", "de")).format(name=label, code=exit_code) + "]\n")
        if self.client_process is not None:
            self.client_process.deleteLater()
            self.client_process = None
        if self.client_mode_kind == "direct_process":
            self.set_client_mode(False)

    def handle_client_error(self, error):
        if self.direct_client_start_error_reported:
            return
        label = self.client_mode_name or self.direct_client_label or "Client"
        message = self.client_process.errorString() if self.client_process is not None else translate("client_ui.unknown", getattr(getattr(self, "window", None), "ui_language", "de"))
        self.output_area.append(self.direct_client_start_error_message(label, "", message))
        if self.client_mode_kind == "direct_process":
            self.set_client_mode(False)

    def quote_argument_for_shell(self, text):
        value = str(text or "")
        lower_shell = str(self.shell_type or "").lower()
        if sys.platform == "win32" and lower_shell in {"powershell", "pwsh"}:
            return "'" + value.replace("'", "''") + "'"
        if sys.platform == "win32" and lower_shell == "cmd":
            return '"' + value.replace('"', '\\"') + '"'
        return "'" + value.replace("'", "'\\''") + "'"

    def start_ollama_prompt_mode(self, model_name, system_prompt=""):
        self.ollama_model = str(model_name or "").strip()
        self.ollama_context = []
        self.ollama_system_prompt = normalize_system_prompt(system_prompt)
        if not self.ollama_model:
            return False
        note = translate("ai_ui.started", getattr(getattr(self, "window", None), "ui_language", "de")).format(model=self.ollama_model)
        if self.ollama_system_prompt:
            note += " (" + translate("ai_ui.system_active", getattr(getattr(self, "window", None), "ui_language", "de")) + ")"
        self.output_area.append("\n[" + note + "]\n")
        self.set_client_mode(True, f"Ollama: {self.ollama_model}", kind="ollama_api")
        return True

    def send_ollama_prompt(self, text):
        prompt = str(text or "").strip()
        if not prompt:
            return
        if self.is_client_exit_command(prompt):
            self.input_line.clear()
            self.output_area.append("\n[" + translate("ai_ui.api_ended", getattr(getattr(self, "window", None), "ui_language", "de")) + "]\n")
            self.set_client_mode(False)
            return
        if self.ollama_worker is not None and self.ollama_worker.isRunning():
            self.output_area.append("\n[" + translate("ai_ui.busy", getattr(getattr(self, "window", None), "ui_language", "de")) + "]\n")
            return
        self.add_command_history(prompt)
        self.history_index = -1
        self.current_command = ""
        self.output_area.append("\n" + translate("ai_ui.you", getattr(getattr(self, "window", None), "ui_language", "de")) + f" → {prompt}\n")
        self.input_line.clear()
        self.execute_button.setEnabled(False)
        self.execute_button.setText(translate("ai_ui.responding", getattr(getattr(self, "window", None), "ui_language", "de")))
        self.window.statusBar().showMessage(translate("ai_ui.responding_model", getattr(getattr(self, "window", None), "ui_language", "de")).format(model=self.ollama_model))

        self.ollama_worker = OllamaApiWorker(
            self.ollama_model,
            prompt,
            context=self.ollama_context,
            system_prompt=self.ollama_system_prompt,
            parent=self,
        )
        self.ollama_worker.response_ready.connect(self.handle_ollama_response)
        self.ollama_worker.error_ready.connect(self.handle_ollama_error)
        self.ollama_worker.finished.connect(self.handle_ollama_finished)
        self.ollama_worker.start()

    def handle_ollama_response(self, answer, context):
        if isinstance(context, list):
            self.ollama_context = context
        text = str(answer or "").strip()
        if text:
            self.last_ollama_code_blocks = extract_code_blocks(text)
            html = ollama_answer_to_html(text, getattr(getattr(self, "window", None), "ui_language", "de"))
            if html and len(html) <= OLLAMA_HTML_INLINE_RENDER_LIMIT and len(text) <= OLLAMA_HTML_INLINE_RENDER_LIMIT:
                cursor = QTextCursor(self.output_area.document())
                insert_position = self.inline_output_insert_position()
                if insert_position is None:
                    cursor.movePosition(QTextCursor.MoveOperation.End)
                else:
                    cursor.setPosition(insert_position)
                cursor.insertHtml(html)
                cursor.insertText("\n")
                self.output_area.moveCursor(QTextCursor.MoveOperation.End)
                self.output_area.ensureCursorVisible()
            else:
                self.queue_terminal_output(f"\nOllama → {text}\n")
        else:
            self.output_area.append("\n[" + translate("ai_ui.empty", getattr(getattr(self, "window", None), "ui_language", "de")) + "]\n")

    def copy_ollama_code_block(self, index=-1):
        if not self.last_ollama_code_blocks:
            self.window.show_status(translate("ai_ui.no_code", getattr(getattr(self, "window", None), "ui_language", "de")))
            return
        try:
            block_index = int(index)
        except (TypeError, ValueError):
            block_index = -1
        if block_index < 0 or block_index >= len(self.last_ollama_code_blocks):
            block_index = len(self.last_ollama_code_blocks) - 1
        block = self.last_ollama_code_blocks[block_index]
        QApplication.clipboard().setText(str(block.get("code", "") or ""))
        language = str(block.get("language", "Code") or "Code")
        self.window.show_status(translate("ai_ui.code_copied", getattr(getattr(self, "window", None), "ui_language", "de")).format(name=language))

    def copy_last_ollama_code_block(self):
        self.copy_ollama_code_block(-1)

    def handle_ollama_error(self, message):
        self.output_area.append("\n[" + translate("ai_ui.error", getattr(getattr(self, "window", None), "ui_language", "de")) + f"] {message}\n")

    def handle_ollama_finished(self):
        if self.client_mode_active and self.client_mode_kind == "ollama_api":
            self.execute_button.setEnabled(True)
            self.execute_button.setText(self.client_send_button_text())
            self.window.statusBar().showMessage(translate("client_ui.active", getattr(getattr(self, "window", None), "ui_language", "de")).format(name=f"Ollama: {self.ollama_model}"))
        else:
            self.execute_button.setEnabled(True)
            self.execute_button.setText(translate("client_ui.execute", getattr(getattr(self, "window", None), "ui_language", "de")))
        if self.ollama_worker is not None:
            self.ollama_worker.deleteLater()
            self.ollama_worker = None
        self.client_process = None

    def stop_ollama_response(self):
        if self.ollama_worker is None or not self.ollama_worker.isRunning():
            self.window.show_status(translate("ai_ui.no_response", getattr(getattr(self, "window", None), "ui_language", "de")))
            return
        self.stop_ollama_worker(fast=True)
        self.execute_button.setEnabled(True)
        self.execute_button.setText(self.client_send_button_text())
        self.output_area.append("\n[" + translate("ai_ui.stopped", getattr(getattr(self, "window", None), "ui_language", "de")) + "]\n")
        self.window.show_status(translate("ai_ui.stopped", getattr(getattr(self, "window", None), "ui_language", "de")))

    def is_client_exit_command(self, text):
        command = str(text or "").strip().lower()
        return command in {"/bye", "/exit", "exit", "quit", ".exit"}

    def detect_client_mode_name(self, command):
        text = str(command or "").strip()
        if not text:
            return ""

        try:
            parts = shlex.split(text, posix=False)
        except ValueError:
            parts = text.split()

        if not parts:
            return ""

        executable = Path(str(parts[0]).strip('"')).name.lower()
        lower_text = text.lower()

        if executable == "ollama" and len(parts) >= 3 and str(parts[1]).lower() == "run":
            # "ollama run <model> <prompt>" is usually a one-shot request.
            # "ollama run <model>" starts an interactive client.
            if len(parts) <= 3:
                model_name = str(parts[2]).strip('"')
                return f"Ollama: {model_name}"
            return ""

        if executable in {"python", "python.exe", "python3", "python3.exe", "py", "py.exe"}:
            if len(parts) == 1 or any(str(part).lower() == "-i" for part in parts[1:]):
                return "Python"

        if executable in {"node", "node.exe"}:
            if len(parts) == 1:
                return "Node.js"

        sql_clients = {
            "sqlite3": "SQLite",
            "sqlite3.exe": "SQLite",
            "psql": "PostgreSQL",
            "psql.exe": "PostgreSQL",
            "mysql": "MySQL",
            "mysql.exe": "MySQL",
            "mariadb": "MariaDB",
            "mariadb.exe": "MariaDB",
        }
        if executable in sql_clients:
            return sql_clients[executable]

        if lower_text.startswith("sqlcmd"):
            return "SQL"

        return ""

    def client_send_button_text(self):
        label = (self.client_mode_name or "Client").strip()
        kind = (self.client_mode_kind or "").strip()
        if kind in {"ollama_prompt", "ollama_api"}:
            return translate("client_ui.send_ollama", getattr(getattr(self, "window", None), "ui_language", "de"))
        if kind == "direct_process":
            clean = label.replace(":", "").strip() or "Client"
            return translate("client_ui.send_named", getattr(getattr(self, "window", None), "ui_language", "de")).format(name=clean)
        return translate("client_ui.send", getattr(getattr(self, "window", None), "ui_language", "de"))

    def refresh_ui_direction(self, language):
        if self._direction_scope is not None:
            self._direction_scope.set_language(language)
        else:
            apply_ui_direction(self, language)

    def refresh_terminal_language(self):
        language = getattr(getattr(self, "window", None), "ui_language", "de")
        refresh_direction = getattr(self, "refresh_ui_direction", None)
        if callable(refresh_direction):
            refresh_direction(language)
        self.command_task_header.setToolTip(translate("terminal_ui.recent_tip", language))
        self.command_task_list.setToolTip(translate("terminal_ui.table_tip", language))
        self.command_task_list.setHorizontalHeaderLabels([
            translate("hist.status", language), translate("hist.command", language),
            translate("hist.time", language), translate("hist.duration", language),
            translate("hist.folder", language)])
        self.update_command_task_header_label()
        # Refresh existing display rows, including those restored from history.
        # Do not recreate the table, alter task status, or touch shell input.
        for task in getattr(self, "command_tasks", ()):
            self.update_command_task_item(task)
        self.input_line.setToolTip(translate("terminal_ui.input_tip", language))
        self.execute_button.setToolTip(translate("terminal_ui.execute_tip", language))
        if getattr(self, "password_prompt_active", False):
            self.input_line.setPlaceholderText(translate("terminal_ui.pass_placeholder", language))
            self.execute_button.setText(translate("terminal_ui.pass_send", language))
            self.input_prompt_label.setText(translate("terminal_ui.pass_expected", language))
            self.input_prompt_label.setToolTip(translate("terminal_ui.pass_raw", language))
        elif getattr(self, "interaction_prompt_active", False):
            question = getattr(self, "_interaction_prompt_text", "")
            if question:
                self.input_line.setPlaceholderText(translate("terminal_ui.answer_placeholder", language))
                self.execute_button.setText(translate("terminal_ui.answer_send", language))
                self.input_prompt_label.setText(translate("terminal_ui.answer_expected", language).format(question=question))
                self.input_prompt_label.setToolTip(question)
            else:
                self.input_line.setPlaceholderText(translate("terminal_ui.raw_placeholder", language))
                self.execute_button.setText(translate("terminal_ui.input_send", language))
                self.input_prompt_label.setText(translate("terminal_ui.answer_process", language))
                self.input_prompt_label.setToolTip(translate("terminal_ui.raw_next", language))
        elif not getattr(self, "client_mode_active", False):
            self.execute_button.setText(translate("client_ui.execute", language))
        # Only known attachment placeholders and process-status labels are replaced.
        # Do not infer input mode from translated text or modify user input.
        from shelldeck_i18n import LANGUAGES
        if not (getattr(self, "password_prompt_active", False) or
                getattr(self, "interaction_prompt_active", False)):
            current = self.input_line.placeholderText()
            if any(current == translate("terminal_ui.attach_question", code) for code in LANGUAGES):
                self.input_line.setPlaceholderText(translate("terminal_ui.attach_question", language))
            prompt = self.input_prompt_label.text()
            if any(prompt == translate("terminal_ui.process_active", code) for code in LANGUAGES):
                self.input_prompt_label.setText(translate("terminal_ui.process_active", language))
                self.input_prompt_label.setToolTip(translate("terminal_ui.process_tip", language))
        grid = getattr(self, "terminal_grid", None)
        refresh_diagnostic = getattr(grid, "refresh_diagnostic_language", None)
        if callable(refresh_diagnostic):
            refresh_diagnostic()
        refresh_assist = getattr(self, "refresh_assist_language", None)
        if callable(refresh_assist):
            refresh_assist()
        panel = getattr(self, "command_editor", None)
        if panel is not None:
            panel.refresh_language()

    def refresh_client_language(self):
        if not self.client_mode_active:
            return
        language = getattr(getattr(self, "window", None), "ui_language", "de")
        worker = self.ollama_worker
        if worker is not None and worker.isRunning():
            self.execute_button.setText(translate("ai_ui.responding", language))
        else:
            self.execute_button.setText(self.client_send_button_text())
        # Only replace a known client placeholder; attachment and password
        # prompts must not be overwritten. No process or input manipulation.
        from shelldeck_i18n import LANGUAGES
        current = self.input_line.placeholderText()
        for code in LANGUAGES:
            old_label = self.client_mode_name or translate("client_ui.interactive", code)
            if current == translate("client_ui.input", code).format(name=old_label):
                label = self.client_mode_name or translate("client_ui.interactive", language)
                self.input_line.setPlaceholderText(translate("client_ui.input", language).format(name=label))
                break

    def set_client_mode(self, active, name="", kind=""):
        self.client_mode_active = bool(active)
        self.client_mode_name = str(name or "").strip()
        self.client_mode_kind = str(kind or "").strip() if self.client_mode_active else ""

        # Ollama-Antworten enthalten formatiertes HTML und Codeblöcke.
        # Der Terminal-Syntaxhighlighter würde diese HTML-Formatierung teilweise
        # überschreiben und erzeugt dann unruhige Zeilenfarben. Deshalb wird er
        # nur für echte Shell-/Client-Ausgaben verwendet, nicht im Ollama-Chat.
        if self.client_mode_active and self.client_mode_kind == "ollama_api":
            if self.highlighter.document() is not None:
                self.highlighter.setDocument(None)
        elif self.highlighter.document() is None:
            self.restore_terminal_highlighter_if_safe()

        if self.client_mode_active:
            label = self.client_mode_name or translate("client_ui.interactive", getattr(getattr(self, "window", None), "ui_language", "de"))
            self.execute_button.setText(self.client_send_button_text())
            self.input_line.setPlaceholderText(translate("client_ui.input", getattr(getattr(self, "window", None), "ui_language", "de")).format(name=label))
            self.window.statusBar().showMessage(translate("client_ui.active", getattr(getattr(self, "window", None), "ui_language", "de")).format(name=label))
        else:
            self.client_mode_name = ""
            self.client_mode_kind = ""
            self.ollama_model = ""
            self.ollama_context = []
            self.ollama_system_prompt = ""
            self.execute_button.setEnabled(True)
            self.execute_button.setText(translate("client_ui.execute", getattr(getattr(self, "window", None), "ui_language", "de")))
            self.input_line.setPlaceholderText("")
            self.interaction_prompt_active = False
            self._interaction_prompt_tail = ""
            self._interaction_prompt_text = ""
            self._awaiting_command_completion = False
            engine_label = self.window.terminal_engine_label_for_process(getattr(self, "process", None))
            self.window.statusBar().showMessage(translate("status.backend", getattr(getattr(self, "window", None), "ui_language", "de")).format(backend=self.window.shell_backend_label(self.shell_type), engine=engine_label))

    def password_prompt_patterns(self):
        """Erkennungsregeln für interaktive Passwortabfragen.

        sudo/ssh/passphrase-Prompts schreiben bewusst kein lokales Echo. ShellDeck
        nutzt dafür keinen normalen Befehlsmodus, sondern sendet die nächste
        Eingabe roh an den laufenden PTY/QProcess. So werden Vorbefehle,
        Verlauf, Kontext-Probes und Log-Ausgabe nicht mit dem Passwort vermischt.

        Die Muster sind absichtlich tolerant: lokalisierte sudo-Ausgaben können
        durch Terminal-Encoding/Font-Fallbacks leicht anders aussehen
        (z.B. "Passwort fuer", "Passwort für" oder mojibake). Entscheidend ist,
        dass eine frische Zeile wie ein Passwort-Prompt endet.
        """
        return [
            re.compile(r"(?:^|\n)\s*\[sudo\].{0,160}(?:password|passwort|kennwort|passphrase).{0,160}:\s*$", re.IGNORECASE | re.DOTALL),
            re.compile(r"(?:^|\n)\s*(?:password|passwort|kennwort)\s*(?:for|fuer|für)?\s*[^:\n]*:\s*$", re.IGNORECASE),
            re.compile(r"(?:^|\n)\s*enter\s+passphrase\s+for\s+[^:\n]+:\s*$", re.IGNORECASE),
            re.compile(r"(?:^|\n)\s*passphrase\s*(?:for)?\s*[^:\n]*:\s*$", re.IGNORECASE),
        ]

    def output_contains_password_prompt(self, text):
        value = str(text or "")
        if not value.strip():
            return False
        tail = value[-2000:]
        return any(pattern.search(tail) for pattern in self.password_prompt_patterns())

    def visible_output_waits_for_password(self):
        """Return True if the terminal tail currently ends in a password prompt.

        Wichtig ist terminal_output_text_for_state_checks(): Ausgabe wird ueber
        _output_queue verzoegert gezeichnet. Wurde nur output_area geprueft,
        stand der gerade eingetroffene sudo-Prompt dort noch nicht — dann setzte
        refresh_password_prompt_state_after_output() den Passwortmodus sofort
        wieder zurueck und show_password_prompt_dialog() brach nach seinen
        180 ms ab. Der maskierte Dialog erschien nie und das Passwort musste ins
        normale, unmaskierte Eingabefeld getippt werden.
        """
        try:
            return self.output_contains_password_prompt(self.terminal_output_text_for_state_checks())
        except Exception:
            return False

    def handle_possible_password_prompt(self, text):
        # PTY-Ausgaben kommen oft in kleinen Chunks. Bei sudo kann die aktuelle
        # Ausgabe nur das Ende des Prompts enthalten, waehrend der Anfang bereits
        # im QTextEdit steht. Deshalb gegen Chunk + sichtbares Terminalende
        # pruefen, nicht nur gegen den aktuellen Chunk. Zusaetzlich merken wir
        # einen kleinen Tail, weil sudo den Prompt typischerweise ohne Newline
        # ausgibt und Qt/PTY ihn in mehrere readyRead-Ereignisse aufteilen kann.
        combined = str(getattr(self, "_password_prompt_tail", "") or "") + str(text or "")
        try:
            current_tail = self.terminal_output_text_for_state_checks()[-2000:]
            combined = current_tail + combined
        except Exception:
            pass
        self._password_prompt_tail = combined[-3000:]
        if not self.output_contains_password_prompt(combined):
            return
        self.activate_password_prompt_mode(open_dialog=True)

    def _set_password_input_buffer(self, value: str) -> None:
        """Speichert eine Passworteingabe nur intern und zeigt ausschließlich Maskenzeichen."""
        value = str(value or "")
        self._password_input_buffer = value
        masked = "•" * len(value)
        try:
            if self.inline_mode_active() and self.inline_markers_valid():
                self.set_inline_input_text(masked)
            elif getattr(self, "input_line", None) is not None:
                self.input_line.setPlainText(masked)
                self.input_line.moveCursor(QTextCursor.MoveOperation.End)
        except Exception:
            pass

    def _clear_password_input_buffer(self) -> None:
        self._password_input_buffer = ""
        try:
            if self.inline_mode_active() and self.inline_markers_valid():
                self.set_inline_input_text("")
            elif getattr(self, "input_line", None) is not None:
                self.input_line.clear()
        except Exception:
            pass

    def _handle_password_key_event(self, event) -> bool:
        """Verarbeitet Passwort-Tasten ohne Klartext in QTextEdit/QPlainTextEdit einzufügen."""
        if not (self.password_prompt_active or self.visible_output_waits_for_password()):
            return False

        if not self.password_prompt_active:
            self.activate_password_prompt_mode(open_dialog=True)

        key = event.key()
        modifiers = event.modifiers()
        ctrl = bool(modifiers & Qt.KeyboardModifier.ControlModifier)

        if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            password = str(getattr(self, "_password_input_buffer", "") or "")
            if password and self.visible_output_waits_for_password():
                self.send_password_input(password)
            else:
                self._clear_password_input_buffer()
            return True

        if key == Qt.Key.Key_Backspace:
            self._set_password_input_buffer(str(getattr(self, "_password_input_buffer", "") or "")[:-1])
            return True

        if key == Qt.Key.Key_Delete:
            return True

        if ctrl and key == Qt.Key.Key_V:
            pasted = QApplication.clipboard().text() or ""
            pasted = pasted.replace("\r", "").replace("\n", "")
            self._set_password_input_buffer(str(getattr(self, "_password_input_buffer", "") or "") + pasted)
            return True

        if ctrl and key in (Qt.Key.Key_C, Qt.Key.Key_X, Qt.Key.Key_A):
            # Passworttext wird weder kopiert noch ausgeschnitten/markiert.
            return True

        text = event.text()
        if text and text.isprintable() and not (modifiers & (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.AltModifier | Qt.KeyboardModifier.MetaModifier)):
            self._set_password_input_buffer(str(getattr(self, "_password_input_buffer", "") or "") + text)
            return True

        # Navigation u.ä. nicht an den normalen Editor durchreichen.
        return True

    def activate_password_prompt_mode(self, *, open_dialog=True):
        if getattr(self, "client_mode_active", False):
            return False
        self.password_prompt_active = True
        self._clear_password_input_buffer()
        self.input_line.setPlaceholderText(translate("terminal_ui.pass_placeholder", getattr(getattr(self, "window", None), "ui_language", "de")))
        self.execute_button.setText(translate("terminal_ui.pass_send", getattr(getattr(self, "window", None), "ui_language", "de")))
        self.execute_button.setEnabled(True)
        if open_dialog and not getattr(self, "_password_dialog_open", False):
            # sudo gibt den Prompt ohne Zeilenumbruch aus. Ein kurzer Delay sorgt
            # dafuer, dass der Prompt sichtbar ist, bevor der Dialog den Fokus
            # nimmt. Dadurch entstehen keine leeren/versehentlichen Antworten.
            QTimer.singleShot(180, self.show_password_prompt_dialog)
        return True

    def reset_password_prompt_mode(self, status_message=""):
        """Return the tab to normal command mode after a password prompt ended.

        This is intentionally separate from set_client_mode(False), because
        sudo/ssh password prompts are not a real ShellDeck client mode. It also
        prevents a stale password dialog from sending text after sudo has
        already finished and the shell prompt is visible again.
        """
        self.password_prompt_active = False
        self._password_prompt_tail = ""
        self._clear_password_input_buffer()
        self.input_line.setPlaceholderText("")
        self.execute_button.setText(translate("client_ui.execute", getattr(getattr(self, "window", None), "ui_language", "de")))
        self.execute_button.setEnabled(True)
        if status_message:
            try:
                self.window.show_status(status_message)
            except Exception:
                pass

    def password_prompt_still_visible(self):
        return self.password_prompt_active and self.visible_output_waits_for_password()

    def refresh_password_prompt_state_after_output(self):
        """Clear stale password mode once normal command output/prompt appears."""
        if not getattr(self, "password_prompt_active", False):
            return
        if getattr(self, "_password_dialog_open", False):
            # The dialog may still be open while sudo already finished. Do not
            # close it forcefully here; send_password_input() will reject stale
            # input before anything can be written to the shell.
            return
        # queue_terminal_output() schreibt absichtlich gepuffert. Direkt nach
        # readyRead kann der Prompt deshalb schon im Rohdaten-Tail erkannt sein,
        # aber noch nicht im QTextEdit stehen. In diesem kurzen Fenster darf der
        # Passwortmodus nicht sofort wieder zurückgesetzt werden.
        if self.output_contains_password_prompt(getattr(self, "_password_prompt_tail", "")):
            return
        if not self.visible_output_waits_for_password():
            self.reset_password_prompt_mode()

    def show_password_prompt_dialog(self):
        if not getattr(self, "password_prompt_active", False):
            return
        if getattr(self, "_password_dialog_open", False):
            return
        if self.process is None or self.process.state() != QProcess.ProcessState.Running:
            self.reset_password_prompt_mode()
            return
        if not self.visible_output_waits_for_password():
            # A delayed dialog can become stale if the command already finished
            # or if sudo accepted a password entered through the lower field.
            self.reset_password_prompt_mode()
            return

        self._password_dialog_open = True
        dialog = QDialog(self)
        dialog.setWindowTitle(translate("terminal_ui.pass_title", getattr(getattr(self, "window", None), "ui_language", "de")))
        dialog.setModal(True)

        layout = QVBoxLayout(dialog)
        label = QLabel(
            translate("terminal_ui.pass_explain", getattr(getattr(self, "window", None), "ui_language", "de"))
        )
        label.setWordWrap(True)
        layout.addWidget(label)

        password_edit = QLineEdit(dialog)
        password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        password_edit.setPlaceholderText(translate("terminal_ui.pass_enter", getattr(getattr(self, "window", None), "ui_language", "de")))
        layout.addWidget(password_edit)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            parent=dialog,
        )
        from shelldeck_i18n_dialogs import localize_dialog_buttons
        localize_dialog_buttons(dialog, getattr(getattr(self, "window", None), "ui_language", "de"))
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        QTimer.singleShot(0, password_edit.setFocus)
        try:
            result = dialog.exec()
            if result == QDialog.DialogCode.Accepted:
                password = password_edit.text()
                if password:
                    # Before sending, verify again that the terminal still ends
                    # in a password prompt. This prevents a delayed/stale dialog
                    # from turning the password into a normal shell command after
                    # sudo has already completed.
                    if self.visible_output_waits_for_password():
                        self.send_password_input(password)
                    else:
                        self.reset_password_prompt_mode(translate("terminal_ui.pass_stale", getattr(getattr(self, "window", None), "ui_language", "de")))
                else:
                    # Leere OK-Klicks nicht als Passwort senden. Genau das kann
                    # bei sudo sonst wie ein falscher erster Versuch wirken und
                    # eine zweite Passwortabfrage erzeugen.
                    self.window.show_status(translate("terminal_ui.pass_empty", getattr(getattr(self, "window", None), "ui_language", "de")))
                    if self.visible_output_waits_for_password():
                        self.activate_password_prompt_mode(open_dialog=False)
                    else:
                        self.reset_password_prompt_mode()
            else:
                self.output_area.append("\n[" + translate("terminal_ui.pass_cancel", getattr(getattr(self, "window", None), "ui_language", "de")) + "]\n")
                self.reset_password_prompt_mode()
        finally:
            self._password_dialog_open = False

    def send_password_input(self, password):
        if self.process is None or self.process.state() != QProcess.ProcessState.Running:
            self.output_area.append("\n" + translate("terminal_ui.pass_inactive", getattr(getattr(self, "window", None), "ui_language", "de")) + "\n")
            self.reset_password_prompt_mode()
            return
        if not self.visible_output_waits_for_password():
            # The prompt has disappeared since the dialog/input mode was opened.
            # Do not write the secret to the normal shell.
            self.reset_password_prompt_mode(translate("terminal_ui.pass_stale", getattr(getattr(self, "window", None), "ui_language", "de")))
            return
        payload = str(password or "") + "\n"
        self.process.write(self.encode_process_input(payload))
        self.process.waitForBytesWritten(1000)
        self.reset_password_prompt_mode(translate("terminal_ui.pass_sent", getattr(getattr(self, "window", None), "ui_language", "de")))

    def shell_prompt_patterns(self):
        return [
            re.compile(r"(?:^|\n)\s*PS\s+[^\r\n>]+>\s*$"),
            re.compile(r"(?:^|\n)\s*\([^\r\n()]+\)\s*PS\s+[^\r\n>]+>\s*$"),
            re.compile(r"(?:^|\n)\s*[A-Za-z]:[\\/][^\r\n>]*>\s*$"),
            # The Rust CLI prints its absolute working directory as ``PATH >``.
            # Recognize this prompt on POSIX and Windows so command completion
            # returns control to ShellDeck's input line.
            re.compile(r"(?:^|\n)\s*(?:[A-Za-z]:[\\/]|/|\\\\)[^\r\n]*\s>\s*$"),
            # Virtuelle Umgebungen koennen mehrfach aktiviert sein und auch
            # geschachtelte Klammern im Prompt erzeugen, etwa:
            #   ((.venv_A)) ((.venv) ) name@host:~/projekt$
            # Der alte Ausdruck erlaubte genau *eine* ungeklammerte venv.
            # Dadurch blieb QProcess nach einem fertigen Befehl faelschlich im
            # interaktiven Antwortmodus, der Vorbefehle bewusst umgeht.
            # Die Klammer-Praefixe werden zeilenbegrenzt und einzeln beschraenkt;
            # vor dem name@host:pfad-Suffix muss weiterhin ein gueltiger
            # Prompt-Aufbau stehen.
            re.compile(
                r"(?:^|\n)\s*(?:\([^\r\n]{1,100}\)\s*)*"
                r"[^@\s:\r\n]+@[^:\r\n]+:[^\r\n#$]*[#$]\s*$"
            ),
            # Bash/sh ohne eigenes PS1 — genau das liefert
            # shell_start_args() mit "--noprofile --norc":
            #   "bash-5.2$", "sh-5.2#", "(.venv) bash-5.2$"
            # Ohne dieses Muster galt der zurueckgekehrte Prompt nie als
            # erkannt. _awaiting_command_completion blieb dann dauerhaft True,
            # das Terminal hing im Antwortmodus fest, und jede weitere Eingabe
            # ging roh an die Shell — ohne cls/clear-Uebersetzung, ohne
            # Historie und ohne Ordneranzeige.
            re.compile(
                r"(?:^|\n)\s*(?:\([^\r\n]{0,80}\)\s*)?"
                r"(?:bash|sh|dash|ksh|zsh|fish)-[0-9][0-9.a-zA-Z]*\s*[#$%]\s*$",
                re.IGNORECASE,
            ),
            # Minimalprompt, z.B. "$ ", "# ", "% " oder "(.venv) $ ".
            re.compile(r"(?:^|\n)\s*(?:\([^\r\n()]*\)\s*)?[#$%]\s*$"),
        ]

    def output_ends_with_shell_prompt(self, text):
        value = str(text or "")
        if not value.strip():
            return False
        tail = value[-2500:]
        return any(pattern.search(tail) for pattern in self.shell_prompt_patterns())

    def output_ends_with_continuation_prompt(self, text):
        value = str(text or "")
        if not value.strip():
            return False
        tail = value[-1200:].replace("\r", "\n")
        lines = [line.rstrip() for line in tail.split("\n") if line.strip()]
        if not lines:
            return False
        last = lines[-1]
        return bool(re.search(r"^(?:>>|\.\.>|>>>|\.\.\.|dquote>|quote>|pipe>)\s*$", last, re.IGNORECASE))

    def terminal_document_tail(self, limit=TERMINAL_STATE_TAIL_CHARS, *, end_position=None):
        """Begrenzten Dokumentausschnitt lesen, statt alles zuPlainText().

        QTextDocument kann zehntausende Scrollback-Blöcke enthalten. Ein
        QTextCursor selektiert nur das fuer Prompt-Pruefungen benoetigte Ende.
        Die Qt-internen Absatztrenner werden in Newlines zurueckuebersetzt.
        """
        cursor = QTextCursor(self.output_area.document())
        if end_position is None:
            cursor.movePosition(QTextCursor.MoveOperation.End)
            end = cursor.position()
        else:
            end = max(0, min(int(end_position), cursor.document().characterCount() - 1))
            cursor.setPosition(end)
        cursor.setPosition(max(0, end - max(0, int(limit))), QTextCursor.MoveMode.KeepAnchor)
        return cursor.selectedText().replace("\u2029", "\n")

    def output_tail_context(self, limit=TERMINAL_STATE_TAIL_CHARS, *, end_position=None):
        """Nur sichtbares Textende + FIFO-Ende für Zustands- und Prompt-Prüfung.

        Ausgabe in der noch ungezeichneten FIFO hat Vorrang, da der gerade
        zurueckgekehrte Shell-Prompt sonst vom alten Scrollback ueberlagert
        wuerde. Die volle FIFO und das volle Dokument bleiben unveraendert.
        """
        limit = max(0, int(limit))
        if not limit:
            return ""
        queue = getattr(self, "_output_queue", None)
        queued = queue.tail(limit) if queue is not None else ""
        if len(queued) >= limit:
            return queued[-limit:]
        visible = self.terminal_document_tail(limit - len(queued), end_position=end_position)
        return (visible + queued)[-limit:]

    def terminal_output_text_for_state_checks(self):
        """Letzte Ausgabe inkl. FIFO fuer Shell-, Passwort- und Dialogstatus.

        Vorher wurde bei jeder readyRead-Benachrichtigung das komplette
        QTextDocument kopiert und die gesamte FIFO verkettet. Das verursachte
        bei großen Logs erhebliche, wiederholte Arbeit auf dem GUI-Thread.
        Alle aufrufenden Erkennungen untersuchen ohnehin nur das Textende.
        """
        return self.output_tail_context()

    def command_appears_to_be_running(self):
        if not getattr(self, "_awaiting_command_completion", False):
            return False
        if getattr(self, "client_mode_active", False) or getattr(self, "password_prompt_active", False):
            return False
        # Sicherheitsventil: Ohne laufende Shell kann nichts auf eine Antwort
        # warten. Sonst konnte ein einmal nicht erkannter Prompt das Terminal
        # dauerhaft im Antwortmodus einsperren.
        process = getattr(self, "process", None)
        if process is None or process.state() != QProcess.ProcessState.Running:
            self._awaiting_command_completion = False
            return False
        output = self.terminal_output_text_for_state_checks()
        if getattr(self, "_qprocess_bash_batch", False):
            return bool(getattr(self, "_bash_completion_pending", False))
        if self.output_ends_with_shell_prompt(output) and not getattr(self, "_bash_completion_pending", False):
            self._awaiting_command_completion = False
            self.finish_active_command_task_if_prompt_returned()
            return False
        if self.output_ends_with_continuation_prompt(output):
            return True
        if self.output_contains_interactive_prompt(output):
            return True
        return True

    def update_command_completion_state_from_output(self):
        if getattr(self, "_qprocess_bash_batch", False):
            return
        output = self.terminal_output_text_for_state_checks()
        if self.output_ends_with_shell_prompt(output) and not getattr(self, "_bash_completion_pending", False):
            self._awaiting_command_completion = False
            if getattr(self, "interaction_prompt_active", False):
                self.reset_interaction_prompt_mode()
            return
        if self.output_ends_with_continuation_prompt(output):
            self.activate_interaction_prompt_mode(
                translate("process_ui.continuation", getattr(getattr(self, "window", None), "ui_language", "de")),
                clear_input=False,
                status_message=translate("process_ui.continuation_wait", getattr(getattr(self, "window", None), "ui_language", "de")),
            )

    def compact_interactive_prompt_text(self, text, *, max_len=180):
        if hasattr(self.window, "clean_output_text"):
            value = self.window.clean_output_text(str(text or ""))
        else:
            value = str(text or "")
        value = value.replace("\r", "\n")
        value = re.sub(r"\s+", " ", value).strip()
        value = re.sub(r"^(?:PS\s+[^>]+>|[A-Za-z]:[^>]*>|[^@\s:]+@[^:]+:[^#$]*[#$])\s*", "", value)
        if len(value) > int(max_len):
            value = "…" + value[-int(max_len):]
        return value

    def interactive_prompt_patterns(self):
        """Breite Erkennung für sichtbare Rückfragen laufender Prozesse.

        Diese Liste ist bewusst nicht nur auf j/n beschränkt. Sie erkennt
        typische Auswahl-/Bestätigungs-/Fortsetzungsfragen, PowerShell-Confirm,
        Choice-Menüs und Prompts ohne Zeilenumbruch. Zusätzlich kann ShellDeck
        jederzeit in den allgemeinen Prozess-Eingabemodus wechseln, wenn noch
        kein normaler Shell-Prompt zurück ist.
        """
        return [
            # Auswahl in Klammern mit echtem Trennzeichen: "(y/n)", "[J/N]",
            # "[a/w/n]", "(ja/nein)".
            re.compile(
                r"(?:^|\n).{0,260}[\[(]\s*[A-Za-z0-9ÄÖÜäöüß?]{1,14}"
                r"(?:\s*[/|,]\s*[A-Za-z0-9ÄÖÜäöüß?]{1,14})+\s*[\])].{0,40}$",
                re.IGNORECASE,
            ),
            # Beliebiger Klammerausdruck am Zeilenende — aber nur mit
            # abschliessendem ":" oder "?". Ohne diese Pflicht galt praktisch
            # jede Werkzeugausgabe als Rückfrage, weil Packer ihre Zeilen fast
            # immer mit einer Klammer beenden:
            #   "  adding: src/main.py (deflated 72%)"
            #   "Archive size: 45678 bytes (45 KiB)"
            #   "Total bytes written: 10240 (10KiB, 5.0MiB/s)"
            #   "Updating ZIP archive out.zip (1 von 3)"
            re.compile(r"(?:^|\n).{0,260}(?:\[[^\]\r\n]{1,80}\]|\([^()\r\n]{1,80}\))\s*[:?]\s*$", re.IGNORECASE),
            re.compile(r"(?:^|\n).{0,260}(?:yes/no|y/n|j/n|ja/nein|yes to all|no to all|all/none|a/w/n|abort|retry|ignore|abbrechen|wiederholen|weiter|neu versuchen).{0,160}[:?]\s*$", re.IGNORECASE),
            re.compile(r"(?:^|\n).{0,260}(?:fortfahren|weiter|löschen|loeschen|überschreiben|ueberschreiben|overwrite|delete|remove|continue|proceed|confirm|bestätigen|bestaetigen|abbrechen|retry|ignore|wiederholen|neu versuchen).{0,180}\?\s*$", re.IGNORECASE),
            # Mehrere Einzelbuchstaben in Klammern, z.B. PowerShell-Confirm
            # "[Y] Ja  [A] Ja, alle  [N] Nein  [?] Hilfe (Standard ist "Y"):"
            # oder 7-Zip "(Y)es / (N)o / (A)lways / (Q)uit?".
            re.compile(
                r"(?:^|\n).{0,260}[\[(][A-Za-zÄÖÜäöü?][\])].{0,260}"
                r"(?:[\[(][A-Za-zÄÖÜäöü?][\])].{0,260}){1,}[:?]\s*$",
                re.IGNORECASE | re.DOTALL,
            ),
            re.compile(r"(?:^|\n).{0,260}(?:press any key|drücken sie eine beliebige taste|beliebige taste|enter drücken|press enter|hit enter).{0,120}$", re.IGNORECASE),
        ]

    def output_line_looks_like_progress(self, line):
        """True für Fortschritts-/Statistikzeilen von Packern und Kopierern.

        Solche Zeilen dürfen nie als Rückfrage gelten, auch wenn sie zufällig
        auf eine Klammer oder einen Doppelpunkt enden.
        """
        text = str(line or "").strip()
        if not text:
            return False
        if re.search(r"\(\s*(?:de|in)?flated\s+\d{1,3}\s*%\s*\)\s*$", text, re.IGNORECASE):
            return True
        if re.search(r"\(\s*(?:gespeichert|stored|shrunk)\b[^()]*\)\s*$", text, re.IGNORECASE):
            return True
        if re.search(r"\(\s*[\d.,]+\s*(?:%|[KMGT]?i?B(?:/s)?|byte|bytes)\b[^()]*\)\s*$", text, re.IGNORECASE):
            return True
        if re.search(r"\(\s*\d+\s+(?:von|of)\s+\d+\s*\)\s*$", text, re.IGNORECASE):
            return True
        if re.match(r"^\s*\d{1,3}\s*%", text):
            return True
        return False

    def extract_interactive_prompt_from_output(self, text):
        value = str(text or "")
        if not value.strip():
            return ""
        if self.output_contains_password_prompt(value) or self.output_ends_with_shell_prompt(value):
            return ""
        tail = value[-2500:].replace("\r", "\n")
        lines = [line.strip() for line in tail.split("\n") if line.strip()]
        if not lines:
            return ""
        if self.output_ends_with_continuation_prompt(tail):
            return translate("process_ui.continuation", getattr(getattr(self, "window", None), "ui_language", "de"))
        last_line = lines[-1]
        if self.output_line_looks_like_progress(last_line):
            return ""
        check_text = tail if re.search(r"\[[A-Za-zÄÖÜäöü?]\].*\[[A-Za-zÄÖÜäöü?]\]", tail, re.DOTALL) else last_line
        for pattern in self.interactive_prompt_patterns():
            if pattern.search(check_text):
                return self.compact_interactive_prompt_text(check_text)
        return ""

    def output_contains_interactive_prompt(self, text):
        return bool(self.extract_interactive_prompt_from_output(text))

    def visible_output_waits_for_interaction(self):
        try:
            return self.output_contains_interactive_prompt(self.terminal_output_text_for_state_checks())
        except Exception:
            return False

    def extract_interactive_prompt_from_command(self, command):
        """Best-effort-Erkennung für Befehle, deren Frage nicht sichtbar wird.

        PowerShell Read-Host über QProcess zeigt die Frage je nach Host nicht
        als normales stdout. Auch choice, set /p und read -p werden hier erfasst,
        damit unten trotzdem ein verständlicher Antwort-Hinweis steht.
        """
        text = str(command or "").strip()
        if not text:
            return ""
        patterns = [
            r"(?is)\bread-host\b\s+(?:-prompt\s+)?(?P<quote>['\"])(?P<prompt>.*?)(?P=quote)",
            r"(?is)\bread-host\b\s+-prompt\s+(?P<prompt>[^;\r\n]+)",
            r"(?is)\bchoice\b.*?\s/(?:m|message)\s+(?P<quote>['\"])(?P<prompt>.*?)(?P=quote)",
            r"(?is)\bset\s+/p\s+[^=\s]+\s*=\s*(?P<prompt>[^\r\n]+)",
            r"(?is)\bread\b.*?\s-p\s+(?P<quote>['\"])(?P<prompt>.*?)(?P=quote)",
        ]
        for pattern in patterns:
            match = re.search(pattern, text)
            if not match:
                continue
            prompt = str(match.groupdict().get("prompt", "") or "").strip().strip('"\'')
            if prompt:
                return self.compact_interactive_prompt_text(prompt)
        lowered = text.lower()
        if re.search(r"\b(pause|read-host|choice|set\s+/p|read\b|ssh|sudo|su|passwd)\b", lowered):
            return translate("process_ui.command_wait", getattr(getattr(self, "window", None), "ui_language", "de"))
        return ""

    def command_may_request_interactive_input(self, command):
        return bool(self.extract_interactive_prompt_from_command(command))

    def handle_possible_interactive_prompt(self, text):
        if getattr(self, "password_prompt_active", False):
            return
        # Ohne laufenden Befehl gibt es nichts zu beantworten. Sonst konnte
        # nachlaufende Ausgabe eines bereits beendeten Befehls den Antwortmodus
        # aktivieren und die naechste normale Eingabe roh an die Shell schicken
        # (ohne Historie, Vorbefehl, Semikolon-Zerlegung und cd-Nachfuehrung).
        if not getattr(self, "_awaiting_command_completion", False):
            return
        combined = str(getattr(self, "_interaction_prompt_tail", "") or "") + str(text or "")
        try:
            current_tail = self.terminal_document_tail(2500)
            combined = current_tail + combined
        except Exception:
            pass
        self._interaction_prompt_tail = combined[-3500:]
        prompt_text = self.extract_interactive_prompt_from_output(combined)
        if not prompt_text:
            return
        self.activate_interaction_prompt_mode(prompt_text, clear_input=True)

    def activate_interaction_prompt_mode(self, prompt_text="", *, clear_input=True, status_message=""):
        if getattr(self, "client_mode_active", False):
            return False
        if getattr(self, "password_prompt_active", False):
            return False
        new_prompt = self.compact_interactive_prompt_text(prompt_text) if prompt_text else ""
        if getattr(self, "interaction_prompt_active", False):
            # Der Reader kann dieselbe Rueckfrage in mehreren Paketen oder
            # nach SIGWINCH erneut liefern. Die Antwort, die der Benutzer
            # gerade eintippt, darf dabei weder verschwinden noch bei jedem
            # Paket eine komplette Qt-Aktualisierung ausloesen.
            if new_prompt != getattr(self, "_interaction_prompt_text", ""):
                self._interaction_prompt_text = new_prompt
                self.update_input_prompt_label()
            return True
        self.interaction_prompt_active = True
        self._interaction_prompt_text = new_prompt
        if clear_input:
            self.input_line.clear()
        if self._interaction_prompt_text:
            self.input_line.setPlaceholderText(translate("terminal_ui.answer_placeholder", getattr(getattr(self, "window", None), "ui_language", "de")))
        else:
            self.input_line.setPlaceholderText(translate("terminal_ui.raw_placeholder", getattr(getattr(self, "window", None), "ui_language", "de")))
        self.execute_button.setText(translate("terminal_ui.input_send", getattr(getattr(self, "window", None), "ui_language", "de")) if not self._interaction_prompt_text else translate("terminal_ui.answer_send", getattr(getattr(self, "window", None), "ui_language", "de")))
        self.execute_button.setEnabled(True)
        self.update_input_prompt_label()
        try:
            self.window.show_status(status_message or translate("terminal_ui.process_wait", getattr(getattr(self, "window", None), "ui_language", "de")))
        except Exception:
            pass
        return True

    def reset_interaction_prompt_mode(self, status_message=""):
        self.interaction_prompt_active = False
        self._interaction_prompt_tail = ""
        self._interaction_prompt_text = ""
        if not getattr(self, "password_prompt_active", False) and not getattr(self, "client_mode_active", False):
            self.input_line.clear()
            self.input_line.setPlaceholderText("")
            self.execute_button.setText(translate("client_ui.execute", getattr(getattr(self, "window", None), "ui_language", "de")))
            self.execute_button.setEnabled(True)
            self.update_input_prompt_label()
        if status_message:
            try:
                self.window.show_status(status_message)
            except Exception:
                pass

    def refresh_interaction_prompt_state_after_output(self):
        if getattr(self, "password_prompt_active", False):
            self.reset_interaction_prompt_mode()
            return
        self.update_command_completion_state_from_output()
        if getattr(self, "interaction_prompt_active", False):
            # Wie in terminal_output_text_for_state_checks() beschrieben, kann
            # der zurueckgekehrte Shell-Prompt noch in der Zeichen-Warteschlange
            # stehen. Wird nur output_area geprueft, bleibt der Antwortmodus
            # nach einem langen Befehl (z.B. Packen) faelschlich aktiv.
            try:
                output = self.terminal_output_text_for_state_checks()
            except Exception:
                output = ""
            prompt_text = self.extract_interactive_prompt_from_output(output)
            if prompt_text:
                if prompt_text != getattr(self, "_interaction_prompt_text", ""):
                    self._interaction_prompt_text = prompt_text
                    self.update_input_prompt_label()
            elif self.output_ends_with_shell_prompt(output):
                self.reset_interaction_prompt_mode()

    def refresh_process_input_mode_hint(self):
        if getattr(self, "client_mode_active", False) or getattr(self, "password_prompt_active", False):
            return
        if getattr(self, "interaction_prompt_active", False):
            return
        if getattr(self, "_qprocess_bash_batch", False):
            # Batch jobs cannot accept interactive replies on Bash stdin.
            return
        if self.command_appears_to_be_running():
            self.activate_interaction_prompt_mode(
                self.extract_interactive_prompt_from_command(getattr(self, "_last_sent_shell_command", "")) or translate("process_ui.process_accepts", getattr(getattr(self, "window", None), "ui_language", "de")),
                clear_input=False,
                status_message=translate("terminal_ui.process_active", getattr(getattr(self, "window", None), "ui_language", "de")),
            )

    def send_interactive_input(self, answer):
        panel = getattr(self, "command_editor", None)
        if panel is not None and panel.cancel_pending():
            return
        if self.process is None or self.process.state() != QProcess.ProcessState.Running:
            self.output_area.append("\n" + translate("process_ui.input_not_sent", getattr(getattr(self, "window", None), "ui_language", "de")) + "\n")
            self.reset_interaction_prompt_mode()
            return
        payload = str(answer or "")
        # Leere Eingaben sind wichtig: Sie schließen z.B. PowerShell-Continuation
        # (>>) ab oder bestätigen "Press Enter"-Prompts.
        payload = payload.rstrip("\n") + "\n"
        self.remember_pending_interactive_response_echo(answer)
        self.process.write(self.encode_process_input(payload))
        self.process.waitForBytesWritten(1000)
        self.input_line.clear()
        self._awaiting_command_completion = True
        QTimer.singleShot(250, self.refresh_interaction_prompt_state_after_output)

    def send_client_input(self, text):
        if self.client_mode_kind in {"ollama_prompt", "ollama_api"}:
            self.send_ollama_prompt(text)
            return
        if self.client_mode_kind == "direct_process":
            self.send_direct_client_input(text)
            return

        payload = str(text or "").rstrip("\n")
        if not payload:
            return

        if self.process.state() != QProcess.ProcessState.Running:
            self.output_area.append(
                translate("status.shell_error", getattr(getattr(self, "window", None), "ui_language", "de")).format(error=self.process.errorString() or translate("status.process_ended", getattr(getattr(self, "window", None), "ui_language", "de")))
            )
            self.set_client_mode(False)
            return

        if self.is_client_exit_command(payload):
            self.process.write(self.encode_process_input(payload) + b"\n")
            self.input_line.clear()
            self.set_client_mode(False)
            return

        self.add_command_history(payload)

        self.history_index = -1
        self.current_command = ""
        self.process.write(self.encode_process_input(payload) + b"\n")
        self.input_line.clear()

    SUDO_PIPE_PROMPT = "[sudo] Passwort für %p:"

    def prepare_sudo_command_for_pipe(self, command_text):
        """Macht sudo auch ohne TTY benutzbar (QProcess-Engine).

        Ohne steuerndes Terminal weigert sich sudo, ein Passwort zu lesen:
        "sudo: ein Terminal ist erforderlich, um das Passwort zu lesen".
        Unter der PTY-Engine gibt es ein TTY, deshalb fiel das dort nie auf.

        Mit "-S" liest sudo das Passwort von der Standardeingabe — genau dem
        Kanal, über den ShellDeck ohnehin schreibt. "-p" setzt einen Prompt, den
        output_contains_password_prompt() sicher erkennt, sodass der vorhandene
        Passwortdialog aufgeht. Das Passwort geht als Zeile in die Standard-
        eingabe und taucht damit nicht in der Prozessliste auf.

        Unangetastet bleiben Aufrufe, die schon selbst festlegen, woher das
        Passwort kommt (-S, -A/--askpass), die gar keines wollen (-n) oder die
        eine Shell oeffnen (sudo -i / -s) — dort wuerde die Umschreibung stoeren.
        """
        text = str(command_text or "")
        if self.process_uses_pty_engine() or sys.platform == "win32":
            return text
        rewritten = []
        for line in text.split("\n"):
            parts = split_shell_command_parts(line, extra_separators=("&&", "||"))
            new_parts = []
            for part in parts:
                new_parts.append(self.rewrite_single_sudo_call(part))
            # Die Trenner sind bei dieser Zerlegung verloren, deshalb nur
            # ersetzen, wenn sich tatsaechlich etwas geaendert hat.
            if new_parts == parts:
                rewritten.append(line)
                continue
            rebuilt = line
            for old, new in zip(parts, new_parts):
                if old != new:
                    rebuilt = rebuilt.replace(old, new, 1)
            rewritten.append(rebuilt)
        return "\n".join(rewritten)

    def rewrite_single_sudo_call(self, part):
        stripped = str(part or "").strip()
        if not stripped:
            return part
        try:
            words = shlex.split(stripped)
        except ValueError:
            return part
        if not words or Path(words[0]).name.lower() != "sudo":
            return part
        options = []
        for word in words[1:]:
            if not word.startswith("-"):
                break
            options.append(word)
        blocking = {"-S", "--stdin", "-A", "--askpass", "-n", "--non-interactive", "-i", "--login", "-s", "--shell"}
        for option in options:
            if option in blocking or option.split("=", 1)[0] in blocking:
                return part
            # Zusammengefasste Kurzoptionen wie "-nS" beruecksichtigen.
            if len(option) > 1 and not option.startswith("--") and set(option[1:]) & set("SAnis"):
                return part
        prefix_length = len(stripped) - len(stripped.lstrip())
        prefix = stripped[:prefix_length] if prefix_length else ""
        remainder = stripped.strip()[len(words[0]):].lstrip()
        injected = f"{words[0]} -S {remainder}".rstrip()
        return part.replace(stripped, prefix + injected, 1)

    def separate_qprocess_bash_prompt_before_command(self):
        """Separate QProcess Bash prompts in the text view, not in the shell.

        A pipe-backed interactive Bash emits PS1 without a terminating newline.
        Unlike a PTY, QTextEdit cannot repaint that line on the next command:
        a later PS1 may otherwise appear directly after the previous one.
        Do not alter actual process input or any PTY/ConPTY output.
        """
        if (not isinstance(getattr(self, "process", None), QProcess)
                or str(getattr(self, "shell_type", "")).lower() != "bash"
                or getattr(self, "real_terminal_active", False)):
            return False
        tail = self.terminal_output_text_for_state_checks()
        if not tail or tail.endswith(("\n", "\r")):
            return False
        if not self.output_ends_with_shell_prompt(tail):
            return False
        self.queue_terminal_output("\n")
        return True

    def write_shell_command(self, command):
        panel = getattr(self, "command_editor", None)
        if panel is not None and panel.cancel_pending():
            return
        if (getattr(self, "_qprocess_bash_batch", False)
                and getattr(self, "_batch_shell_lost_state", False)):
            self.queue_terminal_output(
                "\n[ShellDeck] " + translate("launch_ui.batch_lost", getattr(getattr(self, "window", None), "ui_language", "de")) + "\n")
            return
        text = str(command or "").replace("\r\n", "\n").replace("\r", "\n")
        if not text:
            return
        # Rejected batch commands must not mutate the tab working context.
        if (getattr(self, "_qprocess_bash_batch", False)
                and getattr(self, "_bash_completion_pending", False)):
            return
        self.update_working_context_from_shell_command(text)
        text = self.prepare_sudo_command_for_pipe(text)

        # Nach jedem normalen POSIX-Shell-Befehl fragt ShellDeck den echten
        # Arbeitsordner nur bei Shell-State-Befehlen direkt ab. Ein pauschaler
        # Probe-Befehl nach jeder Eingabe könnte sonst als Antwort in
        # interaktiven Programmen landen.
        if not getattr(self, "_qprocess_bash_batch", False):
            text = self.append_shell_context_probe(text)

        # In PTY/ConPTY PowerShell the shell is started without PSReadLine.
        # That avoids the redraw storm that produced duplicated command
        # fragments. Send the command normally; the pending-echo filter remains
        # as a safety net for already emitted redraw fragments. ConPTY malt die
        # Eingabezeile aber bei JEDER Shell pro Zeichen neu (auch cmd/bash),
        # deshalb wird das Echo hier für alle PTY-Shells vorgemerkt — sonst
        # erscheinen Fragmente wie "ppython youtube_downlpython …" im Output.
        if self.process_uses_pty_engine():
            self.remember_pending_pty_command_echo(text)

        shell = str(self.shell_type or "").lower()
        is_powershell = shell in {"powershell", "pwsh"}
        is_multiline = "\n" in text
        if not text.endswith("\n"):
            text += "\n"
        # PowerShell-Mehrzeiler mit Backtick/Fortsetzung brauchen über
        # QProcess häufig eine zusätzliche Abschluss-Eingabe. Diese leere Zeile
        # verhindert, dass ShellDeck im ">>"-Prompt stehen bleibt.
        if is_powershell and is_multiline and not text.endswith("\n\n"):
            text += "\n"
        self._last_sent_shell_command = str(command or "")
        self._awaiting_command_completion = True
        # Nur ein einzelner, nichtinteraktiver Builtin-Befehl ohne durch
        # ShellDeck angehaengte Kontext-Probe darf den Marker verwenden.
        # Insbesondere source/., Pipes und fremde Programme bleiben unangetastet.
        # A previous decoder must not be silently replaced while a command
        # still awaits its completion marker.  The command can be reading
        # stdin: new input then belongs to that foreground command.
        if getattr(self, "_bash_completion_pending", False):
            # A running batch command never receives stdin. Refuse to queue
            # another command blindly: the UI must wait for the exit frame.
            if getattr(self, "_qprocess_bash_batch", False):
                return
            self.process.write(self.encode_process_input(text))
            self.process.waitForBytesWritten(1000)
            return
        marker_ok = (
            isinstance(self.process, QProcess)
            and str(self.shell_type or "").lower() == "bash"
            and not getattr(self, "real_terminal_active", False)
            and not getattr(self, "_bash_completion_pending", False)
            and text.rstrip("\n") == str(command or "").rstrip("\n")
            and command_allows_completion_marker(command)
        )
        if getattr(self, "_qprocess_bash_batch", False):
            # The permanent noninteractive shell must not use the QProcess
            # transcript's stale prompt or interactive-input status.
            token = new_completion_token()
            self._bash_completion_decoder = BashCompletionDecoder(token)
            self._bash_completion_pending = True
            self.interaction_prompt_active = False
            self._awaiting_command_completion = True
            text = wrap_batch_command(str(command), token)
        elif marker_ok:
            token = new_completion_token()
            self._bash_completion_decoder = BashCompletionDecoder(token)
            self._bash_completion_pending = True
            text = wrap_bash_command(command, token)
        # In QProcess Bash, close the previous unterminated PS1 display line.
        # This affects only the GUI transcript, never stdin sent to Bash.
        self.separate_qprocess_bash_prompt_before_command()
        self.process.write(self.encode_process_input(text))
        self.process.waitForBytesWritten(1000)
        self._schedule_shell_callback(300, self.refresh_process_input_mode_hint)

    def execute_command(self):
        panel = getattr(self, "command_editor", None)
        if panel is not None and panel.cancel_pending():
            return
        command_text = self.input_line.toPlainText().strip()
        # A finished command can leave the input in "Antwort an laufenden
        # Prozess" mode if its last prompt was queued during the UI update.
        # Recheck before routing the NEW command; otherwise cls and the
        # Vorbefehl are silently bypassed. Preserve command_text first,
        # because resetting the stale mode clears the input widget.
        if not getattr(self, "client_mode_active", False) and not getattr(self, "password_prompt_active", False):
            self.update_command_completion_state_from_output()
        if (getattr(self, "_qprocess_bash_batch", False)
                and getattr(self, "_bash_completion_pending", False)):
            # Even empty Enter must not be passed to a child or command pipe.
            return
        if not command_text:
            # Leere Eingaben sind im Antwort-Modus gültig: Sie schließen z.B.
            # eine PowerShell-Continuation (">>") ab oder bestätigen
            # "Press Enter"-Prompts. Ohne diesen Zweig konnte die im
            # Statushinweis geforderte "leere Zeile zum Abschließen" nie
            # gesendet werden, weil der Button bei leerem Feld nichts tat.
            if self.password_prompt_active or self.visible_output_waits_for_password():
                return
            if getattr(self, "client_mode_active", False):
                return
            if (
                self.interaction_prompt_active
                or self.visible_output_waits_for_interaction()
                or self.command_appears_to_be_running()
            ):
                self.send_interactive_input("")
            return

        # A batch command reads from /dev/null. Sending anything as an
        # interactive reply cannot reach the child and risks corrupting the
        # command protocol; leave the input intact until completion.
        if (getattr(self, "_qprocess_bash_batch", False)
                and getattr(self, "_bash_completion_pending", False)):
            return

        if self.password_prompt_active or self.visible_output_waits_for_password():
            # Sicherheitsnetz: Wenn kein Popup sichtbar ist oder der Benutzer es
            # geschlossen hat, darf die naechste Eingabe bei einem sichtbaren
            # sudo/ssh-Passwortprompt trotzdem nicht als normaler Shell-Befehl
            # ausgefuehrt und nicht im Verlauf gespeichert werden. Wenn der
            # Prompt inzwischen verschwunden ist, wird die Eingabe verworfen
            # statt als normaler Befehl mit Passwortinhalt zu laufen.
            if self.visible_output_waits_for_password():
                self.activate_password_prompt_mode(open_dialog=False)
                password = str(getattr(self, "_password_input_buffer", "") or "")
                # Nur der interne Secret-Buffer darf gesendet werden. Der sichtbare
                # Text kann ausschließlich aus Maskenzeichen bestehen.
                if password:
                    self.send_password_input(password)
                else:
                    self._clear_password_input_buffer()
            else:
                self.reset_password_prompt_mode(translate("terminal_ui.pass_stale", getattr(getattr(self, "window", None), "ui_language", "de")))
            return

        if getattr(self, "_qprocess_bash_batch", False) and getattr(self, "_bash_completion_pending", False):
            # Batch commands never accept stdin from the lower input editor.
            return
        if self.interaction_prompt_active or self.visible_output_waits_for_interaction() or self.command_appears_to_be_running():
            # Laufender Prozess/Continuation/Confirm: Eingabe roh senden. Keine
            # Historie, kein Vorbefehl und keine Kontext-Probe. So können auch
            # allgemeine Rückfragen, Menüs, Read-Host, a/w/n-Auswahlen oder eine
            # abschließende Leerzeile beantwortet werden.
            prompt = ""
            try:
                prompt = self.extract_interactive_prompt_from_output(self.output_area.toPlainText())
            except Exception:
                prompt = ""
            self.activate_interaction_prompt_mode(prompt, clear_input=False)
            self.send_interactive_input(command_text)
            return

        if self.client_mode_active:
            self.send_client_input(command_text)
            return

        prefix_text = ""
        prefix_commands = []
        if not self.client_mode_active:
            prefix_text = (self.window.active_pre_command_text()
                           if getattr(self, "_quick_command_apply_precommand", True) else "")
            if prefix_text:
                self.window.remember_pre_command_text(prefix_text)
                # Im nativen VT-Modus führt Bash den Vorbefehl über Readline
                # und ShellDeck Shell über ihren Host-Hook aus. Andernfalls
                # würde der klassische API-Pfad ihn doppelt an die Shell senden.
                native_hook = self.sync_grid_precommand_file()
                if not native_hook:
                    prefix_commands = self.command_sequence_from_text(prefix_text, include_prefix=False)

        # Noninteractive Bash wraps an entire submitted input in one completion
        # frame. Splitting at semicolons would dispatch the second fragment
        # while the first still owns the pending frame, silently losing it.
        if getattr(self, "_qprocess_bash_batch", False):
            user_commands = [command_text]
        else:
            user_commands = self.command_sequence_from_text(command_text, include_prefix=False)
        commands_with_origin = [(command, False) for command in prefix_commands] + [(command, True) for command in user_commands]
        if not commands_with_origin:
            return

        history_entry = command_text
        self.add_command_history(history_entry)
        self.update_restore_command_from_command(history_entry)
        self.history_index = -1
        self.current_command = ""

        # In PTY the shell must parse the precommands before it starts the
        # foreground command. Sending separate writes is not a sequencing
        # guarantee: a child can read subsequent writes as its own stdin.
        composed = self.compose_pty_command_sequence(commands_with_origin)
        if composed is not None:
            if self.process.state() != QProcess.ProcessState.Running:
                self.output_area.append(translate("status.shell_error", getattr(getattr(self, "window", None), "ui_language", "de")).format(error=self.process.errorString() or translate("status.process_ended", getattr(getattr(self, "window", None), "ui_language", "de"))))
                return
            self.start_command_task(command_text, composed, prefix_text)
            self._auto_vt_for_direct_command(command_text)
            self.write_shell_command(composed)
            self.input_line.clear()
            return

        task_started = False
        for raw_command, is_user_command in commands_with_origin:
            command = self.translate_cross_platform_command(raw_command)
            ollama_model = self.parse_ollama_run_model(command)
            if ollama_model:
                self.start_ollama_prompt_mode(ollama_model)
                continue
            direct_client = self.parse_direct_client_command(command)
            if direct_client:
                self.start_direct_client_process(direct_client)
                continue
            if command.lower() in ("cls", "clear") and not self.process_uses_pty_engine():
                if is_user_command and not task_started:
                    self.start_command_task(command_text, command, prefix_text)
                    task_started = True
                elif is_user_command:
                    self.append_active_command_task_sent_command(command)
                self.output_area.clear()
                self._awaiting_command_completion = False
                if getattr(self, "interaction_prompt_active", False):
                    self.reset_interaction_prompt_mode()
                if is_user_command:
                    self.finish_active_command_task(status="erfolgreich")
                self.update_input_prompt_label()
            elif self.process.state() != QProcess.ProcessState.Running:
                self.output_area.append(
                    translate("status.shell_error", getattr(getattr(self, "window", None), "ui_language", "de")).format(error=self.process.errorString() or translate("status.process_ended", getattr(getattr(self, "window", None), "ui_language", "de")))
                )
                if is_user_command and task_started:
                    self.finish_active_command_task(status="Fehler")
                break
            else:
                if is_user_command and not task_started:
                    self.start_command_task(command_text, command, prefix_text)
                    task_started = True
                elif is_user_command:
                    self.append_active_command_task_sent_command(command)
                if is_user_command and getattr(self.process, "_shelldeck_engine", "") == "pty":
                    switch = getattr(self, "_auto_vt_for_direct_command", None)
                    if callable(switch):
                        switch(command)
                self.write_shell_command(command)
                prompt_text = self.extract_interactive_prompt_from_command(command)
                if prompt_text:
                    self.activate_interaction_prompt_mode(prompt_text, clear_input=True)
                client_name = "" if ("\n" in command or "\r" in command) else self.detect_client_mode_name(command)
                if client_name:
                    self.set_client_mode(True, client_name)
        self.input_line.clear()

    def _decode_process_output(self, raw) -> str:
        data = bytes(raw)
        # Linux/macOS-PTYs liefern normalerweise UTF-8. Wenn zuerst cp850
        # versucht wird, wird z.B. "für" als Mojibake dekodiert und lokalisierte
        # Passwort-Prompts werden schlechter erkannt. Unter Windows bleibt die
        # bisherige Codepage-Reihenfolge erhalten.
        if sys.platform == "win32":
            encodings = ("cp850", "mbcs", "cp1252", "utf-8", "latin-1")
        else:
            encodings = ("utf-8", "latin-1", "cp850", "cp1252")
        for encoding in encodings:
            try:
                return data.decode(encoding)
            except (UnicodeDecodeError, LookupError):
                continue
        return data.decode("utf-8", errors="replace")

    def process_uses_pty_engine(self):
        return str(getattr(getattr(self, "process", None), "_shelldeck_engine", "") or "").lower() == "pty"

    def encode_process_input(self, text):
        """Eingaben mit derselben Codepage kodieren, mit der Ausgaben dekodiert
        werden.

        QProcess-PowerShell/cmd liest stdin unter Windows in der OEM-Codepage
        (cp850), ``str.encode()`` liefert aber UTF-8. Ein "ß" kommt dann als
        zwei cp850-Zeichen "├ƒ" an — sichtbar im Echo und, schlimmer, im
        tatsächlich ausgeführten Befehl. Der PTY-Adapter dekodiert Bytes selbst
        wieder zu Text (UTF-8 zuerst), dort bleibt UTF-8 korrekt.
        """
        value = str(text or "")
        if sys.platform == "win32" and not self.process_uses_pty_engine():
            for encoding in ("cp850", "mbcs", "cp1252"):
                try:
                    return value.encode(encoding)
                except (UnicodeEncodeError, LookupError):
                    continue
        return value.encode("utf-8", errors="replace")

    def decoded_terminal_output(self, raw, *, qprocess_stream=None, predecoded_text=None):
        # POSIX-QProcess gibt jetzt begrenzte Byte-Pakete aus. UTF-8 kann an
        # deren Grenze getrennt sein: daher pro Kanal inkrementell dekodieren.
        if predecoded_text is not None:
            text = predecoded_text
        elif qprocess_stream is not None and sys.platform != "win32":
            text = self._qprocess_decoders[qprocess_stream].decode(bytes(raw), final=False)
        else:
            text = self._decode_process_output(raw)
        uses_pty = self.process_uses_pty_engine()
        # Auch die QProcess-Engine bekommt unter Linux/macOS ANSI-Sequenzen
        # geliefert: Bash uebernimmt ein gefaerbtes PS1 aus der Umgebung und
        # sendet zusaetzlich die OSC-Titelsequenz. Ohne Bereinigung landen
        # Rohfolgen wie "\x1b]0;user@host\x07\x1b[01;32m" sichtbar im
        # Ausgabefenster und stoeren ausserdem die Prompt-Erkennung.
        if uses_pty or sys.platform != "win32":
            cleaner = getattr(self.window, "clean_terminal_control_sequences", None)
            if callable(cleaner):
                text = cleaner(text)
            else:
                text = self.window.clean_output_text(text)
        if uses_pty:
            text = self.suppress_pending_pty_command_echo(text)
        text = self.suppress_pending_interactive_response_echo(text)
        text = self.consume_shell_context_markers(text)
        self.sync_shelldeck_context_from_terminal_text(text)
        return text

    def normalize_response_echo_text(self, value):
        return str(value or "").replace("\r\n", "\n").replace("\r", "\n").strip()

    def remember_pending_interactive_response_echo(self, answer):
        # Viele Shells/Programme echoen die Antwort direkt wieder. Im
        # Antwortmodus unterdrücken wir höchstens die erste unmittelbar
        # folgende Echo-Zeile, damit echte Programmausgaben sichtbar bleiben.
        text = self.normalize_response_echo_text(answer)
        pending = list(getattr(self, "_pending_interactive_response_echoes", []) or [])
        pending.append({"answer": text, "ttl": 4})
        self._pending_interactive_response_echoes = pending[-4:]

    def line_looks_like_interactive_response_echo(self, line, answer):
        raw_line = self.normalize_response_echo_text(line)
        raw_answer = self.normalize_response_echo_text(answer)
        if raw_answer == "":
            return raw_line == ""
        if raw_line != raw_answer:
            return False
        if "\n" in raw_answer or len(raw_answer) > 120:
            return False
        return True

    def suppress_pending_interactive_response_echo(self, text):
        pending = list(getattr(self, "_pending_interactive_response_echoes", []) or [])
        if not pending:
            return text

        kept_lines = []
        removed_index = None
        for line in str(text or "").splitlines(True):
            line_body = line.rstrip("\r\n")
            if removed_index is None:
                for index, item in enumerate(pending):
                    if self.line_looks_like_interactive_response_echo(line_body, item.get("answer", "")):
                        removed_index = index
                        break
                if removed_index is not None:
                    continue
            kept_lines.append(line)

        next_pending = []
        for index, item in enumerate(pending):
            if index == removed_index:
                continue
            ttl = int(item.get("ttl", 0)) - 1
            if ttl > 0:
                item["ttl"] = ttl
                next_pending.append(item)
        self._pending_interactive_response_echoes = next_pending
        return "".join(kept_lines)

    def remember_pending_pty_command_echo(self, command):
        text = str(command or "").replace("\r\n", "\n").replace("\r", "\n").strip()
        if not text:
            return
        pending = getattr(self, "_pending_pty_command_echoes", [])
        # Beim Profil-Autostart wird der Befehl geschrieben, während die Shell
        # noch bootet (Banner, venv-activate, Prompt = viele Chunks). Ein rein
        # chunk-basiertes TTL verfällt dann, bevor das Echo überhaupt ankommt.
        # Deshalb: Zeitfenster als harte Grenze, Chunk-TTL zählt erst herunter,
        # nachdem das erste Echo-Fragment gesehen wurde ("seen").
        pending.append({
            "command": text,
            "ttl": 8,
            "deadline": time.monotonic() + 15.0,
            "seen": False,
        })
        self._pending_pty_command_echoes = pending[-8:]

    def compact_echo_text(self, value):
        text = re.sub(r"\s+", "", str(value or "").lower())
        text = re.sub(r"[^a-z0-9äöüß_./:;\\-]+", "", text)
        collapsed = []
        previous = ""
        for char in text:
            if char == previous and char.isalpha():
                continue
            collapsed.append(char)
            previous = char
        return "".join(collapsed)

    def line_looks_like_pending_pty_echo(self, line, command):
        raw_line = str(line or "").strip()
        raw_command = str(command or "").strip()
        if not raw_line or not raw_command:
            return False

        # A finished PowerShell prompt should remain visible. Only suppress the
        # noisy PSReadLine redraw fragments of the command itself.
        if re.search(r"(?:^|\s)PS\s+[^>]+>\s*$", raw_line):
            return False

        line_key = self.compact_echo_text(raw_line)
        command_key = self.compact_echo_text(raw_command)
        if len(command_key) < 3 or not line_key:
            return False
        if len(line_key) < 3:
            # Sehr kurze Fragmente (z.B. ein einzelnes "p") sind nur dann Echo,
            # wenn sie ein Präfix des erwarteten Befehls sind.
            return command_key.startswith(line_key)

        if command_key.startswith(line_key) or line_key.startswith(command_key):
            return True

        prefix = command_key[: min(18, len(command_key))]
        if len(prefix) >= 6 and line_key.startswith(prefix) and len(line_key) <= max(len(command_key) * 3, 40):
            return True

        # Long PowerShell/PSReadLine redraws can contain several partial copies
        # of the command in one physical output chunk. If the line starts like
        # the command and repeatedly contains its first token, treat it as echo.
        first_token = self.compact_echo_text(raw_command.split(None, 1)[0])
        if first_token and line_key.startswith(first_token) and line_key.count(first_token) >= 2:
            return True

        return False

    _PTY_PROMPT_PREFIX_RE = re.compile(
        r"^\s*(?:\([^()\r\n]{1,40}\)\s*)?(?:PS\s+[^>\r\n]+>|[A-Za-z]:[^>\r\n]*>)\s*"
    )

    def _split_pty_prompt_prefix(self, line):
        """Trennt einen führenden Shell-Prompt von der restlichen Zeile."""
        value = str(line or "")
        match = self._PTY_PROMPT_PREFIX_RE.match(value)
        if not match:
            return "", value
        return value[: match.end()], value[match.end():]

    def _pty_echo_storm_spans(self, value, command):
        """True, wenn ``value`` nur aus aneinandergereihten Präfixen des
        Befehls besteht (ConPTY-Redraw-Schnappschüsse), optional mit einem
        unvollständigen Präfix am Ende. Beispiel für
        "python youtube_downloader.py":
        "ppython youtube_downlpython youtube_downloader.py".
        """
        command_text = str(command or "").strip()
        s = str(value or "")
        if not command_text or not s:
            return False
        i = 0
        n = len(s)
        while i < n:
            if s[i] in " \t":
                # ConPTY füllt gelöschte Bereiche gelegentlich mit Leerraum auf.
                i += 1
                continue
            max_len = min(len(command_text), n - i)
            matched = 0
            for length in range(max_len, 0, -1):
                if s.startswith(command_text[:length], i):
                    matched = length
                    break
            if matched == 0:
                return False
            i += matched
        return True

    def _line_matches_pty_echo(self, body, command):
        candidate = str(body or "").strip()
        if not candidate:
            return False
        return self.line_looks_like_pending_pty_echo(candidate, command) or self._pty_echo_storm_spans(candidate, command)

    def _schedule_pty_echo_carry_flush(self):
        self._pty_echo_carry_generation = int(getattr(self, "_pty_echo_carry_generation", 0)) + 1
        generation = self._pty_echo_carry_generation
        try:
            self._schedule_shell_callback(800, lambda: self._flush_pty_echo_carry(generation))
        except Exception:
            pass

    def _flush_pty_echo_carry(self, generation=None):
        if generation is not None and generation != int(getattr(self, "_pty_echo_carry_generation", 0)):
            return
        carry = str(getattr(self, "_pty_echo_carry", "") or "")
        if not carry:
            return
        self._pty_echo_carry = ""
        pending = getattr(self, "_pending_pty_command_echoes", []) or []
        prompt_part, rest = self._split_pty_prompt_prefix(carry)
        if any(self._line_matches_pty_echo(rest, item.get("command", "")) for item in pending):
            remainder = prompt_part if prompt_part.strip() else ""
        else:
            remainder = carry
        if remainder:
            try:
                self.queue_terminal_output(remainder)
            except Exception:
                pass

    def suppress_pending_pty_command_echo(self, text):
        # Der Redraw-Sturm ist EINE lange Zeile ohne Zeilenumbrüche, die in
        # beliebig zerschnittenen Chunks ankommt. Ein Chunk, der mitten im
        # Fragment beginnt ("utube_downlopython …"), sieht allein nicht mehr
        # wie ein Echo aus. Deshalb wird die unfertige letzte Zeile als
        # "Carry" zurückgehalten und mit dem nächsten Chunk zusammengesetzt,
        # solange sie wie ein Echo-Sturm aussieht.
        carry = str(getattr(self, "_pty_echo_carry", "") or "")
        self._pty_echo_carry = ""
        value = carry + str(text or "")
        pending = list(getattr(self, "_pending_pty_command_echoes", []) or [])
        if not pending:
            return value

        kept_lines = []
        hit_items = set()
        new_carry = ""
        lines = value.splitlines(True)
        for pos, line in enumerate(lines):
            line_body = line.rstrip("\r\n")
            newline = line[len(line_body):]
            is_open_tail = pos == len(lines) - 1 and not newline
            prompt_part, rest = self._split_pty_prompt_prefix(line_body)
            matched_index = None
            for index, item in enumerate(pending):
                command = item.get("command", "")
                if self._line_matches_pty_echo(rest, command) or self.line_looks_like_pending_pty_echo(line_body, command):
                    matched_index = index
                    break
            if matched_index is None:
                kept_lines.append(line)
                continue
            pending[matched_index]["seen"] = True
            hit_items.add(matched_index)
            if is_open_tail:
                # Sturm läuft möglicherweise noch: Zeile roh zurückhalten und
                # mit dem nächsten Chunk erneut bewerten. Ein Timer flusht den
                # Rest, falls keine weiteren Chunks mehr kommen.
                new_carry = line
            elif prompt_part.strip():
                # Prompt bleibt sichtbar, nur die Echo-Fragmente verschwinden.
                kept_lines.append(prompt_part + newline)

        # Redraw-Stürme verteilen sich über mehrere Output-Chunks. Der Eintrag
        # darf daher nach dem ersten Treffer nicht verworfen werden. Vor dem
        # ersten Echo-Fragment ("seen") zählt die TTL nicht herunter — sonst
        # fressen Boot-Chunks der Shell (Banner, venv-activate) das TTL auf,
        # bevor das Echo ankommt. Die Deadline begrenzt alles zeitlich, damit
        # spätere echte Programmausgaben nicht dauerhaft gefiltert werden.
        now = time.monotonic()
        next_pending = []
        for index, item in enumerate(pending):
            if now >= float(item.get("deadline", now + 15.0)):
                continue
            ttl = int(item.get("ttl", 0))
            if item.get("seen") and index not in hit_items:
                ttl -= 1
            if ttl > 0:
                item["ttl"] = ttl
                next_pending.append(item)
        self._pending_pty_command_echoes = next_pending
        self._pty_echo_carry = new_carry
        if new_carry:
            self._schedule_pty_echo_carry_flush()
        return "".join(kept_lines)

    # --- Automatischer VT-Wechsel (nur fuer vorhandene PTY-Sitzung) ----------
    def _update_auto_vt_timer(self):
        """Pro Tab ausschliesslich den Timer fuer die aktive Ansicht betreiben."""
        assist_timer = getattr(self, "_assist_timer", None)
        auto_timer = getattr(self, "_auto_vt_timer", None)
        if assist_timer is None or auto_timer is None:
            return
        supported = (not getattr(self, "_terminal_cleaned_up", False)
                     and self.process_uses_pty_engine()
                     and self.real_terminal_available())
        # Erst beide stoppen: Bei einem Ansichtswechsel darf kein veralteter
        # Timeout mehr die inzwischen ausgeblendete Ansicht bearbeiten.
        assist_timer.stop()
        auto_timer.stop()
        if supported:
            if getattr(self, "real_terminal_active", False):
                assist_timer.start()
            else:
                auto_timer.start()

    def suppress_auto_vt_for_current_program(self):
        """Nach manuellem Ausschalten nicht denselben Vordergrundjob reaktivieren."""
        identity = None
        process = getattr(self, "process", None)
        if process is not None and self.process_uses_pty_engine():
            probe = getattr(process, "foreground_guide", None)
            try:
                identity = probe() if callable(probe) else None
            except (OSError, RuntimeError, ValueError):
                pass
        self._auto_vt_suppressed_identity = identity

    def _auto_vt_from_foreground(self):
        """Bekanntes tatsaechliches PTY-Vordergrundprogramm ohne Restart anzeigen."""
        if (getattr(self, "real_terminal_active", False)
                or getattr(self, "_terminal_cleaned_up", False)
                or not self.real_terminal_available()
                or not self.process_uses_pty_engine()):
            return False
        process = getattr(self, "process", None)
        probe = getattr(process, "foreground_guide", None)
        if not callable(probe):
            return False
        try:
            identity = probe()
        except (OSError, RuntimeError, ValueError):
            return False
        blocked = getattr(self, "_auto_vt_suppressed_identity", None)
        if blocked is not None:
            if identity == blocked:
                return False
            # Ein anderes Vordergrundjob darf die Automatik wieder nutzen.
            self._auto_vt_suppressed_identity = None
        if identity is None or identity[0] not in GUIDES:
            return False
        if not self.set_real_terminal_mode(True):
            return False
        self._notify_view_mode_changed()
        return True

    def _auto_vt_for_direct_command(self, command):
        """Vor Ausfuehrung von 'vim datei' den existierenden PTY-Tab umschalten."""
        if (self.real_terminal_active or not self.process_uses_pty_engine()
                or not self.real_terminal_available()
                or not direct_vt_program(command)):
            return False
        # Explizites neues Kommando hebt die Sperre fuer den vorherigen Job auf.
        self._auto_vt_suppressed_identity = None
        if not self.set_real_terminal_mode(True):
            return False
        self._notify_view_mode_changed()
        return True

    def _notify_view_mode_changed(self):
        update = getattr(self.window, "update_view_menu_state", None)
        if callable(update):
            update()

    # --- Programmspezifische VT-Bedienhilfe --------------------------------
    def _reset_stale_foreground_mouse_modes(self):
        """Clear mouse modes left active after control returns to the shell."""
        grid = getattr(self, "terminal_grid", None)
        model = getattr(grid, "_model", None)
        if (
            str(getattr(self, "shell_type", "")).strip().lower() == "shelldeck"
            and model is not None
            and not model.in_alternate_screen()
            and model.shelldeck_editor_active()
        ):
            # The dedicated native editor marker distinguishes Reedline from
            # other foreground programs using bracketed paste.
            return False
        screen = getattr(model, "screen", None)
        reset_mode = getattr(screen, "reset_mode", None)
        if not callable(reset_mode):
            return False
        try:
            reset_mode(1000, 1002, 1003, 1006, private=True)
            return True
        except (TypeError, ValueError, RuntimeError):
            return False

    def _terminal_grid_at_shell_prompt(self):
        """Check the VT cursor row for a complete prompt and an empty input."""
        grid = getattr(self, "terminal_grid", None)
        model = getattr(grid, "_model", None)
        if model is None:
            return False
        screen = getattr(model, "screen", None)
        if getattr(screen, "alternate_active", False):
            return False
        try:
            cursor = model.cursor
            x, y = int(cursor["x"]), int(cursor["y"])
            if cursor.get("hidden", False):
                return False
            cells = model.row_cells(y)
            if not (0 <= x <= len(cells)):
                return False
            prefix = "".join(str(cell.get("char", " ")) for cell in cells[:x])
            suffix = "".join(str(cell.get("char", " ")) for cell in cells[x:])
            if suffix.strip():
                return False
            return self.output_ends_with_shell_prompt(prefix)
        except (AttributeError, KeyError, TypeError, ValueError, IndexError):
            return False

    def _reset_mouse_modes_at_shell_prompt(self):
        """Use the prompt itself as a fallback when foreground detection misses a TUI."""
        if self._terminal_grid_at_shell_prompt():
            return self._reset_stale_foreground_mouse_modes()
        return False

    def _refresh_detected_program(self):
        """Sicherer, lesender PTY-Vordergrundcheck pro Tab, nie /proc-Scanning."""
        process = getattr(self, "process", None)
        identity = None
        foreground_probe_succeeded = False
        if (getattr(self, "real_terminal_active", False)
                and process is not None and self.process_uses_pty_engine()):
            probe = getattr(process, "foreground_guide", None)
            if callable(probe):
                try:
                    identity = probe()
                    foreground_probe_succeeded = True
                except (OSError, RuntimeError, ValueError):
                    identity = None
        if identity is not None:
            # Unbekannte Programme werden nie mit einem generischen Signal
            # beendet: kein versehentliches Schliessen von ssh, shell, sudo.
            key = identity[0]
            if key not in GUIDES:
                identity = None
        if self._assist_identity == identity and self._assist_process is process:
            return
        previous_identity = self._assist_identity
        self._assist_identity = identity
        self._assist_process = process if identity else None
        if previous_identity is not None and identity is None and foreground_probe_succeeded:
            self._reset_stale_foreground_mouse_modes()
        if identity:
            self.refresh_assist_language()
            self._assist_more.setVisible(identity[0] == "vim")
            self._assist_panel.show()
            getattr(self, "_vt_trace_event", lambda *_a, **_kw: None)("assist_panel", visible=True)
        else:
            self._assist_panel.hide()
            getattr(self, "_vt_trace_event", lambda *_a, **_kw: None)("assist_panel", visible=False)

    def refresh_assist_language(self):
        language = getattr(getattr(self, "window", None), "ui_language", "de")
        self._assist_help.setText(translate("terminal_extra.help", language))
        self._assist_help.setToolTip(translate("terminal_extra.help_tip", language))
        self._assist_more.setText(translate("terminal_extra.more", language))
        identity = getattr(self, "_assist_identity", None)
        guide = GUIDES.get(identity[0]) if identity else None
        if guide is None:
            self._assist_exit.setText(translate("terminal_extra.exit", language))
            self._assist_exit.setToolTip(translate("terminal_extra.exit_tip", language))
            return
        self._assist_name.setText(translate("terminal_extra.running", language).format(name=guide.label))
        if guide.primary_label == "Trennen":
            self._assist_exit.setText(translate("terminal_extra.detach", language))
            self._assist_exit.setToolTip(translate("terminal_extra.detach_tip", language))
        else:
            self._assist_exit.setText(translate("terminal_extra.exit", language))
            self._assist_exit.setToolTip(translate("terminal_extra.regular_exit_tip", language))

    def _checked_detected_program(self):
        """Unmittelbar vor der Aktion sicherstellen, dass der Job noch derselbe ist."""
        identity = self._assist_identity
        process = self._assist_process
        if (identity is None or process is not getattr(self, "process", None)
                or not getattr(self, "real_terminal_active", False)):
            return None
        probe = getattr(process, "foreground_guide", None)
        try:
            if not callable(probe) or probe() != identity:
                self._refresh_detected_program()
                return None
        except (OSError, RuntimeError, ValueError):
            return None
        return GUIDES.get(identity[0])

    def _send_assist_input(self, raw):
        guide = self._checked_detected_program()
        if guide is None:
            return False
        self._write_terminal_grid_input(raw)
        return True

    def _exit_detected_program(self):
        guide = self._checked_detected_program()
        if guide is not None:
            self._send_assist_input(guide.exit_bytes)
            # Vim/Nano/Micro entscheiden selbst ueber ungespeicherte Aenderungen.
            # Tmux/Screen erhalten ausschliesslich die programmseitige Detach-Tastenfolge.
            if self.terminal_grid is not None:
                self.terminal_grid.setFocus()

    def _show_detected_program_help(self):
        # Identitaet nur beim Oeffnen pruefen. Der Dialog ist rein lesend;
        # eine inzwischen beendete Sitzung darf keine Eingaben erhalten.
        guide = self._checked_detected_program()
        if guide is None:
            return
        from shelldeck_program_help_dialog import ProgramHelpDialog
        dialog = ProgramHelpDialog(guide, self)
        dialog.exec()
        try:
            if self.real_terminal_active and self.terminal_grid is not None:
                self.terminal_grid.setFocus()
        except RuntimeError:
            pass  # Tab kann waehrend des Dialogs geschlossen worden sein.

    def _show_detected_program_actions(self):
        guide = self._checked_detected_program()
        if guide is None or guide.name != "vim":
            return
        menu = QMenu(self)
        try:
            save = menu.addAction(translate("terminal_extra.save_exit", getattr(getattr(self, "window", None), "ui_language", "de")))
            discard = menu.addAction(translate("terminal_extra.discard_exit", getattr(getattr(self, "window", None), "ui_language", "de")))
            selected = menu.exec(self._assist_more.mapToGlobal(self._assist_more.rect().bottomLeft()))
            if selected is save:
                self._send_assist_input(b"\x1b:wq\r")
            elif selected is discard:
                from shelldeck_i18n_dialogs import localized_question
                if localized_question(self, translate("terminal_extra.discard_title", getattr(getattr(self, "window", None), "ui_language", "de")),
                        translate("terminal_extra.discard_question", getattr(getattr(self, "window", None), "ui_language", "de")),
                        getattr(getattr(self, "window", None), "ui_language", "de"), default_no=True, warning=True):
                    self._send_assist_input(b"\x1b:q!\r")
        finally:
            menu.deleteLater()
        if self.terminal_grid is not None:
            self.terminal_grid.setFocus()

    # --- Echter VT-Terminalmodus -----------------------------------------
    def real_terminal_available(self):
        """True, wenn echte VT-Darstellung möglich ist (pyte + PTY-Engine)."""
        return bool(_REAL_TERMINAL_AVAILABLE) and TerminalGridView is not None

    def set_real_terminal_mode(self, enabled, focus=True):
        """Schaltet den echten VT-Terminalmodus für diesen Tab ein/aus.

        Additiv und abgesichert: Bei fehlendem pyte wird nichts geändert
        (Rückgabe False). Der echte Terminalmodus benötigt die PTY-Engine; ist
        sie nicht aktiv, wird auf sie umgestellt. Beim Ausschalten kehrt die
        klassische Ansicht unverändert zurück.
        """
        enabled = bool(enabled)
        if enabled == getattr(self, "real_terminal_active", False):
            return True

        if enabled:
            if TerminalGridView is None or not _REAL_TERMINAL_AVAILABLE:
                return False
            if not self.process_uses_pty_engine():
                try:
                    self.set_terminal_engine("pty", restart=True)
                except Exception:
                    return False
                if not self.process_uses_pty_engine():
                    return False
            # "Reines Terminal" und "Echtes Terminal" schliessen sich aus.
            if self.inline_mode_active():
                self.set_pure_terminal_mode(False, focus=False, save=False)
            if self.terminal_grid is None:
                self.terminal_grid = TerminalGridView(
                    parent=self, font=self._effective_terminal_font(),
                    history=getattr(self.window, "vt_scrollback_lines", 2000),
                    startup_capture_eligible=self._startup_capture_eligible,
                )
                self.terminal_grid.installEventFilter(self)
                self.terminal_grid.dataReady.connect(self._write_terminal_grid_input)
                self.terminal_grid.sizeChanged.connect(self._on_terminal_grid_size)
                index = self.layout().indexOf(self.output_area)
                self.layout().insertWidget(max(0, index), self.terminal_grid)
                self.layout().setStretchFactor(self.terminal_grid, 1)
                self._apply_theme_to_grid()
            for widget in (self.output_area, self.command_task_header, self.command_task_list,
                           self.input_prompt_label, self.input_line, self.execute_button):
                widget.hide()
            self.terminal_grid.show()
            self.real_terminal_active = True
            self.sync_command_task_panel_visibility()
            self._update_auto_vt_timer()
            self._refresh_detected_program()
            if focus:
                self.terminal_grid.setFocus()
        else:
            self.real_terminal_active = False
            self._update_auto_vt_timer()
            self._refresh_detected_program()
            if self.terminal_grid is not None:
                self.terminal_grid.hide()
            for widget in (self.output_area, self.input_prompt_label,
                           self.input_line, self.execute_button):
                widget.show()
            # Sichtbarkeit der Befehls-Tabelle gemäß gespeichertem Zustand.
            try:
                self.set_command_task_panel_visible(
                    getattr(self, "command_task_panel_visible", True), save=False)
            except Exception:
                pass
            if focus:
                self.input_line.setFocus()
        self.sync_command_task_panel_visibility()
        self.sync_grid_precommand_file()
        return True

    def toggle_real_terminal_mode(self):
        return self.set_real_terminal_mode(not getattr(self, "real_terminal_active", False))

    def sync_grid_precommand_file(self):
        """Aktualisiert den nativen Shell-Hook ohne Eingaben zu manipulieren.

        Bash nutzt den Readline-Hook, ShellDeck Shell liest dieselbe Datei
        direkt vor einer eingegebenen Befehlszeile. In der klassischen Ansicht
        verarbeitet execute_command() Vorbefehle weiterhin selbst.
        """
        path = getattr(self, "_shelldeck_grid_precommand_file", None)
        if not path:
            return False
        shell = str(self.shell_type or "").strip().lower()
        active = (
            self.process_uses_pty_engine()
            and getattr(self, "real_terminal_active", False)
            and shell in {"bash", "shelldeck"}
        )
        prefix = (str(self.window.active_pre_command_text() or "")
                  if active and getattr(self, "_quick_command_apply_precommand", True) else "")
        if prefix != getattr(self, "_shelldeck_grid_precommand_last", None):
            try:
                Path(path).write_text(prefix, encoding="utf-8")
            except OSError:
                # Keine versteckte Ersatz-Ausfuehrung, die laufende Programme
                # versehentlich mit Shell-Befehlen beschicken koennte.
                return False
            self._shelldeck_grid_precommand_last = prefix
        return bool(prefix)

    def _write_terminal_grid_input(self, data):
        """Grid-Eingaben senden; opt-in Diagnose speichert niemals Nutzdaten.

        SHELLDECK_INPUT_TRACE_PATH aktiviert einen JSONL-Bericht. Jeder
        Aufruf dieser Slot-Methode erhaelt eine laufende Nummer. Mehrere
        Aufrufe fuer eine Eingabe koennen damit untersucht werden, ohne
        Tastaturinhalt oder eingegebene Befehle aufzuzeichnen.
        """
        from shelldeck_input_audit_085 import InputWriteAudit

        audit = getattr(self, "_input_write_audit_085", None)
        if audit is None:
            audit = InputWriteAudit.from_environment()
            self._input_write_audit_085 = audit
        process = getattr(self, "process", None)
        writer = getattr(process, "write", None)
        if not callable(writer):
            audit.record(bytes_count=len(bytes(data)), status="no_writer")
            return
        payload = bytes(data)
        panel = getattr(self, "command_editor", None)
        if panel is not None and panel.cancel_pending() and payload != b"\x03":
            # Never race another key against a pending editor accept. Ctrl+C
            # may still cancel a staged line; other input can be retried.
            audit.record(bytes_count=len(payload), status="editor_cancelled")
            return
        # Echt-Terminal nutzt den Bash-Readline-Hook. Qt darf Enter niemals
        # blind in "Vorbefehl + Nutzereingabe" umwandeln: Im Vordergrund kann
        # ein Editor, eine Passwortabfrage oder ein anderes Programm lesen.
        self.sync_grid_precommand_file()
        try:
            written = writer(payload)
        except Exception:
            audit.record(bytes_count=len(payload), status="exception")
            return
        audit.record(bytes_count=len(payload), status="written",
                     result=written if isinstance(written, int) else None)

    def _on_terminal_grid_size(self, rows, cols):
        """Vom Grid gemeldete Größe an das PTY weiterreichen (TIOCSWINSZ)."""
        size = (int(rows), int(cols))
        if getattr(self, "_initial_pty_shell_pending", False):
            self._schedule_initial_pty_start(size)
            return
        if getattr(self, "_initial_pty_hold_small_grid", False):
            if not self._usable_initial_pty_geometry(size):
                return
            self._initial_pty_hold_small_grid = False
        if getattr(getattr(self, "process", None), "_running", None) is False:
            return
        # Use the same single-shot timer as the host resize path. Immediate
        # grid notifications used to bypass it and trigger a Readline repaint
        # for every cell crossed during a splitter drag. The timer reads the
        # latest actual grid size, not the intermediate signal arguments.
        self._schedule_terminal_size_update()

    @staticmethod
    def _new_qprocess_decoders():
        return {
            "stdout": codecs.getincrementaldecoder("utf-8")("replace"),
            "stderr": codecs.getincrementaldecoder("utf-8")("replace"),
        }

    def _qprocess_buffered_bytes(self, process, stream):
        """Nur fuer echte QProcess-Pipes; PTY/ConPTY bleibt unveraendert."""
        channel = (QProcess.ProcessChannel.StandardOutput if stream == "stdout"
                   else QProcess.ProcessChannel.StandardError)
        original = process.readChannel()
        try:
            process.setReadChannel(channel)
            return max(0, int(process.bytesAvailable()))
        finally:
            process.setReadChannel(original)

    def _take_shell_output_chunk(self, stream):
        process = self.process
        if not isinstance(process, QProcess):
            reader = (process.readAllStandardOutput if stream == "stdout"
                      else process.readAllStandardError)
            return bytes(reader())
        if self._qprocess_output_paused:
            return b""
        channel = (QProcess.ProcessChannel.StandardOutput if stream == "stdout"
                   else QProcess.ProcessChannel.StandardError)
        original = process.readChannel()
        try:
            process.setReadChannel(channel)
            return bytes(process.read(TERMINAL_QPROCESS_READ_SLICE_BYTES))
        finally:
            process.setReadChannel(original)

    def _schedule_qprocess_output_pump(self):
        process = getattr(self, "process", None)
        if not isinstance(process, QProcess) or self._qprocess_output_paused:
            return
        if (self._qprocess_buffered_bytes(process, "stdout")
                or self._qprocess_buffered_bytes(process, "stderr")):
            if not self._qprocess_output_timer.isActive():
                self._qprocess_output_timer.start()
        else:
            self._complete_qprocess_finish_if_drained()

    def _sync_qprocess_output_backpressure(self):
        process = getattr(self, "process", None)
        if not isinstance(process, QProcess):
            return
        pending = self._output_queue.pending_chars
        if pending >= TERMINAL_QPROCESS_BACKPRESSURE_HIGH_CHARS:
            self._qprocess_output_paused = True
        elif pending <= TERMINAL_QPROCESS_BACKPRESSURE_LOW_CHARS:
            self._qprocess_output_paused = False
            self._schedule_qprocess_output_pump()

    def _pump_qprocess_output(self):
        process = getattr(self, "process", None)
        if not isinstance(process, QProcess) or self._qprocess_output_paused:
            return
        # Maximal ein Leseschritt pro Kanal und Qt-Tick, auch wenn Qt selbst
        # bereits sehr viele Bytes gepuffert hat.
        self.handle_stdout(_from_pump=True)
        self.handle_stderr(_from_pump=True)
        self._schedule_qprocess_output_pump()

    def _complete_qprocess_finish_if_drained(self):
        finish = self._qprocess_deferred_finish
        if finish is None:
            return
        process, generation, code = finish
        if (self.process is not process or self._shell_generation != generation
                or self._qprocess_output_paused):
            return
        if (self._qprocess_buffered_bytes(process, "stdout")
                or self._qprocess_buffered_bytes(process, "stderr")):
            return
        self._qprocess_deferred_finish = None
        # Bei einer unvollstaendigen UTF-8-Sequenz zum Ende kein Byte verlieren.
        decoder = getattr(self, "_bash_completion_decoder", None)
        for stream in ("stdout", "stderr"):
            tail = self._qprocess_decoders[stream].decode(b"", final=True)
            if tail:
                if stream == "stdout" and decoder is not None:
                    visible, _codes = decoder.feed(tail)
                    tail = visible
                self.queue_terminal_output(tail, self.terminal_stderr_color() if stream == "stderr" else None)
        if decoder is not None:
            self.queue_terminal_output(decoder.finish())
            self._bash_completion_decoder = None
            self._bash_completion_pending = False
        # A shell exit does not necessarily emit a completion frame (for
        # example `exit`, SIGTERM or a failed shell initialisation). Do not
        # leave the GUI stuck in a waiting-for-command state.
        if getattr(self, "_qprocess_bash_batch", False):
            self._awaiting_command_completion = False
            self.interaction_prompt_active = False
            # A dead permanent Bash cannot preserve exports, functions or cwd.
            # Do not pretend its state survived; restart is explicitly requested.
            self._batch_shell_lost_state = True
            self.queue_terminal_output(
                "\n[ShellDeck] " + translate("launch_ui.batch_lost", getattr(getattr(self, "window", None), "ui_language", "de")) + "\n")
        self._finalize_shell_process_finished(code)

    def _finalize_shell_process_finished(self, exit_code):
        self.set_client_mode(False)
        self.finish_active_command_task(status=("erfolgreich" if int(exit_code) == 0 else "Fehler"), exit_code=exit_code)
        self.queue_terminal_output("\n" + translate("launch_ui.process_exit", getattr(getattr(self, "window", None), "ui_language", "de")).format(code=exit_code))

    def handle_stdout(self, _from_pump=False):
        emitter = self.sender()
        if not _from_pump and emitter is not None and emitter is not getattr(self, "process", None):
            return  # Signal from a replaced engine; never read the new process.
        raw = self._take_shell_output_chunk("stdout")
        if not raw:
            return
        if (not getattr(self, "real_terminal_active", False)
                and getattr(self.process, "_shelldeck_engine", "") == "pty"):
            switch = getattr(self, "_auto_vt_from_foreground", None)
            if callable(switch):
                switch()
        if getattr(self, "real_terminal_active", False) and self.terminal_grid is not None:
            self._tab_output_revision = getattr(self, "_tab_output_revision", 0) + 1
            self.terminal_grid.feed(raw)
            self.sync_shelldeck_venv_badge_from_terminal_prompt()
            self._reset_mouse_modes_at_shell_prompt()
            self._schedule_qprocess_output_pump()
            return
        completed_codes = []
        decoder = getattr(self, "_bash_completion_decoder", None)
        if decoder is not None and isinstance(self.process, QProcess):
            # The marker is framed by RS/US control bytes. ANSI/control
            # cleaning removes these bytes, so decode the frame BEFORE
            # preparing the remaining visible output for the transcript.
            if sys.platform != "win32":
                decoded = self._qprocess_decoders["stdout"].decode(bytes(raw), final=False)
            else:
                decoded = self._decode_process_output(raw)
            visible, completed_codes = decoder.feed(decoded)
            data = self.decoded_terminal_output(b"", predecoded_text=visible)
            if completed_codes:
                # Danach wieder die normale Bash-Prompt-Erkennung verwenden.
                self._bash_completion_pending = False
                self._bash_completion_decoder = None
                self._awaiting_command_completion = False
                if getattr(self, "_qprocess_bash_batch", False):
                    # A successful completion frame is authoritative.  The
                    # QProcess itself remains alive between commands.
                    self.reset_interaction_prompt_mode()
        else:
            # Legacy QProcess output and non-QProcess backends still need
            # the normal decode path when no completion decoder is active.
            data = self.decoded_terminal_output(
                raw, qprocess_stream="stdout" if isinstance(self.process, QProcess) else None)
        if data:
            self.queue_terminal_output(data)
            self.append_command_task_output("stdout", data)
        # One completion marker closes exactly one command task. Any
        # output following that marker stays visible without reopening the
        # prompt-driven completion path in batch mode.
        for exit_code in completed_codes:
            self.finish_active_command_task(
                status="erfolgreich" if exit_code == 0 else "Fehler",
                exit_code=exit_code,
            )
        if not getattr(self, "_qprocess_bash_batch", False):
            self.handle_possible_password_prompt(data)
            self.handle_possible_interactive_prompt(data)
            self.refresh_password_prompt_state_after_output()
            self.refresh_interaction_prompt_state_after_output()
            self.finish_active_command_task_if_prompt_returned()
        if not self._prompt_label_refresh_timer.isActive():
            self._prompt_label_refresh_timer.start()
        self._schedule_qprocess_output_pump()

    def handle_stderr(self, _from_pump=False):
        emitter = self.sender()
        if not _from_pump and emitter is not None and emitter is not getattr(self, "process", None):
            return  # Signal from a replaced engine; never read the new process.
        raw = self._take_shell_output_chunk("stderr")
        if not raw:
            return
        if (not getattr(self, "real_terminal_active", False)
                and getattr(self.process, "_shelldeck_engine", "") == "pty"):
            switch = getattr(self, "_auto_vt_from_foreground", None)
            if callable(switch):
                switch()
        if getattr(self, "real_terminal_active", False) and self.terminal_grid is not None:
            self._tab_output_revision = getattr(self, "_tab_output_revision", 0) + 1
            self.terminal_grid.feed(raw)
            self.sync_shelldeck_venv_badge_from_terminal_prompt()
            self._reset_mouse_modes_at_shell_prompt()
            self._schedule_qprocess_output_pump()
            return
        data = self.decoded_terminal_output(
            raw, qprocess_stream="stderr" if isinstance(self.process, QProcess) else None)
        self.queue_terminal_output(data, self.terminal_stderr_color())
        self.append_command_task_output("stderr", data)
        self.handle_possible_password_prompt(data)
        self.handle_possible_interactive_prompt(data)
        self.refresh_password_prompt_state_after_output()
        self.refresh_interaction_prompt_state_after_output()
        self.finish_active_command_task_if_prompt_returned()
        if not self._prompt_label_refresh_timer.isActive():
            self._prompt_label_refresh_timer.start()
        self._schedule_qprocess_output_pump()

    def handle_finished(self, exit_code, exit_status):
        emitter = self.sender()
        if emitter is not None and emitter is not getattr(self, "process", None):
            return  # Signal from a replaced engine; never read the new process.
        if isinstance(self.process, QProcess):
            self._qprocess_deferred_finish = (
                self.process, self._shell_generation, int(exit_code))
            self._sync_qprocess_output_backpressure()
            self._schedule_qprocess_output_pump()
            return
        self._finalize_shell_process_finished(exit_code)

    def handle_process_error(self, error):
        emitter = self.sender()
        if emitter is not None and emitter is not getattr(self, "process", None):
            return  # Signal from a replaced engine; never read the new process.
        self.set_client_mode(False)
        self.queue_terminal_output("\n" + translate("launch_ui.shell_start_failed", getattr(getattr(self, "window", None), "ui_language", "de")).format(error=self.process.errorString()))

    def _effective_terminal_font(self):
        return QFont(getattr(self, "_terminal_display_font", self.window.terminal_font))

    def _handle_terminal_zoom_event(self, source, event):
        """Consume only tab-local zoom gestures, before Qt or PTY input."""
        kind = event.type()
        if kind not in (QEvent.Type.Wheel, QEvent.Type.KeyPress,
                        QEvent.Type.ShortcutOverride):
            return False
        output = getattr(self, "output_area", None)
        entry = getattr(self, "input_line", None)
        grid = getattr(self, "terminal_grid", None)
        prompt = getattr(self, "input_prompt_label", None)
        if output is None or entry is None or prompt is None:
            return False
        if source not in (output, output.viewport(), entry, entry.viewport(), prompt, grid):
            return False
        if source is grid:
            model = grid._model
            # The application's mouse/keyboard protocol takes priority. Reedline
            # is ShellDeck's own prompt, not an arbitrary foreground TUI.
            if (model is None or grid._local_mouse_selection
                    or model.in_alternate_screen()
                    or (grid._mouse_tracking_level() and not grid._shelldeck_line_editor_active())):
                self._zoom_wheel_remainder = 0
                self._zoom_pixel_remainder = 0
                return False
        mods = event.modifiers()
        ctrl = Qt.KeyboardModifier.ControlModifier  # Cmd on macOS, per Qt
        prefs = zoom_preferences(getattr(self.window, "terminal_zoom_preferences", None))
        if not prefs["enabled"]:
            self._zoom_wheel_remainder = 0
            self._zoom_pixel_remainder = 0
            # QTextEdit implements its own Ctrl+wheel zoom. Block that path
            # when disabled; ordinary scrolling and VT program input stay intact.
            if source is not grid and kind == QEvent.Type.Wheel and mods == ctrl:
                event.accept()
                return True
            return False
        if kind == QEvent.Type.Wheel:
            if mods != ctrl:
                self._zoom_wheel_remainder = 0
                self._zoom_pixel_remainder = 0
                return False
            delta = event.angleDelta().y()
            if not delta and not event.pixelDelta().y():
                return False
            # Angle deltas are in eighths of a degree; accumulate high-resolution
            # devices rather than magnifying on every tiny movement.
            if delta:
                self._zoom_pixel_remainder = 0
                steps, self._zoom_wheel_remainder = wheel_steps(
                    getattr(self, "_zoom_wheel_remainder", 0), delta)
            else:
                self._zoom_wheel_remainder = 0
                # Pixel-only touchpad events: 40 vertical pixels per step.
                steps, self._zoom_pixel_remainder = wheel_steps(
                    getattr(self, "_zoom_pixel_remainder", 0), event.pixelDelta().y() * 3)
            if steps:
                self.zoom_terminal_font(steps)
        else:
            mods &= ~Qt.KeyboardModifier.KeypadModifier
            key = event.key()
            if not (mods == ctrl or (mods == ctrl | Qt.KeyboardModifier.ShiftModifier
                                     and key == Qt.Key.Key_Plus)):
                return False
            if key not in (Qt.Key.Key_Plus, Qt.Key.Key_Equal, Qt.Key.Key_Minus, Qt.Key.Key_0):
                return False
            if kind == QEvent.Type.KeyPress:
                self._zoom_wheel_remainder = 0
                self.zoom_terminal_font(-1 if key == Qt.Key.Key_Minus else 1,
                                        reset=key == Qt.Key.Key_0)
        event.accept()
        return True

    def zoom_terminal_font(self, steps=0, *, reset=False):
        """Apply one gesture to the active tab or all host-owned terminal tabs."""
        prefs = zoom_preferences(getattr(self.window, "terminal_zoom_preferences", None))
        if not prefs["enabled"]:
            return
        tabs = [self]
        all_tabs = getattr(self.window, "all_terminal_tabs", None)
        if prefs["all_tabs"] and callable(all_tabs):
            tabs.extend(tab for _, _, tab in all_tabs() if tab is not self)
        changed = False
        for tab in tabs:
            changed = tab._zoom_one_terminal(steps * prefs["step"], reset=reset) or changed
        if changed and prefs["indicator"] and self.isVisible():
            font = self._effective_terminal_font()
            size = self.terminal_zoom_size()
            unit = "px" if font.pixelSize() > 0 else "pt"
            # Units are technical identifiers; the prefix is localized.
            label = translate("zoom.size", getattr(self.window, "ui_language", "de"))
            QToolTip.showText(self.mapToGlobal(self.rect().topRight()),
                              f"{label}: {size:g} {unit}", self, self.rect(), 1500)
        if changed and prefs["persist"]:
            save = getattr(self.window, "save_settings", None)
            if callable(save):
                save()

    def terminal_zoom_size(self):
        font = self._effective_terminal_font()
        return font.pixelSize() if font.pixelSize() > 0 else font.pointSizeF()

    def restore_terminal_zoom(self, size):
        font = self._effective_terminal_font()
        pixels = font.pixelSize() > 0
        size = saved_zoom_size(size, pixels=pixels)
        if size is None:
            return
        if pixels:
            font.setPixelSize(int(size))
        else:
            font.setPointSizeF(size)
        self._apply_terminal_font(font)

    def _zoom_one_terminal(self, steps=0, *, reset=False):
        """Change the effective font without touching process or host default."""
        base = QFont(getattr(self, "_terminal_base_font", self.window.terminal_font))
        font = self._effective_terminal_font()
        if reset:
            font = base
        elif steps:
            pixels = font.pixelSize() > 0
            current = font.pixelSize() if pixels else font.pointSizeF()
            target = zoom_size(current, steps, pixels=pixels)
            if pixels:
                font.setPixelSize(int(target))
            else:
                font.setPointSizeF(target)
        else:
            return False
        if font != self._effective_terminal_font():
            self._apply_terminal_font(font)
            return True
        return False

    def set_terminal_font(self, font):
        # Explicit global font selection is a new baseline, not a local zoom.
        self._terminal_base_font = QFont(font)
        self._zoom_wheel_remainder = 0
        self._zoom_pixel_remainder = 0
        self._apply_terminal_font(font)

    def _apply_terminal_font(self, font):
        self._terminal_display_font = QFont(font)
        self.output_area.setFont(QFont(font))
        self.output_area.document().setDefaultFont(QFont(font))
        self.input_line.setFont(QFont(font))
        if hasattr(self, "input_prompt_label"):
            self.input_prompt_label.setFont(QFont(font))
        grid = getattr(self, "terminal_grid", None)
        if grid is not None:
            grid.setFont(QFont(font))
        self.update_command_task_table_height()

    def _apply_theme_to_grid(self):
        """Übernimmt Hintergrund-/Vordergrund-/Auswahlfarbe des Themes ins Grid."""
        grid = getattr(self, "terminal_grid", None)
        if grid is None:
            return
        try:
            theme = self.window.active_theme()
            background = self.window.normalize_hex_color(theme.get("background"), "#181818")
            foreground = self.window.normalize_hex_color(theme.get("foreground"), "#FFFFFF")
            colors = self.window.terminal_colors()
            stdout_color = self.window.normalize_hex_color(colors.get("stdout"), foreground)
            selection = self.window.normalize_hex_color(colors.get("selection"), "#2D5F93")
            grid.default_bg = QColor(background)
            grid.default_fg = QColor(stdout_color)
            grid.selection_bg = QColor(selection)
            grid.set_prompt_role_colors(colors)
            grid.setFont(self._effective_terminal_font())
            grid.update()
        except Exception:
            pass

    def apply_theme(self):
        theme = self.window.active_theme()
        background = self.window.normalize_hex_color(theme.get("background"), "#181818")
        foreground = self.window.normalize_hex_color(theme.get("foreground"), "#FFFFFF")
        input_background = self.window.normalize_hex_color(theme.get("input_background"), background)
        accent = self.window.normalize_hex_color(theme.get("accent"), "#339CFF")
        terminal_colors = self.window.terminal_colors()
        stdout_color = self.window.normalize_hex_color(terminal_colors.get("stdout"), foreground)
        input_text_color = self.window.normalize_hex_color(terminal_colors.get("input_text"), foreground)
        selection_color = self.window.normalize_hex_color(terminal_colors.get("selection"), "#2D5F93")
        try:
            background_opacity = max(0, min(100, int(theme.get("background_opacity", 100))))
        except (TypeError, ValueError):
            background_opacity = 100
        try:
            contrast = max(0, min(100, int(theme.get("contrast", 60))))
        except (TypeError, ValueError):
            contrast = 60

        background_rgba = self.window.rgba_color(background, background_opacity)
        input_background_rgba = self.window.rgba_color(input_background, background_opacity)

        border_width = 1 if contrast < 85 else 2
        radius = 8 if bool(theme.get("transparent_sidebar", True)) else 2
        border_color = self.window.readable_border_color(background)
        input_border_color = self.window.readable_border_color(input_background)
        translucent = background_opacity < 100

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, translucent)
        self.setStyleSheet("background: transparent;" if translucent else "")
        self.output_area.setStyleSheet(
            "QTextEdit {"
            f" background-color: {background_rgba};"
            f" color: {stdout_color};"
            f" border: {border_width}px solid {border_color};"
            f" border-radius: {radius}px;"
            " padding: 8px;"
            f" selection-background-color: {selection_color};"
            "}"
            "QTextEdit:focus {"
            f" border: {border_width}px solid {accent};"
            "}"
        )
        self.output_area.setTextColor(QColor(stdout_color))
        if self.terminal_document_is_small_enough_for_highlighting():
            self.highlighter.set_terminal_colors(terminal_colors)
        else:
            self.highlighter.set_terminal_colors(terminal_colors, rehighlight=False)
        self.input_line.setStyleSheet(
            "QPlainTextEdit {"
            f" background-color: {input_background_rgba};"
            f" color: {input_text_color};"
            f" border: {border_width}px solid {input_border_color};"
            f" border-radius: {radius}px;"
            " padding: 6px;"
            f" selection-background-color: {selection_color};"
            "}"
            "QPlainTextEdit:focus {"
            f" border: {border_width}px solid {accent};"
            "}"
        )
        if hasattr(self, "input_prompt_label"):
            self.input_prompt_label.setStyleSheet(
                "QLineEdit {"
                f" background-color: {input_background_rgba};"
                f" color: {input_text_color};"
                f" border: {border_width}px solid {input_border_color};"
                f" border-radius: {radius}px;"
                " padding: 5px 8px;"
                f" selection-background-color: {selection_color};"
                "}"
            )
        self.execute_button.setStyleSheet(
            "QPushButton {"
            f" background-color: {accent};"
            " color: white;"
            " border: none;"
            " border-radius: 6px;"
            " padding: 7px 12px;"
            "}"
            "QPushButton:hover {"
            " background-color: #4AA8FF;"
            "}"
            "QPushButton:pressed {"
            " background-color: #1E7FCC;"
            "}"
        )
        panel = getattr(self, "command_editor", None)
        if panel is not None:
            panel.editor.setStyleSheet(self.input_line.styleSheet())
            panel.editor.setFont(self.window.terminal_font)
        # Das echte VT-Grid (falls aktiv) an dieselben Themefarben koppeln.
        self._apply_theme_to_grid()



    # ---- Stabile oeffentliche API fuer einbettende Anwendungen (z.B. Visual Edit) ----

    def run_command(self, command, cwd=None):
        """Fuehrt einen Shell-Befehl ueber die normale ShellDeck-Pipeline aus.

        Optional wird vorher der Arbeitsordner gewechselt. Der Befehl
        durchlaeuft dieselbe Verarbeitung wie eine manuelle Eingabe
        (Historie, Passwort-/Interaktions-/Client-Modus, cls, Vorbefehle).
        """
        if cwd:
            self.set_working_directory(cwd)
        text = str(command or "").strip()
        if not text:
            return
        if self.inline_mode_active() and self.inline_markers_valid():
            self.set_inline_input_text(text)
            self.submit_inline_command()
            return
        self.input_line.setPlainText(text)
        self.execute_command()

    def append_output(self, text):
        """Zeigt Text als normale Ausgabe an (keine echte Shell-Ausgabe noetig)."""
        self.queue_terminal_output(text)

    def append_error(self, text):
        """Zeigt Text in der Fehlerfarbe (stderr) an."""
        self.queue_terminal_output(text, self.terminal_stderr_color())

    def append_system_message(self, text):
        """Zeigt eine Systemmeldung der einbettenden Anwendung an.

        Systemmeldungen sind keine Shell-Ausgaben; sie werden farblich wie
        Befehle hervorgehoben und immer als eigene Zeile ausgegeben.
        """
        value = str(text or "").rstrip("\n")
        if not value:
            return
        color = QColor(self.window.terminal_color("command", "#7DD3FC"))
        self.queue_terminal_output(f"{value}\n", color)

    def clear_output(self):
        """Leert die Terminalausgabe (im Reines-Terminal-Modus mit frischem Prompt)."""
        self.clear_terminal_output()

    def set_working_directory(self, path):
        """Setzt den Arbeitsordner; bei laufender Shell per cd-Befehl."""
        text = str(path or "").strip()
        if not text:
            return
        try:
            directory = Path(text).expanduser()
            if not directory.is_dir():
                self.append_system_message(translate("embed_ui.folder_missing", getattr(getattr(self, "window", None), "ui_language", "de")).format(path=text))
                return
            resolved = str(directory.resolve())
        except OSError:
            self.append_system_message(translate("embed_ui.folder_invalid", getattr(getattr(self, "window", None), "ui_language", "de")).format(path=text))
            return
        self.current_working_directory = resolved
        process = getattr(self, "process", None)
        if process is not None and process.state() == QProcess.ProcessState.Running:
            if str(self.shell_type or "").lower() == "cmd":
                self.write_shell_command(f'cd /d "{resolved}"')
            else:
                self.write_shell_command(f'cd "{resolved}"')
        self.update_input_prompt_label()

    def get_working_directory(self):
        """Liefert den aktuell erkannten Arbeitsordner."""
        return str(self.refresh_current_working_directory() or "")

    def stop_current_process(self):
        """Unterbricht den laufenden Befehl/Prozess (wie Ctrl+C)."""
        self.interrupt_current_command()

    def send_text(self, text):
        """Sendet Text roh an den laufenden Prozess (ohne implizites Enter)."""
        panel = getattr(self, "command_editor", None)
        if panel is not None and panel.cancel_pending():
            return
        payload = str(text or "")
        if not payload:
            return
        process = getattr(self, "process", None)
        if process is None or process.state() != QProcess.ProcessState.Running:
            self.append_system_message(translate("embed_ui.inactive", getattr(getattr(self, "window", None), "ui_language", "de")))
            return
        process.write(self.encode_process_input(payload))
        process.waitForBytesWritten(1000)

    def send_return(self):
        """Sendet ein einzelnes Return/Enter an den laufenden Prozess."""
        self.send_return_key()


# Rueckwaertskompatibler Klassenname: Die ShellDeck-App (Tabs, Profile,
# Workspaces, isinstance-Pruefungen) verwendet weiterhin "TerminalTab".
TerminalTab = ShellDeckTerminalWidget

__all__ = [
    "ShellDeckTerminalWidget",
    "TerminalTab",
    "DefaultTerminalHost",
    "command_targets_shelldeck",
    "TerminalOutputArea",
    "TerminalHighlighter",
    "OllamaApiWorker",
    "PtyTerminalProcess",
    "PtyReaderThread",
    "PosixPtyChild",
]
