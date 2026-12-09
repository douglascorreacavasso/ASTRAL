import unittest,tempfile,sys,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ASTRAL_PC'))
from astral import api_web
from astral.backup_v38 import dispatch
class Backup(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.addCleanup(self.t.cleanup);self.a=api_web.criar(self.t.name);self.a.salvar_pessoa(dict(id='A',nome='Teste',data='1990-01-01',hora='12:00',cidade='Curitiba'));self.b=dispatch(self.a,{'op':'exportar'})
 def validate(self,b):return dispatch(self.a,{'op':'validar','backup':b})
 def test_roundtrip(self):
  p=self.validate(self.b);self.a.apagar_pessoa('A');r=dispatch(self.a,{'op':'restaurar','backup':self.b,'confirmacao':p['digest']});self.assertEqual(self.a.pessoas()[0]['id'],'A');self.assertTrue((Path(self.t.name)/r['copia_anterior']).is_file())
 def test_unknown(self):
  self.b['arquivos']['../evil.json']={};self.assertRaises(ValueError,self.validate,self.b)
 def test_duplicate(self):
  self.b['arquivos']['pessoas.json']*=2;self.assertRaises(ValueError,self.validate,self.b)
 def test_coordinate(self):
  self.b['arquivos']['pessoas.json'][0]['lat']=99;self.assertRaises(ValueError,self.validate,self.b)
 def test_confirmation(self):
  self.assertRaises(ValueError,dispatch,self.a,{'op':'restaurar','backup':self.b,'confirmacao':'invalid'})
 def test_rollback(self):
  self.b['arquivos']['config.json']={'casas':'igual'};p=self.validate(self.b);self.b['arquivos']['pessoas.json'][0]['nome']='Alterado';p=self.validate(self.b);orig=self.a.a.gravar
  def fail(n,v):
   if n=='config.json':raise OSError('simulado')
   return orig(n,v)
  self.a.a.gravar=fail;self.assertRaises(OSError,dispatch,self.a,{'op':'restaurar','backup':self.b,'confirmacao':p['digest']});self.assertEqual(self.a.pessoas()[0]['nome'],'Teste')
