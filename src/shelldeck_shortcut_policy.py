"""Window-local shortcut policy; no Qt or desktop registration."""
from shelldeck_quick_shortcuts import shortcut_identity

DEFAULTS = {
    'new': 'Ctrl+T', 'close': 'Ctrl+W', 'rename': 'F2',
    'history': 'Ctrl+Shift+H', 'editor': '', 'previous': '', 'next': '',
    'help': 'F1', 'quick_bar': 'F8',
}
# Function keys and the existing tab navigation choices avoid ordinary shell
# editing/clipboard chords. Known system reservations are checked separately.
CUSTOM_KEYS = ('Ctrl+PgUp', 'Ctrl+PgDown') + tuple(
    f'{prefix}F{i}' for prefix in ('', 'Ctrl+', 'Shift+', 'Alt+', 'Ctrl+Shift+', 'Ctrl+Alt+', 'Alt+Shift+', 'Ctrl+Alt+Shift+')
    for i in range(1, 13))


def choices_for(action):
    default = DEFAULTS[action]
    return tuple(dict.fromkeys(('', default, *CUSTOM_KEYS)))


def normalize_shortcuts(raw):
    """Reject an entire invalid or duplicate saved mapping, never partially apply."""
    if not isinstance(raw, dict):
        return dict(DEFAULTS)
    result = dict(DEFAULTS)
    if raw.keys() - DEFAULTS.keys():
        return dict(DEFAULTS)
    for action, value in raw.items():
        if not isinstance(value, str) or value not in choices_for(action):
            return dict(DEFAULTS)
        result[action] = value
    identities = [shortcut_identity(key) for key in result.values() if key]
    return result if len(identities) == len(set(identities)) else dict(DEFAULTS)


def validate_shortcuts(mapping, occupied, system_conflict):
    """Return (action, reason) or None. Check the entire candidate atomically."""
    if not isinstance(mapping, dict) or set(mapping) != set(DEFAULTS):
        return '', 'invalid'
    used = {shortcut_identity(key) for key in occupied if key}
    for action, key in mapping.items():
        if not isinstance(key, str) or key not in choices_for(action):
            return action, 'invalid'
        if not key:
            continue
        identity = shortcut_identity(key)
        if identity in used:
            return action, 'duplicate'
        if system_conflict(key):
            return action, 'system'
        used.add(identity)
    return None


def next_tab_index(index, count, delta):
    if count < 2 or not 0 <= index < count or delta not in (-1, 1):
        return index
    return (index + delta) % count
