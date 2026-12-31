"""Conservative, offline grouping of saved commands. No shell evaluation."""
from copy import deepcopy
import re
import unicodedata

from shelldeck_quick_groups import group_name, managed_group_names, group_preferences, MAX_COMMANDS
from shelldeck_quick_appearance import automatic_colors

MODES = ('name', 'command', 'name_first', 'command_first', 'combined')
# Name matching is token based; ambiguous results never win by list order.
NAME_RULES = {
    'launch': r'\b(start(?:en)?|appstart|anwendungsstart|launch|run|öffnen|open)\b',
    'build': r'\b(pack(?:en|age)?|build|kompilieren|compile|bundle|installer|dist)\b',
    'test': r'\b(?:paralleltest|test(?:en|s|ing)?|pytest|unittest)\b',
    'system': r'\b(ram|speicher|memory|disk|prozesse|process(?:es)?|htop|top|systemüberwachung)\b',
    'navigation': r'\b(pfad|dateien|zurück|home|navigation|files|path|directory|folder)\b',
    'git': r'\b(git|versionsverwaltung|version control)\b',
    'environment': r'\b(venv|virtualenv|entwicklungsumgebung|environment|activate)\b',
    'terminal': r'\b(leeren|verlauf|clear|history|terminalpflege)\b',
}
# Match command heads and known subcommands only, not arbitrary arguments.
COMMAND_RULES = {
    'launch': r'^(?:python(?:3(?:\.\d+)?)?\s+(?!(?:-m\s+|setup\.py\b|(?:\S*/)?test[_\w]*\.py\b))\S+\.py\b|(?:xdg-open|open|start)\b|(?:npm|pnpm|yarn)\s+(?:run\s+)?(?:start|dev)\b|\S+\.appimage\b)',
    'build': r'^(?:make\b|cmake\b|ninja\b|gcc\b|g\+\+\b|(?:python\S*\s+-m\s+)?(?:nuitka|pyinstaller|build)\b|(?:npm|pnpm|yarn)\s+(?:run\s+)?(?:build|pack|package)\b|(?:cargo|dotnet|gradle|mvn)\s+(?:build|package|assemble|publish)\b|dpkg-deb\b)',
    'test': r'^(?:pytest\b|(?:python\S*\s+-m\s+)(?:pytest|unittest)\b|(?:npm|pnpm|yarn)\s+(?:run\s+)?test\b|(?:cargo|dotnet|gradle|mvn)\s+test\b)',
    'system': r'^(?:free|df|du|ps|top|htop|vm_stat|tasklist|systeminfo|get-process|get-psdrive|get-ciminstance)\b',
    'navigation': r'^(?:cd|pwd|ls|dir|set-location|get-location|get-childitem)\b',
    'git': r'^git\b',
    'environment': r'^(?:(?:source|\.)\s+\S*?(?:venv|env)\S*/(?:bin/)?activate\b|(?:python\S*\s+-m\s+venv|virtualenv|conda\s+activate)\b)',
    'terminal': r'^(?:clear|cls|clear-host|history|get-history|doskey\s+/history)\b',
}
ALIASES = {
    'launch': ('appstart', 'anwendungsstart', 'starten', 'launch', 'app launch'),
    'build': ('packen', 'kompilieren', 'packen und kompilieren', 'build', 'builds', 'packaging'),
    'test': ('test', 'tests', 'testen'),
    'system': ('system', 'systemüberwachung', 'system monitoring'),
    'navigation': ('navigation',), 'git': ('git', 'versionsverwaltung', 'version control'),
    'environment': ('venv', 'entwicklungsumgebung', 'environment'),
    'terminal': ('terminalpflege', 'terminal maintenance'),
}


def folded(value):
    return unicodedata.normalize('NFKC', str(value)).casefold()


def name_evidence(value, aliases=None):
    text = folded(value).replace('_', ' ')
    evidence = {key for key, pattern in NAME_RULES.items() if re.search(pattern, text)}
    # Recognize the localized category names and established aliases as whole names.
    if aliases:
        evidence.update(key for key, names in aliases.items()
                        if text.strip() in {folded(n) for n in names})
    return evidence


def command_evidence(value):
    # Deliberately not a shell parser: split simple chains, ignore quoted
    # strings as evidence, and do not resolve variables or run commands.
    text = folded(value)
    # A quoted argument containing '&& git' must not become a command head.
    text = re.sub(r'''"(?:\\.|[^"\\])*"|'[^']*'|\\. ''', ' ', text, flags=re.X)
    evidence = set()
    for segment in re.split(r'&&|\|\||[;\n]', text):
        head = segment.strip()
        # Common development wrappers and absolute/venv Python executables.
        # Strip only these known prefixes, never expand a variable or a path.
        head = re.sub(r'^(?:uv|poetry|pipenv)\s+run\s+', '', head)
        head = re.sub(r'^\S+/(?=python(?:3(?:\.\d+)?)?(?:\s|$))', '', head)
        for key, pattern in COMMAND_RULES.items():
            if re.search(pattern, head):
                evidence.add(key)
    # cd/source/clear are common setup steps before the real operation.
    primary = evidence - {'navigation', 'environment', 'terminal'}
    return primary or evidence


def classify(item, mode, aliases=None):
    if mode not in MODES:
        raise ValueError('Invalid grouping mode')
    names = name_evidence(item.get('name', ''), aliases)
    commands = set()
    for text in (item.get('command', ''), *(item.get('variants') or {}).values()):
        commands.update(command_evidence(text))
    if mode == 'name':
        evidence = names
    elif mode == 'command':
        evidence = commands
    elif mode == 'name_first':
        evidence = names if len(names) == 1 else commands if not names else names & commands or names
    elif mode == 'command_first':
        evidence = commands if len(commands) == 1 else names if not commands else commands & names or commands
    else:
        evidence = names | commands
        # A profile is a weak hint only when neither stronger signal exists.
        if not evidence:
            evidence = name_evidence(item.get('target_profile', ''), aliases)
    return next(iter(evidence)) if len(evidence) == 1 else None


def proposals(settings, labels, aliases, *, mode='combined', include_grouped=False,
              create=True, prefer_existing=True):
    """Return preview rows (id, current, proposed, reason), never mutate input."""
    existing = managed_group_names(settings)
    roots = settings.get('group_projects', {})
    rows = []
    for item in settings['commands']:
        old = group_name(item.get('group'))
        if old and not include_grouped:
            continue
        category = classify(item, mode, aliases)
        if roots.get(old):
            rows.append((item['id'], old, old, 'binding'))
            continue
        if category is None:
            rows.append((item['id'], old, old, 'unclear'))
            continue
        label = labels[category]
        equivalents = {folded(n) for n in (*ALIASES[category], *aliases[category], label)}
        matches = [n for n in existing if folded(n) in equivalents]
        exact = [n for n in existing if folded(n) == folded(label)]
        preferred = matches if prefer_existing else exact
        safe = [n for n in preferred if not roots.get(n)]
        if len(safe) == 1:
            target, reason = safe[0], 'match'
        elif len(safe) > 1:
            target, reason = old, 'unclear'
        elif preferred or any(roots.get(n) for n in exact):
            target, reason = old, 'binding'
        elif create and group_name(label) == label and label:
            target, reason = label, 'new'
        else:
            target, reason = old, 'missing'
        rows.append((item['id'], old, target, reason))
    return rows


def apply_grouping(settings, assignments, allowed_new=(), *, color_new=False):
    """Validate complete preview, preserve execution fields and project scope."""
    existing = set(managed_group_names(settings))
    permitted = set(allowed_new)
    roots = settings.get('group_projects', {})
    commands = settings['commands']
    if not set(assignments) <= {item['id'] for item in commands}:
        raise ValueError('Unknown command')
    result = deepcopy(settings)
    created = []
    changed = False
    for item in result['commands']:
        old = group_name(item.get('group'))
        target = assignments.get(item['id'], old)
        if target == old:
            continue
        if not isinstance(target, str) or group_name(target) != target:
            raise ValueError('Invalid group')
        if roots.get(old) != roots.get(target):
            raise ValueError('Project binding conflict')
        if target and target not in existing:
            if target not in permitted:
                raise ValueError('Unapproved new group')
            if target not in created:
                created.append(target)
        changed = True
        if target:
            item['group'] = target
        else:
            item.pop('group', None)
    if not changed:
        return result
    if len(existing | set(created)) > MAX_COMMANDS:
        raise ValueError('Group limit')
    declared = list(dict.fromkeys([*result.get('declared_groups', []),
                                  *managed_group_names(settings), *created]))
    result['declared_groups'] = declared
    if color_new and created:
        colors = automatic_colors(result, 'groups').get('group_colors', {})
        result['group_colors'] = {**result.get('group_colors', {}), **{n: colors[n] for n in created}}
    result.update(group_preferences(result, result['commands']))
    return result


def undo_candidate(current, history):
    """Fail closed if anything changed after the grouping; no lost edits."""
    if history is None or current != history[1]:
        raise ValueError('Grouping no longer current')
    return deepcopy(history[0])
