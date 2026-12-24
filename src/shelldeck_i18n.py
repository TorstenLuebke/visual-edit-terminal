"""Offline localization and isolated, atomic language preference storage."""
from __future__ import annotations

import json
import os
from pathlib import Path
import tempfile
from types import MappingProxyType

from shelldeck_i18n_catalog import KEYS, ROWS

DEFAULT_LANGUAGE = 'de'
LANGUAGES = MappingProxyType({code: name for code, (name, _) in ROWS.items()})
if any(set(values) != set(KEYS) or not all(isinstance(text, str) and text.strip()
           for text in values.values()) for _, values in ROWS.values()):
    raise ValueError('Invalid ShellDeck localization catalog')
CATALOGS = MappingProxyType({code: MappingProxyType(dict(values))
                             for code, (_, values) in ROWS.items()})


def normalize_language(value: object) -> str:
    if not isinstance(value, str):
        return DEFAULT_LANGUAGE
    code = value.strip().lower().replace('_', '-')
    if code == 'pt-br':
        code = 'br'
    return code if code in LANGUAGES else DEFAULT_LANGUAGE


def text_direction(language: str) -> str:
    """Direction of localized UI prose, not of shell or stored data."""
    return 'rtl' if normalize_language(language) in ('ar', 'fa') else 'ltr'


def translate(key: str, language: str = DEFAULT_LANGUAGE) -> str:
    """Unknown keys fail visibly; incomplete catalogs fall back to German."""
    return CATALOGS[normalize_language(language)].get(key, CATALOGS[DEFAULT_LANGUAGE].get(key, key))


def language_store_path() -> Path:
    """The same preference file for the standalone window and pre-Qt startup."""
    return Path(os.environ.get("APPDATA") or Path.home()) / "ShellDeckTerminal" / "language.json"


def load_language(path: Path) -> str:
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, UnicodeError, ValueError):
        return DEFAULT_LANGUAGE
    return normalize_language(data.get('language')) if isinstance(data, dict) else DEFAULT_LANGUAGE


def save_language(path: Path, language: str) -> None:
    """Atomic replacement; a failed write preserves the previous choice."""
    if language not in LANGUAGES:
        raise ValueError('Unknown language')
    path.parent.mkdir(parents=True, exist_ok=True)
    pending = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent,
                                         prefix='.language-', suffix='.tmp', delete=False) as handle:
            pending = Path(handle.name)
            json.dump({'language': language}, handle, ensure_ascii=False)
            handle.write('\n')
        os.replace(pending, path)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)


def update_labels(targets, language: str) -> None:
    """Only explicitly registered UI setters are called; no terminal text scan."""
    for key, setter in targets:
        setter(translate(key, language))
