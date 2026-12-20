#!/usr/bin/env python3
"""Maintain the legacy-compatible community allowlist without third-party dependencies."""
import argparse
import base64
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILE = ROOT / 'IGFlow_Verified/IGFlow_verified.json'
USERNAME = re.compile(r'[a-z0-9._]{1,30}\Z')

def normalize(name):
    name = name.strip().removeprefix('@').lower()
    if not USERNAME.fullmatch(name):
        raise ValueError('Nome de usuário inválido')
    return name

def decode_map(data, *, strict=True):
    if not isinstance(data, dict):
        raise ValueError('Esperado objeto JSON')
    users = set()
    rejected = 0
    for key, value in data.items():
        try:
            if not isinstance(key, str) or not key.isdigit() or not isinstance(value, str):
                raise ValueError('Registro inválido')
            raw = base64.b64decode(value, validate=True).decode('utf-8')
            name = normalize(raw)
            if strict and (raw != name or base64.b64encode(raw.encode()).decode() != value):
                raise ValueError('Codificação ou usuário não canônico')
            users.add(name)
        except (ValueError, UnicodeError):
            rejected += 1
            if strict:
                raise ValueError('Registro de selo inválido') from None
    return users, rejected

def encode_map(users):
    return {str(i): base64.b64encode(name.encode()).decode() for i, name in enumerate(sorted(users))}

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--file', type=Path, default=FILE)
    sub = p.add_subparsers(dest='cmd', required=True)
    for c in ('add', 'remove'):
        sub.add_parser(c).add_argument('username')
    sub.add_parser('count')
    imp = sub.add_parser('import-legacy')
    imp.add_argument('legacy', type=Path)
    imp.add_argument('--apply', action='store_true', help='Somente após revisão/autorização dos membros')
    args = p.parse_args()
    users, _ = decode_map(json.loads(args.file.read_text()))
    if args.cmd == 'count':
        print(f'{len(users)} membros'); return
    if args.cmd == 'import-legacy':
        new, rejected = decode_map(json.loads(args.legacy.read_text()), strict=False)
        print(f'{len(new)} nomes únicos válidos; {rejected} registros inválidos; {len(new-users)} novos.')
        if not args.apply:
            print('Simulação; nenhum arquivo modificado.'); return
        users |= new
    elif args.cmd == 'add':
        users.add(normalize(args.username))
    elif args.cmd == 'remove':
        users.discard(normalize(args.username))
    tmp = args.file.with_suffix('.tmp')
    tmp.write_text(json.dumps(encode_map(users), indent=2)+'\n')
    tmp.replace(args.file)
    print(f'Lista atualizada: {len(users)} membros.')

if __name__ == '__main__':
    main()
