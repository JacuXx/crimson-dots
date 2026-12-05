#!/usr/bin/env python3
"""Activa o pausa la animación del fondo sin cambiar la imagen ni la paleta."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('on', 'off', 'toggle', 'status'))
    parser.add_argument('--notify', action='store_true')
    args = parser.parse_args()
    config = Path(os.environ.get('XDG_CONFIG_HOME', Path.home()/'.config'))/'caelestia/minimal/wallpaper-motion.json'
    try:
        settings = json.loads(config.read_text())
    except (FileNotFoundError, ValueError):
        settings = {'enabled': False, 'strength': 0.9, 'particles': True}
    if args.action != 'status':
        enabled = not bool(settings.get('enabled', False)) if args.action == 'toggle' else args.action == 'on'
        settings['enabled'] = enabled
        config.parent.mkdir(parents=True, exist_ok=True)
        temporary = config.with_suffix('.tmp')
        temporary.write_text(json.dumps(settings, indent=2)+'\n')
        temporary.replace(config)
    enabled = bool(settings.get('enabled', False))
    message = 'Fondo animado activado' if enabled else 'Fondo estático activado'
    print(message)
    if args.notify and shutil.which('notify-send'):
        subprocess.run(['notify-send', 'Crimson Dots', message], check=False)


if __name__ == '__main__':
    main()
