"""Validated, optional quick-command appearance preferences (no Qt)."""
import re

SIDES = ("left", "right", "top", "bottom")
SYMBOLS = ("", "▶", "■", "◆", "●", "★", "⚙", "⌘", "✓", "⚡", "↻", "📁", "🔧", "🐍")


def dock_side(value):
    return value if value in SIDES else "left"


def color_value(value):
    return value.lower() if isinstance(value, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", value) else ""


def symbol_value(value):
    return value if isinstance(value, str) and value in SYMBOLS else ""


def contrasting_text(color):
    """Choose black or white using WCAG relative luminance."""
    color = color_value(color)
    if not color:
        return ""
    rgb = [int(color[i:i+2], 16)/255 for i in (1, 3, 5)]
    linear = [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in rgb]
    luminance = sum(v*w for v,w in zip(linear, (.2126,.7152,.0722)))
    return "#000000" if luminance > .179 else "#ffffff"


def item_caption(label, symbol):
    return (symbol + " " + label) if symbol_value(symbol) else label


def effective_colors(settings, group, item=None):
    """Independent inheritance; an explicit command background gets auto contrast."""
    background = color_value(settings.get('group_colors', {}).get(group))
    foreground = color_value(settings.get('group_text_colors', {}).get(group))
    if item is not None:
        own = color_value(item.get('color'))
        background = own or background
        foreground = color_value(item.get('text_color')) or ('' if own else foreground)
    return background, foreground or contrasting_text(background)


def automatic_colors(settings, scope, overwrite=False, palette="muted"):
    """Return a new candidate; never modify commands, IDs or execution options."""
    from colorsys import hsv_to_rgb
    from shelldeck_quick_groups import managed_group_names
    if scope not in ('groups', 'commands', 'both'):
        raise ValueError('Invalid color scope')
    saturation, brightness = {'muted': (.50, .52), 'vivid': (.82, .76), 'pastel': (.30, .93)}[palette]
    def shade(index):
        rgb = hsv_to_rgb((.58 + index * .61803398875) % 1, saturation, brightness)
        return '#%02x%02x%02x' % tuple(round(c * 255) for c in rgb)
    result = dict(settings)
    if scope in ('groups', 'both'):
        colors = dict(settings.get('group_colors', {}))
        texts = dict(settings.get('group_text_colors', {}))
        for i, name in enumerate(['', *managed_group_names(settings)]):
            if overwrite or not (color_value(colors.get(name)) or color_value(texts.get(name))):
                colors[name] = shade(i)
                texts.pop(name, None)
        result.update(group_colors=colors, group_text_colors=texts)
    if scope in ('commands', 'both'):
        entries = []
        for i, item in enumerate(settings['commands']):
            if overwrite or not (color_value(item.get('color')) or color_value(item.get('text_color'))):
                item = dict(item, color=shade(i + 3))
                item.pop('text_color', None)
            entries.append(item)
        result['commands'] = entries
    return result
