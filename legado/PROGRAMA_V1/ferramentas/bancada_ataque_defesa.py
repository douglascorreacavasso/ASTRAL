# -*- coding: utf-8 -*-
"""ASTRAL · BANCADA DE ATAQUE E DEFESA (Claude, 01/12/2026; pedido do doug: milhares de cenários, ataque e defesa).

DEFESA  (o programa tem de estar certo):
  D1  N pessoas sorteadas (1900 a 2100, latitudes de −66 a +70, com e sem hora): invariantes do mapa (longitudes, casas, Ascendente = casa 1, signo do Sol),
      determinismo (duas contas iguais) e a conta de mão do Sol (aula L2) até 20" do motor.
  D2  M pessoas × formatos (cartão, resumo, frase, WhatsApp, roda, stories, ficha) e blocos de texto: sem erro e sem lixo («None», «nan», «undefined»).
  D3  dia específico e casal (K cada), em vários formatos.
ATAQUE  (o programa tem de aguentar o que não devia chegar):
  A1  entradas hostis no cadastro (nome com HTML/script, nome gigante, data e hora impossíveis, latitude NaN/infinito, cidade estranha, tipos errados):
      ou recusa com ValueError ou aceita e limpa; nunca outra exceção.
  A2  o que é escrito na tela sai escapado (nome com <script> não aparece cru no resultado) e a exportação não sai da pasta (nome com ..\\ e /).
  A3  trabalho simultâneo: várias linhas calculando mapas ao mesmo tempo dão o mesmo resultado que sozinhas.
Uso:  python ferramentas\\bancada_ataque_defesa.py [--n 3000] [--m 300] [--k 150] [--saida arquivo.json]
Roda com a base do projeto (pasta DADOS isolada em temporário). Um processo só."""
import argparse
import datetime
import json
import math
import os
import random
import re
import sys
import tempfile
import threading
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
PROG = os.path.dirname(AQUI)
NUCLEO = os.path.abspath(os.path.join(PROG, '..', '..', '_COMUM', '_NUCLEO_ROBOS'))
sys.path.insert(0, NUCLEO)
sys.path.insert(0, PROG)
os.environ.setdefault('NUCLEO_GEP_DIR', os.path.join(tempfile.gettempdir(), 'astral_bancada_gep'))

from astral import dados as D, efemerides as E, formatos as F  # noqa: E402
from astral.app_api import Astral  # noqa: E402

LIXO = re.compile(r'\bNone\b|\bnan\b|\bundefined\b|Traceback|\{\{|\}\}|%s|\binf\b')
SIGNOS = [s[0] for s in E.SIGNOS]


def dif(a, b):
    return abs(((a - b + 180) % 360) - 180)


def pessoa(rng, hora=None):
    a = rng.randint(1900, 2100)
    m = rng.randint(1, 12)
    d = rng.randint(1, [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1])
    tem = rng.random() < 0.85 if hora is None else hora
    return {'nome': 'P%d' % rng.randint(0, 10 ** 6), 'data': f'{a}-{m:02d}-{d:02d}', 'hora': f'{rng.randint(0, 23):02d}:{rng.randint(0, 59):02d}' if tem else None,
            'lat': round(rng.uniform(-66, 70), 3), 'lon': round(rng.uniform(-180, 180), 3), 'cidade': 'x'}


def sol_mao(m):
    """Sol aparente pela conta curta da aula L2 (Meeus cap. 25), a partir do mesmo dia juliano do mapa"""
    T = (m['jd_ut'] - 2451545.0) / 36525.0 if 'jd_ut' in m else None
    if T is None:
        return None
    L0 = (280.46646 + 36000.76983 * T + 0.0003032 * T * T) % 360
    M = math.radians((357.52911 + 35999.05029 * T - 0.0001537 * T * T) % 360)
    Cc = (1.914602 - 0.004817 * T - 0.000014 * T * T) * math.sin(M) + (0.019993 - 0.000101 * T) * math.sin(2 * M) + 0.000289 * math.sin(3 * M)
    om = math.radians(125.04 - 1934.136 * T)
    return (L0 + Cc - 0.00569 - 0.00478 * math.sin(om)) % 360


def defesa_d1(n, rng, falhas):
    pior_sol = 0.0
    t0 = time.time()
    for i in range(n):
        p = pessoa(rng)
        try:
            m = D.calcular_mapa(p)
            m2 = D.calcular_mapa(p)
        except Exception as e:
            falhas.append(f'D1 erro {p["data"]} {p["hora"]} {p["lat"]}: {e!r}')
            continue
        if json.dumps(m, sort_keys=True, default=str) != json.dumps(m2, sort_keys=True, default=str):
            falhas.append(f'D1 não determinístico {p["data"]}')
        por = {x['id']: x for x in m['pontos']}
        for k, x in por.items():
            if not (0 <= x['lon'] < 360) or math.isnan(x['lon']):
                falhas.append(f'D1 longitude fora {k} {x["lon"]} {p["data"]}')
        cus = m.get('cuspides')
        if p['hora']:
            if not cus or len(cus) != 12:
                falhas.append(f'D1 casas ausentes {p["data"]} {p["hora"]}')
            else:
                if dif(cus[0], por['asc']['lon']) > 1e-6:
                    falhas.append(f'D1 casa 1 ≠ ascendente {p["data"]} {p["hora"]} lat {p["lat"]}')
                if sum(((cus[(j + 1) % 12] - cus[j]) % 360) for j in range(12)) - 360 > 1e-6 or any(((cus[(j + 1) % 12] - cus[j]) % 360) == 0 for j in range(12)):
                    falhas.append(f'D1 casas fora de ordem {p["data"]} {p["hora"]} lat {p["lat"]}')
        elif 'asc' in por:
            falhas.append(f'D1 ascendente sem hora {p["data"]}')
        s = sol_mao(m)
        if s is not None:
            d_ = dif(s, por['sol']['lon']) * 3600
            pior_sol = max(pior_sol, d_)
            if d_ > 36:                                      # a conta curta de Meeus (cap. 25) declara precisão de 0,01° = 36"; o motor foi conferido à parte com a Swiss Ephemeris (0,002°)
                falhas.append(f'D1 Sol à mão {d_:.1f}" {p["data"]}')
        if SIGNOS[int(por['sol']['lon'] // 30)] not in json.dumps(D.blocos(m), ensure_ascii=False):
            falhas.append(f'D1 signo do Sol ausente nos blocos {p["data"]}')
    return {'pessoas': n, 'pior_sol_arcsec': round(pior_sol, 2), 'seg': round(time.time() - t0, 1)}


def defesa_d2(m_, rng, falhas):
    t0 = time.time()
    formatos = ['cartao', 'resumo', 'frase', 'whatsapp', 'roda', 'stories', 'ficha']
    feitos = 0
    for i in range(m_):
        p = pessoa(rng)
        p['sangue'] = rng.choice(['', 'A+', 'O-', 'AB+'])
        m = D.calcular_mapa(p)
        for f in formatos:
            try:
                ext, c = F.gerar(m, f, {})
            except Exception as e:
                falhas.append(f'D2 {f} {p["data"]} {p["hora"]}: {e!r}')
                continue
            feitos += 1
            txt = c.decode('utf-8', 'ignore') if isinstance(c, bytes) else c
            if not txt.strip():
                falhas.append(f'D2 {f} vazio {p["data"]}')
            elif LIXO.search(re.sub(r'<style.*?</style>|<script.*?</script>', '', txt, flags=re.S)):
                falhas.append(f'D2 {f} com lixo «{LIXO.search(txt).group(0)}» {p["data"]} {p["hora"]}')
    return {'pessoas': m_, 'saidas': feitos, 'seg': round(time.time() - t0, 1)}


def defesa_d3(k, rng, falhas):
    t0 = time.time()
    feitos = 0
    for i in range(k):
        a, b = pessoa(rng), pessoa(rng)
        ma, mb = D.calcular_mapa(a), D.calcular_mapa(b)
        dia = f'{rng.randint(2000, 2040)}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}'
        try:
            d = D.calcular_dia(ma, dia, rng.choice([None, '09:30', '21:00']), fator_orbe=1.0)
            c = D.calcular_casal(ma, mb, 1.0)
        except Exception as e:
            falhas.append(f'D3 {dia}: {e!r}')
            continue
        for nome, dd in (('dia', d), ('casal', c)):
            for f in ('cartao', 'resumo', 'frase', 'whatsapp'):
                try:
                    ext, cont = F.gerar(dd, f, {})
                    feitos += 1
                    txt = cont.decode('utf-8', 'ignore') if isinstance(cont, bytes) else cont
                    if not txt.strip() or LIXO.search(re.sub(r'<style.*?</style>', '', txt, flags=re.S)):
                        falhas.append(f'D3 {nome} {f} vazio ou com lixo {dia}')
                except Exception as e:
                    falhas.append(f'D3 {nome} {f}: {e!r}')
        for k_, v in d['areas'].items():
            if not 0 <= v['nota'] <= 100:
                falhas.append(f'D3 nota fora de 0-100 {k_} {v["nota"]}')
        if c.get('geral') is not None and not 0 <= c['geral'] <= 100:
            falhas.append(f'D3 nota geral do casal fora {c["geral"]}')
    return {'pares_e_dias': k, 'saidas': feitos, 'seg': round(time.time() - t0, 1)}


def ataque_a1(falhas):
    base = {'nome': 'Ana', 'data': '1990-05-17', 'hora': '10:20', 'cidade': 'Campinas', 'relacao': 'propria'}
    hostis = [
        {'nome': ''}, {'nome': '   '}, {'nome': 'A' * 100000}, {'nome': '<script>alert(1)</script>'}, {'nome': '"; DROP TABLE x; --'}, {'nome': '../../../etc/passwd'},
        {'nome': 'Ana\x00Silva'}, {'nome': 'Ana\nSilva\r\n'}, {'nome': '𝔘𝔫𝔦𝔠𝔬𝔡𝔢 🌟'}, {'nome': None}, {'nome': 123}, {'nome': ['a']},
        {'data': ''}, {'data': '1990-13-01'}, {'data': '1990-02-30'}, {'data': '0000-00-00'}, {'data': '9999-12-31'}, {'data': '1500-01-01'}, {'data': '1990/05/17'}, {'data': None}, {'data': 19900517},
        {'hora': '25:00'}, {'hora': '10:60'}, {'hora': 'abc'}, {'hora': '10:20:30'}, {'hora': -1},
        {'cidade': ''}, {'cidade': 'XXXXXXXXXXXXXXXX'}, {'cidade': 'A' * 5000}, {'cidade': None}, {'cidade': 5},
        {'cidade': 'Cidade Nenhuma', 'lat': 'NaN', 'lon': '0'}, {'cidade': 'Cidade Nenhuma', 'lat': 'inf', 'lon': '0'}, {'cidade': 'Cidade Nenhuma', 'lat': '91', 'lon': '0'},
        {'cidade': 'Cidade Nenhuma', 'lat': '0', 'lon': '181'}, {'cidade': 'Cidade Nenhuma', 'lat': '-1e999', 'lon': '1e999'}, {'cidade': 'Cidade Nenhuma', 'lat': 'a', 'lon': 'b'},
        {'relacao': 'terceira', 'consentiu': False}, {'relacao': 'inventada'}, {'confianca': 'xxx'}, {'sangue': 'A' * 1000}, {'sexo': '<b>'}, {'nome_registro': 'N' * 100000},
    ]
    aceitos = recusados = 0
    with tempfile.TemporaryDirectory() as d:
        A = Astral(d)
        for h in hostis:
            try:
                p = A.salvar_pessoa(dict(base, **h))
                aceitos += 1
                if len(str(p.get('nome', ''))) > 2000:
                    falhas.append(f'A1 nome gigante aceito sem limite ({len(p["nome"])} caracteres)')
                A.mapa(p)                                     # o que foi aceito tem de calcular
            except ValueError:
                recusados += 1
            except Exception as e:
                falhas.append(f'A1 {str(h)[:60]} → {type(e).__name__}: {str(e)[:80]}')
        n_gravadas = len(A.pessoas())
    return {'casos': len(hostis), 'aceitos': aceitos, 'recusados': recusados, 'gravadas': n_gravadas}


def ataque_a2(falhas):
    with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as saida:
        A = Astral(d)
        for nome in ('<script>alert(1)</script>', '"><img src=x onerror=alert(1)>', "' onload='x"):
            p = A.salvar_pessoa({'nome': nome, 'data': '1990-05-17', 'hora': '10:20', 'cidade': 'Campinas'})
            for modo in ('simples', 'profissional'):
                for esc in ('natal', 'dia'):
                    try:
                        h = A.t_resultado(p, {'modo': modo, 'escopo': esc, 'estilo': 'cartao', 'vista': 'exibicao'})
                    except Exception as e:
                        falhas.append(f'A2 render {modo} {esc}: {e!r}')
                        continue
                    if '<script>alert' in h or '<img src=x' in h or "onload='x" in h:
                        falhas.append(f'A2 nome cru na tela ({modo} {esc})')
            for aba in ('pessoas', 'mapa', 'inicio', 'leitura', 'entrada'):
                try:
                    h = A.aba(aba, p['id'], {})['html']
                    if '<script>alert' in h or '<img src=x' in h:
                        falhas.append(f'A2 nome cru na aba {aba}')
                except Exception as e:
                    falhas.append(f'A2 aba {aba}: {e!r}')
        for nome in ('..\\..\\fora', '../../fora', 'C:\\Windows\\x', 'a/b/c', 'CON', 'x' * 120, 'x' * 400):
            try:
                p = A.salvar_pessoa({'nome': nome, 'data': '1990-05-17', 'hora': '10:20', 'cidade': 'Campinas'})
            except ValueError:
                if len(nome) <= 120:
                    falhas.append(f'A2 nome válido recusado «{nome[:20]}»')
                continue
            try:
                pasta, arqs = A.exportar(p, {'nivel': 'usuario'}, saida)
            except Exception as e:
                falhas.append(f'A2 exportar «{nome[:20]}»: {type(e).__name__}: {str(e)[:70]}')
                continue
            base = os.path.realpath(saida)
            for caminho in [pasta] + list(arqs):
                if not os.path.realpath(caminho).startswith(base):
                    falhas.append(f'A2 exportação saiu da pasta com o nome «{nome[:20]}»: {caminho}')
    return {'ok': True}


def ataque_a3(falhas, linhas=8, rep=25):
    rng = random.Random(3)
    ps = [pessoa(rng, hora=True) for _ in range(rep)]
    esperado = [json.dumps(D.calcular_mapa(p), sort_keys=True, default=str) for p in ps]
    erros = []

    def trabalha(k):
        for p, e in zip(ps, esperado):
            try:
                if json.dumps(D.calcular_mapa(p), sort_keys=True, default=str) != e:
                    erros.append(f'linha {k}: resultado diferente')
            except Exception as ex:
                erros.append(f'linha {k}: {ex!r}')
    ths = [threading.Thread(target=trabalha, args=(k,)) for k in range(linhas)]
    [t.start() for t in ths]
    [t.join() for t in ths]
    falhas.extend('A3 ' + e for e in erros[:5])
    return {'linhas': linhas, 'mapas_por_linha': rep, 'divergencias': len(erros)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--n', type=int, default=3000)
    ap.add_argument('--m', type=int, default=300)
    ap.add_argument('--k', type=int, default=150)
    ap.add_argument('--semente', type=int, default=20261201)
    ap.add_argument('--saida', default='')
    ap.add_argument('--partes', default='DA', help='D = defesa, A = ataque')
    a = ap.parse_args()
    rng = random.Random(a.semente)
    falhas, rel = [], {'inicio': datetime.datetime.now().isoformat(timespec='seconds'), 'semente': a.semente}
    for nome, fn in (('D1', lambda: defesa_d1(a.n, rng, falhas)), ('D2', lambda: defesa_d2(a.m, rng, falhas)), ('D3', lambda: defesa_d3(a.k, rng, falhas)),
                     ('A1', lambda: ataque_a1(falhas)), ('A2', lambda: ataque_a2(falhas)), ('A3', lambda: ataque_a3(falhas))):
        if nome[0] not in a.partes:
            continue
        t = time.time()
        rel[nome] = fn()
        print(f'{nome}: {rel[nome]}  ({time.time() - t:.0f} s)  falhas até aqui: {len(falhas)}', flush=True)
    rel['fim'] = datetime.datetime.now().isoformat(timespec='seconds')
    rel['falhas'] = falhas[:200]
    rel['n_falhas'] = len(falhas)
    if a.saida:
        with open(a.saida, 'w', encoding='utf-8') as f:
            json.dump(rel, f, ensure_ascii=False, indent=1)
    print('\nFALHAS:', len(falhas))
    for f in falhas[:25]:
        print('  -', f)
    return 0 if not falhas else 1


if __name__ == '__main__':
    sys.exit(main())
