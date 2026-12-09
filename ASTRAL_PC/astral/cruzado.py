# -*- coding: utf-8 -*-
"""ASTRAL · MAPA CRUZADO (Claude, 20/11/2026): junta cinco tradições — ocidental (trânsitos do mapa cronológico), védica (Vimshottari dasha),
chinesa (ano e mês contra o BaZi), numerologia (ano e mês pessoal) e Tarô (arcano do ano/mês pessoal) — e mostra, para cada área e período,
onde elas CONCORDAM e onde DISCORDAM. Cada voto é +1 (favorece), 0 (neutro) ou −1 (pede cuidado), sempre com o motivo escrito.
Leitura simbólica: concordância entre tradições não é prova de nada; serve para refletir."""
import datetime
from . import ano as AN
from . import oriente as OR
from . import tradicoes as TR
from . import efemerides as E

TRADICOES = ["Ocidental", "Védica", "Chinesa", "Numerologia", "Tarô"]
MAPA_NUM = {"Dinheiro": "Finanças", "Saúde e energia": "Saúde", "Comunicação": "Viagens", "Família": "Amor", "Trabalho": "Trabalho", "Amor": "Amor",
            "Decisões": "Decisões", "Viagens": "Viagens"}
NUM_NEG = {7: {"Finanças": -0.5}, 4: {"Viagens": -0.5}, 9: {"Amor": -0.4}, 5: {"Finanças": -0.3}}
TARO_AREA = {"O Mago (I)": {"Trabalho": 1, "Decisões": 1}, "A Sacerdotisa (II)": {"Decisões": 0.5, "Saúde": 0.5}, "A Imperatriz (III)": {"Amor": 1, "Finanças": 0.7},
             "O Imperador (IV)": {"Trabalho": 1, "Finanças": 0.5, "Viagens": -0.3}, "O Hierofante (V)": {"Decisões": 0.6, "Trabalho": 0.5},
             "Os Enamorados (VI)": {"Amor": 1, "Decisões": -0.4}, "O Carro (VII)": {"Viagens": 1, "Trabalho": 0.7}, "A Força (VIII)": {"Saúde": 1, "Finanças": 0.5},
             "O Eremita (IX)": {"Decisões": 0.6, "Amor": -0.5}, "A Justiça (XI)": {"Decisões": 1, "Finanças": 0.3}, "O Louco (0)": {"Viagens": 1, "Finanças": -0.6},
             "O Mundo (XXI)": {"Viagens": 0.7, "Trabalho": 0.7}}
ARCANO = {1: "O Mago (I)", 2: "A Sacerdotisa (II)", 3: "A Imperatriz (III)", 4: "O Imperador (IV)", 5: "O Hierofante (V)", 6: "Os Enamorados (VI)",
          7: "O Carro (VII)", 8: "A Força (VIII)", 9: "O Eremita (IX)", 11: "A Justiça (XI)", 22: "O Louco (0)", 33: "O Mundo (XXI)"}


def _sinal(v, lim=0.25):
    return 1 if v >= lim else (-1 if v <= -lim else 0)


def _num(valor, area):
    v = 0.0
    for a in TR.NUM_AREAS.get(valor, ()):
        if MAPA_NUM.get(a) == area:
            v += 0.8
    return v + NUM_NEG.get(valor, {}).get(area, 0.0)


def _chines(ch, area, rel_mes=None):
    v, mot = 0.0, []
    for r in ch["relacoes"]:
        if r["pilar"] in ("dia", "ano") and r["tom"]:
            if r["tom"] < 0 and area in ("Decisões", "Viagens", "Saúde"):
                v += r["tom"] * 0.6
                mot.append(f"{r['relacao']} com o pilar do {r['pilar']}")
            if r["tom"] > 0 and area in ("Amor", "Finanças"):
                v += r["tom"] * 0.6
                mot.append(f"{r['relacao']} com o pilar do {r['pilar']}")
    rel = ch["elemento_relacao"]
    if "apoia" in rel and area in ("Finanças", "Trabalho", "Saúde"):
        v += 0.5
    elif "pressão" in rel and area in ("Trabalho", "Saúde"):
        v -= 0.5
    elif "domínio" in rel and area in ("Finanças", "Decisões"):
        v += 0.4
    elif "dê energia" in rel and area == "Saúde":
        v -= 0.4
    mot.append(f"ano {ch['pilar']} ({ch['elemento']}, {ch['animal']}): {rel}")
    if rel_mes:
        txt, tom = rel_mes
        if tom:
            v += 0.4 * tom
            mot.append(f"mês: {txt}")
    return v, "; ".join(mot[:3])


def cruzado(mapa, cron=None, inicio=None):
    inicio = inicio or datetime.date.today()
    cron = cron or AN.cronologico(mapa, inicio)
    pe = mapa["pessoa"]
    ved = OR.vedico(mapa)
    nome = pe.get("nome_registro") or pe["nome"]
    bz = TR.bazi(pe["data"], pe.get("hora"), pe["lon"], mapa["fuso_usado"])
    ramo_dia = [x[0] for x in TR.RAMOS].index(bz["pilares"]["dia"]["ramo"])
    periodos = [("Próximos 12 meses", inicio, inicio + datetime.timedelta(days=364), None)]
    for m in list(cron["areas"]["Amor"]["meses"]):
        a, b = [int(x) for x in m.split("-")]
        periodos.append((f"{b:02d}/{a}", datetime.date(a, b, 1), (datetime.date(a, b, 1) + datetime.timedelta(days=32)).replace(day=1) - datetime.timedelta(days=1), m))
    saida = []
    for rot, d0, d1, mes in periodos:
        meio = d0 + (d1 - d0) / 2
        meio_dt = datetime.datetime.combine(meio, datetime.time(12))
        md, ad = OR.dasha_em(ved, meio_dt)
        n = TR.numerologia(nome, pe["data"], meio)
        nv = n["mes_pessoal"]["valor"] if mes else n["ano_pessoal"]["valor"]
        carta = ARCANO.get(nv, ARCANO.get(TR.reduz(nv, False), "O Mundo (XXI)"))
        ch = OR.ano_chines_pessoa(mapa, OR._ano_li_chun(meio.isoformat()))
        rel_mes = None
        if mes:
            jd = E.jd_de(meio.year, meio.month, meio.day, 15.0)
            sol = E._lon_corpo("sol", E.jd_tt(jd))
            ramo_mes = (2 + int(((sol - 315) % 360) // 30)) % 12
            rel_mes = OR.relacao_ramos(ramo_mes, ramo_dia)
        linhas = []
        for area in AN.AREAS_ANO:
            sc = cron["areas"][area]
            v_oc = (sum(sc["meses"].values()) / len(sc["meses"]) if not mes else sc["meses"].get(mes, 50)) - 50
            oc = (v_oc / 6.0, f"nota média {50 + v_oc:.0f}" + (f"; melhor janela: {sc['melhores'][0]['apontamento']}" if not mes and sc["melhores"] else ""))
            vv = 0.0
            for senhor, peso in ((md["senhor"] if md else None, 0.6), (ad["senhor"] if ad else None, 0.4)):
                if senhor:
                    vv += OR.BENEFICO[senhor] * peso * (1.0 if area in OR.KARAKA[senhor] else 0.3)
            ve = (vv * 1.6, f"mahadasha de {md['senhor'] if md else '?'}, antardasha de {ad['senhor'] if ad else '?'}")
            cv, cm = _chines(ch, area, rel_mes)
            nu = (_num(nv, area), f"{'mês' if mes else 'ano'} pessoal {nv} ({TR.TEMA_NUM.get(nv, '')})")
            ta = (TARO_AREA.get(carta, {}).get(area, 0.0), f"{carta} (arcano do {'mês' if mes else 'ano'} pessoal)")
            votos = {"Ocidental": oc, "Védica": ve, "Chinesa": (cv, cm), "Numerologia": nu, "Tarô": ta}
            sinais = {k: _sinal(v) for k, (v, _) in votos.items()}
            pos = sum(1 for s in sinais.values() if s > 0)
            neg = sum(1 for s in sinais.values() if s < 0)
            if pos >= 3 and neg == 0:
                veredito = "concordam: favorável"
            elif neg >= 3 and pos == 0:
                veredito = "concordam: pede cuidado"
            elif pos and neg:
                veredito = f"discordam ({pos} a favor, {neg} contra)"
            else:
                veredito = "pouco sinal (maioria neutra)"
            linhas.append({"area": area, "votos": {k: {"sinal": sinais[k], "valor": round(v, 2), "motivo": m} for k, (v, m) in votos.items()},
                           "a_favor": pos, "contra": neg, "veredito": veredito})
        saida.append({"periodo": rot, "ini": d0.isoformat(), "fim": d1.isoformat(), "linhas": linhas})
    return {"periodos": saida, "vedico": ved, "aviso": "Leitura simbólica: tradições concordarem não é prova; use para refletir, não para decidir sozinho."}
