"""Quick-command group and exchange operations, independent of Qt."""
from __future__ import annotations

import json
from pathlib import Path
from uuid import uuid4
from shelldeck_command_draft import normalize_draft, save_draft
from shelldeck_quick_appearance import color_value, symbol_value

MAX_COMMANDS = 250
MAX_EXCHANGE_BYTES = 256 * 1024


def group_name(value):
    if not isinstance(value, str):
        return ''
    return ''.join(c for c in value if c.isprintable() or c in '\u200c\u200d').strip()[:60]


def group_names(commands):
    return sorted({group_name(item.get('group')) for item in commands} - {''}, key=str.casefold)


def managed_group_names(settings):
    """Explicit empty groups and groups derived from existing commands."""
    declared = settings.get('declared_groups', [])
    names = set(group_names(settings.get('commands', [])))
    if isinstance(declared, list):
        names.update(group_name(name) for name in declared[:MAX_COMMANDS])
    return sorted(names - {''}, key=str.casefold)


def add_managed_group(settings, name):
    if not name or group_name(name) != name or name in managed_group_names(settings):
        raise ValueError('Invalid or occupied group name')
    declared = list(settings.get('declared_groups', []))
    if len(managed_group_names(settings)) >= MAX_COMMANDS:
        raise ValueError('Group limit')
    return {**settings, 'declared_groups': declared + [name]}


def assign_group(settings, ids, group):
    """Change membership only; callers explicitly choose the target group."""
    commands = settings['commands']
    ids = set(ids)
    if not ids or not ids <= {item['id'] for item in commands}:
        raise ValueError('Invalid selection')
    if group and group not in managed_group_names(settings):
        raise ValueError('Invalid group')
    result = []
    for item in commands:
        if item['id'] in ids:
            item = dict(item)
            item.pop('group', None)
            if group:
                item['group'] = group
        result.append(item)
    # Retain groups even if their last member was reassigned deliberately.
    declared = list(dict.fromkeys([*settings.get('declared_groups', []),
                                  *group_names(commands)]))
    if len(declared) > MAX_COMMANDS:
        raise ValueError('Group limit')
    candidate = {**settings, 'commands': result, 'declared_groups': declared}
    candidate.update(group_preferences(candidate, result))
    return candidate


def ordered_group_sections(commands, settings):
    sections = dict(group_sections(commands))
    order = settings.get('group_order', [])
    return [(name, sections[name]) for name in dict.fromkeys([*order, *sections])
            if name in sections]


def move_group(settings, group, delta):
    names = ['', *managed_group_names(settings)]
    order = list(dict.fromkeys([*settings.get('group_order', []),
                                *(name for name, _ in group_sections(settings['commands'])), *names]))
    order = [name for name in order if name in names]
    if group not in order or delta not in (-1, 1):
        raise ValueError('Invalid group movement')
    index = order.index(group)
    other = index + delta
    if 0 <= other < len(order):
        order[index], order[other] = order[other], order[index]
    return {**settings, 'group_order': order}


def matching_commands(commands, group=None, query=''):
    """None selects all; the empty string selects ungrouped commands."""
    needle = query.strip().casefold()
    return [item for item in commands
            if (group is None or group_name(item.get('group')) == group)
            and (not needle or any(needle in str(item.get(key, '')).casefold()
                                   for key in ('name', 'command', 'group'))
                 or any(needle in str(value).casefold()
                        for value in (item.get('variants') or {}).values()))]


def reorder_visible(commands, ids):
    """Replace only the selected slots; hidden entries retain their positions."""
    mapping = {item['id']: item for item in commands}
    if not ids or len(ids) != len(set(ids)) or not set(ids) <= mapping.keys():
        return commands
    selected = set(ids)
    ordered = iter(mapping[key] for key in ids)
    return [next(ordered) if item['id'] in selected else item for item in commands]


def move_grouped_command(settings, visible_ids, source_id, target_group, target_id='', after=False):
    """Move a visible command without changing any other command's settings.

    A heading is an append target. Different project bindings require explicit
    editing, not a drag. Hidden commands keep their relative order; sorting
    within a group replaces only visible slots in that group.
    """
    commands = settings['commands']
    mapping = {item['id']: item for item in commands}
    visible = set(visible_ids)
    if (source_id not in visible or source_id not in mapping or target_id == source_id
            or target_group not in {group_name(item.get('group')) for item in commands
                                    if item['id'] in visible}):
        return None
    source = mapping[source_id]
    old_group = group_name(source.get('group'))
    roots = settings.get('group_projects', {})
    if roots.get(old_group) != roots.get(target_group):
        return None
    if target_id and (target_id not in visible or target_id not in mapping
                      or group_name(mapping[target_id].get('group')) != target_group):
        return None
    if old_group == target_group:
        ids = [item['id'] for item in commands if item['id'] in visible
               and group_name(item.get('group')) == old_group]
        ids.remove(source_id)
        position = ids.index(target_id) + int(after) if target_id else len(ids)
        ids.insert(position, source_id)
        return reorder_visible(commands, ids)
    moved = dict(source)
    moved.pop('group', None)
    if target_group:
        moved['group'] = target_group
    result = [item for item in commands if item['id'] != source_id]
    if target_id:
        position = next(i for i, item in enumerate(result) if item['id'] == target_id) + int(after)
    else:
        position = 1 + max(i for i, item in enumerate(result)
                           if group_name(item.get('group')) == target_group)
    result.insert(position, moved)
    return result


def export_group(path, commands, group):
    if group is None:
        raise ValueError('Select a group')
    entries = matching_commands(commands, group)
    if not entries:
        raise ValueError('Empty group')
    # No local IDs or shortcuts in exchange files.
    portable = [{key: value for key, value in item.items() if key not in ('id', 'shortcut', 'group', 'target_profile', 'clear_before')}
                for item in entries]
    text = json.dumps({'schema': 1, 'kind': 'shelldeck-quick-group', 'group': group,
                       'commands': portable}, ensure_ascii=False, indent=2)
    if len(text.encode('utf-8')) > MAX_EXCHANGE_BYTES:
        raise ValueError('Exchange too large')
    save_draft(Path(path), text)


def import_group(path, existing):
    """Validate complete exchange before mutation; no commands are executed."""
    from shelldeck_quick_commands import normalized_command
    with Path(path).open('rb') as handle:
        raw = handle.read(MAX_EXCHANGE_BYTES + 1)
    if len(raw) > MAX_EXCHANGE_BYTES:
        raise ValueError('Exchange too large')
    payload = json.loads(raw.decode('utf-8'))
    if (not isinstance(payload, dict) or type(payload.get('schema')) is not int
            or payload['schema'] != 1 or payload.get('kind') != 'shelldeck-quick-group'
            or not isinstance(payload.get('group'), str)
            or group_name(payload['group']) != payload['group']):
        raise ValueError('Invalid exchange')
    entries = payload.get('commands')
    if not isinstance(entries, list) or not entries or len(entries) + len(existing) > MAX_COMMANDS:
        raise ValueError('Invalid command count')
    result = []
    for item in entries:
        if (not isinstance(item, dict) or not isinstance(item.get('name'), str)
                or not isinstance(item.get('command'), str)
                or not item['command'].strip()
                or any(not c.isprintable() and c not in '\u200c\u200d' for c in item['name'])):
            raise ValueError('Invalid command')
        variants = item.get('variants')
        if variants is not None and (not isinstance(variants, dict)
                or not set(variants) <= {'posix', 'mac', 'powershell', 'cmd'}
                or not all(isinstance(value, str) for value in variants.values())):
            raise ValueError('Invalid variants')
        for value in (item['command'], *(variants or {}).values()):
            normalize_draft(value)
            if '\r' in value:
                raise ValueError('Invalid newline')
        # Import cannot register hotkeys, bypass confirmation, or open a new tab.
        clean = {'name': item['name'], 'command': item['command'], 'id': uuid4().hex,
                 'group': payload['group'], 'confirm': True, 'shortcut': '',
                 'use_precommand': False, 'new_tab': False,
                 'number_label': item.get('number_label') is True,
                 'color': item.get('color'), 'text_color': item.get('text_color'), 'symbol': item.get('symbol')}
        if variants:
            clean['variants'] = variants
        result.append(normalized_command(clean))
    return result


def project_root(value):
    """Only explicit absolute local paths; no filesystem search or cwd fallback."""
    if not isinstance(value, str) or not value or '\x00' in value:
        return ''
    path = Path(value)
    if not path.is_absolute():
        return ''
    try:
        return str(path.resolve())
    except (OSError, ValueError, RuntimeError):
        return ''


def group_preferences(payload, commands):
    declared = payload.get('declared_groups', [])
    declared = list(dict.fromkeys(group_name(n) for n in declared[:MAX_COMMANDS] if group_name(n))) if isinstance(declared, list) else []
    names = set(group_names(commands)) | set(declared)
    order = payload.get('group_order', [])
    order = list(dict.fromkeys(n for n in order if isinstance(n, str) and n in names | {''})) if isinstance(order, list) else []
    colors = payload.get('group_colors', {})
    colors = {name: color_value(value) for name, value in colors.items()
              if name in names | {''} and color_value(value)} if isinstance(colors, dict) else {}
    extra = {}
    for key, validator in (('group_text_colors', color_value), ('group_symbols', symbol_value)):
        raw = payload.get(key, {})
        if isinstance(raw, dict):
            extra[key] = {name: validator(value) for name, value in raw.items()
                          if name in names | {''} and validator(value)}
    roots = payload.get('group_projects', {})
    collapsed = payload.get('collapsed_groups', [])
    return {
        **({'declared_groups': declared} if declared else {}),
        **({'group_order': order} if order else {}),
        **({'group_colors': colors} if colors else {}),
        **{key: values for key, values in extra.items() if values},
        'grouped_view': payload.get('grouped_view', True) is True,
        'auto_project_groups': payload.get('auto_project_groups') is True,
        'group_projects': {name: root for name, value in roots.items()
                           if name in names and (root := project_root(value))}
                          if isinstance(roots, dict) else {},
        'collapsed_groups': sorted({name for name in collapsed
                                    if isinstance(name, str) and name in names | {''}})
                            if isinstance(collapsed, list) else [],
    }


def group_allowed(item, roots, directory):
    root = roots.get(group_name(item.get('group')))
    if not root:
        return True
    current = project_root(directory)
    if not current:
        return False
    try:
        return Path(current).is_relative_to(Path(root))
    except (OSError, ValueError):
        return False


def project_commands(commands, roots, directory, automatic):
    return [item for item in commands if not automatic or group_allowed(item, roots, directory)]


def group_sections(commands):
    """First occurrence order; order inside each section is unchanged."""
    sections = {}
    for item in commands:
        sections.setdefault(group_name(item.get('group')), []).append(item)
    return list(sections.items())


def change_group(settings, old, new):
    """Rename or dissolve without losing commands or changing IDs/hotkeys."""
    names = managed_group_names(settings)
    if old not in names or (new and (group_name(new) != new or new in names)):
        raise ValueError('Invalid or occupied group name')
    commands = []
    for item in settings['commands']:
        if group_name(item.get('group')) == old:
            item = dict(item)
            item.pop('group', None)
            if new:
                item['group'] = new
        commands.append(item)
    roots = dict(settings.get('group_projects', {}))
    root = roots.pop(old, None)
    if new and root:
        roots[new] = root
    collapsed = set(settings.get('collapsed_groups', []))
    if old in collapsed:
        collapsed.remove(old)
        if new:
            collapsed.add(new)
    declared = [name for name in settings.get('declared_groups', []) if name != old]
    if old in settings.get('declared_groups', []) and new:
        declared.append(new)
    order = [new if name == old else name for name in settings.get('group_order', [])
             if name != old or new]
    candidate = {**settings, 'commands': commands, 'group_projects': roots,
                 'collapsed_groups': sorted(collapsed)}
    for key in ('group_colors', 'group_text_colors', 'group_symbols'):
        if key in settings:
            values = dict(settings[key])
            value = values.pop(old, None)
            if new and value:
                values[new] = value
            candidate[key] = values
    if 'declared_groups' in settings:
        candidate['declared_groups'] = declared
    if 'group_order' in settings:
        candidate['group_order'] = order
    return candidate


def command_from_draft(text, name, group='', use_precommand=False):
    from shelldeck_quick_commands import normalized_command
    text = normalize_draft(text)
    if not text.strip():
        raise ValueError('Empty draft')
    return normalized_command({'command': text, 'name': name, 'group': group,
                               'confirm': True, 'use_precommand': use_precommand})
