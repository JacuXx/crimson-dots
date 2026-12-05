#!/usr/bin/env python3
"""Detecta rutas personales, credenciales y archivos ajenos al paquete público."""
import argparse
from pathlib import Path
import re

PATTERNS = {
    'ruta de usuario': re.compile(rb'/(?:home|Users)/[^/\s\x00\"\x27]+/'),
    'clave privada': re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----'),
    'token GitHub': re.compile(rb'(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})'),
    'clave AWS': re.compile(rb'(?:AKIA|ASIA)[A-Z0-9]{16}'),
    'clave API': re.compile(rb'\bsk-(?:proj-)?[A-Za-z0-9_-]{35,}'),
}
BLOCKED = {'.aws', '.ssh', '.codex', '.env', '__pycache__', 'node_modules', 'backups', '.bash_history', '.zsh_history'}


def scan(root, forbidden=()):
    findings = []
    for file in root.rglob('*'):
        relative = file.relative_to(root)
        if '.git' in relative.parts:
            continue
        if file.is_symlink():
            findings.append((str(relative), 'enlace simbólico en el paquete'))
            continue
        if not file.is_file():
            continue
        if BLOCKED.intersection(relative.parts) or file.suffix in ('.pyc', '.log') or file.name.startswith('.env.'):
            findings.append((str(relative), 'archivo local o privado'))
        data = file.read_bytes()
        for label, pattern in PATTERNS.items():
            if pattern.search(data):
                findings.append((str(relative), label))
        for value in forbidden:
            if value and value.encode().lower() in data.lower():
                findings.append((str(relative), 'identificador personal prohibido'))
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', nargs='?', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--forbid', action='append', default=[])
    args = parser.parse_args()
    findings = scan(args.directory, args.forbid)
    for file, reason in findings:
        print(f'{file}: {reason}')
    if not findings:
        print('Revisión estática: sin rutas personales ni credenciales detectadas.')
    return bool(findings)


if __name__ == '__main__':
    raise SystemExit(main())
