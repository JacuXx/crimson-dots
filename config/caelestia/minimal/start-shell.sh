#!/bin/sh
set -eu
config_home=${XDG_CONFIG_HOME:-"$HOME/.config"}
state_home=${XDG_STATE_HOME:-"$HOME/.local/state"}
mkdir -p "$state_home/crimson-dots/runtime"
if command -v dbus-update-activation-environment >/dev/null 2>&1; then
    dbus-update-activation-environment --systemd WAYLAND_DISPLAY XDG_CURRENT_DESKTOP HYPRLAND_INSTANCE_SIGNATURE XCURSOR_THEME XCURSOR_SIZE HYPRCURSOR_THEME HYPRCURSOR_SIZE >/dev/null 2>&1 || true
fi
python3 "$config_home/caelestia/minimal/first_run.py" >>"$state_home/crimson-dots/runtime/startup.log" 2>&1
exec caelestia shell -d >>"$state_home/crimson-dots/runtime/shell.log" 2>&1
