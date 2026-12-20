import sys
import tempfile
import shutil
import unittest
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from manage_badges import decode_map,encode_map,normalize
from validate import validate, release_ok

class Tests(unittest.TestCase):
    def test_initial_manifests(self):
        result=validate(ROOT)
        self.assertEqual(result['active_ota_channels'],0)
        self.assertGreaterEqual(result['community_members'],1)
    def test_badges_roundtrip(self):
        self.assertEqual(normalize('@Exemplo.Teste'),'exemplo.teste')
        self.assertEqual(decode_map(encode_map({'exemplo.teste'}))[0],{'exemplo.teste'})
    def test_badges_invalid(self):
        with self.assertRaises(ValueError): decode_map({'0':'%%%%'})
        with self.assertRaises(ValueError): normalize('conta inválida')
    def test_legacy_import_invalid(self):
        names, rejected=decode_map({'0':'%%%%','1':'ZXhhbXBsZQ==','2':'ZXhhbXBsZQ=='},strict=False)
        self.assertEqual((names,rejected),({'example'},1))
    def test_wrong_package_or_hash(self):
        with self.assertRaises(ValueError): release_ok({'version_code':2},'clone','beta')
    def test_ota_wrong_source(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)
            for name in ['IGFlow_Config','IGFlow_Verified','IGFlow_Fonts','IGFlow_Updates']:
                shutil.copytree(ROOT/name,target/name)
            p=target/'IGFlow_Updates'/'beta.json'
            doc=json.loads(p.read_text());doc['enabled']=True;p.write_text(json.dumps(doc))
            with self.assertRaises(ValueError):validate(target)
    def test_font_fail_closed(self):
        with tempfile.TemporaryDirectory() as d:
            target=Path(d)
            for name in ['IGFlow_Config','IGFlow_Verified','IGFlow_Fonts','IGFlow_Updates']:
                shutil.copytree(ROOT/name,target/name)
            p=target/'IGFlow_Fonts'/'catalog.json'
            doc=json.loads(p.read_text());doc['packs'][0]['enabled']=True;p.write_text(json.dumps(doc))
            with self.assertRaises(ValueError):validate(target)

if __name__=='__main__': unittest.main()
