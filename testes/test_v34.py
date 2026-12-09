import unittest, sys, tempfile, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ASTRAL_PC'))
from astral import api_web
from astral.laboratorio_v34 import rede
class Test34(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.a=api_web.criar(self.tmp.name);self.p=self.a.salvar_pessoa(dict(nome='Teste Fictício',data='1990-01-01',hora='12:00',cidade='Curitiba',id='A'))
 def op(self,t,**kw): return api_web._despachar(self.a,'/api/astral/acao',dict(acao='laboratorio_v34',pessoa='A',tipo=t,**kw))
 def test_tradicoes(self):
  r=self.op('tradicoes',inicio='2026-12-09');self.assertEqual(set(r),{'M01','M09','M17','M18'});json.dumps(r,allow_nan=False);self.assertTrue(r['M01']['comparacao'])
 def test_ciclos(self):
  r=self.op('ciclos',inicio='2026-01-01',dias=30,passo=2);self.assertEqual(len(r['M07']['amostras']),15);self.assertTrue(all(abs(x['autocorrelacao'])<=1 for x in r['M22']['autocorrelacoes']))
 def test_alternativo(self):
  r=self.op('alternativo',inicio='1990-01-01',hora='12:00');self.assertTrue(all(v==0 for v in r['M13']['deslocamentos'].values()));self.assertEqual(self.a.pessoa('A')['data'],'1990-01-01')
 def test_rede(self):
  for i in range(360):
   m={'pontos':[{'id':'sol','lon':i},{'id':'lua','lon':(i+90)%360}]};r=rede(m);self.assertEqual(len(r['arestas']),2);self.assertTrue(all(len(x['cadeia'])<=2 for x in r['cadeias'].values()))
 def test_backup(self):
  r=self.op('backup');self.assertEqual(r['arquivos']['pessoas.json'][0]['id'],'A');json.dumps(r,allow_nan=False)
 def test_limites(self):
  with self.assertRaises(ValueError):self.op('ciclos',inicio='2050-12-31',dias=2,passo=1)
  with self.assertRaises(ValueError):self.op('ciclos',inicio='2026-01-01',dias=731,passo=1)
if __name__=='__main__':unittest.main()
