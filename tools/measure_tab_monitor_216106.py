#!/usr/bin/env python3
"""Read-only Linux process CPU/RSS measurement, without terminal contents."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import math
import os
from pathlib import Path
import sys
import time


@dataclass(frozen=True)
class Sample:
    timestamp: float
    start_ticks: int
    cpu_ticks: int
    rss_pages: int


def parse_stat(text: str, pid: int, timestamp: float) -> Sample:
    # /proc/PID/stat field 2 (comm) can contain spaces and parentheses.
    prefix, end, tail = text.rpartition(')')
    if not end or not prefix.startswith(f'{pid} ('):
        raise ValueError('Unexpected process identity in stat')
    fields = tail.split()  # starts at field 3 (state)
    if len(fields) < 22 or fields[0] in ('Z', 'X', 'x'):
        raise ValueError('Process is unavailable or has ended')
    user, system = int(fields[11]), int(fields[12])
    start, rss = int(fields[19]), int(fields[21])
    if min(user, system, start, rss) < 0:
        raise ValueError('Invalid process counters')
    return Sample(timestamp, start, user + system, rss)


def read_sample(pid: int) -> Sample:
    path = Path('/proc') / str(pid) / 'stat'
    # The process name is not needed; never emit it in a report.
    text = path.read_text(encoding='utf-8', errors='replace')
    return parse_stat(text, pid, time.monotonic())


def summarize(samples: list[Sample], ticks_per_second: int, page_size: int) -> dict:
    if len(samples) < 2 or ticks_per_second <= 0 or page_size <= 0:
        raise ValueError('Insufficient samples or invalid system units')
    first, last = samples[0], samples[-1]
    for previous, current in zip(samples, samples[1:]):
        if current.start_ticks != first.start_ticks:
            raise ValueError('Process was replaced during measurement')
        if current.timestamp <= previous.timestamp or current.cpu_ticks < previous.cpu_ticks:
            raise ValueError('Process counters are not monotonic')
    elapsed = last.timestamp - first.timestamp
    cpu_seconds = (last.cpu_ticks - first.cpu_ticks) / ticks_per_second
    rss_mib = [sample.rss_pages * page_size / (1024 ** 2) for sample in samples]
    # 100% is one logical CPU. RSS is sampled, not total system memory or PSS.
    return {'samples': len(samples), 'elapsed_seconds': round(elapsed, 3),
            'cpu_seconds': round(cpu_seconds, 4),
            'cpu_percent_one_core': round(100 * cpu_seconds / elapsed, 3),
            'rss_start_mib': round(rss_mib[0], 3),
            'rss_end_mib': round(rss_mib[-1], 3),
            'rss_mean_mib': round(sum(rss_mib) / len(rss_mib), 3),
            'rss_peak_sampled_mib': round(max(rss_mib), 3)}


def measure(pid: int, seconds: float, interval: float) -> dict:
    if pid <= 0 or not (math.isfinite(seconds) and math.isfinite(interval)):
        raise ValueError('Invalid PID or timing')
    if not (1 <= seconds <= 300 and 0.1 <= interval <= min(5, seconds)):
        raise ValueError('Seconds must be 1–300; interval 0.1–5 and at most seconds')
    if not sys.platform.startswith('linux'):
        raise ValueError('This diagnostic requires Linux /proc')
    ticks = os.sysconf('SC_CLK_TCK')
    page_size = os.sysconf('SC_PAGE_SIZE')
    samples = [read_sample(pid)]
    deadline = samples[0].timestamp + seconds
    while samples[-1].timestamp < deadline:
        time.sleep(max(0.0, min(interval, deadline - time.monotonic())))
        current = read_sample(pid)
        if current.start_ticks != samples[0].start_ticks:
            raise ValueError('Process was replaced during measurement')
        samples.append(current)
    return summarize(samples, ticks, page_size)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pid', type=int, help='PID of the ShellDeck GUI process')
    parser.add_argument('phase', choices=('baseline', 'activity', 'preview', 'baseline_repeat'))
    parser.add_argument('--seconds', type=float, default=20)
    parser.add_argument('--interval', type=float, default=0.25)
    parser.add_argument('--delay', type=float, default=5, help='Time to switch focus before sampling')
    args = parser.parse_args(argv)
    try:
        if not math.isfinite(args.delay) or not 0 <= args.delay <= 60:
            raise ValueError('Delay must be 0–60 seconds')
        # Verify that the PID does not change during the preparation delay.
        if not sys.platform.startswith('linux') or args.pid <= 0:
            raise ValueError('Positive Linux GUI PID required')
        start = read_sample(args.pid)
        time.sleep(args.delay)
        before = read_sample(args.pid)
        if before.start_ticks != start.start_ticks:
            raise ValueError('Process was replaced before measurement')
        result = measure(args.pid, args.seconds, args.interval)
        if read_sample(args.pid).start_ticks != start.start_ticks:
            raise ValueError('Process was replaced during measurement')
    except (OSError, ValueError) as exc:
        print(f'Measurement failed: {exc}', file=sys.stderr)
        return 1
    print(json.dumps({'phase': args.phase, 'scope': 'gui_process_only', **result}, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
