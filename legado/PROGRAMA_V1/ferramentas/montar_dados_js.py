# -*- coding: utf-8 -*-
"""ASTRAL V2 (Claude, 02/12/2026): converte os 3 JSON locais (efemérides, fusos, municípios do IBGE) em arquivos .js
para o motor em JavaScript (programa do PC em web/v2 e versão de celular). Roda uma vez; o programa nunca baixa nada."""
import json, os
AQUI = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(AQUI, '..', 'astral')
DEST = os.path.join(AQUI, '..', 'web', 'v2', 'nucleo')
def ler(n):
    with open(os.path.join(A, n), encoding='utf-8') as f: return json.load(f)
ef, fu, mu = ler('efem_tabelas.json'), ler('fusos_brasil.json'), ler('municipios_br.json')
zonas = sorted({c[4] for c in mu['cidades']})
cid = [[c[0], c[1], round(c[2], 4), round(c[3], 4), zonas.index(c[4])] for c in mu['cidades']]
saidas = {
  'dados_efem.js': 'window.ASTRAL_EFEM=' + json.dumps({k: ef[k] for k in ('vsop', 'lua_lr', 'lua_b', 'plutao')}, separators=(',', ':')) + ';\n',
  'dados_fusos.js': 'window.ASTRAL_FUSOS=' + json.dumps(fu, ensure_ascii=False, separators=(',', ':')) + ';\n',
  'dados_cidades.js': 'window.ASTRAL_CIDADES=' + json.dumps({'fonte': mu['fonte'], 'zonas': zonas, 'c': cid}, ensure_ascii=False, separators=(',', ':')) + ';\n',
}
for n, t in saidas.items():
    with open(os.path.join(DEST, n), 'w', encoding='utf-8') as f:
        f.write('// gerado por ferramentas/montar_dados_js.py (ASTRAL V2, 02/12/2026); não editar à mão\n' + t)
    print(n, len(t))
