#!/usr/bin/env python3
"""Prepare an inactive OTA manifest from verified APK files. Never publishes assets."""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import quote
from zipfile import ZipFile
from validate import ROOT, PACKAGES, CHANNELS, release_ok, check_hash

PREFIX = 'https://github.com/Mshiinaider/InstaFlow/releases/download/'

def command(*args):
    return subprocess.run(args, check=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT).stdout

def parse_badging(text):
    m = re.search(r"^package: name='([^']+)' versionCode='(\d+)' versionName='([^']+)'", text, re.M)
    sdk = re.search(r"^sdkVersion:'(\d+)'", text, re.M)
    abi = re.search(r"^native-code:\s*(.+)$", text, re.M)
    if not (m and sdk and abi and "'arm64-v8a'" in abi.group(1)):
        raise ValueError('Não foi possível confirmar pacote, versão, SDK e ARM64')
    return {'package': m.group(1), 'version_code': int(m.group(2)), 'version_name': m.group(3),
            'min_android_api': int(sdk.group(1)), 'abi': 'arm64-v8a'}

def parse_signature(text):
    certs = re.findall(r'^Signer #\d+ certificate SHA-256 digest:\s*([0-9a-fA-F]{64})\s*$', text, re.M)
    if len(certs) != 1 or not check_hash(certs[0].lower()):
        raise ValueError('Esperada uma assinatura verificável e um único certificado')
    if not re.search(r'^Verified using v[23] scheme .*:\s*true\s*$', text, re.M | re.I):
        raise ValueError('APK sem assinatura v2/v3 verificada')
    return certs[0].lower()

def sha256_file(path):
    digest=hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):
            digest.update(block)
    return digest.hexdigest()

def inspect_apk(path, aapt2='aapt2', apksigner='apksigner'):
    if not path.is_file() or path.suffix.lower()!='.apk':
        raise ValueError(f'Arquivo APK ausente ou inválido: {path.name}')
    with ZipFile(path) as apk:
        if apk.testzip() is not None:
            raise ValueError('Arquivo APK corrompido')
    data=parse_badging(command(aapt2,'dump','badging',str(path)))
    data['signing_cert_sha256']=parse_signature(command(apksigner,'verify','--verbose','--print-certs',str(path)))
    data['size_bytes']=path.stat().st_size
    data['sha256']=sha256_file(path)
    return data

def candidate(variant, channel, tag, filename, apk, old, prior=None):
    if variant not in PACKAGES or channel not in CHANNELS:
        raise ValueError('Variante ou canal inválidos')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,79}',tag):
        raise ValueError('Tag inválida')
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,179}\.apk',filename,re.I):
        raise ValueError('Nome do APK inválido')
    if old['package']!=PACKAGES[variant] or apk['package']!=old['package']:
        raise ValueError('Pacote diferente da variante instalada')
    if apk['signing_cert_sha256']!=old['signing_cert_sha256']:
        raise ValueError('Certificado diferente da variante anterior')
    if apk['version_code']<=old['version_code'] or (prior and apk['version_code']<=prior['version_code']):
        raise ValueError('versionCode deve ser estritamente superior à versão anterior')
    release=dict(apk,channel=channel,url=PREFIX+quote(tag,safe='')+'/'+quote(filename,safe=''))
    release_ok(release,variant,channel)
    return release

def build(channel, tag, files, previous, inspector, current):
    if current.get('channel')!=channel or current.get('schema')!=1:
        raise ValueError('Manifest vigente incompatível')
    variants={}
    for v in PACKAGES:
        path=files[v]
        release=candidate(v,channel,tag,path.name,inspector(path),inspector(previous[v]),current['variants'][v].get('release'))
        variants[v]={'package':PACKAGES[v],'release':release}
    return {'schema':1,'channel':channel,'enabled':False,'variants':variants}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--channel',choices=CHANNELS,default='beta')
    p.add_argument('--tag',required=True)
    for v in PACKAGES:
        p.add_argument('--'+v,type=Path,required=True)
        p.add_argument('--previous-'+v,type=Path,required=True)
    p.add_argument('--aapt2',default='aapt2')
    p.add_argument('--apksigner',default='apksigner')
    p.add_argument('--output',type=Path,required=True,help='Novo arquivo de revisão; não sobrescreve o manifesto ativo')
    a=p.parse_args()
    if a.output.exists():p.error('Arquivo de saída já existe')
    current=json.loads((ROOT/f'IGFlow_Updates/{a.channel}.json').read_text())
    files={v:getattr(a,v) for v in PACKAGES}
    previous={v:getattr(a,'previous_'+v) for v in PACKAGES}
    try:
        data=build(a.channel,a.tag,files,previous,lambda path:inspect_apk(path,a.aapt2,a.apksigner),current)
        with a.output.open('x',encoding='utf-8') as f: json.dump(data,f,indent=2,ensure_ascii=False);f.write('\n')
    except (ValueError,KeyError,OSError,subprocess.CalledProcessError) as e:
        p.exit(1,f'Preparação recusada: {e}\n')
    print('Manifest candidato salvo, desativado. Nenhum APK enviado ou OTA publicado.')

if __name__=='__main__':
    main()
