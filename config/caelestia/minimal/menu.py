#!/usr/bin/env python3
"""Selectores de aplicaciones, fondos, sesión y temas."""
from pathlib import Path
import shutil
import subprocess
import sys
from paths import ROOT, WALLPAPERS


def notify(message):
    if shutil.which('notify-send'):
        subprocess.run(['notify-send', 'Crimson Dots', message], check=False)


def command(*args):
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode:
        notify('No se pudo aplicar: ' + (result.stderr or result.stdout)[-250:])
    return result.returncode == 0


def choose(title, options):
    result = subprocess.run(['wofi', '--dmenu', '--conf', str(ROOT/'menu.conf'),
                             '--style', str(ROOT/'menu.css'), '--prompt', title],
                            input='\n'.join(options), capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else ''


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else 'theme'
    if mode in ('launcher', 'session'):
        if command('caelestia', 'shell', 'drawers', 'toggle', mode):
            return
        if mode == 'launcher':
            subprocess.run(['wofi', '--show', 'drun', '--conf', str(ROOT/'menu.conf'),
                            '--style', str(ROOT/'menu.css')], check=False)
        return
    if mode == 'wallpaper':
        WALLPAPERS.mkdir(parents=True, exist_ok=True)
        files = sorted(p for p in WALLPAPERS.iterdir()
                       if p.is_file() and p.suffix.lower() in ('.png', '.jpg', '.jpeg', '.webp'))
        mapping = {p.stem: p for p in files}
        picked = choose('Fondo', list(mapping))
        if picked in mapping:
            command('caelestia', 'wallpaper', '-f', str(mapping[picked]), '--no-smart')
        return
    options = {
        'Negro y rojo - Carmesí': [],
        'Monocromo': ['-n', 'dynamic', '-m', 'dark', '-v', 'monochrome'],
        'Automático - colores del fondo': ['-n', 'dynamic', '-m', 'dark', '-v', 'tonalspot'],
        'Catppuccin Mocha': ['-n', 'catppuccin', '-f', 'mocha', '-m', 'dark'],
        'Tokyo Night': ['-n', 'tokyonight', '-f', 'medium', '-m', 'dark'],
        'Rosé Pine': ['-n', 'rosepine', '-f', 'main', '-m', 'dark'],
        'Catppuccin Latte': ['-n', 'catppuccin', '-f', 'latte', '-m', 'light'],
    }
    picked = choose('Tema', list(options))
    if picked == 'Negro y rojo - Carmesí':
        command(sys.executable, str(ROOT/'crimson_theme.py'), 'enable')
    elif picked in options:
        if command(sys.executable, str(ROOT/'crimson_theme.py'), 'disable'):
            if command('caelestia', 'scheme', 'set', *options[picked]):
                notify('Tema aplicado: ' + picked)


if __name__ == '__main__':
    main()
