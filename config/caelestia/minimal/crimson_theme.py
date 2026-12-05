#!/usr/bin/env python3
"""Perfil carmesí de Caelestia, seleccionable desde el menú de temas."""
import json
import os
from pathlib import Path
import subprocess
import sys

from paths import ROOT
MARKER = ROOT / 'crimson-profile.json'
PALETTE = {
    'background': '100909', 'onBackground': 'fff1ef',
    'surface': '140b0b', 'surfaceDim': '100909', 'surfaceBright': '3a1a1a',
    'surfaceContainerLowest': '0c0909', 'surfaceContainerLow': '1c0e0e',
    'surfaceContainer': '271111', 'surfaceContainerHigh': '391515',
    'surfaceContainerHighest': '4c1c1c', 'onSurface': 'fff1ef',
    'surfaceVariant': '4c2828', 'onSurfaceVariant': 'e1c5c2',
    'outline': 'ae7773', 'outlineVariant': '692f2f',
    'inverseSurface': 'f4dedb', 'inverseOnSurface': '361010',
    'shadow': '000000', 'scrim': '000000', 'surfaceTint': 'ff5c5c',
    'primary': 'ff5c5c', 'primaryDim': 'e53d43', 'onPrimary': '380707',
    'primaryContainer': '701a20', 'onPrimaryContainer': 'ffe8e5',
    'inversePrimary': 'b3242d', 'primaryFixed': 'ffdad5',
    'primaryFixedDim': 'ffb4ab', 'onPrimaryFixed': '420006',
    'onPrimaryFixedVariant': '8b2028',
    'secondary': 'e4b6b0', 'secondaryDim': 'cc9994', 'onSecondary': '472623',
    'secondaryContainer': '582724', 'onSecondaryContainer': 'ffdfda',
    'secondaryFixed': 'ffdad5', 'secondaryFixedDim': 'e4b6b0',
    'onSecondaryFixed': '32110e', 'onSecondaryFixedVariant': '673b35',
    'tertiary': 'efb7ae', 'tertiaryDim': 'dba096', 'onTertiary': '4e241c',
    'tertiaryContainer': '69352b', 'onTertiaryContainer': 'ffdfd5',
    'tertiaryFixed': 'ffdfd5', 'tertiaryFixedDim': 'efb7ae',
    'onTertiaryFixed': '381006', 'onTertiaryFixedVariant': '69352b',
    'text': 'fff1ef', 'subtext1': 'e1c5c2', 'subtext0': 'ae7773',
    'base': '140b0b', 'mantle': '100909', 'crust': '0c0909',
    'surface0': '271111', 'surface1': '391515', 'surface2': '4c1c1c',
    'red': 'ff5c5c', 'maroon': 'd52b35', 'pink': 'ff9c96',
}


def apply_if_enabled(colours):
    if not MARKER.exists():
        return colours
    context = (os.environ.get('SCHEME_NAME'), os.environ.get('SCHEME_MODE'), os.environ.get('SCHEME_VARIANT'))
    if context != ('dynamic', 'dark', 'tonalspot'):
        MARKER.unlink(missing_ok=True)
        return colours
    from caelestia.utils.paths import scheme_path, atomic_dump
    from caelestia.utils.theme import apply_hypr, gen_lua
    result = {**colours, **PALETTE}
    scheme = json.loads(scheme_path.read_text())
    scheme['colours'] = result
    atomic_dump(scheme_path, scheme)
    apply_hypr(gen_lua(result))
    return result


if __name__ == '__main__':
    if len(sys.argv) != 2 or sys.argv[1] not in ('enable', 'disable'):
        raise SystemExit('Uso: crimson_theme.py enable|disable')
    if sys.argv[1] == 'disable':
        MARKER.unlink(missing_ok=True)
        # Restaurar la paleta base aunque el siguiente tema use los mismos parámetros.
        from caelestia.utils.scheme import get_scheme
        get_scheme().update_colours()
    else:
        MARKER.write_text(json.dumps({'profile': 'crimson', 'version': 1}) + '\n')
        subprocess.run(['caelestia', 'scheme', 'set', '-n', 'dynamic', '-m', 'dark', '-v', 'tonalspot'], check=True)
