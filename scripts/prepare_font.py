#!/usr/bin/env python3
"""Prepare an inactive font entry from a local, licensed font."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from validate import ROOT, https

LIMIT=100_000_000
MAGIC={b'\x00\x01\x00\x00',b'OTTO',b'ttcf',b'true'}

def candidate(path, ident, name, category, url, license_note):
    if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}',ident):raise ValueError('ID inválido')
    if not name.strip() or category not in ('emoji','font'):raise ValueError('Nome/categoria inválidos')
    if not license_note.strip():raise ValueError('Informe licença ou autorização verificável')
    if not https(url,{'github.com','raw.githubusercontent.com'}) or urlsplit(url).query:
        raise ValueError('URL HTTPS de distribuição inválida')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,179}\.(ttf|otf|ttc)',path.name,re.I):raise ValueError('Nome/ extensão inválidos')
    size=path.stat().st_size
    if not 1024<=size<=LIMIT:raise ValueError('Tamanho fora do limite')
    digest=hashlib.sha256()
    with path.open('rb') as f:
        header=f.read(4)
        if header not in MAGIC:raise ValueError('Cabeçalho não é uma fonte SFNT')
        digest.update(header)
        for block in iter(lambda:f.read(1024*1024),b''):digest.update(block)
    return {'id':ident,'name':name,'category':category,'filename':path.name,
            'size_bytes':size,'enabled':False,'url':url,'sha256':digest.hexdigest(),
            'license':license_note,'review':'review_download_and_license_before_enable'}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('file',type=Path);p.add_argument('--id',required=True);p.add_argument('--name',required=True)
    p.add_argument('--category',choices=['font','emoji'],required=True);p.add_argument('--url',required=True)
    p.add_argument('--license',required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    try:
        result=candidate(a.file,a.id,a.name,a.category,a.url,a.license)
        with a.output.open('x',encoding='utf-8') as out:json.dump(result,out,ensure_ascii=False,indent=2);out.write('\n')
    except (OSError,ValueError) as e:p.exit(1,f'Preparação recusada: {e}\n')
    print('Candidato salvo desativado; revise licença, download e carregamento no Android.')

if __name__=='__main__':main()
