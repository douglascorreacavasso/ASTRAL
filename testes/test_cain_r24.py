"""CAIN ASTRAL integration regression: no real profile, no external access."""
import sys,unittest,tempfile,sqlite3
from pathlib import Path
from contextlib import closing
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"ASTRAL_PC"))
from astral.cain_study import dispatch, make_challenge, question
from astral import exercicios
from unittest.mock import patch
import random,json
class CainStudy(unittest.TestCase):
 def test_positive_negative_isolation(self):
  with tempfile.TemporaryDirectory() as d:
   propose={"op":"propose","focus":"tempo"}
   A=dispatch(d,"qa-a",propose)
   self.assertEqual(len(A["alternatives"]),3)
   self.assertLessEqual(A["used"],120)
   self.assertEqual(A["graph_stats"]["eventos"],0)
   f={"op":"feedback","id":A["id"],"choice":A["alternatives"][0]["id"],"useful":True}
   with self.assertRaises(ValueError):dispatch(d,"qa-b",f)
   self.assertTrue(dispatch(d,"qa-a",f)["ok"])
   with self.assertRaises(ValueError):dispatch(d,"qa-a",f)
   self.assertTrue(dispatch(d,"qa-a",dict(f,choice=A["alternatives"][1]["id"],useful=False))["ok"])
   self.assertEqual(dispatch(d,"qa-a",propose)["graph_stats"]["eventos"],6)
   self.assertEqual(dispatch(d,"qa-b",propose)["graph_stats"]["eventos"],0)
   with closing(sqlite3.connect(Path(d)/"cain-r24/astral-studies.sqlite")) as db:self.assertEqual(db.execute("pragma integrity_check").fetchone(),("ok",))
 def test_challenge_generation_and_native_fallback(self):
  with tempfile.TemporaryDirectory() as d:
   A=dispatch(d,"qa-a",{"op":"propose","focus":"tempo"})
   f={"op":"challenge","id":A["id"],"choice":A["alternatives"][0]["id"]}
   x=dispatch(d,"qa-a",f);y=dispatch(d,"qa-a",f)
   self.assertNotEqual(x["questions"],y["questions"])
   self.assertTrue(all("correta" not in q for q in x["questions"]))
   with closing(sqlite3.connect(Path(d)/"cain-r24/astral-studies.sqlite")) as db:
    seed=db.execute("select seed from challenges where id=?",(x["id"],)).fetchone()[0]
   qs=make_challenge(A["alternatives"][0],seed)
   answers=[q["correta"] for q in qs]
   with self.assertRaises(ValueError):dispatch(d,"qa-b",{"op":"answer","challenge":x["id"],"answers":answers})
   self.assertEqual(dispatch(d,"qa-a",{"op":"answer","challenge":x["id"],"answers":answers})["score"],3)
   with self.assertRaises(ValueError):dispatch(d,"qa-a",{"op":"answer","challenge":x["id"],"answers":answers})
   # deterministic forced-negative fixture, normal loop exhausts 40 valid attempts.
   class Host(exercicios.ExerciciosMixin):
    cain_base=d
    def _ex(self):return {"alunos":{}}
   host=Host()
   original=exercicios.montar
   c=[0]
   def fail_then_recover(token):
    c[0]+=1
    if c[0]<=40:raise ValueError("synthetic exhausted known candidates")
    return original(token)
   with patch("astral.exercicios.montar",side_effect=fail_then_recover):
    q=host.ex_proximo("qa-a",semente=22)
    self.assertEqual(q["origem"],"cain_r24_fallback")
    self.assertGreater(c[0],40)
    self.assertIn("token",q)
   with patch("astral.exercicios.montar",side_effect=ValueError("synthetic exhaustion")):
    with self.assertRaises(ValueError):host.ex_proximo("qa-a",tipo="grau",semente=22)
   self.assertNotIn("origem",host.ex_proximo("qa-a",semente=19))
if __name__=="__main__":unittest.main()
