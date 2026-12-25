"""Plain-text command drafts: no implicit execution, explicit opt-in persistence."""
from __future__ import annotations

import os
from pathlib import Path
import tempfile

MAX_DRAFT_BYTES = 256 * 1024
MAX_SUBMIT_BYTES = 64 * 1024


class DraftError(ValueError):
    """Machine-readable localized error key."""


def normalize_draft(text: str) -> str:
    # The editor uses LF as its document newline, including on Windows.
    if not isinstance(text, str):
        raise DraftError('editor.invalid')
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    if any((ord(c) < 32 and c not in '\n\t') or 127 <= ord(c) <= 159
           or c in '\u2028\u2029' for c in text):
        raise DraftError('editor.invalid')
    try:
        size = len(text.encode('utf-8'))
    except UnicodeError as exc:
        raise DraftError('editor.invalid') from exc
    if size > MAX_DRAFT_BYTES:
        raise DraftError('editor.too_large')
    return text


def submission_text(text: str, prefix: str = '') -> str:
    """Keep whitespace/quoting; prepend the explicitly selected prefix as one block."""
    text = normalize_draft(text)
    if not text.strip():
        raise DraftError('shell_diag.empty')
    prefix = normalize_draft(prefix)
    if prefix.strip():
        text = prefix + ('' if prefix.endswith('\n') else '\n') + text
    if len(text.encode('utf-8')) > MAX_SUBMIT_BYTES:
        raise DraftError('editor.too_large')
    return text


def load_draft(path: Path) -> str:
    with Path(path).open('rb') as handle:
        raw = handle.read(MAX_DRAFT_BYTES + 1)
    if len(raw) > MAX_DRAFT_BYTES:
        raise DraftError('editor.too_large')
    return normalize_draft(raw.decode('utf-8'))


def save_draft(path: Path, text: str) -> None:
    """Atomic private file; used only by Save or explicitly enabled autosave."""
    raw = normalize_draft(text).encode('utf-8')
    path = Path(path)
    pending = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix='.shelldeck-draft-',
                                         delete=False) as handle:
            pending = Path(handle.name)
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(pending, path)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)


class DraftAutosave:
    """One explicitly selected file per editor; no session persistence.

    Compare against the last saved bytes to detect external edits. This is
    a best-effort conflict check, not an interprocess file lock.
    """
    def __init__(self):
        self.path = None
        self.saved = None

    def enable(self, path: Path, text: str):
        path = Path(path).absolute()
        text = normalize_draft(text)
        save_draft(path, text)
        self.path, self.saved = path, text

    def disable(self):
        self.path = self.saved = None

    def flush(self, text: str) -> bool:
        if self.path is None:
            return False
        text = normalize_draft(text)
        if text == self.saved:
            return False
        try:
            if self.path.is_symlink() or not self.path.is_file():
                raise DraftError('editor.autosave_conflict')
            with self.path.open('rb') as handle:
                current = handle.read(MAX_DRAFT_BYTES + 1)
            if current != self.saved.encode('utf-8'):
                raise DraftError('editor.autosave_conflict')
            save_draft(self.path, text)
        except (OSError, UnicodeError) as exc:
            raise DraftError('editor.file_error') from exc
        self.saved = text
        return True
