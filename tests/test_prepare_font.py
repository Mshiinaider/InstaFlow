import sys
import tempfile
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from prepare_font import candidate
URL='https://github.com/Mshiinaider/InstaFlow/releases/download/fonts/demo.ttf'
class TestPrepareFont(unittest.TestCase):
    def test_candidate_disabled(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'demo.ttf';f.write_bytes(b'\0\1\0\0'+b'\0'*2000)
            result=candidate(f,'demo','Demo','font',URL,'OFL-1.1 (exemplo de teste)')
            self.assertFalse(result['enabled'])
            self.assertEqual(len(result['sha256']),64)
            self.assertEqual(result['size_bytes'],2004)
            with self.assertRaises(ValueError):candidate(f,'demo','Demo','font',URL,'')
            with self.assertRaises(ValueError):candidate(f,'demo','Demo','font','http://example.org/demo.ttf','OFL')
    def test_reject_wrong_header(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'demo.ttf';f.write_bytes(b'bad!'+b'\0'*2000)
            with self.assertRaises(ValueError):candidate(f,'demo','Demo','emoji',URL,'OFL')
