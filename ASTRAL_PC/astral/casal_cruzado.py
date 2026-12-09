# -*- coding: utf-8 -*-
"""ASTRAL · CRUZAMENTO DE MAPAS DO CASAL (pedido do doug, 06/12/2026): pontos fortes, onde brigam, se combinam e os melhores períodos do ano a dois.
Claude (infraestrutura). Pesquisa feita antes: PESQUISA_SINASTRIA_CASAL_06DEZ.md (na pasta do projeto ASTRAL).

O que o programa faz, em ordem:
  1. SINASTRIA: todos os aspectos entre os planetas de um mapa e os do outro (a mesma conta de aspectos do resto do programa, com o orbe de sempre).
     Cada aspecto cai num TEMA (atração, emoção, comunicação, compromisso, valores, conflito e poder, crescimento) com um PESO que sai da tabela PESOS abaixo,
     escrita aqui à vista (a pesquisa mostrou que cada escola pesa de um jeito e que não há consenso; esta tabela é transparente e pode ser ajustada).
     contribuição = peso × força do aspecto (1 − orbe/folga) × tom (+ harmônico, − tenso). A nota de cada tema vai de 0 a 100 e 50 é o meio.
  2. COMPOSTO e DAVISON: o composto é o ponto médio de cada planeta (arco menor); o Davison é o céu num instante real, a data e a hora médias dos dois nascimentos
     (por isso aceita trânsitos, como a literatura aponta). O Davison aqui usa só as posições dos planetas.
  3. O ANO A DOIS: dia a dia, os trânsitos de Júpiter, Vênus, Saturno, Marte, Plutão e Urano sobre os planetas pessoais de CADA UM e sobre o Davison dos dois.
     A nota do dia é a média das três (cada um e a relação), puxada para baixo se um dos três está mal; a curva é suavizada em 7 dias.
     Bons períodos e períodos de cuidado saem da curva e vêm com os aspectos que os causam. Retrogradações de Vênus, Mercúrio e Marte aparecem à parte.
  4. SE COMBINAM: um resumo por temas, com a ressalva honesta de que estudos com milhões de casamentos não acharam efeito da compatibilidade de signos no casamento
     nem no divórcio. O resultado é um retrato simbólico para conversar, não uma previsão."""
import datetime
import math

from . import dados as D
from . import efemerides as E

PLANETAS = ["sol", "lua", "mer", "ven", "mar", "jup", "sat", "ura", "net", "plu"]
NOMES = D.NOMES
TEMAS = [("atracao", "Atração e afeto"), ("emocao", "Emoção e acolhimento"), ("comunicacao", "Conversa e entendimento"), ("compromisso", "Compromisso e estabilidade"),
         ("valores", "Valores e dinheiro"), ("conflito", "Energia, poder e conflito"), ("crescimento", "Crescimento juntos")]
TEMA_NOME = dict(TEMAS)

# (par de pontos) -> (tema, peso). Um aspecto entre pontos que não estão aqui não entra na nota (continua na lista de aspectos).
PESOS = {
    frozenset(["sol", "lua"]): ("emocao", 3.0), frozenset(["lua"]): ("emocao", 2.5),                 # Lua com Lua
    frozenset(["sol"]): ("crescimento", 2.0),                                                          # Sol com Sol
    frozenset(["sol", "ven"]): ("atracao", 2.5), frozenset(["ven", "mar"]): ("atracao", 3.0), frozenset(["lua", "ven"]): ("emocao", 2.5),
    frozenset(["sol", "mar"]): ("atracao", 1.5), frozenset(["lua", "mar"]): ("conflito", 2.0),
    frozenset(["mer"]): ("comunicacao", 2.5), frozenset(["sol", "mer"]): ("comunicacao", 1.5), frozenset(["lua", "mer"]): ("comunicacao", 2.0), frozenset(["ven", "mer"]): ("comunicacao", 1.5),
    frozenset(["mer", "sat"]): ("comunicacao", 1.5), frozenset(["mer", "mar"]): ("conflito", 1.5),
    frozenset(["sol", "sat"]): ("compromisso", 2.5), frozenset(["lua", "sat"]): ("compromisso", 2.5), frozenset(["ven", "sat"]): ("compromisso", 2.5), frozenset(["asc", "sat"]): ("compromisso", 1.5),
    frozenset(["ven"]): ("valores", 2.0), frozenset(["ven", "jup"]): ("valores", 2.0), frozenset(["sol", "jup"]): ("crescimento", 2.0), frozenset(["lua", "jup"]): ("crescimento", 2.0),
    frozenset(["mar"]): ("conflito", 2.5), frozenset(["mar", "plu"]): ("conflito", 2.0), frozenset(["mar", "sat"]): ("conflito", 3.0),
    frozenset(["sol", "plu"]): ("conflito", 2.0), frozenset(["lua", "plu"]): ("conflito", 2.0), frozenset(["ven", "plu"]): ("atracao", 2.0),
    frozenset(["sol", "ura"]): ("conflito", 1.5), frozenset(["lua", "ura"]): ("conflito", 1.5), frozenset(["ven", "ura"]): ("atracao", 1.5),
    frozenset(["asc", "sol"]): ("atracao", 1.5), frozenset(["asc", "lua"]): ("emocao", 1.5), frozenset(["asc", "ven"]): ("atracao", 1.5),
}

FRASES = {   # (par, 'suave' | 'tenso') -> frase curta, sem sentenciar
    (frozenset(["sol", "lua"]), "suave"): "o jeito de ser de um acolhe o lado emocional do outro",
    (frozenset(["sol", "lua"]), "tenso"): "o jeito de ser de um nem sempre combina com o que o outro precisa sentir",
    (frozenset(["lua"]), "suave"): "as emoções dos dois se entendem sem muita explicação",
    (frozenset(["lua"]), "tenso"): "ritmos emocionais diferentes: um quer conversar quando o outro quer silêncio",
    (frozenset(["sol"]), "suave"): "as duas vontades caminham na mesma direção",
    (frozenset(["sol"]), "tenso"): "as duas vontades disputam espaço",
    (frozenset(["sol", "ven"]), "suave"): "carinho e admiração fáceis",
    (frozenset(["sol", "ven"]), "tenso"): "o que um valoriza nem sempre é o que o outro oferece",
    (frozenset(["ven", "mar"]), "suave"): "atração e desejo que se encontram",
    (frozenset(["ven", "mar"]), "tenso"): "desejo forte, com risco de cobrança ou de ciúme",
    (frozenset(["lua", "ven"]), "suave"): "ternura e afeto que fluem",
    (frozenset(["lua", "ven"]), "tenso"): "o carinho é dado de um jeito que o outro nem sempre reconhece",
    (frozenset(["mer"]), "suave"): "conversam fácil e se entendem rápido",
    (frozenset(["mer"]), "tenso"): "falam a mesma coisa de jeitos que se desencontram",
    (frozenset(["sol", "mer"]), "suave"): "um escuta e entende bem o que o outro diz",
    (frozenset(["sol", "mer"]), "tenso"): "mal-entendidos na hora de explicar o que pensam",
    (frozenset(["lua", "mer"]), "suave"): "conseguem falar do que sentem",
    (frozenset(["lua", "mer"]), "tenso"): "dificuldade de pôr os sentimentos em palavras",
    (frozenset(["sol", "sat"]), "suave"): "um dá firmeza e segurança ao outro",
    (frozenset(["sol", "sat"]), "tenso"): "um pode sentir o outro como cobrança ou freio",
    (frozenset(["lua", "sat"]), "suave"): "confiança que se constrói com o tempo",
    (frozenset(["lua", "sat"]), "tenso"): "frieza ou medo de se abrir; o carinho demora a aparecer",
    (frozenset(["ven", "sat"]), "suave"): "lealdade e compromisso estáveis",
    (frozenset(["ven", "sat"]), "tenso"): "o afeto vem com peso, dever ou distância",
    (frozenset(["mar", "sat"]), "suave"): "disciplina para fazer as coisas juntos",
    (frozenset(["mar", "sat"]), "tenso"): "um empurra e o outro trava: frustração e impaciência",
    (frozenset(["mar"]), "suave"): "energia e iniciativa na mesma direção",
    (frozenset(["mar"]), "tenso"): "as duas iniciativas se chocam: brigas por quem decide",
    (frozenset(["lua", "mar"]), "suave"): "um move o outro com coragem",
    (frozenset(["lua", "mar"]), "tenso"): "um se irrita com o que o outro sente; discussões rápidas",
    (frozenset(["mar", "plu"]), "tenso"): "intensidade e disputa de poder",
    (frozenset(["sol", "jup"]), "suave"): "um faz o outro crescer e acreditar mais em si",
    (frozenset(["lua", "jup"]), "suave"): "generosidade e otimismo juntos",
    (frozenset(["ven", "jup"]), "suave"): "prazer em compartilhar e gastar bem juntos",
}
GENERICA = {"suave": "{a} de {pa} e {b} de {pb} se ajudam em {tema}", "tenso": "{a} de {pa} e {b} de {pb} pedem cuidado em {tema}"}

COMO_LIDAR = {
    "atracao": "Falem do que cada um deseja e espere o outro responder antes de cobrar.", "emocao": "Combinem um sinal para quando um precisar de colo e outro de espaço.",
    "comunicacao": "Repitam com as próprias palavras o que ouviram antes de responder.", "compromisso": "Definam juntos o que cada um espera do futuro, sem pressão de prazo.",
    "valores": "Conversem sobre dinheiro e valores com números na mesa, não só com sentimento.", "conflito": "Escolham um horário para discutir, nunca no calor da hora, e um limite do que não se diz.",
    "crescimento": "Planejem uma coisa nova juntos por trimestre.",
}


CINCO = ("conj", "opos", "quad", "trig", "sext")


def _asp(a, b, fator=1.0):
    return D._asp(a, b, fator, CINCO)


def tom_efetivo(x):
    """+ harmônico, − tenso. A conjunção depende dos planetas (como em calcular_casal)."""
    if x["tipo"] != "conj":
        return float(x["tom"])
    return -0.4 if ({x["a"], x["b"]} & {"sat", "plu", "mar"} and not {x["a"], x["b"]} & {"ven", "jup"}) else 0.9


def _nota(soma, escala=4.0):
    return int(round(50 + 50 * math.tanh(soma / escala)))


def _frase(a, b, tom, tema, nA, nB):
    par = frozenset([a, b])
    k = "suave" if tom > 0 else "tenso"
    if (par, k) in FRASES:
        return FRASES[(par, k)]
    return GENERICA[k].format(a=NOMES[a], b=NOMES[b], pa=nA, pb=nB, tema=TEMA_NOME[tema].lower())


# ------------------------------------------------------------------ 1. sinastria por temas
def analise(mA, mB, fator=1.0):
    nA, nB = mA["pessoa"]["nome"], mB["pessoa"]["nome"]
    asp = D.aspectos_entre(mA["pontos"], mB["pontos"], fator=fator, so=("conj", "opos", "quad", "trig", "sext"))
    itens = []
    for x in asp:
        par = frozenset([x["a"], x["b"]])
        pw = PESOS.get(par)
        tom = tom_efetivo(x)
        if pw:
            tema, peso = pw
            contrib = peso * x["forca"] * tom
        else:
            tema, peso, contrib = None, 0.0, 0.0
        itens.append({"a": x["a"], "b": x["b"], "de_a": nA, "de_b": nB, "tipo": x["tipo"], "glifo": x["glifo"], "nome": x["nome"], "orbe": x["orbe"], "forca": x["forca"], "tom": tom,
                      "tema": tema, "peso": peso, "contrib": round(contrib, 4),
                      "texto": _frase(x["a"], x["b"], tom, tema, nA, nB) if tema else "", "rotulo": "harmonioso" if tom > 0.2 else "desafiador" if tom < -0.2 else "neutro"})
    soma = {k: 0.0 for k, _ in TEMAS}
    for i in itens:
        if i["tema"]:
            soma[i["tema"]] += i["contrib"]
    temas = {k: {"nome": n, "nota": _nota(soma[k]), "soma": round(soma[k], 3), "n": sum(1 for i in itens if i["tema"] == k)} for k, n in TEMAS}
    pesos_t = {"atracao": 1.0, "emocao": 1.2, "comunicacao": 1.0, "compromisso": 1.0, "valores": 0.8, "conflito": 1.2, "crescimento": 0.8}
    geral = sum(pesos_t[k] * temas[k]["nota"] for k in temas) / sum(pesos_t.values())
    com = [i for i in itens if i["tema"] and i["contrib"] > 0]
    sem = [i for i in itens if i["tema"] and i["contrib"] < 0]
    fortes = sorted(com, key=lambda i: -i["contrib"])[:6]
    atritos = sorted(sem, key=lambda i: i["contrib"])[:6]
    for i in atritos:
        i["como_lidar"] = COMO_LIDAR[i["tema"]]
    ordem = sorted(temas.items(), key=lambda kv: -kv[1]["nota"])
    return {"A": nA, "B": nB, "itens": itens, "temas": temas, "geral": int(round(geral)), "fortes": fortes, "atritos": atritos,
            "mais_afinado": ordem[0][1]["nome"], "mais_trabalho": ordem[-1][1]["nome"],
            "rotulo": rotulo_geral(int(round(geral))), "composto": composto(mA, mB), "davison": davison(mA, mB)}


def rotulo_geral(n):
    return ("muita afinidade simbólica" if n >= 68 else "afinidade com pontos de atenção" if n >= 56 else "equilibrado: ajudas e atritos em medida parecida" if n >= 44
            else "relação que pede trabalho consciente")


def _meio(a, b):
    m = (a + b) / 2.0
    return (m + 180) % 360 if abs(a - b) > 180 else m % 360


def composto(mA, mB):
    out = {}
    for k in ("sol", "lua", "mer", "ven", "mar"):
        la = next(p for p in mA["pontos"] if p["id"] == k)["lon"]
        lb = next(p for p in mB["pontos"] if p["id"] == k)["lon"]
        lon = _meio(la, lb)
        out[k] = {"lon": round(lon, 3), "signo": E.SIGNOS[int(lon // 30)][0]}
    return out


def davison(mA, mB):
    """o céu no instante médio dos dois nascimentos (posições dos planetas)"""
    jd = (float(mA["jd_ut"]) + float(mB["jd_ut"])) / 2.0
    pos = E.posicoes(jd)
    return {"jd_ut": round(jd, 5), "planetas": {k: {"lon": round(pos[k][0], 3), "signo": E.SIGNOS[int(pos[k][0] // 30)][0]} for k in ("sol", "lua", "mer", "ven", "mar")}}


# ------------------------------------------------------------------ 3. o ano a dois
VALENCIA = {   # planeta em trânsito -> aspecto -> valência (+ ajuda, − pesa)
    "jup": {"conj": 1.0, "trig": 1.0, "sext": 0.8, "quad": 0.3, "opos": 0.4},
    "ven": {"conj": 0.8, "trig": 0.7, "sext": 0.6, "quad": -0.1, "opos": 0.0},
    "sat": {"conj": -0.8, "quad": -1.0, "opos": -0.9, "trig": 0.3, "sext": 0.2},
    "mar": {"conj": -0.5, "quad": -0.8, "opos": -0.7, "trig": 0.3, "sext": 0.3},
    "plu": {"conj": -0.8, "quad": -0.8, "opos": -0.8, "trig": 0.2, "sext": 0.1},
    "ura": {"conj": -0.5, "quad": -0.6, "opos": -0.6, "trig": 0.2, "sext": 0.2},
}
ALVOS = {"sol": 1.0, "lua": 1.0, "ven": 1.0, "mar": 0.6, "asc": 0.7}
FATOR_TRANSITO = 0.45         # orbe de trânsito: 45% do orbe de mapa (conjunção 3,6°)
LIM_BOM_MIN, LIM_CUIDADO_MAX = 55, 45        # os limites de cada ano também olham a própria curva (quartis), para sempre haver o melhor e o pior do ano


def _jd_meio_dia(d):
    return D._jd(d.year, d.month, d.day, 12.0, 0.0)


def _contribs(pos, alvos_lon, quem):
    """alvos_lon: {id: longitude natal}. devolve [(valor, planeta_transito, alvo, tipo, orbe)]"""
    out = []
    for t in VALENCIA:
        lt = pos[t][0]
        for a, ln in alvos_lon.items():
            r = _asp(lt, ln, FATOR_TRANSITO * (1.25 if a in ("sol", "lua") else 1.0))
            if not r:
                continue
            k, o, lim = r
            if k not in VALENCIA[t]:
                continue
            forca = max(0.0, 1 - o / lim)
            out.append((VALENCIA[t][k] * forca * ALVOS.get(a, 0.6), t, a, k, o, quem))
    return out


def _alvos_pessoa(m):
    return {p["id"]: p["lon"] for p in m["pontos"] if p["id"] in ALVOS}


def ano_a_dois(mA, mB, inicio=None, dias=365):
    inicio = inicio or datetime.date.today()
    nA, nB = mA["pessoa"]["nome"], mB["pessoa"]["nome"]
    dv = davison(mA, mB)
    pos_d = E.posicoes(dv["jd_ut"])
    alvos = {"A": _alvos_pessoa(mA), "B": _alvos_pessoa(mB), "R": {k: pos_d[k][0] for k in ("sol", "lua", "ven", "mar")}}
    quem_nome = {"A": nA, "B": nB, "R": "a relação (Davison)"}
    dia = []
    retro = {"ven": [], "mer": [], "mar": []}
    for i in range(dias):
        d = inicio + datetime.timedelta(days=i)
        pos = E.posicoes(_jd_meio_dia(d))
        ev = {q: _contribs(pos, alvos[q], q) for q in ("A", "B", "R")}
        nota = {q: _nota(sum(c[0] for c in ev[q]), 2.2) for q in ev}
        dia.append({"d": d, "nota": nota, "ev": ev})
        for k in retro:
            retro[k].append(pos[k][1] < 0)
    # nota do dia: média das três, puxada para baixo pelo pior
    bruta = [0.8 * (x["nota"]["A"] + x["nota"]["B"] + x["nota"]["R"]) / 3 + 0.2 * min(x["nota"].values()) for x in dia]
    suave = []
    for i in range(len(bruta)):
        j0, j1 = max(0, i - 3), min(len(bruta), i + 4)
        suave.append(sum(bruta[j0:j1]) / (j1 - j0))
    curva = [{"data": x["d"].isoformat(), "nota": round(s, 1), "A": x["nota"]["A"], "B": x["nota"]["B"], "R": x["nota"]["R"]} for x, s in zip(dia, suave)]

    def janelas(teste, minimo=5):
        out, ini = [], None
        for i, s in enumerate(suave + [50.0]):
            if teste(s) and ini is None:
                ini = i
            elif not teste(s) and ini is not None:
                if i - ini >= minimo:
                    out.append((ini, i - 1))
                ini = None
        return out

    def descrever(ini, fim, sinal):
        agg = {}
        for x in dia[ini:fim + 1]:
            for q, lst in x["ev"].items():
                for v, t, a, k, o, _ in lst:
                    if (v > 0) != (sinal > 0) or abs(v) < 0.05:
                        continue
                    key = (t, a, k, q)
                    g = agg.setdefault(key, {"soma": 0.0, "melhor_o": 99, "dia": x["d"]})
                    g["soma"] += abs(v)
                    if o < g["melhor_o"]:
                        g["melhor_o"], g["dia"] = o, x["d"]
        top = sorted(agg.items(), key=lambda kv: -kv[1]["soma"])[:3]
        return [{"planeta": NOMES[t], "alvo": NOMES[a], "de": quem_nome[q], "aspecto": D.NOME_ASP[k], "exato": g["dia"].isoformat(), "orbe_min": round(g["melhor_o"], 2)} for (t, a, k, q), g in top]

    def montar(lista, sinal):
        res = []
        for ini, fim in lista:
            seg = suave[ini:fim + 1]
            res.append({"de": dia[ini]["d"].isoformat(), "ate": dia[fim]["d"].isoformat(), "dias": fim - ini + 1, "nota_media": round(sum(seg) / len(seg), 1),
                        "pico": round(max(seg) if sinal > 0 else min(seg), 1), "motivos": descrever(ini, fim, sinal)})
        res.sort(key=lambda w: -(w["nota_media"] - 50) * (1 if sinal > 0 else -1) * math.sqrt(w["dias"]))
        return res
    ordenada = sorted(suave)
    lim_bom = max(LIM_BOM_MIN, ordenada[int(len(ordenada) * 0.75)])
    lim_cuidado = min(LIM_CUIDADO_MAX, ordenada[int(len(ordenada) * 0.25)])
    bons, cuidado = montar(janelas(lambda s: s >= lim_bom), +1), montar(janelas(lambda s: s <= lim_cuidado), -1)
    meses = {}
    for c in curva:
        meses.setdefault(c["data"][:7], []).append(c["nota"])
    meses = [{"mes": k, "nota": round(sum(v) / len(v), 1)} for k, v in sorted(meses.items())]

    def periodos(flags):
        out, ini = [], None
        for i, f in enumerate(flags + [False]):
            if f and ini is None:
                ini = i
            elif not f and ini is not None:
                out.append({"de": dia[ini]["d"].isoformat(), "ate": dia[i - 1]["d"].isoformat()})
                ini = None
        return out
    return {"inicio": inicio.isoformat(), "dias": dias, "curva": curva, "meses": meses, "bons": bons, "cuidado": cuidado,
            "retrogradacoes": {"Vênus": periodos(retro["ven"]), "Mercúrio": periodos(retro["mer"]), "Marte": periodos(retro["mar"])},
            "davison": dv, "limites": {"bom": round(lim_bom, 1), "cuidado": round(lim_cuidado, 1)},
            "aviso": "Retrato simbólico dos trânsitos sobre os dois mapas e sobre o céu médio dos dois nascimentos; não é previsão."}
