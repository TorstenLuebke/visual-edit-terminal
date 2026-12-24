"""Pure numeric policy for the session-local terminal font zoom."""
from math import isfinite


def wheel_steps(remainder, delta):
    """Accumulate signed angle units; reversing direction starts a new gesture."""
    if not delta:
        return 0, remainder
    if remainder * delta < 0:
        remainder = 0
    total = remainder + delta
    steps, rest = divmod(abs(total), 120)
    sign = -1 if total < 0 else 1
    return sign * min(steps, 8), sign * rest


def zoom_size(current, steps, *, pixels=False):
    """Use point units (or pixel units for pixel-based host fonts)."""
    low, high = (8, 96) if pixels else (6, 48)
    if not isfinite(current) or current <= 0:
        current = 14 if pixels else 10
    # Do not jump across the configured range for an unusually sized host font.
    if current < low and steps < 0 or current > high and steps > 0:
        return current
    return max(min(low, current), min(max(high, current), current + steps))


def zoom_preferences(value=None):
    """Strictly normalize persisted or embedded-host settings."""
    value = value if isinstance(value, dict) else {}
    step = value.get('step', 1)
    return {
        'enabled': value.get('enabled', True) is not False,
        'step': max(1, min(5, step)) if type(step) is int else 1,
        'all_tabs': value.get('all_tabs') is True,
        'persist': value.get('persist') is True,
        'indicator': value.get('indicator', True) is not False,
    }


def saved_zoom_size(value, *, pixels=False):
    """Reject corrupt sizes, preserving fractional point sizes."""
    low, high = (8, 96) if pixels else (6, 48)
    if type(value) not in (int, float) or not low <= value <= high:
        return None
    return value
