"""Read-only tab observations. No commands, output heuristics or history storage."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
import os
import stat


@dataclass(frozen=True)
class Activity:
    kind: str = 'unknown'
    sequence: int = 0
    code: int | None = None


UNKNOWN = Activity()


def parse_activity(raw: bytes) -> Activity:
    if raw == b'idle\n':
        return Activity('idle')
    match = re.fullmatch(rb'(running|done):([0-9]{1,12})(?::([0-9]{1,3}))?\n', raw)
    if not match:
        return UNKNOWN
    kind, sequence, code = match.groups()
    sequence = int(sequence)
    if not sequence:
        return UNKNOWN
    if kind == b'running' and code is None:
        return Activity('running', sequence)
    if kind == b'done' and code is not None and int(code) <= 255:
        code = int(code)
        return Activity('success' if code == 0 else 'failure', sequence, code)
    return UNKNOWN


def read_activity(directory) -> Activity:
    if directory is None:
        return UNKNOWN
    try:
        fd = os.open(Path(directory) / 'tab_activity', os.O_RDONLY | getattr(os, 'O_NONBLOCK', 0) | getattr(os, 'O_NOFOLLOW', 0))
        try:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                return UNKNOWN
            return parse_activity(os.read(fd, 65))
        finally:
            os.close(fd)
    except (OSError, TypeError, ValueError):
        return UNKNOWN


def preferences(value=None):
    value = value if isinstance(value, dict) else {}
    return {key: value.get(key) is True for key in ('activity', 'preview', 'preview_colors')}


def tab_activity_enabled(tab):
    """Only an explicitly enabled tab participates, including restored tabs."""
    return getattr(tab, '_tab_activity_enabled', False) is True


@dataclass
class TabObservation:
    generation: object = None
    seen_output: int = 0
    seen_completion: int = 0
    initialized: bool = False

    def observe(self, generation, activity, output, viewed):
        """Acknowledge only when actually viewed; never inherit a prior shell's result."""
        if not self.initialized or generation != self.generation:
            self.initialized = True
            self.generation = generation
            self.seen_output = output
            self.seen_completion = 0
        if viewed:
            self.seen_output = output
            if activity.kind in ('success', 'failure'):
                self.seen_completion = activity.sequence
        unread = output != self.seen_output
        if activity.kind in ('success', 'failure') and activity.sequence == self.seen_completion:
            activity = Activity('idle')
        return activity, unread


def bounded_preview(lines, max_rows=24, max_cols=100):
    """Bound the displayed viewport; do not retain full scrollback."""
    lines = list(lines)
    # Keep the latest nonempty part of a viewport, including its cursor line.
    while lines and not lines[-1].strip():
        lines.pop()
    return '\n'.join(line[:max_cols].rstrip() for line in lines[-max_rows:])


def bash_activity_script(path: str) -> str:
    """Private Bash 4.4+ PS0/PROMPT_COMMAND handshake, no command text.

    PS0 expands only when Bash has accepted a complete command. A prompt
    following that command records its real exit status. Empty prompts do
    not create completion events. Writes are tiny, and a partial read is
    explicitly unknown. The private directory is owned by the PTY session.
    """
    import shlex
    return '__sd_activity_file=' + shlex.quote(path) + '\n' + r'''
if (( BASH_VERSINFO[0] > 4 || (BASH_VERSINFO[0] == 4 && BASH_VERSINFO[1] >= 4) )); then
    __sd_activity_seq=0
    __sd_activity_running() {
        printf 'running:%s\n' "$((__sd_activity_seq + 1))" 2>/dev/null > "$__sd_activity_file" || :
    }
    __sd_activity_prompt() {
        local __sd_rc=$? __sd_previous=''
        if IFS= read -r __sd_previous < "$__sd_activity_file" 2>/dev/null; then
            if [[ $__sd_previous == "running:$((__sd_activity_seq + 1))" ]]; then
                __sd_activity_seq=$((__sd_activity_seq + 1))
                printf 'done:%s:%s\n' "$__sd_activity_seq" "$__sd_rc" 2>/dev/null > "$__sd_activity_file" || :
            fi
        fi
        __shelldeck_update_prompt
        return "$__sd_rc"
    }
    printf 'idle\n' 2>/dev/null > "$__sd_activity_file" || :
    PS0='$(__sd_activity_running)'
    PROMPT_COMMAND=__sd_activity_prompt
fi
'''
