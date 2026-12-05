"""Rutas XDG: no contienen nombres de usuario ni rutas de una máquina concreta."""
import os
from pathlib import Path
HOME = Path.home()
CONFIG = Path(os.environ.get('XDG_CONFIG_HOME', HOME / '.config')).expanduser()
DATA = Path(os.environ.get('XDG_DATA_HOME', HOME / '.local/share')).expanduser()
STATE = Path(os.environ.get('XDG_STATE_HOME', HOME / '.local/state')).expanduser()
ROOT = CONFIG / 'caelestia/minimal'
WALLPAPERS = DATA / 'crimson-dots/wallpapers'
RUNTIME = STATE / 'crimson-dots/runtime'
