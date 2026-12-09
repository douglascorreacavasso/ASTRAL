import unittest, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ASTRAL_PC'))
from astral import efemerides as e
class Cache(unittest.TestCase):
 def setUp(self): e.limpar_cache_calculo()
 def test_positions(self):
  jd=2451545.0
  expected=e._posicoes_sem_cache(jd); self.assertEqual(e.posicoes(jd),expected); e.posicoes(jd).clear(); self.assertEqual(e.posicoes(jd),expected); self.assertEqual(e.estatisticas_cache_calculo()['posicoes']['hits'],2)
 def test_houses(self):
  args=(2451545.0,-25.4,-49.2)
  for mode in ('placidus','igual','signo'):
   expected=e._casas_sem_cache(*args,mode); self.assertEqual(e.casas(*args,mode),expected); e.casas(*args,mode)['cuspides'].clear(); self.assertEqual(e.casas(*args,mode),expected)
 def test_bound(self):
  for i in range(300): e.casas(2451545.0+i,-25.4,-49.2,'igual')
  self.assertEqual(e.estatisticas_cache_calculo()['casas']['currsize'],256); e.limpar_cache_calculo(); self.assertEqual(e.estatisticas_cache_calculo()['casas']['currsize'],0)
 def test_exact_keys(self):
  e.casas(2451545.0,0,0); e.casas(2451545.00001,0,0); self.assertEqual(e.estatisticas_cache_calculo()['casas']['misses'],2)
