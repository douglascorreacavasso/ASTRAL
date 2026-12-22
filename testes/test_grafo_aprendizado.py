"""Grafo de aprendizado do ASTRAL: frase e retorno ensinam; nada de nome ou nascimento vai para o grafo."""
import json, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'ASTRAL_PC'))
from astral.app_api import Astral


class GrafoTest(unittest.TestCase):
    def test_ensina_reabre_sugere_e_exporta(self):
        with tempfile.TemporaryDirectory() as d:
            a = Astral(d)
            a.acao_frase('B-1', True); a.acao_frase('B-1', True); a.acao_frase('B-2', False)
            a.a.gravar('sugestoes.json', [{'id': 's1', 'pessoa': 'p1', 'pessoa_nome': 'Fulana Secreta', 'objetivo': 'Entrevista', 'retorno': None, 'frases': [
                {'frase': 'x', 'camada': 'Hora planetária', 'controle': False}, {'frase': 'y', 'camada': 'Numerologia', 'controle': False},
                {'frase': 'z', 'camada': 'controle', 'controle': True}]}])
            a.acao_retorno('s1', ['sim', 'parcial', 'nao'])
            b = Astral(d)
            self.assertEqual([s['acao'] for s in b.uso.sugerir('leitura')], ['frase:B-1', 'frase:B-2'])
            self.assertEqual([(s['acao'], s['acertos']) for s in b.uso.sugerir('objetivo:Entrevista')], [('camada:Hora planetária', 1), ('controle', 0)])
            e = b.uso.exportar_mnemos()
            self.assertEqual({'project','task','schema_id','x','y','event_id','source'} - set(e[0]), set())
            self.assertNotIn('Secreta', json.dumps(e, ensure_ascii=False))


if __name__ == '__main__': unittest.main()
