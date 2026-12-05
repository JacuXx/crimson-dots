#!/usr/bin/env python3
"""Instalación transaccional de archivos. Nunca recarga ni inicia una sesión gráfica."""
import argparse
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import uuid

REPO = Path(__file__).resolve().parents[1]
BEGIN = '-- BEGIN CRIMSON DOTS'
END = '-- END CRIMSON DOTS'


def xdg(name, default):
    value = Path(os.environ.get(name, default)).expanduser()
    if not value.is_absolute():
        raise ValueError(f'{name} debe ser una ruta absoluta')
    return value.resolve()


@dataclass(frozen=True)
class Roots:
    config: Path
    data: Path
    state: Path

    @classmethod
    def current(cls):
        home = Path.home()
        return cls(xdg('XDG_CONFIG_HOME', home/'.config'),
                   xdg('XDG_DATA_HOME', home/'.local/share'),
                   xdg('XDG_STATE_HOME', home/'.local/state'))

    @property
    def backups(self):
        return self.state/'crimson-dots/backups'


@dataclass
class Entry:
    target: Path
    source: Path | None
    deferred: bool = False


def remove(path):
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.exists():
        shutil.rmtree(path)


def copy(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    if source.is_symlink():
        target.symlink_to(os.readlink(source))
    elif source.is_dir():
        shutil.copytree(source, target, symlinks=True)
    else:
        shutil.copy2(source, target)


def qsb():
    candidate = shutil.which('qsb')
    if candidate:
        return candidate
    fixed = Path('/usr/lib/qt6/bin/qsb')
    if fixed.is_file():
        return str(fixed)
    raise RuntimeError('Falta qsb: instala qt6-shadertools')


def preflight(args):
    if not args.shell_source.joinpath('shell.qml').is_file():
        raise RuntimeError('No se encontró Caelestia Shell. Instala caelestia-shell o usa --shell-source')
    if not shutil.which('patch'):
        raise RuntimeError('Falta patch: instala el paquete patch')
    qsb()
    if not args.skip_checks:
        required = ['Hyprland', 'hyprctl', 'caelestia', 'qs', 'kitty', 'wofi', 'thunar', 'notify-send']
        missing = [name for name in required if not shutil.which(name)]
        if missing:
            raise RuntimeError('Faltan dependencias: ' + ', '.join(missing) + '. Consulta README.md')


def fetched(key, directory):
    spec = json.loads((REPO/'scripts/cursor-sources.json').read_text())[key]
    archive = directory/(key+'.tar')
    request = urllib.request.Request(spec['url'], headers={'User-Agent': 'Crimson-Dots-installer'})
    with urllib.request.urlopen(request, timeout=60) as response, archive.open('wb') as output:
        shutil.copyfileobj(response, output)
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    if digest != spec['sha256']:
        raise RuntimeError(f'La suma SHA-256 de {key} no coincide; no se instalará')
    unpacked = directory/key
    unpacked.mkdir()
    with tarfile.open(archive) as source:
        source.extractall(unpacked, filter='data')
    return unpacked


def prepare_cursor(stage):
    if not shutil.which('hyprcursor-util'):
        raise RuntimeError('Para --cursor hace falta hyprcursor-util (paquete hyprcursor)')
    work = stage/'downloads'
    work.mkdir()
    x = fetched('xcursor', work)
    h = fetched('hyprcursor', work)
    theme = stage/'cursor'
    shutil.copytree(x/'XCursor-Pro-Red', theme, symlinks=True)
    source = next(h.iterdir())
    build = source/'themes/XCursor-Pro-Hyprcursor-Red'
    subprocess.run(['hyprcursor-util', '--create', str(build)], check=True, stdout=subprocess.DEVNULL)
    compiled = source/'themes/theme_XCursor-Pro-Hyprcursor-Red'
    shutil.copytree(compiled/'hyprcursors', theme/'hyprcursors')
    manifest = (compiled/'manifest.hl').read_text().replace('name = XCursor-Pro-Hyprcursor-Red', 'name = XCursor-Pro-Red')
    (theme/'manifest.hl').write_text(manifest)
    shutil.copy2(source/'LICENSE', theme/'LICENSE')
    return theme


def create_file(directory, name, content, executable=False):
    file = directory/name
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(content)
    file.chmod(0o755 if executable else 0o644)
    return file


def prepare(args, roots, stage):
    shell = stage/'shell'
    shutil.copytree(args.shell_source, shell, symlinks=False)
    for patch_file in sorted((REPO/'patches').glob('*.patch')):
        patch = subprocess.run(['patch', '--batch', '--forward', '-p1', '-i', str(patch_file)],
                               cwd=shell, text=True, capture_output=True)
        if patch.returncode:
            raise RuntimeError('El parche no coincide con tu versión de Caelestia; no se cambió ningún archivo.\n' + patch.stdout + patch.stderr)
    (shell/'assets').mkdir(exist_ok=True)
    for shader in sorted((REPO/'assets/shaders').glob('*.frag')):
        subprocess.run([qsb(), '--qt6', '-o', str(shell/'assets'/(shader.name+'.qsb')),
                        str(shader)], check=True)
    minimal = stage/'minimal'
    shutil.copytree(REPO/'config/caelestia/minimal', minimal)
    motion_file = minimal/'wallpaper-motion.json'
    motion = json.loads(motion_file.read_text())
    motion['enabled'] = args.animated_wallpaper
    motion_file.write_text(json.dumps(motion, indent=2)+'\n')
    shutil.copy2(REPO/'config/hypr/hypr-integration.lua', minimal/'hypr-integration.lua')
    for file in minimal.glob('*.sh'):
        file.chmod(0o755)
    # Las rutas se interpolan después de parsear JSON: también admiten espacios.
    settings = json.loads((REPO/'config/caelestia/shell.json').read_text())
    settings['general']['logo'] = str(roots.config/'caelestia/minimal/assets/ayanokoji-stencil.png')
    settings['paths']['sessionGif'] = str(roots.config/'caelestia/minimal/assets/horikita-session-transparent.gif')
    settings['paths']['wallpaperDir'] = str(roots.data/'crimson-dots/wallpapers')
    shell_json = create_file(stage, 'shell.json', json.dumps(settings, ensure_ascii=False, indent=2)+'\n')
    cli_file = roots.config/'caelestia/cli.json'
    cli = json.loads(cli_file.read_text()) if cli_file.exists() else {}
    wanted = json.loads((REPO/'config/caelestia/cli.json').read_text())
    cli.setdefault('theme', {}).update(wanted['theme'])
    cli['theme']['postHook'] = 'python3 ' + shlex.quote(str(roots.config/'caelestia/minimal/theme-hook.py'))
    cli_json = create_file(stage, 'cli.json', json.dumps(cli, ensure_ascii=False, indent=2)+'\n')
    main_file = roots.config/'hypr/hyprland.lua'
    if args.mode == 'overlay' and not main_file.exists() and (roots.config/'hypr/hyprland.conf').exists():
        raise RuntimeError('Hay una configuración .conf heredada. Usa --mode full para instalar el perfil Lua con respaldo')
    if args.mode == 'overlay' and main_file.exists():
        text = main_file.read_text()
    else:
        text = (REPO/'config/hypr/hyprland.lua').read_text().replace('@KEYBOARD_LAYOUT@', json.dumps(args.keyboard_layout))
    text = re.sub(re.escape(BEGIN)+r'.*?'+re.escape(END)+r'\n?', '', text, flags=re.S)
    block = '''-- BEGIN CRIMSON DOTS
local crimsonConfig = os.getenv("XDG_CONFIG_HOME") or (os.getenv("HOME") .. "/.config")
dofile(crimsonConfig .. "/caelestia/minimal/hypr-integration.lua")
-- END CRIMSON DOTS
'''
    hypr = create_file(stage, 'hyprland.lua', text.rstrip()+'\n\n'+block)
    walls = stage/'wallpapers'
    shutil.copytree(REPO/'assets/wallpapers', walls)
    wallpaper_name = 'crimson.png'
    if args.wallpaper:
        if not args.wallpaper.is_file() or args.wallpaper.suffix.lower() not in ('.png', '.jpg', '.jpeg', '.webp'):
            raise RuntimeError('--wallpaper requiere un archivo PNG, JPEG o WebP existente')
        wallpaper_name = 'custom'+args.wallpaper.suffix.lower()
        shutil.copy2(args.wallpaper, walls/wallpaper_name)
    runtime = stage/'runtime'
    runtime.mkdir()
    create_file(runtime, 'settings.json', json.dumps({'wallpaper': wallpaper_name})+'\n')
    create_file(runtime, 'needs-init', '1\n')
    entries = [Entry(roots.config/'caelestia/minimal', minimal),
               Entry(roots.config/'caelestia/shell.json', shell_json),
               Entry(roots.config/'caelestia/cli.json', cli_json),
               Entry(roots.config/'hypr/hyprland.lua', hypr),
               Entry(roots.config/'quickshell/caelestia', shell),
               Entry(roots.data/'fonts/crimson-dots', REPO/'assets/fonts'),
               Entry(roots.data/'crimson-dots/wallpapers', walls),
               Entry(roots.state/'crimson-dots/runtime', runtime)]
    # Primer inicio: estos archivos cambiarán, por eso también se respaldan.
    for relative in ['scheme.json', 'wallpaper/path.txt', 'wallpaper/current', 'wallpaper/thumbnail.jpg']:
        entries.append(Entry(roots.state/'caelestia'/relative, None, True))
    entries.append(Entry(roots.config/'hypr/scheme/current.lua', None, True))
    if args.cursor:
        entries.append(Entry(roots.data/'icons/XCursor-Pro-Red', prepare_cursor(stage)))
    return entries


def safe_parent(target, roots):
    # No seguir enlaces de Stow u otro repositorio al escribir en un padre.
    root = next((base for base in (roots.config, roots.data, roots.state) if target.is_relative_to(base)), None)
    if root is None:
        raise RuntimeError('Destino fuera de las rutas XDG')
    node = target.parent
    while node != root:
        if node.is_symlink():
            raise RuntimeError(f'El directorio padre es un enlace: {node}; no se modificará su destino')
        node = node.parent


def identifier():
    return datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')+'-'+uuid.uuid4().hex[:8]


def restore_record(record):
    target = Path(record['target'])
    remove(target)
    if record['saved']:
        copy(Path(record['saved']), target)


def install(args, roots):
    preflight(args)
    if args.dry_run:
        print(f'Simulación: modo {args.mode}; configuración={roots.config}; datos={roots.data}')
        print('Se prepararán Caelestia, integración Lua, fuente, fondos y copias de seguridad.')
        if args.cursor:
            print('Se descargaría el cursor opcional con SHA-256 verificado.')
        print('No se escribió ni se activó ninguna configuración.')
        return
    with tempfile.TemporaryDirectory(prefix='crimson-dots-stage-') as temporary:
        entries = prepare(args, roots, Path(temporary))
        for entry in entries:
            safe_parent(entry.target, roots)
        backup = roots.backups/identifier()
        backup.mkdir(parents=True, mode=0o700)
        records = []
        created_parents = []
        for i, entry in enumerate(entries):
            exists = entry.target.exists() or entry.target.is_symlink()
            saved = backup/'files'/str(i) if exists else None
            if saved:
                copy(entry.target, saved)
            node = entry.target.parent
            while not node.exists():
                if str(node) not in created_parents:
                    created_parents.append(str(node))
                node = node.parent
            records.append({'target': str(entry.target), 'saved': str(saved) if saved else None,
                            'deferred': entry.deferred})
        manifest = {'version': 1, 'roots': {'config': str(roots.config), 'data': str(roots.data), 'state': str(roots.state)},
                    'entries': records, 'created_parents': created_parents, 'status': 'preparing'}
        manifest_file = backup/'manifest.json'
        manifest_file.write_text(json.dumps(manifest, indent=2)+'\n')
        changed = []
        try:
            for entry, record in zip(entries, records):
                if entry.deferred:
                    continue
                changed.append(record)
                remove(entry.target)
                copy(entry.source, entry.target)
            if not args.skip_checks:
                result = subprocess.run(['Hyprland', '--verify-config', '--config', str(roots.config/'hypr/hyprland.lua')],
                                        text=True, capture_output=True)
                if result.returncode or 'config ok' not in result.stdout:
                    raise RuntimeError('Falló la validación de Hyprland:\n'+result.stdout+result.stderr)
            manifest['status'] = 'installed'
            manifest_file.write_text(json.dumps(manifest, indent=2)+'\n')
        except BaseException:
            for record in reversed(changed):
                restore_record(record)
            manifest['status'] = 'rolled-back'
            manifest_file.write_text(json.dumps(manifest, indent=2)+'\n')
            raise
    print('Instalación completada. Backup: '+backup.name)
    print('Cierra sesión y vuelve a entrar en Hyprland para activarla.')
    print('El instalador no ejecutó hyprctl, gsettings ni inició o cerró aplicaciones.')


def uninstall(args, roots):
    manifests = sorted(roots.backups.glob('*/manifest.json')) if roots.backups.exists() else []
    if args.backup:
        if not re.fullmatch(r'[A-Za-z0-9_-]+', args.backup):
            raise RuntimeError('Identificador de respaldo no válido')
        manifests = [roots.backups/args.backup/'manifest.json']
    selected = next((p for p in reversed(manifests) if p.is_file() and json.loads(p.read_text()).get('status') == 'installed'), None)
    if not selected:
        raise RuntimeError('No hay una instalación activa para restaurar')
    manifest = json.loads(selected.read_text())
    expected = {'config': str(roots.config), 'data': str(roots.data), 'state': str(roots.state)}
    if manifest['roots'] != expected:
        raise RuntimeError('Las rutas XDG no coinciden con las usadas durante la instalación')
    for record in manifest['entries']:
        safe_parent(Path(record['target']), roots)
        if record['saved'] and not Path(record['saved']).is_relative_to(selected.parent/'files'):
            raise RuntimeError('Ruta de respaldo inválida')
    if args.dry_run:
        print('Se restauraría el respaldo '+selected.parent.name+'. No se modificó nada.')
        return
    recovery = roots.state/'crimson-dots/uninstall-snapshots'/identifier()
    recovery.mkdir(parents=True, mode=0o700)
    recovery_map = []
    for i, record in enumerate(reversed(manifest['entries'])):
        target = Path(record['target'])
        if target.exists() or target.is_symlink():
            copy(target, recovery/str(i))
            recovery_map.append({'target': str(target), 'saved': str(recovery/str(i))})
        restore_record(record)
    (recovery/'manifest.json').write_text(json.dumps(recovery_map, indent=2)+'\n')
    for parent in sorted(manifest.get('created_parents', []), key=len, reverse=True):
        try:
            Path(parent).rmdir()
        except OSError:
            pass
    manifest['status'] = 'restored'
    selected.write_text(json.dumps(manifest, indent=2)+'\n')
    print('Configuración anterior restaurada. Los cambios posteriores se conservaron en: '+str(recovery))
    print('Cierra sesión y vuelve a entrar para cargar tu configuración anterior.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    setup = sub.add_parser('install')
    setup.add_argument('--mode', choices=('overlay', 'full'), default='overlay')
    setup.add_argument('--keyboard-layout', default='es')
    setup.add_argument('--shell-source', type=Path, default=Path('/etc/xdg/quickshell/caelestia'))
    setup.add_argument('--wallpaper', type=Path)
    setup.add_argument('--animated-wallpaper', action='store_true', help='Activar movimiento y pulso rojo en el fondo')
    setup.add_argument('--cursor', action='store_true', help='Descargar y compilar XCursor Pro Red (requiere red)')
    setup.add_argument('--skip-checks', action='store_true', help='Omitir comprobaciones de apps y validación Hyprland; no omite qsb ni patch')
    setup.add_argument('--dry-run', action='store_true')
    undo = sub.add_parser('uninstall')
    undo.add_argument('--backup')
    undo.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error('Ejecuta como usuario normal, sin sudo')
    os.umask(0o077)
    try:
        roots = Roots.current()
        if args.action == 'install':
            args.shell_source = args.shell_source.expanduser().resolve()
            if args.wallpaper:
                args.wallpaper = args.wallpaper.expanduser().resolve()
            install(args, roots)
        else:
            uninstall(args, roots)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print('Error: '+str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
