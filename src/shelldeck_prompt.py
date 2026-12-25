"""Temporäre, lokale PTY-Bash-Prompts ohne Änderung von Benutzerdateien.

ShellDeck nutzt für Bash ohnehin --noprofile --norc. Nur für lokale
PTY-Bash-Sitzungen kann stattdessen eine isolierte --rcfile benutzt werden.
"""
from __future__ import annotations

import re
import shlex
import tempfile
from pathlib import Path

_HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")


def rgb_ansi(color: str) -> str:
    """Bash-PS1-Farbcode mit korrekten Readline-Nonprinting-Markern."""
    if not isinstance(color, str) or not _HEX.fullmatch(color):
        raise ValueError("Ungueltige RGB-Farbe")
    channels = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return r"\[\e[38;2;{};{};{}m\]".format(*channels)


# Reservierte RGB-Rollen der lokalen ShellDeck-Bash. Nur diese beiden
# Farbwerte werden im PTY-Renderer themenabhängig aufgelöst. Andere SGR-
# Farben werden weder überschrieben noch im VT-Modell verändert.
PROMPT_ROLE_RGB = "#010203"
ENVIRONMENT_ROLE_RGB = "#040506"


def bash_prompt_script(colors: dict, *, precommand_file: str | None = None,
                       include_prompt: bool = True) -> str:
    """Erstellt ein read-only zu ladendes Bash-Startskript.

    Die gestartete Bash hatte zuvor keine benutzerspezifische rc-Datei.
    Die nachträgliche Aktivierung einer venv wird über VIRTUAL_ENV erkannt.
    """
    prompt = rgb_ansi(PROMPT_ROLE_RGB)
    environment = rgb_ansi(ENVIRONMENT_ROLE_RGB)
    reset = r"\[\e[0m\]"
    # Readline (nicht Qt) kennt den Unterschied zwischen dem fertigen
    # Shell-Befehl und Eingaben an laufende TTY-Programme. Der Handler wird
    # ausschliesslich beim Accept-Line der interaktiven Bash aufgerufen.
    # Er fuehrt den Vorbefehl in derselben Bash aus (cd/export bleiben erhalten),
    # ohne die eigentliche READLINE_LINE oder die Bash-Historie umzuschreiben.
    before_enter = ""
    if precommand_file is not None:
        if not precommand_file or "\x00" in precommand_file or "\n" in precommand_file:
            raise ValueError("Ungueltiger Pfad fuer PTY-Vorbefehle")
        before_enter = (
            "__shelldeck_grid_precommand_file=" + shlex.quote(precommand_file) + "\n"
            "__shelldeck_grid_before_enter() {\n"
            "  [[ -n ${READLINE_LINE//[[:space:]]/} ]] || return 0\n"
            "  [[ -s $__shelldeck_grid_precommand_file ]] || return 0\n"
            "  local __shelldeck_before_text\n"
            "  __shelldeck_before_text=$(< \"$__shelldeck_grid_precommand_file\")\n"
            "  [[ -n $__shelldeck_before_text ]] || return 0\n"
            "  if declare -F __sd_activity_running >/dev/null; then __sd_activity_running; fi\n"
            "  eval \"$__shelldeck_before_text\"\n"
            "}\n"
            # The macro first invokes the command in the *current* Bash, then
            # accepts the unchanged readline buffer. We deliberately do not
            # overwrite READLINE_LINE or parse keystrokes in the Qt grid.
            "bind -x '\"\\C-x\\C-]\": __shelldeck_grid_before_enter'\n"
            "bind '\"\\C-x\\C-^\": accept-line'\n"
            "bind '\"\\C-m\": \"\\C-x\\C-]\\C-x\\C-^\"'\n"
            "bind '\"\\C-j\": \"\\C-x\\C-]\\C-x\\C-^\"'\n"
        )
    # Quick buttons insert their text into Bash's actual Readline buffer.
    # The GUI sends accept-line only after Bash acknowledges the insertion;
    # this preserves normal history and never submits an existing user entry.
    quick_dispatch = ""
    if precommand_file is not None:
        quick_file = str(Path(precommand_file).with_name("grid_quick_command"))
        quick_ack = str(Path(precommand_file).with_name("grid_quick_ack"))
        quick_dispatch = (
            "__shelldeck_grid_quick_file=" + shlex.quote(quick_file) + "\n"
            "__shelldeck_grid_quick_ack=" + shlex.quote(quick_ack) + "\n"
            "__shelldeck_grid_insert_quick() {\n"
            "  [[ -s $__shelldeck_grid_quick_file ]] || return 0\n"
            "  local __shelldeck_token __shelldeck_want_prefix __shelldeck_command\n"
            "  { IFS= read -r __shelldeck_token; IFS= read -r __shelldeck_want_prefix; "
            "if [[ $__shelldeck_want_prefix == editor-* ]]; then "
            "IFS= read -r -d '' __shelldeck_command || :; fi; } < \"$__shelldeck_grid_quick_file\"\n"
            "  if [[ $__shelldeck_want_prefix != editor-* ]]; then "
            "__shelldeck_command=$(tail -n +3 \"$__shelldeck_grid_quick_file\"); fi\n"
            "  : > \"$__shelldeck_grid_quick_file\"\n"
            "  [[ $__shelldeck_token =~ ^[a-f0-9]{24}$ ]] || return 0\n"
            "  if [[ $__shelldeck_want_prefix == editor-verify ]]; then\n"
            "    if [[ $READLINE_LINE == \"$__shelldeck_command\" && $READLINE_POINT == ${#READLINE_LINE} ]]; then\n"
            "      printf 'verified:%s\\n' \"$__shelldeck_token\" > \"$__shelldeck_grid_quick_ack\"\n"
            "    else printf 'busy:%s\\n' \"$__shelldeck_token\" > \"$__shelldeck_grid_quick_ack\"; fi\n"
            "    return 0\n"
            "  fi\n"
            "  case $__shelldeck_want_prefix in 0|1|editor-insert) ;; *) return 0 ;; esac\n"
            "  if [[ -n $READLINE_LINE ]]; then\n"
            "    printf 'busy:%s\\n' \"$__shelldeck_token\" > \"$__shelldeck_grid_quick_ack\"\n"
            "    return 0\n"
            "  fi\n"
            "  [[ -n $__shelldeck_command ]] || return 0\n"
            "  READLINE_LINE=$__shelldeck_command\n"
            "  READLINE_POINT=${#READLINE_LINE}\n"
            "  if [[ $__shelldeck_want_prefix == 1 ]]; then\n"
            "    __shelldeck_grid_before_enter\n"
            "  fi\n"
            "  printf 'ready:%s\\n' \"$__shelldeck_token\" > \"$__shelldeck_grid_quick_ack\"\n"
            "}\n"
            "bind -x '\"\\C-x\\C-g\": __shelldeck_grid_insert_quick'\n"
            "printf ready > \"${__shelldeck_grid_quick_file}_editor_ready\"\n"
            # accept-line skips Enter's precommand macro: it already ran if selected.
            "bind '\"\\C-x\\C-^\": accept-line'\n"
        )
    click_dispatch = ""
    if precommand_file is not None and include_prompt:
        click_file = str(Path(precommand_file).with_name("grid_bash_click"))
        click_dispatch = (
            "__shelldeck_grid_click_file=" + shlex.quote(click_file) + "\n"
            "__shelldeck_grid_move_point() {\n"
            "  local __sd_origin __sd_target __sd_length __sd_line __sd_valid=0\n"
            "  local __sd_ack=${__shelldeck_grid_click_file}_ack\n"
            "  [[ -s $__shelldeck_grid_click_file ]] || return 0\n"
            "  { IFS= read -r __sd_origin && IFS= read -r __sd_target && IFS= read -r __sd_length && IFS= read -r -d '' __sd_line && __sd_valid=1; } < \"$__shelldeck_grid_click_file\"\n"
            "  : > \"$__shelldeck_grid_click_file\"\n"
            "  if [[ $__sd_valid == 1 && ${READLINE_LINE+x} && ${READLINE_POINT+x} ]] &&\n"
            "     [[ $__sd_origin =~ ^[0-9]{1,6}$ && $__sd_target =~ ^[0-9]{1,6}$ && $__sd_length =~ ^[0-9]{1,6}$ ]] &&\n"
            "     [[ $READLINE_LINE == \"$__sd_line\" && $READLINE_POINT == \"$__sd_origin\" ]] &&\n"
            "     (( 10#$__sd_length == ${#READLINE_LINE} && 10#$__sd_target <= ${#READLINE_LINE} )); then\n"
            "    READLINE_POINT=$__sd_target\n"
            "    printf moved > \"$__sd_ack\"\n"
            "  else\n"
            "    printf rejected > \"$__sd_ack\"\n"
            "  fi\n"
            "}\n"
            "if (( BASH_VERSINFO[0] > 4 || (BASH_VERSINFO[0] == 4 && BASH_VERSINFO[1] >= 4) )); then\n"
            "  bind 'set enable-bracketed-paste on'\n"
            "  bind -x '\"\\C-x\\C-k\": __shelldeck_grid_move_point' && printf ready > \"${__shelldeck_grid_click_file}_ready\"\n"
            "fi\n"
        )
    prompt_setup = (
        "# ShellDeck: ausschliesslich lokale PTY-Bash; kein Eingriff in ~/.bashrc\n"
        "__shelldeck_update_prompt() {\n"
        "  local __shelldeck_env_prefix=''\n"
        "  if [[ -n ${VIRTUAL_ENV:-} && ${VIRTUAL_ENV_PROMPT:-} != ' ' ]]; then\n"
        "    local __shelldeck_name=${VIRTUAL_ENV_PROMPT:-${VIRTUAL_ENV##*/}}\n"
        f"    __shelldeck_env_prefix='{environment}('\"$__shelldeck_name\"') {reset}'\n"
        "  fi\n"
        '  PS1="${__shelldeck_env_prefix}"' + "'" + prompt + r'\s-\v\$ ' + reset + "'\n"
        "}\n"
        "PROMPT_COMMAND=__shelldeck_update_prompt\n"
        "__shelldeck_update_prompt\n"
    )
    activity = ""
    if precommand_file is not None and include_prompt:
        from shelldeck_tab_activity import bash_activity_script
        activity = bash_activity_script(str(Path(precommand_file).with_name("tab_activity")))
    return (
        (prompt_setup if include_prompt else "# ShellDeck: PTY-Bash ohne eigene Promptfarben\n")
        + "cls() { command clear \"$@\"; }\n"
        + before_enter
        + quick_dispatch
        + click_dispatch
        + activity
    )


def create_bash_prompt_rc(colors: dict, *, include_prompt: bool = True):
    """Rückgabe (TemporaryDirectory, Pfad); Besitzer hält Verzeichnis am Leben."""
    directory = tempfile.TemporaryDirectory(prefix="shelldeck-prompt-")
    path = Path(directory.name) / "bashrc"
    prefix_file = Path(directory.name) / "grid_precommand"
    quick_file = Path(directory.name) / "grid_quick_command"
    ack_file = Path(directory.name) / "grid_quick_ack"
    try:
        prefix_file.write_text("", encoding="utf-8")
        prefix_file.chmod(0o600)
        quick_file.write_text("", encoding="utf-8")
        quick_file.chmod(0o600)
        ack_file.write_text("", encoding="ascii")
        ack_file.chmod(0o600)
        click_file = Path(directory.name) / "grid_bash_click"
        click_file.write_text("", encoding="ascii")
        click_file.chmod(0o600)
        for suffix in ("_ack", "_ready"):
            marker = click_file.with_name(click_file.name + suffix)
            marker.write_text("", encoding="ascii")
            marker.chmod(0o600)
        path.write_text(bash_prompt_script(colors, precommand_file=str(prefix_file),
                                           include_prompt=include_prompt), encoding="utf-8")
        path.chmod(0o600)
    except BaseException:
        directory.cleanup()
        raise
    return directory, str(path)
