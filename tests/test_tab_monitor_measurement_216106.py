"""Regression checks for the optional, read-only measurement tool."""
import importlib.util
from pathlib import Path
import sys

import pytest

SPEC = importlib.util.spec_from_file_location('measure_tab_monitor_216106',
    Path(__file__).resolve().parents[1] / 'tools' / 'measure_tab_monitor_216106.py')
mod = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = mod
SPEC.loader.exec_module(mod)


def stat_text(pid=42, state='S', start=1000, user=20, system=5, rss=512):
    fields = ['0'] * 22
    fields[0] = state
    fields[11], fields[12] = str(user), str(system)
    fields[19], fields[21] = str(start), str(rss)
    return f'{pid} (name with ) parens) ' + ' '.join(fields)


def test_parse_linux_stat_with_parentheses():
    assert mod.parse_stat(stat_text(), 42, 3.0) == mod.Sample(3.0, 1000, 25, 512)


@pytest.mark.parametrize('text', [stat_text(pid=43), stat_text(state='Z'),
    stat_text(rss=-1), '42 (name) S 0', stat_text(user=-1)])
def test_reject_invalid_stat(text):
    with pytest.raises(ValueError):
        mod.parse_stat(text, 42, 3.0)


def test_cpu_one_core_and_sampled_memory():
    data = [mod.Sample(1, 1000, 20, 256), mod.Sample(2, 1000, 40, 768),
            mod.Sample(3, 1000, 120, 512)]
    result = mod.summarize(data, 100, 4096)
    assert result == {'samples': 3, 'elapsed_seconds': 2, 'cpu_seconds': 1,
        'cpu_percent_one_core': 50, 'rss_start_mib': 1, 'rss_end_mib': 2,
        'rss_mean_mib': 2, 'rss_peak_sampled_mib': 3}


@pytest.mark.parametrize('last', [mod.Sample(2, 1001, 30, 1),
    mod.Sample(1, 1000, 30, 1), mod.Sample(2, 1000, 19, 1)])
def test_reject_reused_pid_and_bad_counters(last):
    with pytest.raises(ValueError):
        mod.summarize([mod.Sample(1, 1000, 20, 1), last], 100, 4096)


def test_cli_json_only_contains_metrics(monkeypatch, capsys):
    monkeypatch.setattr(mod.sys, 'platform', 'linux')
    monkeypatch.setattr(mod, 'read_sample', lambda pid: mod.Sample(1, 1000, 20, 1))
    monkeypatch.setattr(mod.time, 'sleep', lambda seconds: None)
    monkeypatch.setattr(mod, 'measure', lambda *args: {'samples': 3})
    assert mod.main(['42', 'activity', '--delay', '0']) == 0
    import json
    assert json.loads(capsys.readouterr().out) == {'phase': 'activity',
        'scope': 'gui_process_only', 'samples': 3}


def test_cli_rejects_replaced_process(monkeypatch, capsys):
    monkeypatch.setattr(mod.sys, 'platform', 'linux')
    observations = iter([mod.Sample(1, 1000, 20, 1), mod.Sample(2, 1001, 0, 1)])
    monkeypatch.setattr(mod, 'read_sample', lambda pid: next(observations))
    monkeypatch.setattr(mod.time, 'sleep', lambda seconds: None)
    assert mod.main(['42', 'baseline', '--delay', '0']) == 1
    captured = capsys.readouterr()
    assert not captured.out and 'replaced' in captured.err
