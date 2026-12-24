"""Recent command display is localized without changing the saved task."""
from copy import deepcopy
from functools import lru_cache
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from shelldeck_i18n import LANGUAGES, translate
from shelldeck_i18n_task_details import TASK_DETAIL_KEYS, TASK_DETAIL_ROWS
from test_shelldeck_i18n_ai_21642 import _tab_method as _compile_tab_method

_tab_method = lru_cache(maxsize=None)(_compile_tab_method)


def make_host(code):
    host = SimpleNamespace(window=SimpleNamespace(ui_language=code),
                           command_task_time_label=lambda value: str(value),
                           command_task_duration_label=lambda task: '2.5s',
                           command_task_datetime_label=lambda value: str(value),
                           compact_display_path=lambda value: value,
                           command_task_status_icon=lambda value: 'icon')
    for name in ('_command_task_detail_lines', 'command_task_details_text',
                 'command_task_tooltip_text', 'command_task_command_label',
                 'command_task_table_values', 'all_command_tasks_text'):
        method = _tab_method(name)
        setattr(host, name, lambda *args, method=method: method(host, *args))
    return host


@pytest.mark.parametrize('code', LANGUAGES)
def test_task_details_preserve_data_and_localize_labels(code):
    host = make_host(code)
    task = dict(status='Fehler', original_command='echo "日本語 {raw}"',
                sent_command='cd /tmp; echo "日本語 {raw}"', started_at=101,
                ended_at=104, duration=2.5, working_directory='/tmp/فارسی',
                shell_type='bash', terminal_engine='qprocess',
                pre_commands='cd /tmp', exit_code=0, stdout='out {raw}\n下一行',
                stderr='err فارسی')
    original = deepcopy(task)
    host.command_tasks = [task]
    details = host.command_task_details_text(task)
    tip = host.command_task_tooltip_text(task)
    assert f"{translate('hist.status', code)}: {translate('hist.error', code)}" in details
    assert f"{translate('task_detail.original', code)}: {task['original_command']}" in details
    assert f"{translate('task_detail.sent', code)}: {task['sent_command']}" in tip
    for text in (details, tip):
        for field in ('working_directory', 'shell_type', 'terminal_engine', 'pre_commands', 'stderr'):
            assert task[field] in text
        assert f"{translate('hist.exit', code)}: 0" in text
        assert translate('task_detail.stderr', code) + ':\n' + task['stderr'] in text
    assert translate('task_detail.stdout', code) + ':\n' + task['stdout'] in details
    assert task['stdout'] not in tip  # existing error-priority tooltip contract
    assert host.all_command_tasks_text() == details
    assert host.command_task_table_values(task) == ['icon', task['original_command'], '101', '2.5s',
        task['working_directory'] + ' | ' + translate('task_detail.with_pre', code)]
    assert task == original
    assert host.command_task_details_text(None) == ''
    for key, value in zip(TASK_DETAIL_KEYS, TASK_DETAIL_ROWS[code][:-1], strict=True):
        assert translate(key, code) == value
    assert TASK_DETAIL_ROWS[code][-1] in translate('help.language_body', code)


@pytest.mark.parametrize('code', LANGUAGES)
def test_status_mapping_and_optional_details(code):
    host = make_host(code)
    for status, key in [('läuft','running'), ('erfolgreich','success'), ('Fehler','error'),
                        ('abgebrochen','cancelled'), ('unbekannt','unknown')]:
        assert f"{translate('hist.status', code)}: {translate('hist.' + key, code)}" in host.command_task_details_text({'status':status})
    task = {'status':'custom-status {raw}', 'stdout':'raw output', 'pre_commands':'', 'working_directory':''}
    assert 'custom-status {raw}' in host.command_task_details_text(task)
    assert translate('task_detail.stdout', code) + ':\nraw output' in host.command_task_tooltip_text(task)
    assert translate('task_detail.stderr', code) not in host.command_task_tooltip_text(task)
    assert host.command_task_table_values(task)[-1] == ''
    assert host.command_task_table_values(dict(task, pre_commands='cd /tmp'))[-1] == translate('task_detail.with_pre', code)


def test_live_refresh_updates_existing_tasks_without_touching_input_or_process():
    host = make_host('de')
    task = {'status':'läuft', 'original_command':'echo original'}
    host.command_tasks = [task]
    host.active_command_task = task
    host.update_command_task_item = Mock(side_effect=lambda item: host.command_task_tooltip_text(item))
    host.command_task_header = Mock()
    host.command_task_list = Mock()
    host.input_line = Mock()
    host.input_line.placeholderText.return_value = ''
    host.execute_button = Mock()
    host.input_prompt_label = Mock()
    host.input_prompt_label.text.return_value = ''
    host.update_command_task_header_label = Mock()
    host.process = Mock()
    refresh = _tab_method('refresh_terminal_language')
    for code in ('ar', 'fa', 'en', 'de'):
        host.window.ui_language = code
        refresh(host)
        host.update_command_task_item.assert_called_with(task)
        assert host.active_command_task is task and host.command_tasks == [task]
        assert task == {'status':'läuft', 'original_command':'echo original'}
    assert host.update_command_task_item.call_count == 4
    host.command_task_list.setRowCount.assert_not_called()
    host.input_line.setPlainText.assert_not_called()
    host.input_line.clear.assert_not_called()
    assert not host.process.mock_calls
