import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ASTRAL_PC'))
from astral import api_web
from astral.laboratorio_v33 import despachar, familia, temporal, sensibilidade
class Test(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.a=api_web.criar(self.tmp.name)
  self.p=self.a.salvar_pessoa(dict(nome='Teste A',data='1990-01-01',hora='00:10',cidade='Curitiba',id='A'))
  self.q=self.a.salvar_pessoa(dict(nome='Teste B',data='1960-06-01',hora='12:00',cidade='Curitiba',id='B'))
 def runop(self,t,**kw): return api_web._despachar(self.a,'/api/astral/acao',dict(acao='laboratorio_v33',tipo=t,ids=['A','B'],**kw))
 def test_tempo(self):
  r=self.runop('tempo',inicio='2026-12-09',dias=3)['M02']; self.assertEqual(len(r['amostras']),3)
  for x in r['amostras']: self.assertEqual(x['total'],len(x['aspectos'])); self.assertTrue(all(0<=a['orbe']<=2 for a in x['aspectos']))
 def test_hora(self):
  r=self.runop('hora',minutos=30)['M12_M29']['cenarios']; self.assertEqual(r[0]['data'],'1989-12-31'); self.assertEqual(r[0]['hora'],'23:40');self.assertTrue(all(v==0 for v in r[1]['deslocamentos'].values()))
 def test_familia(self): self.assertEqual(len(self.runop('familia')['M04']['pares']),1)
 def test_diario(self):
  def op(**d): return api_web._despachar(self.a,'/api/astral/acao',dict(acao='diario_v33',**d))
  r=op(op='adicionar',pessoa='A',data='2020-01-01',texto='Evento fictício')['eventos']; self.assertEqual(len(r),1); self.assertEqual(len(self.runop('eventos')['M21']),1); self.assertEqual(op(op='excluir',id=r[0]['id'])['eventos'],[])
  op(op='adicionar',pessoa='A',data='2020-01-01',texto='Outro'); self.a.apagar_pessoa('A'); self.assertEqual(op()['eventos'],[])
 def test_invalidos(self):
  for kw in [dict(inicio='2026-12-09',dias=32),dict(inicio='1800-01-01',dias=1),dict(inicio='2050-12-31',dias=2)]:
   with self.assertRaises(ValueError): self.runop('tempo',**kw)
  with self.assertRaises(ValueError): self.runop('hora',minutos=0)
 def test_geometria(self):
  for i in range(1000):
   a={'pontos':[{'id':'sol','lon':i%360}]}; b={'pontos':[{'id':'sol','lon':(i+3)%360}]}; self.assertAlmostEqual(familia([a,b])['pares'][0]['conjuncoes_mesmo_ponto'][0]['orbe'],3)
if __name__=='__main__': unittest.main(verbosity=2)
