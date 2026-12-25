#!/usr/bin/env python3
"""Read-only inspection of saved window shortcut settings (no terminal data)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from shelldeck_shortcut_policy import DEFAULTS, normalize_shortcuts, validate_shortcuts

EXPECTED = {'previous': 'Ctrl+PgUp', 'next': 'Ctrl+PgDown', 'editor': 'Ctrl+Shift+F10'}


def inspect_settings(path: Path) -> dict:
    """Never print raw file contents, invalid values, or other settings."""
    status = 'ok'
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except FileNotFoundError:
        data, status = {}, 'missing_file'
    except (OSError, UnicodeError, json.JSONDecodeError):
        data, status = {}, 'unreadable_file'
    if not isinstance(data, dict):
        data, status = {}, 'invalid_file'
    raw = data.get('window_shortcuts', {})
    if status == 'ok' and 'window_shortcuts' not in data:
        status = 'missing_window_shortcuts'
    mapping = normalize_shortcuts(raw)
    if status == 'ok':
        merged = {**DEFAULTS, **raw} if isinstance(raw, dict) else None
        if validate_shortcuts(merged, [], lambda key: False) is not None:
            status = 'invalid_mapping'
    return {
        'settings_status': status,
        'scope': 'saved_settings_only_not_live_qt',
        'normalized_assignments': mapping,
        'expected_test_assignments': {
            name: 'matches' if mapping[name] == expected else
            'unassigned' if not mapping[name] else 'different'
            for name, expected in EXPECTED.items()
        },
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--settings', type=Path,
                        default=Path.home() / '.visual_edit_terminal_settings.json')
    args = parser.parse_args(argv)
    result = inspect_settings(args.settings)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
