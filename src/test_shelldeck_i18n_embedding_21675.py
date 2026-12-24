"""Embedded terminal notices and explicit review of direct surface literals."""
import ast
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_i18n import LANGUAGES, translate
from shelldeck_i18n_embedding import EMBED_KEYS, EMBED_ROWS
from test_shelldeck_i18n_launch_21668 import terminal
from test_shelldeck_i18n_audit_21666 import _scanner, ROOT

QPROCESS = SimpleNamespace(ProcessState=SimpleNamespace(Running=1))


@pytest.mark.parametrize('code', LANGUAGES)
def test_embedded_directory_notices_and_unchanged_success(code, tmp_path):
    row = EMBED_ROWS[code]
    assert tuple(translate(key, code) for key in EMBED_KEYS) == row[:-1]
    assert row[-1] in translate('help.language_body', code)
    process = Mock()
    process.state.return_value = 1
    widget = SimpleNamespace(window=SimpleNamespace(ui_language=code),
                             current_working_directory='old', process=process,
                             shell_type='bash', append_system_message=Mock(),
                             write_shell_command=Mock(), update_input_prompt_label=Mock())
    setter = terminal('set_working_directory', Path=Path, QProcess=QPROCESS)
    missing = str(tmp_path / 'missing {raw} 日本語 فارسی')
    setter(widget, missing)
    widget.append_system_message.assert_called_once_with(row[0].format(path=missing))
    assert widget.current_working_directory == 'old'
    widget.write_shell_command.assert_not_called()
    widget.update_input_prompt_label.assert_not_called()
    process.state.assert_not_called()
    widget.append_system_message.reset_mock()
    bad = Mock()
    bad.expanduser.side_effect = OSError('invalid')
    terminal('set_working_directory', Path=Mock(return_value=bad), QProcess=QPROCESS)(widget, missing)
    widget.append_system_message.assert_called_once_with(row[1].format(path=missing))
    assert widget.current_working_directory == 'old'
    widget.write_shell_command.assert_not_called()
    process.state.assert_not_called()
    widget.append_system_message.reset_mock()
    valid = tmp_path / '日本語 فارسی {raw}'
    valid.mkdir()
    for shell, command in [('bash', 'cd'), ('cmd', 'cd /d')]:
        widget.shell_type = shell
        widget.write_shell_command.reset_mock()
        setter(widget, str(valid))
        assert widget.current_working_directory == str(valid.resolve())
        widget.write_shell_command.assert_called_once_with(f'{command} "{valid.resolve()}"')
    widget.append_system_message.assert_not_called()


@pytest.mark.parametrize('code', LANGUAGES)
def test_embedded_send_guard_and_exact_bytes(code):
    process = Mock()
    process.state.return_value = 0
    widget = SimpleNamespace(window=SimpleNamespace(ui_language=code), process=process,
                             append_system_message=Mock(), encode_process_input=Mock(side_effect=lambda s: s.encode()))
    send = terminal('send_text', QProcess=QPROCESS)
    payload = 'echo 日本語 فارسی {raw}\n'
    send(widget, payload)
    widget.append_system_message.assert_called_once_with(EMBED_ROWS[code][2])
    widget.encode_process_input.assert_not_called()
    process.write.assert_not_called()
    process.waitForBytesWritten.assert_not_called()
    widget.process = None
    send(widget, payload)
    assert widget.append_system_message.call_count == 2
    widget.process = process
    process.state.return_value = 1
    widget.append_system_message.reset_mock()
    send(widget, payload)
    widget.encode_process_input.assert_called_once_with(payload)
    process.write.assert_called_once_with(payload.encode())
    process.waitForBytesWritten.assert_called_once_with(1000)
    widget.append_system_message.assert_not_called()


def test_audit_embedding_channels():
    scanner = _scanner()
    rows = scanner.scan_source('''
widget.append_system_message('Notice')
widget.append_output(data)
widget.append_error(translate('error', language))
''', 'sample.py')
    assert [row['kind'] for row in rows] == ['literal', 'expression', 'translated']
    real = scanner.scan_tree(ROOT)['candidates']
    found = {key for row in real if row['call'] == 'append_system_message' for key in row['translation_keys']}
    assert set(EMBED_KEYS) <= found


def test_direct_literal_review_and_constructor_bindings():
    """New direct literals must be reviewed, not silently counted as translated."""
    tree = ast.parse((ROOT / 'src/main.py').read_text(encoding='utf-8'))
    binding = next(n for n in ast.walk(tree) if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Attribute) and t.attr == '_language_targets' for t in n.targets))
    labels = {ast.unparse(row.elts[1].value): row.elts[0].value for row in binding.value.elts
              if row.elts[1].attr in ('setTitle', 'setText')}
    constructors = {n.value.lineno: ast.unparse(n.targets[0]) for n in ast.walk(tree)
                    if isinstance(n, ast.Assign) and isinstance(n.value, ast.Call)}
    leftovers = Counter()
    bound_count = 0
    for row in _scanner().scan_tree(ROOT)['candidates']:
        if row['kind'] != 'literal':
            continue
        if row['file'] == 'src/main.py' and row['call'] in ('QAction', 'addMenu'):
            key = labels.get(constructors.get(row['line']))
            assert key is not None, row
            assert translate(key, 'de') == ast.literal_eval(row['expression']), row
            bound_count += 1
        else:
            leftovers[row['file'], row['call'], ast.literal_eval(row['expression'])] += 1
    assert bound_count == 71
    # Six toolbar initialization texts are refreshed by refresh_toolbar_language;
    # other entries are product/engine names, symbols, documented REC marker,
    # technical key name or stable default export filenames.
    expected = [
        ('main.py', 'addItem', 'Automatisch – empfohlen'),
        ('main.py', 'addItem', 'QProcess – kompatibel'),
        ('main.py', 'addItem', 'PTY/ConPTY – interaktiv'),
        ('main.py', 'addItem', 'Bash: kompatibel'),
        ('main.py', 'addItem', 'Bash: ohne Jobsteuerung'),
        ('main.py', 'QCheckBox', 'Vorbefehl aktiv'),
        ('main.py', 'QPushButton', '+'),
        ('main.py', 'addItem', 'QProcess'),
        ('main.py', 'addItem', 'PTY/ConPTY'),
        ('shelldeck_command_history.py', 'getSaveFileName', 'befehlsverlauf.csv'),
        ('shelldeck_quick_commands_ui.py', 'QPushButton', '❯'),
        ('shelldeck_quick_commands_ui.py', 'QPushButton', '📌'),
        ('shelldeck_quick_commands_ui.py', 'QPushButton', '+'),
        ('shelldeck_quick_commands_ui.py', 'QPushButton', '−'),
        ('shelldeck_terminal_grid.py', 'QLabel', '● REC'),
        ('shelldeck_terminal_grid.py', 'getSaveFileName', 'ShellDeck_VT_Rohdaten.bin'),
        ('shelldeck_terminal_grid.py', 'getSaveFileName', 'ShellDeck_VT_Diagnose.txt'),
        ('shelldeck_terminal_widget.py', 'addAction', 'Return/Enter'),
    ]
    assert leftovers == Counter(('src/' + file, call, text) for file, call, text in expected)
