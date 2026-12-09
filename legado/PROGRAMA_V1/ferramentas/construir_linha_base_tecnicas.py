# -*- coding: utf-8 -*-
"""ASTRAL · linha de base do cruzamento de técnicas (Claude, 07/12/2026).
Calcula as técnicas para mapas de CONTROLE (datas, horas e lugares sorteados) e guarda, para cada casa e cada planeta, quantas técnicas
apontaram para ele em cada mapa. A tela usa isso para dizer se uma convergência é rara (percentil ≥ 95) ou se quase todo mapa teria.
Uso: python ferramentas\construir_linha_base_tecnicas.py [n_com_hora] [n_sem_hora]   (semente fixa: o resultado se repete)"""
import datetime, json, os, random, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(AQUI))
from astral import dados as D, tecnicas as TC

n1 = int(sys.argv[1]) if len(sys.argv) > 1 else 300
n2 = int(sys.argv[2]) if len(sys.argv) > 2 else 150
rnd = random.Random(20261207)
hoje = datetime.date(2026, 12, 7)
saida = {"criado": hoje.isoformat(), "metodo": "mapas de controle sorteados (1940–2015, Brasil), sem família", "com_hora": {}, "sem_hora": {}}
for chave, n, com in (("com_hora", n1, True), ("sem_hora", n2, False)):
    casas = {str(h): [] for h in range(1, 13)}
    plan = {}
    for i in range(n):
        d = datetime.date(1940, 1, 1) + datetime.timedelta(days=rnd.randrange(0, 365 * 75))
        p = {"nome": f"controle {i}", "data": d.isoformat(), "hora": f"{rnd.randrange(24):02d}:{rnd.randrange(60):02d}" if com else "",
             "lat": round(rnd.uniform(-32, -2), 3), "lon": round(rnd.uniform(-60, -35), 3), "fuso": -3.0}
        m = D.calcular_mapa(p)
        r = TC.calcular(m, hoje=hoje)
        pc = {str(x["alvo"]): x["n_tecnicas"] for x in r["cruzamento"]["por_casa"]}
        for h in casas:
            casas[h].append(pc.get(h, 0))
        pp = {x["alvo"]: x["n_tecnicas"] for x in r["cruzamento"]["por_planeta"]}
        for k in set(plan) | set(pp):
            plan.setdefault(k, [0] * i).append(pp.get(k, 0))
        for k in plan:
            if len(plan[k]) < i + 1:
                plan[k].append(0)
        if i % 50 == 0:
            print(chave, i, flush=True)
    saida[chave] = {"casa": casas, "planeta": plan, "n": n}
arq = os.path.join(os.path.dirname(AQUI), "astral", "linha_base_tecnicas.json")
json.dump(saida, open(arq, "w", encoding="utf-8"), ensure_ascii=False)
print("ok", arq)
