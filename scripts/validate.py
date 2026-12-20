#!/usr/bin/env python3
"""Fail closed: a published manifest may not enable incomplete/unverified records."""
import json
import re
from pathlib import Path
from urllib.parse import urlsplit
from manage_badges import decode_map, encode_map

ROOT = Path(__file__).resolve().parents[1]
SHA = re.compile(r'[0-9a-f]{64}\Z')
PACKAGES = {'principal':'com.instagram.android','clone':'com.instaflow.android'}
CHANNELS = ('stable','beta')

def need(condition, message):
    if not condition:
        raise ValueError(message)

def read(root, path):
    return json.loads((root/path).read_text(encoding='utf-8'))

def https(url, hosts):
    if not isinstance(url,str): return False
    p = urlsplit(url)
    return p.scheme == 'https' and p.hostname in hosts and p.username is None and p.password is None and p.port in (None,443) and not p.fragment

def check_hash(value):
    return isinstance(value,str) and SHA.fullmatch(value) is not None

def valid_int(value, minimum=1):
    return type(value) is int and value >= minimum

def release_ok(release, variant, channel):
    need(isinstance(release,dict), 'Release ausente')
    need(valid_int(release.get('version_code')), 'version_code inválido')
    need(valid_int(release.get('size_bytes')), 'Tamanho inválido')
    need(valid_int(release.get('min_android_api'),28), 'Versão mínima Android inválida')
    need(check_hash(release.get('sha256')) and check_hash(release.get('signing_cert_sha256')), 'Hashes obrigatórios')
    need(release.get('abi')=='arm64-v8a', 'ABI inválida')
    need(isinstance(release.get('version_name'),str) and bool(release['version_name'].strip()), 'Nome da versão inválido')
    url = release.get('url')
    need(https(url,{'github.com'}), 'URL de release HTTPS inválida')
    prefix = '/Mshiinaider/InstaFlow/releases/download/'
    path = urlsplit(url).path
    need(path.startswith(prefix) and path.endswith('.apk') and '..' not in path.split('/') and not urlsplit(url).query, 'APK deve estar em release deste repositório')
    need(release.get('package')==PACKAGES[variant], 'Pacote não corresponde à variante')
    need(release.get('channel')==channel, 'Canal divergente')

def validate(root=ROOT):
    cfg = read(root,'IGFlow_Config/config.json')
    need(cfg['schema']==1, 'schema de config')
    need(all(type(cfg['services'].get(k)) is bool for k in ['community_badges','fonts','ota']), 'Flags inválidas')
    need(cfg['default_channel'] in CHANNELS, 'Canal padrão')
    need(valid_int(cfg['refresh_seconds'],900), 'Intervalo muito curto')
    need(cfg['community_badge']['style']=='instaflow_community', 'Identidade de selo inválida')
    members = read(root,'IGFlow_Verified/IGFlow_verified.json')
    users,_ = decode_map(members)
    need(members==encode_map(users), 'Lista não canônica ou duplicada')
    info = read(root,'IGFlow_Verified/catalog-info.json')
    need(info['badge_type']=='instaflow_community' and info['encoding']=='base64', 'Metadados de selo inválidos')
    catalog = read(root,'IGFlow_Fonts/catalog.json')
    need(catalog['schema']==1 and isinstance(catalog['packs'],list), 'Catálogo inválido')
    ids = set()
    for item in catalog['packs']:
        need(isinstance(item['id'],str) and item['id'] not in ids, 'ID duplicado')
        ids.add(item['id'])
        need(type(item['enabled']) is bool, 'Flag de fonte inválida')
        if item['enabled']:
            need(valid_int(item.get('size_bytes'),1024) and item['size_bytes']<=100_000_000, 'Tamanho de fonte inválido')
            need(check_hash(item.get('sha256')), 'Hash da fonte obrigatório')
            need(isinstance(item.get('license'),str) and bool(item['license'].strip()), 'Licença/autorização obrigatória')
            need(https(item.get('url'),{'github.com','raw.githubusercontent.com'}), 'URL de fonte inválida')
            need(item['filename'].lower().endswith(('.ttf','.otf','.ttc')), 'Extensão inválida')
    if cfg['services']['fonts']:
        need(any(x['enabled'] for x in catalog['packs']), 'Nenhuma fonte autorizada ativa')
    active = 0
    for channel in CHANNELS:
        data = read(root,f'IGFlow_Updates/{channel}.json')
        need(data['schema']==1 and data['channel']==channel, 'Canal inválido')
        need(type(data['enabled']) is bool and set(data['variants'])==set(PACKAGES), 'Manifest inválido')
        for variant, package in PACKAGES.items():
            v = data['variants'][variant]
            need(v['package']==package, 'Pacote inválido')
            if v['release'] is not None:
                release_ok(v['release'],variant,channel)
            if data['enabled']:
                need(v['release'] is not None, 'Canal ativo sem APK de uma variante')
        if data['enabled']: active+=1
    if cfg['services']['ota']: need(active>0,'OTA habilitado sem canal publicado')
    return {'community_members':len(users),'font_candidates':len(ids),'active_ota_channels':active}

if __name__ == '__main__':
    print(json.dumps(validate(),ensure_ascii=False))
