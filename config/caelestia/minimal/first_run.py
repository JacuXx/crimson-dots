#!/usr/bin/env python3
"""Inicializa el fondo y la paleta una vez, al iniciar Hyprland."""
import json
from pathlib import Path
import subprocess
import sys
from paths import ROOT, RUNTIME, DATA


def main():
    pending = RUNTIME/'needs-init'
    if not pending.exists():
        return
    settings = json.loads((RUNTIME/'settings.json').read_text())
    wallpaper = DATA/'crimson-dots/wallpapers'/settings['wallpaper']
    subprocess.run(['caelestia', 'wallpaper', '-f', str(wallpaper), '--no-smart'], check=True)
    subprocess.run([sys.executable, str(ROOT/'crimson_theme.py'), 'enable'], check=True)
    pending.unlink()


if __name__ == '__main__':
    main()
