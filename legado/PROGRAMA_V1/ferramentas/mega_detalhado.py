# -*- coding: utf-8 -*-
"""ASTRAL · MAPA DETALHADO de cada sorteio da Mega, em números, para o MCR/SUTIL (pedido do doug, 22/11; feito em 29/11).
Uma linha por concurso (20:00 de Brasília), só leitura dos arquivos locais. Colunas (todas números):
  - cada corpo (sol..plu, nó): longitude, velocidade, signo 0–11, grau no signo, retrógrado 0/1, dignidade (+2 domicílio,
    +1 exaltação, -1 exílio, -2 queda, 0 nada);
  - aspecto ENTRE os corpos do céu do sorteio, para cada par: 0 nada, 1 conjunção, 2 sextil, 3 quadratura, 4 trígono, 5 oposição;
  - contagem de cada aspecto do céu sobre o mapa da Mega (11/03/1996);
  - Lua: fase (ângulo), mansão (nakshatra sideral Lahiri, 1–27), tithi (1–30);
  - BaZi do dia: tronco 1–10 e ramo 1–12; tronco e ramo do ano e do mês;
  - Tzolkin maia (correlação GMT 584283): tom 1–13 e selo 1–20;
  - Tarô do Sol (arcano maior 0–21 pelo decanato), dia universal e dia/ano pessoal da Mega.
AVISO: leitura simbólica, não previsão. A estatística fica com o MCR, sempre comparada com Megas sorteadas ao acaso.
Uso: python ferramentas\\mega_detalhado.py <saida.csv> [--inicio N] [--fim N]"""
import csv, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(AQUI, '..'))
from astral import efemerides as E, dados as D, coisas as C, tradicoes as T, alvo as AL

CORPOS = ('sol', 'lua', 'mer', 'ven', 'mar', 'jup', 'sat', 'ura', 'net', 'plu', 'nod')
# dignidades tradicionais (signo 0 = Áries)
DOM = {'sol': [4], 'lua': [3], 'mer': [2, 5], 'ven': [1, 6], 'mar': [0, 7], 'jup': [8, 11], 'sat': [9, 10]}
EXA = {'sol': 0, 'lua': 1, 'mer': 5, 'ven': 11, 'mar': 9, 'jup': 3, 'sat': 6}
ASPS = [(0, 8, 1), (60, 5, 2), (90, 7, 3), (120, 7, 4), (180, 8, 5)]
TRONCOS = '甲乙丙丁戊己庚辛壬癸'; RAMOS = '子丑寅卯辰巳午未申酉戌亥'


def dignidade(c, s):
    if c in DOM and s in DOM[c]: return 2
    if c in EXA and s == EXA[c]: return 1
    if c in DOM and (s + 6) % 12 in DOM[c]: return -1
    if c in EXA and s == (EXA[c] + 6) % 12: return -2
    return 0


def aspecto(a, b):
    d = abs((a - b + 180) % 360 - 180)
    for ang, orbe, cod in ASPS:
        if abs(d - ang) <= orbe: return cod
    return 0


def lahiri(jd):
    return 23.85 + (jd - 2451545.0) / 365.25 * 50.29 / 3600   # aproximação suficiente para a mansão (13°20')


def main():
    saida = sys.argv[1]
    ini = int(sys.argv[sys.argv.index('--inicio') + 1]) if '--inicio' in sys.argv else None
    fim = int(sys.argv[sys.argv.index('--fim') + 1]) if '--fim' in sys.argv else None
    mapa = C.mapa_mega()
    pares = [(a, b) for i, a in enumerate(CORPOS) for b in CORPOS[i + 1:]]
    cab = ['concurso']
    for c in CORPOS:
        cab += [f'{c}_lon', f'{c}_vel', f'{c}_signo', f'{c}_grau', f'{c}_retro', f'{c}_dign']
    cab += [f'asp_{a}_{b}' for a, b in pares] + [f'natal_{n}' for n in ('conj', 'sext', 'quad', 'trig', 'opos', 'total')]
    cab += ['lua_fase', 'lua_mansao', 'tithi', 'dia_tronco', 'dia_ramo', 'mes_tronco', 'mes_ramo', 'ano_tronco', 'ano_ramo',
            'tzolkin_tom', 'tzolkin_selo', 'taro_sol', 'dia_universal', 'dia_pessoal_mega', 'ano_pessoal_mega']
    n = 0
    with open(saida, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, delimiter=';'); w.writerow(cab)
        for conc, data in C.sorteios():
            if (ini and conc < ini) or (fim and conc > fim): continue
            a, m, d = [int(x) for x in data.split('-')]
            fu = AL._fuso_pessoa(mapa['pessoa'], a, m, d, 20.0); jd = D._jd(a, m, d, 20.0, fu)
            pos = E.posicoes(jd); r = [conc]
            for c in CORPOS:
                lon, vel = pos[c]; s = int(lon // 30)
                r += [round(lon, 3), round(vel, 4), s, round(lon % 30, 2), int(vel < 0 and c not in ('sol', 'lua')), dignidade(c, s)]
            r += [aspecto(pos[x][0], pos[y][0]) for x, y in pares]
            its, _ = AL._transitos(mapa, jd, fu, com_janela=False)
            gl = [x.get('glifo', '') for x in its]
            r += [sum(g == '☌' for g in gl), sum(g == '⚹' for g in gl), sum(g == '□' for g in gl), sum(g == '△' for g in gl),
                  sum(g == '☍' for g in gl), len(its)]
            fase = (pos['lua'][0] - pos['sol'][0]) % 360
            sid = (pos['lua'][0] - lahiri(jd)) % 360
            bz = T.bazi(data, '20:00')['pilares']
            jdn = T._jdn(a, m, d); k = jdn - 584283
            carta = T.carta_de(pos['sol'][0])['maior']
            try:
                arc = ['O Louco', 'O Mago', 'A Sacerdotisa', 'A Imperatriz', 'O Imperador', 'O Hierofante', 'Os Enamorados', 'O Carro',
                       'A Força', 'O Eremita', 'A Roda da Fortuna', 'A Justiça', 'O Enforcado', 'A Morte', 'A Temperança', 'O Diabo',
                       'A Torre', 'A Estrela', 'A Lua', 'O Sol', 'O Julgamento', 'O Mundo']
                taro = next(i for i, nmx in enumerate(arc) if carta.startswith(nmx))
            except StopIteration:
                taro = -1
            nm = T.numerologia(C.MEGA['nome_registro'], C.MEGA['data'], __import__('datetime').date(a, m, d))
            ap = nm['ano_pessoal']['valor'] if isinstance(nm.get('ano_pessoal'), dict) else nm.get('ano_pessoal')
            r += [round(fase, 1), int(sid // (360 / 27)) + 1, int(fase // 12) + 1,
                  TRONCOS.index(bz['dia']['tronco']) + 1, RAMOS.index(bz['dia']['ramo']) + 1,
                  TRONCOS.index(bz['mes']['tronco']) + 1, RAMOS.index(bz['mes']['ramo']) + 1,
                  TRONCOS.index(bz['ano']['tronco']) + 1, RAMOS.index(bz['ano']['ramo']) + 1,
                  (k + 3) % 13 + 1, (k + 19) % 20 + 1, taro,
                  T.reduz(sum(int(c) for c in data.replace('-', ''))), nm['dia_pessoal']['valor'], ap]
            w.writerow(r); n += 1
    print(n, 'sorteios,', len(cab), 'colunas ->', saida)


if __name__ == '__main__':
    main()
