"""Deterministic regression, not an independent astronomical reference."""
import math, random, unittest, sys, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ASTRAL_PC'))
from astral import efemerides as e
from astral.laboratorio_v3 import dist,calc
class Audit(unittest.TestCase):
 def test_10000_angular_cases(self):
  rng=random.Random(450)
  for _ in range(10000):
   a,b,r=[rng.uniform(-720,720) for i in range(3)]
   d=dist(a,b)
   self.assertTrue(0<=d<=180)
   self.assertAlmostEqual(d,dist(b,a),places=9)
   self.assertAlmostEqual(d,dist(a+r,b+r),places=9)
 def test_1000_harmonics(self):
  rng=random.Random(451)
  for _ in range(1000):
   a,b=rng.uniform(0,360),rng.uniform(0,360); n=rng.randint(1,360)
   out=calc({'pontos':[{'id':'a','lon':a},{'id':'b','lon':b}]},n)
   self.assertAlmostEqual(out['harmonico']['a'],a*n%360)
   self.assertAlmostEqual(dist(out['pontos_medios'][0]['graus'],a),dist(a,b)/2,places=9)
   json.dumps(out,allow_nan=False)
 def test_300_ephemerides(self):
  rng=random.Random(452)
  for _ in range(300):
   jd=rng.uniform(2415021,2469807)
   p=e.posicoes(jd); self.assertEqual(p,e._posicoes_sem_cache(jd))
   self.assertTrue(all(0<=v[0]<360 and math.isfinite(v[1]) for v in p.values()))
 def test_900_houses(self):
  rng=random.Random(453)
  for _ in range(300):
   jd=rng.uniform(2415021,2469807); lat=rng.uniform(-89,89); lon=rng.uniform(-180,180)
   for mode in ('placidus','igual','signo'):
    h=e.casas(jd,lat,lon,mode); self.assertEqual(h,e._casas_sem_cache(jd,lat,lon,mode)); self.assertEqual(len(h['cuspides']),12)
    self.assertTrue(all(0<=x<360 for x in h['cuspides']))
