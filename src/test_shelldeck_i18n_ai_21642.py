"""Check localized AI/client display without performing network or shell actions."""
import ast
import json
from pathlib import Path
from string import Formatter
from types import SimpleNamespace
from unittest.mock import Mock
from urllib.error import URLError

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate
from shelldeck_i18n_ai import AI_KEYS, AI_ROWS
from shelldeck_ollama import (build_generate_payload, extract_generate_response,
                              markdown_chat_export, ollama_api_error_message,
                              normalize_system_prompt)
from shelldeck_markdown import extract_code_blocks, ollama_answer_to_html
from test_shelldeck_i18n_21628 import _method


def _tab_method(name, **env):
    file = Path(__file__).with_name('shelldeck_terminal_widget.py')
    tree = ast.parse(file.read_text(encoding='utf-8'))
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef)
               and n.name == 'ShellDeckTerminalWidget')
    method = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == name)
    namespace = dict(translate=translate, Path=Path, **env)
    exec(compile(ast.Module(body=[method], type_ignores=[]), str(file), 'exec'), namespace)
    return namespace[name]


def fields(text):
    return sorted(field for _, field, _, _ in Formatter().parse(text) if field is not None)


@pytest.mark.parametrize('code', LANGUAGES)
def test_ai_catalog_and_protocol_data(code):
    assert set(AI_ROWS) == set(LANGUAGES)
    assert len(set(AI_KEYS)) == len(AI_KEYS) == len(AI_ROWS[code])
    for key, original, value in zip(AI_KEYS, AI_ROWS['de'], AI_ROWS[code], strict=True):
        assert fields(value) == fields(original)
        assert value.strip()
        if key == 'help.ai_update':
            assert value in CATALOGS[code]['help.language_body']
        else:
            assert translate(key, code) == value
    model, prompt, system = 'qwen3:latest', '日本語 {test}\nprint(42)', 'Persisch فارسی\n{rules}'
    tokens = [1, 2, 345]
    payload = build_generate_payload(model, prompt, context=tokens, system_prompt=system)
    assert payload == {'model': model, 'prompt': prompt, 'context': tokens,
                       'system': system, 'stream': False}
    assert extract_generate_response(json.dumps({'response': prompt, 'context': tokens}), code) == (prompt, tokens)
    with pytest.raises(RuntimeError, match='external raw error'):
        extract_generate_response('{"error":"external raw error"}', code)
    with pytest.raises(RuntimeError) as err:
        extract_generate_response('{"error":""}', code)
    assert str(err.value) == translate('ai_ui.unknown', code)
    exc = URLError('unmodified detail 日本語')
    assert ollama_api_error_message(exc, code) == translate('ai_ui.unreachable', code).format(error=exc)
    exc = ValueError('raw detail')
    assert ollama_api_error_message(exc, code) == translate('ai_ui.api_error', code).format(error=exc)
    content = markdown_chat_export(app_name='ShellDeck', model=model, system_prompt=system,
                                   transcript=prompt, ui_language=code)
    assert model in content and system in content and prompt in content
    assert translate('ai_ui.history', code) in content
    answer = '```python\nprint("<script>")\n```'
    rendered = ollama_answer_to_html(answer, code)
    assert translate('ai_ui.copy', code) in rendered
    assert 'shelldeck-copy-code:0' in rendered and '&lt;script&gt;' in rendered
    assert '<script>' not in rendered
    assert extract_code_blocks(answer) == [{'language': 'Python', 'code': 'print("<script>")'}]


@pytest.mark.parametrize('code', LANGUAGES)
def test_model_selection_stable_names_and_cancel(code):
    models = ['gemma4:12b', 'qwen3-coder:latest']
    host = SimpleNamespace(ui_language=code, selected_ollama_model=models[1],
                           ensure_ai_features_enabled=Mock(return_value=True),
                           ollama_models=Mock(return_value=models))
    choice = Mock(return_value=(models[0], False))
    manual = Mock(return_value=('custom:model', True))
    method = _method('choose_ollama_model', dict(translate=translate,
                     localized_choice_input=choice, localized_text_input=manual))
    assert method(host) == ''
    choice.assert_called_once_with(host, translate('ai.model', code),
        translate('ai_ui.model', code), [(x, x) for x in models], models[1], code)
    choice.return_value = (models[0], True)
    assert method(host) == models[0]
    assert host.selected_ollama_model == models[1]
    host.ollama_models.return_value = []
    assert method(host) == 'custom:model'
    manual.assert_called_once_with(host, translate('ai_ui.model', code),
        translate('ai_ui.no_model', code), code, text=models[1])
    manual.return_value = ('changed', False)
    assert method(host) == ''
    host.ensure_ai_features_enabled.return_value = False
    assert method(host) == ''
    assert manual.call_count == 2


def test_system_prompt_cancel_then_apply_preserves_input():
    class Tab:
        client_mode_kind = 'ollama_api'
        ollama_system_prompt = 'Original\nPrompt'
        ollama_context = [9, 8]
        output_area = Mock()
    tab = Tab()
    host = SimpleNamespace(ui_language='fa', current_terminal=lambda: tab,
                           ensure_ai_features_enabled=lambda: True, show_status=Mock())
    dialog = Mock(return_value=('changed', False))
    method = _method('set_current_ollama_system_prompt', dict(translate=translate,
                     TerminalTab=Tab, localized_multiline_input=dialog,
                     normalize_system_prompt=normalize_system_prompt))
    method(host)
    assert tab.ollama_system_prompt == 'Original\nPrompt' and tab.ollama_context == [9, 8]
    tab.output_area.append.assert_not_called()
    dialog.return_value = ('new\n日本語', True)
    method(host)
    assert tab.ollama_system_prompt == 'new\n日本語' and tab.ollama_context == []
    host.show_status.assert_called_with(translate('ai_ui.system_set', 'fa'))


def test_client_button_refresh_preserves_input_and_running_worker():
    worker = Mock()
    worker.isRunning.return_value = True
    host = SimpleNamespace(window=SimpleNamespace(ui_language='es'),
                           client_mode_active=True, client_mode_kind='ollama_api',
                           client_mode_name='Ollama: qwen3:latest', ollama_worker=worker,
                           execute_button=Mock(), input_line=Mock())
    host.client_send_button_text = lambda: _tab_method('client_send_button_text')(host)
    old = translate('client_ui.input', 'de').format(name=host.client_mode_name)
    host.input_line.placeholderText.return_value = old
    refresh = _tab_method('refresh_client_language')
    refresh(host)
    host.execute_button.setText.assert_called_with(translate('ai_ui.responding', 'es'))
    host.input_line.setPlaceholderText.assert_called_with(translate('client_ui.input', 'es').format(name=host.client_mode_name))
    host.input_line.clear.assert_not_called()
    host.input_line.setPlainText.assert_not_called()
    worker.start.assert_not_called()
    worker.requestInterruption.assert_not_called()
    host.execute_button.setEnabled.assert_not_called()
    worker.isRunning.return_value = False
    host.input_line.placeholderText.return_value = 'custom attachment hint'
    host.input_line.setPlaceholderText.reset_mock()
    refresh(host)
    host.execute_button.setText.assert_called_with(translate('client_ui.send_ollama', 'es'))
    host.input_line.setPlaceholderText.assert_not_called()
    host.client_mode_active = False
    host.execute_button.setText.reset_mock()
    refresh(host)
    host.execute_button.setText.assert_not_called()


def test_direct_client_error_retains_external_details_and_hints():
    method = _tab_method('direct_client_start_error_message')
    host = SimpleNamespace(window=SimpleNamespace(ui_language='ja'))
    for name, program, key in [('Python', 'python', 'python_hint'), ('SQLite', 'sqlite3', 'sqlite_hint'),
                                ('Node.js', 'node', 'node_hint')]:
        msg = method(host, name, program, 'raw <error>')
        assert translate('client_ui.' + key, 'ja') in msg
        assert translate('client_ui.start_error', 'ja').format(name=name, error='raw <error>') in msg


def test_real_program_help_dialog_and_multiline_input(monkeypatch):
    pytest.importorskip('PySide6')
    from PySide6.QtWidgets import QWidget, QInputDialog, QDialog
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    from shelldeck_program_help_dialog import ProgramHelpDialog
    from shelldeck_program_assist import GUIDES
    from shelldeck_program_help import help_sections_for
    from shelldeck_i18n_dialogs import localized_multiline_input
    app = get_test_application()
    parent = QWidget()
    parent.window = SimpleNamespace(ui_language='zh')
    try:
        guide = GUIDES['vim']
        from shelldeck_program_help_translations import PROGRAM_TRANSLATIONS
        monkeypatch.delitem(PROGRAM_TRANSLATIONS, 'vim', raising=False)
        dialog = ProgramHelpDialog(guide, parent)
        assert translate('program_ui.title', 'zh') in dialog.windowTitle()
        assert dialog._sections == help_sections_for(guide)
        dialog.search_edit.setText(':%s')
        assert dialog.topic_list.count() == 1
        dialog.search_edit.setText('no-such-item-ZZZZZ')
        assert translate('program_ui.no_results', 'zh') in dialog.details.toPlainText()
        def fake_exec(self):
            assert self.testOption(QInputDialog.InputDialogOption.UsePlainTextEditForTextInput)
            assert self.textValue() == 'A\nB'
            assert self.cancelButtonText() == translate('qc.cancel', 'zh')
            self.setTextValue('C\nD')
            return QDialog.DialogCode.Rejected
        monkeypatch.setattr(QInputDialog, 'exec', fake_exec)
        assert localized_multiline_input(parent, 'Title', 'Prompt', 'A\nB', 'zh') == ('C\nD', False)
    finally:
        dispose_widget(parent)
        collect_test_objects()
