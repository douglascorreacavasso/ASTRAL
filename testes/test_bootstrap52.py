import unittest, tempfile, sys, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'distribuicao'))
import desktop_bootstrap as b
class Bootstrap(unittest.TestCase):
 def test_platform_paths(self):
  self.assertEqual(b.candidates('Windows')[0].name,'ASTRAL.exe')
  self.assertEqual(b.candidates('Darwin')[0].name,'ASTRAL')
  self.assertEqual(b.candidates('Linux')[0].as_posix(),'/opt/astral/ASTRAL')
 def test_incomplete(self):
  with tempfile.TemporaryDirectory() as t: self.assertFalse(b.ready(Path(t),'Linux'))
 def test_valid_and_wrong_version(self):
  with tempfile.TemporaryDirectory() as t:
   r=Path(t); p=b.python_path(r,'Linux'); p.parent.mkdir(parents=True); p.touch(); q=r/'ASTRAL_PC/ASTRAL_PC.py'; q.parent.mkdir(); q.touch(); m=r/'ready.json'; m.write_text(json.dumps({'version':'5.7.1','system':'Linux'})); self.assertTrue(b.ready(r,'Linux')); m.write_text('{}'); self.assertFalse(b.ready(r,'Linux'))
