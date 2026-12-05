#!/usr/bin/env python3
"""Ocultar ventanas en Hyprland y recuperar la última en el escritorio actual."""
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys

SPECIAL = "special:minimized"
from paths import STATE as STATE_HOME
STATE = STATE_HOME / "crimson-dots/minimized"


def query(name):
    return json.loads(subprocess.check_output(["hyprctl", "-j", name], text=True))


def dispatch(expression):
    result = subprocess.run(["hyprctl", "dispatch", expression], text=True, capture_output=True, check=True)
    if result.stdout.strip() != "ok":
        raise RuntimeError(result.stdout.strip() or result.stderr.strip())


def token(window):
    return [window["address"], str(window.get("stableId", window.get("pid", "")))]


def main(action):
    STATE.mkdir(parents=True, exist_ok=True)
    with (STATE / "minimized.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        state_file = STATE / "minimized.json"
        try:
            history = json.loads(state_file.read_text())
            if not isinstance(history, list):
                history = []
        except (FileNotFoundError, ValueError):
            history = []
        hidden = [w for w in query("clients") if w.get("mapped") and w.get("workspace", {}).get("name") == SPECIAL]
        history = [item for item in history if any(token(w) == item for w in hidden)]
        if action == "hide":
            window = query("activewindow")
            if not window.get("mapped") or window.get("workspace", {}).get("name") == SPECIAL:
                return
            selector = json.dumps("address:" + window["address"])
            dispatch(f'hl.dsp.window.move({{window={selector},workspace="{SPECIAL}",follow=false}})')
            if not any(token(w) == token(window) and w.get("workspace", {}).get("name") == SPECIAL for w in query("clients")):
                raise RuntimeError("Hyprland no pudo ocultar la ventana")
            history.append(token(window))
        else:
            window = next((w for item in reversed(history) for w in hidden if token(w) == item), None)
            if window is None:
                window = hidden[-1] if hidden else None
            if window is None:
                return
            workspace = query("activeworkspace")
            if workspace.get("type") == "special" or workspace.get("id", 0) <= 0:
                workspace = next(m["activeWorkspace"] for m in query("monitors") if m.get("focused"))
            workspace_id = int(workspace["id"])
            selector = json.dumps("address:" + window["address"])
            dispatch(f"hl.dsp.window.move({{window={selector},workspace={workspace_id},follow=false}})")
            if not any(token(w) == token(window) and w.get("workspace", {}).get("id") == workspace_id for w in query("clients")):
                raise RuntimeError("Hyprland no pudo recuperar la ventana")
            history = [item for item in history if item != token(window)]
            dispatch(f"hl.dsp.focus({{window={selector}}})")
        temporary = state_file.with_suffix(".tmp")
        temporary.write_text(json.dumps(history) + "\n")
        temporary.replace(state_file)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in {"hide", "restore"}:
        raise SystemExit("Uso: minimize.py hide|restore")
    main(sys.argv[1])
