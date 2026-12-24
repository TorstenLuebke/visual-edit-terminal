#!/usr/bin/env python3
"""Read-only inventory of possible user-facing Python texts (not a proof of coverage).

Run from any directory with Python 3.12+: python tools/audit_i18n_surface.py
No Qt import, external service, file writes or command execution is required.
"""
from __future__ import annotations

import argparse
import ast
from collections import Counter, defaultdict, deque
from hashlib import sha256
import json
from pathlib import Path


# Positional text arguments; named arguments are checked independently.
TEXT_ARGS = {
    name: (0,) for name in (
        'QAction', 'QLabel', 'QPushButton', 'QToolButton', 'QCheckBox',
        'QRadioButton', 'QGroupBox', 'QMenu', 'QListWidgetItem', 'QTreeWidgetItem',
        'QTableWidgetItem', 'setText', 'setWindowTitle', 'setToolTip',
        'setStatusTip', 'setWhatsThis', 'setPlaceholderText', 'setInformativeText',
        'setDetailedText', 'setTitle', 'setHeaderLabels', 'setHorizontalHeaderLabels',
        'addAction', 'addMenu', 'addItems', 'show_status', 'showMessage',
        'setPlainText', 'appendPlainText', 'insertPlainText', 'setHtml',
        'setAccessibleName', 'setAccessibleDescription', 'setWindowIconText',
    )
}
TEXT_ARGS.update({name: (1, 2) for name in (
    'information', 'warning', 'critical', 'question', 'localized_question',
    'localized_warning', 'localized_information', 'getText', 'getItem',
    'getInt', 'getDouble', 'getMultiLineText', 'getOpenFileName',
    'getSaveFileName', 'getExistingDirectory', 'localized_choice_input',
    'localized_text_input', 'localized_int_input', 'localized_multiline_input',
)})
TEXT_ARGS.update({'showText': (1,), 'addTab': (1,), 'insertTab': (2,), 'setTabText': (1,),
                  'setTabToolTip': (1,), 'addItem': (0,), 'insertItem': (1,),
                  'setItemText': (1,), 'setTextFormat': (), 'setLabelText': (0,),
                  'activate_interaction_prompt_mode': (0,),
                  'reset_interaction_prompt_mode': (0,),
                  'reset_password_prompt_mode': (0,),
                  'queue_terminal_output': (0,), 'append_system_message': (0,),
                  'append_output': (0,), 'append_error': (0,)})
TEXT_KEYWORDS = {'text', 'title', 'caption', 'label', 'message', 'tooltip', 'placeholderText', 'status_message', 'prompt_text'}


def call_name(node):
    return getattr(node, 'id', getattr(node, 'attr', ''))


def _expression_kind(node):
    if isinstance(node, ast.Constant):
        return 'literal' if isinstance(node.value, str) and node.value.strip() else None
    if isinstance(node, (ast.List, ast.Tuple)):
        kinds = {_expression_kind(item) for item in node.elts} - {None}
        return 'expression' if len(kinds) > 1 else next(iter(kinds), None)
    if isinstance(node, ast.Call) and call_name(node.func) in ('translate', 'help_label'):
        return 'translated'
    # Includes data, concatenations, f-strings and dynamic menu labels. Do not
    # classify them as errors merely because static analysis cannot trace them.
    return 'expression'


def expression_evidence(node):
    """Triage hints only: nested translation keys and visible literal fragments.

    Keys may occur inside arguments without covering the entire text. Do not
    infer translation completeness or classify user data as untranslated prose.
    """
    keys = sorted({child.args[0].value for child in ast.walk(node)
                   if isinstance(child, ast.Call)
                   and call_name(child.func) in ('translate', 'help_label')
                   and child.args and isinstance(child.args[0], ast.Constant)
                   and isinstance(child.args[0].value, str)})

    def fragments(value):
        if isinstance(value, ast.Constant) and isinstance(value.value, str):
            yield value.value
        elif isinstance(value, (ast.List, ast.Tuple, ast.JoinedStr)):
            for item in (value.values if isinstance(value, ast.JoinedStr) else value.elts):
                yield from fragments(item)
        elif isinstance(value, ast.BinOp) and isinstance(value.op, ast.Add):
            yield from fragments(value.left)
            yield from fragments(value.right)
        elif isinstance(value, ast.IfExp):
            yield from fragments(value.body)
            yield from fragments(value.orelse)
        elif isinstance(value, ast.Call) and isinstance(value.func, ast.Attribute) and value.func.attr == 'format':
            yield from fragments(value.func.value)

    return {'translation_keys': keys,
            'literal_fragments': [text for text in fragments(node) if text.strip()]}


def expression_fingerprint(node):
    """Stable structural identity, independent of line numbers and unparse style."""
    def canonical(value):
        if isinstance(value, ast.AST):
            return [type(value).__name__, {key: canonical(item) for key, item in ast.iter_fields(value)
                                           if item is not None and item != []}]
        if isinstance(value, list):
            return [canonical(item) for item in value]
        # Constant values can include bytes, complex numbers or Ellipsis.
        if not isinstance(value, (str, int, float, bool, type(None))):
            return [type(value).__name__, repr(value)]
        return value

    encoded = json.dumps(canonical(node), ensure_ascii=True, sort_keys=True, separators=(',', ':'))
    return sha256(encoded.encode('ascii')).hexdigest()


def scan_source(source, filename):
    result = []
    tree = ast.parse(source, filename=filename)
    parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}

    def scope(node):
        names = []
        while node in parents:
            node = parents[node]
            if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                names.append(node.name)
        return '.'.join(reversed(names)) or '<module>'

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = call_name(node.func)
        # QTextEdit.append is also used for ShellDeck-generated notices.
        # Do not mistake unrelated list.append calls for GUI text.
        is_output_append = (name == 'append' and isinstance(node.func, ast.Attribute)
                            and isinstance(node.func.value, ast.Attribute)
                            and node.func.value.attr == 'output_area')
        is_painted_text = name == 'drawText' and isinstance(node.func, ast.Attribute)
        is_stderr = (name == 'print' and any(kw.arg == 'file'
                     and isinstance(kw.value, ast.Attribute)
                     and isinstance(kw.value.value, ast.Name)
                     and kw.value.value.id == 'sys' and kw.value.attr == 'stderr'
                     for kw in node.keywords))
        # QFormLayout.addRow(label, field) can take either a text or a widget.
        # Single-widget overloads contain no explicit label argument.
        is_form_row = name == 'addRow' and len(node.args) >= 2
        # Avoid QSyntaxHighlighter.setFormat(start, length, format).
        is_progress_format = (name == 'setFormat' and len(node.args) == 1
                              and isinstance(node.func, ast.Attribute))
        if name not in TEXT_ARGS and not (is_output_append or is_painted_text or is_stderr
                                          or is_form_row or is_progress_format):
            continue
        if is_painted_text:
            # QPainter.drawText(point,text), (x,y,text), (rect,flags,text),
            # (x,y,w,h,flags,text); optional boundingRect follows the text.
            positions = {2: (1,), 3: (2,), 4: (2,), 6: (5,), 7: (5,)}.get(len(node.args), ())
        elif is_stderr:
            positions = tuple(range(len(node.args)))
        else:
            positions = (0,) if (is_output_append or is_form_row or is_progress_format) else TEXT_ARGS[name]
        args = [(str(i), node.args[i]) for i in positions if i < len(node.args)]
        # QAction(QIcon(...), text, parent) and addAction(QIcon(...), text, ...).
        if name in ('QAction', 'addAction') and len(node.args) > 1 and isinstance(node.args[0], ast.Call) and call_name(node.args[0].func) == 'QIcon':
            args = [('1', node.args[1])]
        args.extend((kw.arg, kw.value) for kw in node.keywords if kw.arg in TEXT_KEYWORDS)
        for slot, arg in args:
            kind = _expression_kind(arg)
            if kind:
                result.append({'file': filename, 'line': arg.lineno, 'column': arg.col_offset,
                               'call': name, 'argument': slot, 'kind': kind, 'scope': scope(node),
                               'expression': ast.unparse(arg), 'fingerprint': expression_fingerprint(arg),
                               **expression_evidence(arg)})
    return sorted(result, key=lambda row: (row['line'], row['column'], row['call']))


def scan_tree(root):
    files = sorted(p for p in (root / 'src').rglob('*.py')
                   if not p.name.startswith(('test_', 'smoke_test_'))
                   and p.name != 'conftest.py' and '__pycache__' not in p.parts)
    results = []
    for file in files:
        results.extend(scan_source(file.read_text(encoding='utf-8'), file.relative_to(root).as_posix()))
    return {'files_scanned': len(files), 'candidates': results}


REVIEW_STATUSES = frozenset(('fragment_reviewed', 'translation_reference', 'action_reference',
                             'nontext_parent', 'traced_helper', 'data_reviewed', 'pending_trace',
                             'action_reviewed', 'catalog_reviewed', 'forwarding_reviewed'))


# Explicit contracts for generic display helpers. These are local call sites,
# not a guarantee about callers in external embedding applications.
FORWARDING_GROUPS = (
    'status', 'help_html', 'localized_text_input', 'localized_warning',
    'localized_information', 'localized_question', 'localized_int_input',
    'localized_choice_input', 'localize_standard_dialog', 'localized_multiline_input',
    'quick_question', 'shortcut_validator', 'reset_password_prompt_mode',
    'reset_interaction_prompt_mode',
)


def catalog_expression_evidence(expression):
    """Record actual literal keys and keyword arguments of nested format calls."""
    tree = ast.parse(expression, mode='eval')
    keys = set()
    formats = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and call_name(node.func) == 'translate':
            if not node.args or not isinstance(node.args[0], ast.Constant) or not isinstance(node.args[0].value, str):
                raise ValueError('Non-literal translation key requires separate review')
            keys.add(node.args[0].value)
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr == 'format' and isinstance(node.func.value, ast.Call)
                and call_name(node.func.value.func) == 'translate'):
            continue
        if node.args or any(kw.arg is None for kw in node.keywords):
            raise ValueError('Non-keyword format call requires separate review')
        formats.append({'key': node.func.value.args[0].value,
                        'fields': sorted(kw.arg for kw in node.keywords)})
    return {'catalog_keys': sorted(keys),
            'formats': sorted(formats, key=lambda row: (row['key'], row['fields']))}


def collect_forwarding_callers(root):
    """Stable inventory of direct project call sites of reviewed forwarding helpers.

    This is deliberately not whole-program call-graph analysis. Scope names and
    structural call fingerprints make newly added/changed calls visible, including
    duplicate invocations. External callers and indirect aliases are not inferred.
    """
    groups = {name: [] for name in FORWARDING_GROUPS}
    for file in sorted((root / 'src').rglob('*.py')):
        if file.name.startswith(('test_', 'smoke_test_')) or file.name == 'conftest.py' or '__pycache__' in file.parts:
            continue
        filename = file.relative_to(root).as_posix()
        tree = ast.parse(file.read_text(encoding='utf-8'), filename=filename)
        parents = {child: parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
        for call in ast.walk(tree):
            if not isinstance(call, ast.Call):
                continue
            name = call_name(call.func)
            if name in ('show_status', '_bash_click_status', 'activate_interaction_prompt_mode'):
                group = 'status'
            elif name in ('profile_choice', 'workspace_choice'):
                group = 'localized_text_input'
            elif name == 'setHtml' and filename == 'src/shelldeck_help_dialog.py' and ast.unparse(call.func) == 'self.page.setHtml':
                group = 'help_html'
            elif name == 'QuickCommandDialog':
                group = 'shortcut_validator'
            elif name in groups:
                group = name
            else:
                continue
            scope = []
            current = call
            while current in parents:
                current = parents[current]
                if isinstance(current, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                    scope.append(current.name)
            groups[group].append({'file': filename, 'scope': '.'.join(reversed(scope)) or '<module>',
                                  'expression': ast.unparse(call), 'fingerprint': expression_fingerprint(call)})
    return {group: sorted(rows, key=lambda row: (row['file'], row['scope'], row['fingerprint']))
            for group, rows in groups.items()}


def compare_dynamic_review(candidates, previous):
    """Match explicit review records by scope and structural expression, including duplicates.

    This is a review ledger, not proof of data flow or translation correctness.
    Changed/new expressions are not automatically approved. Line shifts alone
    do not invalidate an assessment. A removed entry is reported separately.
    """
    def identity(row):
        return tuple(row[field] for field in ('file', 'scope', 'call', 'argument', 'fingerprint'))

    records = defaultdict(deque)
    for row in previous:
        if row['status'] not in REVIEW_STATUSES or not isinstance(row['note'], str) or not row['note'].strip():
            raise ValueError('Invalid dynamic review record')
        if row['status'] == 'action_reviewed':
            if (row['call'] != 'addAction' or not row.get('sources')
                    or not isinstance(row.get('action_labels'), list) or not row['action_labels']
                    or not all(isinstance(label, str) and label.strip() for label in row['action_labels'])
                    or not isinstance(row.get('catalog_keys'), list)
                    or not all(isinstance(key, str) and key.strip() for key in row['catalog_keys'])):
                raise ValueError('Invalid reviewed action evidence')
        if row['status'] == 'catalog_reviewed':
            expected = catalog_expression_evidence(row['expression'])
            if (not row.get('sources') or not expected['catalog_keys']
                    or any(row.get(field) != value for field, value in expected.items())):
                raise ValueError('Invalid reviewed catalog evidence')
        if row['status'] == 'forwarding_reviewed':
            if not row.get('sources') or row.get('caller_group') not in FORWARDING_GROUPS:
                raise ValueError('Invalid reviewed forwarding evidence')
        records[identity(row)].append(row)
    matched, new = [], []
    for row in candidates:
        if row['kind'] != 'expression':
            continue
        queue = records.get(identity(row))
        if queue:
            record = queue.popleft()
            if record['status'] == 'catalog_reviewed' and any(
                    record.get(field) != value for field, value in catalog_expression_evidence(row['expression']).items()):
                raise ValueError('Catalog evidence differs from current source')
            matched.append({**row, 'status': record['status'], 'note': record['note'],
                            **{field: record[field] for field in ('sources', 'action_labels', 'catalog_keys', 'formats', 'caller_group')
                               if field in record}})
        else:
            new.append(row)
    stale = [record for queue in records.values() for record in queue]
    return {'counts': dict(Counter(row['status'] for row in matched)),
            'matched': matched, 'new': new, 'stale': stale}


def review_source_fingerprint(root, filename, scope, *, _trees=None):
    """Fingerprint an explicitly inspected producer or enclosing function.

    This is a change detector, not an automatic data-flow proof. Comments and
    line offsets are ignored; changes inside the inspected scope need review.
    """
    relative = Path(filename)
    if relative.is_absolute() or '..' in relative.parts or relative.suffix != '.py':
        raise ValueError('Invalid source reference')
    root = root.resolve()
    path = (root / relative).resolve()
    if not path.is_relative_to(root):
        raise ValueError('Source reference outside project')
    if _trees is None:
        _trees = {}
    if path not in _trees:
        _trees[path] = ast.parse(path.read_text(encoding='utf-8'), filename=filename)
    node = _trees[path]

    def scoped_definitions(container):
        # Definitions can occur inside an if/try/with block; do not cross a
        # nested definition until its explicit scope component is selected.
        for child in ast.iter_child_nodes(container):
            if isinstance(child, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                yield child
            else:
                yield from scoped_definitions(child)

    for name in scope.split('.'):
        matches = [child for child in scoped_definitions(node) if child.name == name]
        if len(matches) != 1:
            raise ValueError(f'Unknown or ambiguous scope: {filename}:{scope}')
        node = matches[0]
    return expression_fingerprint(node)


def review_source_changes(root, records):
    """Report missing or modified evidence independently of sink identity."""
    cache = {}
    trees = {}
    changes = []
    for record in records:
        for source in record.get('sources', []):
            key = (source['file'], source['scope'])
            if key not in cache:
                try:
                    cache[key] = review_source_fingerprint(root, *key, _trees=trees)
                except (OSError, ValueError, SyntaxError):
                    cache[key] = None
            current = cache[key]
            if current != source['fingerprint']:
                changes.append({'file': record['file'], 'scope': record['scope'],
                                'expression': record['expression'], 'source': source,
                                'current_fingerprint': current})
    return changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--kind', choices=('all', 'literal', 'expression', 'translated'), default='all')
    parser.add_argument('--review-dynamic', action='store_true',
                        help='compare dynamic candidates with the explicit review ledger')
    options = parser.parse_args()
    if options.review_dynamic and options.kind != 'all':
        parser.error('--review-dynamic cannot be combined with --kind')
    report = scan_tree(options.root)
    if options.review_dynamic:
        previous = json.loads((options.root / 'docs/i18n_dynamic_review.json').read_text(encoding='utf-8'))
        review = compare_dynamic_review(report['candidates'], previous)
        review['changed_sources'] = review_source_changes(options.root, previous)
        expected_callers = json.loads((options.root / 'docs/i18n_forwarding_callers.json').read_text(encoding='utf-8'))
        actual_callers = collect_forwarding_callers(options.root)
        review['changed_caller_groups'] = sorted(group for group in set(expected_callers) | set(actual_callers)
                                                if expected_callers.get(group) != actual_callers.get(group))
        print(json.dumps(review, ensure_ascii=False, indent=2))
        return
    if options.kind != 'all':
        report['candidates'] = [row for row in report['candidates'] if row['kind'] == options.kind]
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
