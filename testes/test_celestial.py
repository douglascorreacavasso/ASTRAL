"""Regressoes do cartao celestial: entradas ficticias, motor real."""
import pathlib
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "ASTRAL_PC"))
from astral import cidades as C, dados as D, formatos as F, casal_cruzado as CC
from astral.app_api import Astral

NS = "{http://www.w3.org/2000/svg}"

def sample(name="Pessoa Teste A", date="1990-01-01", hour="10:20"):
    loc=C.localizar("Curitiba - PR")
    return dict(nome=name,data=date,hora=hour,cidade=loc["rotulo"],lat=loc["lat"],lon=loc["lon"],zona=loc["zona"])

class TestCelestial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a=D.calcular_mapa(sample("Pessoa A & <script>"))
        cls.b=D.calcular_mapa(sample("Pessoa B", "1993-03-22", "13:10"))

    def check_svg(self, m):
        ext, s=F.gerar(m, "celestial_svg")
        self.assertEqual(ext,"svg")
        root=ET.fromstring(s)
        self.assertEqual(root.attrib["viewBox"],"0 0 1800 1250")
        self.assertGreater(len(list(root.iter(NS+"svg"))),1)
        self.assertNotIn("<script>",s)
        return s

    def test_registro(self):
        for k in ("celestial", "celestial_svg"):
            self.assertIn(k,F.formatos_do_nivel("usuario"))
            self.assertEqual(F.nivel_de(k),"usuario")
        for k in ("cartao","roda","ficha","relatorio","pdf"):
            self.assertIn(k,F.REGISTRO)

    def test_natal_dynamic(self):
        s=self.check_svg(self.a)
        self.assertIn("Pessoa A &amp; &lt;script&gt;",s)
        for p in self.a["pontos"]:
            self.assertIn(p["signo_nome"],s)
        self.assertIn("RODA NATIVA ASTRAL",s)
        self.assertNotIn("sinastria por temas",s)
        ext,h=F.gerar(self.a,"celestial")
        self.assertEqual(ext,"html")
        self.assertIn(s,h)
        self.assertNotIn("https://",h)

    def test_casal_respects_orbe(self):
        for fator in (.72,1.26):
            m=D.calcular_casal(self.a,self.b,fator)
            self.assertEqual(m["fator_orbe"],fator)
            a=CC.analise(self.a,self.b,fator)
            s=self.check_svg(m)
            self.assertIn("Pessoa B",s)
            self.assertIn(f'>{a["geral"]}</text>',s)
            for tema in a["temas"].values():
                self.assertIn(tema["nome"],s)
                self.assertIn(f'>{tema["nota"]}</text>',s)
            self.assertIn(f'{m["geral"]}/100',s)

    def test_sem_hora_and_dia(self):
        a=D.calcular_mapa(sample(hour=None))
        s=self.check_svg(a)
        self.assertIn("Sem hora conhecida",s)
        self.assertIn("n\u00e3o calculado",s)
        self.assertIn("Tr\u00e2nsitos",self.check_svg(D.calcular_dia(self.a,"2026-12-27","15:00")))

    def test_exportar_real(self):
        with tempfile.TemporaryDirectory() as d:
            base=pathlib.Path(d)
            A=Astral(str(base/"dados"))
            a=A.salvar_pessoa(sample())
            b=A.salvar_pessoa(sample("Pessoa Teste B","1993-03-22","13:10"))
            for modo in ("natal","casal"):
                _,arqs=A.exportar(a,{"modo":modo,"outra":b["id"],"nivel":"usuario"},str(base/"saida"))
                arqs=[pathlib.Path(x) for x in arqs]
                cel=[p for p in arqs if "__celestial" in p.name]
                self.assertEqual(len(cel),2)
                self.assertEqual({p.suffix for p in cel},{".html",".svg"})
                self.assertTrue(all(p.exists() and p.stat().st_size>10000 for p in cel))
                ET.parse(next(p for p in cel if p.suffix==".svg"))

if __name__=="__main__": unittest.main(verbosity=2)
