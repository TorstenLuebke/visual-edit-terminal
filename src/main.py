
import sys
import re
import json
import time
from datetime import datetime
import os
import traceback
import faulthandler
import signal
import shutil
import subprocess
import shlex
import socket
import getpass
import urllib.error
import urllib.request
from pathlib import Path
# A user-confirmed diagnostic restart must wait for the previous GUI to close
# and save its workspace before we construct tabs or run startup commands.
from shelldeck_vt_startup_capture_274 import wait_for_restarted_parent
wait_for_restarted_parent()
# The GUI and its embedded PTYs must not consume the launcher's controlling
# terminal. Isolate terminal-launched GUI sessions before importing Qt;
# graphical desktop launches without a controlling terminal are unchanged.
if __name__ == "__main__" and os.name == "posix":
    from shelldeck_startup_session import relaunch_without_controlling_tty
    _session_result = relaunch_without_controlling_tty()
    if _session_result is not None:
        raise SystemExit(_session_result)

from shelldeck_version import APP_VERSION
from shelldeck_terminal_zoom import zoom_preferences
from shelldeck_qt_logging import configure_wayland_textinput_logging
from shelldeck_quick_commands import (
    load_quick_commands, save_quick_commands, normalized_command, resolved_command,
    profile_target, matching_profile_tab, command_for_target,
)
from shelldeck_quick_groups import MAX_COMMANDS, export_group, import_group, matching_commands, reorder_visible, group_allowed, project_root, change_group, command_from_draft, group_preferences, managed_group_names
from shelldeck_command_draft import normalize_draft, DraftError
from shelldeck_quick_commands_ui import QuickCommandsDock, QuickCommandDialog, quick_question
from shelldeck_quick_shortcuts import shortcut_identity, system_shortcut_conflict
from shelldeck_vt_diagnostics_help_283 import vt_diagnostics_help_section
from shelldeck_help_dialog import ShellDeckHelpDialog
from shelldeck_i18n import LANGUAGES, language_store_path, load_language, save_language, translate, update_labels
from shelldeck_rtl import WindowDirectionScope, apply_ui_direction, keep_technical_ltr
from shelldeck_i18n_dialogs import localized_text_input, localized_warning, localized_information, localized_question, localized_int_input, localized_choice_input, localize_dialog_buttons, localize_standard_dialog, localized_multiline_input
from shelldeck_profiles import normalize_profile, normalize_profiles, profile_display_label, profile_from_tab
from shelldeck_workspaces import normalize_workspace, normalize_workspaces, workspace_display_label, workspace_from_tabs
from shelldeck_ollama import build_generate_payload, extract_generate_response, list_ollama_models, ollama_api_error_message, markdown_chat_export, normalize_system_prompt
from shelldeck_file_context import append_file_context_to_prompt, build_file_context_block, read_text_file_context
from shelldeck_markdown import extract_code_blocks, ollama_answer_to_html
from shelldeck_backend_manager import missing_backend_packages
from shelldeck_command_history import CommandHistoryDialog
from shelldeck_cli import parse_launch_arguments, resolve_directory
from shelldeck_scrollback import (
    DEFAULT_SCROLLBACK_BLOCKS, MIN_SCROLLBACK_BLOCKS, MAX_SCROLLBACK_BLOCKS,
    normalize_scrollback_blocks,
    DEFAULT_VT_SCROLLBACK_LINES, MIN_VT_SCROLLBACK_LINES, MAX_VT_SCROLLBACK_LINES,
    normalize_vt_scrollback_lines,
)
import shelldeck_system_integration as system_integration
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QTextEdit, QVBoxLayout, QWidget,
    QPlainTextEdit, QProgressBar, QFontDialog, QColorDialog, QInputDialog, QPushButton,
    QDialog, QFormLayout, QHBoxLayout, QGridLayout, QLabel, QComboBox, QSlider,
    QDialogButtonBox, QCheckBox, QScrollArea, QTabWidget, QMenu, QFileDialog, QGroupBox,
    QLineEdit, QListWidget, QListWidgetItem, QSplitter, QMessageBox, QSpinBox
)
from PySide6.QtCore import Qt, QProcess, QEvent, QThread, Signal, QTimer, QByteArray
from PySide6.QtGui import (
    QTextCursor, QTextDocument, QFont, QTextCharFormat, QColor, QSyntaxHighlighter,
    QAction, QActionGroup, QShortcut, QKeySequence, QPalette, QTextOption
)


from shelldeck_terminal_widget import (
    ShellDeckTerminalWidget, TerminalTab, DefaultTerminalHost,
    PtyTerminalProcess, TerminalOutputArea, TerminalHighlighter,
    command_targets_shelldeck, find_shelldeck_shell_executable,
)

LOG_FILE = Path.home() / "TerminalApp.log"
_LOG_HANDLE = None
APP_NAME = "ShellDeck Terminal"

def install_crash_logging():
    global _LOG_HANDLE
    try:
        _LOG_HANDLE = LOG_FILE.open("a", encoding="utf-8")
        faulthandler.enable(file=_LOG_HANDLE, all_threads=True)
    except OSError:
        _LOG_HANDLE = None

    # Haenger-Diagnose: Bei einem eingefrorenen Fenster liefert
    #     kill -USR1 $(pgrep -f "python.*src/main.py")
    # den kompletten Stack aller Threads in ~/TerminalApp.log, ohne die
    # Anwendung zu beenden. Nur dort verfuegbar, wo SIGUSR1 existiert.
    if _LOG_HANDLE is not None and hasattr(signal, "SIGUSR1"):
        try:
            faulthandler.register(
                signal.SIGUSR1, file=_LOG_HANDLE, all_threads=True, chain=False
            )
        except (AttributeError, OSError, RuntimeError, ValueError):
            pass

    def handle_exception(exc_type, exc_value, exc_tb):
        try:
            with LOG_FILE.open("a", encoding="utf-8") as log:
                log.write("\nUnbehandelte Python-Ausnahme:\n")
                log.write("".join(traceback.format_exception(exc_type, exc_value, exc_tb)))
        except OSError:
            pass
        sys.__excepthook__(exc_type, exc_value, exc_tb)

    sys.excepthook = handle_exception


class DetachedTerminalWindow(QMainWindow):
    def __init__(self, owner, title="Entkoppelte Tabs", window_id=""):
        super().__init__(owner)
        self.owner = owner
        apply_ui_direction(self, getattr(owner, "ui_language", "de"))
        self.window_id = str(window_id or "").strip() or owner.next_detached_window_id()
        self._closing_from_owner = False
        self.setWindowTitle(f"{APP_NAME} - {title}")
        self.resize(900, 600)
        central = QWidget(self)
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        self.tab_widget = owner.create_terminal_tab_widget(detached_window=self)
        layout.addWidget(self.tab_widget)

    def add_tab(self, tab, label=None):
        label = label or getattr(tab, "custom_title", "") or getattr(tab, "title", "Terminal") or "Terminal"
        index = self.tab_widget.addTab(tab, label)
        self.tab_widget.setCurrentIndex(index)
        self.owner.active_tab_widget = self.tab_widget
        self.owner.update_tab_title(tab)
        self.owner.apply_color_scheme()
        self.show()
        self.raise_()
        self.activateWindow()
        return index

    def is_empty(self):
        return self.tab_widget.count() <= 0

    def reattach_all_tabs(self):
        while self.tab_widget.count() > 0:
            tab = self.tab_widget.widget(0)
            label = self.tab_widget.tabText(0)
            self.tab_widget.removeTab(0)
            self.owner.attach_existing_tab_to_main(tab, label=label)

    def closeEvent(self, event):
        if getattr(self, "_closing_from_owner", False):
            event.accept()
            return
        self.reattach_all_tabs()
        self.owner.unregister_detached_window(self)
        self.owner.save_settings()
        event.accept()



class TerminalWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} {APP_VERSION}")
        self.history = []
        self.default_command = ""
        # Wiederverwendbares, nicht-modales Handbuch (F1).
        self._help_window = None
        self.color_scheme_name = "Dunkel"
        self.theme_mode = "dark"
        self.window_opacity = 100
        self.theme_config = self.default_theme_config()
        self.shell_type = self.default_shell_type()
        self.terminal_engine = "auto"
        from shelldeck_qprocess_bash_batch import default_batch_mode
        self.qprocess_bash_mode = default_batch_mode()
        # True, sobald der Benutzer die Engine bewusst ausgewaehlt hat (Liste,
        # Menue oder gespeicherte Einstellung). Nur solange das False ist, darf
        # create_shell_process() unter Linux/macOS automatisch auf PTY anheben.
        self.terminal_engine_is_user_choice = False
        self.max_history_size = 1000
        self.scrollback_blocks = DEFAULT_SCROLLBACK_BLOCKS
        self.vt_scrollback_lines = DEFAULT_VT_SCROLLBACK_LINES
        self.terminal_font = QFont("Courier New", 10)
        self.terminal_zoom_preferences = zoom_preferences()
        self.saved_tabs = []
        self.saved_paths = []
        self.tab_profiles = []
        self.workspaces = []
        self.default_start_directory = ""
        self.selected_ollama_model = ""
        self.ai_features_enabled = False
        self.carry_over_profiles_on_exit = False
        self.carry_over_workspaces_on_exit = False
        self.active_workspace_name = ""
        self.command_history_entries = []
        self._command_history_save_pending = False
        self.command_history_dialog = None
        self.pre_command_visible = True
        self.pre_command_enabled = False
        self.pre_command_text = ""
        self.pre_command_history = []
        # Im Modus „Reines Terminal“ zeichnet ShellDeck einen eigenen, editierbaren
        # Prompt. Der native Shell-Prompt wird dort ausgeblendet, damit nicht beide
        # Prompt-Zeilen direkt hintereinander erscheinen.
        self.hide_native_prompt_in_pure_terminal = True
        self.detached_windows = []
        self.history_file = Path.home() / ".visual_edit_terminal_history"
        self.settings_file = Path.home() / ".visual_edit_terminal_settings.json"
        self.language_store_file = language_store_path()
        workspace_config_base = self.language_store_file.parent
        self.workspace_store_file = workspace_config_base / "workspaces.json"
        self.pre_command_store_file = workspace_config_base / "pre_command.json"
        self.terminal_engine_store_file = workspace_config_base / "terminal_engine.json"
        self.theme_store_file = workspace_config_base / "theme.json"
        self.command_history_store_file = workspace_config_base / "command_history.json"
        self.quick_commands_store_file = workspace_config_base / "quick_commands.json"
        self.ui_language = load_language(self.language_store_file)
        self._direction_scope = WindowDirectionScope(self, self.ui_language)
        self.quick_commands_data = load_quick_commands(self.quick_commands_store_file)
        self.quick_command_shortcuts = []
        self.shortcut_preferences = {}
        self.load_history()
        self.load_command_history()

        menubar = self.menuBar()
        self.file_menu = menubar.addMenu("&Datei")

        new_tab_action = QAction("Neuer Tab", self)
        new_tab_action.setShortcut("Ctrl+T")
        new_tab_action.triggered.connect(self.new_tab)
        self.file_menu.addAction(new_tab_action)

        self.new_backend_tab_menu = self.file_menu.addMenu("Neuer Tab mit Backend")
        self.new_backend_tab_menu.aboutToShow.connect(self.rebuild_new_backend_tab_menu)

        attach_file_action = QAction("Datei an aktuellen Prompt anhängen", self)
        attach_file_action.triggered.connect(self.attach_file_to_current_prompt)
        self.file_menu.addAction(attach_file_action)

        close_tab_action = QAction("Aktuellen Tab schließen", self)
        close_tab_action.setShortcut("Ctrl+W")
        close_tab_action.triggered.connect(self.close_current_tab)
        self.file_menu.addAction(close_tab_action)

        duplicate_tab_action = QAction("Tab duplizieren", self)
        duplicate_tab_action.setShortcut("Ctrl+D")
        duplicate_tab_action.triggered.connect(self.duplicate_current_tab)
        self.file_menu.addAction(duplicate_tab_action)

        rename_tab_action = QAction("Tab umbenennen", self)
        rename_tab_action.setShortcut("F2")
        rename_tab_action.triggered.connect(self.rename_current_tab)
        self.file_menu.addAction(rename_tab_action)
        self.file_menu.addSeparator()

        exit_action = QAction("&Beenden", self)
        exit_action.setShortcut("Ctrl+Q")
        exit_action.triggered.connect(self.close)
        self.file_menu.addAction(exit_action)

        self.paths_menu = menubar.addMenu("&Pfade")

        self.profiles_menu = menubar.addMenu("&Profile")

        self.workspaces_menu = menubar.addMenu("&Workspaces")

        self.view_menu = menubar.addMenu("&Ansicht")
        self.view_menu.setToolTipsVisible(True)
        self.view_menu.aboutToShow.connect(self.update_view_menu_state)

        self.pre_command_bar_action = QAction("Vorbefehl-Leiste anzeigen", self)
        self.pre_command_bar_action.setCheckable(True)
        self.pre_command_bar_action.setChecked(True)
        self.pre_command_bar_action.triggered.connect(self.set_pre_command_bar_visible)
        self.view_menu.addAction(self.pre_command_bar_action)

        # Alle Befehle der Leiste liegen gesammelt in EINEM Untermenü.
        self.quick_commands_menu = self.view_menu.addMenu("Schnellbefehle")
        self.quick_commands_menu.setToolTipsVisible(True)
        self.quick_commands_action = QAction("Leiste anzeigen", self)
        self.quick_commands_action.setCheckable(True)
        self.quick_commands_action.triggered.connect(self.set_quick_commands_visible)
        self.quick_commands_menu.addAction(self.quick_commands_action)

        self.quick_commands_toggle_action = QAction("Leiste öffnen/einklappen", self)
        self.quick_commands_toggle_action.setShortcut("F8")
        self.quick_commands_toggle_action.triggered.connect(self.toggle_quick_commands)
        self.quick_commands_menu.addAction(self.quick_commands_toggle_action)

        self.quick_commands_menu.addSeparator()
        self.quick_commands_pin_action = QAction("Dauerhaft anheften (📌)", self)
        self.quick_commands_pin_action.setCheckable(True)
        self.quick_commands_pin_action.triggered.connect(self.pin_quick_commands)
        self.quick_commands_menu.addAction(self.quick_commands_pin_action)
        self.quick_commands_position_menu = self.quick_commands_menu.addMenu("Position")
        self.quick_commands_side_group = QActionGroup(self)
        self.quick_commands_side_group.setExclusive(True)

        self.quick_commands_left_action = QAction("Links", self)
        self.quick_commands_left_action.setCheckable(True)
        self.quick_commands_side_group.addAction(self.quick_commands_left_action)
        self.quick_commands_left_action.triggered.connect(lambda: self.set_quick_commands_side("left"))
        self.quick_commands_position_menu.addAction(self.quick_commands_left_action)
        self.quick_commands_right_action = QAction("Rechts", self)
        self.quick_commands_right_action.setCheckable(True)
        self.quick_commands_side_group.addAction(self.quick_commands_right_action)
        self.quick_commands_right_action.triggered.connect(lambda: self.set_quick_commands_side("right"))
        self.quick_commands_position_menu.addAction(self.quick_commands_right_action)
        self.quick_commands_top_action = QAction("Oben", self)
        self.quick_commands_top_action.setCheckable(True)
        self.quick_commands_side_group.addAction(self.quick_commands_top_action)
        self.quick_commands_top_action.triggered.connect(lambda: self.set_quick_commands_side("top"))
        self.quick_commands_position_menu.addAction(self.quick_commands_top_action)
        self.quick_commands_bottom_action = QAction("Unten", self)
        self.quick_commands_bottom_action.setCheckable(True)
        self.quick_commands_side_group.addAction(self.quick_commands_bottom_action)
        self.quick_commands_bottom_action.triggered.connect(lambda: self.set_quick_commands_side("bottom"))
        self.quick_commands_position_menu.addAction(self.quick_commands_bottom_action)

        self.quick_commands_compact_action = QAction("Schmale Buttons", self)
        self.quick_commands_compact_action.setCheckable(True)
        self.quick_commands_compact_action.triggered.connect(self.set_quick_commands_compact)
        self.quick_commands_menu.addAction(self.quick_commands_compact_action)
        self.quick_commands_menu.addSeparator()
        self.quick_commands_settings_action = QAction("Buttons verwalten…", self)
        self.quick_commands_settings_action.triggered.connect(self.show_quick_commands_manager)
        self.quick_commands_menu.addAction(self.quick_commands_settings_action)

        self.command_task_panel_action = QAction("Letzte Befehle anzeigen", self)
        self.command_task_panel_action.setCheckable(True)
        self.command_task_panel_action.triggered.connect(self.set_current_command_task_panel_visible)
        self.view_menu.addAction(self.command_task_panel_action)

        history_search_action = QAction("Befehlsverlauf durchsuchen…", self)
        history_search_action.setShortcut("Ctrl+Shift+H")
        history_search_action.triggered.connect(self.show_command_history_dialog)
        self.view_menu.addAction(history_search_action)

        self.command_task_expand_action = QAction("Letzte Befehle ausklappen", self)
        self.command_task_expand_action.setCheckable(True)
        self.command_task_expand_action.triggered.connect(self.set_current_command_task_panel_expanded)
        self.view_menu.addAction(self.command_task_expand_action)

        self.pure_terminal_view_action = QAction("Reines Terminal", self)
        self.pure_terminal_view_action.setCheckable(True)
        self.pure_terminal_view_action.triggered.connect(self.set_current_pure_terminal_mode)
        self.view_menu.addAction(self.pure_terminal_view_action)
        self.real_terminal_view_action = QAction("Echtes Terminal (VT)", self)
        self.real_terminal_view_action.setCheckable(True)
        self.real_terminal_view_action.triggered.connect(self.set_current_real_terminal_mode)
        self.view_menu.addAction(self.real_terminal_view_action)
        self.command_editor_action = QAction(translate("editor.title", self.ui_language), self)
        self.command_editor_action.triggered.connect(self.open_current_command_editor)
        self.view_menu.addAction(self.command_editor_action)
        from shelldeck_tab_monitor import TabMonitor
        self.tab_monitor = TabMonitor(self, self.view_menu)
        self.view_menu.addSeparator()

        self.view_single_action = QAction("Einzelansicht", self)
        self.view_single_action.setCheckable(True)
        self.view_single_action.triggered.connect(lambda checked=False: self.set_view_layout_mode("single"))
        self.view_menu.addAction(self.view_single_action)

        self.split_view_action = QAction("2er horizontal: links | rechts", self)
        self.split_view_action.setCheckable(True)
        self.split_view_action.triggered.connect(lambda checked=False: self.set_view_layout_mode("horizontal"))
        self.view_menu.addAction(self.split_view_action)

        self.view_vertical_action = QAction("2er vertikal: oben / unten", self)
        self.view_vertical_action.setCheckable(True)
        self.view_vertical_action.triggered.connect(lambda checked=False: self.set_view_layout_mode("vertical"))
        self.view_menu.addAction(self.view_vertical_action)

        self.view_quad_action = QAction("4er Raster", self)
        self.view_quad_action.setCheckable(True)
        self.view_quad_action.triggered.connect(lambda checked=False: self.set_view_layout_mode("quad"))
        self.view_menu.addAction(self.view_quad_action)

        self.view_menu.addSeparator()
        self.move_view_menu = self.view_menu.addMenu("Aktuellen Tab verschieben nach")
        self.rebuild_move_view_menu()

        self.move_to_other_view_action = QAction("Aktuellen Tab in nächste Ansicht verschieben", self)
        self.move_to_other_view_action.triggered.connect(self.move_current_tab_to_other_view)
        self.view_menu.addAction(self.move_to_other_view_action)

        self.view_menu.addSeparator()
        self.detach_current_tab_action = QAction("Aktuellen Tab entkoppeln", self)
        self.detach_current_tab_action.triggered.connect(self.detach_current_tab)
        self.view_menu.addAction(self.detach_current_tab_action)

        self.reattach_current_tab_action = QAction("Aktuellen Tab wieder ins Hauptfenster koppeln", self)
        self.reattach_current_tab_action.triggered.connect(self.reattach_current_tab)
        self.view_menu.addAction(self.reattach_current_tab_action)

        settings_menu = menubar.addMenu("&Einstellungen")
        self.language_menu = settings_menu.addMenu("Sprache (Vorschau)")
        defaults_menu = settings_menu.addMenu("Standardeinstellungen")
        defaults_menu.setToolTipsVisible(True)

        font_action = QAction("Schriftart", self)
        font_action.triggered.connect(self.show_font_dialog)
        defaults_menu.addAction(font_action)

        zoom_action = QAction(translate("zoom.title", self.ui_language), self)
        zoom_action.triggered.connect(self.show_terminal_zoom_dialog)
        defaults_menu.addAction(zoom_action)

        color_action = QAction("Farbschema", self)
        color_action.triggered.connect(self.show_color_dialog)
        defaults_menu.addAction(color_action)

        theme_action = QAction("Design anpassen", self)
        theme_action.triggered.connect(self.show_theme_dialog)
        defaults_menu.addAction(theme_action)

        reset_theme_action = QAction("Design auf Standard zurücksetzen", self)
        reset_theme_action.triggered.connect(self.reset_theme_defaults)
        defaults_menu.addAction(reset_theme_action)

        defaults_menu.addSeparator()

        cmd_action = QAction("Standardbefehl", self)
        cmd_action.triggered.connect(self.show_command_dialog)
        defaults_menu.addAction(cmd_action)

        start_directory_action = QAction("Standardordner für neue Tabs…", self)
        start_directory_action.triggered.connect(self.show_default_start_directory_dialog)
        defaults_menu.addAction(start_directory_action)

        reset_start_directory_action = QAction("Standardordner zurücksetzen", self)
        reset_start_directory_action.triggered.connect(self.clear_default_start_directory)
        defaults_menu.addAction(reset_start_directory_action)

        history_action = QAction("History-Größe", self)
        history_action.triggered.connect(self.show_history_dialog)
        defaults_menu.addAction(history_action)

        scrollback_action = QAction("Scrollback-Größe (klassische Ansicht)…", self)
        scrollback_action.triggered.connect(self.show_scrollback_dialog)
        defaults_menu.addAction(scrollback_action)

        vt_scrollback_action = QAction("Scrollback-Größe (echtes VT-Terminal)…", self)
        vt_scrollback_action.triggered.connect(self.show_vt_scrollback_dialog)
        defaults_menu.addAction(vt_scrollback_action)

        pre_command_action = QAction("Vorbefehl…", self)
        pre_command_action.triggered.connect(self.show_pre_command_settings_dialog)
        defaults_menu.addAction(pre_command_action)

        defaults_menu.addSeparator()

        self.carry_profiles_action = QAction("Profiländerungen beim Beenden übernehmen", self)
        self.carry_profiles_action.setCheckable(True)
        self.carry_profiles_action.triggered.connect(self.set_carry_over_profiles_on_exit)
        defaults_menu.addAction(self.carry_profiles_action)

        self.carry_workspaces_action = QAction("Workspace-Änderungen beim Beenden übernehmen", self)
        self.carry_workspaces_action.setCheckable(True)
        self.carry_workspaces_action.triggered.connect(self.set_carry_over_workspaces_on_exit)
        defaults_menu.addAction(self.carry_workspaces_action)

        defaults_menu.addSeparator()

        personal_defaults_action = QAction("Shell, Terminal und Ansicht für neue Tabs…", self)
        personal_defaults_action.triggered.connect(self.show_personal_defaults_dialog)
        defaults_menu.addAction(personal_defaults_action)

        system_integration_action = QAction("Systemintegration…", self)
        system_integration_action.triggered.connect(self.show_system_integration_dialog)
        defaults_menu.addAction(system_integration_action)

        self.ai_features_action = QAction("KI-Menü / Ollama aktivieren", self)
        self.ai_features_action.setCheckable(True)
        self.ai_features_action.setChecked(False)
        self.ai_features_action.triggered.connect(self.set_ai_features_enabled)
        defaults_menu.addAction(self.ai_features_action)

        settings_menu.addSeparator()
        current_tab_menu = settings_menu.addMenu("Aktuellen Tab einstellen")

        shell_action = QAction("Shell-Backend…", self)
        shell_action.triggered.connect(self.select_shell)
        current_tab_menu.addAction(shell_action)

        terminal_engine_action = QAction("Terminal-Engine…", self)
        terminal_engine_action.triggered.connect(self.select_terminal_engine)
        current_tab_menu.addAction(terminal_engine_action)

        settings_menu.addSeparator()
        backend_packages_action = QAction("Fehlende Backend-Pakete installieren…", self)
        backend_packages_action.triggered.connect(self.install_missing_backend_package)
        settings_menu.addAction(backend_packages_action)

        self.ai_menu = menubar.addMenu("&KI")

        new_ollama_tab_action = QAction("Neuer Ollama-Chat", self)
        new_ollama_tab_action.triggered.connect(self.new_ollama_chat_tab)
        self.ai_menu.addAction(new_ollama_tab_action)

        select_ollama_model_action = QAction("Ollama-Modell wählen", self)
        select_ollama_model_action.triggered.connect(self.select_ollama_model)
        self.ai_menu.addAction(select_ollama_model_action)

        clear_ollama_chat_action = QAction("Ollama-Gespräch löschen", self)
        clear_ollama_chat_action.triggered.connect(self.clear_current_ollama_chat)
        self.ai_menu.addAction(clear_ollama_chat_action)

        clear_ollama_context_action = QAction("Ollama-Kontext löschen", self)
        clear_ollama_context_action.triggered.connect(self.clear_current_ollama_context)
        self.ai_menu.addAction(clear_ollama_context_action)

        system_prompt_action = QAction("Ollama-Systemprompt setzen", self)
        system_prompt_action.triggered.connect(self.set_current_ollama_system_prompt)
        self.ai_menu.addAction(system_prompt_action)

        stop_ollama_action = QAction("Ollama-Antwort stoppen", self)
        stop_ollama_action.triggered.connect(self.stop_current_ollama_response)
        self.ai_menu.addAction(stop_ollama_action)

        save_ollama_markdown_action = QAction("Ollama-Chat als Markdown speichern", self)
        save_ollama_markdown_action.triggered.connect(self.save_current_ollama_chat_markdown)
        self.ai_menu.addAction(save_ollama_markdown_action)

        save_chat_action = QAction("Aktuelle Ausgabe speichern", self)
        save_chat_action.triggered.connect(self.save_current_output)
        self.ai_menu.addAction(save_chat_action)

        help_menu = menubar.addMenu("&Hilfe")
        help_menu.setToolTipsVisible(True)

        help_action = QAction("Hilfe und Handbuch (eigenes Fenster)", self)
        help_action.setShortcut("F1")
        help_action.triggered.connect(self.show_help_dialog)
        help_menu.addAction(help_action)

        vt_diagnostics_help_action = QAction("Terminaldiagnose und Aufzeichnung …", self)
        vt_diagnostics_help_action.triggered.connect(self.show_vt_diagnostics_help_dialog)
        help_menu.addAction(vt_diagnostics_help_action)
        help_menu.addSeparator()

        about_action = QAction("Über", self)
        about_action.triggered.connect(self.show_about_dialog)
        help_menu.addAction(about_action)

        # Explicit binding by stable translation key; user data and shell text
        # are deliberately not traversed or translated.
        self._language_targets = (
            ("menu.file", self.file_menu.setTitle),
            ("menu.paths", self.paths_menu.setTitle),
            ("menu.profiles", self.profiles_menu.setTitle),
            ("menu.workspaces", self.workspaces_menu.setTitle),
            ("menu.view", self.view_menu.setTitle),
            ("editor.title", self.command_editor_action.setText),
            ("menu.settings", settings_menu.setTitle),
            ("menu.ai", self.ai_menu.setTitle),
            ("menu.help", help_menu.setTitle),
            ("menu.language", self.language_menu.setTitle),
            ("file.new", new_tab_action.setText),
            ("file.backend", self.new_backend_tab_menu.setTitle),
            ("file.attach", attach_file_action.setText),
            ("file.close", close_tab_action.setText),
            ("file.duplicate", duplicate_tab_action.setText),
            ("file.rename", rename_tab_action.setText),
            ("file.exit", exit_action.setText),
            ("help.open", help_action.setText),
            ("help.about", about_action.setText),
            ("settings.defaults", defaults_menu.setTitle),
            ("settings.current", current_tab_menu.setTitle),
            ("settings.font", font_action.setText),
            ("zoom.title", zoom_action.setText),
            ("settings.colors", color_action.setText),
            ("settings.theme", theme_action.setText),
            ("settings.reset_theme", reset_theme_action.setText),
            ("settings.command", cmd_action.setText),
            ("settings.start_folder", start_directory_action.setText),
            ("settings.reset_folder", reset_start_directory_action.setText),
            ("settings.history", history_action.setText),
            ("settings.scrollback", scrollback_action.setText),
            ("settings.vt_scrollback", vt_scrollback_action.setText),
            ("settings.pre_command", pre_command_action.setText),
            ("settings.carry_profiles", self.carry_profiles_action.setText),
            ("settings.carry_workspaces", self.carry_workspaces_action.setText),
            ("settings.personal", personal_defaults_action.setText),
            ("settings.integration", system_integration_action.setText),
            ("settings.ai", self.ai_features_action.setText),
            ("settings.shell", shell_action.setText),
            ("settings.engine", terminal_engine_action.setText),
            ("settings.packages", backend_packages_action.setText),
            ("help.diagnostics", vt_diagnostics_help_action.setText),
            ("view.pre_bar", self.pre_command_bar_action.setText),
            ("view.quick", self.quick_commands_menu.setTitle),
            ("view.quick_show", self.quick_commands_action.setText),
            ("view.quick_toggle", self.quick_commands_toggle_action.setText),
            ("view.quick_pin", self.quick_commands_pin_action.setText),
            ("view.position", self.quick_commands_position_menu.setTitle),
            ("view.left", self.quick_commands_left_action.setText),
            ("view.right", self.quick_commands_right_action.setText),
            ("view.top", self.quick_commands_top_action.setText),
            ("view.bottom", self.quick_commands_bottom_action.setText),
            ("view.compact", self.quick_commands_compact_action.setText),
            ("view.manage", self.quick_commands_settings_action.setText),
            ("view.recent", self.command_task_panel_action.setText),
            ("view.history", history_search_action.setText),
            ("view.expand", self.command_task_expand_action.setText),
            ("view.pure", self.pure_terminal_view_action.setText),
            ("view.vt", self.real_terminal_view_action.setText),
            ("view.single", self.view_single_action.setText),
            ("view.horizontal", self.split_view_action.setText),
            ("view.vertical", self.view_vertical_action.setText),
            ("view.quad", self.view_quad_action.setText),
            ("view.move", self.move_view_menu.setTitle),
            ("view.next", self.move_to_other_view_action.setText),
            ("view.detach", self.detach_current_tab_action.setText),
            ("view.reattach", self.reattach_current_tab_action.setText),
            ("ai.new", new_ollama_tab_action.setText),
            ("ai.model", select_ollama_model_action.setText),
            ("ai.clear_chat", clear_ollama_chat_action.setText),
            ("ai.clear_context", clear_ollama_context_action.setText),
            ("ai.system", system_prompt_action.setText),
            ("ai.stop", stop_ollama_action.setText),
            ("ai.markdown", save_ollama_markdown_action.setText),
            ("ai.save_output", save_chat_action.setText),
            ("tip.pre_bar", self.pre_command_bar_action.setToolTip),
            ("tip.recent", self.command_task_panel_action.setToolTip),
            ("tip.expand", self.command_task_expand_action.setToolTip),
            ("tip.pure", self.pure_terminal_view_action.setToolTip),
            ("tip.vt", self.real_terminal_view_action.setToolTip),
            ("tip.single", self.view_single_action.setToolTip),
            ("tip.horizontal", self.split_view_action.setToolTip),
            ("tip.vertical", self.view_vertical_action.setToolTip),
            ("tip.quad", self.view_quad_action.setToolTip),
            ("tip.next", self.move_to_other_view_action.setToolTip),
            ("tip.detach", self.detach_current_tab_action.setToolTip),
            ("tip.reattach", self.reattach_current_tab_action.setToolTip),
            ("tip.scrollback", scrollback_action.setToolTip),
            ("tip.vt_scrollback", vt_scrollback_action.setToolTip),
            ("tip.pre_command", pre_command_action.setToolTip),
            ("tip.personal", personal_defaults_action.setToolTip),
            ("tip.integration", system_integration_action.setToolTip),
            ("tip.diagnostics", vt_diagnostics_help_action.setToolTip),
        )
        self.language_menu.setToolTipsVisible(True)
        self.language_actions = {}
        self.language_group = QActionGroup(self)
        self.language_group.setExclusive(True)
        for code, name in LANGUAGES.items():
            action = QAction(name, self.language_group)
            action.setCheckable(True)
            action.triggered.connect(lambda checked=False, value=code: self.change_ui_language(value))
            self.language_group.addAction(action)
            self.language_menu.addAction(action)
            self.language_actions[code] = action
        self.refresh_language_labels()

        central_widget = QWidget()
        self.central_widget = central_widget
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)

        self.pre_command_bar = QWidget(menubar)
        self.pre_command_bar.setObjectName("preCommandCornerWidget")
        pre_command_layout = QHBoxLayout(self.pre_command_bar)
        pre_command_layout.setContentsMargins(8, 0, 8, 0)
        pre_command_layout.setSpacing(6)

        self.terminal_engine_combo = QComboBox(self.pre_command_bar)
        self.terminal_engine_combo.addItem("Automatisch – empfohlen", "auto")
        self.terminal_engine_combo.addItem("QProcess – kompatibel", "qprocess")
        self.terminal_engine_combo.addItem("PTY/ConPTY – interaktiv", "pty")
        self.terminal_engine_combo.setFixedWidth(230)
        self.terminal_engine_combo.currentIndexChanged.connect(self.set_terminal_engine_from_combo)
        pre_command_layout.addWidget(self.terminal_engine_combo)

        self.qprocess_bash_combo = QComboBox(self.pre_command_bar)
        self.qprocess_bash_combo.addItem("Bash: kompatibel", "classic")
        self.qprocess_bash_combo.addItem("Bash: ohne Jobsteuerung", "batch")
        self.qprocess_bash_combo.setMinimumWidth(230)
        self.qprocess_bash_combo.currentIndexChanged.connect(self.set_qprocess_bash_from_combo)
        pre_command_layout.addWidget(self.qprocess_bash_combo)

        self.pre_command_enabled_checkbox = QCheckBox("Vorbefehl aktiv", self.pre_command_bar)
        self.pre_command_enabled_checkbox.toggled.connect(self.set_pre_command_enabled)
        pre_command_layout.addWidget(self.pre_command_enabled_checkbox)

        self.pre_command_input = QComboBox(self.pre_command_bar)
        self.pre_command_input.setEditable(True)
        keep_technical_ltr(self.pre_command_input.lineEdit())
        self.pre_command_input.setMinimumWidth(320)
        self.pre_command_input.setFixedWidth(320)
        self.pre_command_input.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.pre_command_input.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToMinimumContentsLengthWithIcon)
        if self.pre_command_input.lineEdit() is not None:
            self.pre_command_input.lineEdit().editingFinished.connect(self.remember_current_pre_command)
        self.pre_command_input.editTextChanged.connect(self.set_pre_command_text)
        self.pre_command_input.currentTextChanged.connect(self.set_pre_command_text)
        pre_command_layout.addWidget(self.pre_command_input, 0)
        menubar.setCornerWidget(self.pre_command_bar, Qt.Corner.TopRightCorner)
        self.refresh_toolbar_language()

        self.view_container = QWidget()
        self.view_grid = QGridLayout(self.view_container)
        self.view_grid.setContentsMargins(0, 0, 0, 0)
        self.view_grid.setSpacing(4)
        self.tab_widget = self.create_terminal_tab_widget()
        self.secondary_tab_widget = self.create_terminal_tab_widget()
        self.tertiary_tab_widget = self.create_terminal_tab_widget()
        self.quaternary_tab_widget = self.create_terminal_tab_widget()
        self.active_tab_widget = self.tab_widget
        self.view_layout_mode = "single"
        self.default_terminal_view_mode = "classic"
        self.personal_defaults = {
            "shell_type": self.shell_type,
            "terminal_engine": self.terminal_engine,
            "terminal_view_mode": self.default_terminal_view_mode,
            "view_layout_mode": self.view_layout_mode,
        }
        self.split_view_enabled = False
        layout.addWidget(self.view_container)

        # Eigene Qt-Dock-Spalte; nur Geometrie, niemals Terminaltext neu laden.
        self.quick_commands_dock = QuickCommandsDock(self)
        side = self.quick_commands_data["side"]
        self.addDockWidget(self.quick_dock_area(side), self.quick_commands_dock)
        self.quick_commands_dock.set_compact(self.quick_commands_data["compact"])
        self.quick_commands_dock.set_pinned(self.quick_commands_data["pinned"], emit=False)
        if not self.quick_commands_data["pinned"]:
            self.quick_commands_dock.collapse()
        self.quick_commands_dock.populate(self.quick_commands_data["commands"], self.shell_type)
        self.quick_commands_dock.commandRequested.connect(self.run_quick_command)
        self.quick_commands_dock.commandsReordered.connect(self.reorder_quick_commands)
        self.quick_commands_dock.groupedCommandMoved.connect(self.move_grouped_quick_command)
        self.quick_commands_dock.changed.connect(self.persist_quick_commands)
        if not self.quick_commands_data["visible"]:
            self.quick_commands_dock.hide()

        self.load_settings()
        self.update_qprocess_bash_ui()
        self.update_terminal_engine_ui()
        self.update_pre_command_ui()
        self.apply_view_layout(move_tabs=False)
        self.update_ai_menu_visibility()
        self.rebuild_saved_paths_menu()
        self.rebuild_profiles_menu()
        self.rebuild_workspaces_menu()
        self._localized_menus_ready = True
        self.apply_color_scheme()
        self.restore_tabs_from_settings()
        # Die wiederhergestellten Tabs bestimmen erst jetzt die aktive Engine.
        self.update_terminal_engine_ui()
        self.update_qprocess_bash_ui()
        self.refresh_quick_commands()
        self.shortcut_stop = QShortcut("Ctrl+C", self)
        self.shortcut_stop.activated.connect(self.interrupt_current_command)

        self.shortcut_search = QShortcut("Ctrl+F", self)
        self.shortcut_search.activated.connect(self.search_current_output)

        self.shortcut_find_next = QShortcut("F3", self)
        self.shortcut_find_next.activated.connect(self.find_next_current_output)

        self.shortcut_find_previous = QShortcut("Shift+F3", self)
        self.shortcut_find_previous.activated.connect(self.find_previous_current_output)

        self.shortcut_command_palette = QShortcut("Ctrl+Shift+P", self)
        self.shortcut_command_palette.activated.connect(self.show_command_palette)

        self.shortcut_pure_terminal = QShortcut("Ctrl+Shift+E", self)
        self.shortcut_pure_terminal.activated.connect(self.toggle_current_pure_terminal_mode)

        from shelldeck_shortcut_manager import ShortcutManager
        self.shortcut_manager = ShortcutManager(self, settings_menu, {
            "new": new_tab_action, "close": close_tab_action, "rename": rename_tab_action,
            "history": history_search_action, "editor": self.command_editor_action,
            "help": help_action, "quick_bar": self.quick_commands_toggle_action,
        })
        center_action = QAction(translate("menu.settings", self.ui_language), self)
        center_action.triggered.connect(self.show_settings_center)
        if sys.platform == "darwin" and menubar.isNativeMenuBar():
            # Native macOS menu bars cannot reliably show naked actions.
            for previous_action in settings_menu.actions():
                settings_menu.removeAction(previous_action)
            settings_menu.insertAction(None, center_action)
        else:
            menubar.insertAction(settings_menu.menuAction(), center_action)
            menubar.removeAction(settings_menu.menuAction())
        self._language_targets += (("menu.settings", center_action.setText),)
        # Original actions remain owned by the window; only the redundant menu is hidden.
        self._settings_actions = {
            "font": font_action, "zoom": zoom_action, "color": color_action,
            "theme": theme_action, "reset_theme": reset_theme_action,
            "command": cmd_action, "folder": start_directory_action,
            "reset_folder": reset_start_directory_action, "history": history_action,
            "scrollback": scrollback_action, "vt_scrollback": vt_scrollback_action,
            "pre": pre_command_action, "defaults": personal_defaults_action,
            "shell": shell_action, "engine": terminal_engine_action,
            "integration": system_integration_action, "packages": backend_packages_action,
        }
        self.refresh_quick_command_shortcuts()

    def normalize_color_scheme_name(self, value):
        text = str(value or "Dunkel").strip()
        aliases = {
            "system": "System",
            "dunkel": "Dunkel",
            "dark": "Dunkel",
            "hell": "Hell",
            "light": "Hell",
            "hoher kontrast": "Hoher Kontrast",
            "kontrast": "Hoher Kontrast",
            "high contrast": "Hoher Kontrast",
        }
        return aliases.get(text.lower(), text if text in {"System", "Dunkel", "Hell", "Hoher Kontrast"} else "Dunkel")

    def theme_settings_snapshot(self):
        return {
            "color_scheme_name": self.normalize_color_scheme_name(getattr(self, "color_scheme_name", "Dunkel")),
            "theme_mode": str(getattr(self, "theme_mode", "dark") or "dark").lower().strip(),
        }

    def apply_theme_settings_mapping(self, mapping):
        if not isinstance(mapping, dict):
            return
        if "color_scheme_name" in mapping:
            self.color_scheme_name = self.normalize_color_scheme_name(mapping.get("color_scheme_name"))
        mode = str(mapping.get("theme_mode", "") or "").lower().strip()
        if mode in {"light", "dark", "system"}:
            self.theme_mode = mode
        else:
            scheme = self.normalize_color_scheme_name(getattr(self, "color_scheme_name", "Dunkel"))
            if scheme == "System":
                self.theme_mode = "system"
            elif scheme == "Hell":
                self.theme_mode = "light"
            else:
                self.theme_mode = "dark"

    def load_theme_persistent_settings(self):
        store_file = getattr(self, "theme_store_file", None)
        if store_file is None or not Path(store_file).exists():
            return {}
        try:
            data = json.loads(Path(store_file).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}
        return data if isinstance(data, dict) else {}

    def save_theme_persistent_settings(self, settings=None):
        store_file = getattr(self, "theme_store_file", None)
        if store_file is None:
            return False
        payload = settings if isinstance(settings, dict) else self.theme_settings_snapshot()
        try:
            Path(store_file).parent.mkdir(parents=True, exist_ok=True)
            tmp_file = Path(store_file).with_suffix(Path(store_file).suffix + ".tmp")
            tmp_file.write_text(json.dumps(payload, ensure_ascii=False, indent=4), encoding="utf-8")
            tmp_file.replace(Path(store_file))
            return True
        except OSError:
            return False

    def system_theme_key(self):
        """Return light/dark from the OS setting when possible."""
        try:
            color_scheme = QApplication.styleHints().colorScheme()
            if color_scheme == Qt.ColorScheme.Dark:
                return "dark"
            if color_scheme == Qt.ColorScheme.Light:
                return "light"
        except Exception:
            pass

        if sys.platform == "win32":
            try:
                import winreg
                with winreg.OpenKey(
                    winreg.HKEY_CURRENT_USER,
                    r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize",
                ) as key:
                    value, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
                    return "light" if int(value) else "dark"
            except Exception:
                pass
        else:
            for command in (
                ["gsettings", "get", "org.gnome.desktop.interface", "color-scheme"],
                ["gsettings", "get", "org.gnome.desktop.interface", "gtk-theme"],
            ):
                try:
                    result = subprocess.run(
                        command,
                        capture_output=True,
                        text=True,
                        timeout=1,
                        encoding="utf-8",
                        errors="replace",
                    )
                    value = str(result.stdout or "").strip().lower()
                    if "dark" in value:
                        return "dark"
                    if "light" in value:
                        return "light"
                except Exception:
                    pass

        try:
            palette_color = QApplication.palette().color(QPalette.ColorRole.Window)
            brightness = (
                palette_color.red() * 0.299
                + palette_color.green() * 0.587
                + palette_color.blue() * 0.114
            )
            return "dark" if brightness < 128 else "light"
        except Exception:
            return "dark"

    def normalize_terminal_engine(self, engine):
        value = str(engine or "auto").lower().strip()
        return value if value in {"auto", "qprocess", "pty"} else "auto"

    def normalize_terminal_view_mode(self, mode):
        value = str(mode or "classic").lower().strip()
        return value if value in {"classic", "pure", "real"} else "classic"

    def terminal_view_mode_for_tab(self, tab):
        if bool(getattr(tab, "real_terminal_active", False)):
            return "real"
        if bool(getattr(tab, "pure_terminal_mode", False)):
            return "pure"
        return "classic"

    def normalize_personal_defaults(self, values=None):
        values = values if isinstance(values, dict) else {}
        defaults = getattr(self, "personal_defaults", {})
        shell_type = self.normalize_shell_type(
            values.get("shell_type", defaults.get("shell_type", self.shell_type))
        )
        if not self.system_shell(shell_type):
            shell_type = self.default_shell_type()
        layout_mode = str(
            values.get("view_layout_mode", defaults.get("view_layout_mode", "single")) or "single"
        )
        if layout_mode not in {"single", "horizontal", "vertical", "quad"}:
            layout_mode = "single"
        return {
            "shell_type": shell_type,
            "terminal_engine": self.normalize_terminal_engine(
                values.get("terminal_engine", defaults.get("terminal_engine", self.terminal_engine))
            ),
            "terminal_view_mode": self.normalize_terminal_view_mode(
                values.get("terminal_view_mode", defaults.get("terminal_view_mode", "classic"))
            ),
            "view_layout_mode": layout_mode,
        }

    def show_personal_defaults_dialog(self, *, page=None):
        """Edit the persistent defaults used when opening new terminal tabs."""
        dialog = page if page is not None else QDialog(self)
        dialog.setWindowTitle(translate("settings_dialog.defaults_title", getattr(self, "ui_language", "de")))
        dialog.setMinimumWidth(500)
        layout = QVBoxLayout(dialog)

        intro = QLabel(
            translate("settings_dialog.defaults_intro", getattr(self, "ui_language", "de"))
        )
        intro.setWordWrap(True)
        layout.addWidget(intro)

        terminal_group = QGroupBox(translate("settings_dialog.defaults_group", getattr(self, "ui_language", "de")))
        terminal_form = QFormLayout(terminal_group)

        shell_combo = QComboBox(terminal_group)
        for backend in self.available_shell_backends():
            shell_id = str(backend.get("id", "") or "")
            if not shell_id:
                continue
            shell_combo.addItem(str(backend.get("label", "") or self.shell_backend_label(shell_id)), shell_id)
        current_shell = self.normalize_personal_defaults().get("shell_type", self.shell_type)
        if shell_combo.findData(current_shell) < 0:
            shell_combo.addItem(self.shell_backend_label(current_shell), current_shell)
        shell_combo.setCurrentIndex(max(0, shell_combo.findData(current_shell)))
        terminal_form.addRow(translate("settings_dialog.shell", getattr(self, "ui_language", "de")), shell_combo)

        engine_combo = QComboBox(terminal_group)
        for label, engine in (
            (translate("toolbar.engine_auto", getattr(self, "ui_language", "de")), "auto"),
            (translate("toolbar.engine_qprocess", getattr(self, "ui_language", "de")), "qprocess"),
            (translate("toolbar.engine_pty", getattr(self, "ui_language", "de")), "pty"),
        ):
            engine_combo.addItem(label, engine)
        current_engine = self.normalize_personal_defaults().get("terminal_engine", "auto")
        engine_combo.setCurrentIndex(max(0, engine_combo.findData(current_engine)))
        terminal_form.addRow(translate("settings_dialog.engine", getattr(self, "ui_language", "de")), engine_combo)

        view_combo = QComboBox(terminal_group)
        for label, mode in (
            (translate("profile_dialog.classic", getattr(self, "ui_language", "de")), "classic"),
            (translate("view.pure", getattr(self, "ui_language", "de")), "pure"),
            (translate("view.vt", getattr(self, "ui_language", "de")), "real"),
        ):
            view_combo.addItem(label, mode)
        current_view_mode = self.normalize_terminal_view_mode(
            self.normalize_personal_defaults().get("terminal_view_mode", "classic")
        )
        view_combo.setCurrentIndex(max(0, view_combo.findData(current_view_mode)))
        terminal_form.addRow(translate("settings_dialog.mode", getattr(self, "ui_language", "de")), view_combo)
        layout.addWidget(terminal_group)

        layout_group = QGroupBox(translate("settings_dialog.layout_title", getattr(self, "ui_language", "de")))
        layout_form = QFormLayout(layout_group)
        layout_combo = QComboBox(layout_group)
        for label, mode in (
            (translate("view.single", getattr(self, "ui_language", "de")), "single"),
            (translate("view.horizontal", getattr(self, "ui_language", "de")), "horizontal"),
            (translate("view.vertical", getattr(self, "ui_language", "de")), "vertical"),
            (translate("view.quad", getattr(self, "ui_language", "de")), "quad"),
        ):
            layout_combo.addItem(label, mode)
        current_layout = self.normalize_personal_defaults().get("view_layout_mode", "single")
        layout_combo.setCurrentIndex(max(0, layout_combo.findData(current_layout)))
        layout_form.addRow(translate("settings_dialog.panes", getattr(self, "ui_language", "de")), layout_combo)
        layout.addWidget(layout_group)

        hint = QLabel(
            translate("settings_dialog.vt_hint", getattr(self, "ui_language", "de"))
        )
        hint.setWordWrap(True)
        layout.addWidget(hint)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            parent=dialog,
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText(translate("dialog.ok", getattr(self, "ui_language", "de")))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(translate("qc.cancel", getattr(self, "ui_language", "de")))
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        def sync_engine_with_view_mode(*_):
            needs_pty = view_combo.currentData() == "real"
            if needs_pty:
                pty_index = engine_combo.findData("pty")
                if pty_index >= 0:
                    engine_combo.setCurrentIndex(pty_index)
            engine_combo.setEnabled(not needs_pty)

        view_combo.currentIndexChanged.connect(sync_engine_with_view_mode)
        sync_engine_with_view_mode()

        def apply_values():
            selected_shell = str(shell_combo.currentData() or current_shell)
            default_engine = self.normalize_terminal_engine(engine_combo.currentData())
            default_view_mode = self.normalize_terminal_view_mode(view_combo.currentData())
            self.personal_defaults = self.normalize_personal_defaults({
                "shell_type": selected_shell,
                "terminal_engine": default_engine,
                "terminal_view_mode": default_view_mode,
                "view_layout_mode": layout_combo.currentData(),
            })
            self.default_terminal_view_mode = self.personal_defaults["terminal_view_mode"]

            selected_layout = str(layout_combo.currentData() or "single")
            if selected_layout not in {"single", "horizontal", "vertical", "quad"}:
                selected_layout = "single"
            self.personal_defaults["view_layout_mode"] = selected_layout
            self.view_layout_mode = selected_layout
            self.apply_view_layout(move_tabs=True)
            saved = self.save_settings()
            self.show_status(translate("settings_dialog.defaults_saved", getattr(self, "ui_language", "de")))
            return saved

        if page is not None:
            buttons.hide()
            page.register(apply_values, lambda: (shell_combo.currentData(), engine_combo.currentData(), view_combo.currentData(), layout_combo.currentData()))
        elif dialog.exec() == QDialog.DialogCode.Accepted:
            apply_values()

    def show_default_start_directory_dialog(self):
        """Choose the persistent start directory used by new tabs."""
        initial_directory = self.default_start_directory or str(Path.home())
        selected_directory = QFileDialog.getExistingDirectory(
            self,
            translate("settings_dialog.folder_title", getattr(self, "ui_language", "de")),
            initial_directory,
            QFileDialog.Option.ShowDirsOnly,
        )
        if selected_directory:
            self.set_default_start_directory(selected_directory)

    def show_pre_command_settings_dialog(self, *, page=None):
        """Edit the persistent pre-command defaults in one place."""
        dialog = page if page is not None else QDialog(self)
        dialog.setWindowTitle(translate("settings_dialog.pre_title", getattr(self, "ui_language", "de")))
        dialog.setMinimumWidth(480)
        layout = QVBoxLayout(dialog)
        form = QFormLayout()

        command_edit = QLineEdit(self.current_pre_command_widget_text(), dialog)
        keep_technical_ltr(command_edit)
        command_edit.setPlaceholderText(translate("toolbar.pre_placeholder", getattr(self, "ui_language", "de")))
        form.addRow(translate("settings_dialog.pre_commands", getattr(self, "ui_language", "de")), command_edit)

        enabled_check = QCheckBox(translate("settings_dialog.pre_execute", getattr(self, "ui_language", "de")), dialog)
        enabled_check.setChecked(bool(self.pre_command_enabled))
        form.addRow(translate("settings_dialog.pre_activation", getattr(self, "ui_language", "de")), enabled_check)

        visible_check = QCheckBox(translate("view.pre_bar", getattr(self, "ui_language", "de")), dialog)
        visible_check.setChecked(bool(self.pre_command_visible))
        form.addRow(translate("settings_dialog.pre_controls", getattr(self, "ui_language", "de")), visible_check)
        layout.addLayout(form)

        hint = QLabel(
            translate("settings_dialog.pre_hint", getattr(self, "ui_language", "de"))
        )
        hint.setWordWrap(True)
        layout.addWidget(hint)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            parent=dialog,
        )
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText(translate("dialog.ok", getattr(self, "ui_language", "de")))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(translate("qc.cancel", getattr(self, "ui_language", "de")))
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        def apply_values():
            command = self.normalize_pre_command_text(command_edit.text())
            self.pre_command_input.setEditText(command)
            self.pre_command_text = command
            if command:
                self.pre_command_history = self.normalize_pre_command_history([
                    command, *self.pre_command_history
                ])
            self.pre_command_enabled = enabled_check.isChecked()
            self.pre_command_visible = visible_check.isChecked()
            self.update_pre_command_ui()
            saved = self.save_settings()
            self.show_status(translate("settings_dialog.pre_saved", getattr(self, "ui_language", "de")))
            return saved

        if page is not None:
            buttons.hide()
            page.register(apply_values, lambda: (command_edit.text(), enabled_check.isChecked(), visible_check.isChecked()))
        elif dialog.exec() == QDialog.DialogCode.Accepted:
            apply_values()

    def terminal_engine_settings_snapshot(self):
        return {"terminal_engine": self.normalize_terminal_engine(getattr(self, "terminal_engine", "auto"))}

    def load_terminal_engine_persistent_settings(self):
        store_file = getattr(self, "terminal_engine_store_file", None)
        if store_file is None or not Path(store_file).exists():
            return {}
        try:
            data = json.loads(Path(store_file).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}
        return data if isinstance(data, dict) else {}

    def save_terminal_engine_persistent_settings(self, settings=None):
        store_file = getattr(self, "terminal_engine_store_file", None)
        if store_file is None:
            return False
        payload = settings if isinstance(settings, dict) else self.terminal_engine_settings_snapshot()
        try:
            Path(store_file).parent.mkdir(parents=True, exist_ok=True)
            tmp_file = Path(store_file).with_suffix(Path(store_file).suffix + ".tmp")
            tmp_file.write_text(json.dumps(payload, ensure_ascii=False, indent=4), encoding="utf-8")
            tmp_file.replace(Path(store_file))
            return True
        except OSError:
            return False

    def apply_terminal_engine_settings_mapping(self, mapping):
        if not isinstance(mapping, dict):
            return
        self.terminal_engine = self.normalize_terminal_engine(
            mapping.get("terminal_engine", getattr(self, "terminal_engine", "auto"))
        )
        if "terminal_engine" in mapping:
            # Eine gespeicherte Engine stammt immer aus einer frueheren
            # bewussten Auswahl und darf nicht wieder ueberschrieben werden.
            self.terminal_engine_is_user_choice = True

    def terminal_engine_combo_value(self):
        combo = getattr(self, "terminal_engine_combo", None)
        if combo is None:
            return self.normalize_terminal_engine(getattr(self, "terminal_engine", "auto"))
        try:
            data = combo.currentData()
            if data:
                return self.normalize_terminal_engine(data)
            return self.normalize_terminal_engine(combo.currentText())
        except RuntimeError:
            return self.normalize_terminal_engine(getattr(self, "terminal_engine", "auto"))

    def set_terminal_engine(self, engine, *, show_message=True, save=True, apply_to_current_tab=True, user_choice=False):
        new_engine = self.normalize_terminal_engine(engine)
        previous_engine = self.terminal_engine
        previous_choice = self.terminal_engine_is_user_choice
        self.terminal_engine_is_user_choice = bool(user_choice and new_engine != "auto")
        if new_engine == "pty":
            message = PtyTerminalProcess.availability_message(getattr(self, "ui_language", "de"))
            if message and show_message:
                self.show_status(translate("status.pty_unavailable", getattr(self, "ui_language", "de")).format(detail=message))
        current_tab = self.current_terminal() if apply_to_current_tab else None
        old_display_engine = self.current_terminal_engine()
        self.terminal_engine = new_engine
        if isinstance(current_tab, TerminalTab):
            if not current_tab.set_terminal_engine(new_engine, restart=True):
                # The tab rejected a destructive engine switch while a command
                # was still running. Neither the global preference nor the
                # visible combo box should falsely claim the change happened.
                self.terminal_engine = previous_engine
                self.terminal_engine_is_user_choice = previous_choice
                self.update_terminal_engine_ui()
                return False
        self.update_terminal_engine_ui()
        self.update_qprocess_bash_ui()
        if save:
            self.save_terminal_engine_persistent_settings()
            self.save_settings()
        if show_message:
            changed = new_engine != old_display_engine
            suffix = translate("status.engine_restarted", getattr(self, "ui_language", "de")) if isinstance(current_tab, TerminalTab) else translate("status.engine_future", getattr(self, "ui_language", "de"))
            if changed or save:
                self.show_status(translate("status.engine_changed", getattr(self, "ui_language", "de")).format(engine=self.terminal_engine_label(new_engine), detail=suffix))

    def update_qprocess_bash_ui(self):
        combo = getattr(self, "qprocess_bash_combo", None)
        if combo is None:
            return
        combo.blockSignals(True)
        index = combo.findData(self.qprocess_bash_mode)
        combo.setCurrentIndex(max(0, index))
        combo.blockSignals(False)
        # Die GUI-Auswahl kann vor dem Wiederherstellen des Tabs erscheinen.
        # Nur die explizit ausgewaehlte Engine bestimmt ihre Bedienbarkeit.
        # Die sichere Tab-Neustart-Pruefung bleibt im Umschalthandler.
        applicable = (sys.platform != "win32"
                      and self.terminal_engine_combo_value() == "qprocess")
        combo.setEnabled(applicable)

    def set_qprocess_bash_from_combo(self, index=0):
        combo = self.qprocess_bash_combo
        requested = str(combo.currentData() or "classic")
        previous = self.qprocess_bash_mode
        if requested == previous:
            return
        tab = self.current_terminal()
        if (sys.platform == "win32" or not isinstance(tab, TerminalTab)
                or str(getattr(tab, "shell_type", "")).lower() != "bash"
                or self.terminal_engine_combo_value() != "qprocess"):
            self.update_qprocess_bash_ui()
            return
        self.qprocess_bash_mode = requested
        # Reuse the engine's guarded stop/restart path, even for the same engine.
        if not tab.set_terminal_engine("qprocess",
                                       restart=True, force_restart=True):
            self.qprocess_bash_mode = previous
            self.update_qprocess_bash_ui()
            return
        self.save_settings()
        self.show_status(translate("status.bash_changed", getattr(self, "ui_language", "de")))
        self.update_qprocess_bash_ui()

    def set_terminal_engine_from_combo(self, index=0):
        selected = self.terminal_engine_combo_value()
        self.set_terminal_engine(
            selected, show_message=True, save=True, user_choice=(selected != "auto")
        )

    def update_terminal_engine_ui(self):
        combo = getattr(self, "terminal_engine_combo", None)
        if combo is None:
            return
        current_tab = self.current_terminal()
        engine = self.normalize_terminal_engine(
            getattr(current_tab, "terminal_engine", self.terminal_engine)
        )
        combo.blockSignals(True)
        for index in range(combo.count()):
            if self.normalize_terminal_engine(combo.itemData(index)) == engine:
                combo.setCurrentIndex(index)
                break
        combo.blockSignals(False)
        self.refresh_terminal_engine_tooltip()

    # --- Schnellbefehle (unabhängig vom Vorbefehl, pro Button optional) ---
    def persist_quick_commands(self):
        dock = getattr(self, "quick_commands_dock", None)
        if dock is not None:
            self.quick_commands_data["visible"] = bool(dock.isVisible())
            self.quick_commands_data["pinned"] = bool(dock._pinned)
            self.quick_commands_data["compact"] = bool(dock._compact)
        try:
            save_quick_commands(self.quick_commands_store_file, self.quick_commands_data)
        except OSError as exc:
            self.show_status(translate("qc.save_error", self.ui_language).format(error=exc))

    def refresh_quick_commands(self):
        dock = getattr(self, "quick_commands_dock", None)
        if dock is None:
            return
        tab = self.current_terminal()
        shell = tab.shell_type if isinstance(tab, TerminalTab) else self.shell_type
        dock.populate(self.quick_commands_data["commands"], shell)

    def quick_project_directory(self, tab=None):
        tab = self.current_terminal() if tab is None else tab
        if not isinstance(tab, TerminalTab):
            return ""
        live = tab.live_shell_working_directory()
        if live:
            return project_root(live)
        # Linux has an authoritative local shell probe. Do not silently use a
        # stale start directory when the probe fails. Other platforms use the
        # existing tracked tab context; this is not a shell sandbox.
        if sys.platform.startswith("linux"):
            return ""
        return project_root(str(getattr(tab, "current_working_directory", "") or ""))

    def quick_group_permitted(self, item, tab):
        roots = self.quick_commands_data.get("group_projects", {})
        if not roots.get(item.get("group")) or group_allowed(item, roots, self.quick_project_directory(tab)):
            return True
        localized_warning(self, translate("qg.group", self.ui_language),
                          translate("qg.wrong_project", self.ui_language), self.ui_language)
        return False

    def manage_quick_group(self, group):
        if not group or group not in managed_group_names(self.quick_commands_data):
            return
        language = self.ui_language
        dialog = QDialog(self)
        apply_ui_direction(dialog, language)
        dialog.setWindowTitle(translate("qg.manage", language))
        form = QFormLayout(dialog)
        name = QLineEdit(group, dialog)
        name.setMaxLength(60)
        form.addRow(translate("qg.group", language), name)
        root = QLineEdit(self.quick_commands_data.get("group_projects", {}).get(group, ""), dialog)
        root.setReadOnly(True)
        keep_technical_ltr(root)
        form.addRow(translate("qg.project", language), root)
        choose = QPushButton(translate("qg.bind", language), dialog)
        clear = QPushButton(translate("qg.unbind", language), dialog)
        def browse():
            folder = QFileDialog.getExistingDirectory(dialog, translate("qg.bind", language),
                                                       root.text() or self.quick_project_directory())
            if folder:
                root.setText(project_root(folder))
        choose.clicked.connect(browse)
        clear.clicked.connect(root.clear)
        form.addRow(choose, clear)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel, dialog)
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText(translate("dialog.ok", language))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(translate("qc.cancel", language))
        dissolve = buttons.addButton(translate("qg.dissolve", language), QDialogButtonBox.ButtonRole.ActionRole)
        dissolve.clicked.connect(lambda: dialog.done(2))
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        form.addRow(buttons)
        try:
            result = dialog.exec()
            if result not in (QDialog.DialogCode.Accepted, 2):
                return
            if result == 2:
                if not quick_question(self, translate("qg.dissolve", language),
                                      translate("qg.dissolve_question", language), language):
                    return
                target = ""
            else:
                target = name.text().strip()
                if not target:
                    localized_warning(self, translate("qg.manage", language), translate("qg.invalid_name", language), language)
                    return
            try:
                candidate = change_group(self.quick_commands_data, group, target) if target != group else dict(self.quick_commands_data)
            except ValueError:
                localized_warning(self, translate("qg.manage", language), translate("qg.invalid_name", language), language)
                return
            roots = dict(candidate.get("group_projects", {}))
            if target:
                if root.text():
                    roots[target] = root.text()
                else:
                    roots.pop(target, None)
            candidate["group_projects"] = roots
            try:
                save_quick_commands(self.quick_commands_store_file, candidate)
            except OSError:
                localized_warning(self, translate("qg.manage", language), translate("qg.file_error", language), language)
                return
            self.quick_commands_data = candidate
            if self.quick_commands_dock.group_filter == group:
                self.quick_commands_dock.group_filter = target if target else None
            self._quick_commands_updated()
        finally:
            dialog.deleteLater()

    def save_editor_as_quick_command(self, panel):
        language = self.ui_language
        if len(self.quick_commands_data["commands"]) >= MAX_COMMANDS:
            localized_warning(self, translate("qc.noun", language), translate("qg.limit", language), language)
            return
        try:
            item = command_from_draft(panel.text(), translate("qc.numbered", language).format(number=len(self.quick_commands_data["commands"]) + 1),
                                      self.quick_commands_dock.group_filter or "", panel.prefix.isChecked())
        except ValueError:
            localized_warning(self, translate("qc.noun", language), translate("editor.invalid", language), language)
            return
        dialog = QuickCommandDialog(item, panel.tab.shell_type, self,
                                    shortcut_validator=lambda key: self.validate_quick_command_shortcut(key, item["id"]))
        try:
            if dialog.exec() != QDialog.DialogCode.Accepted:
                return
            candidate = dialog.result_command(item)
            try:
                if not normalize_draft(candidate["command"]).strip():
                    raise ValueError("Empty command")
            except ValueError:
                localized_warning(self, translate("qc.noun", language), translate("editor.invalid", language), language)
                return
            settings = {**self.quick_commands_data, "commands": self.quick_commands_data["commands"] + [candidate]}
            try:
                save_quick_commands(self.quick_commands_store_file, settings)
            except OSError:
                localized_warning(self, translate("qc.noun", language), translate("qg.file_error", language), language)
                return
            self.quick_commands_data = settings
            self._quick_commands_updated()
        finally:
            dialog.deleteLater()

    def refresh_quick_command_shortcuts(self):
        for old in self.quick_command_shortcuts:
            old.setEnabled(False)
            old.deleteLater()
        self.quick_command_shortcuts = []
        used = set()
        for item in self.quick_commands_data["commands"]:
            key = str(item.get("shortcut", "") or "").strip()
            identity = shortcut_identity(key)
            if not identity or identity in used or self.validate_quick_command_shortcut(key, item["id"]):
                continue
            sequence = QKeySequence(key)
            if sequence.isEmpty() or sequence.count() != 1:
                continue
            used.add(identity)
            shortcut = QShortcut(sequence, self)
            shortcut.setContext(Qt.ShortcutContext.WindowShortcut)
            shortcut.activated.connect(lambda cid=item["id"]: self.run_quick_command(cid))
            self.quick_command_shortcuts.append(shortcut)

    def validate_quick_command_shortcut(self, key, editing_id=""):
        """Verhindert Doppelbelegung; OS-Reservierungen nur soweit erkennbar.

        Desktop-Shortcuts anderer Anwendungen können nicht vollständig per Qt
        abgefragt werden. Bekannte Systemkürzel und GNOME-Settings werden geprüft.
        """
        identity = shortcut_identity(key)
        if not identity:
            return translate("qc.invalid", self.ui_language)
        if identity in {"CTRL+C", "CTRL+V", "CTRL+X", "CTRL+A", "CTRL+Z",
                        "CTRL+L", "CTRL+R", "CTRL+D", "CTRL+SHIFT+C", "CTRL+SHIFT+V"}:
            return translate("qc.terminal_reserved", self.ui_language)
        for entry in self.quick_commands_data["commands"]:
            if entry["id"] != editing_id and shortcut_identity(entry.get("shortcut", "")) == identity:
                return translate("qc.duplicate_short", self.ui_language).format(
                    name=entry.get("name") or translate("hist.command", self.ui_language))
        # Alle bekannten Fensteraktionen, auch die anderer Untermenüs.
        managed = getattr(getattr(self, "shortcut_manager", None), "actions", {}).values()
        for action in self.findChildren(QAction):
            if not action.isEnabled() and action not in managed:
                continue
            sequences = list(action.shortcuts())
            if action.shortcut() and not action.shortcut().isEmpty():
                sequences.append(action.shortcut())
            if any(shortcut_identity(seq.toString(QKeySequence.SequenceFormat.PortableText)) == identity
                   for seq in sequences):
                return translate("qc.action_reserved", self.ui_language).format(action=action.text().replace("&", ""))
        # Auch separat registrierte QShortcuts berücksichtigen.
        for shortcut in self.findChildren(QShortcut):
            if shortcut in self.quick_command_shortcuts or not shortcut.isEnabled():
                continue
            if shortcut_identity(shortcut.key().toString(QKeySequence.SequenceFormat.PortableText)) == identity:
                return translate("qc.other_reserved", self.ui_language)
        return system_shortcut_conflict(key, language=self.ui_language)

    def set_quick_commands_visible(self, visible):
        dock = self.quick_commands_dock
        dock.setVisible(bool(visible))
        if visible:
            dock.expand()
        self.persist_quick_commands()

    def toggle_quick_commands(self):
        dock = self.quick_commands_dock
        if not dock.isVisible():
            self.set_quick_commands_visible(True)
        elif not dock._expanded:
            dock.expand()
        else:
            # Bei angehefteter Leiste: explizit ausblenden; ansonsten einklappen.
            if dock._pinned:
                self.set_quick_commands_visible(False)
            else:
                dock.collapse()

    def pin_quick_commands(self, pinned):
        self.quick_commands_dock.set_pinned(bool(pinned))
        self.persist_quick_commands()

    @staticmethod
    def quick_dock_area(side):
        return {"left": Qt.DockWidgetArea.LeftDockWidgetArea,
                "right": Qt.DockWidgetArea.RightDockWidgetArea,
                "top": Qt.DockWidgetArea.TopDockWidgetArea,
                "bottom": Qt.DockWidgetArea.BottomDockWidgetArea}.get(side, Qt.DockWidgetArea.LeftDockWidgetArea)

    def set_quick_commands_side(self, side):
        from shelldeck_quick_appearance import dock_side
        side = dock_side(side)
        dock = self.quick_commands_dock
        visible = self.quick_commands_data["visible"]
        self.quick_commands_data["side"] = side
        self.removeDockWidget(dock)
        dock.configure_side(side)
        self.addDockWidget(self.quick_dock_area(side), dock)
        dock.setVisible(visible)
        self.persist_quick_commands()

    def set_quick_commands_compact(self, compact):
        self.quick_commands_dock.set_compact(bool(compact))
        self.persist_quick_commands()

    def show_quick_commands_manager(self):
        self.show_settings_center(category="quick")

    def show_settings_center(self, *, category=None):
        from shelldeck_settings_center import SettingsCenter
        self.update_view_menu_state()
        selected = getattr(self, "_settings_category", 0) if category is None else category
        dialog = SettingsCenter(self, selected=selected)
        try:
            dialog.exec()
            self._settings_category = dialog.selected_key() or selected
        finally:
            dialog.deleteLater()

    def add_quick_command(self, *, group=None):
        if len(self.quick_commands_data["commands"]) >= MAX_COMMANDS:
            localized_warning(self, translate("qc.noun", self.ui_language),
                              translate("qg.limit", self.ui_language), self.ui_language)
            return
        tab = self.current_terminal()
        shell = tab.shell_type if isinstance(tab, TerminalTab) else self.shell_type
        item = normalized_command({"name": translate("qc.numbered", self.ui_language).format(number=len(self.quick_commands_data["commands"]) + 1),
                                   "command": "", "confirm": False, "use_precommand": False,
                                   "group": (self.quick_commands_dock.group_filter or "") if group is None else group})
        dialog = QuickCommandDialog(item, shell, self,
                                    shortcut_validator=lambda key: self.validate_quick_command_shortcut(key, item["id"]))
        if dialog.exec() == QDialog.DialogCode.Accepted:
            candidate = dialog.result_command(item)
            if not candidate["command"].strip():
                localized_warning(self, translate("qc.noun", self.ui_language),
                                    translate("qc.empty", self.ui_language), self.ui_language)
                return
            self.quick_commands_data["commands"].append(candidate)
            self._quick_commands_updated()

    def edit_quick_command(self, command_id):
        item = next((entry for entry in self.quick_commands_data["commands"]
                     if entry["id"] == command_id), None)
        if item is None:
            return
        tab = self.current_terminal()
        shell = tab.shell_type if isinstance(tab, TerminalTab) else self.shell_type
        dialog = QuickCommandDialog(item, shell, self,
                                    shortcut_validator=lambda key: self.validate_quick_command_shortcut(key, item["id"]))
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        candidate = dialog.result_command(item)
        if not resolved_command(candidate, shell):
            localized_warning(self, translate("qc.noun", self.ui_language),
                                    translate("qc.empty", self.ui_language), self.ui_language)
            return
        self.quick_commands_data["commands"][self.quick_commands_data["commands"].index(item)] = candidate
        self._quick_commands_updated()

    def duplicate_quick_command(self, command_id):
        from uuid import uuid4
        # Same limit as the persistent store; never silently truncate a copy.
        if len(self.quick_commands_data["commands"]) >= 250:
            localized_warning(self, translate("qc.noun", self.ui_language),
                              translate("qg.limit", self.ui_language), self.ui_language)
            return
        item = next((entry for entry in self.quick_commands_data["commands"]
                     if entry["id"] == command_id), None)
        if item is None:
            return
        copy = dict(item)
        copy["id"] = uuid4().hex
        # Eine Kopie darf den ursprünglichen Shortcut nicht unbemerkt doppelt belegen.
        copy["shortcut"] = ""
        copy["name"] = translate("qc.copy_name", self.ui_language).format(
            name=copy.get("name") or translate("hist.command", self.ui_language))
        self.quick_commands_data["commands"].insert(
            self.quick_commands_data["commands"].index(item) + 1, copy)
        self._quick_commands_updated()

    def remove_quick_command(self, command_id):
        commands = self.quick_commands_data["commands"]
        item = next((entry for entry in commands if entry["id"] == command_id), None)
        if item is None and commands:
            item = commands[-1]  # Minus ohne Auswahl entfernt den letzten Button.
        if item is None:
            return
        if quick_question(self, translate("qc.remove_title", self.ui_language),
                          translate("qc.remove_question", self.ui_language).format(
                              name=item.get("name") or translate("hist.command", self.ui_language)),
                          self.ui_language):
            commands.remove(item)
            self._quick_commands_updated()

    def reorder_quick_commands(self, ids):
        commands = self.quick_commands_data["commands"]
        dock = self.quick_commands_dock
        visible = dock.visible_commands(commands)
        if len(ids) == len(visible) and set(ids) == {item["id"] for item in visible}:
            self.quick_commands_data["commands"] = reorder_visible(commands, ids)
            self._quick_commands_updated()

    def move_grouped_quick_command(self, source, group, target, after):
        dock = self.quick_commands_dock
        commands = dock.grouped_move_candidate(source, group, target, after)
        if commands is None or commands == self.quick_commands_data["commands"]:
            return
        candidate = {**self.quick_commands_data, "commands": commands}
        candidate.update(group_preferences(candidate, commands))
        try:
            save_quick_commands(self.quick_commands_store_file, candidate)
        except OSError:
            localized_warning(self, translate("qg.group", self.ui_language),
                              translate("qg.file_error", self.ui_language), self.ui_language)
            return
        self.quick_commands_data = candidate
        self._quick_commands_updated()

    def import_quick_group(self):
        language = self.ui_language
        path, _ = QFileDialog.getOpenFileName(self, translate("qg.import", language), "", "JSON (*.json)")
        if not path:
            return
        try:
            commands = self.quick_commands_data["commands"]
            incoming = import_group(path, commands)
            if not quick_question(self, translate("qg.import", language),
                                  translate("qg.import_question", language), language):
                return
            candidate = {**self.quick_commands_data, "commands": commands + incoming}
            # Commit the whole import only after a successful disk write.
            save_quick_commands(self.quick_commands_store_file, candidate)
        except (OSError, ValueError, UnicodeError):
            localized_warning(self, translate("qg.import", language), translate("qg.file_error", language), language)
            return
        self.quick_commands_data = candidate
        self.quick_commands_dock.group_filter = incoming[0].get("group", "")
        self.quick_commands_dock.search_filter = ""
        self.refresh_quick_commands()
        self.refresh_quick_command_shortcuts()

    def export_quick_group(self, group):
        language = self.ui_language
        path, _ = QFileDialog.getSaveFileName(self, translate("qg.export", language), "", "JSON (*.json)")
        if not path:
            return
        try:
            export_group(path, self.quick_commands_data["commands"], group)
        except (OSError, ValueError, UnicodeError):
            localized_warning(self, translate("qg.export", language), translate("qg.file_error", language), language)

    def quick_command_to_editor(self, command_id):
        language = self.ui_language
        item = next((entry for entry in self.quick_commands_data["commands"]
                     if entry["id"] == command_id), None)
        tab = self.current_terminal()
        if item is None or not isinstance(tab, TerminalTab):
            return
        if self.quick_commands_data.get("group_projects") and not self.quick_group_permitted(item, tab):
            return
        try:
            text = normalize_draft(resolved_command(item, tab.shell_type))
        except DraftError:
            localized_warning(self, translate("editor.title", language), translate("editor.invalid", language), language)
            return
        if not text.strip():
            return
        tab.open_command_editor()
        panel = getattr(tab, "command_editor", None)
        if panel is None:
            return
        if panel.text() or panel.dispatch.pending or panel.autosave_checkbox.isChecked():
            localized_warning(self, translate("editor.title", language), translate("qg.draft_busy", language), language)
            return
        panel.editor.setPlainText(text)
        panel.prefix.setChecked(bool(item.get("use_precommand")))

    def _quick_commands_updated(self):
        self.quick_commands_data.update(group_preferences(self.quick_commands_data, self.quick_commands_data["commands"]))
        self.refresh_quick_commands()
        self.refresh_quick_command_shortcuts()
        self.persist_quick_commands()

    def run_quick_command(self, command_id):
        item = next((entry for entry in self.quick_commands_data["commands"]
                     if entry["id"] == command_id), None)
        if item is None:
            return
        if item.get("target_profile"):
            self.run_profile_quick_command(item)
            return
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab):
            self.show_status(translate("qc.no_tab", self.ui_language))
            return
        if self.quick_commands_data.get("group_projects") and not self.quick_group_permitted(item, tab):
            return
        command = (command_for_target(item, tab.shell_type) if item.get("clear_before")
                   else resolved_command(item, tab.shell_type))
        if not command:
            self.show_status(translate("qc.empty_status", self.ui_language))
            return
        if item.get("confirm"):
            label = item.get("name") or translate("qc.noun", self.ui_language)
            if not quick_question(self, translate("qc.run_title", self.ui_language),
                                  f"{label}\n\n{command}", self.ui_language):
                return

        # Schnellbefehle wirken standardmäßig auf die aktuelle Sitzung.
        # Besonders source/cd/export müssen in DIESER Shell laufen, damit
        # deren Zustandsänderungen nicht in einem wegwerfbaren Tab landen.
        # Nur die ausdrücklich gespeicherte Option new_tab eröffnet einen Tab.
        if self.quick_commands_data.get("group_projects") and not self.quick_group_permitted(item, tab):
            return
        use_new_tab = bool(item.get("new_tab"))
        if use_new_tab and self.quick_commands_data.get("group_projects", {}).get(item.get("group")):
            localized_warning(self, translate("qg.group", self.ui_language), translate("qg.bound_new_tab", self.ui_language), self.ui_language)
            return
        if use_new_tab:
            tab = self.new_tab(shell_type=tab.shell_type, start_directory=
                               str(getattr(tab, "current_working_directory", "") or ""),
                               terminal_engine=getattr(tab, "terminal_engine", None),
                               terminal_view_mode=self.terminal_view_mode_for_tab(tab))
        self._dispatch_quick_command(tab, command, bool(item.get("use_precommand")),
                                     remaining=60 if use_new_tab else 0, fresh_tab=use_new_tab,
                                     starting_generation=getattr(tab, "_shell_generation", 0))

    def run_profile_quick_command(self, item):
        language = self.ui_language
        name = profile_target(item)
        profile = next((p for p in normalize_profiles(self.tab_profiles)
                        if p["name"].lower() == name.lower()), None)
        if profile is None:
            self.show_status(translate("qc.profile_missing", language))
            return
        match = matching_profile_tab(self.all_terminal_tabs(), name, self.current_terminal())
        tab = match[2] if match else None
        if tab is not None and not self.quick_group_permitted(item, tab):
            return
        if tab is None and self.quick_commands_data.get("group_projects", {}).get(item.get("group")):
            self.show_status(translate("qg.bound_new_tab", language))
            return
        command = command_for_target(item, tab.shell_type if tab is not None else profile["shell_type"])
        if not command:
            self.show_status(translate("qc.empty_status", language))
            return
        if item.get("confirm") and not quick_question(
                self, translate("qc.run_title", language),
                f'{item.get("name", "")} — {name}\n\n{command}', language):
            return
        # Revalidate exact target after the modal dialog; never fall back to another shell.
        if tab is not None:
            widget, index = self.tab_widget_for_tab(tab)
            if widget is None or not self.quick_group_permitted(item, tab):
                return
            if getattr(tab, "source_profile_name", "").lower() != name.lower():
                return
            widget.setCurrentIndex(index)
            self.set_active_tab_widget(widget)
            detached = self.detached_window_for_tab_widget(widget)
            if detached is not None:
                detached.raise_()
                detached.activateWindow()
            self.focus_active_terminal()
            if getattr(tab, "_profile_quick_pending", False):
                self.show_status(translate("qc.profile_busy", language))
                return
            self._dispatch_quick_command(tab, command, bool(item.get("use_precommand")))
            return
        if matching_profile_tab(self.all_terminal_tabs(), name, self.current_terminal()):
            self.show_status(translate("qc.profile_busy", language))
            return
        if profile not in normalize_profiles(self.tab_profiles):
            self.show_status(translate("qc.profile_missing", language))
            return
        directory = profile.get("working_directory")
        if directory and not Path(directory).expanduser().is_dir():
            self.show_status(translate("qc.profile_missing", language))
            return
        tab = self.open_profile_in_new_tab(profile)
        if not isinstance(tab, TerminalTab):
            return
        # Opening a profile with its own start action is potentially interactive.
        # Never queue another command behind that action: explicit second click.
        if profile.get("startup_command") or profile.get("ollama_model"):
            self.show_status(translate("qc.profile_startup", language))
            return
        tab._profile_quick_pending = True
        self._wait_profile_quick_command(tab, item, command,
                                         getattr(tab, "_shell_generation", 0), 60)

    def _wait_profile_quick_command(self, tab, item, command, generation, remaining):
        from PySide6.QtCore import QProcess
        if not getattr(tab, "_profile_quick_pending", False):
            return
        if (getattr(tab, "_terminal_cleaned_up", False)
                or getattr(tab, "_shell_generation", 0) not in (generation, generation + 1)
                or self.tab_widget_for_tab(tab)[0] is None
                or getattr(tab, "source_profile_name", "").lower() != profile_target(item).lower()):
            tab._profile_quick_pending = False
            return
        if (getattr(tab, "client_mode_active", False)
                or getattr(tab, "password_prompt_active", False)
                or getattr(tab, "interaction_prompt_active", False)
                or getattr(tab, "_awaiting_command_completion", False)
                or str(tab.input_line.toPlainText() or "").strip()
                or (tab.inline_mode_active() and str(tab.inline_input_text() or "").strip())):
            tab._profile_quick_pending = False
            self.show_status(translate("qc.profile_busy", self.ui_language))
            return
        ready = tab.process is not None and tab.process.state() == QProcess.ProcessState.Running
        if ready and getattr(tab, "real_terminal_active", False):
            ready = (tab._vt_grid_at_empty_bash_prompt() if tab.shell_type == "bash" and os.name == "posix"
                     else tab._vt_grid_at_empty_native_prompt())
        elif ready:
            ready = tab.output_ends_with_shell_prompt(tab.terminal_output_text_for_state_checks())
        if not ready and remaining:
            QTimer.singleShot(100, lambda: self._wait_profile_quick_command(
                tab, item, command, generation, remaining - 1))
            return
        tab._profile_quick_pending = False
        if not ready:
            self.show_status(translate("qc.profile_busy", self.ui_language))
            return
        if (not self.quick_group_permitted(item, tab)
                or command_for_target(item, tab.shell_type) != command):
            return
        self._dispatch_quick_command(tab, command, bool(item.get("use_precommand")))

    def _dispatch_quick_command(self, tab, command, use_precommand, *, remaining=0,
                                fresh_tab=False, starting_generation=None):
        from PySide6.QtCore import QProcess
        # Der erste POSIX-VT-Start beginnt absichtlich erst nach dem ersten
        # Layout. Genau ein Generationswechsel ist bei diesem Start erlaubt.
        generation = getattr(tab, "_shell_generation", 0)
        if starting_generation is not None and generation not in (starting_generation, starting_generation + 1):
            return
        if getattr(tab, "_terminal_cleaned_up", False):
            return
        if getattr(tab, "_profile_quick_pending", False):
            self.show_status(translate("qc.profile_busy", self.ui_language))
            return
        if tab.process.state() != QProcess.ProcessState.Running and remaining > 0:
            process = tab.process
            def retry():
                if getattr(tab, "_terminal_cleaned_up", False) or tab.process is not process:
                    return
                self._dispatch_quick_command(tab, command, use_precommand,
                    remaining=remaining-1, fresh_tab=fresh_tab,
                    starting_generation=starting_generation)
            QTimer.singleShot(100, retry)
            return
        result, reason = tab.execute_saved_shell_command(command, use_precommand=use_precommand, fresh_tab=fresh_tab)
        if not result:
            # Kein automatischer neuer Tab; keine unkontrollierte Eingabe.
            localized_information(self, translate("qc.not_run", self.ui_language), reason, self.ui_language)
        else:
            self.show_status(translate("qc.dispatched", self.ui_language))

    def normalize_pre_command_text(self, text):
        return str(text or "").strip()

    def current_pre_command_widget_text(self):
        widget = getattr(self, "pre_command_input", None)
        if widget is None:
            return self.normalize_pre_command_text(getattr(self, "pre_command_text", ""))
        try:
            line_edit = widget.lineEdit() if hasattr(widget, "lineEdit") else None
            if line_edit is not None:
                return self.normalize_pre_command_text(line_edit.text())
            if hasattr(widget, "currentText"):
                return self.normalize_pre_command_text(widget.currentText())
            if hasattr(widget, "text"):
                return self.normalize_pre_command_text(widget.text())
        except RuntimeError:
            pass
        return self.normalize_pre_command_text(getattr(self, "pre_command_text", ""))

    def pre_command_settings_snapshot(self):
        return {
            "pre_command_visible": bool(getattr(self, "pre_command_visible", True)),
            "pre_command_enabled": bool(getattr(self, "pre_command_enabled", False)),
            "pre_command_text": self.normalize_pre_command_text(getattr(self, "pre_command_text", "")),
            "pre_command_history": self.normalize_pre_command_history(getattr(self, "pre_command_history", [])),
        }

    def apply_pre_command_settings_mapping(self, values):
        if not isinstance(values, dict):
            return
        if "pre_command_visible" in values:
            self.pre_command_visible = bool(values.get("pre_command_visible"))
        if "pre_command_enabled" in values:
            self.pre_command_enabled = bool(values.get("pre_command_enabled"))
        if "pre_command_text" in values:
            self.pre_command_text = self.normalize_pre_command_text(values.get("pre_command_text", ""))
        if "pre_command_history" in values:
            self.pre_command_history = self.normalize_pre_command_history(values.get("pre_command_history", []))

    def load_pre_command_persistent_settings(self):
        path = getattr(self, "pre_command_store_file", None)
        if path is None or not Path(path).exists():
            return {}
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}
        return data if isinstance(data, dict) else {}

    def save_pre_command_persistent_settings(self, snapshot=None):
        data = snapshot if isinstance(snapshot, dict) else self.pre_command_settings_snapshot()
        path = getattr(self, "pre_command_store_file", None)
        if path is None:
            return False
        try:
            Path(path).parent.mkdir(parents=True, exist_ok=True)
            tmp_file = Path(path).with_suffix(Path(path).suffix + ".tmp")
            tmp_file.write_text(
                json.dumps(data, ensure_ascii=False, indent=4),
                encoding="utf-8",
            )
            tmp_file.replace(Path(path))
            return True
        except OSError:
            return False

    def sync_pre_command_state_from_ui(self):
        """Copy the visible Vorbefehl controls into the persistent model.

        The menu action is the source of truth for visibility, because a corner
        widget can report hidden while the main window is closing. The editor's
        lineEdit() is the source of truth for the text, because QComboBox can
        keep an unfinished edit only in its internal editor until focus changes.
        """
        action = getattr(self, "pre_command_bar_action", None)
        bar = getattr(self, "pre_command_bar", None)
        checkbox = getattr(self, "pre_command_enabled_checkbox", None)

        if action is not None:
            try:
                self.pre_command_visible = bool(action.isChecked())
            except RuntimeError:
                pass
        elif bar is not None:
            try:
                self.pre_command_visible = bool(bar.isVisible())
            except RuntimeError:
                pass

        if checkbox is not None:
            try:
                self.pre_command_enabled = bool(checkbox.isChecked())
            except RuntimeError:
                pass

        current_text = self.current_pre_command_widget_text()
        self.pre_command_text = current_text
        if current_text:
            self.pre_command_history = self.normalize_pre_command_history([
                current_text,
                *list(getattr(self, "pre_command_history", [])),
            ])
        else:
            self.pre_command_history = self.normalize_pre_command_history(
                getattr(self, "pre_command_history", [])
            )

    def normalize_pre_command_history(self, values):
        result = []
        if isinstance(values, (list, tuple)):
            candidates = values
        else:
            candidates = []
        current = self.normalize_pre_command_text(getattr(self, "pre_command_text", ""))
        if current:
            candidates = [current, *list(candidates)]
        for value in candidates:
            text = self.normalize_pre_command_text(value)
            if text and text not in result:
                result.append(text)
        return result[:20]

    def remember_pre_command_text(self, text=None):
        normalized = self.current_pre_command_widget_text() if text is None else self.normalize_pre_command_text(text)
        if not normalized:
            return
        self.pre_command_text = normalized
        self.pre_command_history = self.normalize_pre_command_history([
            normalized,
            *list(getattr(self, "pre_command_history", [])),
        ])
        self.update_pre_command_ui()
        self.save_settings()

    def remember_current_pre_command(self):
        self.remember_pre_command_text()

    def active_pre_command_text(self):
        if not bool(getattr(self, "pre_command_visible", True)):
            return ""
        if not bool(getattr(self, "pre_command_enabled", False)):
            return ""
        return self.normalize_pre_command_text(getattr(self, "pre_command_text", ""))

    def set_pre_command_text(self, text):
        normalized = self.normalize_pre_command_text(text)
        if normalized == getattr(self, "pre_command_text", ""):
            return
        self.pre_command_text = normalized
        self.pre_command_history = self.normalize_pre_command_history(getattr(self, "pre_command_history", []))
        self.save_settings()

    def set_pre_command_enabled(self, enabled):
        value = bool(enabled)
        if value == bool(getattr(self, "pre_command_enabled", False)):
            return
        self.pre_command_enabled = value
        self.save_settings()
        if value and not self.active_pre_command_text():
            self.show_status(translate("status.pre_empty", getattr(self, "ui_language", "de")))
        elif value:
            self.show_status(translate("status.pre_enabled", getattr(self, "ui_language", "de")))
        else:
            self.show_status(translate("status.pre_disabled", getattr(self, "ui_language", "de")))

    def set_pre_command_bar_visible(self, visible):
        self.pre_command_visible = bool(visible)
        self.update_pre_command_ui()
        self.save_settings()
        self.show_status(translate("status.bar_shown", getattr(self, "ui_language", "de")) if self.pre_command_visible else translate("status.bar_hidden", getattr(self, "ui_language", "de")))

    def update_pre_command_ui(self):
        bar = getattr(self, "pre_command_bar", None)
        if bar is not None:
            # Die Engine-Anzeige sitzt in derselben rechten Menüleisten-Gruppe
            # und bleibt immer sichtbar. Die Ansicht-Option blendet nur die
            # Vorbefehl-Bedienelemente aus.
            bar.setVisible(True)
        visible = bool(getattr(self, "pre_command_visible", True))
        action = getattr(self, "pre_command_bar_action", None)
        if action is not None:
            action.blockSignals(True)
            action.setChecked(bool(getattr(self, "pre_command_visible", True)))
            action.blockSignals(False)
        checkbox = getattr(self, "pre_command_enabled_checkbox", None)
        if checkbox is not None:
            checkbox.blockSignals(True)
            checkbox.setChecked(bool(getattr(self, "pre_command_enabled", False)))
            checkbox.setVisible(visible)
            checkbox.blockSignals(False)
        combo = getattr(self, "pre_command_input", None)
        if combo is not None:
            combo.setVisible(visible)
            current_text = self.normalize_pre_command_text(getattr(self, "pre_command_text", ""))
            history = self.normalize_pre_command_history(getattr(self, "pre_command_history", []))
            combo.blockSignals(True)
            combo.clear()
            if history:
                combo.addItems(history)
            combo.setCurrentText(current_text)
            combo.blockSignals(False)

    def create_terminal_tab_widget(self, detached_window=None):
        tab_widget = QTabWidget()
        tab_widget._shelldeck_detached_window = detached_window
        tab_widget.setTabsClosable(True)
        tab_widget.setMovable(True)
        tab_widget.tabCloseRequested.connect(lambda index, w=tab_widget: self.close_tab(index, w))
        tab_widget.currentChanged.connect(lambda index, w=tab_widget: self.current_tab_changed(index, w))
        tab_widget.tabBar().setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        tab_widget.tabBar().customContextMenuRequested.connect(
            lambda pos, w=tab_widget: self.show_tab_context_menu(pos, w)
        )
        plus_button = QPushButton("+", tab_widget)
        plus_button.setToolTip(translate("status.new_pane_tab", getattr(self, "ui_language", "de")))
        plus_button.setFixedSize(28, 24)
        plus_button.clicked.connect(lambda checked=False, w=tab_widget: self.new_tab(target_tab_widget=w))
        tab_widget.setCornerWidget(plus_button, Qt.Corner.TopRightCorner)
        monitor = getattr(self, "tab_monitor", None)
        if monitor is not None:
            monitor.attach(tab_widget)
        return tab_widget

    def main_terminal_tab_widgets(self):
        widgets = []
        for name in ("tab_widget", "secondary_tab_widget", "tertiary_tab_widget", "quaternary_tab_widget"):
            widget = getattr(self, name, None)
            if widget is not None and widget not in widgets:
                widgets.append(widget)
        return widgets

    def detached_tab_widgets(self):
        widgets = []
        for window in list(getattr(self, "detached_windows", [])):
            widget = getattr(window, "tab_widget", None)
            if widget is not None and widget not in widgets:
                widgets.append(widget)
        return widgets

    def terminal_tab_widgets(self):
        return self.main_terminal_tab_widgets() + self.detached_tab_widgets()

    def is_detached_tab_widget(self, tab_widget):
        return getattr(tab_widget, "_shelldeck_detached_window", None) is not None

    def detached_window_for_tab_widget(self, tab_widget):
        window = getattr(tab_widget, "_shelldeck_detached_window", None)
        return window if window in getattr(self, "detached_windows", []) else None

    def view_pane_widgets(self):
        return {
            "main": self.tab_widget,
            "secondary": self.secondary_tab_widget,
            "tertiary": self.tertiary_tab_widget,
            "quaternary": self.quaternary_tab_widget,
        }

    def all_terminal_tabs(self):
        for tab_widget in self.terminal_tab_widgets():
            for index in range(tab_widget.count()):
                tab = tab_widget.widget(index)
                if isinstance(tab, TerminalTab):
                    yield tab_widget, index, tab

    def total_terminal_tab_count(self):
        return sum(widget.count() for widget in self.terminal_tab_widgets())

    def tab_widget_for_tab(self, tab):
        for tab_widget in self.terminal_tab_widgets():
            index = tab_widget.indexOf(tab)
            if index >= 0:
                return tab_widget, index
        return None, -1

    def set_active_tab_widget(self, tab_widget):
        if tab_widget in self.terminal_tab_widgets():
            self.active_tab_widget = tab_widget

    def view_mode_pane_order(self, mode=None):
        mode = str(mode or getattr(self, "view_layout_mode", "single") or "single")
        if mode == "horizontal":
            return ["left", "right"]
        if mode == "vertical":
            return ["top", "bottom"]
        if mode == "quad":
            return ["top_left", "top_right", "bottom_left", "bottom_right"]
        return ["main"]

    def pane_widget_for_logical_pane(self, pane, mode=None):
        mode = str(mode or getattr(self, "view_layout_mode", "single") or "single")
        pane = str(pane or "main")
        if mode == "horizontal":
            return {"left": self.tab_widget, "right": self.secondary_tab_widget, "main": self.tab_widget}.get(pane, self.tab_widget)
        if mode == "vertical":
            return {"top": self.tab_widget, "bottom": self.secondary_tab_widget, "main": self.tab_widget}.get(pane, self.tab_widget)
        if mode == "quad":
            return {
                "top_left": self.tab_widget,
                "top_right": self.secondary_tab_widget,
                "bottom_left": self.tertiary_tab_widget,
                "bottom_right": self.quaternary_tab_widget,
                "left": self.tab_widget,
                "right": self.secondary_tab_widget,
                "top": self.tab_widget,
                "bottom": self.tertiary_tab_widget,
                "main": self.tab_widget,
            }.get(pane, self.tab_widget)
        return self.tab_widget

    def logical_pane_for_widget(self, tab_widget):
        if self.is_detached_tab_widget(tab_widget):
            return "detached"
        mode = str(getattr(self, "view_layout_mode", "single") or "single")
        if mode == "horizontal":
            if tab_widget is self.secondary_tab_widget:
                return "right"
            return "left"
        if mode == "vertical":
            if tab_widget is self.secondary_tab_widget:
                return "bottom"
            return "top"
        if mode == "quad":
            if tab_widget is self.secondary_tab_widget:
                return "top_right"
            if tab_widget is self.tertiary_tab_widget:
                return "bottom_left"
            if tab_widget is self.quaternary_tab_widget:
                return "bottom_right"
            return "top_left"
        return "main"

    def logical_pane_label(self, pane, mode=None):
        language = getattr(self, "ui_language", "de")
        labels = {
            "main": translate("view.main", language),
            "left": translate("view.left", language),
            "right": translate("view.right", language),
            "top": translate("view.top", language),
            "bottom": translate("view.bottom", language),
            "top_left": translate("view.top_left", language),
            "top_right": translate("view.top_right", language),
            "bottom_left": translate("view.bottom_left", language),
            "bottom_right": translate("view.bottom_right", language),
            "detached": translate("view.detached_label", language),
        }
        return labels.get(str(pane or "main"), str(pane or "main"))

    def layout_mode_for_target_pane(self, pane):
        pane = str(pane or "main")
        if pane in {"left", "right"}:
            return "horizontal"
        if pane in {"top", "bottom"}:
            return "vertical"
        if pane in {"top_left", "top_right", "bottom_left", "bottom_right"}:
            return "quad"
        return "single"

    def clear_view_grid(self):
        while self.view_grid.count():
            item = self.view_grid.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.setParent(self.view_container)
                widget.hide()

    def move_all_tabs(self, source, target):
        if source is target:
            return
        while source.count() > 0:
            tab = source.widget(0)
            label = source.tabText(0)
            source.removeTab(0)
            target.addTab(tab, label)
            if isinstance(tab, TerminalTab):
                self.update_tab_title(tab)

    def apply_view_layout(self, move_tabs=True):
        mode = str(getattr(self, "view_layout_mode", "single") or "single")
        if mode not in {"single", "horizontal", "vertical", "quad"}:
            mode = "single"
            self.view_layout_mode = mode

        if move_tabs:
            if mode == "single":
                for widget in (self.secondary_tab_widget, self.tertiary_tab_widget, self.quaternary_tab_widget):
                    self.move_all_tabs(widget, self.tab_widget)
            elif mode in {"horizontal", "vertical"}:
                self.move_all_tabs(self.tertiary_tab_widget, self.tab_widget)
                self.move_all_tabs(self.quaternary_tab_widget, self.secondary_tab_widget)

        self.clear_view_grid()
        self.view_grid.setColumnStretch(0, 0)
        self.view_grid.setColumnStretch(1, 0)
        self.view_grid.setRowStretch(0, 0)
        self.view_grid.setRowStretch(1, 0)
        if mode == "single":
            self.view_grid.addWidget(self.tab_widget, 0, 0, 1, 1)
            visible = [self.tab_widget]
        elif mode == "horizontal":
            self.view_grid.addWidget(self.tab_widget, 0, 0, 1, 1)
            self.view_grid.addWidget(self.secondary_tab_widget, 0, 1, 1, 1)
            self.view_grid.setColumnStretch(0, 1)
            self.view_grid.setColumnStretch(1, 1)
            visible = [self.tab_widget, self.secondary_tab_widget]
        elif mode == "vertical":
            self.view_grid.addWidget(self.tab_widget, 0, 0, 1, 1)
            self.view_grid.addWidget(self.secondary_tab_widget, 1, 0, 1, 1)
            self.view_grid.setRowStretch(0, 1)
            self.view_grid.setRowStretch(1, 1)
            visible = [self.tab_widget, self.secondary_tab_widget]
        else:
            self.view_grid.addWidget(self.tab_widget, 0, 0, 1, 1)
            self.view_grid.addWidget(self.secondary_tab_widget, 0, 1, 1, 1)
            self.view_grid.addWidget(self.tertiary_tab_widget, 1, 0, 1, 1)
            self.view_grid.addWidget(self.quaternary_tab_widget, 1, 1, 1, 1)
            self.view_grid.setColumnStretch(0, 1)
            self.view_grid.setColumnStretch(1, 1)
            self.view_grid.setRowStretch(0, 1)
            self.view_grid.setRowStretch(1, 1)
            visible = [self.tab_widget, self.secondary_tab_widget, self.tertiary_tab_widget, self.quaternary_tab_widget]

        for widget in self.main_terminal_tab_widgets():
            widget.setVisible(widget in visible)
        if self.active_tab_widget not in visible:
            self.active_tab_widget = self.tab_widget
        self.split_view_enabled = mode in {"horizontal", "vertical", "quad"}
        self.update_view_actions()
        self.rebuild_move_view_menu()
        self.apply_color_scheme()
        if mode == "single":
            self.tab_widget.show()
            self.tab_widget.raise_()

    def update_view_actions(self):
        mode = str(getattr(self, "view_layout_mode", "single") or "single")
        action_map = {
            "single": getattr(self, "view_single_action", None),
            "horizontal": getattr(self, "split_view_action", None),
            "vertical": getattr(self, "view_vertical_action", None),
            "quad": getattr(self, "view_quad_action", None),
        }
        for action_mode, action in action_map.items():
            if action is None:
                continue
            action.blockSignals(True)
            action.setChecked(action_mode == mode)
            action.blockSignals(False)

    def set_view_layout_mode(self, mode, move_tabs=True):
        mode = str(mode or "single")
        if mode not in {"single", "horizontal", "vertical", "quad"}:
            mode = "single"
        self.view_layout_mode = mode
        self.apply_view_layout(move_tabs=move_tabs)
        self.save_settings()
        language = getattr(self, "ui_language", "de")
        labels = {
            "single": translate("view.single", language),
            "horizontal": translate("view.horizontal", language),
            "vertical": translate("view.vertical", language),
            "quad": translate("view.quad", language),
        }
        self.show_status(translate("status.layout_active", language).format(view=labels[mode]))

    def set_split_view_enabled(self, enabled):
        self.set_view_layout_mode("horizontal" if enabled else "single")

    def rebuild_move_view_menu(self):
        menu = getattr(self, "move_view_menu", None)
        if menu is None:
            return
        language = self.ui_language
        labels = {
            "main": translate("view.main", language),
            "left": translate("view.left", language),
            "right": translate("view.right", language),
            "top": translate("view.top", language),
            "bottom": translate("view.bottom", language),
            "top_left": translate("view.top_left", language),
            "top_right": translate("view.top_right", language),
            "bottom_left": translate("view.bottom_left", language),
            "bottom_right": translate("view.bottom_right", language),
        }
        menu.clear()
        for pane in self.view_mode_pane_order():
            action = QAction(labels[pane], menu)
            action.triggered.connect(lambda checked=False, p=pane: self.move_current_tab_to_pane(p))
            menu.addAction(action)

        menu.addSeparator()
        for pattern, pane in (
            (translate("view.horizontal_target", language), "right"),
            (translate("view.vertical_target", language), "bottom"),
            (translate("view.grid_target", language), "top_right"),
            (translate("view.grid_target", language), "bottom_left"),
            (translate("view.grid_target", language), "bottom_right"),
        ):
            action = QAction(pattern.format(position=labels[pane]), menu)
            action.triggered.connect(lambda checked=False, p=pane: self.move_current_tab_to_pane(p))
            menu.addAction(action)

    def move_current_tab_to_other_view(self):
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab):
            return
        source, index = self.tab_widget_for_tab(tab)
        if source is None or index < 0:
            return
        order = self.view_mode_pane_order()
        current_pane = self.logical_pane_for_widget(source)
        if current_pane not in order or len(order) < 2:
            target_pane = "right"
        else:
            target_pane = order[(order.index(current_pane) + 1) % len(order)]
        self.move_current_tab_to_pane(target_pane)

    def move_current_tab_to_pane(self, pane):
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab):
            return
        source, index = self.tab_widget_for_tab(tab)
        if source is None or index < 0:
            return

        target_mode = self.layout_mode_for_target_pane(pane)
        if target_mode != self.view_layout_mode and target_mode != "single":
            self.view_layout_mode = target_mode
            self.apply_view_layout(move_tabs=False)

        target = self.pane_widget_for_logical_pane(pane)
        if target is source:
            self.show_status(translate("status.tab_already", getattr(self, "ui_language", "de")).format(view=self.logical_pane_label(self.logical_pane_for_widget(source))))
            return

        label = source.tabText(index)
        source.removeTab(index)
        new_index = target.addTab(tab, label)
        target.setCurrentIndex(new_index)
        self.active_tab_widget = target
        self.update_tab_title(tab)
        self.cleanup_empty_detached_windows()
        self.save_settings()
        self.show_status(translate("status.tab_moved", getattr(self, "ui_language", "de")).format(view=self.logical_pane_label(self.logical_pane_for_widget(target))))

    def next_detached_window_id(self):
        existing = {str(getattr(window, "window_id", "") or "") for window in getattr(self, "detached_windows", [])}
        index = 1
        while True:
            candidate = f"detached-{index}"
            if candidate not in existing:
                return candidate
            index += 1

    def ensure_detached_window(self, window_id="", title="Entkoppelte Tabs", reuse_existing=True):
        windows = [window for window in getattr(self, "detached_windows", []) if window is not None]
        self.detached_windows = windows
        wanted_id = str(window_id or "").strip()
        if wanted_id:
            for window in self.detached_windows:
                if str(getattr(window, "window_id", "") or "") == wanted_id:
                    window.show()
                    return window
        elif reuse_existing:
            for window in self.detached_windows:
                if not window.is_empty():
                    window.show()
                    return window
        window = DetachedTerminalWindow(self, title=title or "Entkoppelte Tabs", window_id=wanted_id)
        self.detached_windows.append(window)
        self.apply_color_scheme()
        return window

    def detached_widget_for_saved_tab(self, item):
        window_id = str(item.get("detached_window", "") or "").strip() or "detached-1"
        title = str(item.get("detached_title", "") or "Entkoppelte Tabs")
        return self.ensure_detached_window(window_id=window_id, title=title, reuse_existing=False).tab_widget

    def target_widget_for_saved_tab(self, item):
        pane = str(item.get("view_pane", "main") or "main")
        if pane == "detached" or str(item.get("detached_window", "") or "").strip():
            return self.detached_widget_for_saved_tab(item)
        return self.pane_widget_for_logical_pane(pane)

    def unregister_detached_window(self, window):
        if window in getattr(self, "detached_windows", []):
            self.detached_windows.remove(window)
        if getattr(self, "active_tab_widget", None) is getattr(window, "tab_widget", None):
            self.active_tab_widget = self.tab_widget

    def cleanup_empty_detached_windows(self):
        for window in list(getattr(self, "detached_windows", [])):
            if window.is_empty():
                self.unregister_detached_window(window)
                window._closing_from_owner = True
                window.close()

    def attach_existing_tab_to_main(self, tab, label=None, target_tab_widget=None):
        target = target_tab_widget or self.tab_widget
        if target not in self.main_terminal_tab_widgets():
            target = self.tab_widget
        label = label or getattr(tab, "custom_title", "") or getattr(tab, "title", "Terminal") or "Terminal"
        index = target.addTab(tab, label)
        target.setCurrentIndex(index)
        self.active_tab_widget = target
        if isinstance(tab, TerminalTab):
            self.update_tab_title(tab)
        self.apply_color_scheme()
        return index

    def detach_current_tab(self):
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab):
            return
        source, index = self.tab_widget_for_tab(tab)
        if source is None or index < 0:
            return
        if self.is_detached_tab_widget(source):
            self.show_status(translate("status.detached_already", getattr(self, "ui_language", "de")))
            return
        label = source.tabText(index)
        source.removeTab(index)
        window = self.ensure_detached_window()
        window.add_tab(tab, label=label)
        self.active_tab_widget = window.tab_widget
        if self.total_terminal_tab_count() == 0:
            self.new_tab(target_tab_widget=self.tab_widget)
        self.save_settings()
        self.show_status(translate("status.tab_detached", getattr(self, "ui_language", "de")).format(name=label))

    def reattach_current_tab(self):
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab):
            return
        source, index = self.tab_widget_for_tab(tab)
        if source is None or index < 0:
            return
        if not self.is_detached_tab_widget(source):
            self.show_status(translate("status.main_already", getattr(self, "ui_language", "de")))
            return
        label = source.tabText(index)
        source.removeTab(index)
        self.attach_existing_tab_to_main(tab, label=label)
        self.cleanup_empty_detached_windows()
        self.save_settings()
        self.show_status(translate("status.tab_reattached", getattr(self, "ui_language", "de")).format(name=label))

    def update_ai_menu_visibility(self):
        enabled = bool(getattr(self, "ai_features_enabled", False))
        if hasattr(self, "ai_menu"):
            self.ai_menu.menuAction().setVisible(enabled)
        if hasattr(self, "ai_features_action"):
            self.ai_features_action.blockSignals(True)
            self.ai_features_action.setChecked(enabled)
            self.ai_features_action.blockSignals(False)

    def set_ai_features_enabled(self, enabled):
        self.ai_features_enabled = bool(enabled)
        self.update_ai_menu_visibility()
        self.save_settings()
        if self.ai_features_enabled:
            self.show_status(translate("ai_ui.enabled", getattr(self, "ui_language", "de")))
        else:
            self.show_status(translate("ai_ui.disabled", getattr(self, "ui_language", "de")))

    def ensure_ai_features_enabled(self):
        if bool(getattr(self, "ai_features_enabled", False)):
            return True
        self.show_status(translate("ai_ui.disabled_hint", getattr(self, "ui_language", "de")))
        return False

    def focus_active_terminal(self):
        """Focus the real input surface, never a hidden classic editor."""
        if QApplication.activeModalWidget() is not None:
            return False
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab):
            return False
        target = (getattr(tab, "terminal_grid", None)
                  if getattr(tab, "real_terminal_active", False)
                  else getattr(tab, "input_line", None))
        if target is None or not target.isVisible():
            return False
        target.setFocus(Qt.FocusReason.OtherFocusReason)
        return True

    def showEvent(self, event):
        super().showEvent(event)
        # Tabs are restored before the window is mapped. Qt/Wayland may
        # override focus assigned to a child while the window is hidden.
        QTimer.singleShot(0, self.focus_active_terminal)

    def new_tab(self, shell_type=None, title=None, start_directory=None, command_history=None, target_tab_widget=None, restore_command="", venv_path="", terminal_engine=None, startup_capture=False, terminal_view_mode=None, tab_activity_enabled=False):
        effective_start_directory = start_directory
        if effective_start_directory is None:
            current_tab = self.current_terminal()
            if isinstance(current_tab, TerminalTab):
                effective_start_directory = str(getattr(current_tab, "current_working_directory", "") or "")
            if not effective_start_directory:
                effective_start_directory = self.default_start_directory
        view_mode = self.normalize_terminal_view_mode(
            terminal_view_mode if terminal_view_mode is not None
            else self.normalize_personal_defaults().get("terminal_view_mode", "classic")
        )
        defaults = self.normalize_personal_defaults()
        effective_shell = shell_type or defaults["shell_type"]
        effective_engine = self.normalize_terminal_engine(
            terminal_engine if terminal_engine is not None else defaults["terminal_engine"]
        )
        if view_mode == "real":
            effective_engine = "pty"
        tab = TerminalTab(
            self,
            shell_type=effective_shell,
            custom_title=title,
            start_directory=effective_start_directory,
            command_history=command_history,
            restore_command=restore_command,
            venv_path=venv_path,
            terminal_engine=effective_engine,
            startup_capture=startup_capture,
        )
        tab._tab_activity_enabled = tab_activity_enabled is True
        target = target_tab_widget or getattr(self, "active_tab_widget", None) or self.tab_widget
        if target not in self.terminal_tab_widgets() or (not target.isVisible() and not self.is_detached_tab_widget(target)):
            target = self.tab_widget
        index = target.addTab(tab, tab.title or f"Terminal {self.total_terminal_tab_count() + 1}")
        target.setCurrentIndex(index)
        self.active_tab_widget = target
        if view_mode == "pure":
            tab.set_pure_terminal_mode(True, focus=False, save=False)
        elif view_mode == "real" and not tab.set_real_terminal_mode(True, focus=False):
            self.show_status(
                translate("status.vt_unavailable", getattr(self, "ui_language", "de"))
            )
        self.update_terminal_engine_ui()
        self.update_qprocess_bash_ui()
        self.update_pre_command_ui()
        self.update_view_menu_state()
        self.apply_color_scheme()
        QTimer.singleShot(0, self.focus_active_terminal)
        return tab

    def update_tab_title(self, tab):
        tab_widget, index = self.tab_widget_for_tab(tab)
        if tab_widget is None or index < 0:
            return
        base = tab.title or "Terminal"
        existing_same_title = sum(
            1 for _, other_index, other_tab in self.all_terminal_tabs()
            if other_tab is not tab and other_tab.title == base
        )
        title = f"{base} {index + 1}" if existing_same_title and not tab.custom_title else base
        venv_badge = str(getattr(tab, "_shell_venv_badge", "") or "").strip()
        if venv_badge:
            title = f"{title} ({venv_badge})"
        icon = self.shell_backend_icon(tab.shell_type)
        tab_widget.setTabText(index, f"{icon} {title}".strip())
        tab_widget.tabBar().setTabTextColor(index, QColor(self.shell_backend_color(tab.shell_type)))

    def rebuild_saved_paths_menu(self):
        # QMenu.clear() removes submenu actions, but the submenus themselves
        # may remain children of the parent menu. Dispose them on rebuild.
        for action in self.paths_menu.actions():
            submenu = action.menu()
            if submenu is not None:
                submenu.deleteLater()
        self.paths_menu.clear()

        save_current_action = QAction(translate("paths.save", self.ui_language), self.paths_menu)
        save_current_action.triggered.connect(self.save_current_path)
        self.paths_menu.addAction(save_current_action)

        add_manual_action = QAction(translate("paths.manual", self.ui_language), self.paths_menu)
        add_manual_action.triggered.connect(self.save_manual_path)
        self.paths_menu.addAction(add_manual_action)

        delete_action = QAction(translate("paths.delete", self.ui_language), self.paths_menu)
        delete_action.triggered.connect(self.delete_saved_path)
        delete_action.setEnabled(bool(self.saved_paths))
        self.paths_menu.addAction(delete_action)

        clear_default_action = QAction(translate("paths.reset_default", self.ui_language), self.paths_menu)
        clear_default_action.triggered.connect(self.clear_default_start_directory)
        clear_default_action.setEnabled(bool(self.default_start_directory))
        self.paths_menu.addAction(clear_default_action)

        self.paths_menu.addSeparator()

        if self.default_start_directory:
            default_action = QAction(translate("paths.default", self.ui_language).format(path=self.default_start_directory), self.paths_menu)
            default_action.setEnabled(False)
            self.paths_menu.addAction(default_action)
            self.paths_menu.addSeparator()

        if not self.saved_paths:
            empty_action = QAction(translate("paths.empty", self.ui_language), self.paths_menu)
            empty_action.setEnabled(False)
            self.paths_menu.addAction(empty_action)
            return

        for item in self.saved_paths:
            name = str(item.get("name", "") or item.get("path", ""))
            path = str(item.get("path", "") or "")
            if not path:
                continue

            submenu = self.paths_menu.addMenu(name)
            submenu.setToolTipsVisible(True)
            submenu.setToolTip(path)

            current_action = QAction(translate("paths.open_current", self.ui_language), submenu)
            current_action.setToolTip(path)
            current_action.triggered.connect(lambda checked=False, p=path: self.open_saved_path(p))
            submenu.addAction(current_action)

            new_tab_action = QAction(translate("paths.open_new", self.ui_language), submenu)
            new_tab_action.setToolTip(path)
            new_tab_action.triggered.connect(lambda checked=False, p=path: self.open_saved_path_in_new_tab(p))
            submenu.addAction(new_tab_action)

            backend_menu = submenu.addMenu(translate("paths.open_backend", self.ui_language))
            for backend in self.available_shell_backends():
                shell_id = str(backend.get("id", "") or "")
                label = str(backend.get("label", "") or self.shell_backend_label(shell_id))
                icon = self.shell_backend_icon(shell_id)
                action = QAction(f"{icon} {label}".strip(), backend_menu)
                action.setToolTip(path)
                action.triggered.connect(
                    lambda checked=False, p=path, s=shell_id: self.open_saved_path_in_new_tab(p, shell_type=s)
                )
                backend_menu.addAction(action)

            submenu.addSeparator()

            default_action = QAction(translate("paths.set_default", self.ui_language), submenu)
            default_action.setToolTip(path)
            default_action.triggered.connect(lambda checked=False, p=path: self.set_default_start_directory(p))
            submenu.addAction(default_action)

    def rebuild_profiles_menu(self):
        if not hasattr(self, "profiles_menu"):
            return

        self.profiles_menu.clear()

        save_action = QAction(translate("profiles.save", self.ui_language), self.profiles_menu)
        save_action.triggered.connect(self.save_current_tab_as_profile)
        self.profiles_menu.addAction(save_action)

        open_action = QAction(translate("profiles.open", self.ui_language), self.profiles_menu)
        open_action.triggered.connect(self.open_profile_dialog)
        open_action.setEnabled(bool(self.tab_profiles))
        self.profiles_menu.addAction(open_action)

        edit_action = QAction(translate("profiles.edit", self.ui_language), self.profiles_menu)
        edit_action.triggered.connect(self.edit_profile_dialog)
        edit_action.setEnabled(bool(self.tab_profiles))
        self.profiles_menu.addAction(edit_action)

        delete_action = QAction(translate("profiles.delete", self.ui_language), self.profiles_menu)
        delete_action.triggered.connect(self.delete_profile_dialog)
        delete_action.setEnabled(bool(self.tab_profiles))
        self.profiles_menu.addAction(delete_action)

        self.profiles_menu.addSeparator()

        if not self.tab_profiles:
            empty_action = QAction(translate("profiles.empty", self.ui_language), self.profiles_menu)
            empty_action.setEnabled(False)
            self.profiles_menu.addAction(empty_action)
            return

        for profile in self.tab_profiles:
            normalized = normalize_profile(profile)
            action = QAction(profile_display_label(normalized, startup_label=translate("profiles.startup", self.ui_language)), self.profiles_menu)
            action.triggered.connect(lambda checked=False, p=normalized: self.open_profile_in_new_tab(p))
            self.profiles_menu.addAction(action)

    def profile_editor_dialog(self, profile, *, editing=False, directory_verified=True):
        """Edit a copy of the profile; Cancel never changes stored profiles."""
        language = getattr(self, "ui_language", "de")
        profile = normalize_profile(profile)
        dialog = QDialog(self)
        dialog.setWindowTitle(translate("profiles.edit", language) if editing else translate("profile_dialog.save_title", language))
        dialog.setMinimumWidth(560)
        layout = QVBoxLayout(dialog)
        form = QFormLayout()
        layout.addLayout(form)

        name = QComboBox(dialog)
        name.setEditable(True)
        name.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        if not editing:
            name.addItems([item["name"] for item in normalize_profiles(self.tab_profiles)])
        # Set the edit text AFTER filling the list, which selects its first item.
        name.setCurrentIndex(-1)
        name.setEditText(profile["name"])
        form.addRow(translate("profile_dialog.name_label", language), name)
        title = QLineEdit(profile["title"], dialog)
        form.addRow(translate("profile_dialog.tab_title", language), title)
        directory = QLineEdit(profile["working_directory"], dialog)
        keep_technical_ltr(directory)
        browse = QPushButton(translate("profile_dialog.browse", language), dialog)
        directory_row = QHBoxLayout()
        directory_row.addWidget(directory, 1)
        directory_row.addWidget(browse)
        form.addRow(translate("profile_dialog.folder", language), directory_row)

        def browse_directory():
            selected = QFileDialog.getExistingDirectory(dialog, translate("profile_dialog.browse_title", language), directory.text())
            if selected:
                directory.setText(selected)

        browse.clicked.connect(browse_directory)
        if not directory_verified:
            note = QLabel(translate("profile_dialog.folder_unverified", language), dialog)
            note.setWordWrap(True)
            layout.addWidget(note)

        shell = QComboBox(dialog)
        for backend in self.available_shell_backends():
            shell.addItem(backend["label"], backend["id"])
        if shell.findData(profile["shell_type"]) < 0:
            shell.addItem(self.shell_backend_label(profile["shell_type"]) + translate("profile_dialog.unavailable", language), profile["shell_type"])
        shell.setCurrentIndex(shell.findData(profile["shell_type"]))
        form.addRow(translate("profile_dialog.shell", language), shell)
        engine = QComboBox(dialog)
        engine.addItem("QProcess", "qprocess")
        engine.addItem("PTY/ConPTY", "pty")
        engine.setCurrentIndex(engine.findData(profile["terminal_engine"]))
        form.addRow(translate("profile_dialog.engine", language), engine)
        view = QComboBox(dialog)
        for label, value in ((translate("profile_dialog.default", language), ""), (translate("profile_dialog.classic", language), "classic"),
                             (translate("view.pure", language), "pure"), (translate("view.vt", language), "real")):
            view.addItem(label, value)
        view.setCurrentIndex(view.findData(profile["terminal_view_mode"]))
        form.addRow(translate("profile_dialog.view", language), view)
        startup = QLineEdit(profile["startup_command"], dialog)
        keep_technical_ltr(startup)
        startup.setPlaceholderText(translate("profile_dialog.startup_optional", language))
        form.addRow(translate("profile_dialog.startup", language), startup)
        model = QLineEdit(profile["ollama_model"], dialog)
        keep_technical_ltr(model)
        if profile["ollama_model"] or self.ai_features_enabled:
            form.addRow(translate("profile_dialog.model", language), model)
        else:
            model.hide()

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save |
                                   QDialogButtonBox.StandardButton.Cancel, dialog)
        buttons.button(QDialogButtonBox.StandardButton.Save).setText(translate("qc.save", language))
        buttons.button(QDialogButtonBox.StandardButton.Cancel).setText(translate("qc.cancel", language))
        layout.addWidget(buttons)
        buttons.rejected.connect(dialog.reject)
        result = {}

        def accept_profile():
            new_name = name.currentText().strip()
            if not new_name:
                localized_warning(dialog, translate("profile_dialog.name_title", language), translate("profile_dialog.name_required", language), language)
                return
            old_key = profile["name"].lower() if editing else None
            collision = any(item["name"].lower() == new_name.lower() and
                            item["name"].lower() != old_key
                            for item in normalize_profiles(self.tab_profiles))
            if collision:
                if editing:
                    localized_warning(dialog, translate("profile_dialog.name_title", language), translate("profile_dialog.name_used", language), language)
                    return
                if not localized_question(dialog, translate("profile_dialog.replace_title", language),
                        translate("profile_dialog.replace_question", language).format(name=new_name), language):
                    return
            folder = directory.text().strip().strip('"')
            if folder:
                try:
                    candidate = Path(folder).expanduser()
                    valid = candidate.is_absolute() and candidate.is_dir()
                except (OSError, RuntimeError, ValueError):
                    valid = False
                if not valid:
                    if not localized_question(dialog, translate("profile_dialog.folder_check", language),
                            translate("profile_dialog.folder_question", language), language):
                        return
                else:
                    folder = str(candidate)
            if view.currentData() == "real" and engine.currentData() != "pty":
                localized_warning(dialog, translate("profile_dialog.engine", language).rstrip(":： "), translate("profile_dialog.vt_requires", language), language)
                return
            result.update(normalize_profile({**profile,
                "name": new_name, "title": title.text().strip(),
                "working_directory": folder, "shell_type": shell.currentData(),
                "terminal_engine": engine.currentData(), "terminal_view_mode": view.currentData(),
                "startup_command": startup.text().strip(), "ollama_model": model.text().strip(),
                "client_mode": ("ollama_api" if model.text().strip() else
                                "" if profile["ollama_model"] else profile["client_mode"]),
            }))
            dialog.accept()

        buttons.accepted.connect(accept_profile)
        name.setFocus()
        name.lineEdit().selectAll()
        try:
            return result if dialog.exec() == QDialog.DialogCode.Accepted else None
        finally:
            dialog.deleteLater()

    def store_edited_profile(self, profile, *, previous_name=None):
        old_profiles = self.tab_profiles
        key = (previous_name if previous_name is not None else profile["name"]).lower()
        profiles = normalize_profiles(old_profiles)
        position = next((i for i, item in enumerate(profiles) if item["name"].lower() == key), None)
        if position is None:
            profiles.append(profile)
        else:
            profiles[position] = profile
        self.tab_profiles = profiles
        renamed_tabs = []
        old_workspaces = self.workspaces
        workspace_changed = False
        if previous_name is not None and previous_name != profile["name"]:
            for _, _, tab in self.all_terminal_tabs():
                source = str(getattr(tab, "source_profile_name", "") or "")
                if source.lower() == key:
                    renamed_tabs.append((tab, source))
                    tab.source_profile_name = profile["name"]
            self.workspaces = normalize_workspaces(old_workspaces)
            for workspace in self.workspaces:
                for item in workspace["tabs"]:
                    if item["source_profile_name"].lower() == key:
                        item["source_profile_name"] = profile["name"]
                        workspace_changed = True
        if not self.save_settings():
            self.tab_profiles = old_profiles
            self.workspaces = old_workspaces
            for tab, source in renamed_tabs:
                tab.source_profile_name = source
            return
        self.rebuild_profiles_menu()
        if workspace_changed and not self.save_persistent_workspaces():
            localized_warning(self, translate("profile_dialog.workspace_error", getattr(self, "ui_language", "de")),
                              translate("profile_dialog.workspace_update_failed", getattr(self, "ui_language", "de")),
                              getattr(self, "ui_language", "de"))
        self.show_status(translate("profile_dialog.saved", getattr(self, "ui_language", "de")).format(name=profile["name"]))

    def save_current_tab_as_profile(self):
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab):
            self.show_status(translate("profile_dialog.no_tab", getattr(self, "ui_language", "de")))
            return
        # Snapshot this tab, not a selected profile or another tab.
        profile = profile_from_tab(tab)
        live_directory = tab.live_shell_working_directory()
        if live_directory:
            profile["working_directory"] = live_directory
        edited = self.profile_editor_dialog(profile, directory_verified=bool(live_directory))
        if edited is not None:
            self.store_edited_profile(edited)

    def edit_profile_dialog(self):
        profile = self.profile_choice(translate("profiles.edit", getattr(self, "ui_language", "de")))
        if profile is not None:
            edited = self.profile_editor_dialog(profile, editing=True)
            if edited is not None:
                self.store_edited_profile(edited, previous_name=profile["name"])

    def profile_choice(self, title):
        profiles = normalize_profiles(self.tab_profiles)
        if not profiles:
            self.show_status(translate("profiles.empty", getattr(self, "ui_language", "de")))
            return None

        labels = [profile_display_label(profile, startup_label=translate("profiles.startup", getattr(self, "ui_language", "de"))) for profile in profiles]
        selected, ok = localized_text_input(
            self, title,
            translate("profile_dialog.choose", getattr(self, "ui_language", "de")),
            getattr(self, "ui_language", "de"), items=labels,
        )
        if not ok or selected not in labels:
            return None
        return profiles[labels.index(selected)]

    def open_profile_dialog(self):
        profile = self.profile_choice(translate("profile_dialog.open_title", getattr(self, "ui_language", "de")))
        if profile:
            self.open_profile_in_new_tab(profile)

    def delete_profile_dialog(self):
        profile = self.profile_choice(translate("profiles.delete", getattr(self, "ui_language", "de")))
        if not profile:
            return
        name = str(profile.get("name", "") or "").strip().lower()
        self.tab_profiles = [
            item for item in normalize_profiles(self.tab_profiles)
            if str(item.get("name", "") or "").strip().lower() != name
        ]
        self.rebuild_profiles_menu()
        self.save_settings()
        self.show_status(translate("profile_dialog.deleted", getattr(self, "ui_language", "de")).format(name=profile.get("name", "")))

    def open_profile_in_new_tab(self, profile):
        profile = normalize_profile(profile)
        shell_type = profile.get("shell_type") or self.shell_type
        title = profile.get("title") or profile.get("name") or self.shell_backend_label(shell_type)
        working_directory = profile.get("working_directory") or None

        ollama_model = str(profile.get("ollama_model", "") or "").strip()
        tab = self.new_tab(
            shell_type=shell_type,
            title=title,
            start_directory=working_directory,
            # API-Clients benoetigen die klassische Eingabe-/Ausgabeansicht.
            # Ein gespeichertes VT-Profil darf dieses Eingabefeld nicht verstecken.
            terminal_engine=("qprocess" if ollama_model and self.ai_features_enabled
                             else profile.get("terminal_engine", self.terminal_engine)),
            terminal_view_mode=("classic" if ollama_model and self.ai_features_enabled
                                else profile.get("terminal_view_mode") or self.default_terminal_view_mode),
        )
        if not isinstance(tab, TerminalTab):
            return
        tab.source_profile_name = str(profile.get("name", "") or "").strip()

        startup_command = str(profile.get("startup_command", "") or "").strip()

        if ollama_model and self.ai_features_enabled:
            tab.start_ollama_prompt_mode(ollama_model)
        elif ollama_model and not self.ai_features_enabled:
            tab.output_area.append(translate("profile_dialog.ai_disabled", getattr(self, "ui_language", "de")) + "\n")
        elif startup_command:
            if command_targets_shelldeck(startup_command):
                tab.append_system_message(
                    translate("profile_dialog.self_command", getattr(self, "ui_language", "de")).format(command=startup_command)
                )
            else:
                tab.run_text_command(startup_command)
        return tab

    def merge_workspaces_by_name(self, *workspace_lists):
        merged = []
        positions = {}
        for workspace_list in workspace_lists:
            for workspace in normalize_workspaces(workspace_list):
                name = str(workspace.get("name", "") or "").strip()
                if not name:
                    continue
                key = name.lower()
                if key in positions:
                    merged[positions[key]] = workspace
                else:
                    positions[key] = len(merged)
                    merged.append(workspace)
        return normalize_workspaces(merged)

    def load_persistent_workspaces(self):
        store_file = getattr(self, "workspace_store_file", None)
        if not store_file or not Path(store_file).exists():
            return []
        try:
            data = json.loads(Path(store_file).read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return []
        if isinstance(data, dict):
            data = data.get("workspaces", [])
        return normalize_workspaces(data)

    def save_persistent_workspaces(self):
        store_file = getattr(self, "workspace_store_file", None)
        if not store_file:
            return False
        try:
            store_file = Path(store_file)
            store_file.parent.mkdir(parents=True, exist_ok=True)
            payload = {
                "app": APP_NAME,
                "version": APP_VERSION,
                "workspaces": normalize_workspaces(self.workspaces),
            }
            tmp_file = store_file.with_suffix(store_file.suffix + ".tmp")
            tmp_file.write_text(json.dumps(payload, ensure_ascii=False, indent=4), encoding="utf-8")
            tmp_file.replace(store_file)
            return True
        except OSError as exc:
            self.show_status(translate("profile_dialog.workspace_error_detail", getattr(self, "ui_language", "de")).format(error=exc))
            return False

    def rebuild_workspaces_menu(self):
        if not hasattr(self, "workspaces_menu"):
            return

        self.workspaces_menu.clear()

        save_action = QAction(translate("workspaces.save", self.ui_language), self.workspaces_menu)
        save_action.triggered.connect(self.save_current_workspace)
        self.workspaces_menu.addAction(save_action)

        load_action = QAction(translate("workspaces.load", self.ui_language), self.workspaces_menu)
        load_action.triggered.connect(self.load_workspace_dialog)
        load_action.setEnabled(bool(self.workspaces))
        self.workspaces_menu.addAction(load_action)

        delete_action = QAction(translate("workspaces.delete", self.ui_language), self.workspaces_menu)
        delete_action.triggered.connect(self.delete_workspace_dialog)
        delete_action.setEnabled(bool(self.workspaces))
        self.workspaces_menu.addAction(delete_action)

        self.workspaces_menu.addSeparator()

        if not self.workspaces:
            empty_action = QAction(translate("workspaces.empty", self.ui_language), self.workspaces_menu)
            empty_action.setEnabled(False)
            self.workspaces_menu.addAction(empty_action)
            return

        for workspace in normalize_workspaces(self.workspaces):
            action = QAction(workspace_display_label(workspace, count_template=translate("workspaces.tab_count", self.ui_language)), self.workspaces_menu)
            action.triggered.connect(lambda checked=False, w=workspace: self.load_workspace(w))
            self.workspaces_menu.addAction(action)

    def choose_workspace_save_name(self, default_name):
        workspaces = normalize_workspaces(self.workspaces)
        names = [str(workspace.get("name", "") or "").strip() for workspace in workspaces if str(workspace.get("name", "") or "").strip()]
        if names:
            selected, ok = localized_text_input(
                self,
                translate("profile_dialog.workspace_save_title", getattr(self, "ui_language", "de")),
                translate("profile_dialog.workspace_replace_hint", getattr(self, "ui_language", "de")),
                getattr(self, "ui_language", "de"), items=names, editable=True,
            )
            if ok and str(selected or "").strip():
                return str(selected).strip()
            return ""

        name, ok = localized_text_input(
            self,
            translate("profile_dialog.workspace_save_title", getattr(self, "ui_language", "de")),
            translate("profile_dialog.workspace_name", getattr(self, "ui_language", "de")),
            getattr(self, "ui_language", "de"), text=str(default_name or "ShellDeck Workspace"),
        )
        return str(name or "").strip() if ok else ""

    def save_current_workspace(self):
        name = self.choose_workspace_save_name("ShellDeck Workspace")
        if not name:
            return

        workspace = workspace_from_tabs(
            self.collect_tab_settings(),
            name=name.strip(),
            default_start_directory=self.default_start_directory,
            selected_ollama_model=self.selected_ollama_model,
            shell_type=self.shell_type,
            terminal_engine=self.current_terminal_engine(),
            layout_mode=getattr(self, "view_layout_mode", "single"),
        )
        self.workspaces = [
            item for item in normalize_workspaces(self.workspaces)
            if str(item.get("name", "") or "").strip().lower() != workspace["name"].strip().lower()
        ]
        self.workspaces.append(workspace)
        self.active_workspace_name = workspace["name"]
        self.rebuild_workspaces_menu()
        settings_ok = self.save_settings()
        store_ok = self.save_persistent_workspaces()
        if settings_ok or store_ok:
            self.show_status(translate("profile_dialog.workspace_saved", getattr(self, "ui_language", "de")).format(name=workspace["name"]))
        else:
            self.show_status(translate("profile_dialog.workspace_volatile", getattr(self, "ui_language", "de")).format(name=workspace["name"]))

    def workspace_choice(self, title):
        workspaces = normalize_workspaces(self.workspaces)
        if not workspaces:
            self.show_status(translate("workspaces.empty", getattr(self, "ui_language", "de")))
            return None

        labels = [workspace_display_label(workspace, count_template=translate("workspaces.tab_count", getattr(self, "ui_language", "de"))) for workspace in workspaces]
        selected, ok = localized_text_input(
            self, title,
            translate("profile_dialog.workspace_choose", getattr(self, "ui_language", "de")),
            getattr(self, "ui_language", "de"), items=labels,
        )
        if not ok or selected not in labels:
            return None
        return workspaces[labels.index(selected)]

    def load_workspace_dialog(self):
        workspace = self.workspace_choice(translate("workspaces.load", getattr(self, "ui_language", "de")))
        if workspace:
            self.load_workspace(workspace)

    def delete_workspace_dialog(self):
        workspace = self.workspace_choice(translate("workspaces.delete", getattr(self, "ui_language", "de")))
        if not workspace:
            return
        name = str(workspace.get("name", "") or "").strip().lower()
        self.workspaces = [
            item for item in normalize_workspaces(self.workspaces)
            if str(item.get("name", "") or "").strip().lower() != name
        ]
        self.rebuild_workspaces_menu()
        self.save_settings()
        self.save_persistent_workspaces()
        self.show_status(translate("profile_dialog.workspace_deleted", getattr(self, "ui_language", "de")).format(name=workspace.get("name", "")))

    def clear_all_tabs_for_workspace_load(self):
        for tab_widget in self.terminal_tab_widgets():
            while tab_widget.count() > 0:
                tab = tab_widget.widget(0)
                if isinstance(tab, TerminalTab):
                    # Auch beim Workspace-Wechsel den gesamten Sitzungs-Cleanup
                    # verwenden: Timer entwerten und aboutToQuit abmelden.
                    tab._cleanup_terminal_on_exit()
                tab_widget.removeTab(0)
                if tab is not None:
                    tab.deleteLater()
        for window in list(getattr(self, "detached_windows", [])):
            window._closing_from_owner = True
            window.close()
        self.detached_windows = []
        self.active_tab_widget = self.tab_widget

    def load_workspace(self, workspace):
        if not all(tab.confirm_editor_discard() for _, _, tab in self.all_terminal_tabs()):
            return
        workspace = normalize_workspace(workspace)
        self.active_workspace_name = str(workspace.get("name", "") or "").strip()
        self.default_start_directory = workspace.get("default_start_directory", "")
        self.selected_ollama_model = workspace.get("selected_ollama_model", "")
        shell_type = self.normalize_shell_type(workspace.get("shell_type", ""))
        if shell_type and self.system_shell(shell_type):
            self.shell_type = shell_type
        self.terminal_engine = self.normalize_terminal_engine(workspace.get("terminal_engine", self.terminal_engine))

        layout_mode = str(workspace.get("layout_mode", "single") or "single")
        self.set_view_layout_mode(layout_mode if layout_mode in {"single", "horizontal", "vertical", "quad"} else "single", move_tabs=False)

        self.clear_all_tabs_for_workspace_load()

        restored = False
        for item in workspace.get("tabs", []):
            if not isinstance(item, dict):
                continue
            tab_shell = self.normalize_shell_type(item.get("shell_type", self.shell_type) or self.shell_type)
            if not self.system_shell(tab_shell):
                tab_shell = self.shell_type
            ollama_model = str(item.get("ollama_model", "") or "").strip()
            client_kind = str(item.get("client_mode_kind", "") or item.get("client_mode", "") or "").strip()
            terminal_view_mode = item.get("terminal_view_mode")
            if not terminal_view_mode:
                terminal_view_mode = (
                    "pure" if item.get("pure_terminal_mode")
                    else self.default_terminal_view_mode
                )
            if self.ai_features_enabled and (ollama_model or client_kind == "ollama_api"):
                terminal_view_mode = "classic"
            tab = self.new_tab(
                shell_type=tab_shell,
                title=str(item.get("title", "") or ""),
                start_directory=str(item.get("working_directory", "") or ""),
                command_history=item.get("command_history", []),
                restore_command=item.get("restore_command", ""),
                venv_path=item.get("venv_path", ""),
                terminal_engine=item.get("terminal_engine", self.terminal_engine),
                terminal_view_mode=terminal_view_mode,
                target_tab_widget=self.target_widget_for_saved_tab(item),
                tab_activity_enabled=item.get("tab_activity_enabled") is True,
            )
            if isinstance(tab, TerminalTab):
                if self.ai_features_enabled and (ollama_model or client_kind == "ollama_api"):
                    tab.start_ollama_prompt_mode(
                        ollama_model or self.selected_ollama_model,
                        system_prompt=str(item.get("ollama_system_prompt", "") or ""),
                    )
                else:
                    tab.schedule_restore_command(item.get("restore_command", ""))
                tab.source_profile_name = str(item.get("source_profile_name", "") or "").strip()
                if "command_task_panel_visible" in item:
                    tab.set_command_task_panel_visible(bool(item.get("command_task_panel_visible", True)), save=False)
                if "command_task_panel_expanded" in item:
                    tab.set_command_task_panel_expanded(bool(item.get("command_task_panel_expanded", False)))
                # Restoring the saved UI state must never expose the classic
                # command toolbar over a live PTY grid. The shell has its own
                # history; a new process starts with its own fresh prompt.
                tab.sync_command_task_panel_visibility()
                if item.get("pure_terminal_mode"):
                    tab.set_pure_terminal_mode(True, focus=False, save=False)
            restored = True

        if not restored:
            self.new_tab(
                shell_type=self.shell_type,
                terminal_engine=self.terminal_engine,
                terminal_view_mode=self.default_terminal_view_mode,
            )

        self.rebuild_saved_paths_menu()
        self.save_settings()
        current_tab = self.current_terminal()
        if isinstance(current_tab, TerminalTab):
            QTimer.singleShot(0, self.focus_active_terminal)
        self.show_status(translate("profile_dialog.workspace_loaded", getattr(self, "ui_language", "de")).format(name=workspace.get("name", "")))


    def _normalize_saved_path_item(self, name, path):
        clean_path = str(path or "").strip().strip('"')
        clean_name = str(name or "").strip() or Path(clean_path).name or clean_path
        return {"name": clean_name, "path": clean_path}

    def add_saved_path(self, name, path):
        item = self._normalize_saved_path_item(name, path)
        if not item["path"]:
            return
        self.saved_paths = [entry for entry in self.saved_paths if str(entry.get("path", "")) != item["path"]]
        self.saved_paths.append(item)
        self.rebuild_saved_paths_menu()
        self.save_settings()

    def save_current_path(self):
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab):
            return
        language = getattr(self, "ui_language", "de")
        current_path = tab.guess_current_directory()
        name, ok = localized_text_input(
            self, translate("paths.save", language), translate("standard.path_name", language),
            language, text=Path(current_path).name or current_path,
        )
        if ok:
            self.add_saved_path(name, current_path)

    def save_manual_path(self):
        language = getattr(self, "ui_language", "de")
        path = QFileDialog.getExistingDirectory(self, translate("standard.path_save", language), str(Path.cwd()))
        if not path:
            text, ok = localized_text_input(self, translate("paths.manual", language),
                                            translate("standard.path_value", language), language)
            if not ok or not text.strip():
                return
            path = text.strip()
        name, ok = localized_text_input(
            self, translate("standard.path_save", language), translate("standard.path_name", language),
            language, text=Path(path).name or path,
        )
        if ok:
            self.add_saved_path(name, path)

    def delete_saved_path(self):
        if not self.saved_paths:
            return
        language = getattr(self, "ui_language", "de")
        options = tuple((index, f"{item.get('name', item.get('path', ''))} — {item.get('path', '')}")
                        for index, item in enumerate(self.saved_paths))
        selected, ok = localized_choice_input(
            self, translate("paths.delete", language), translate("standard.path_choose", language),
            options, 0, language,
        )
        if ok and isinstance(selected, int) and 0 <= selected < len(self.saved_paths):
            self.saved_paths.pop(selected)
            self.rebuild_saved_paths_menu()
            self.save_settings()

    def path_for_shell(self, path, shell_type):
        text = str(path or "").strip()
        match = re.match(r"^([A-Za-z]):[\\/](.*)$", text)
        if sys.platform == "win32" and match:
            drive = match.group(1).lower()
            rest = match.group(2).replace("\\", "/")
            lower_shell = str(shell_type or "").lower()
            if lower_shell == "wsl":
                return f"/mnt/{drive}/{rest}"
            if lower_shell in ("git_bash", "bash", "zsh", "fish", "sh"):
                return f"/{drive}/{rest}"
        return text

    def quote_path_for_shell(self, path):
        return '"' + str(path).replace('"', '\"') + '"'

    def cd_command_for_path(self, path, shell_type):
        shell_path = self.path_for_shell(path, shell_type)
        return f"cd {self.quote_path_for_shell(shell_path)}"

    def open_saved_path(self, path):
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab):
            tab = self.new_tab()
        tab.current_working_directory = str(path).strip().strip('"') or tab.current_working_directory
        tab.run_text_command(self.cd_command_for_path(path, tab.shell_type))

    def open_saved_path_in_new_tab(self, path, shell_type=None):
        clean_path = str(path or "").strip().strip('"')
        tab = self.new_tab(
            shell_type=shell_type or self.normalize_personal_defaults()["shell_type"],
            title=Path(clean_path).name or clean_path or None,
            start_directory=clean_path,
        )
        if isinstance(tab, TerminalTab):
            tab.current_working_directory = clean_path or tab.current_working_directory
            tab.input_line.setFocus()

    def set_default_start_directory(self, path):
        clean_path = str(path or "").strip().strip('"')
        if not clean_path:
            return
        self.default_start_directory = clean_path
        self.rebuild_saved_paths_menu()
        self.save_settings()
        self.statusBar().showMessage(translate("settings_dialog.folder_set", getattr(self, "ui_language", "de")).format(path=clean_path))

    def clear_default_start_directory(self):
        self.default_start_directory = ""
        self.rebuild_saved_paths_menu()
        self.save_settings()
        self.statusBar().showMessage(translate("settings_dialog.folder_reset", getattr(self, "ui_language", "de")))

    def update_current_tab_directory(self):
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab):
            return
        directory = tab.refresh_current_working_directory()
        self.statusBar().showMessage(translate("status.folder_saved", getattr(self, "ui_language", "de")).format(path=directory))
        self.save_settings()
        self.refresh_quick_commands()

    def current_terminal(self):
        active = getattr(self, "active_tab_widget", None)
        widget = active.currentWidget() if active is not None else None
        if isinstance(widget, TerminalTab):
            return widget
        widget = self.tab_widget.currentWidget() if hasattr(self, "tab_widget") else None
        return widget if isinstance(widget, TerminalTab) else None

    def close_current_tab(self):
        active = getattr(self, "active_tab_widget", None) or self.tab_widget
        self.close_tab(active.currentIndex(), active)

    def close_tab(self, index, tab_widget=None):
        tab_widget = tab_widget or getattr(self, "active_tab_widget", None) or self.tab_widget
        if index < 0 or index >= tab_widget.count():
            return
        tab = tab_widget.widget(index)
        if isinstance(tab, TerminalTab):
            if not tab.confirm_editor_discard():
                return
            # Ein blosses stop_process() markiert den Tab nicht als geschlossen.
            # Verzoegerte Qt-Timer koennten sonst noch darauf zugreifen.
            tab._cleanup_terminal_on_exit()
        tab_widget.removeTab(index)
        if tab is not None:
            tab.deleteLater()
        self.cleanup_empty_detached_windows()
        if self.total_terminal_tab_count() == 0:
            self.new_tab(target_tab_widget=self.tab_widget)
        elif tab_widget.count() == 0 and self.active_tab_widget is tab_widget:
            self.active_tab_widget = self.tab_widget

    def open_tab_command_editor(self, tab_widget, tab):
        if tab_widget.indexOf(tab) >= 0:
            tab_widget.setCurrentWidget(tab)
            self.active_tab_widget = tab_widget
            tab.open_command_editor()

    def show_tab_context_menu(self, pos, tab_widget=None):
        tab_widget = tab_widget or getattr(self, "active_tab_widget", None) or self.tab_widget
        self.active_tab_widget = tab_widget
        menu = QMenu(self)
        language = self.ui_language
        clicked_index = tab_widget.tabBar().tabAt(pos)
        clicked_tab = tab_widget.widget(clicked_index) if clicked_index >= 0 else None
        if isinstance(clicked_tab, TerminalTab):
            menu.addAction(translate("editor.title", language),
                           lambda: self.open_tab_command_editor(tab_widget, clicked_tab))
            monitor = getattr(self, "tab_monitor", None)
            if monitor is not None:
                monitor.add_activity_action(menu, clicked_tab)
            menu.addSeparator()
        new_tab_action = QAction(translate("file.new", language), menu)
        new_tab_action.triggered.connect(self.new_tab)
        menu.addAction(new_tab_action)

        duplicate_tab_action = QAction(translate("file.duplicate", language), menu)
        duplicate_tab_action.triggered.connect(self.duplicate_current_tab)
        menu.addAction(duplicate_tab_action)

        rename_tab_action = QAction(translate("file.rename", language), menu)
        rename_tab_action.triggered.connect(self.rename_current_tab)
        menu.addAction(rename_tab_action)

        update_directory_action = QAction(translate("context.tab_folder", language), menu)
        update_directory_action.triggered.connect(self.update_current_tab_directory)
        menu.addAction(update_directory_action)

        move_menu = menu.addMenu(translate("view.move", language))
        for pane in self.view_mode_pane_order():
            label = translate("view." + pane, language)
            action = QAction(label, move_menu)
            action.triggered.connect(lambda checked=False, p=pane: self.move_current_tab_to_pane(p))
            move_menu.addAction(action)
        move_menu.addSeparator()
        for key, pane in (
            ("view.horizontal_target", "right"),
            ("view.vertical_target", "bottom"),
            ("view.grid_target", "top_right"),
            ("view.grid_target", "bottom_left"),
            ("view.grid_target", "bottom_right"),
        ):
            label = translate(key, language).format(position=translate("view." + pane, language))
            action = QAction(label, move_menu)
            action.triggered.connect(lambda checked=False, p=pane: self.move_current_tab_to_pane(p))
            move_menu.addAction(action)

        move_split_action = QAction(translate("view.next", language), menu)
        move_split_action.triggered.connect(self.move_current_tab_to_other_view)
        menu.addAction(move_split_action)

        menu.addSeparator()
        if self.is_detached_tab_widget(tab_widget):
            reattach_action = QAction(translate("view.reattach", language), menu)
            reattach_action.triggered.connect(self.reattach_current_tab)
            menu.addAction(reattach_action)
        else:
            detach_action = QAction(translate("view.detach", language), menu)
            detach_action.triggered.connect(self.detach_current_tab)
            menu.addAction(detach_action)

        close_tab_action = QAction(translate("file.close", language), menu)
        close_tab_action.triggered.connect(self.close_current_tab)
        menu.addAction(close_tab_action)
        try:
            menu.exec(tab_widget.tabBar().mapToGlobal(pos))
        finally:
            menu.deleteLater()

    def current_tab_changed(self, index, tab_widget=None):
        QTimer.singleShot(0, self.refresh_quick_commands)
        if tab_widget is not None and index >= 0:
            self.active_tab_widget = tab_widget
        tab = self.current_terminal()
        if tab is not None:
            self.update_terminal_engine_ui()
            self.update_qprocess_bash_ui()
            engine_label = self.terminal_engine_label_for_tab(tab)
            QTimer.singleShot(0, self.focus_active_terminal)
            self.statusBar().showMessage(translate("status.backend", getattr(self, "ui_language", "de")).format(backend=self.shell_backend_label(tab.shell_type), engine=engine_label))

    def search_current_output(self):
        tab = self.current_terminal()
        if isinstance(tab, TerminalTab):
            tab.show_output_search_dialog()

    def find_next_current_output(self):
        tab = self.current_terminal()
        if isinstance(tab, TerminalTab):
            tab.find_output_text(backward=False)

    def find_previous_current_output(self):
        tab = self.current_terminal()
        if isinstance(tab, TerminalTab):
            tab.find_output_text(backward=True)

    def clear_current_output(self):
        tab = self.current_terminal()
        if isinstance(tab, TerminalTab):
            tab.clear_terminal_output()
            self.show_status(translate("status.output_cleared", getattr(self, "ui_language", "de")))

    def open_current_command_editor(self):
        tab = self.current_terminal()
        if isinstance(tab, TerminalTab):
            tab.open_command_editor()

    def update_view_menu_state(self):
        dock = getattr(self, "quick_commands_dock", None)
        if dock is not None:
            self.quick_commands_action.setChecked(dock.isVisible())
            self.quick_commands_pin_action.setChecked(dock._pinned)
            self.quick_commands_left_action.setChecked(self.quick_commands_data.get("side") == "left")
            self.quick_commands_right_action.setChecked(self.quick_commands_data.get("side") == "right")
            self.quick_commands_top_action.setChecked(self.quick_commands_data.get("side") == "top")
            self.quick_commands_bottom_action.setChecked(self.quick_commands_data.get("side") == "bottom")
            self.quick_commands_compact_action.setChecked(dock._compact)
        tab = self.current_terminal()
        is_terminal = isinstance(tab, TerminalTab)
        classic_history = bool(is_terminal and not tab.process_uses_pty_engine())
        if hasattr(self, "command_editor_action"):
            self.command_editor_action.setEnabled(is_terminal)
        if hasattr(self, "command_task_panel_action"):
            self.command_task_panel_action.setEnabled(classic_history)
            self.command_task_panel_action.setChecked(bool(classic_history and getattr(tab, "command_task_panel_visible", True)))
        if hasattr(self, "command_task_expand_action"):
            self.command_task_expand_action.setEnabled(classic_history and bool(getattr(tab, "command_task_panel_visible", True)))
            self.command_task_expand_action.setChecked(bool(classic_history and getattr(tab, "command_task_panel_expanded", False)))
        if hasattr(self, "pure_terminal_view_action"):
            self.pure_terminal_view_action.setEnabled(is_terminal and not getattr(tab, "real_terminal_active", False))
            self.pure_terminal_view_action.setChecked(bool(is_terminal and tab.inline_mode_active()))
        if hasattr(self, "real_terminal_view_action"):
            available = is_terminal and tab.real_terminal_available()
            self.real_terminal_view_action.setEnabled(bool(available))
            self.real_terminal_view_action.setChecked(bool(is_terminal and getattr(tab, "real_terminal_active", False)))

    def set_current_command_task_panel_visible(self, checked):
        tab = self.current_terminal()
        if isinstance(tab, TerminalTab) and not tab.process_uses_pty_engine():
            tab.set_command_task_panel_visible(bool(checked))
            self.show_status(translate("status.recent_shown", getattr(self, "ui_language", "de")) if checked else translate("status.recent_hidden", getattr(self, "ui_language", "de")))
            self.update_view_menu_state()

    def set_current_command_task_panel_expanded(self, checked):
        tab = self.current_terminal()
        if isinstance(tab, TerminalTab) and not tab.process_uses_pty_engine():
            if checked and not bool(getattr(tab, "command_task_panel_visible", True)):
                tab.set_command_task_panel_visible(True)
            tab.set_command_task_panel_expanded(bool(checked))
            self.show_status(translate("status.recent_expanded", getattr(self, "ui_language", "de")) if checked else translate("status.recent_collapsed", getattr(self, "ui_language", "de")))
            self.update_view_menu_state()
            self.save_settings()

    def set_current_real_terminal_mode(self, checked):
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab):
            return
        if not checked and getattr(tab, "real_terminal_active", False):
            # Der Benutzer will trotz aktivem Vordergrundjob wieder klassisch
            # arbeiten. Automatik darf diese Entscheidung nicht ueberschreiben.
            tab.suppress_auto_vt_for_current_program()
        ok = tab.set_real_terminal_mode(bool(checked))
        if not ok:
            self.show_status(translate("status.vt_requires", getattr(self, "ui_language", "de")))
        elif bool(checked):
            self.show_status(translate("status.vt_active", getattr(self, "ui_language", "de")))
        else:
            self.show_status(translate("status.classic_active", getattr(self, "ui_language", "de")))
        self.update_view_menu_state()
        self.save_settings()

    def set_current_pure_terminal_mode(self, checked):
        tab = self.current_terminal()
        if isinstance(tab, TerminalTab):
            tab.set_pure_terminal_mode(bool(checked))
            if tab.inline_mode_active():
                self.show_status(translate("status.pure_active", getattr(self, "ui_language", "de")))
            else:
                self.show_status(translate("status.separate_active", getattr(self, "ui_language", "de")))
            self.update_view_menu_state()

    def toggle_current_pure_terminal_mode(self):
        tab = self.current_terminal()
        if isinstance(tab, TerminalTab):
            tab.toggle_pure_terminal_mode()
            if tab.inline_mode_active():
                self.show_status(translate("status.pure_active", getattr(self, "ui_language", "de")))
            else:
                self.show_status(translate("status.separate_active", getattr(self, "ui_language", "de")))
            self.update_view_menu_state()

    def command_palette_entries(self):
        language = self.ui_language
        entries = [
            (translate("file.new", language), self.new_tab),
            (translate("standard.shell_title", language), self.select_shell),
            (translate("classic.search", language), self.search_current_output),
            (translate("classic.next", language), self.find_next_current_output),
            (translate("classic.previous", language), self.find_previous_current_output),
            (translate("classic.clear", language), self.clear_current_output),
            (translate("classic.pure", language), self.toggle_current_pure_terminal_mode),
            (translate("vt.save_output", language), self.save_current_output),
            (translate("file.attach", language), self.attach_file_to_current_prompt),
            (translate("settings.theme", language), self.show_theme_dialog),
            (translate("help.open", language), self.show_help_dialog),
            (translate("profiles.save", language), self.save_current_tab_as_profile),
            (translate("profiles.open", language), self.open_profile_dialog),
            (translate("profiles.delete", language), self.delete_profile_dialog),
            (translate("workspaces.save", language), self.save_current_workspace),
            (translate("workspaces.load", language), self.load_workspace_dialog),
            (translate("workspaces.delete", language), self.delete_workspace_dialog),
        ]

        entries.append((translate("view.quick", language), self.show_quick_commands_manager))
        for quick_item in self.quick_commands_data["commands"]:
            label = quick_item.get("name") or translate("qc.noun", language)
            entries.append((translate("qc.noun", language) + ": " + label,
                            lambda cid=quick_item["id"]: self.run_quick_command(cid)))

        if self.ai_features_enabled:
            entries.extend([
                (translate("ai.new", language), self.new_ollama_chat_tab),
                (translate("ai.model", language), self.select_ollama_model),
                (translate("ai.clear_chat", language), self.clear_current_ollama_chat),
                (translate("ai.clear_context", language), self.clear_current_ollama_context),
                (translate("ai.system", language), self.set_current_ollama_system_prompt),
                (translate("ai.stop", language), self.stop_current_ollama_response),
                (translate("ai.markdown", language), self.save_current_ollama_chat_markdown),
                (translate("classic.copy_code", language), self.copy_last_ollama_code_block),
            ])

        for backend in self.available_shell_backends():
            shell_id = str(backend.get("id", "") or "")
            label = str(backend.get("label", "") or self.shell_backend_label(shell_id))
            entries.append((translate("file.new", language) + ": " + label, lambda s=shell_id: self.new_tab_with_backend(s)))

        for item in self.saved_paths:
            if not isinstance(item, dict):
                continue
            name = str(item.get("name", "") or item.get("path", "") or "").strip()
            path = str(item.get("path", "") or "").strip()
            if not path:
                continue
            entries.append((translate("paths.open_current", language) + ": " + name, lambda p=path: self.open_saved_path(p)))
            entries.append((translate("paths.open_new", language) + ": " + name, lambda p=path: self.open_saved_path_in_new_tab(p)))

        for profile in normalize_profiles(self.tab_profiles):
            label = profile_display_label(profile, startup_label=translate("profiles.startup", language))
            entries.append((translate("profile_dialog.open_title", language) + ": " + label, lambda p=profile: self.open_profile_in_new_tab(p)))

        for workspace in normalize_workspaces(self.workspaces):
            label = workspace_display_label(workspace, count_template=translate("workspaces.tab_count", language))
            entries.append((translate("workspaces.load", language) + ": " + label, lambda w=workspace: self.load_workspace(w)))

        return entries

    def show_command_palette(self):
        language = self.ui_language
        entries = self.command_palette_entries()
        if not entries:
            self.show_status(translate("palette.empty", language))
            return

        dialog = QDialog(self)
        dialog.setWindowTitle(translate("vt.palette", language))
        dialog.resize(620, 460)
        layout = QVBoxLayout(dialog)

        search = QLineEdit(dialog)
        search.setPlaceholderText(translate("palette.search", language))
        layout.addWidget(search)

        list_widget = QListWidget(dialog)
        layout.addWidget(list_widget)

        def refill():
            query = search.text().strip().lower()
            list_widget.clear()
            for label, callback in entries:
                if query and query not in label.lower():
                    continue
                item = QListWidgetItem(label)
                item.setData(Qt.ItemDataRole.UserRole, callback)
                list_widget.addItem(item)
            if list_widget.count() > 0:
                list_widget.setCurrentRow(0)

        def run_current():
            item = list_widget.currentItem()
            if item is None:
                return
            callback = item.data(Qt.ItemDataRole.UserRole)
            dialog.accept()
            if callable(callback):
                callback()

        search.textChanged.connect(refill)
        search.returnPressed.connect(run_current)
        list_widget.itemActivated.connect(lambda item: run_current())

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel, dialog)
        localize_dialog_buttons(dialog, language)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)

        refill()
        search.setFocus()
        dialog.exec()

    def attach_file_to_current_prompt(self):
        language = getattr(self, "ui_language", "de")
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab):
            self.show_status(translate("profile_dialog.no_tab", language))
            return

        path, _ = QFileDialog.getOpenFileName(
            self,
            translate("file.attach", language),
            tab.refresh_current_working_directory() or str(Path.cwd()),
            translate("terminal_ui.text_files", language) + " (*.txt *.md *.py *.pyw *.json *.csv *.log *.sql *.xml *.html *.css *.js *.ts *.yaml *.yml *.toml *.ini *.bat *.cmd *.ps1 *.sh);;" + translate("terminal_ui.all_files", language) + " (*)",
        )
        if not path:
            return

        try:
            file_context = read_text_file_context(path, ui_language=language)
        except Exception as exc:
            self.show_status(translate("terminal_ui.attach_error", language).format(error=exc))
            return

        current_prompt = tab.input_line.toPlainText()
        combined_prompt = append_file_context_to_prompt(current_prompt, file_context)
        tab.input_line.setPlainText(combined_prompt)
        tab.input_line.moveCursor(QTextCursor.MoveOperation.Start)
        if not str(current_prompt or "").strip():
            tab.input_line.setPlaceholderText(translate("terminal_ui.attach_question", language))
        tab.input_line.setFocus()
        self.show_status(translate("terminal_ui.attached", language).format(name=file_context.get("name", path)))

    def stop_process(self):
        tab = self.current_terminal()
        if tab is not None:
            tab.stop_process(fast=True)

    def interrupt_current_command(self):
        tab = self.current_terminal()
        if tab is not None:
            tab.interrupt_current_command()

    def execute_command(self):
        tab = self.current_terminal()
        if tab is not None:
            tab.execute_command()

    def restart_shell(self, only_current=False):
        if only_current:
            tab = self.current_terminal()
            if isinstance(tab, TerminalTab):
                tab.restart_shell()
            return
        for _, _, tab in self.all_terminal_tabs():
            tab.restart_shell()

    def select_shell(self):
        options = self.available_shell_backends()
        if not options:
            return
        language = getattr(self, "ui_language", "de")
        choices = tuple((item["id"], item["label"]) for item in options)
        ids = [item["id"] for item in options]
        current_tab = self.current_terminal()
        current_shell = current_tab.shell_type if isinstance(current_tab, TerminalTab) else self.shell_type
        selected, ok = localized_choice_input(
            self, translate("standard.shell_title", language), translate("standard.shell_prompt", language),
            choices, current_shell if current_shell in ids else ids[0], language,
        )
        if ok and selected in ids:
            selected_shell = self.normalize_shell_type(selected)
            self.shell_type = selected_shell
            if isinstance(current_tab, TerminalTab):
                current_tab.shell_type = selected_shell
                current_tab.custom_title = ""
                current_tab.restart_shell()
            self.save_settings()

    def rename_current_tab(self):
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab):
            return
        language = getattr(self, "ui_language", "de")
        text, ok = localized_text_input(
            self, translate("file.rename", language), translate("standard.tab_name", language),
            language, text=tab.custom_title or tab.title,
        )
        if ok:
            tab.custom_title = text.strip()
            tab.title = tab.custom_title or self.shell_backend_label(tab.shell_type)
            self.update_tab_title(tab)
            self.save_settings()

    def duplicate_current_tab(self):
        tab = self.current_terminal()
        if isinstance(tab, TerminalTab):
            title = f"{tab.custom_title or self.shell_backend_label(tab.shell_type)} Kopie"
            source_widget, _ = self.tab_widget_for_tab(tab)
            self.new_tab(
                shell_type=tab.shell_type,
                title=title,
                start_directory=tab.refresh_current_working_directory(),
                command_history=list(tab.command_history),
                restore_command=tab.current_restore_command(),
                venv_path=tab.current_venv_path(),
                terminal_engine=tab.actual_terminal_engine(),
                terminal_view_mode=self.terminal_view_mode_for_tab(tab),
                target_tab_widget=source_widget if source_widget is not None else self.active_tab_widget,
            )

    def restore_tabs_from_settings(self):
        from shelldeck_vt_startup_capture_274 import (
            requested_startup_trace_tab_index,
        )
        capture_index = requested_startup_trace_tab_index()
        captured_tab = None
        restored = False
        for restore_index, item in enumerate(getattr(self, "saved_tabs", [])):
            if not isinstance(item, dict):
                continue
            shell_type = self.normalize_shell_type(item.get("shell_type", self.shell_type) or self.shell_type)
            if not self.system_shell(shell_type):
                shell_type = self.shell_type
            title = str(item.get("title", "") or "")
            working_directory = str(item.get("working_directory", "") or "")
            ollama_model = str(item.get("ollama_model", "") or "").strip()
            client_kind = str(item.get("client_mode_kind", "") or item.get("client_mode", "") or "").strip()
            terminal_view_mode = item.get("terminal_view_mode")
            if not terminal_view_mode:
                terminal_view_mode = (
                    "pure" if item.get("pure_terminal_mode")
                    else self.default_terminal_view_mode
                )
            if self.ai_features_enabled and (ollama_model or client_kind == "ollama_api"):
                terminal_view_mode = "classic"
            tab = self.new_tab(
                shell_type=shell_type,
                title=title,
                start_directory=working_directory,
                command_history=item.get("command_history", []),
                restore_command=item.get("restore_command", ""),
                venv_path=item.get("venv_path", ""),
                terminal_engine=item.get("terminal_engine", self.terminal_engine),
                terminal_view_mode=terminal_view_mode,
                target_tab_widget=self.target_widget_for_saved_tab(item),
                tab_activity_enabled=item.get("tab_activity_enabled") is True,
                startup_capture=(restore_index == capture_index),
            )
            if (isinstance(tab, TerminalTab) and
                    zoom_preferences(getattr(self, "terminal_zoom_preferences", None))["persist"]):
                tab.restore_terminal_zoom(item.get("terminal_zoom_size"))
            if restore_index == capture_index:
                captured_tab = tab
            if isinstance(tab, TerminalTab):
                if self.ai_features_enabled and (ollama_model or client_kind == "ollama_api"):
                    tab.start_ollama_prompt_mode(
                        ollama_model or self.selected_ollama_model,
                        system_prompt=str(item.get("ollama_system_prompt", "") or ""),
                    )
                else:
                    tab.schedule_restore_command(item.get("restore_command", ""))
                tab.source_profile_name = str(item.get("source_profile_name", "") or "").strip()
                if "command_task_panel_visible" in item:
                    tab.set_command_task_panel_visible(bool(item.get("command_task_panel_visible", True)), save=False)
                if "command_task_panel_expanded" in item:
                    tab.set_command_task_panel_expanded(bool(item.get("command_task_panel_expanded", False)))
                if item.get("pure_terminal_mode") and not getattr(tab, "real_terminal_active", False):
                    tab.set_pure_terminal_mode(True, focus=False, save=False)
            restored = True
        if not restored:
            self.new_tab(startup_capture=(capture_index == 0))
        # The last restored tab otherwise steals focus from the recorded tab.
        if captured_tab is not None:
            pane, position = self.tab_widget_for_tab(captured_tab)
            if pane is not None and position >= 0:
                pane.setCurrentIndex(position)
                self.active_tab_widget = pane
        # The diagnostic flag is a one-shot permission, never inherited by
        # newly launched user processes or tabs.
        from shelldeck_vt_startup_capture_274 import (
            STARTUP_TRACE_ENV, STARTUP_TRACE_TARGET_ENV,
        )
        os.environ.pop(STARTUP_TRACE_TARGET_ENV, None)
        os.environ.pop(STARTUP_TRACE_ENV, None)
        if capture_index is not None:
            grid = getattr(captured_tab, "terminal_grid", None)
            if not bool(getattr(grid, "_vt_trace_start_snapshot", None)):
                QTimer.singleShot(0, lambda: localized_warning(
                    self, translate("diag.startup_missing", self.ui_language),
                    translate("diag.startup_missing_body", self.ui_language), self.ui_language,
                ))

    def tab_settings_item(self, tab, tab_widget, detached_window=None):
        item = {
            "shell_type": tab.shell_type,
            "terminal_engine": tab.actual_terminal_engine(),
            "tab_activity_enabled": getattr(tab, "_tab_activity_enabled", False) is True,
            "title": tab.custom_title,
            "working_directory": str(getattr(tab, "current_working_directory", "") or tab.refresh_current_working_directory()),
            "command_history": list(tab.command_history)[-self.max_history_size:],
            "restore_command": tab.current_restore_command(),
            "venv_path": tab.current_venv_path(),
            "view_pane": self.logical_pane_for_widget(tab_widget),
            "command_task_panel_visible": bool(getattr(tab, "command_task_panel_visible", True)),
            "command_task_panel_expanded": bool(getattr(tab, "command_task_panel_expanded", False)),
            "pure_terminal_mode": bool(getattr(tab, "pure_terminal_mode", False)),
            "terminal_view_mode": self.terminal_view_mode_for_tab(tab),
            "source_profile_name": str(getattr(tab, "source_profile_name", "") or "").strip(),
        }
        if zoom_preferences(getattr(self, "terminal_zoom_preferences", None))["persist"]:
            item["terminal_zoom_size"] = tab.terminal_zoom_size()
        if detached_window is not None:
            item["view_pane"] = "detached"
            item["detached_window"] = str(getattr(detached_window, "window_id", "") or "detached-1")
            item["detached_title"] = str(detached_window.windowTitle() or "Entkoppelte Tabs")
        if tab.client_mode_kind == "ollama_api" and tab.ollama_model:
            item.update({
                "client_mode_kind": "ollama_api",
                "ollama_model": tab.ollama_model,
                "ollama_system_prompt": tab.ollama_system_prompt,
            })
        return item

    def collect_tab_settings(self):
        tabs = []
        if not hasattr(self, "tab_widget"):
            return tabs
        for tab_widget in self.main_terminal_tab_widgets():
            for index in range(tab_widget.count()):
                tab = tab_widget.widget(index)
                if isinstance(tab, TerminalTab):
                    tabs.append(self.tab_settings_item(tab, tab_widget))
        for window in list(getattr(self, "detached_windows", [])):
            tab_widget = getattr(window, "tab_widget", None)
            if tab_widget is None:
                continue
            for index in range(tab_widget.count()):
                tab = tab_widget.widget(index)
                if isinstance(tab, TerminalTab):
                    tabs.append(self.tab_settings_item(tab, tab_widget, detached_window=window))
        return tabs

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

    def _command_version_text(self, executable, args):
        try:
            result = subprocess.run(
                [executable, *args],
                capture_output=True,
                timeout=2,
            )
        except Exception:
            return ""

        raw = result.stdout or result.stderr or b""
        if not raw:
            return ""

        for encoding in ("utf-8-sig", "utf-16", "utf-16-le", "cp850", "cp1252"):
            try:
                text = raw.decode(encoding, errors="replace")
                break
            except Exception:
                text = ""

        text = text.replace("\x00", "").strip()
        if not text:
            return ""

        return text.splitlines()[0].strip()

    def default_shell_type(self):
        """Return the best platform default shell backend for new tabs.

        On Linux, ShellDeck should prefer Bash when it is available. The
        previous Windows-oriented default of ``cmd`` could fall back to sh on
        Linux and then persisted tabs restored ``source .venv/bin/activate``
        in /bin/sh, where ``source`` does not exist.
        """
        if sys.platform != "win32":
            if shutil.which("bash"):
                return "bash"
            if shutil.which("sh"):
                return "sh"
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
        # POSIX shells do not all support ``source``. Dot-sourcing works in
        # bash, zsh and /bin/sh, so old saved restore commands remain usable.
        return re.sub(r"^\s*source\s+", ". ", text, count=1)

    def available_shell_backends(self):
        options = []

        def add(shell_id, label, executable=None, args=None):
            executable = executable or self.system_shell(shell_id)
            if not executable:
                return

            # Versionen werden nur noch genutzt, wenn ausdrücklich gewünscht.
            # Für PowerShell/WSL vermeiden wir bewusst Versionsausgaben,
            # weil Windows je nach Umgebung kaputte Kodierungen liefern kann.
            version = ""
            if args is not None:
                version = self._command_version_text(executable, args)

            full_label = f"{label} — {version}" if version else label
            if shell_id not in [item["id"] for item in options]:
                options.append({
                    "id": shell_id,
                    "label": full_label,
                    "executable": executable,
                })

        shelldeck_shell = find_shelldeck_shell_executable()
        if shelldeck_shell:
            add("shelldeck", "ShellDeck Shell", shelldeck_shell, None)

        if sys.platform == "win32":
            if shutil.which("powershell.exe"):
                add("powershell", "PowerShell", "powershell.exe", None)

            if shutil.which("pwsh.exe"):
                add("pwsh", "PowerShell 7", "pwsh.exe", None)

            if shutil.which("cmd.exe"):
                add("cmd", "CMD", "cmd.exe", None)

            git_bash = self.find_git_bash()
            if git_bash:
                add("git_bash", "Git Bash", git_bash, None)

            if shutil.which("wsl.exe"):
                add("wsl", "WSL", "wsl.exe", None)

        else:
            for shell_id, label in (
                ("bash", "Bash"),
                ("zsh", "Z Shell"),
                ("fish", "Fish"),
                ("sh", "sh"),
            ):
                executable = shutil.which(shell_id)
                if executable:
                    add(shell_id, label, executable, None)

        if not options:
            fallback = self.default_shell_type()
            options.append({
                "id": fallback,
                "label": self.shell_backend_label(fallback),
                "executable": self.system_shell(fallback) or fallback,
            })

        return options

    def shell_backend_label(self, shell_name=None) -> str:
        name = str(shell_name or self.shell_type or "Terminal").strip()
        lower = name.lower()
        if lower == "shelldeck":
            return "ShellDeck Shell"
        if lower in ("powershell", "powershell.exe"):
            return "PowerShell"
        if lower in ("pwsh", "pwsh.exe"):
            return "PowerShell 7"
        if lower in ("cmd", "cmd.exe"):
            return "CMD"
        if lower in ("git_bash", "git bash"):
            return "Git Bash"
        if lower in ("bash", "bash.exe"):
            return "Bash"
        if lower in ("zsh",):
            return "Z Shell"
        if lower in ("fish",):
            return "Fish"
        if lower in ("wsl", "wsl.exe"):
            return "WSL"
        if lower in ("sh",):
            return "sh"
        return name or "Terminal"

    def shell_backend_icon(self, shell_type=None) -> str:
        lower = str(shell_type or self.shell_type or "").lower()
        return {
            "powershell": "⚡",
            "pwsh": "⚡",
            "cmd": "▣",
            "git_bash": "🟧",
            "wsl": "🐧",
            "bash": "🐚",
            "zsh": "🐚",
            "fish": "🐟",
            "sh": "🐚",
            "shelldeck": "⌘",
        }.get(lower, "▸")

    def shell_backend_color(self, shell_type=None) -> str:
        lower = str(shell_type or self.shell_type or "").lower()
        return {
            "powershell": "#7DD3FC",
            "pwsh": "#60A5FA",
            "cmd": "#D1D5DB",
            "git_bash": "#F59E0B",
            "wsl": "#86EFAC",
            "bash": "#34D399",
            "zsh": "#C084FC",
            "fish": "#67E8F9",
            "sh": "#A3A3A3",
            "shelldeck": "#A78BFA",
        }.get(lower, "#FFFFFF")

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

    def current_terminal_engine(self):
        tab = self.current_terminal() if hasattr(self, "tab_widget") else None
        if isinstance(tab, TerminalTab):
            return tab.actual_terminal_engine()
        return self.normalize_terminal_engine(getattr(self, "terminal_engine", "auto"))

    def terminal_engine_label_for_tab(self, tab=None):
        if isinstance(tab, TerminalTab):
            return self.terminal_engine_label(tab.actual_terminal_engine())
        return self.terminal_engine_label(self.current_terminal_engine())

    def should_use_pty_backend(self, shell_type=None, engine=None):
        selected = self.normalize_terminal_engine(engine or getattr(self, "terminal_engine", "auto"))
        if selected == "qprocess":
            return False
        message = PtyTerminalProcess.availability_message(getattr(self, "ui_language", "de"))
        if message:
            if selected == "pty":
                QTimer.singleShot(0, lambda m=message: self.show_status(translate("status.pty_inactive", getattr(self, "ui_language", "de")).format(detail=m)))
            return False
        return True

    def select_terminal_engine(self):
        language = getattr(self, "ui_language", "de")
        options = (
            ("auto", translate("toolbar.engine_auto", language)),
            ("qprocess", translate("toolbar.engine_qprocess", language)),
            ("pty", translate("toolbar.engine_pty", language)),
        )
        current_tab = self.current_terminal()
        current_engine = self.normalize_terminal_engine(
            getattr(current_tab, "terminal_engine", self.terminal_engine)
        )
        new_engine, ok = localized_choice_input(
            self, translate("settings_dialog.engine", language), translate("standard.engine_prompt", language),
            options, current_engine, language,
        )
        if not ok or new_engine not in {identifier for identifier, _ in options}:
            return
        self.set_terminal_engine(
            new_engine, show_message=True, save=True,
            user_choice=(new_engine != "auto"),
        )

    def install_missing_backend_package(self):
        language = self.ui_language
        active_process = getattr(self, "_backend_install_process", None)
        if active_process is not None and active_process.state() != QProcess.ProcessState.NotRunning:
            dialog = getattr(self, "_backend_install_dialog", None)
            if dialog is not None:
                dialog.show()
                dialog.raise_()
                dialog.activateWindow()
            self.show_status(translate("backend.running", language))
            return

        packages = missing_backend_packages()
        if not packages:
            self.show_status(translate("backend.available", language))
            return
        from shelldeck_i18n_backend_ui import backend_package_text
        options = [(item.package_id, " – ".join(backend_package_text(item, language)))
                   for item in packages]
        choice, ok = localized_choice_input(
            self, translate("backend.title", language), translate("backend.choose", language),
            options, options[0][0], language,
        )
        if not ok or choice not in {item.package_id for item in packages}:
            return
        package = next(item for item in packages if item.package_id == choice)
        package_label, reason = backend_package_text(package, language)

        dialog = QDialog(self)
        dialog.setWindowTitle(translate("backend.installing", language).format(package=package_label))
        dialog.setMinimumWidth(560)
        layout = QVBoxLayout(dialog)

        status_label = QLabel(translate("backend.installing", language).format(package=package_label), dialog)
        status_label.setWordWrap(True)
        layout.addWidget(status_label)

        detail_label = QLabel(
            translate("backend.detail", language).format(reason=reason),
            dialog,
        )
        detail_label.setWordWrap(True)
        layout.addWidget(detail_label)

        progress_bar = QProgressBar(dialog)
        progress_bar.setRange(0, 0)
        progress_bar.setTextVisible(True)
        progress_bar.setFormat(translate("backend.progress", language))
        layout.addWidget(progress_bar)

        output_view = QPlainTextEdit(dialog)
        keep_technical_ltr(output_view)
        output_view.setReadOnly(True)
        output_view.setMaximumBlockCount(500)
        output_view.setMinimumHeight(120)
        output_view.setPlaceholderText(translate("backend.output", language))
        layout.addWidget(output_view)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, parent=dialog)
        close_button = buttons.button(QDialogButtonBox.StandardButton.Close)
        close_button.setText(translate("dialog.close", language))
        close_button.setEnabled(False)
        close_button.clicked.connect(dialog.accept)
        layout.addWidget(buttons)

        dialog.setWindowModality(Qt.WindowModality.NonModal)
        dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose, False)
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()
        self._backend_install_dialog = dialog

        process = QProcess(self)
        process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self._backend_install_process = process
        state = {"finished": False}

        def append_process_output():
            try:
                chunk = bytes(process.readAllStandardOutput()).decode("utf-8", errors="replace")
            except (RuntimeError, TypeError):
                return
            if not chunk:
                return
            output_view.moveCursor(QTextCursor.MoveOperation.End)
            output_view.insertPlainText(chunk.replace("\r", "\n"))
            output_view.moveCursor(QTextCursor.MoveOperation.End)

        def finish_installation(success, message):
            if state["finished"]:
                return
            append_process_output()
            state["finished"] = True
            progress_bar.setRange(0, 100)
            progress_bar.setValue(100 if success else 0)
            progress_bar.setFormat(translate("backend.complete", language) if success else translate("backend.failed", language))
            close_button.setEnabled(True)
            dialog.setWindowTitle(translate("backend.complete_title", language) if success else translate("backend.failed_title", language))
            status_label.setText(translate("backend.installed", language).format(package=package_label) if success else translate("backend.not_installed", language).format(package=package_label))
            if success:
                detail_label.setText(
                    translate("backend.success_detail", language)
                )
            else:
                detail_label.setText(message)
            self.show_status(message)
            if not dialog.isVisible():
                dialog.show()
            dialog.raise_()
            dialog.activateWindow()
            if self._backend_install_process is process:
                self._backend_install_process = None
            process.deleteLater()

        def process_failed(error):
            if error == QProcess.ProcessError.FailedToStart:
                finish_installation(False, translate("backend.start_failed", language).format(error=process.errorString()))

        def process_finished(exit_code, exit_status):
            success = (
                int(exit_code) == 0
                and exit_status == QProcess.ExitStatus.NormalExit
            )
            if success:
                message = translate("backend.success", language).format(package=package_label)
            else:
                message = (
                    translate("backend.exit_failed", language).format(package=package_label, code=exit_code)
                )
            finish_installation(success, message)

        process.readyReadStandardOutput.connect(append_process_output)
        process.started.connect(lambda: self.show_status(translate("backend.installing", language).format(package=package_label)))
        process.errorOccurred.connect(process_failed)
        process.finished.connect(process_finished)
        self.show_status(translate("backend.starting", language).format(package=package_label))
        process.start(str(package.program), list(package.arguments))

    def system_shell(self, shell_type=None) -> str:
        shell_type = self.normalize_shell_type(shell_type or self.shell_type)
        if shell_type == "shelldeck":
            return find_shelldeck_shell_executable()
        if sys.platform != "win32":
            if shell_type in ("bash", "zsh", "fish", "sh"):
                return shutil.which(shell_type) or shell_type
            # Unter Linux bevorzugen wir Bash als Standard, weil sie source,
            # History-/Prompt-Verhalten und typische venv-Workflows besser
            # abdeckt als /bin/sh. Die konkrete Login-Shell bleibt nur Fallback.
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

    def new_tab_with_backend(self, shell_type):
        self.new_tab(shell_type=shell_type)

    def rebuild_new_backend_tab_menu(self):
        if not hasattr(self, "new_backend_tab_menu"):
            return
        self.new_backend_tab_menu.clear()
        for item in self.available_shell_backends():
            shell_id = str(item.get("id", "") or "")
            label = str(item.get("label", "") or self.shell_backend_label(shell_id))
            icon = self.shell_backend_icon(shell_id)
            action = QAction(f"{icon} {label}".strip(), self.new_backend_tab_menu)
            action.triggered.connect(lambda checked=False, s=shell_id: self.new_tab_with_backend(s))
            self.new_backend_tab_menu.addAction(action)
        if not self.new_backend_tab_menu.actions():
            action = QAction(translate("file.no_backends", self.ui_language), self.new_backend_tab_menu)
            action.setEnabled(False)
            self.new_backend_tab_menu.addAction(action)

    def load_history(self):
        if self.history_file.exists():
            try:
                lines = self.history_file.read_text(encoding="utf-8").splitlines()
                lines = [line for line in lines if line.strip()]
                self.history = lines[-self.max_history_size:]
            except Exception:
                self.history = []
        else:
            self.history = []

    def save_history(self):
        try:
            history_to_save = self.history[-self.max_history_size:]
            self.history_file.write_text("\n".join(history_to_save), encoding="utf-8")
        except Exception:
            pass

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
                    "prompt": "#15803D",
                    "environment": "#0891B2",
                    "command_marker": "#64748B",
                    "error_marker": "#B42318",
                },
                "background_opacity": 100,
                "contrast": 45,
                "transparent_sidebar": True,
                "ui_font": "-apple-system, BlinkMacSystemFont, Segoe UI, sans-serif",
                "code_font": "ui-monospace, SFMono-Regular, Consolas, monospace",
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
                    "prompt": "#86EFAC",
                    "environment": "#67E8F9",
                    "command_marker": "#64748B",
                    "error_marker": "#FCA5A5",
                },
                "background_opacity": 100,
                "contrast": 60,
                "transparent_sidebar": True,
                "ui_font": "-apple-system, BlinkMacSystemFont, Segoe UI, sans-serif",
                "code_font": "ui-monospace, SFMono-Regular, Consolas, monospace",
            },
        }

    def merge_theme_config(self, loaded_config):
        merged = self.default_theme_config()
        if not isinstance(loaded_config, dict):
            return merged

        for mode in ("light", "dark"):
            values = loaded_config.get(mode)
            if isinstance(values, dict):
                merged[mode].update(values)
                merged[mode]["accent"] = self.normalize_hex_color(merged[mode].get("accent"), merged[mode]["accent"])
                merged[mode]["background"] = self.normalize_hex_color(merged[mode].get("background"), merged[mode]["background"])
                merged[mode]["foreground"] = self.normalize_hex_color(merged[mode].get("foreground"), merged[mode]["foreground"])
                merged[mode]["input_background"] = self.normalize_hex_color(merged[mode].get("input_background"), merged[mode]["input_background"])
                merged[mode]["terminal_colors"] = self.merge_terminal_colors(
                    merged[mode].get("terminal_colors"),
                    self.default_theme_config()[mode].get("terminal_colors", {}),
                )
                try:
                    merged[mode]["background_opacity"] = max(0, min(100, int(merged[mode].get("background_opacity", 100))))
                except (TypeError, ValueError):
                    merged[mode]["background_opacity"] = self.default_theme_config()[mode].get("background_opacity", 100)
                try:
                    merged[mode]["contrast"] = max(0, min(100, int(merged[mode].get("contrast", 50))))
                except (TypeError, ValueError):
                    merged[mode]["contrast"] = self.default_theme_config()[mode]["contrast"]
                merged[mode]["transparent_sidebar"] = bool(merged[mode].get("transparent_sidebar", True))
        return merged

    def normalize_hex_color(self, value, fallback):
        text = str(value or "").strip()
        if re.fullmatch(r"#[0-9a-fA-F]{6}", text):
            return text.upper()
        if re.fullmatch(r"[0-9a-fA-F]{6}", text):
            return f"#{text.upper()}"
        return fallback

    def theme_key_from_scheme(self, scheme_name=None):
        name = self.normalize_color_scheme_name(scheme_name or self.color_scheme_name or "Dunkel")
        if name == "Hell":
            return "light"
        if name == "System":
            return self.system_theme_key()
        return "dark"

    def current_theme_key(self):
        if self.theme_mode == "system":
            return self.system_theme_key()
        if self.theme_mode in ("light", "dark"):
            return self.theme_mode
        return self.theme_key_from_scheme()

    def active_theme(self):
        key = self.current_theme_key()
        return self.theme_config.get(key, self.default_theme_config()[key])

    def default_terminal_colors(self):
        return self.default_theme_config()[self.current_theme_key()].get("terminal_colors", {}).copy()

    def merge_terminal_colors(self, loaded_colors, defaults=None):
        merged = dict(defaults or {
            "stdout": "#FFFFFF",
            "stderr": "#FCA5A5",
            "input_text": "#FFFFFF",
            "command": "#7DD3FC",
            "path": "#86EFAC",
            "number": "#C084FC",
            "error_word": "#FCA5A5",
            "selection": "#2D5F93",
        })
        if isinstance(loaded_colors, dict):
            for key in list(merged.keys()):
                merged[key] = self.normalize_hex_color(loaded_colors.get(key), merged[key])
        return merged

    def terminal_prompt_enabled(self):
        """Motivbezogene, abschaltbare Prompt-Farbgebung fuer lokale PTY-Bash."""
        return bool(self.active_theme().get("prompt_enabled", True))

    def terminal_colors(self):
        theme = self.active_theme()
        return self.merge_terminal_colors(theme.get("terminal_colors"), self.default_terminal_colors())

    def terminal_color(self, key, fallback):
        return self.normalize_hex_color(self.terminal_colors().get(key), fallback)

    def load_settings(self):
        if not self.settings_file.exists():
            self.apply_theme_settings_mapping(self.load_theme_persistent_settings())
            self.apply_pre_command_settings_mapping(self.load_pre_command_persistent_settings())
            self.workspaces = self.merge_workspaces_by_name(self.workspaces, self.load_persistent_workspaces())
            return

        try:
            settings = json.loads(self.settings_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            self.apply_theme_settings_mapping(self.load_theme_persistent_settings())
            self.apply_pre_command_settings_mapping(self.load_pre_command_persistent_settings())
            self.workspaces = self.merge_workspaces_by_name(self.workspaces, self.load_persistent_workspaces())
            return

        from shelldeck_qprocess_bash_batch import batch_mode_from_settings
        self.qprocess_bash_mode = batch_mode_from_settings(settings)
        self.terminal_zoom_preferences = zoom_preferences(settings.get("terminal_zoom"))
        self.shortcut_preferences = settings.get("window_shortcuts", {})
        monitor = getattr(self, "tab_monitor", None)
        if monitor is not None:
            monitor.set_preferences(settings.get("tab_monitor"))
        font_text = str(settings.get("font", "")).strip()
        if font_text:
            font = QFont()
            if font.fromString(font_text):
                self.terminal_font = font

        self._window_geometry_restored = False
        geometry_text = str(settings.get("window_geometry", "") or "").strip()
        if geometry_text:
            try:
                geometry_bytes = QByteArray.fromBase64(geometry_text.encode("ascii"))
                self._window_geometry_restored = bool(self.restoreGeometry(geometry_bytes))
            except Exception:
                self._window_geometry_restored = False

        self.default_command = str(settings.get("default_command", self.default_command or "") or "")
        self.color_scheme_name = self.normalize_color_scheme_name(settings.get("color_scheme_name", self.color_scheme_name or "Dunkel"))
        self.theme_config = self.merge_theme_config(settings.get("theme_config", self.theme_config))

        loaded_theme_mode = str(settings.get("theme_mode", "") or "").lower().strip()
        if loaded_theme_mode in ("light", "dark", "system"):
            self.theme_mode = loaded_theme_mode
        else:
            self.theme_mode = self.theme_key_from_scheme(self.color_scheme_name)
        self.apply_theme_settings_mapping(self.load_theme_persistent_settings())

        try:
            self.window_opacity = max(20, min(100, int(settings.get("window_opacity", self.window_opacity))))
        except (TypeError, ValueError):
            self.window_opacity = 100

        self.migrate_unreadable_theme_settings()

        try:
            self.max_history_size = max(1, int(settings.get("max_history_size", self.max_history_size)))
        except (TypeError, ValueError):
            self.max_history_size = 1000

        self.history = self.history[-self.max_history_size:]
        self.scrollback_blocks = normalize_scrollback_blocks(
            settings.get("scrollback_blocks", self.scrollback_blocks)
        )
        self.vt_scrollback_lines = normalize_vt_scrollback_lines(
            settings.get("vt_scrollback_lines", self.vt_scrollback_lines)
        )

        engine_value = str(settings.get("terminal_engine", self.terminal_engine or "auto") or "auto").lower().strip()
        self.terminal_engine = engine_value if engine_value in {"auto", "qprocess", "pty"} else "auto"
        self.apply_terminal_engine_settings_mapping(self.load_terminal_engine_persistent_settings())

        shell_type_val = self.normalize_shell_type(settings.get("shell_type", self.shell_type))
        if self.system_shell(shell_type_val):
            self.shell_type = shell_type_val

        saved_tabs = settings.get("tabs", [])
        self.saved_tabs = saved_tabs if isinstance(saved_tabs, list) else []
        layout_mode = str(settings.get("view_layout_mode", self.view_layout_mode) or "single")
        legacy_defaults = {
            "shell_type": self.shell_type,
            "terminal_engine": self.terminal_engine,
            "terminal_view_mode": settings.get("default_terminal_view_mode", self.default_terminal_view_mode),
            "view_layout_mode": layout_mode,
        }
        stored_defaults = settings.get("personal_defaults")
        self.personal_defaults = self.normalize_personal_defaults(
            {**legacy_defaults, **stored_defaults}
            if isinstance(stored_defaults, dict) else legacy_defaults
        )
        self.default_terminal_view_mode = self.personal_defaults["terminal_view_mode"]
        self.view_layout_mode = self.personal_defaults["view_layout_mode"]

        saved_paths = settings.get("saved_paths", [])
        self.saved_paths = [
            self._normalize_saved_path_item(item.get("name", ""), item.get("path", ""))
            for item in saved_paths
            if isinstance(item, dict) and str(item.get("path", "")).strip()
        ] if isinstance(saved_paths, list) else []

        self.default_start_directory = str(settings.get("default_start_directory", self.default_start_directory or "") or "")
        self.selected_ollama_model = str(settings.get("selected_ollama_model", self.selected_ollama_model or "") or "")
        self.ai_features_enabled = bool(settings.get("ai_features_enabled", False))
        self.carry_over_profiles_on_exit = bool(settings.get("carry_over_profiles_on_exit", False))
        self.carry_over_workspaces_on_exit = bool(settings.get("carry_over_workspaces_on_exit", False))
        if hasattr(self, "carry_profiles_action"):
            self.carry_profiles_action.setChecked(self.carry_over_profiles_on_exit)
        if hasattr(self, "carry_workspaces_action"):
            self.carry_workspaces_action.setChecked(self.carry_over_workspaces_on_exit)
        self.apply_pre_command_settings_mapping(settings)
        self.apply_pre_command_settings_mapping(self.load_pre_command_persistent_settings())
        self.tab_profiles = normalize_profiles(settings.get("tab_profiles", self.tab_profiles))
        settings_workspaces = normalize_workspaces(settings.get("workspaces", self.workspaces))
        stored_workspaces = self.load_persistent_workspaces()
        self.workspaces = self.merge_workspaces_by_name(settings_workspaces, stored_workspaces)

    def save_settings(self):
        self.sync_pre_command_state_from_ui()
        pre_command_settings = self.pre_command_settings_snapshot()
        terminal_engine_settings = self.terminal_engine_settings_snapshot()
        theme_settings = self.theme_settings_snapshot()
        self.save_pre_command_persistent_settings(pre_command_settings)
        self.save_terminal_engine_persistent_settings(terminal_engine_settings)
        self.save_theme_persistent_settings(theme_settings)
        settings = {
            "font": self.terminal_font.toString(),
            "terminal_zoom": zoom_preferences(getattr(self, "terminal_zoom_preferences", None)),
            "window_shortcuts": getattr(self, "shortcut_preferences", {}),
            "tab_monitor": getattr(getattr(self, "tab_monitor", None), "prefs", {}),
            **theme_settings,
            "theme_config": self.theme_config,
            "window_opacity": self.window_opacity,
            "default_command": self.default_command,
            "max_history_size": self.max_history_size,
            "scrollback_blocks": normalize_scrollback_blocks(self.scrollback_blocks),
            "vt_scrollback_lines": normalize_vt_scrollback_lines(self.vt_scrollback_lines),
            "shell_type": self.shell_type,
            "qprocess_bash_mode": self.qprocess_bash_mode,
            "window_geometry": bytes(self.saveGeometry().toBase64()).decode("ascii"),
            **terminal_engine_settings,
            "tabs": self.collect_tab_settings(),
            "view_layout_mode": getattr(self, "view_layout_mode", "single"),
            "default_terminal_view_mode": self.normalize_terminal_view_mode(
                getattr(self, "default_terminal_view_mode", "classic")
            ),
            "personal_defaults": self.normalize_personal_defaults(),
            "saved_paths": self.saved_paths,
            "default_start_directory": self.default_start_directory,
            "selected_ollama_model": self.selected_ollama_model,
            "ai_features_enabled": self.ai_features_enabled,
            "carry_over_profiles_on_exit": self.carry_over_profiles_on_exit,
            "carry_over_workspaces_on_exit": self.carry_over_workspaces_on_exit,
            **pre_command_settings,
            "tab_profiles": normalize_profiles(self.tab_profiles),
            "workspaces": normalize_workspaces(self.workspaces),
        }

        try:
            self.settings_file.parent.mkdir(parents=True, exist_ok=True)
            tmp_file = self.settings_file.with_suffix(self.settings_file.suffix + ".tmp")
            tmp_file.write_text(
                json.dumps(settings, ensure_ascii=False, indent=4),
                encoding="utf-8",
            )
            tmp_file.replace(self.settings_file)
            return True
        except OSError as exc:
            self.show_status(translate("status.settings_error", getattr(self, "ui_language", "de")).format(error=exc))
            return False

    def migrate_unreadable_theme_settings(self):
        defaults = self.default_theme_config()
        for mode in ("light", "dark"):
            theme = self.theme_config.setdefault(mode, defaults[mode].copy())
            accent = self.normalize_hex_color(theme.get("accent"), defaults[mode]["accent"])
            background = self.normalize_hex_color(theme.get("background"), defaults[mode]["background"])
            input_background = self.normalize_hex_color(theme.get("input_background"), defaults[mode]["input_background"])
            foreground = self.normalize_hex_color(theme.get("foreground"), defaults[mode]["foreground"])
            try:
                contrast = max(0, min(100, int(theme.get("contrast", defaults[mode]["contrast"]))))
            except (TypeError, ValueError):
                contrast = defaults[mode]["contrast"]

            old_high_contrast = (
                mode == "dark"
                and accent == "#FFFF00"
                and background == "#000000"
                and input_background == "#000000"
                and contrast >= 90
            )
            if accent == "#FFFF00":
                theme["accent"] = defaults[mode]["accent"]
            if old_high_contrast:
                theme.update(defaults["dark"])
            elif foreground == "#FFFF00":
                theme["foreground"] = defaults[mode]["foreground"]

    def reset_theme_defaults(self):
        self.theme_config = self.default_theme_config()
        self.theme_mode = "dark"
        self.color_scheme_name = "Dunkel"
        self.window_opacity = 100
        self.apply_color_scheme()
        self.save_settings()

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

    def apply_application_palette(self, background, foreground, accent, input_background, background_opacity):
        """Apply the selected ShellDeck theme to Qt's application chrome.

        Unter Linux folgen Menüs, Comboboxen und Dialoge sonst oft weiterhin
        dem hellen Desktop-Theme. Eine zentrale Palette plus globales
        Stylesheet sorgt dafür, dass Dunkel/Hell/Hoher Kontrast überall
        sichtbar wird und nicht nur im Terminal-Ausgabefeld.
        """
        app = QApplication.instance()
        if app is None:
            return

        border = self.readable_border_color(background)
        muted = self.rgba_color(foreground, 70)
        hover = self.rgba_color(accent, 25)
        panel = self.rgba_color(input_background, max(background_opacity, 92))
        base = self.rgba_color(background, max(background_opacity, 96))

        palette = QPalette()
        palette.setColor(QPalette.ColorRole.Window, QColor(background))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(foreground))
        palette.setColor(QPalette.ColorRole.Base, QColor(input_background))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(background))
        palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(input_background))
        palette.setColor(QPalette.ColorRole.ToolTipText, QColor(foreground))
        palette.setColor(QPalette.ColorRole.Text, QColor(foreground))
        palette.setColor(QPalette.ColorRole.Button, QColor(input_background))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(foreground))
        palette.setColor(QPalette.ColorRole.BrightText, QColor("#FFFFFF"))
        palette.setColor(QPalette.ColorRole.Highlight, QColor(accent))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor("#FFFFFF"))
        app.setPalette(palette)

        app.setStyleSheet(
            "QMainWindow, QDialog, QWidget {"
            f" background-color: {base};"
            f" color: {foreground};"
            "}"
            "QMenuBar {"
            f" background-color: {base};"
            f" color: {foreground};"
            " border: 0;"
            " padding: 2px;"
            "}"
            "QMenuBar::item {"
            " padding: 4px 8px;"
            " background: transparent;"
            "}"
            "QMenuBar::item:selected, QMenuBar::item:pressed {"
            f" background-color: {hover};"
            f" color: {foreground};"
            " border-radius: 4px;"
            "}"
            "QMenu {"
            f" background-color: {panel};"
            f" color: {foreground};"
            f" border: 1px solid {border};"
            " padding: 4px;"
            "}"
            "QMenu::item {"
            " padding: 5px 22px 5px 22px;"
            "}"
            "QMenu::item:selected {"
            f" background-color: {accent};"
            " color: #FFFFFF;"
            "}"
            "QMenu::separator {"
            f" background-color: {border};"
            " height: 1px;"
            " margin: 5px 8px;"
            "}"
            "QToolBar {"
            f" background-color: {base};"
            f" color: {foreground};"
            f" border-bottom: 1px solid {border};"
            "}"
            "QLabel, QCheckBox, QRadioButton, QGroupBox {"
            f" color: {foreground};"
            "}"
            "QCheckBox { spacing: 7px; }"
            "QCheckBox::indicator { width: 16px; height: 16px; border: 2px solid #8795a5;"
            f" border-radius: 3px; background: {panel}; }}"
            "QCheckBox::indicator:checked { background: #1677c8; border: 2px solid #a9ddff; }"
            "QCheckBox::indicator:disabled { border-color: #68717b; }"
            "QCheckBox::indicator:checked:disabled { background: #526d88; }"
            "QCheckBox::indicator:focus { border-color: #45aaff; }"
            "QLineEdit, QSpinBox, QDoubleSpinBox, QTextEdit, QPlainTextEdit, QListWidget {"
            f" background-color: {panel};"
            f" color: {foreground};"
            f" border: 1px solid {border};"
            " border-radius: 4px;"
            " padding: 3px;"
            f" selection-background-color: {accent};"
            " selection-color: #FFFFFF;"
            "}"
            "QComboBox {"
            f" background-color: {panel};"
            f" color: {foreground};"
            f" border: 1px solid {border};"
            " border-radius: 4px;"
            " padding: 3px 20px 3px 3px;"
            f" selection-background-color: {accent};"
            " selection-color: #FFFFFF;"
            "}"
            "QComboBox QAbstractItemView {"
            f" background-color: {panel};"
            f" color: {foreground};"
            f" border: 1px solid {border};"
            f" selection-background-color: {accent};"
            " selection-color: #FFFFFF;"
            "}"
            "QPushButton {"
            f" background-color: {accent};"
            " color: #FFFFFF;"
            " border: none;"
            " border-radius: 5px;"
            " padding: 5px 10px;"
            "}"
            "QPushButton:hover {"
            f" background-color: {self.rgba_color(accent, 85)};"
            "}"
            "QPushButton:disabled {"
            f" background-color: {border};"
            f" color: {self.rgba_color(foreground, 55)};"
            "}"
            "QTabWidget::pane {"
            f" border: 1px solid {border};"
            "}"
            "QStatusBar {"
            f" background-color: {base};"
            f" color: {foreground};"
            f" border-top: 1px solid {border};"
            "}"
            "QScrollBar:vertical, QScrollBar:horizontal {"
            f" background-color: {base};"
            " width: 12px;"
            " height: 12px;"
            "}"
            "QScrollBar::handle:vertical, QScrollBar::handle:horizontal {"
            f" background-color: {border};"
            " border-radius: 5px;"
            " min-height: 24px;"
            " min-width: 24px;"
            "}"
            "QScrollBar::add-line, QScrollBar::sub-line {"
            " width: 0px; height: 0px;"
            "}"
        )

    def apply_color_scheme(self):
        theme = self.active_theme()
        background = self.normalize_hex_color(theme.get("background"), "#181818")
        foreground = self.normalize_hex_color(theme.get("foreground"), "#FFFFFF")
        input_background = self.normalize_hex_color(theme.get("input_background"), background)
        accent = self.normalize_hex_color(theme.get("accent"), "#339CFF")
        try:
            background_opacity = max(0, min(100, int(theme.get("background_opacity", 100))))
        except (TypeError, ValueError):
            background_opacity = 100
        translucent = background_opacity < 100

        self.apply_application_palette(background, foreground, accent, input_background, background_opacity)

        try:
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, translucent)
            self.central_widget.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, translucent)
            self.central_widget.setStyleSheet("background: transparent;" if translucent else "")
        except Exception:
            pass

        tab_style = (
            "QTabWidget::pane {"
            f" border: 1px solid {self.readable_border_color(background)};"
            " border-radius: 6px;"
            "}"
            "QTabBar::tab {"
            f" background-color: {self.rgba_color(background, max(background_opacity, 85))};"
            f" color: {foreground};"
            " padding: 6px 12px;"
            " border-top-left-radius: 6px;"
            " border-top-right-radius: 6px;"
            " margin-right: 2px;"
            "}"
            "QTabBar::tab:selected {"
            f" background-color: {accent};"
            " color: white;"
            "}"
        )
        for tab_widget in self.terminal_tab_widgets():
            tab_widget.setStyleSheet(tab_style)

        for _, _, tab in self.all_terminal_tabs():
            tab.apply_theme()

        try:
            self.setWindowOpacity(max(0.2, min(1.0, self.window_opacity / 100.0)))
        except Exception:
            pass

    def show_font_dialog(self):
        language = getattr(self, "ui_language", "de")
        dialog = QFontDialog(self.terminal_font, self)
        dialog.setOption(QFontDialog.FontDialogOption.DontUseNativeDialog, True)
        dialog.setWindowTitle(translate("settings_dialog.font_title", language))
        localize_standard_dialog(dialog, "QFontDialog", language)
        try:
            if dialog.exec() == QDialog.DialogCode.Accepted:
                font = dialog.selectedFont()
                self.terminal_font = font
                for _, _, tab in self.all_terminal_tabs():
                    tab.set_terminal_font(font)
                self.save_settings()
        finally:
            dialog.deleteLater()

    def show_terminal_zoom_dialog(self, *, page=None):
        language = getattr(self, "ui_language", "de")
        prefs = zoom_preferences(getattr(self, "terminal_zoom_preferences", None))
        dialog = page if page is not None else QDialog(self)
        dialog.setWindowTitle(translate("zoom.title", language))
        layout = QFormLayout(dialog)
        enabled = QCheckBox(translate("zoom.enabled", language), dialog)
        all_tabs = QCheckBox(translate("zoom.all_tabs", language), dialog)
        persist = QCheckBox(translate("zoom.persist", language), dialog)
        indicator = QCheckBox(translate("zoom.indicator", language), dialog)
        for control, checked in ((enabled, prefs["enabled"]), (all_tabs, prefs["all_tabs"]),
                                 (persist, prefs["persist"]), (indicator, prefs["indicator"])):
            control.setChecked(checked)
            layout.addRow(control)
        step = QSpinBox(dialog)
        step.setRange(1, 5)
        step.setValue(prefs["step"])
        step_label = QLabel(translate("zoom.step", language), dialog)
        step_label.setBuddy(step)
        layout.addRow(step_label, step)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                                   QDialogButtonBox.StandardButton.Cancel, dialog)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addRow(buttons)
        localize_dialog_buttons(dialog, language)
        apply_ui_direction(dialog, language)
        def apply_values():
            self.terminal_zoom_preferences = zoom_preferences({
                "enabled": enabled.isChecked(), "step": step.value(),
                "all_tabs": all_tabs.isChecked(), "persist": persist.isChecked(),
                "indicator": indicator.isChecked(),
            })
            for _, _, tab in self.all_terminal_tabs():
                tab._zoom_wheel_remainder = 0
                tab._zoom_pixel_remainder = 0
            return self.save_settings()

        if page is not None:
            buttons.hide()
            page.register(apply_values, lambda: (enabled.isChecked(), all_tabs.isChecked(),
                persist.isChecked(), indicator.isChecked(), step.value()))
            return
        try:
            if dialog.exec() == QDialog.DialogCode.Accepted:
                apply_values()
        finally:
            dialog.deleteLater()

    def show_color_dialog(self):
        schemes = (
            ("System", translate("theme.system", getattr(self, "ui_language", "de"))),
            ("Dunkel", translate("theme.dark", getattr(self, "ui_language", "de"))),
            ("Hell", translate("theme.light", getattr(self, "ui_language", "de"))),
            ("Hoher Kontrast", translate("theme.high_contrast", getattr(self, "ui_language", "de"))),
        )
        current_scheme = self.normalize_color_scheme_name(self.color_scheme_name)
        scheme, ok = localized_choice_input(
            self,
            translate("settings.colors", getattr(self, "ui_language", "de")),
            translate("theme.choose_scheme", getattr(self, "ui_language", "de")),
            schemes,
            current_scheme,
            getattr(self, "ui_language", "de"),
        )
        if ok and scheme:
            scheme = self.normalize_color_scheme_name(scheme)
            self.color_scheme_name = scheme
            if scheme == "System":
                self.theme_mode = "system"
            elif scheme == "Hell":
                self.theme_mode = "light"
            elif scheme == "Hoher Kontrast":
                self.theme_mode = "dark"
                self.theme_config["dark"].update({
                    "background": "#101010",
                    "foreground": "#FFFFFF",
                    "input_background": "#181818",
                    "accent": "#339CFF",
                    "contrast": 85,
                })
            else:
                self.theme_mode = "dark"
            self.apply_color_scheme()
            self.save_settings()

    def show_theme_dialog(self, *, page=None):
        original_theme_mode = self.theme_mode
        original_theme_config = json.loads(json.dumps(self.theme_config))
        original_window_opacity = self.window_opacity

        draft = {"mode": self.theme_mode, "config": json.loads(json.dumps(self.theme_config)),
                 "opacity": self.window_opacity, "scheme": self.color_scheme_name}

        def preview_changes():
            if page is None:
                self.theme_mode = draft["mode"]
                self.theme_config = draft["config"]
                self.window_opacity = draft["opacity"]
                self.apply_color_scheme()

        dialog = page if page is not None else QDialog(self)
        dialog.setWindowTitle(translate("settings.theme", getattr(self, "ui_language", "de")))
        if page is None:
            dialog.resize(760, 740)
            dialog.setMinimumWidth(650)
        outer_layout = QVBoxLayout(dialog)
        scroll_area = QScrollArea(dialog)
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        form_widget = QWidget(scroll_area)
        layout = QFormLayout(form_widget)
        layout.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
        layout.setRowWrapPolicy(QFormLayout.RowWrapPolicy.WrapLongRows)
        scroll_area.setWidget(form_widget)
        outer_layout.addWidget(scroll_area)

        mode_combo = QComboBox(dialog)
        mode_combo.addItem(translate("theme.light", getattr(self, "ui_language", "de")), "light")
        mode_combo.addItem(translate("theme.dark", getattr(self, "ui_language", "de")), "dark")
        mode_combo.addItem(translate("theme.system", getattr(self, "ui_language", "de")), "system")
        if page is not None:
            mode_combo.addItem(translate("theme.high_contrast", getattr(self, "ui_language", "de")), "high_contrast")
        mode_index = mode_combo.findData("high_contrast" if page is not None and draft["scheme"] == "Hoher Kontrast" else draft["mode"])
        mode_combo.setCurrentIndex(mode_index if mode_index >= 0 else 1)
        layout.addRow(translate("theme.mode", getattr(self, "ui_language", "de")), mode_combo)

        preview_label = QLabel(dialog)
        preview_label.setText(translate("theme.preview_text", getattr(self, "ui_language", "de")))
        preview_label.setMinimumHeight(34)
        layout.addRow(translate("theme.preview", getattr(self, "ui_language", "de")), preview_label)

        def selected_theme_key():
            value = mode_combo.currentData()
            if value == "light":
                return "light"
            if value == "system":
                return self.system_theme_key()
            return "dark"

        def update_button_style(button, color):
            button.setText(color)
            button.setStyleSheet(
                "QPushButton {"
                f" background-color: {color};"
                f" color: {'#000000' if QColor(color).lightness() > 150 else '#FFFFFF'};"
                " border: 1px solid #666666;"
                " border-radius: 5px;"
                " padding: 5px 10px;"
                "}"
            )

        def make_color_row(label, key):
            button = QPushButton(dialog)

            def choose_color():
                theme_key = selected_theme_key()
                current = QColor(draft["config"][theme_key].get(key, "#000000"))
                picker = QColorDialog(current, dialog)
                picker.setWindowTitle(label)
                picker.setOption(QColorDialog.ColorDialogOption.DontUseNativeDialog, True)
                localize_standard_dialog(picker, "QColorDialog", getattr(self, "ui_language", "de"))

                def preview_color(color):
                    if color.isValid():
                        draft["config"][theme_key][key] = color.name().upper()
                        refresh_controls_from_theme()
                        preview_changes()

                picker.currentColorChanged.connect(preview_color)
                if picker.exec() != QDialog.DialogCode.Accepted:
                    draft["config"][theme_key][key] = current.name().upper()
                    refresh_controls_from_theme()
                    preview_changes()
                else:
                    preview_color(picker.currentColor())

            button.clicked.connect(choose_color)
            layout.addRow(f"{label}:", button)
            return button

        accent_button = make_color_row(translate("theme.accent", getattr(self, "ui_language", "de")), "accent")
        background_button = make_color_row(translate("theme.background", getattr(self, "ui_language", "de")), "background")
        foreground_button = make_color_row(translate("theme.foreground", getattr(self, "ui_language", "de")), "foreground")
        input_button = make_color_row(translate("theme.input_field", getattr(self, "ui_language", "de")), "input_background")

        terminal_color_buttons = {}

        def make_terminal_color_row(label, key):
            button = QPushButton(dialog)

            def choose_color():
                theme_key = selected_theme_key()
                terminal_colors = draft["config"][theme_key].setdefault(
                    "terminal_colors",
                    self.default_theme_config()[theme_key].get("terminal_colors", {}).copy(),
                )
                current = QColor(terminal_colors.get(key, "#FFFFFF"))
                picker = QColorDialog(current, dialog)
                picker.setWindowTitle(label)
                picker.setOption(QColorDialog.ColorDialogOption.DontUseNativeDialog, True)
                localize_standard_dialog(picker, "QColorDialog", getattr(self, "ui_language", "de"))

                def preview_color(color):
                    if color.isValid():
                        terminal_colors[key] = color.name().upper()
                        refresh_controls_from_theme()
                        preview_changes()

                picker.currentColorChanged.connect(preview_color)
                if picker.exec() != QDialog.DialogCode.Accepted:
                    terminal_colors[key] = current.name().upper()
                    refresh_controls_from_theme()
                    preview_changes()
                else:
                    preview_color(picker.currentColor())

            button.clicked.connect(choose_color)
            layout.addRow(f"{label}:", button)
            terminal_color_buttons[key] = button
            return button

        make_terminal_color_row(translate("theme.stdout", getattr(self, "ui_language", "de")), "stdout")
        make_terminal_color_row(translate("theme.stderr", getattr(self, "ui_language", "de")), "stderr")
        make_terminal_color_row(translate("theme.input_text", getattr(self, "ui_language", "de")), "input_text")
        make_terminal_color_row(translate("theme.command", getattr(self, "ui_language", "de")), "command")
        make_terminal_color_row(translate("theme.path", getattr(self, "ui_language", "de")), "path")
        make_terminal_color_row(translate("theme.number", getattr(self, "ui_language", "de")), "number")
        make_terminal_color_row(translate("theme.error_word", getattr(self, "ui_language", "de")), "error_word")
        make_terminal_color_row(translate("theme.selection", getattr(self, "ui_language", "de")), "selection")
        make_terminal_color_row(translate("theme.prompt", getattr(self, "ui_language", "de")), "prompt")
        make_terminal_color_row(translate("theme.environment", getattr(self, "ui_language", "de")), "environment")
        # Markerfarben als Vorbereitung bestehender und kuenftiger Befehlsmarker;
        # die Farben allein aktivieren keine zusaetzliche Erkennung.
        make_terminal_color_row(translate("theme.command_marker", getattr(self, "ui_language", "de")), "command_marker")
        make_terminal_color_row(translate("theme.error_marker", getattr(self, "ui_language", "de")), "error_marker")

        prompt_enabled_check = QCheckBox(
            translate("theme.prompt_enabled", getattr(self, "ui_language", "de")), dialog)
        def prompt_enabled_changed(checked):
            draft["config"][selected_theme_key()]["prompt_enabled"] = bool(checked)
        prompt_enabled_check.toggled.connect(prompt_enabled_changed)
        layout.addRow(translate("theme.prompt", getattr(self, "ui_language", "de")) + ":", prompt_enabled_check)

        prompt_preview = QLabel(dialog)
        prompt_preview.setMinimumHeight(60)
        prompt_preview.setTextFormat(Qt.TextFormat.RichText)
        layout.addRow(translate("theme.prompt_preview", getattr(self, "ui_language", "de")), prompt_preview)

        contrast_row = QWidget(dialog)
        contrast_layout = QHBoxLayout(contrast_row)
        contrast_layout.setContentsMargins(0, 0, 0, 0)
        contrast_slider = QSlider(Qt.Orientation.Horizontal, dialog)
        contrast_slider.setRange(0, 100)
        contrast_slider.setSingleStep(5)
        contrast_slider.setPageStep(5)
        contrast_value = QLabel(dialog)
        contrast_layout.addWidget(contrast_slider)
        contrast_layout.addWidget(contrast_value)
        layout.addRow(translate("theme.contrast", getattr(self, "ui_language", "de")), contrast_row)

        background_opacity_row = QWidget(dialog)
        background_opacity_layout = QHBoxLayout(background_opacity_row)
        background_opacity_layout.setContentsMargins(0, 0, 0, 0)
        background_opacity_slider = QSlider(Qt.Orientation.Horizontal, dialog)
        background_opacity_slider.setRange(0, 100)
        background_opacity_slider.setSingleStep(5)
        background_opacity_slider.setPageStep(5)
        background_opacity_slider.setTickInterval(5)
        background_opacity_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        background_opacity_value = QLabel(dialog)
        background_opacity_layout.addWidget(background_opacity_slider)
        background_opacity_layout.addWidget(background_opacity_value)
        layout.addRow(translate("theme.background_opacity", getattr(self, "ui_language", "de")), background_opacity_row)

        opacity_row = QWidget(dialog)
        opacity_layout = QHBoxLayout(opacity_row)
        opacity_layout.setContentsMargins(0, 0, 0, 0)
        opacity_slider = QSlider(Qt.Orientation.Horizontal, dialog)
        opacity_slider.setRange(20, 100)
        opacity_slider.setSingleStep(5)
        opacity_slider.setPageStep(5)
        opacity_slider.setTickInterval(5)
        opacity_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        opacity_value = QLabel(dialog)
        opacity_layout.addWidget(opacity_slider)
        opacity_layout.addWidget(opacity_value)
        layout.addRow(translate("theme.window_transparency", getattr(self, "ui_language", "de")), opacity_row)

        transparent_check = QCheckBox(translate("theme.rounded", getattr(self, "ui_language", "de")), dialog)
        layout.addRow(translate("theme.transparent_surface", getattr(self, "ui_language", "de")), transparent_check)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel,
            dialog,
        )
        localize_dialog_buttons(dialog, getattr(self, "ui_language", "de"))
        outer_layout.addWidget(buttons)

        def refresh_controls_from_theme():
            theme = draft["config"][selected_theme_key()]
            update_button_style(accent_button, self.normalize_hex_color(theme.get("accent"), "#339CFF"))
            update_button_style(background_button, self.normalize_hex_color(theme.get("background"), "#181818"))
            update_button_style(foreground_button, self.normalize_hex_color(theme.get("foreground"), "#FFFFFF"))
            update_button_style(input_button, self.normalize_hex_color(theme.get("input_background"), "#202020"))
            terminal_colors = self.merge_terminal_colors(
                theme.get("terminal_colors"),
                self.default_theme_config()[selected_theme_key()].get("terminal_colors", {}),
            )
            for key, button in terminal_color_buttons.items():
                update_button_style(button, terminal_colors.get(key, "#FFFFFF"))
            prompt_enabled_check.blockSignals(True)
            prompt_enabled_check.setChecked(bool(theme.get("prompt_enabled", True)))
            prompt_enabled_check.blockSignals(False)
            prompt_preview.setText(
                '<span style="color:{}">((.venv) )</span> '
                '<span style="color:{}">bash-5.3$</span> '
                '<span style="color:{}">python -m pytest</span><br>'
                '<span style="color:{}">3 passed in 0.12s</span>'.format(
                    terminal_colors.get("environment", "#67E8F9"),
                    terminal_colors.get("prompt", "#86EFAC"),
                    terminal_colors.get("input_text", "#FFFFFF"),
                    terminal_colors.get("stdout", "#FFFFFF")))
            prompt_preview.setStyleSheet(
                'QLabel {background-color: %s; padding: 8px; border-radius: 5px;}'
                % theme.get("background", "#101010"))
            contrast_slider.blockSignals(True)
            background_opacity_slider.blockSignals(True)
            transparent_check.blockSignals(True)
            contrast_slider.setValue(max(0, min(100, int(theme.get("contrast", 60)))))
            background_opacity_slider.setValue(max(0, min(100, int(theme.get("background_opacity", 100)))))
            contrast_value.setText(str(contrast_slider.value()))
            background_opacity_value.setText(f"{background_opacity_slider.value()} %")
            transparent_check.setChecked(bool(theme.get("transparent_sidebar", True)))
            contrast_slider.blockSignals(False)
            background_opacity_slider.blockSignals(False)
            transparent_check.blockSignals(False)
            preview_label.setStyleSheet(
                "QLabel {"
                f" background-color: {self.rgba_color(theme.get('background', '#181818'), theme.get('background_opacity', 100))};"
                f" color: {theme.get('foreground', '#FFFFFF')};"
                f" border: 1px solid {theme.get('accent', '#339CFF')};"
                " border-radius: 6px;"
                " padding: 6px;"
                "}"
            )

        def mode_changed():
            mode = str(mode_combo.currentData() or "dark")
            draft["mode"] = "dark" if mode == "high_contrast" else mode
            draft["scheme"] = {"light": "Hell", "dark": "Dunkel", "system": "System",
                               "high_contrast": "Hoher Kontrast"}[mode]
            if mode == "high_contrast":
                draft["config"]["dark"].update(background="#101010", foreground="#FFFFFF",
                    input_background="#181818", accent="#339CFF", contrast=85)
            refresh_controls_from_theme()
            preview_changes()

        def contrast_changed(value):
            draft["config"][selected_theme_key()]["contrast"] = int(value)
            contrast_value.setText(str(value))
            preview_changes()

        def background_opacity_changed(value):
            snapped = max(0, min(100, int(round(value / 5) * 5)))
            if snapped != value:
                background_opacity_slider.blockSignals(True)
                background_opacity_slider.setValue(snapped)
                background_opacity_slider.blockSignals(False)
            draft["config"][selected_theme_key()]["background_opacity"] = snapped
            background_opacity_value.setText(f"{snapped} %")
            refresh_controls_from_theme()
            preview_changes()

        def opacity_changed(value):
            snapped = max(20, min(100, int(round(value / 5) * 5)))
            if snapped != value:
                opacity_slider.blockSignals(True)
                opacity_slider.setValue(snapped)
                opacity_slider.blockSignals(False)
            draft["opacity"] = snapped
            opacity_value.setText(f"{snapped} %")
            preview_changes()

        def transparent_changed(checked):
            draft["config"][selected_theme_key()]["transparent_sidebar"] = bool(checked)
            preview_changes()

        mode_combo.currentIndexChanged.connect(mode_changed)
        contrast_slider.valueChanged.connect(contrast_changed)
        background_opacity_slider.valueChanged.connect(background_opacity_changed)
        opacity_slider.valueChanged.connect(opacity_changed)
        transparent_check.toggled.connect(transparent_changed)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)

        opacity_slider.blockSignals(True)
        opacity_slider.setValue(draft["opacity"])
        opacity_slider.blockSignals(False)
        opacity_value.setText(f"{draft['opacity']} %")
        refresh_controls_from_theme()

        def commit_theme():
            self.theme_mode = draft["mode"]
            self.theme_config = json.loads(json.dumps(draft["config"]))
            self.window_opacity = draft["opacity"]
            if page is not None:
                self.color_scheme_name = draft["scheme"]
            elif self.theme_mode == "light":
                self.color_scheme_name = "Hell"
            elif self.theme_mode == "dark":
                self.color_scheme_name = "Dunkel"
            self.apply_color_scheme()
            return self.save_settings()

        if page is not None:
            buttons.hide()
            reset = QPushButton(translate("settings.reset_theme", getattr(self, "ui_language", "de")), page)
            def reset_draft():
                draft["config"] = self.default_theme_config()
                draft["opacity"] = 100
                draft["mode"] = "dark"
                draft["scheme"] = "Dunkel"
                mode_combo.blockSignals(True)
                mode_combo.setCurrentIndex(mode_combo.findData("dark"))
                mode_combo.blockSignals(False)
                opacity_slider.setValue(100)
                refresh_controls_from_theme()
            reset.clicked.connect(reset_draft)
            outer_layout.addWidget(reset)
            scroll_area.setMinimumHeight(560)
            page.register(commit_theme, lambda: json.dumps(draft, sort_keys=True))
        elif dialog.exec() == QDialog.DialogCode.Accepted:
            commit_theme()
        else:
            self.theme_mode = original_theme_mode
            self.theme_config = original_theme_config
            self.window_opacity = original_window_opacity
            self.apply_color_scheme()

    def show_command_dialog(self):
        text, ok = localized_text_input(
            self,
            translate("settings.command", getattr(self, "ui_language", "de")),
            translate("settings_dialog.startup_prompt", getattr(self, "ui_language", "de")),
            getattr(self, "ui_language", "de"),
            text=self.default_command,
        )
        if ok:
            self.default_command = text.strip()
            self.save_settings()

    def show_history_dialog(self):
        size, ok = localized_int_input(
            self,
            translate("settings.history", getattr(self, "ui_language", "de")),
            translate("settings_dialog.history_limit", getattr(self, "ui_language", "de")),
            self.max_history_size,
            1,
            10000,
            1,
            language=getattr(self, "ui_language", "de"),
        )
        if ok:
            self.max_history_size = size
            self.history = self.history[-self.max_history_size:]
            for _, _, tab in self.all_terminal_tabs():
                tab.command_history = tab.command_history[-self.max_history_size:]
            self.save_history()
            self.save_settings()

    def show_scrollback_dialog(self):
        size, ok = localized_int_input(
            self,
            translate("settings.scrollback", getattr(self, "ui_language", "de")),
            translate("settings_dialog.classic_limit", getattr(self, "ui_language", "de")),
            normalize_scrollback_blocks(self.scrollback_blocks),
            MIN_SCROLLBACK_BLOCKS,
            MAX_SCROLLBACK_BLOCKS,
            1000,
            language=getattr(self, "ui_language", "de"),
        )
        if not ok:
            return
        self.scrollback_blocks = normalize_scrollback_blocks(size)
        # Auch ausgekoppelte und geteilte Tabs mitnehmen.
        for _, _, tab in self.all_terminal_tabs():
            tab.set_scrollback_blocks(self.scrollback_blocks)
        self.save_settings()

    def show_vt_scrollback_dialog(self):
        size, ok = localized_int_input(
            self,
            translate("settings.vt_scrollback", getattr(self, "ui_language", "de")),
            translate("settings_dialog.vt_limit", getattr(self, "ui_language", "de")),
            normalize_vt_scrollback_lines(self.vt_scrollback_lines),
            MIN_VT_SCROLLBACK_LINES,
            MAX_VT_SCROLLBACK_LINES,
            100,
            language=getattr(self, "ui_language", "de"),
        )
        if not ok:
            return
        self.vt_scrollback_lines = normalize_vt_scrollback_lines(size)
        # Die Grenze gilt auch fuer bereits offene, geteilte und ausgekoppelte Tabs.
        # Tabs ohne VT-Gitter uebernehmen sie erst beim Einschalten des VT-Modus.
        for _, _, tab in self.all_terminal_tabs():
            grid = getattr(tab, "terminal_grid", None)
            if grid is not None:
                grid.set_history_lines(self.vt_scrollback_lines)
        self.save_settings()

    def ollama_models(self):
        return list_ollama_models()

    def choose_ollama_model(self):
        if not self.ensure_ai_features_enabled():
            return ""
        models = self.ollama_models()
        if not models:
            model, ok = localized_text_input(
                self,
                translate("ai_ui.model", getattr(self, "ui_language", "de")),
                translate("ai_ui.no_model", getattr(self, "ui_language", "de")),
                getattr(self, "ui_language", "de"),
                text=self.selected_ollama_model or "gemma3:1b",
            )
            return model.strip() if ok and model.strip() else ""
        current = self.selected_ollama_model if self.selected_ollama_model in models else models[0]
        index = models.index(current) if current in models else 0
        model, ok = localized_choice_input(
            self,
            translate("ai.model", getattr(self, "ui_language", "de")),
            translate("ai_ui.model", getattr(self, "ui_language", "de")),
            [(name, name) for name in models],
            models[index],
            getattr(self, "ui_language", "de"),
        )
        return str(model or "").strip() if ok else ""

    def select_ollama_model(self):
        model = self.choose_ollama_model()
        if not model:
            return
        self.selected_ollama_model = model
        self.statusBar().showMessage(translate("ai_ui.selected", getattr(self, "ui_language", "de")).format(model=model))
        self.save_settings()

    def new_ollama_chat_tab(self):
        model = self.choose_ollama_model() or self.selected_ollama_model
        if not model:
            return
        self.selected_ollama_model = model
        # Die API-Chatoberflaeche nutzt QTextEdit und eine eigene Eingabezeile.
        # Mit globaler VT-Voreinstellung waere sie sonst verborgen.
        tab = self.new_tab(
            title=f"Ollama {model}",
            terminal_engine="qprocess",
            terminal_view_mode="classic",
        )
        if isinstance(tab, TerminalTab):
            tab.start_ollama_prompt_mode(model)
            tab.input_line.setFocus()
        self.save_settings()

    def clear_current_ollama_chat(self):
        if not self.ensure_ai_features_enabled():
            return
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab):
            return
        if tab.client_mode_kind == "ollama_api":
            tab.ollama_context = []
            tab.output_area.clear()
            tab.output_area.append("[Ollama: " + tab.ollama_model + "] " + translate("ai_ui.conversation_cleared", getattr(self, "ui_language", "de")) + "\n")
            self.show_status(translate("ai_ui.conversation_cleared", getattr(self, "ui_language", "de")))
        else:
            tab.output_area.clear()
            self.show_status(translate("ai_ui.output_cleared", getattr(self, "ui_language", "de")))

    def clear_current_ollama_context(self):
        if not self.ensure_ai_features_enabled():
            return
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab) or tab.client_mode_kind != "ollama_api":
            self.show_status(translate("ai_ui.no_tab", getattr(self, "ui_language", "de")))
            return
        tab.ollama_context = []
        tab.output_area.append("\n[" + translate("ai_ui.context_cleared", getattr(self, "ui_language", "de")) + "]\n")
        self.show_status(translate("ai_ui.context_cleared", getattr(self, "ui_language", "de")))

    def set_current_ollama_system_prompt(self):
        if not self.ensure_ai_features_enabled():
            return
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab) or tab.client_mode_kind != "ollama_api":
            self.show_status(translate("ai_ui.no_tab", getattr(self, "ui_language", "de")))
            return
        text, ok = localized_multiline_input(
            self,
            translate("ai_ui.system", getattr(self, "ui_language", "de")),
            translate("ai_ui.system_for_tab", getattr(self, "ui_language", "de")),
            tab.ollama_system_prompt,
            getattr(self, "ui_language", "de"),
        )
        if not ok:
            return
        tab.ollama_system_prompt = normalize_system_prompt(text)
        tab.ollama_context = []
        note = (translate("ai_ui.system_set", getattr(self, "ui_language", "de")) if tab.ollama_system_prompt
                else translate("ai_ui.system_cleared", getattr(self, "ui_language", "de")))
        tab.output_area.append("\n[" + note + "]\n")
        self.show_status(note)

    def stop_current_ollama_response(self):
        if not self.ensure_ai_features_enabled():
            return
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab) or tab.client_mode_kind != "ollama_api":
            self.show_status(translate("ai_ui.no_tab", getattr(self, "ui_language", "de")))
            return
        tab.stop_ollama_response()

    def copy_last_ollama_code_block(self):
        if not self.ensure_ai_features_enabled():
            return
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab) or tab.client_mode_kind != "ollama_api":
            self.show_status(translate("ai_ui.no_tab", getattr(self, "ui_language", "de")))
            return
        tab.copy_last_ollama_code_block()

    def save_current_ollama_chat_markdown(self):
        if not self.ensure_ai_features_enabled():
            return
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab) or tab.client_mode_kind != "ollama_api":
            self.show_status(translate("ai_ui.no_tab", getattr(self, "ui_language", "de")))
            return
        transcript = self.current_output_text(clean=True)
        if not transcript.strip():
            self.show_status(translate("ai_ui.no_chat", getattr(self, "ui_language", "de")))
            return
        safe_model = re.sub(r"[^A-Za-z0-9_.-]+", "_", tab.ollama_model or "ollama")
        path, _ = QFileDialog.getSaveFileName(
            self,
            translate("ai.markdown", getattr(self, "ui_language", "de")),
            str(Path.cwd() / f"ollama_chat_{safe_model}.md"),
            "Markdown (*.md);;" + translate("terminal_ui.text_files", self.ui_language) + " (*.txt);;" + translate("terminal_ui.all_files", self.ui_language) + " (*)",
        )
        if not path:
            return
        content = markdown_chat_export(
            app_name=APP_NAME,
            model=tab.ollama_model,
            system_prompt=tab.ollama_system_prompt,
            transcript=transcript,
            ui_language=getattr(self, "ui_language", "de"),
        )
        try:
            Path(path).write_text(content, encoding="utf-8", newline="\n")
            self.show_status(translate("ai_ui.saved", getattr(self, "ui_language", "de")).format(path=path))
        except OSError as exc:
            self.show_status(translate("ai_ui.save_error", getattr(self, "ui_language", "de")).format(error=exc))

    def show_status(self, message, timeout=5000):
        self.statusBar().showMessage(str(message or ""), timeout)

    def collapse_terminal_redraws(self, text):
        """Reduce PTY/ConPTY carriage-return redraws to visible text.

        PowerShell/PSReadLine redraws the current input line repeatedly via
        carriage return. QTextEdit is not a terminal emulator, so without this
        cleanup every intermediate redraw becomes a new visible line. Keep the
        last redraw state per physical line and apply simple backspace edits.
        """
        value = str(text or "").replace("\r\n", "\n")
        lines = []
        for line in value.split("\n"):
            if "\r" in line:
                line = line.split("\r")[-1]
            if "\b" in line:
                chars = []
                for char in line:
                    if char == "\b":
                        if chars:
                            chars.pop()
                    else:
                        chars.append(char)
                line = "".join(chars)
            lines.append(line)
        return "\n".join(lines)

    def clean_terminal_control_sequences(self, text):
        value = str(text or "")
        # OSC-Sequenzen, z.B. Fenstertitel: ESC ] ... BEL oder ESC ] ... ESC \\
        value = re.sub(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)", "", value)
        # CSI-Sequenzen, z.B. Farben, Cursorposition, Bildschirm löschen: ESC [ ... final
        value = re.sub(r"\x1b\[[0-?]*[ -/]*[@-~]", "", value)
        # Einzelne ESC-Sequenzen wie ESC c, ESC 7, ESC 8 usw.
        value = re.sub(r"\x1b[@-Z\\-_]", "", value)
        value = self.collapse_terminal_redraws(value)
        # C1-Steuerzeichen und übrige nicht druckbare Steuerzeichen entfernen,
        # Zeilenumbrüche und Tabs aber erhalten.
        value = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]", "", value)
        return value.replace("\r\n", "\n").replace("\r", "\n")

    def clean_output_text(self, text):
        return self.clean_terminal_control_sequences(text)

    def current_output_text(self, clean=False):
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab):
            return ""
        return tab.active_history_text(clean=clean)

    def save_current_output(self, forced_format=None):
        tab = self.current_terminal()
        if not isinstance(tab, TerminalTab):
            return
        language = getattr(self, "ui_language", "de")
        text = self.current_output_text(clean=True)
        if not text.strip():
            self.show_status(translate("output.empty", language))
            return

        forced = str(forced_format or "").lower().strip()
        default_suffix = ".md" if forced != "txt" else ".txt"
        default_name = f"shelldeck_output{default_suffix}"
        if tab.client_mode_kind == "ollama_api" and tab.ollama_model:
            safe_model = re.sub(r"[^A-Za-z0-9_.-]+", "_", tab.ollama_model)
            default_name = f"ollama_{safe_model}{default_suffix}"

        text_filter = translate("terminal_ui.text_files", language) + " (*.txt)"
        all_filter = translate("terminal_ui.all_files", language) + " (*)"
        md_filter = "Markdown (*.md)"
        if forced == "txt":
            file_filter = ";;".join((text_filter, md_filter, all_filter))
        else:
            file_filter = ";;".join((md_filter, text_filter, all_filter))

        path, _ = QFileDialog.getSaveFileName(
            self,
            translate("ai.save_output", language),
            str(Path.cwd() / default_name),
            file_filter,
        )
        if not path:
            return

        try:
            Path(path).write_text(text, encoding="utf-8", newline="\n")
            self.show_status(translate("output.saved", language).format(path=path))
        except OSError as exc:
            self.show_status(translate("output.save_error", language).format(error=exc))

    def help_text(self):
        return f"""{APP_NAME} {APP_VERSION}

Übersicht
- ShellDeck Terminal ist eine tabbasierte Terminal-Oberfläche mit mehreren Shell-Backends, optionaler Terminal-Engine-Auswahl, Profilen, Workspaces, Split-/Rasteransichten, gespeicherten Pfaden und optionalem Ollama/KI-Modus.
- Jeder Terminal-Tab besitzt einen eigenen Shell-Prozess, eine eigene Befehlshistorie, einen erkannten Arbeitsordner und optional einen eigenen Client-/Ollama-Modus.
- Einstellungen wie Fenstergröße, Design, Schrift, Farben, Tabs, Workspaces, gespeicherte Pfade, Profile, KI-Menü, Vorbefehl-Leiste und History werden beim Beenden gespeichert und beim nächsten Start wiederhergestellt.
- Die App bleibt bewusst kontrolliert: Befehle werden erst ausgeführt, wenn du Enter, den Button oder „Einfügen + Ausführen“ verwendest.
- Die Hilfe (F1) oeffnet als eigenes, nicht-modales Fenster. Terminal und Handbuch lassen sich gleichzeitig bedienen, mit Themenindex, Suche und Zurueck-/Vorwaerts-Navigation.
- Mit "Nebeneinander" im Handbuch werden beide Fenster auf Wunsch nebeneinander angeordnet (das Terminal wird dabei normal vergroessert/verkleinert, ohne Ausgaben zu loeschen). Die Hilfe kann auch von Hand verschoben werden.
- Das Schliessen des Handbuchs beendet ShellDeck nicht. F1 blendet dasselbe Fenster mit der aktuellen Seite und Suche erneut ein.

Grundbedienung
- Gib unten im Eingabefeld einen Befehl ein und starte ihn mit Enter oder dem Button „Befehl ausführen“.
- Mehrere normale Befehle können mit Semikolon getrennt werden, zum Beispiel: cls; dir; git status.
- Ctrl+Enter fügt im unteren Eingabefeld eine neue Zeile ein.
- Pfeil hoch/runter blättert durch die History des aktuellen Tabs und setzt den Cursor ans Ende.
- cls oder clear leert zusätzlich direkt die sichtbare Terminal-Ausgabe.
- Ctrl+C unterbricht den laufenden Shell-Befehl oder beendet/unterbricht den aktiven Client-Modus.
- Reines Terminal: Ctrl+Shift+E (oder Rechtsklick in die Ausgabe) schaltet pro Tab um, sodass Befehle direkt im Ausgabebereich hinter dem Prompt eingegeben werden – wie in einer klassischen Konsole. Erneutes Umschalten bringt das separate Eingabefeld zurück; alle Befehle, Modi und die History funktionieren in beiden Ansichten gleich.

Schnellbefehle (Ansicht → Schnellbefehle → Leiste anzeigen / Buttons verwalten…)
- Bei der ersten Einrichtung werden zehn frei änderbare Befehlsbuttons angeboten.
- Für Linux, macOS, Windows-PowerShell und Windows-CMD werden die Standardbefehle entsprechend der aktiven Shell aufgelöst.
- Klick führt den gespeicherten Befehl aus. Rechtsklick bietet Bearbeiten, Duplizieren und Entfernen; +/− ergänzen/entfernen Buttons. Ziehen sortiert die Buttons um.
- Vollständiger Befehl im Tooltip; kurze Namen oder automatische Nummerierung; kompakte oder breite Beschriftung.
- Alle Einstellungen sind unter Ansicht → Schnellbefehle zusammengefasst: anzeigen, F8 ein-/ausklappen, Stecknadel, Position links/rechts, schmale Buttons und Verwaltung.
- Die Stecknadel 📌 hält die Leiste offen. Ohne Stecknadel wird sie nach Fokus-/Mausverlust eingeklappt; der schmale Randknopf oder F8 öffnet sie wieder.
- Für jeden Button lassen sich Vorbefehl und Ausführungsbestätigung unabhängig aktivieren. Standardmäßig sind beide deaktiviert.
- Für jeden Button kann optional die Ausführung in einem neuen Tab und ein eigener Shortcut gewählt werden. Die Kombination wird beim Drücken aufgenommen und auf doppelte/ bekannte reservierte Kürzel geprüft. Globale Kürzel fremder Anwendungen können je nach Betriebssystem/Desktop unbekannt bleiben.
- Laufende Programme, Passwortprompts und vorbereitete Eingaben bleiben geschützt. Schnellbefehle werden standardmäßig im aktuellen Tab ausgeführt. Im echten Bash-VT-Terminal wird der Befehl über die originale Readline-Eingabe bestätigt (einschließlich normalem Bash-Befehlsverlauf); cd, source und export bleiben in derselben Shell wirksam. Ein neuer Tab wird nur durch die eigene Button-Einstellung erstellt. Der frühere Sicherheitshinweis zum automatischen neuen Tab und sein Menüeintrag entfallen.
- Die Leiste ändert ausschließlich das Fensterlayout. PTY-Größenanpassung und VT-Reflow arbeiten unverändert; bereits ausgegebener Text darf bei Änderungen nicht verloren gehen.
- Konfiguration liegt dauerhaft in ShellDeckTerminal/quick_commands.json und wird bei Updates nicht überschrieben.
- Beim Bearbeiten eine Gruppe wählen oder einen neuen Gruppennamen eingeben (leer = Ungruppiert). Die Lupe in der Leiste filtert nach Gruppe und Suchtext; „Alle Gruppen“ und eine leere Suche zeigen alles. Der Filter gilt nur für die Anzeige, nicht für Tastenkürzel. Ziehen sortiert nur sichtbare Einträge. Im Filterdialog kann eine ganze Gruppe als JSON exportiert oder hinzugefügt werden; gleiche Gruppennamen werden zusammengeführt. Import führt nichts aus, entfernt Tastenkürzel und verlangt vor Ausführung eine Bestätigung. Maximal 250 Befehle; ungültige Dateien werden abgelehnt. Rechtsklick → In Befehlseditor übernehmen lädt den Befehl ohne Ausführung in den leeren Editor des aktiven Tabs; bei automatischer Speicherung oder vorhandenem Entwurf wird die Übernahme abgelehnt.
- In der Lupe Gruppenansicht und automatische Projektfilterung getrennt aktivieren. Gruppenüberschrift anklicken zum Ein-/Ausklappen; Befehle direkt ziehen: obere/untere Hälfte eines Befehls = davor/dahinter, Gruppenüberschrift = ans Ende. Gruppenwechsel nur bei gleicher Projektbindung; sonst den Befehl bearbeiten. Ziehen führt nichts aus. Rechtsklick auf eine benannte Überschrift oder Gruppe verwalten in der Lupe: umbenennen, auflösen (Befehle bleiben erhalten), einen lokalen Projektordner zuordnen oder lösen. Automatik zeigt globale und zum aktuellen Ordner passende Gruppen einschließlich Unterordnern. Projektgebundene Befehle und ihre Kürzel werden außerhalb des passenden Ordners oder bei unbekanntem Ordner abgelehnt; kein neuer Tab für diese Befehle. Linux nutzt den lokalen Shell-Ordner, andere Systeme den erfassten Tab-Ordner; kein Sicherheits-Sandboxing. Ordnerbindungen bleiben lokal, nicht im JSON-Export. Im Befehlseditor speichert Als Schnellbefehl speichern eine Kopie ohne Ausführung; Entwurf und Datei bleiben unverändert. Die Gruppenansicht ist standardmäßig aktiv. Befehle ohne Zuordnung erscheinen automatisch in der festen Gruppe „Ungruppiert“; diese bleibt global und kann nicht umbenannt oder aufgelöst werden. Die flache Ansicht bleibt wählbar. Den inneren Rand der geöffneten Schnellbefehlsleiste mit gedrückter linker Maustaste ziehen. Die Breite wird beim Loslassen gespeichert, getrennt für normale und kompakte Ansicht. Beim automatischen Einklappen bleibt die gespeicherte Breite erhalten.
- Ein Profil auswählen: vorhandenen Profil-Tab nutzen oder neu öffnen. Ausgabe vor Ausführung bereinigen (clear/cls). Zielprofil nicht vorhanden. Bitte Schnellbefehl bearbeiten. Zieltab nicht bereit. Bitte erneut ausführen, sobald die Shell frei ist. Profil mit Startaktion geöffnet. Schnellbefehl erst bei freier Shell erneut anklicken.
- Buttons verwalten… Mehrere Befehle markieren, Zielgruppe wählen und zuordnen. Gruppen können leer bleiben; beim Auflösen bleiben die Befehle unter Ungruppiert erhalten. Änderungen werden sofort gespeichert. Die Verwaltung führt keine Befehle aus.
- Unter Einstellungen → Schnellbefehle Position links, rechts, oben oder unten wählen. Horizontale Leisten scrollen seitwärts; die Befehle lassen sich auch dort ziehen. Leistenfarbe über Anwenden speichern. Gruppenfarbe in der Verwaltung und Befehlsfarbe sowie Symbol beim Bearbeiten eines Befehls einstellen; ↻ entfernt die eigene Farbe. Befehlsfarben haben Vorrang vor Gruppenfarben. Farben und Symbole ändern keine Befehle.
- Gruppen- oder Befehlsfarbe im Kontextmenü oder in der Verwaltung öffnen. Hintergrund und Text getrennt wählen; ohne eigene Textfarbe wird bei farbigem Hintergrund automatisch ein Kontrast gewählt. ↻ setzt den jeweiligen Wert zurück. Befehlsfarben haben Vorrang. Farben automatisch zuweisen: Bereich und Palette wählen; bestehende Farben bleiben standardmäßig erhalten. Die Vorschau zeigt das Ergebnis, OK speichert sofort und aktualisiert die Leiste.
- Unter Einstellungen → Schnellbefehle „Automatisch gruppieren“ öffnen. Analyse nach Name, Befehl, mit Fallback oder kombiniert wählen. Standardmäßig nur ungruppierte Befehle; fehlende Gruppen können erstellt und eingefärbt werden. Vorhandene Gruppen bevorzugen. Die Vorschau erlaubt manuelle Zielwahl; unklare Fälle bleiben unverändert und Projektbindungen bleiben geschützt. OK speichert sofort, Abbrechen ändert nichts. Rücknahme der letzten Gruppierung ist in derselben Sitzung möglich, solange die Schnellbefehlsdaten unverändert sind. Keine Befehle werden ausgeführt.

Vorbefehl-Leiste oben rechts
- Die Vorbefehl-Leiste sitzt rechts in der Menüleiste.
- „Vorbefehl aktiv“ bestimmt, ob der Vorbefehl vor normalen Eingaben ausgeführt wird.
- Im Eingabefeld daneben kannst du einen oder mehrere Vorbefehle eintragen; mehrere Vorbefehle werden mit Semikolon getrennt.
- Beispiel: oben cls, unten dir -> zuerst wird cls ausgeführt, danach dir.
- Im QProcess-Modus wirkt die Vorbefehl-Leiste auf normale Befehle aus dem unteren Eingabefeld und auf „Einfügen + Ausführen“. In einem echten lokalen Bash-PTY wird der Vorbefehl vor einem mit Enter bestaetigten Shell-Befehl ueber Readline ausgefuehrt; Eingaben an laufende interaktive Programme bleiben davon unberuehrt. Andere PTY-Shells benoetigen eigene Integrationen.
- Nach der Rückkehr eines erkannten Shell-Prompts – auch bei mehrfach aktivierten virtuellen Umgebungen – werden normale Eingaben wieder mit Vorbefehl ausgeführt.
- Während eine Anwendung tatsächlich auf Antworten wartet, bleibt die Eingabe roh; Vorbefehle werden dabei bewusst nicht angewendet.
- Im Client-Modus wird der Vorbefehl bewusst nicht angewendet, damit Python, SQL, Node oder Ollama keine unerwarteten Zusatzzeilen erhalten.
- Sichtbarkeit, Aktiv-Haken, aktueller Vorbefehl und die letzten Vorbefehle werden gespeichert.
- Ansicht → Vorbefehl-Leiste anzeigen blendet die Leiste ein oder aus.
- Ansicht → Letzte Befehle anzeigen ist nur im klassischen QProcess-Modus verfügbar. Bei echtem PTY/ConPTY bleibt die Leiste grundsätzlich verborgen; Pfeil hoch/runter und Strg+R verwaltet die Shell selbst.
- Ansicht → Reines Terminal schaltet den aktuellen Tab ohne Kontextmenü zwischen klassischer Eingabe und direkter Terminaleingabe um.
- Bei expliziter Wahl von „PTY/ConPTY – interaktiv“ zeigt ShellDeck mit verfuegbarem VT-Backend (pyte) automatisch das echte Terminalgitter. Die untere klassische Befehlseingabe, der Ausfuehren-Button und „Letzte Befehle“ werden in dieser Ansicht ausgeblendet; Tastatureingaben gehen direkt ans PTY. Beim Wechsel zur QProcess-Engine erscheint die klassische Eingabe wieder. Ohne verfuegbares VT-Backend bleibt die klassische Eingabe als sicherer Rueckfall sichtbar.

Datei-Menü
- Neuer Tab: öffnet einen neuen Terminal-Tab mit dem aktuell gewählten Standard-Backend.
- Neuer Tab mit Backend: öffnet direkt einen neuen Tab mit CMD, PowerShell, PowerShell 7, Git Bash, WSL, Bash, Zsh, Fish oder sh, sofern erkannt.
- Datei an aktuellen Prompt anhängen: liest eine Textdatei ein und hängt sie als Kontext an den aktuellen Prompt, besonders nützlich für Ollama-Chats.
- Aktuellen Tab schließen: beendet den Shell-Prozess des aktuellen Tabs und schließt den Tab.
- Tab duplizieren: öffnet einen neuen Tab mit gleichem Backend und ähnlichem Titel.
- Tab umbenennen: vergibt einen eigenen Tab-Namen.
- Beenden: speichert Einstellungen und beendet laufende Prozesse möglichst sauber.

Pfade-Menü
- Aktuellen Ordner speichern: speichert den zuletzt erkannten Arbeitsordner des aktuellen Tabs.
- Ordnerpfad manuell speichern: speichert einen gewählten oder eingetippten Ordner unter einem Namen.
- Gespeicherten Pfad löschen: entfernt einen gespeicherten Schnellzugriff.
- Standardordner für neue Tabs zurücksetzen: entfernt den festen Startordner.
- Ein gespeicherter Pfad kann im aktuellen Tab geöffnet, in einem neuen Tab geöffnet oder als Standardordner für neue Tabs gesetzt werden.
- Für WSL und Git Bash werden Windows-Pfade möglichst passend umgewandelt.

Profile-Menü
- Aktuellen Tab als Profil speichern: schlägt den Titel und Arbeitsordner des aktiven Tabs vor. Unter Linux wird der lokale Shell-Ordner direkt ermittelt, unabhängig vom Prompt. Name und Pfad sind vor dem Speichern sichtbar und änderbar. Wenn der Ordner nicht direkt bestätigt werden kann, bitte den Vorschlag prüfen.
- Profil bearbeiten: erlaubt das nachträgliche Ändern von Name, Tab-Titel, Arbeitsordner, Shell, Engine, Ansicht, Startbefehl und ggf. Ollama-Modell. Die Änderung gilt beim nächsten Öffnen; laufende Tabs werden nicht neu gestartet. Beim Speichern unter einem vorhandenen Namen wird vor dem Ersetzen nachgefragt.
- Profil in neuem Tab öffnen: startet ein gespeichertes Profil als neuen Tab.
- Profil löschen: entfernt gespeicherte Profile.
- Profile eignen sich für wiederkehrende Einzeltabs, zum Beispiel Projekt-Terminal, Python-REPL, Node-Konsole, SQL-Client oder Ollama-Chat.
- Ollama-Profile merken zusätzlich das verwendete Modell.

Workspaces-Menü
- Aktuellen Workspace speichern: speichert die aktuelle Tab-Zusammenstellung.
- Workspace laden: ersetzt die aktuellen Tabs durch den gespeicherten Workspace.
- Workspace löschen: entfernt gespeicherte Workspaces.
- Gespeichert werden Tab-Titel, Shell-Backend, Arbeitsordner, Befehls-History je Tab, Restore-Befehl, venv-Pfad, Layout-Bereich, entkoppelte Tabs, ausgewähltes Ollama-Modell und Standardordner.
- Workspaces sind für komplette Arbeitsumgebungen gedacht, zum Beispiel Visual Edit, Terminal-Projekt und Ollama nebeneinander.

Ansicht-Menü
- Vorbefehl-Leiste anzeigen: blendet das obere Vorbefehl-Feld ein oder aus.
- Letzte Befehle anzeigen: blendet die Befehlstabelle des aktuellen Tabs komplett ein oder aus.
- Letzte Befehle ausklappen: klappt die Tabelle unter der Terminalausgabe auf oder zu.
- Reines Terminal: schaltet den aktuellen Tab auf direkte Eingabe im Ausgabebereich um oder zurück.
- Einzelansicht: zeigt eine normale Tab-Fläche.
- 2er horizontal: zeigt zwei Bereiche links und rechts.
- 2er vertikal: zeigt zwei Bereiche oben und unten.
- 4er Raster: zeigt vier Bereiche.
- Aktuellen Tab verschieben nach: verschiebt den aktiven Tab gezielt in einen Layout-Bereich.
- Aktuellen Tab in nächste Ansicht verschieben: verschiebt den aktiven Tab zyklisch in den nächsten Bereich.
- Aktuellen Tab entkoppeln: verschiebt den Tab in ein separates Fenster.
- Aktuellen Tab wieder ins Hauptfenster koppeln: holt einen entkoppelten Tab zurück.
- Befehlseditor: Ansicht → Befehlseditor oder Rechtsklick im Terminal bzw. auf einen Tab. Enter erzeugt eine neue Zeile; Übernehmen bereitet Eingaben ohne Ausführung vor. Ausführen benötigt eine ausdrückliche Bestätigung und eine freie lokale Bash mit ShellDeck-Prompt, PTY und VT; Bash nach dem Update neu starten. Der aktivierte Vorbefehl kann auf Wunsch als erster Teil desselben Blocks ausgeführt werden. Nach Übernehmen gilt bei manuellem Enter die normale Vorbefehlseinstellung. Im klassischen Eingabefeld ist nur Übernehmen möglich; bei anderen Shells Entwurf kopieren oder als UTF-8-Datei speichern. Automatisch speichern neben Speichern ist zunächst aus. Beim Aktivieren eine Datei wählen; Änderungen werden automatisch gespeichert. Bei Dateikonflikt oder Fehler stoppt die Funktion. Beim Laden oder Verwerfen wird sie ausgeschaltet; die Datei bleibt erhalten. Nach Neustart den Entwurf manuell laden. Beim Schließen eines Tabs, Wechseln des Workspace oder Beenden wird vor Verlust eines ungespeicherten Entwurfs gewarnt. Während der kurzen Übergabe keine weiteren Terminaleingaben; Strg+C bricht ab. Ein abgebrochener Transfer kann vorbereiteten Text hinterlassen; vor Enter prüfen. Keine Passwörter in Entwürfen speichern. Zeilenenden werden zu LF normalisiert; Dateien bis 256 KiB, Übergabe bis 64 KiB. Das Kontextmenü im Entwurf verwendet die gewählte ShellDeck-Sprache; Löschen entfernt nur den markierten Text.
- Tab-Aktivitätsanzeige: per Rechtsklick auf den gewünschten Tab im Kontextmenü einzeln einschalten oder ausschalten. Neue Tabs und bisherige Tabs ohne gespeicherte Einzelauswahl sind inaktiv. Die Auswahl bleibt beim Wiederherstellen der Tabs und Workspaces erhalten. Die Tab-Miniaturvorschau wird weiterhin separat im Menü Ansicht eingeschaltet (standardmäßig aus). Die animierte Anzeige meldet laufende Vordergrundbefehle auch ohne Ausgabe; ein Haken oder Kreuz zeigt den bekannten Bash-Rückgabecode an, ein gelber Punkt neue Ausgabe in einem nicht sichtbaren Tab. Beim Anzeigen des Tabs werden Abschluss und neue Ausgabe quittiert. Der Statuskanal benötigt eine neu gestartete lokale PTY-Bash mit ShellDeck-Prompt; bei anderen Shells ist der Status eingeschränkt oder unbekannt. Hintergrundjobs nach Rückkehr zum Prompt werden nicht verfolgt. Die Vorschau erscheint nach 500 ms über einer Registerkarte und zeigt bis zu 24 Zeilen mit je 100 Zeichen des Terminalbereichs als Textminiatur, ohne Tabwechsel oder Eingabe. Sie wird höchstens viermal pro Sekunde geprüft und bei Änderungen aktualisiert. Keine Aufzeichnungen; beim Verlassen verschwindet sie. Bei vertraulichen Ausgaben die Vorschau deaktivieren.
- Im Menü Ansicht kann die Tab-Miniaturvorschau in Farbe separat aktiviert werden (standardmäßig aus). Sie zeigt die verfügbaren Text- und Hintergrundfarben; die Vorschau hat immer einen Rahmen.

Einstellungen-Menü
- Einstellungen öffnet direkt das zentrale Fenster mit dauerhaft gespeicherten App-Vorgaben: Schriftart, Farbschema und Design, Standardbefehl und Startordner, History und Scrollback, Vorbefehl, Profil-/Workspace-Übernahme, Systemintegration, KI-Menü sowie Shell, Engine, Terminalmodus und Startansicht für neue Tabs.
- Die Optionen sind dort in Kategorien gruppiert; die Suche findet Kategorien und Einstellungsgruppen. Der Startordner lässt sich setzen oder zurücksetzen.
- Design anpassen: bearbeitet Akzent, Hintergrund, Textfarbe, Eingabefeld, Terminal-Farben, Kontrast, Hintergrund-Deckkraft und Fenster-Transparenz.
- Shell-Prompt und Python-Umgebung besitzen im Design-Dialog eigene Farbwerte sowie eine Vorschau. "Lokalen PTY-Bash-Prompt automatisch faerben" wirkt nur bei neu gestarteten lokalen PTY-Bash-Tabs unter Linux/macOS. QProcess, SSH-Gegenseite, Windows-ConPTY und andere Shells erhalten keine automatische Prompt-Umstellung. ShellDeck-eigene, ab dieser Version neu erzeugte Prompt-Farbrollen werden im PTY-Renderer sofort umgefaerbt, auch im sichtbaren Verlauf; sonstige ANSI-Farben bleiben unveraendert. Die Farbauswahl zeigt eine Live-Vorschau und kann mit Abbrechen zurueckgesetzt werden. Die Bash-Startdatei ist temporaer und veraendert weder ~/.bashrc noch ~/.profile. Die Farbeingabe fuer Befehlsmarker/Fehler-Marker ersetzt keine Exitcode-Erkennung.
- Shell, Terminal und Ansicht für neue Tabs: speichert Shell-Backend, Engine, Terminalmodus und Standardaufteilung. Gespeicherte Profile, Workspaces und Tab-Einstellungen behalten ihre eigenen Werte.
- Aktuellen Tab einstellen: ändert nur Shell-Backend oder Engine des aktiven Tabs und damit nicht die persönlichen Vorgaben.
- Fehlende Backend-Pakete installieren: richtet optionale Backend-Abhängigkeiten ein.
- Terminalschrift: Ctrl+Mausrad (macOS: Cmd), Ctrl+Plus/Minus oder Ctrl+0 zum Zurücksetzen ändern standardmäßig nur den aktuellen Tab vorübergehend. Ohne Modifikator scrollt das Mausrad wie bisher. Im VT-Alternativbildschirm und bei aktiver Anwendungs-Maussteuerung bleiben die Eingaben beim Terminalprogramm. Eine neue globale Schriftwahl setzt den lokalen Zoom zurück.
- Unter Einstellungen → Erscheinungsbild → Terminalschriftzoom lassen sich Zoom, Schrittweite, alle Tabs, Wiederherstellung beim Neustart und Größenanzeige einstellen. Die globale Schrift bleibt unverändert. Im VT werden breite Zeichen über zwei Zellen gezeichnet; arabische und persische Wörter werden zusammen geformt. Bei unklarer Zuordnung, insbesondere RTL-Eingaben, bleibt der Bash-Mauscursor gesperrt. Gleich formatierte arabische und persische Wörter mit einem einzelnen Leerzeichen werden als Phrase geformt. Die visuelle Textauswahl bleibt eingeschränkt. Strg+C verwirft in Bash die noch nicht ausgeführte Eingabe. Die alte Zeile kann mit ^C sichtbar bleiben; ein neuer Prompt zeigt den Abbruch an. Ein Klick auf die aktuelle Cursorposition wird ebenfalls geprüft. Beim Markieren im VT werden breite Zeichen und zusammenhängend geformte RTL-Phrasen vollständig ausgewählt und in ihrer ursprünglichen logischen Reihenfolge kopiert. Eine buchstabengenaue Auswahl innerhalb solcher Phrasen ist noch nicht verfügbar. In gemischten Bash-Eingaben mit arabischen oder persischen Buchstaben ist ein Mausklick in eindeutig zuordenbaren Bereichen außerhalb der geformten RTL-Phrase möglich. Klicks innerhalb der Phrase bleiben gesperrt. Zahlen zwischen RTL-Wörtern und geeignete arabische Satzzeichen mit folgendem Leerzeichen können in derselben Phrase dargestellt werden. Solche Phrasen werden als Ganzes kopiert; Mausklicks zur Cursorbewegung innerhalb der Phrase bleiben gesperrt. Bei unterstützten RTL-Zahlenphrasen ist die Bash-Cursorbewegung per Mausklick außerhalb der Phrase möglich; innerhalb bleibt sie gesperrt. Ausnahme: Beim normalen Ziehen innerhalb einer einzelnen RTL-Phrase können eindeutig zugeordnete Schriftzeichengruppen einzeln markiert werden. Bei mehrdeutiger Zuordnung oder beim Verlassen der Phrase bleibt die Ganzphrasenauswahl; die Maus-Cursorbewegung innerhalb bleibt gesperrt. Ein einzelnes Zeichen markieren: mit der linken Maustaste innerhalb seiner sichtbaren Fläche kurz ziehen und loslassen. Ein einfacher Klick markiert nichts. Weitere Ausnahme: Strg+Klick (macOS: Cmd+Klick) kann in einem einzelnen arabischen oder persischen Wort zwischen eindeutig zugeordneten Schriftzeichengruppen positionieren. Dort zeigt ein schmaler Cursor die Einfügestelle. Wortgrenzen, Zahlenphrasen und unklare Positionen bleiben gesperrt. Diese Ausnahme gilt auch innerhalb einzelner Wörter einer rein arabischen oder persischen Phrase mit einfachen Leerzeichen, wenn das gesamte Schriftlayout eindeutig ist. Bei solchen einfachen RTL-Phrasen sind jetzt auch die beiden Seiten eines einzelnen Leerzeichens per Strg+Klick (macOS: Cmd) erreichbar. Es gilt die nächstgelegene eindeutige Schriftgrenze. Genau in der Mitte eines eindeutig zugeordneten Leerzeichens wird dessen rechte sichtbare Grenze gewählt. In komplexen Phrasen sind jetzt eindeutige Grenzen innerhalb von Wörtern und Zahlen erreichbar; Richtungswechsel, Satzzeichengrenzen außerhalb von Zahlen und mehrdeutige Positionen bleiben gesperrt. Auch ein eindeutig zugeordnetes einzelnes Leerzeichen zwischen Wörtern und Zahlen ist auf beiden Seiten erreichbar. In seiner Mitte gilt die rechte sichtbare Grenze. Der schmale RTL-Cursor blinkt wie der Blockcursor; die Pfeiltasten folgen weiterhin der logischen Bash-Zeichenreihenfolge, die bei RTL visuell umgekehrt erscheinen kann.
- Unter Einstellungen → Tastenkürzel direkt die gewünschte Taste drücken. F1–F12 mit oder ohne Strg, Alt oder Umschalt sowie Strg+Bild auf/ab sind belegbar, soweit nicht reserviert. Hilfe (Standard F1) und Schnellbefehlsleiste (Standard F8) sind ebenfalls konfigurierbar. Löschen deaktiviert ein Kürzel. Bekannte Systemkürzel (z. B. Alt+Tab), Terminalkürzel und doppelte Belegungen werden abgelehnt; fremde Desktopbelegungen sind nicht vollständig ermittelbar. Erkannte Passwort-/Interaktionsprompts und VT-Vollbildprogramme haben Vorrang. Anwenden oder OK speichert, Abbrechen verwirft nicht angewandte Änderungen. Vorheriger/Nächster Tab wechselt zyklisch im aktiven Bereich. Keine globalen Systemkürzel.
- Einstellungen: Einstellungen direkt in den Kategorien bearbeiten. Anwenden oder OK übernimmt die Änderungen aller geöffneten Seiten; Abbrechen verwirft nicht angewandte Änderungen. Gruppen-, Profil-, Workspace-Verwaltung, Aktionen für den aktuellen Tab und Systemaktionen wirken sofort nach ihrer eigenen Bestätigung.

KI-Menü und Ollama
- Das KI-Menü ist standardmäßig ausblendbar und wird über Einstellungen → KI → KI-Menü / Ollama aktivieren gesteuert.
- Neuer Ollama-Chat: startet einen neuen Ollama-API-Tab mit ausgewähltem Modell.
- Ollama-Modell wählen: liest verfügbare Modelle über ollama list aus und merkt das bevorzugte Modell.
- Ollama-Gespräch löschen: leert Ausgabe und Kontext des aktuellen Ollama-Tabs.
- Ollama-Kontext löschen: setzt nur den Modellkontext zurück, die sichtbare Ausgabe bleibt erhalten.
- Ollama-Systemprompt setzen: legt eine Rollen-/Verhaltensanweisung für den aktuellen Ollama-Tab fest und setzt den Kontext zurück.
- Ollama-Antwort stoppen: bricht eine laufende Ollama-Anfrage ab.
- Ollama-Chat als Markdown speichern: exportiert Verlauf, Modell und Systemprompt als Markdown.
- Aktuelle Ausgabe speichern: speichert die sichtbare Ausgabe des aktuellen Tabs.
- Markdown-Codeblöcke in Ollama-Antworten werden als Codekarten mit Kopieren-Schaltfläche dargestellt.

Interaktiver Client-Modus
- ollama run <modell> startet den stabilen Ollama-API-Prompt-Modus.
- python, py, python3 oder python -i startet einen direkten Python-Client, sofern verfügbar.
- node startet eine Node.js-Konsole.
- sqlite3, psql, mysql, mariadb und sqlcmd werden als SQL-/Datenbank-Clients erkannt.
- Im Client-Modus sendet das untere Eingabefeld rohe Zeilen direkt an den Client.
- Der Button ändert sich zu „An Client senden“ oder passend zum aktiven Client.
- /bye, /exit, exit, quit oder .exit beenden den Client-Modus, je nach Client.
- Semikolon-Aufteilung, cls/clear-Sonderbehandlung und Vorbefehl werden im Client-Modus nicht angewendet.


Ollama – erster Chat (Schritt für Schritt)
## Vorbereitung
1. Prüfe in einem normalen Terminal-Tab mit `ollama --version`, ob Ollama installiert und im PATH ist. Fehlermeldung 'Befehl nicht gefunden' bedeutet: Ollama erst installieren oder PATH korrigieren.
2. Prüfe mit `ollama list`, welche Modelle lokal vorhanden sind. Die Modellnamen mitsamt Tag (z. B. `gemma3:1b`) sind für ShellDeck wichtig.
3. Falls die Liste leer ist, lade in einem normalen Shell-Tab ein für dein System geeignetes Modell, z. B. mit `ollama pull gemma3:1b`. Die Verfügbarkeit des Modells hängt von deiner Ollama-Installation ab.
4. Stelle sicher, dass der lokale Ollama-Dienst läuft. ShellDeck verbindet sich für den eingebauten Chat mit `http://127.0.0.1:11434/api/generate` (lokale API). Auf Systemen ohne laufenden Dienst kann `ollama serve` nötig sein. Nicht doppelt starten, wenn der Dienst bereits läuft.
## In ShellDeck
5. Öffne `Einstellungen → KI → KI-Menü / Ollama aktivieren` und aktiviere den Eintrag. Danach erscheint das Menü `KI`.
6. Wähle `KI → Neuer Ollama-Chat`, dann ein lokal installiertes Modell. Es öffnet sich ein eigener Chat-Tab mit klassischem Eingabefeld, unabhängig davon, welche Terminal-Engine normale Tabs nutzen.
7. Schreibe unten eine Frage, zum Beispiel `Erkläre mir den Unterschied zwischen cd und pwd.`; sende sie mit Enter oder `An Ollama senden`.
8. Im Chat-Tab werden weitere Eingaben als Fragen an Ollama geschickt, nicht als Shell-Befehle. Zum Beenden ` /bye` (ohne das führende Leerzeichen), `exit` oder `quit` senden oder den Tab schließen.
## Zwei verschiedene Arbeitsweisen
- `KI → Neuer Ollama-Chat` nutzt die ShellDeck-eigene lokale HTTP-API mit Gesprächskontext, Systemprompt, Datei-Kontext und Chat-Export. Die Modellantwort erscheint formatiert im Chat-Tab.
- `ollama run <modell>` ist ein Konsolenbefehl: In einem echten PTY-/VT-Terminal läuft er als normales interaktives Shell-Programm. Das ist nicht automatisch derselbe Modus wie der eingebaute KI-Chat.
- Im klassischen ShellDeck-Befehlsfeld kann `ollama run <modell>` als ShellDeck-API-Client erkannt werden. Verwende für den eindeutig nachvollziehbaren Einstieg bevorzugt `KI → Neuer Ollama-Chat`.

Ollama – Modelle, Kontext und Systemprompt
## Modellwechsel und Diagnose
- `KI → Ollama-Modell wählen` liest die lokal installierten Modelle über `ollama list`. Das ausgewählte Modell gilt für neue Chats; ein bereits geöffneter Chat verwendet weiterhin sein beim Start gewähltes Modell.
- Wird kein Modell aufgelistet, prüfe `ollama list` in einem Shell-Tab. ShellDeck kann einen Namen manuell abfragen, lädt dadurch aber kein Modell herunter.
- `KI → Neuer Ollama-Chat` eröffnet einen neuen Dialogverlauf. Ein anderes Modell erhält einen eigenen Tab.
## Gedächtnis und Verhalten
- `KI → Ollama-Kontext löschen` leert nur den bisher an das Modell übergebenen Gesprächskontext im aktuellen Ollama-Tab; die sichtbaren Antworten bleiben stehen.
- `KI → Ollama-Gespräch löschen` leert Kontext und sichtbare Chat-Ausgabe des aktuellen Ollama-Tabs. Vorher gegebenenfalls als Markdown speichern.
- `KI → Ollama-Systemprompt setzen` legt eine Verhaltensanweisung für den aktuellen Ollama-Tab fest, z. B. `Antworte knapp auf Deutsch und gib Befehle nur mit Erklärung aus.` Danach wird der bisherige Modellkontext zurückgesetzt.
- Der Systemprompt steuert das Modell, ist aber keine technische Garantie gegen fehlerhafte oder riskante Antworten.
- `KI → Ollama-Antwort stoppen` beendet eine laufende Anfrage; danach kann erneut eine Frage gestellt werden.

Ollama – Dateien und Code im Chat
## Textdatei als Kontext
1. Wechsle in einen Ollama-API-Chat-Tab. Im klassischen Eingabefeld kann bereits eine Frage stehen, etwa `Erkläre mögliche Fehler in dieser Datei.`
2. Wähle `Datei → Datei an aktuellen Prompt anhängen` und suche eine Textdatei aus. Unterstützt sind unter anderem `.py`, `.txt`, `.md`, `.json`, `.sql` und `.csv`.
3. Die Datei wird als Textblock in das Eingabefeld übernommen; kontrolliere die Frage oberhalb des eingefügten Textes und sende den gesamten Prompt.
- ShellDeck hängt für diese Funktion reine Textdateien bis 200.000 Bytes an. Binärdateien und größere Dateien werden abgelehnt; diese Grenze ist nicht die Kontextfenstergröße des Modells.
- Vor dem Senden sensible Informationen (z. B. Zugangsdaten, private Schlüssel und personenbezogene Daten) aus dem Text entfernen. Auch ein lokal laufendes Modell benötigt sorgfältig gewählte Eingaben.
## Antworten verwenden
- Markdown-Codeblöcke erscheinen im Ollama-Chat als kopierbare Codekarten. Über das Kontextmenü der Ausgabe kann außerdem der letzte Codeblock kopiert werden.
- `KI → Ollama-Chat als Markdown speichern` exportiert sichtbaren Verlauf, Modellname und Systemprompt. Das speichert nicht zwangsläufig den internen Modellkontext.
- Von Ollama vorgeschlagene Shell-Befehle werden nicht automatisch ausgeführt. Prüfe sie, bevor du sie in einem Shell-Tab verwendest.

Ollama – häufige Fehler und Lösungen
## Problem: KI-Menü fehlt
- Öffne `Einstellungen → KI → KI-Menü / Ollama aktivieren`. Das Menü ist standardmäßig ausblendbar. Das Aktivieren installiert weder Ollama noch ein Modell.
## Problem: Kein Modell zur Auswahl
- Prüfe in einem Shell-Tab `ollama --version` und `ollama list`. Falls nichts installiert ist, lade ein passendes Modell mit `ollama pull <modell>` und öffne die Modellauswahl erneut.
- ShellDeck liest `ollama list` über das ausführbare Programm im PATH. Die Auswahlliste kann leer sein, obwohl ein anderer Ollama-Dienst auf einem anderen Rechner existiert.
## Problem: API nicht erreichbar / Verbindung verweigert
- Der eingebaute Chat spricht fest `127.0.0.1:11434` an. Prüfe, ob der Ollama-Dienst auf diesem Rechner läuft. `ollama list` allein garantiert nicht, dass der Server erreichbar ist.
- Wird Ollama in einem Container, über SSH oder auf einem anderen Port betrieben, erreicht die eingebaute ShellDeck-API diesen Dienst ohne entsprechende lokale Konfiguration nicht.
## Problem: Modell nicht gefunden
- Verwende exakt den Namen aus `ollama list`, einschließlich Tag (Beispiel: `gemma3:1b`). Ein Name im Auswahlfenster installiert das Modell nicht.
## Problem: Eingabefeld fehlt oder Eingaben gehen ans Terminal
- Ein normaler Tab im echten VT-Modus ist ein Terminal, kein Ollama-API-Chat. Öffne `KI → Neuer Ollama-Chat`; die API-Chat-Oberfläche nutzt ein sichtbares klassisches Eingabefeld.
## Problem: Antwort dauert lange, Abbruch oder leere Antwort
- Prüfe Modellgröße, verfügbare Ressourcen und ob Ollama gerade beschäftigt ist. ShellDeck wartet bei der API auf eine Antwort und bricht die Anfrage nach 180 Sekunden Timeout ab.
- Eine zweite Chatfrage wird im selben Tab erst angenommen, wenn die laufende Anfrage abgeschlossen oder gestoppt wurde. Verwende `KI → Ollama-Antwort stoppen` bei Bedarf.

Clients – Python, Node.js und Datenbanken
## Was bedeutet Client-Modus?
- ShellDeck kann interaktive Programme im klassischen Eingabemodus als eigenen Client-Prozess im aktuellen Tab starten. Danach wird das untere Eingabefeld an das Programm statt an die Shell gesendet. Der Vorbefehl bleibt für solche Client-Eingaben absichtlich deaktiviert.
- Im echten PTY/VT-Terminal werden interaktive Programme wie in einem normalen Terminal bedient. ShellDeck benötigt dort keinen zusätzlichen Client-Eingabedialog. Der Zustand der laufenden Shell bleibt von einem separat gestarteten Client zu unterscheiden.
## Python-REPL
1. Öffne einen normalen Shell-Tab mit klassischem Eingabefeld und gib `python3` ein (unter Windows z. B. `py` oder `python`, sofern installiert).
2. ShellDeck erkennt den direkten Python-Client, wenn die passende ausführbare Datei im PATH liegt; das Eingabefeld wird zu `An Python senden`.
3. Sende `print(1 + 1)` und kontrolliere die Ausgabe `2`. Mit `exit()` kannst du die Python-REPL beenden; auch die ShellDeck-Client-Beenden-Aktion ist verfügbar.
## Node.js-REPL
1. Starte mit `node`, falls Node.js installiert ist, und prüfe die Erkennung im Eingabebereich.
2. Gib `1 + 1` ein. Mit `.exit` beendest du den Node-Client.
## SQLite und Datenbanken
1. Starte für einen gefahrlosen Test `sqlite3 :memory:` (das sqlite3-Kommandozeilenprogramm muss installiert sein).
2. Gib `SELECT sqlite_version();` ein. Mit `.exit` verlässt du SQLite.
- Für PostgreSQL (`psql`), MySQL/MariaDB (`mysql`, `mariadb`) oder SQL Server (`sqlcmd`) sind die jeweiligen Programme, gültige Verbindungsdaten und eventuell Zugangsdaten nötig. ShellDeck richtet keine Datenbank ein.
- Nutze bei Datenbank-Clients die vorgesehenen Passwortabfragen; gib Passwörter möglichst nicht direkt in gespeicherten Shell-Befehlen oder Profilnamen an.
## Client verlassen
- Unterstützte direkte Clients können über `Client-Modus beenden` im Kontextmenü verlassen werden. In vielen Clients funktionieren zusätzlich `exit`, `quit` oder die programmeigene Beenden-Syntax (`exit()`, `.exit`, `\\q`).
- Nach dem Verlassen des Clients werden Eingaben wieder als Shell-Befehle behandelt. Im normalen Terminal-VT-Modus kehrt nach Ende des Programms ebenfalls die ursprüngliche Shell zurück.

Clients – typische Stolperfallen
- `python datei.py` ist die einmalige Ausführung eines Skripts und kein Python-REPL. Für eine interaktive Sitzung `python3`, `python` oder `python -i` verwenden.
- `node datei.js` ist keine interaktive Node-Konsole. Für die REPL `node` verwenden.
- Ein Client startet nur, wenn das entsprechende Programm verfügbar ist; prüfe zum Beispiel `python3 --version`, `node --version` und `sqlite3 -version` in einem Shell-Tab.
- Wenn Befehle im Client wie gewöhnliche Shell-Befehle aussehen, können sie trotzdem Client-Eingaben sein. Erst den Client beenden, dann `cd`, `ls`, `git` oder `source` wieder in der Shell verwenden.
- Ollama, Python und SQL haben unterschiedliche Beenden-Befehle und Kontextregeln. Der Vorbefehl der normalen Shell wird in Client-Eingaben bewusst nicht eingeschoben.
- `source .venv/bin/activate` gehört zur Shell und nicht in die Python-REPL. Führe die Aktivierung im aktuellen Shell-Tab vor dem Start von `python3` aus.

Kontextmenüs
- Rechtsklick im unteren Eingabefeld: Kopieren, Einfügen, Einfügen + Ausführen, Ausschneiden, Alles auswählen, Datei anhängen, Neuer Tab, Tab duplizieren, Tab umbenennen, Befehlspalette, Tab-Ordner aktualisieren, Client-Modus beenden und aktuellen Tab schließen.
- Einfügen + Ausführen übernimmt den Text aus der Zwischenablage in das Eingabefeld und startet ihn sofort. Ist der Vorbefehl sichtbar und aktiv, läuft er vorher.
- Rechtsklick in QProcess-Ausgabe oder VT-Gitter: Auswahl kopieren, ganzen vorhandenen Verlauf kopieren, Steuerzeichen bereinigen, Text/Markdown exportieren, Suche sowie Tab-Aktionen. PTY-Suche zeigt eine schreibgeschützte Momentaufnahme; VT-Diagnose bleibt separat erreichbar.
- VT-Kontextmenü unten: „ShellDeck neu starten + Startaufzeichnung …“ zeichnet die erste PTY-Ausgabe ab Shell-Start auf (nach Bestätigung). Währenddessen zeigt das Terminal ein schwebendes „● REC“ mit „■ Stopp“ zum sofortigen Beenden und Speichern. Rohdaten können vertrauliche Inhalte enthalten; vor dem Weitergeben prüfen. PTY-Ausgabe leeren ist nicht mit einem QProcess-Textfeld gleichzusetzen.
- Im Ollama-Ausgabefeld gibt es zusätzlich Ollama-Antwort stoppen, letzten Codeblock kopieren und Ollama-Chat als Markdown speichern.
- Rechtsklick auf die Tab-Leiste: Neuer Tab, Tab duplizieren, Tab umbenennen, Tab-Ordner aktualisieren, in Ansicht verschieben, in nächste Ansicht verschieben, Tab entkoppeln/wieder koppeln und Tab schließen.

Ausgabe, Suche und Export
- Ctrl+F sucht in der Ausgabe des aktuellen Tabs (PTY: begrenzter VT-Verlauf als schreibgeschützte Momentaufnahme).
- F3 springt zum nächsten Treffer, Shift+F3 zum vorherigen Treffer.
- Ausgabe kann als Text oder Markdown gespeichert werden. Im echten PTY-Terminal werden dafür der erhaltene normale VT-Scrollback und der normale Bildschirm verwendet; TUI-Alternativbildschirm und bereits verworfene History gehören nicht zum Export.
- Kopieren ohne Steuerzeichen entfernt ANSI-/Terminal-Steuerzeichen aus der kopierten Ausgabe.
- Ausgabe leeren entfernt nur den sichtbaren Inhalt, nicht den laufenden Prozess.
- Umfangreiche Ausgaben werden in der klassischen Ansicht zeitbudgetiert und farbgetreu gebündelt eingefügt. Die Begrenzung des angezeigten Scrollbacks wirkt nicht auf die noch wartende Prozessausgabe.
- Bei PTY/ConPTY werden Lesesignale einzeln bestaetigt; ab rund 1 Mi noch nicht angezeigten Zeichen pausiert das Lesen bis auf 256 Ki Rueckstau. Dadurch entstehen keine unbegrenzt wartenden Reader-Signale.
- QProcess-Shells lesen stdout/stderr in maximal 32-KiB-Schritten. Bei grossem Rueckstau im GUI-Ausgabepuffer pausiert das Abholen; nach Entlastung folgen die verbleibenden Bytes. Die Qt-internen Pipe-Puffer bleiben davon unberuehrt: Es gibt noch keine harte Speichergrenze fuer QProcess.

Befehlspalette
- Ctrl+Shift+P öffnet die Befehlspalette.
- Aktionen lassen sich per Suchtext filtern, zum Beispiel Tab, Backend, Pfad, Profil, Workspace, Ollama, Systemprompt, Ausgabe oder Suche.
- Gespeicherte Pfade, Profile und Workspaces erscheinen automatisch als Aktionen.

Backends und Terminal-Engine
- Unterstützt werden je nach System CMD, PowerShell, PowerShell 7, Git Bash, WSL, Bash, Zsh, Fish und sh.
- Nicht installierte Backends werden nicht oder nur eingeschränkt angeboten.
- Das Backend kann pro neuem Tab gewählt werden.
- Einstellungen → Terminal-Engine wählt die interne Ausführungsart für neu gestartete Tabs.
- Automatisch – empfohlen: nutzt nach Moeglichkeit unter Linux/macOS POSIX-PTY und unter Windows ConPTY. Nur wenn die Voraussetzungen fehlen, nutzt ShellDeck den QProcess-Kompatibilitaetsmodus.
- PTY/ConPTY – interaktiv: echte Shell-Sitzungen mit Terminalsteuerung, geeignet auch fuer Vollbildprogramme wie vim, nano und htop. Die Verfuegbarkeit richtet sich nach dem Betriebssystem und den installierten Komponenten (unter Windows unter anderem pywinpty, fuer VT-Darstellung pyte). Nicht jede Shell und jedes fremde Programm wurde auf jeder Plattform vollstaendig geprueft.
- QProcess – kompatibel: alternative, zeilenorientierte Befehlsausfuehrung, wenn eine PTY/ConPTY-Sitzung nicht moeglich oder nicht erwuenscht ist. Vollbild-Terminalprogramme sind hier eingeschraenkt.
- Beim Öffnen gespeicherter Pfade wird der passende cd-Befehl für das jeweilige Backend erzeugt.

Virtuelle Umgebungen und Restore
- ShellDeck versucht Arbeitsordner und virtuelle Python-Umgebungen zu merken.
- Bei Workspaces werden Restore-Befehle und venv-Pfade je Tab gespeichert.
- Beim Laden eines Workspace kann ein erkannter Aktivierungsbefehl erneut ausgeführt werden.
- Die Funktion ist bewusst allgemein gehalten und hängt vom Backend und vom sichtbaren Shell-Prompt ab.

ShellDeck Shell – Befehle und Diagnose
- Diese Befehle gelten, wenn im aktuellen Tab das Backend „ShellDeck Shell“ ausgewählt ist. Bash, Zsh, Fish und andere Backends verwenden ihre eigene Shell-Hilfe.
- Temporäre Umgebungsvariablen vor externen Befehlen: NAME=WERT programm, auch mehrere Werte und z. B. NAME="mit Leerzeichen" python -m pytest. Jede Pipe-Stufe erhält ihre eigenen Werte; nach dem Befehl bleibt die bisherige Umgebung erhalten. NAME=WERT ohne Befehl setzt eine Shell-Variable wie set. Präfixe vor zustandsändernden internen Befehlen und Shell-Funktionen sind nicht unterstützt; die Shell ist kein vollständiger Bash-Ersatz.
- Linux/macOS: im Projektordner `source .venv/bin/activate`; Windows: `source .venv/Scripts/activate`. Wenn die venv anderswo liegt, den passenden relativen oder absoluten Pfad einsetzen.
- Nach erfolgreicher Aktivierung zeigt ShellDeck im Prompt `(.venv)` (oder den Namen der Umgebung). `venv info` bzw. `venv status` zeigt zusätzlich Status, Pfad, Interpreter und erkannte Python-Version.
- `deactivate` beendet die aktive venv. `diagnose venv` prüft den venv-Zustand, `diagnose python` zeigt die Python-Auflösung, `diagnose path` listet PATH-Verzeichnisse samt Existenz und `diagnose shell` zeigt Shell-/Systemdaten. `diagnose` führt die allgemeine Zusammenfassung aus.
- Python unabhängig prüfen (Linux/macOS): `python3 -c 'import sys; print(sys.executable); print(sys.prefix); print(sys.base_prefix)'`. Eine aktive venv verwendet üblicherweise einen Interpreter innerhalb ihres Ordners; `sys.prefix` zeigt auf die venv und unterscheidet sich von `sys.base_prefix`. Unter Windows kann der Befehl `python` statt `python3` heißen.
- `help`, `help venv`, `help diagnose` und `help wait` zeigen die ShellDeck-Shell-Hilfe direkt im Terminal; für die drei Detailthemen funktioniert auch `venv --help`, `diagnose --help` oder `wait --help`.
- `jobs` zeigt Hintergrundjobs dieser Shell. `wait` wartet auf alle noch geführten Jobs, `wait JOB_ID` auf eine einzelne ID aus `jobs`.
- `ping localhost` ist ein externes Systemprogramm und wird mit Ctrl+C beendet. `ifconfig` ist auf vielen Systemen nicht vorinstalliert; ShellDeck stellt es nicht selbst bereit. `ip address` kann unter Linux eine Alternative sein, sofern `ip` installiert ist.
- Wenn ein eingebauter Befehl wie `venv info` als „shell host error: No such file or directory“ erscheint, läuft wahrscheinlich eine ältere Rust-Shell-Datei. Für die installierte App muss `shelldeck-shell` neu gebaut und im Paket unter `bin/shelldeck-shell` (Windows: `bin/shelldeck-shell.exe`) mitgeliefert und installiert werden; danach ShellDeck neu starten.

Gespeicherte Daten
- Allgemeine Einstellungen werden über die Anwendungseinstellungen gespeichert.
- Workspaces liegen zusätzlich als JSON-Datei im ShellDeckTerminal-Konfigurationsordner.
- Der Vorbefehl-Zustand wird zusätzlich robust in pre_command.json gespeichert.
- Gespeichert werden unter anderem Fensterzustand, Design, Tabs, Tab-History, Pfade, Profile, Workspaces, KI-Menü-Zustand, Vorbefehl-Sichtbarkeit, Vorbefehl-Aktivierung und Vorbefehl-Historie.

Tastenkürzel
- F8: Schnellbefehlsleiste öffnen oder schließen. Weitere Einstellungen unter Ansicht → Schnellbefehle.
- F1: Hilfe als eigenstaendiges Fenster oeffnen oder wieder anzeigen (ohne das Terminal zu sperren).
- Ctrl+T: Neuer Tab.
- Ctrl+W: Aktuellen Tab schließen.
- Ctrl+D: Aktuellen Tab duplizieren.
- F2: Aktuellen Tab umbenennen.
- Ctrl+Q: App beenden.
- Ctrl+F: Ausgabe im aktuellen Tab durchsuchen.
- Ctrl+Shift+P: Befehlspalette öffnen.
- F3: nächsten Suchtreffer anzeigen.
- Shift+F3: vorherigen Suchtreffer anzeigen.
- Ctrl+C: laufenden Befehl oder aktiven Client im aktuellen Tab unterbrechen.
- Enter: Befehl ausführen oder Eingabe an aktiven Client senden.
- Ctrl+Enter: neue Zeile im Eingabefeld einfügen.
- Pfeil hoch: vorherigen Befehl aus der History laden, Cursor ans Ende setzen.
- Pfeil runter: nächsten Befehl aus der History laden, Cursor ans Ende setzen.
- Die obige Liste nennt Standardbelegungen. Die verwalteten Kürzel können unter Einstellungen → Tastenkürzel geändert oder deaktiviert werden.

Modulare Dateien
- src/main.py enthält aktuell die Hauptoberfläche und Terminal-Logik.
- src/shelldeck_profiles.py enthält die Datenlogik für Tab-Profile.
- src/shelldeck_workspaces.py enthält die Datenlogik für Workspaces.
- src/shelldeck_ollama.py enthält Hilfsfunktionen für Ollama.
- src/shelldeck_markdown.py rendert sichere Markdown-/Codeblock-Ausgabe für Ollama-Antworten.
- src/shelldeck_file_context.py liest Textdateien als Prompt-Kontext.
- src/shelldeck_cli.py wertet Kommandozeilenargumente aus (--working-directory, --new-tab, -e/--execute).
- src/shelldeck_system_integration.py kapselt die Linux-/Windows-Systemintegration (update-alternatives bzw. Explorer-Kontextmenue).

Kommandozeile
- shelldeck --working-directory PFAD startet ShellDeck mit einem Tab im angegebenen Ordner (~, Umgebungsvariablen und relative Pfade werden aufgeloest).
- Existiert der Ordner nicht, startet ShellDeck trotzdem, meldet dies und faellt auf das Standardverzeichnis zurueck.
- shelldeck --new-tab PFAD oeffnet einen Tab im angegebenen Ordner. Ohne vorhandene Single-Instance-Loesung wird dafuer eine neue ShellDeck-Instanz gestartet.
- shelldeck -e BEFEHL bzw. shelldeck --execute BEFEHL fuehrt den nachfolgenden Befehl im Terminal aus; alle Folgeargumente gehoeren zum Befehl.
- --working-directory und -e lassen sich kombinieren: zuerst wird der Ordner gesetzt, dann der Befehl ausgefuehrt.
- Beispiele: shelldeck --working-directory "/home/torsten/Meine Projekte" | shelldeck -e git status | shelldeck --working-directory /tmp -e pwd

Systemintegration (Einstellungen -> Systemintegration...)
- Linux: ShellDeck kann als auswaehlbare x-terminal-emulator-Alternative registriert werden. ShellDeck wird dadurch NICHT automatisch zum Standard.
- Das Standardterminal waehlt man selbst mit: sudo update-alternatives --config x-terminal-emulator (jederzeit umkehrbar).
- Dateimanager verhalten sich unterschiedlich: nur wer das Terminal ueber x-terminal-emulator startet (z.B. Caja/MATE), uebernimmt die Auswahl automatisch.
- Windows: Der Explorer-Eintrag "In ShellDeck öffnen" (Ordner, Ordnerhintergrund, optional Laufwerke) kann installiert und entfernt werden; unter Windows 11 ggf. unter "Weitere Optionen anzeigen".
- Bei ausdrücklicher Installation des Explorer-Eintrags in ShellDeck wird dessen Beschriftung in der gewählten Oberflächensprache gespeichert. Für ältere oder vom Installer angelegte Einträge installiere den Eintrag in ShellDeck erneut und wähle dabei den gewünschten Laufwerksumfang. Ein Sprachwechsel allein ändert die Registry nicht.
- Die Windows-Integration macht ShellDeck NICHT zum nativen Standard-Terminalhost (Konsolendelegierung ist ein separates Projekt).
- Systemaenderungen erfolgen nie automatisch beim Start, sondern nur auf ausdrueckliche Aktion.

Echtes Terminal (VT)
- Ansicht -> "Echtes Terminal (VT)" schaltet den aktuellen Tab auf echte VT/ANSI-Darstellung; Vollbild-Programme wie vim, htop, less oder nano funktionieren dann korrekt.
- Automatik: Im bestehenden PTY-Tab aktiviert ShellDeck fuer einen eindeutig gestarteten oder sicher erkannten lokalen Vordergrundjob (z.B. vim, nano, htop, btop, mc, tmux) selbststaendig den echten VT-Modus, ohne die Shell neu zu starten. Andere Tabs bleiben unveraendert. QProcess wird aus Sicherheitsgruenden nicht automatisch neu gestartet. Das Ausschalten per Hand bleibt fuer das aktuelle Vordergrundprogramm wirksam.
- Bei erkanntem lokalem Vordergrundprogramm (Linux/macOS-PTY: vim/vi/nvim, nano, htop, top, less/more, man, watch, btop, micro, mc, tmux, screen) erscheint eine kleine Leiste mit Beenden bzw. Trennen und einer durchsuchbaren, thematisch geordneten Programmhilfe. Diese erlaeutert Navigation, Bearbeitung, Speicherung und sichere Beendigung, soweit vom Programm unterstuetzt; benutzerdefinierte Hilfen koennen optionale JSON-Kapitel haben. Tasten koennen je nach Version und Konfiguration abweichen. Tmux/Screen werden ueber die Standard-Prefix-Tasten getrennt und nicht beendet. Vim wird ohne Datenverlustversuch beendet (:q); Verwerfen erfordert eine Bestaetigung. Ohne sichere Erkennung bleibt die Leiste verborgen (auch bei Windows/ConPTY).
- Diese Programme nicht in der klassischen Textansicht ausfuehren: Sie sendet zwar PTY-Eingaben, interpretiert aber keine vollstaendigen VT-Cursor- und Screen-Sequenzen.
- Wiederholte interaktive Rueckfragen duerfen eingegebene Antworten nicht loeschen; im klassischen Modus werden Fenstergroessenwechsel gebuendelt an das PTY gemeldet.
- Voraussetzung: das optionale Paket pyte (pip install pyte) und die PTY-Engine (wird bei Bedarf automatisch aktiviert). Fehlt pyte, bleibt die klassische Ansicht.
- Normal ohne Mausmodus: Text markieren und kopieren, Kontextmenue, Mittelklick-Einfuegen und lokaler Scrollback. Bei explizitem xterm-SGR 1006 + Mausmodus 1000/1002/1003 werden Klicks, Ziehen und Mausrad an das laufende VT-Programm gesendet (nur betroffener Tab). Shift+Ziehen/Rechtsklick erzwingt lokale Auswahl/Kontextmenue; Shift+Mausrad erzwingt den lokalen Verlauf nur auf dem normalen Shell-Bildschirm. Im alternativen Vollbildschirm bleibt der Shell-Verlauf unveraendert; xterm-Modus 1007 setzt das Rad optional in Pfeiltasten um. Ctrl+Shift+C/V und Ctrl+Insert/Shift+Insert bleiben Zwischenablage-Kuerzel; Ctrl+C/V gehen an das Programm. Aeltere Mausprotokolle sind noch nicht implementiert.
- In ShellDeck Shell markiert normales Ziehen auch am Eingabeprompt Text; Strg+Linksklick setzt dort den Reedline-Eingabecursor. Doppelklick markiert ein Wort, Dreifachklick eine sichtbare Zeile. Über den Fensterrand ziehen blättert im vorhandenen Verlauf; Rechtsklick bietet Kopieren und die Auswahl des gesamten gespeicherten Terminalverlaufs. Bereits kopierbar gehaltene Auswahl bleibt bei neuer Ausgabe erhalten, solange kein explizites Löschen erfolgt. Bei Programmen mit eigenem Mausmodus gelten die Umschalt-Ausnahmen weiterhin. Nach dem Update muss die Rust-Shell neu gebaut werden.
- Maus-Cursor: Strg+Linksklick (macOS: Cmd+Linksklick) in ShellDeck Shell (Reedline, alle Plattformen) oder lokaler Bash 4.4+ unter Linux/macOS mit PTY, VT und ShellDeck-Prompt. Bash unterstützt sichtbare ASCII-Eingaben mit echten Zeilenumbrüchen, Leerzeilen und erkennbaren automatischen Umbrüchen. Readline prüft Befehl und bisherige Position und bestätigt die Änderung. Keine Ausführung durch den Klick; bei Ablehnung Statushinweis. PowerShell/CMD, Git Bash/WSL, Zsh und Fish benötigen noch eigene Cursorbrücken. Windows/macOS praktisch separat prüfen. Bash-Tabs nach dem Update neu öffnen.
- Fortschrittsausgaben (Git, pip, npm usw.): Für zeilenweises Überschreiben muss Echtes Terminal (VT/PTY bzw. ConPTY) aktiv sein. Die klassische Textansicht ist keine vollständige VT-Emulation. Bei Abbruch Strg+C, Rückgabecode in ShellDeck Shell mit echo $? prüfen.
- Vim/Htop/Nano und andere Vollbildprogramme benutzen ein separates, verlaufsfreies Bildschirmgitter (DECSET 47/1047/1049). Nach dem Beenden wird der normale Shell-Bildschirm wiederhergestellt. Mehrere Tabs verwenden unabhaengige Bildschirmzustände.
- Die VT-Zellzeichnung verwendet wiederverwendete Schriftvarianten und einen begrenzten Farbcache; bei kleinen Aenderungen werden nur betroffene Zeilen neu gezeichnet. Bei einer Groessenaenderung wird dagegen die gesamte VT-Flaeche neu gezeichnet und nur die aktive VT-Gittergroesse an das PTY gemeldet. VT- und klassische Scrollback-Grenze werden getrennt eingestellt und gespeichert.
- "Reines Terminal" und "Echtes Terminal" schliessen sich pro Tab aus. Die zeilenbasierten Zusatzfunktionen (Befehls-Tabelle, Prompt-Leiste, KI-Prompt) gehoeren zum klassischen Modus und bleiben dort erhalten.

{vt_diagnostics_help_section()}
Hinweise
- Fuer die normale Terminalnutzung ist die automatische PTY/ConPTY-Auswahl empfohlen. QProcess bleibt fuer kompatible, zeilenorientierte Ausfuehrung verfuegbar. Bei nicht unterstuetzten Terminalfunktionen oder fehlenden Komponenten kann der Funktionsumfang abweichen.
- Welche Backends, Clients und Ollama-Modelle nutzbar sind, hängt davon ab, was auf dem System installiert ist.
- Befehle werden nur dann zum Rückgängig-Machen angeboten, wenn ShellDeck einen einfachen sicheren Fall erkennt, z.B. mkdir für einen Ordner. Ist der Ordner nicht mehr leer, fragt ShellDeck vor dem Löschen ausdrücklich nach.
- Unter Linux funktioniert die App grundsätzlich mit PySide6 und verfügbaren Shells wie bash, zsh, fish oder sh.
"""

    def _show_read_only_help_dialog(self, title, contents):
        """Gemeinsame schreibgeschuetzte Hilfe; greift niemals in PTY/Jobs ein."""
        dialog = QDialog(self)
        dialog.setWindowTitle(title)
        dialog.resize(760, 620)
        layout = QVBoxLayout(dialog)

        text = QTextEdit(dialog)
        text.setReadOnly(True)
        text.setPlainText(contents)
        layout.addWidget(text)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, dialog)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText(translate("dialog.close", getattr(self, "ui_language", "de")))
        buttons.rejected.connect(dialog.reject)
        buttons.accepted.connect(dialog.accept)
        layout.addWidget(buttons)
        dialog.exec()

    def refresh_terminal_engine_tooltip(self):
        combo = self.terminal_engine_combo
        language = self.ui_language
        # Show the OS-specific engine name, as before, when PTY is selected.
        engine = self.terminal_engine_label("pty") if combo.currentData() == "pty" else combo.currentText()
        combo.setToolTip(translate("toolbar.tip_engine_current", language).format(engine=engine)
                         + "\n\n" + translate("toolbar.tip_engine_auto", language))

    def refresh_toolbar_language(self):
        """Change labels only. Never invoke engine switches or command handlers."""
        if not hasattr(self, "pre_command_input"):
            return  # the first menu refresh precedes toolbar construction
        language = self.ui_language
        for combo, labels in (
            (self.terminal_engine_combo, (
                ("auto", translate("toolbar.engine_auto", language)),
                ("qprocess", translate("toolbar.engine_qprocess", language)),
                ("pty", translate("toolbar.engine_pty", language)),
            )),
            (self.qprocess_bash_combo, (
                ("classic", translate("toolbar.bash_classic", language)),
                ("batch", translate("toolbar.bash_batch", language)),
            )),
        ):
            previous = combo.blockSignals(True)
            try:
                for value, label in labels:
                    index = combo.findData(value)
                    if index >= 0:
                        combo.setItemText(index, label)
            finally:
                combo.blockSignals(previous)
        self.refresh_terminal_engine_tooltip()
        self.qprocess_bash_combo.setToolTip(translate("toolbar.tip_bash", language))
        self.pre_command_enabled_checkbox.setText(translate("toolbar.pre_active", language))
        self.pre_command_enabled_checkbox.setToolTip(translate("toolbar.tip_pre", language))
        self.pre_command_input.setToolTip(translate("toolbar.tip_pre_text", language))
        editor = self.pre_command_input.lineEdit()
        if editor is not None:
            editor.setPlaceholderText(translate("toolbar.pre_placeholder", language))

    def refresh_language_labels(self):
        refresh_direction = getattr(self, "refresh_ui_direction", None)
        if callable(refresh_direction):
            refresh_direction()
        update_labels(self._language_targets, self.ui_language)
        manager = getattr(self, "shortcut_manager", None)
        if manager is not None:
            manager.refresh_language()
        monitor = getattr(self, "tab_monitor", None)
        if monitor is not None:
            monitor.refresh_language()
        refresh_toolbar = getattr(self, "refresh_toolbar_language", None)
        if callable(refresh_toolbar):
            refresh_toolbar()
        if getattr(self, "_localized_menus_ready", False):
            self.rebuild_saved_paths_menu()
            self.rebuild_profiles_menu()
            self.rebuild_workspaces_menu()
            self.rebuild_new_backend_tab_menu()
            self.rebuild_move_view_menu()
        self.language_actions[self.ui_language].setChecked(True)
        for code, action in self.language_actions.items():
            action.setToolTip(translate("tip.language_choice", code))
        if self._help_window is not None:
            self._help_window.set_ui_language(self.ui_language)
        history = getattr(self, "command_history_dialog", None)
        if history is not None:
            history.set_ui_language(self.ui_language)
        dock = getattr(self, "quick_commands_dock", None)
        if dock is not None:
            dock.set_ui_language(self.ui_language)
        pane_widgets = getattr(self, "terminal_tab_widgets", None)
        if callable(pane_widgets):
            for widget in pane_widgets():
                button = widget.cornerWidget(Qt.Corner.TopRightCorner)
                if button is not None:
                    button.setToolTip(translate("status.new_pane_tab", self.ui_language))
        all_tabs = getattr(self, "all_terminal_tabs", None)
        if callable(all_tabs):
            for _, _, tab in all_tabs():
                refresh_client = getattr(tab, "refresh_client_language", None)
                if callable(refresh_client):
                    refresh_client()
                refresh_terminal = getattr(tab, "refresh_terminal_language", None)
                if callable(refresh_terminal):
                    refresh_terminal()

    def refresh_ui_direction(self):
        self._direction_scope.set_language(self.ui_language)
        for window in self.detached_windows:
            apply_ui_direction(window, self.ui_language)

    def change_ui_language(self, language):
        if language == self.ui_language or language not in LANGUAGES:
            return
        try:
            save_language(self.language_store_file, language)
        except OSError:
            self.language_actions[self.ui_language].setChecked(True)
            localized_warning(self, APP_NAME, translate("language.save_error", self.ui_language), self.ui_language)
            return
        self.ui_language = language
        self.refresh_language_labels()

    def show_help_dialog(self):
        """F1: Handbuch separat zeigen, ohne die laufende Shell zu blockieren."""
        if self._help_window is None:
            self._help_window = ShellDeckHelpDialog(self.help_text(), self)
            self._help_window.set_ui_language(self.ui_language)
        dialog = self._help_window
        if dialog.isMinimized():
            dialog.showNormal()
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()

    def show_vt_diagnostics_help_dialog(self):
        from shelldeck_vt_diagnostics_help_283 import localized_vt_diagnostics_help_section
        language = getattr(self, "ui_language", "de")
        self._show_read_only_help_dialog(
            translate("status.diag_help_title", language) + f" — {APP_NAME}",
            localized_vt_diagnostics_help_section(language),
        )

    def show_about_dialog(self):
        dialog = QDialog(self)
        language = getattr(self, "ui_language", "de")
        dialog.setWindowTitle(translate("help.about", language) + f" {APP_NAME}")
        dialog.resize(520, 300)
        layout = QVBoxLayout(dialog)

        files = ("shelldeck_profiles.py, shelldeck_workspaces.py, shelldeck_ollama.py, "
                 "shelldeck_file_context.py, shelldeck_markdown.py")
        label = QLabel(
            f"<h2>{APP_NAME}</h2>"
            f"<p><b>{translate('status.about_version', language)}:</b> {APP_VERSION}</p>"
            f"<p>{translate('status.about_features', language)}</p>"
            f"<p>{translate('status.about_execution', language)}</p>"
            f"<p>{translate('status.about_files', language).format(files=files)}</p>",
            dialog,
        )
        label.setWordWrap(True)
        layout.addWidget(label)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, dialog)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText(translate("dialog.close", getattr(self, "ui_language", "de")))
        buttons.rejected.connect(dialog.reject)
        buttons.accepted.connect(dialog.accept)
        layout.addWidget(buttons)
        dialog.exec()


    def set_carry_over_profiles_on_exit(self, enabled):
        self.carry_over_profiles_on_exit = bool(enabled)
        self.save_settings()

    def set_carry_over_workspaces_on_exit(self, enabled):
        self.carry_over_workspaces_on_exit = bool(enabled)
        self.save_settings()

    def load_command_history(self):
        self.command_history_entries = []
        try:
            data = json.loads(self.command_history_store_file.read_text(encoding="utf-8"))
            entries = data.get("entries", []) if isinstance(data, dict) else []
            if isinstance(entries, list):
                self.command_history_entries = [item for item in entries if isinstance(item, dict)][-2000:]
        except (OSError, json.JSONDecodeError):
            pass

    def save_command_history(self):
        try:
            self.command_history_store_file.parent.mkdir(parents=True, exist_ok=True)
            tmp_file = self.command_history_store_file.with_suffix(self.command_history_store_file.suffix + ".tmp")
            tmp_file.write_text(json.dumps({"version": 1, "entries": self.command_history_entries[-2000:]}, ensure_ascii=False, indent=2), encoding="utf-8")
            tmp_file.replace(self.command_history_store_file)
            self._command_history_save_pending = False
            return True
        except OSError as exc:
            self._command_history_save_pending = False
            self.show_status(translate("status.history_error", getattr(self, "ui_language", "de")).format(error=exc))
            return False

    def schedule_command_history_save(self):
        if self._command_history_save_pending:
            return
        self._command_history_save_pending = True
        QTimer.singleShot(2000, self.save_command_history)

    def register_completed_command_task(self, tab, task):
        entry = {
            "command": str(task.get("original_command") or task.get("sent_command") or "").strip(),
            "sent_command": str(task.get("sent_command") or "").strip(),
            "pre_commands": str(task.get("pre_commands") or "").strip(),
            "status": str(task.get("status") or ""),
            "exit_code": task.get("exit_code"),
            "started_at": datetime.fromtimestamp(float(task.get("started_at") or time.time())).isoformat(timespec="seconds"),
            "duration_ms": int(round(float(task.get("duration") or 0) * 1000)),
            "working_directory": str(task.get("working_directory") or ""),
            "shell_type": str(task.get("shell_type") or ""),
            "tab_title": str(getattr(tab, "custom_title", "") or getattr(tab, "title", "") or ""),
        }
        self.command_history_entries.append(entry)
        self.command_history_entries = self.command_history_entries[-2000:]
        self.schedule_command_history_save()
        self.refresh_command_history_views()

    def remove_command_history_entries(self, entries):
        identities = {id(item) for item in entries if isinstance(item, dict)}
        self.command_history_entries = [item for item in self.command_history_entries if id(item) not in identities]
        self.save_command_history()
        self.refresh_command_history_views()

    def refresh_command_history_views(self):
        for _, _, tab in self.all_terminal_tabs():
            refresh = getattr(tab, "load_persistent_command_tasks", None)
            if callable(refresh):
                refresh(self.command_history_entries)
        dialog = getattr(self, "command_history_dialog", None)
        if dialog is not None and dialog.isVisible():
            dialog.refresh()

    def show_command_history_dialog(self):
        if self.command_history_dialog is None:
            self.command_history_dialog = CommandHistoryDialog(self)
        self.command_history_dialog.refresh()
        self.command_history_dialog.show()
        self.command_history_dialog.raise_()
        self.command_history_dialog.activateWindow()

    def carry_over_workspace_on_exit(self):
        name = str(self.active_workspace_name or "").strip()
        if not self.carry_over_workspaces_on_exit or not name:
            return
        answer = localized_question(self, translate("profile_dialog.workspace_apply", getattr(self, "ui_language", "de")),
                                    translate("profile_dialog.workspace_apply_question", getattr(self, "ui_language", "de")).format(name=name),
                                    getattr(self, "ui_language", "de"), default_no=False)
        if not answer:
            return
        workspace = workspace_from_tabs(self.collect_tab_settings(), name=name, default_start_directory=self.default_start_directory, selected_ollama_model=self.selected_ollama_model, shell_type=self.shell_type, terminal_engine=self.current_terminal_engine(), layout_mode=getattr(self, "view_layout_mode", "single"))
        self.workspaces = [item for item in normalize_workspaces(self.workspaces) if str(item.get("name", "")).strip().casefold() != name.casefold()]
        self.workspaces.append(workspace)
        self.save_persistent_workspaces()

    def carry_over_profiles_on_exit_confirmed(self):
        if not self.carry_over_profiles_on_exit:
            return
        chosen = {}
        current = self.current_terminal()
        for _, _, tab in self.all_terminal_tabs():
            name = str(getattr(tab, "source_profile_name", "") or "").strip()
            if name:
                chosen[name.casefold()] = (name, tab)
        if isinstance(current, TerminalTab):
            name = str(getattr(current, "source_profile_name", "") or "").strip()
            if name:
                chosen[name.casefold()] = (name, current)
        if not chosen:
            return
        names = [value[0] for value in chosen.values()]
        answer = localized_question(self, translate("profile_dialog.profiles_apply", getattr(self, "ui_language", "de")),
                                    translate("profile_dialog.profiles_apply_question", getattr(self, "ui_language", "de")).format(names=", ".join(names)),
                                    getattr(self, "ui_language", "de"), default_no=False)
        if not answer:
            return
        replacements = {key: profile_from_tab(tab, name=name, startup_command=("" if getattr(tab, "_venv_deactivated", False) else tab.current_restore_command())) for key, (name, tab) in chosen.items()}
        profiles = [item for item in normalize_profiles(self.tab_profiles) if str(item.get("name", "")).strip().casefold() not in replacements]
        profiles.extend(replacements.values())
        self.tab_profiles = normalize_profiles(profiles)

    # --- Kommandozeilen-Startoptionen und Systemintegration --------------
    def apply_launch_options(self, options):
        """Wendet die beim Start übergebenen Kommandozeilenoptionen an.

        Fehler dürfen ShellDeck nicht am Starten hindern: ungültige Pfade
        und unbekannte Argumente führen nur zu einer verständlichen
        Statusmeldung und einem Rückfall auf das normale Startverhalten.
        """
        if options is None:
            return
        for message in getattr(options, "errors", []):
            self.show_status(message)
        unknown = getattr(options, "unknown", [])
        if unknown:
            self.show_status(translate("status.args_ignored", getattr(self, "ui_language", "de")).format(args=" ".join(unknown)))

        target_directory = ""
        raw_directory = options.requested_directory
        if raw_directory:
            resolved, exists = resolve_directory(raw_directory)
            if exists:
                target_directory = resolved
            else:
                self.show_status(
                    translate("status.directory_missing", getattr(self, "ui_language", "de")).format(path=raw_directory)
                )

        want_new_tab = bool(options.new_tab) or bool(target_directory) or bool(options.execute_requested)
        tab = self.current_terminal()
        if want_new_tab or not isinstance(tab, TerminalTab):
            tab = self.new_tab(start_directory=(target_directory or None))
        if not isinstance(tab, TerminalTab):
            return

        if options.execute_requested and options.execute_command:
            self._schedule_launch_command(tab, options.execute_command)

    def _schedule_launch_command(self, tab, command_tokens):
        """Führt einen per -e/--execute übergebenen Befehl im Tab aus.

        Der Befehl wird erst nach dem Start der Shell ausgeführt. Argument-
        grenzen bleiben erhalten, weil aus der Token-Liste plattformgerecht
        neu gequotet wird (kein erneutes naives String-Splitting).
        """
        tokens = [str(t) for t in command_tokens if str(t) != ""]
        if not tokens:
            return
        if sys.platform == "win32":
            command_string = subprocess.list2cmdline(tokens)
        else:
            command_string = " ".join(shlex.quote(t) for t in tokens)
        # Selbststart-Schleifen verhindern (siehe command_targets_shelldeck).
        if command_targets_shelldeck(command_string):
            self.show_status(translate("status.relaunch_block", getattr(self, "ui_language", "de")).format(command=command_string))
            return

        # Eine verzögerte CLI-Aktion darf niemals auf eine andere Shell
        # oder einen inzwischen geschlossenen Tab uebergehen.
        target_process = getattr(tab, "process", None)
        target_generation = getattr(tab, "_shell_generation", 0)

        def run_when_ready(attempt=0):
            if (getattr(tab, "_terminal_cleaned_up", False)
                    or getattr(tab, "process", None) is not target_process
                    or getattr(tab, "_shell_generation", 0) != target_generation):
                return
            try:
                running = (target_process is not None
                           and target_process.state() == QProcess.ProcessState.Running)
            except (RuntimeError, AttributeError):
                running = False
            if not running:
                if attempt < 20:
                    QTimer.singleShot(150, lambda: run_when_ready(attempt + 1))
                else:
                    self.show_status(translate("status.start_failed", getattr(self, "ui_language", "de")))
                return
            tab.run_text_command(command_string)

        QTimer.singleShot(300, run_when_ready)

    def show_system_integration_dialog(self, *, page=None):
        """Zeigt plattformabhängig nur die sinnvollen Integrationsaktionen."""
        from shelldeck_i18n_integration_ui import integration_result_text
        language = self.ui_language
        info = system_integration.detect_platform_integration()
        dialog = page if page is not None else QDialog(self)
        dialog.setWindowTitle(translate("integration.title", language))
        layout = QVBoxLayout(dialog)

        os_name = "Windows" if info.get("is_windows") else ("Linux" if info.get("is_linux") else str(info.get("platform", "")))
        os_label = QLabel(translate("integration.os", language) + " " + os_name)
        exe_label = QLabel(translate("integration.exe", language) + " " + str(info.get("executable_path", "")))
        exe_label.setWordWrap(True)
        status_label = QLabel()
        status_label.setWordWrap(True)
        layout.addWidget(os_label)
        layout.addWidget(exe_label)
        layout.addWidget(status_label)

        def refresh_status():
            if info.get("is_linux"):
                res = system_integration.get_linux_terminal_alternative_status()
                status_label.setText("x-terminal-emulator: " + integration_result_text(res, language)[0])
            elif info.get("is_windows"):
                res = system_integration.get_windows_explorer_integration_status(
                    menu_label=translate("integration.win_label", language))
                status_label.setText(translate("integration.explorer", language) + " " + integration_result_text(res, language)[0])
            else:
                status_label.setText(translate("integration.unsupported", language))

        def report(result):
            refresh_status()
            box = QMessageBox(dialog)
            box.setIcon(QMessageBox.Icon.Information if result.success else QMessageBox.Icon.Warning)
            box.setWindowTitle(translate("integration.title", language))
            message, details = integration_result_text(result, language)
            box.setTextFormat(Qt.TextFormat.PlainText)
            box.setText(message)
            if details:
                box.setDetailedText(details)
            box.setStandardButtons(QMessageBox.StandardButton.Ok)
            box.button(QMessageBox.StandardButton.Ok).setText(translate("dialog.ok", language))
            box.exec()

        if info.get("is_linux"):
            available = bool(info.get("linux_alternatives_available"))
            has_pkexec = bool(shutil.which("pkexec"))
            install_btn = QPushButton(translate("integration.register", language))
            remove_btn = QPushButton(translate("integration.unregister", language))
            choose_btn = QPushButton(translate("integration.choose", language))
            install_btn.setToolTip(translate("integration.tip_register", language))
            choose_btn.setToolTip(translate("integration.tip_choose", language))
            install_btn.clicked.connect(lambda: report(system_integration.install_linux_terminal_alternative(use_pkexec=has_pkexec)))
            remove_btn.clicked.connect(lambda: report(system_integration.remove_linux_terminal_alternative(use_pkexec=has_pkexec)))

            def choose_default_terminal():
                cmd = " ".join(system_integration.build_config_alternative_command())
                box = QMessageBox(dialog)
                box.setIcon(QMessageBox.Icon.Information)
                box.setWindowTitle(translate("integration.choose", language))
                box.setText(translate("integration.choose_command", language).format(command=cmd))
                box.setTextFormat(Qt.TextFormat.PlainText)
                box.setStandardButtons(QMessageBox.StandardButton.Ok)
                box.button(QMessageBox.StandardButton.Ok).setText(translate("dialog.ok", language))
                box.exec()

            choose_btn.clicked.connect(choose_default_terminal)
            for widget in (install_btn, remove_btn, choose_btn):
                widget.setEnabled(available)
                layout.addWidget(widget)
            if not available:
                hint = QLabel(translate("integration.no_alternatives", language))
                hint.setWordWrap(True)
                layout.addWidget(hint)
        elif info.get("is_windows"):
            drives_check = QCheckBox(translate("integration.drives", language))
            install_btn = QPushButton(translate("integration.win_install", language))
            remove_btn = QPushButton(translate("integration.win_remove", language))
            install_btn.clicked.connect(lambda: report(system_integration.install_windows_explorer_integration(
                include_drives=drives_check.isChecked(), menu_label=translate("integration.win_label", language))))
            remove_btn.clicked.connect(lambda: report(system_integration.remove_windows_explorer_integration()))
            layout.addWidget(drives_check)
            layout.addWidget(install_btn)
            layout.addWidget(remove_btn)
        else:
            layout.addWidget(QLabel(translate("integration.unsupported", language)))

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close, dialog)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText(translate("dialog.close", language))
        buttons.rejected.connect(dialog.reject)
        buttons.accepted.connect(dialog.accept)
        layout.addWidget(buttons)
        refresh_status()
        if page is not None:
            buttons.hide()
        else:
            dialog.exec()


    def closeEvent(self, event):
        if not all(tab.confirm_editor_discard() for _, _, tab in self.all_terminal_tabs()):
            event.ignore()
            return
        # Ein eigenstaendiges Handbuch darf ShellDeck nicht am Beenden hindern.
        if self._help_window is not None:
            self._help_window.close()
        self.persist_quick_commands()
        self._closing_app = True
        monitor = getattr(self, "tab_monitor", None)
        if monitor is not None:
            monitor.shutdown()
        self.carry_over_workspace_on_exit()
        self.carry_over_profiles_on_exit_confirmed()
        self.save_command_history()
        self.save_settings()
        for _, _, tab in self.all_terminal_tabs():
            # Idempotent auch bei bereits geschlossenem/abgetrenntem Tab.
            tab._cleanup_terminal_on_exit()
        for window in list(getattr(self, "detached_windows", [])):
            window._closing_from_owner = True
            window.close()
        event.accept()


def main(argv=None) -> int:
    if argv is None:
        argv = sys.argv
    install_crash_logging()
    # Suppress only the repeated QtWayland textinput warning; keep PTY output.
    configure_wayland_textinput_logging()
    launch_args = list(argv[1:])
    app = QApplication(sys.argv)
    # Optional Qt-Wayland focus diagnostics; disabled unless explicitly requested.
    from shelldeck_wayland_focus_trace import install_focus_trace
    install_focus_trace(app)
    try:
        app.setStyle("Fusion")
    except Exception:
        pass
    w = TerminalWindow()
    launch_options = parse_launch_arguments(launch_args, w.ui_language)
    if not getattr(w, "_window_geometry_restored", False):
        w.resize(800, 600)
        screen = w.screen() or QApplication.primaryScreen()
        if screen:
            frame = w.frameGeometry()
            frame.moveCenter(screen.availableGeometry().center())
            w.move(frame.topLeft())
    w.show()
    w.apply_launch_options(launch_options)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
