"""Terminal display localization and non-destructive file attachment tests."""
from pathlib import Path
from string import Formatter
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_i18n import CATALOGS, LANGUAGES, translate
from shelldeck_i18n_terminal_ui import TERMINAL_UI_KEYS, TERMINAL_UI_ROWS
from shelldeck_file_context import read_text_file_context, append_file_context_to_prompt
from test_shelldeck_i18n_21628 import _method
from test_shelldeck_i18n_ai_21642 import _tab_method


def fields(text):
    return sorted(field for _, field, _, _ in Formatter().parse(text) if field is not None)


@pytest.mark.parametrize('code', LANGUAGES)
def test_catalog_and_attachment_data(code, tmp_path):
    assert len(TERMINAL_UI_KEYS) == len(set(TERMINAL_UI_KEYS)) == len(TERMINAL_UI_ROWS[code])
    for key, de, value in zip(TERMINAL_UI_KEYS, TERMINAL_UI_ROWS['de'], TERMINAL_UI_ROWS[code], strict=True):
        assert fields(value) == fields(de)
        if key == 'help.terminal_ui_update':
            assert value in CATALOGS[code]['help.language_body']
        else:
            assert translate(key, code) == value
    path = tmp_path / '测试 ä.py'
    path.write_text('print("{} فارسی")\n', encoding='utf-8')
    original = read_text_file_context(path)
    assert read_text_file_context(path, ui_language=code) == original
    assert append_file_context_to_prompt('question', original).endswith('---\n')
    with pytest.raises(ValueError) as error:
        read_text_file_context(path, max_bytes=1, ui_language=code)
    assert str(error.value) == translate('terminal_ui.file_large', code).format(size=path.stat().st_size, limit=1)
    binary = tmp_path / 'binary.dat'
    binary.write_bytes(b'\x00\x01')
    with pytest.raises(ValueError) as error:
        read_text_file_context(binary, ui_language=code)
    assert str(error.value) == translate('terminal_ui.file_binary', code)


@pytest.mark.parametrize('code', LANGUAGES)
def test_live_refresh_keeps_password_and_input_state(code):
    host = SimpleNamespace(window=SimpleNamespace(ui_language=code),
                           command_task_header=Mock(), command_task_list=Mock(),
                           input_line=Mock(), execute_button=Mock(), input_prompt_label=Mock(),
                           update_command_task_header_label=Mock(), password_prompt_active=True,
                           interaction_prompt_active=False, client_mode_active=False,
                           process=Mock(), _password_input_buffer='test only')
    host.input_line.placeholderText.return_value = ''
    refresh = _tab_method('refresh_terminal_language')
    refresh(host)
    host.input_line.setPlaceholderText.assert_called_with(translate('terminal_ui.pass_placeholder', code))
    host.execute_button.setText.assert_called_with(translate('terminal_ui.pass_send', code))
    host.input_prompt_label.setText.assert_called_with(translate('terminal_ui.pass_expected', code))
    assert host._password_input_buffer == 'test only'
    host.password_prompt_active = False
    host.interaction_prompt_active = True
    host._interaction_prompt_text = 'External question: {raw} 日本語'
    refresh(host)
    host.input_prompt_label.setText.assert_called_with(translate('terminal_ui.answer_expected', code).format(question=host._interaction_prompt_text))
    host.input_prompt_label.setToolTip.assert_called_with(host._interaction_prompt_text)
    host.execute_button.setText.assert_called_with(translate('terminal_ui.answer_send', code))
    host._interaction_prompt_text = ''
    refresh(host)
    host.execute_button.setText.assert_called_with(translate('terminal_ui.input_send', code))
    host.interaction_prompt_active = False
    host.client_mode_active = True
    host.execute_button.reset_mock()
    host.input_line.placeholderText.return_value = translate('terminal_ui.attach_question', 'de')
    refresh(host)
    host.input_line.setPlaceholderText.assert_called_with(translate('terminal_ui.attach_question', code))
    host.execute_button.setText.assert_not_called()
    host.input_line.clear.assert_not_called()
    host.input_line.setPlainText.assert_not_called()
    host.execute_button.setEnabled.assert_not_called()
    assert not host.process.mock_calls
    host.command_task_list.setHorizontalHeaderLabels.assert_called_with([
        translate('hist.' + k, code) for k in ('status', 'command', 'time', 'duration', 'folder')])


def test_cancelled_attachment_does_not_change_input(tmp_path):
    class Tab:
        input_line = Mock()
        refresh_current_working_directory = Mock(return_value=str(tmp_path))
    tab = Tab()
    host = SimpleNamespace(ui_language='es', current_terminal=lambda: tab, show_status=Mock())
    picker = Mock(return_value=('', ''))
    read = Mock()
    attach = _method('attach_file_to_current_prompt', dict(TerminalTab=Tab, translate=translate,
                     QFileDialog=SimpleNamespace(getOpenFileName=picker), Path=Path,
                     read_text_file_context=read))
    attach(host)
    read.assert_not_called()
    assert not tab.input_line.mock_calls
    assert translate('terminal_ui.text_files', 'es') in picker.call_args.args[3]
    assert '*.py' in picker.call_args.args[3]
    picker.return_value = (str(tmp_path / 'missing.txt'), '')
    read.side_effect = ValueError('raw detail')
    attach(host)
    read.assert_called_with(str(tmp_path / 'missing.txt'), ui_language='es')
    host.show_status.assert_called_with(translate('terminal_ui.attach_error', 'es').format(error='raw detail'))
    assert not tab.input_line.mock_calls


def test_real_qt_labels_preserve_input_and_table():
    qt = pytest.importorskip('PySide6.QtWidgets')
    from shelldeck_test_qt import get_test_application, dispose_widget, collect_test_objects
    get_test_application()
    root = qt.QWidget()
    try:
        host = SimpleNamespace(window=SimpleNamespace(ui_language='de'),
            command_task_header=qt.QPushButton(root), command_task_list=qt.QTableWidget(1, 5, root),
            input_line=qt.QPlainTextEdit(root), execute_button=qt.QPushButton(root),
            input_prompt_label=qt.QLineEdit(root), command_task_panel_visible=True,
            command_task_panel_expanded=True, client_mode_active=False)
        host.update_command_task_header_label = lambda: _tab_method('update_command_task_header_label')(host)
        host.input_line.setPlainText('echo "{} 日本語"')
        host.command_task_list.setItem(0, 1, qt.QTableWidgetItem('echo raw'))
        refresh = _tab_method('refresh_terminal_language')
        for code in LANGUAGES:
            host.window.ui_language = code
            refresh(host)
            assert host.input_line.toPlainText() == 'echo "{} 日本語"'
            assert host.command_task_list.item(0, 1).text() == 'echo raw'
            assert host.command_task_list.horizontalHeaderItem(1).text() == translate('hist.command', code)
            assert translate('terminal_ui.recent', code) in host.command_task_header.text()
    finally:
        dispose_widget(root)
        collect_test_objects()


@pytest.mark.parametrize('code', LANGUAGES)
def test_search_and_program_assist_labels(code):
    from shelldeck_i18n_terminal_extra import TERMINAL_EXTRA_KEYS, TERMINAL_EXTRA_ROWS
    from shelldeck_program_assist import GUIDES
    assert len(TERMINAL_EXTRA_KEYS) == len(set(TERMINAL_EXTRA_KEYS)) == len(TERMINAL_EXTRA_ROWS[code])
    for key, de, value in zip(TERMINAL_EXTRA_KEYS, TERMINAL_EXTRA_ROWS['de'], TERMINAL_EXTRA_ROWS[code], strict=True):
        assert fields(value) == fields(de)
        if key == 'help.terminal_extra_update':
            assert value in CATALOGS[code]['help.language_body']
        else:
            assert translate(key, code) == value
    host = SimpleNamespace(window=SimpleNamespace(ui_language=code), _assist_help=Mock(),
        _assist_more=Mock(), _assist_exit=Mock(), _assist_name=Mock(), process=Mock(),
        _assist_identity=('tmux', 44))
    refresh = _tab_method('refresh_assist_language', GUIDES=GUIDES)
    refresh(host)
    assert host._assist_identity == ('tmux', 44)
    host._assist_exit.setText.assert_called_with(translate('terminal_extra.detach', code))
    host._assist_name.setText.assert_called_with(translate('terminal_extra.running', code).format(name=GUIDES['tmux'].label))
    host._assist_identity = ('vim', 44)
    refresh(host)
    host._assist_exit.setText.assert_called_with(translate('terminal_extra.exit', code))
    assert not host.process.mock_calls
    assert GUIDES['tmux'].exit_bytes == b'\x02d'
    assert GUIDES['vim'].exit_bytes == b'\x1b:q\r'
    query = '日本語 {query}'
    grid = Mock()
    host = SimpleNamespace(window=SimpleNamespace(ui_language=code, statusBar=Mock()),
        output_search_text=query, terminal_grid=grid, real_terminal_active=True)
    method = _tab_method('find_output_text')
    grid.find_transcript_text.return_value = True
    method(host, backward=True, restart=True)
    grid.find_transcript_text.assert_called_with(query, backward=True, restart=True)
    host.window.statusBar.return_value.showMessage.assert_called_with(translate('terminal_extra.match', code).format(query=query))
    grid.find_transcript_text.return_value = False
    method(host)
    host.window.statusBar.return_value.showMessage.assert_called_with(translate('terminal_extra.no_match', code).format(query=query))
    assert host.output_search_text == query


def test_vim_discard_requires_confirmation_and_preserves_wire_bytes(monkeypatch):
    import sys
    confirm = Mock(return_value=False)
    monkeypatch.setitem(sys.modules, 'shelldeck_i18n_dialogs', SimpleNamespace(localized_question=confirm))
    menu = Mock()
    save, discard = object(), object()
    menu.addAction.side_effect = [save, discard] * 3
    menu.exec.return_value = discard
    host = SimpleNamespace(window=SimpleNamespace(ui_language='fa'),
        _checked_detected_program=lambda: SimpleNamespace(name='vim'),
        _assist_more=Mock(), _send_assist_input=Mock(), terminal_grid=Mock())
    method = _tab_method('_show_detected_program_actions', QMenu=Mock(return_value=menu))
    method(host)
    confirm.assert_called_once_with(host, translate('terminal_extra.discard_title', 'fa'),
        translate('terminal_extra.discard_question', 'fa'), 'fa', default_no=True, warning=True)
    host._send_assist_input.assert_not_called()
    confirm.return_value = True
    method(host)
    host._send_assist_input.assert_called_once_with(b'\x1b:q!\r')
    menu.exec.return_value = save
    method(host)
    host._send_assist_input.assert_called_with(b'\x1b:wq\r')
    assert menu.deleteLater.call_count == 3
