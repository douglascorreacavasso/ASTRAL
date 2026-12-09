# -*- coding: utf-8 -*-
"""ASTRAL V2 (Claude, 02/12/2026): confere o motor JS (web/v2/nucleo/efem.js) contra o motor Python (astral/efemerides.py,
já conferido com a Swiss Ephemeris). Precisa do Node. Uso: python ferramentas/conferir_motor_js.py"""
import json, os, random, subprocess, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); RAIZ = os.path.join(AQUI, '..')
sys.path.insert(0, RAIZ)
from astral import efemerides as E
random.seed(7)
casos = [(1995, 4, 8, 21.0, -25.3044, -49.0551)] + [(random.randint(1900, 2049), random.randint(1, 12), random.randint(1, 28), random.random() * 24,
          random.uniform(-33, 5), random.uniform(-73, -35)) for _ in range(120)]
py = []
for a, m, d, h, la, lo in casos:
    jd = E.jd_de(a, m, d, h); p = E.posicoes(jd); c = E.casas(jd, la, lo)
    py.append({k: v[0] for k, v in p.items()} | {'asc': c['asc'], 'mc': c['mc'], 'c2': c['cuspides'][1], 'c11': c['cuspides'][10]})
nuc = os.path.join(RAIZ, 'web', 'v2', 'nucleo').replace(chr(92), '/')
js = "global.window=global;" + "".join(f"require('{nuc}/{n}');" for n in ('dados_efem.js', 'dados_fusos.js', 'efem.js')) + f"""
const casos={json.dumps(casos)};const out=casos.map(([a,m,d,h,la,lo])=>{{const jd=Efem.jdDe(a,m,d,h);const p=Efem.posicoes(jd);const c=Efem.casas(jd,la,lo);
const r={{}};for(const k in p)r[k]=p[k][0];r.asc=c.asc;r.mc=c.mc;r.c2=c.cuspides[1];r.c11=c.cuspides[10];return r;}});
console.log(JSON.stringify(out));"""
res = json.loads(subprocess.run(['node', '-e', js], capture_output=True, text=True, check=True).stdout)
pior = {}
for a, b in zip(py, res):
    for k in a:
        d = abs(((a[k] - b[k] + 180) % 360) - 180); pior[k] = max(pior.get(k, 0), d)
print('maior diferença JS × Python (graus) em', len(casos), 'mapas:')
for k, v in pior.items(): print(f'  {k:4s} {v:.2e}')
print('Douglas (08/04/1995 18:00 UTC-3):', {k: round(v, 4) for k, v in res[0].items()})
sys.exit(0 if max(pior.values()) < 1e-6 else 1)
