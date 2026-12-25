"""Fail-closed editor dispatch over ShellDeck's private Bash Readline bridge.

No subprocess, raw multiline paste or shell parsing in the GUI. A run uses two
acknowledgements (insertion and exact buffer verification) before accept-line.
"""
from __future__ import annotations

import os
from pathlib import Path
import secrets
import time

from shelldeck_bash_click import posix_readline_idle
from shelldeck_command_draft import DraftError, submission_text

INSERT_KEY = b'\x18\x07'
ACCEPT_KEY = b'\x18\x1e'


def posix_supported():
    return os.name == 'posix'


def shell_busy(tab):
    return (getattr(tab, '_terminal_cleaned_up', False)
            or not tab.process_is_running(getattr(tab, 'process', None))
            or getattr(tab, 'client_mode_active', False)
            or getattr(tab, 'password_prompt_active', False)
            or getattr(tab, 'interaction_prompt_active', False)
            or getattr(tab, '_bash_completion_pending', False)
            or tab.visible_output_waits_for_password()
            or tab.visible_output_waits_for_interaction()
            or tab.command_appears_to_be_running())


def has_unsent(tab):
    return bool(tab.input_line.toPlainText() or
                (tab.inline_mode_active() and tab.inline_input_text()))


def readline_ready(tab, process):
    if (getattr(tab, '_terminal_cleaned_up', False)
            or process is not getattr(tab, 'process', None)
            or not tab.process_is_running(process)
            or not getattr(tab, 'real_terminal_active', False)
            or not tab.process_uses_pty_engine()
            or getattr(tab, '_shelldeck_bash_click_pending', False)
            or getattr(getattr(process, '_input_queue', None), 'pending_bytes', 0)
            or getattr(process, '_input_bracketed_paste_pending', False)):
        return False
    try:
        model = tab.terminal_grid._model
        history = getattr(model.screen, 'history', None)
        if (model.in_alternate_screen() or not model.bracketed_paste()
                or model.sgr_mouse_tracking_level() or model.cursor.get('hidden')
                or (history is not None and (history.bottom or history.position != history.size))):
            return False
        child = process._pty
        return posix_readline_idle(child.pid, child.fd)
    except (AttributeError, OSError, TypeError, ValueError):
        return False


class EditorDispatch:
    """One request owned by one tab and one shell generation; poll only while active."""
    def __init__(self, tab):
        self.tab = tab
        self.token = None
        self.process = None
        self.path = self.ack = None
        self.text = ''
        self.run = False
        self.phase = ''
        self.deadline = 0.0
        self.generation = None

    @property
    def pending(self):
        return self.token is not None

    def _release(self):
        if self.token is not None:
            # Never clear a different request. An in-flight hook may already
            # have staged text; releasing NEVER accepts that text.
            if self.path is not None:
                try:
                    with self.path.open('rb') as handle:
                        owner = handle.readline().rstrip(b'\n')
                    if owner == self.token.encode('ascii'):
                        self.path.write_bytes(b'')
                except OSError:
                    pass
            if getattr(self.tab, '_shelldeck_grid_quick_pending', None) == self.token:
                self.tab._shelldeck_grid_quick_pending = None
        self.token = None
        self.process = None
        self.path = self.ack = None
        self.text = ''
        self.phase = ''

    def cancel(self):
        if self.pending:
            self._release()
            return 'editor.cancelled'
        return None

    def _finish(self, key):
        self._release()
        return key

    def _request(self, mode):
        self.ack.write_bytes(b'')
        self.path.write_bytes((self.token + '\n' + mode + '\n' + self.text).encode('utf-8'))
        return self.process.write(INSERT_KEY) == len(INSERT_KEY)

    def start(self, text, *, run=False, prefix=''):
        if self.pending or getattr(self.tab, '_shelldeck_grid_quick_pending', None):
            return 'editor.pending'
        try:
            text = submission_text(text, prefix if run else '')
        except DraftError as exc:
            return str(exc)
        tab = self.tab
        if shell_busy(tab) or has_unsent(tab):
            return 'editor.busy'
        # Classic widgets can stage in their visible editor without writing to
        # stdin. Native VT shells other than the verified Bash bridge are not
        # automatically fed multiline input.
        if not getattr(tab, 'real_terminal_active', False):
            if not run and not tab.inline_mode_active() and tab.input_line.isVisible():
                tab.input_line.setPlainText(text)
                return 'editor.staged'
            return 'editor.unsupported'
        process = tab.process
        if (not posix_supported() or str(tab.shell_type).lower() != 'bash'
                or not readline_ready(tab, process) or not tab._vt_grid_at_empty_bash_prompt()):
            return 'editor.unsupported' if not posix_supported() or str(tab.shell_type).lower() != 'bash' else 'editor.busy'
        path = getattr(tab, '_shelldeck_grid_quick_command_file', None)
        ack = getattr(tab, '_shelldeck_grid_quick_ack_file', None)
        if not path or not ack:
            return 'editor.unsupported'
        path, ack = Path(path), Path(ack)
        try:
            if path.with_name(path.name + '_editor_ready').read_text(encoding='ascii') != 'ready':
                return 'editor.unsupported'
            if path.stat().st_size:
                return 'editor.pending'
            self.token = secrets.token_hex(12)
            self.path, self.ack = path, ack
            self.process, self.generation = process, getattr(tab, '_shell_generation', 0)
            self.text, self.run = text, bool(run)
            self.phase = 'insert'
            self.deadline = time.monotonic() + 3.0
            tab._shelldeck_grid_quick_pending = self.token
            if not self._request('editor-insert'):
                return self._finish('editor.cancelled')
        except (OSError, RuntimeError, UnicodeError):
            return self._finish('editor.cancelled')
        return None

    def poll(self):
        if not self.pending:
            return None
        tab = self.tab
        if (self.process is not getattr(tab, 'process', None)
                or self.generation != getattr(tab, '_shell_generation', 0)
                or self.token != getattr(tab, '_shelldeck_grid_quick_pending', None)
                or getattr(tab, '_terminal_cleaned_up', False)
                or not tab.process_is_running(self.process)
                or time.monotonic() >= self.deadline):
            return self._finish('editor.cancelled')
        try:
            response = self.ack.read_text(encoding='ascii').strip()
            if response == 'busy:' + self.token:
                return self._finish('editor.busy')
            expected = ('ready:' if self.phase == 'insert' else 'verified:') + self.token
            if response != expected:
                return None
            if not self.run:
                return self._finish('editor.staged')
            # Wait for the shell to leave its bind-x handler. Verify again
            # against the *actual* complete Readline buffer before accepting.
            if not readline_ready(tab, self.process):
                return None
            if shell_busy(tab) or has_unsent(tab):
                return self._finish('editor.cancelled')
            if self.phase == 'insert':
                self.phase = 'verify'
                if not self._request('editor-verify'):
                    return self._finish('editor.cancelled')
                return None
            result = self.process.write(ACCEPT_KEY)
            return self._finish('editor.submitted' if result == len(ACCEPT_KEY) else 'editor.cancelled')
        except (OSError, RuntimeError, UnicodeError):
            return self._finish('editor.cancelled')
