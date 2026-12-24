"""Localization foundation: strict catalog and isolated live language changes."""
from __future__ import annotations

import ast
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from shelldeck_i18n import (CATALOGS, LANGUAGES, load_language, normalize_language,
                            save_language, translate, update_labels)
from shelldeck_i18n_catalog import KEYS

MAIN = Path(__file__).with_name('main.py')
EXPECTED = set('ar br cs de el en es fa fr hi it ja ko nl pl ru sv th tr uk vi zh'.split())


def _method(name, namespace):
    tree = ast.parse(MAIN.read_text(encoding='utf-8'))
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef)
               and node.name == 'TerminalWindow')
    node = next(node for node in cls.body if isinstance(node, ast.FunctionDef)
                and node.name == name)
    env = dict(namespace)
    exec(compile(ast.Module(body=[node], type_ignores=[]), str(MAIN), 'exec'), env)
    return env[name]


def test_exact_visualedit_languages_and_key_coverage():
    assert set(LANGUAGES) == EXPECTED == set(CATALOGS)
    assert len(KEYS) == len(set(KEYS)) >= 21
    for code, catalog in CATALOGS.items():
        assert set(catalog) == set(KEYS), code
        assert all(isinstance(s, str) and s.strip() for s in catalog.values()), code
        if code != 'de':
            assert catalog['help.language_body'] != CATALOGS['de']['help.language_body']
            assert catalog['menu.language'] != CATALOGS['de']['menu.language']
    assert translate('file.new', 'en') == 'New tab'
    assert translate('file.new', 'fa') == 'زبانه جدید'
    assert translate('file.new', 'zh') == '新建标签页'


@pytest.mark.parametrize('code', sorted(EXPECTED))
def test_each_language_round_trips(tmp_path, code):
    path = tmp_path / 'preferences' / 'language.json'
    save_language(path, code)
    assert load_language(path) == code
    assert json.loads(path.read_text(encoding='utf-8')) == {'language': code}
    assert list(path.parent.iterdir()) == [path]


def test_fallback_and_invalid_persistence(tmp_path):
    path = tmp_path / 'language.json'
    assert load_language(path) == 'de'
    for value in ('{bad json', 'null', '[]', '{"language": 1}', '{"language": "xx"}'):
        path.write_text(value, encoding='utf-8')
        assert load_language(path) == 'de'
    assert normalize_language(' PT_BR ') == 'br'
    assert translate('menu.file', 'invalid') == '&Datei'
    assert translate('missing.key', 'en') == 'missing.key'
    with pytest.raises(ValueError):
        save_language(path, 'unknown')
    assert load_language(path) == 'de'


def test_failed_replace_preserves_preference_and_cleans_temp(tmp_path, monkeypatch):
    import shelldeck_i18n
    path = tmp_path / 'language.json'
    save_language(path, 'de')
    def fail(*args):
        raise OSError('simulated replacement failure')
    monkeypatch.setattr(shelldeck_i18n.os, 'replace', fail)
    with pytest.raises(OSError):
        save_language(path, 'en')
    assert load_language(path) == 'de'
    assert list(tmp_path.iterdir()) == [path]


def test_registered_setters_only():
    text, title = Mock(), Mock()
    targets = [('menu.file', title), ('file.new', text)]
    update_labels(targets, 'en')
    title.assert_called_once_with('File')
    text.assert_called_once_with('New tab')
    update_labels(targets, 'de')
    title.assert_called_with('&Datei')
    text.assert_called_with('Neuer Tab')


def test_live_switch_updates_labels_and_help_without_touching_shell(tmp_path):
    path = tmp_path / 'language.json'
    actions = {code: Mock() for code in LANGUAGES}
    setter = Mock()
    help_window = Mock()
    fake = SimpleNamespace(ui_language='de', language_actions=actions,
                           language_store_file=path, _help_window=help_window,
                           _language_targets=(('menu.file', setter),))
    refresh = _method('refresh_language_labels', dict(update_labels=update_labels, translate=translate))
    fake.refresh_language_labels = lambda: refresh(fake)
    warning = Mock()
    change = _method('change_ui_language', dict(LANGUAGES=LANGUAGES, save_language=save_language,
                      translate=translate, localized_warning=warning, APP_NAME='ShellDeck'))
    change(fake, 'ja')
    assert fake.ui_language == load_language(path) == 'ja'
    setter.assert_called_once_with('ファイル')
    actions['ja'].setChecked.assert_called_once_with(True)
    for code, action in actions.items():
        action.setToolTip.assert_called_once_with(translate("tip.language_choice", code))
    help_window.set_ui_language.assert_called_once_with('ja')
    warning.assert_not_called()
    change(fake, 'invalid')
    assert fake.ui_language == 'ja'
    assert setter.call_count == 1
    # No shell/tab methods exist on the fake: a terminal restart or input would fail this test.


def test_live_switch_handles_write_failure():
    warn, refresh, original_action = Mock(), Mock(), Mock()
    fake = SimpleNamespace(ui_language='de', language_actions={'de': original_action},
                           language_store_file=Path('unused'), refresh_language_labels=refresh)
    change = _method('change_ui_language', dict(LANGUAGES=LANGUAGES,
                     save_language=Mock(side_effect=OSError('readonly')), translate=translate,
                     localized_warning=warn, APP_NAME='ShellDeck'))
    change(fake, 'en')
    assert fake.ui_language == 'de'
    refresh.assert_not_called()
    original_action.setChecked.assert_called_once_with(True)
    warn.assert_called_once_with(fake, 'ShellDeck', translate('language.save_error', 'de'), 'de')


def test_constructor_binds_every_current_menu_and_action_key():
    tree = ast.parse(MAIN.read_text(encoding='utf-8'))
    assignment = next(n for n in ast.walk(tree) if isinstance(n, ast.Assign)
                      and any(isinstance(t, ast.Attribute) and t.attr == '_language_targets' for t in n.targets))
    bound = [row.elts[0].value for row in assignment.value.elts]
    assert len(bound) == len(set(bound))
    # Check actual translation calls in the UI modules and CLI parser,
    # not merely the presence of their keys in a catalog.
    trees = [tree] + [ast.parse(MAIN.with_name(name).read_text(encoding='utf-8'))
                      for name in ('shelldeck_terminal_grid.py', 'shelldeck_terminal_widget.py',
                                   'shelldeck_command_history.py', 'shelldeck_quick_commands_ui.py',
                                   'shelldeck_quick_shortcuts.py', 'shelldeck_i18n_dialogs.py',
                                   'shelldeck_i18n_backend_ui.py', 'shelldeck_i18n_integration_ui.py',
                                   'shelldeck_ollama.py', 'shelldeck_markdown.py', 'shelldeck_program_help_dialog.py',
                                   'shelldeck_file_context.py', 'shelldeck_help_dialog.py',
                                   'shelldeck_cli.py', 'shelldeck_startup_session.py', 'shelldeck_program_help.py')]
    dynamic = {node.args[0].value for source in trees for node in ast.walk(source)
               if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
               and node.func.id == 'translate' and node.args
               and isinstance(node.args[0], ast.Constant)}
    # Bash cursor messages use the explicitly tested localized status helper.
    dynamic.update(node.args[0].value for source in trees for node in ast.walk(source)
                   if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                   and node.func.attr == '_bash_click_status' and node.args
                   and isinstance(node.args[0], ast.Constant))
    # Integration results carry a stable translation key without importing UI code.
    integration_tree = ast.parse(MAIN.with_name('shelldeck_system_integration.py').read_text(encoding='utf-8'))
    for node in ast.walk(integration_tree):
        value = None
        if isinstance(node, ast.keyword) and node.arg == 'message_key':
            value = node.value
        elif isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'message_key' for t in node.targets):
            value = node.value
        if value is not None:
            dynamic.update(n.value for n in ast.walk(value) if isinstance(n, ast.Constant)
                           and isinstance(n.value, str) and n.value.startswith('integration.'))
    # Position and terminal context menus deliberately reuse these static labels.
    assert set(bound) & dynamic == {
        'view.left', 'view.right', 'file.new', 'file.duplicate', 'file.rename',
        'file.close', 'view.move', 'view.next', 'view.detach', 'view.reattach',
        'file.attach', 'ai.markdown', 'ai.stop', 'view.expand', 'view.quick',
        'view.pure', 'view.vt',
        # Shared labels in the settings dialogs.
        'settings.command', 'settings.history', 'settings.scrollback', 'settings.vt_scrollback',
        'view.pre_bar', 'view.single', 'view.horizontal', 'view.vertical', 'view.quad',
        # Shared titles in the color scheme and design dialogs.
        'settings.colors', 'settings.theme',
        # Shared command palette labels.
        'help.open', 'help.about',
        'ai.new', 'ai.model', 'ai.clear_chat',
        'ai.clear_context', 'ai.system',
        # Shared output export dialog title.
        'ai.save_output',
    }
    assert set(bound) | dynamic == set(KEYS)
