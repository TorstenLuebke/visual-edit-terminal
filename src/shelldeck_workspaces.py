from __future__ import annotations

from typing import Any, Dict, Iterable, List


def _clean_text(value: Any) -> str:
    return str(value or "").strip()


def _clean_terminal_engine(value: Any) -> str:
    text = _clean_text(value).lower() or "qprocess"
    return text if text in {"qprocess", "pty"} else "qprocess"


def normalize_workspace(value: Any) -> Dict[str, Any]:
    data = value if isinstance(value, dict) else {}
    name = _clean_text(data.get("name")) or "Workspace"
    tabs = data.get("tabs", [])
    normalized_tabs: List[Dict[str, str]] = []
    if isinstance(tabs, list):
        for item in tabs:
            if not isinstance(item, dict):
                continue
            terminal_view_mode = _clean_text(item.get("terminal_view_mode")).lower()
            if terminal_view_mode not in {"classic", "pure", "real"}:
                terminal_view_mode = "pure" if bool(item.get("pure_terminal_mode")) else ""
            normalized_tabs.append({
                "shell_type": _clean_text(item.get("shell_type")) or "cmd",
                "terminal_engine": _clean_terminal_engine(item.get("terminal_engine")),
                "tab_activity_enabled": item.get("tab_activity_enabled") is True,
                "terminal_view_mode": terminal_view_mode,
                "title": _clean_text(item.get("title")),
                "working_directory": _clean_text(item.get("working_directory")),
                "command_history": [str(value or "").strip() for value in item.get("command_history", []) if str(value or "").strip()] if isinstance(item.get("command_history"), list) else [],
                "restore_command": _clean_text(item.get("restore_command")),
                "venv_path": _clean_text(item.get("venv_path")),
                "view_pane": _clean_text(item.get("view_pane")) or "main",
                "detached_window": _clean_text(item.get("detached_window")),
                "detached_title": _clean_text(item.get("detached_title")),
                "client_mode_kind": _clean_text(item.get("client_mode_kind") or item.get("client_mode")),
                "ollama_model": _clean_text(item.get("ollama_model")),
                "ollama_system_prompt": _clean_text(item.get("ollama_system_prompt")),
                "source_profile_name": _clean_text(item.get("source_profile_name")),
            })
    return {
        "name": name,
        "tabs": normalized_tabs,
        "default_start_directory": _clean_text(data.get("default_start_directory")),
        "selected_ollama_model": _clean_text(data.get("selected_ollama_model")),
        "shell_type": _clean_text(data.get("shell_type")) or "cmd",
        "terminal_engine": _clean_terminal_engine(data.get("terminal_engine")),
        "layout_mode": _clean_text(data.get("layout_mode")) or "single",
    }


def normalize_workspaces(values: Any) -> List[Dict[str, Any]]:
    if not isinstance(values, list):
        return []
    result: List[Dict[str, Any]] = []
    seen = set()
    for value in values:
        workspace = normalize_workspace(value)
        key = workspace["name"].lower()
        if not key or key in seen:
            continue
        seen.add(key)
        result.append(workspace)
    return result


def workspace_from_tabs(
    tabs: Iterable[Dict[str, Any]],
    *,
    name: str,
    default_start_directory: str = "",
    selected_ollama_model: str = "",
    shell_type: str = "cmd",
    terminal_engine: str = "qprocess",
    layout_mode: str = "single",
) -> Dict[str, Any]:
    return normalize_workspace({
        "name": name,
        "tabs": list(tabs or []),
        "default_start_directory": default_start_directory,
        "selected_ollama_model": selected_ollama_model,
        "shell_type": shell_type,
        "terminal_engine": terminal_engine,
        "layout_mode": layout_mode,
    })


def workspace_display_label(workspace: Any, *, count_template=None) -> str:
    data = normalize_workspace(workspace)
    count = len(data.get("tabs", []))
    if count_template is not None:
        return f"{data['name']} ({count_template.format(count=count)})"
    suffix = "Tab" if count == 1 else "Tabs"
    return f"{data['name']} ({count} {suffix})"
