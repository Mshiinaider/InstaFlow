import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from prepare_ota import candidate,build,parse_badging,parse_signature
from validate import PACKAGES

def apk(variant='clone',code=10,cert='a'*64):
    return {'package':PACKAGES[variant],'version_code':code,'version_name':'InstaFlow teste',
        'abi':'arm64-v8a','min_android_api':28,'size_bytes':1000,'sha256':'b'*64,'signing_cert_sha256':cert}

class TestPrepareOTA(unittest.TestCase):
    def test_metadata(self):
        text="package: name='com.instaflow.android' versionCode='123' versionName='TESTE'\nsdkVersion:'28'\nnative-code: 'arm64-v8a'"
        self.assertEqual(parse_badging(text)['version_code'],123)
    def test_signature(self):
        sig='Verified using v3 scheme (APK Signature Scheme v3): true\nSigner #1 certificate SHA-256 digest: '+'a'*64
        self.assertEqual(parse_signature(sig),'a'*64)
        with self.assertRaises(ValueError):parse_signature(sig.replace('true','false'))
    def test_fail_same_version(self):
        with self.assertRaises(ValueError):candidate('clone','beta','teste','clone.apk',apk(),apk())
    def test_fail_signer_changed(self):
        with self.assertRaises(ValueError):candidate('clone','beta','teste','clone.apk',apk(code=11,cert='c'*64),apk())
    def test_fail_wrong_package(self):
        with self.assertRaises(ValueError):candidate('clone','beta','teste','clone.apk',apk('principal',11),apk())
    def test_fail_prior_version(self):
        with self.assertRaises(ValueError):candidate('clone','beta','teste','clone.apk',apk(code=11),apk(),apk(code=12))
    def test_candidate_valid(self):
        release=candidate('clone','beta','teste','clone.apk',apk(code=11),apk())
        self.assertEqual(release['url'],'https://github.com/Mshiinaider/InstaFlow/releases/download/teste/clone.apk')
    def test_manifest_inactive(self):
        now={'schema':1,'channel':'beta','enabled':False,'variants':{v:{'package':p,'release':None} for v,p in PACKAGES.items()}}
        files={v:Path(v+'.apk') for v in PACKAGES};prev={v:Path(v+'-old.apk') for v in PACKAGES}
        lookup={p:apk(v,11) for v,p in files.items()};lookup.update({p:apk(v,10) for v,p in prev.items()})
        draft=build('beta','teste',files,prev,lookup.__getitem__,now)
        self.assertFalse(draft['enabled'])
        self.assertEqual(len(draft['variants']),2)
