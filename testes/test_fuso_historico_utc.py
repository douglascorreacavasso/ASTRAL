import pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'ASTRAL_PC'))
from astral import efemerides as E
class FusoHistorico(unittest.TestCase):
    def test_utc_next_date(self):
        s=E.fuso_historico_texto('America/Sao_Paulo',2000,1,1,23.5)
        self.assertIn('Hora universal: 01:30 (02/01/2000)',s)
    def test_utc_previous_date(self):
        s=E.fuso_historico_texto('Europe/Lisbon',2019,7,2,.5)
        self.assertIn('Hora universal: 23:30 (01/07/2019)',s)
    def test_dst_gap_explicit(self):
        s=E.fuso_historico_texto('America/Sao_Paulo',2018,11,4,.5)
        self.assertIn('Hora universal estimada',s);self.assertNotIn('horário de verão VIGENTE',s);self.assertIn('não existiu',s)
    def test_dst_fold_preserved(self):
        s=E.fuso_historico_texto('America/Sao_Paulo',2019,2,16,23.5)
        self.assertIn('UTC −03:00',s);self.assertIn('02:30 (17/02/2019)',s);self.assertIn('duas vezes',s)
    def test_offset_minute_carry(self):
        self.assertEqual(E._fmt_off(-3.9999),'UTC −04:00')
        self.assertEqual(E._fmt_off(5.75),'UTC +05:45')
    def test_utc_rounded_carry(self):
        s=E.fuso_historico_texto('America/Sao_Paulo',2020,1,1,20.99999)
        self.assertIn('00:00 (02/01/2020)',s)
    def test_old_seconds(self):
        s=E._fmt_off(-3.1-20/3600)
        self.assertEqual(s,'UTC −03:06:20')
    def test_unknown_zone(self):
        self.assertEqual(E.fuso_historico_texto('not/real',2020,1,1,12),'')
if __name__=='__main__':unittest.main()
