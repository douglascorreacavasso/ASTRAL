# -*- coding: utf-8 -*-
"""ASTRAL · Dia e hora para um compromisso (tela 08 do desenho). Busca em 3 passos (dia → hora → 10 min), só com as camadas do objetivo.
Cada camada devolve o que pesou e o efeito (soma de efeitos = nota). Pesos iniciais abaixo; só mudam depois de 20 retornos (ver retorno.py).
Regras eletivas e fontes: PESQUISA.md (Kerykeion · eletiva; Cafe Astrology · Lua fora de curso; horas caldeias)."""
import datetime
import math
from . import dados as D
from . import efemerides as E
from . import tradicoes as TR

CALDEIA = ["Saturno", "Júpiter", "Marte", "Sol", "Vênus", "Mercúrio", "Lua"]
REGENTE_DIA = {0: "Lua", 1: "Marte", 2: "Mercúrio", 3: "Júpiter", 4: "Vênus", 5: "Saturno", 6: "Sol"}  # segunda=0
NOME_PLANETA_ID = {"Sol": "sol", "Lua": "lua", "Mercúrio": "mer", "Vênus": "ven", "Marte": "mar", "Júpiter": "jup", "Saturno": "sat"}
OBJETIVOS = ["Profissão", "Dinheiro", "Amor", "Saúde", "Viagem", "Assinar contrato", "Mudança de casa"]
# efeito da hora planetária por objetivo (planeta da hora → efeito)
HORA_EFEITO = {
    "Profissão": {"Sol": .10, "Júpiter": .08, "Vênus": .05, "Mercúrio": .04, "Lua": 0, "Marte": -.02, "Saturno": -.05},
    "Dinheiro": {"Júpiter": .10, "Vênus": .07, "Sol": .05, "Mercúrio": .05, "Lua": 0, "Marte": -.04, "Saturno": -.04},
    "Amor": {"Vênus": .10, "Lua": .06, "Júpiter": .06, "Sol": .03, "Mercúrio": .02, "Marte": -.02, "Saturno": -.07},
    "Saúde": {"Sol": .08, "Júpiter": .06, "Lua": .04, "Vênus": .03, "Mercúrio": .02, "Marte": -.03, "Saturno": -.05},
    "Viagem": {"Mercúrio": .08, "Júpiter": .08, "Lua": .04, "Sol": .04, "Vênus": .03, "Marte": -.04, "Saturno": -.06},
    "Assinar contrato": {"Mercúrio": .10, "Júpiter": .07, "Sol": .05, "Vênus": .04, "Lua": 0, "Marte": -.05, "Saturno": -.03},
    "Mudança de casa": {"Lua": .07, "Júpiter": .07, "Vênus": .05, "Sol": .03, "Mercúrio": .02, "Marte": -.04, "Saturno": -.02},
}
CAMADAS = ["Trânsito pessoal", "Lua do momento", "Hora planetária", "Mercúrio pós-retrógrado", "Fase da Lua", "Numerologia", "Feng Shui", "Ano chinês"]
PESO_BASE = {"Trânsito pessoal": 1.0, "Lua do momento": 1.0, "Hora planetária": 1.0, "Mercúrio pós-retrógrado": 1.0, "Fase da Lua": 1.0, "Numerologia": 0.2,
             "Feng Shui": 0.0, "Ano chinês": 0.0}
PLANETAS_OBJ = {"Profissão": ("sol", "sat", "jup", "mc"), "Dinheiro": ("jup", "ven", "sat"), "Amor": ("ven", "mar", "lua"), "Saúde": ("sol", "mar", "lua"),
                "Viagem": ("jup", "mer", "ura"), "Assinar contrato": ("mer", "sat", "jup"), "Mudança de casa": ("lua", "sat", "jup")}


def _jd_local(dia, minutos, fuso):
    a, m, d = [int(x) for x in dia.split("-")]
    h = minutos / 60.0 - fuso
    return E.jd_de(a, m, d, 0.0) + h / 24.0


def _alt_sol(jd, lat, lon):
    sol = E._lon_corpo("sol", E.jd_tt(jd))      # 06/12: só o Sol (antes: os 12 corpos x 3 instantes por chute da busca; 40x mais lento, mesmo valor)
    eps = math.radians(23.4392911)
    ra = math.atan2(math.sin(math.radians(sol)) * math.cos(eps), math.cos(math.radians(sol)))
    dec = math.asin(math.sin(eps) * math.sin(math.radians(sol)))
    h = math.radians(E.tempo_sideral(jd, lon)) - ra
    return math.degrees(math.asin(math.sin(math.radians(lat)) * math.sin(dec) + math.cos(math.radians(lat)) * math.cos(dec) * math.cos(h)))


def meio_dia_solar(lon, fuso):
    """minuto do relógio local em que o Sol passa no meridiano (sem a equação do tempo, ±16 min)."""
    return 720.0 - (lon / 15.0 - fuso) * 60.0


def nascer_por(dia, lat, lon, fuso, polar=False):
    """(nascer, pôr) em minutos locais (altura do Sol −0,833°).
    V5 (21/11): a busca agora é em volta do meio-dia SOLAR do lugar (antes: fixa entre 3h e 21h, o que falhava no verão de latitudes altas,
    p. ex. Reykjavik nasce 2h55). Sem nascer ou sem pôr (noite ou dia polar) devolve horas iguais a partir das 6h solares; com polar=True
    devolve também True nesse caso."""
    f = lambda m: _alt_sol(_jd_local(dia, m, fuso), lat, lon) + 0.833
    meio = meio_dia_solar(lon, fuso)
    def raiz(a, b):
        fa = f(a)
        if (fa > 0) == (f(b) > 0):
            return None
        for _ in range(30):
            c = (a + b) / 2
            if (f(c) > 0) == (fa > 0):
                a = c
            else:
                b = c
        return (a + b) / 2
    n, p = raiz(meio - 720, meio), raiz(meio, meio + 720)
    sem_sol = n is None or p is None
    if sem_sol:
        n, p = meio - 360, meio + 360
    return (n, p, sem_sol) if polar else (n, p)


def horas_planetarias(dia, lat, lon, fuso):
    nasc, por, sem_sol = nascer_por(dia, lat, lon, fuso, polar=True)
    d = datetime.date.fromisoformat(dia)
    reg = REGENTE_DIA[d.weekday()]
    i0 = CALDEIA.index(reg)
    # a sequência de horas segue a ordem caldeia decrescente a partir do regente do dia (Saturno→Júpiter→Marte→Sol→Vênus→Mercúrio→Lua)
    horas = []
    dur_d = (por - nasc) / 12.0
    # V2 (19/11): a noite vai até o nascer do Sol do DIA SEGUINTE (antes era uma aproximação)
    prox_nasc = nascer_por((d + datetime.timedelta(days=1)).isoformat(), lat, lon, fuso)[0] + 1440
    dur_n = (prox_nasc - por) / 12.0
    aviso = "o Sol não nasce ou não se põe neste dia (latitude polar): usei horas iguais a partir das 6h solares" if sem_sol else ""
    for k in range(24):
        planeta = CALDEIA[(i0 + k) % 7]
        ini = nasc + k * dur_d if k < 12 else por + (k - 12) * dur_n
        fim = ini + (dur_d if k < 12 else dur_n)
        horas.append({"planeta": planeta, "ini": ini, "fim": fim, **({"aviso": aviso} if aviso else {})})
    return horas, nasc, por


_HP_CACHE = {}


def hora_planetaria_em(dia, minutos, lat, lon, fuso):
    """Hora planetária no minuto local dado. V2 (19/11): antes do nascer do Sol ainda vale a NOITE do dia anterior
    (regida pela sequência do dia anterior); antes, o programa devolvia por engano a 1ª hora do dia."""
    m = minutos % 1440
    chave = (dia, round(lat, 3), round(lon, 3), fuso)
    if chave not in _HP_CACHE:
        _HP_CACHE[chave] = horas_planetarias(dia, lat, lon, fuso)
    horas, nasc, por = _HP_CACHE[chave]
    if m < nasc:
        ant = (datetime.date.fromisoformat(dia) - datetime.timedelta(days=1)).isoformat()
        chave2 = (ant, round(lat, 3), round(lon, 3), fuso)
        if chave2 not in _HP_CACHE:
            _HP_CACHE[chave2] = horas_planetarias(ant, lat, lon, fuso)
        horas_a = _HP_CACHE[chave2][0]
        return next((x for x in horas_a if x["ini"] <= m + 1440 < x["fim"]), horas_a[-1])
    return next((x for x in horas if x["ini"] <= m < x["fim"]), horas[-1])


def _min(m):
    m = int(round(m)) % 1440
    return f"{m // 60:02d}:{m % 60:02d}"


def _lua_vazia(jd):
    P = E.posicoes(jd)
    l = P["lua"][0]
    fim = (int(l // 30) + 1) * 30
    for cid in ("sol", "mer", "ven", "mar", "jup", "sat"):
        for ang in (0, 60, 90, 120, 180):
            for alvo in {(P[cid][0] + ang) % 360, (P[cid][0] - ang) % 360}:
                d = (alvo - l) % 360
                if 0 < d < (fim - l):
                    return False
    return True


def avaliar(natal, objetivo, dia, minutos, fuso, lat, lon, peso=None, hoje_pessoa=None):
    """nota (0..1 em torno de 0,5) e lista de camadas {camada, o_que_pesou, efeito, nota}"""
    peso = dict(PESO_BASE, **(peso or {}))
    jd = _jd_local(dia, minutos, fuso)
    P = E.posicoes(jd)
    camadas = []
    # trânsito pessoal: planetas do objetivo sobre o natal, com aspectos
    trans = [D._pto(i, D.NOMES[i], P[i][0], P[i][1], natal["cuspides"]) for i in P]
    asp = D.aspectos_entre(trans, natal["pontos"], rapido_orbe=True, so=("conj", "opos", "quad", "trig", "sext"))
    uso = PLANETAS_OBJ[objetivo]
    ef, txt = 0.0, []
    for x in asp:
        if x["a"] in ("jup", "sat", "ura", "net", "plu") and (x["a"] in uso or x["b"] in uso):
            tom = x["tom"] if x["tipo"] != "conj" else (0.8 if x["a"] == "jup" else -0.4)
            ef += 0.08 * tom * x["forca"]
            txt.append(f"{D.NOMES[x['a']]} {x['glifo']} {D.NOMES[x['b']]} natal")
    camadas.append(("Trânsito pessoal", "; ".join(txt[:3]) or "nenhum trânsito lento forte para este objetivo", ef))
    # Lua do momento
    lua = P["lua"][0]
    ef, txt = 0.0, []
    for cid in ("jup", "ven", "sol", "sat", "mar"):
        r = D._asp(lua, P[cid][0], 0.35, ("conj", "opos", "quad", "trig", "sext"))
        if r:
            k, o, lim = r
            if cid in ("sat", "mar"):
                tom = -0.13 * (1 - o / lim) if k in ("conj", "opos", "quad") else 0.03
            else:
                tom = (0.10 if k in ("conj", "trig", "sext") else -0.03) * (1 - o / lim)
            ef += tom
            txt.append(f"Lua {D.GLIFO_ASP[k]} {D.NOMES[cid]}")
    vazia = E.lua_fora_de_curso(jd)["vazia"]       # V2 (19/11): cálculo com o céu andando (antes: planetas parados)
    if vazia:
        ef -= 0.10
        txt.append("Lua fora de curso: evitar começo")
    camadas.append(("Lua do momento", f"Lua a {E.fmt_grau(lua)} {E.SIGNOS[E.signo_idx(lua)][0]}; " + ("; ".join(txt) or "sem aspecto importante"), ef))
    # hora planetária
    h = hora_planetaria_em(dia, minutos, lat, lon, fuso)
    camadas.append(("Hora planetária", f"{h['planeta']} {_min(h['ini'])}–{_min(h['fim'])}", HORA_EFEITO[objetivo][h["planeta"]]))
    # Mercúrio
    mer_retro = P["mer"][1] < 0
    ef = -0.04 if (mer_retro and objetivo in ("Assinar contrato", "Profissão", "Viagem")) else (-0.02 if mer_retro else 0.0)
    camadas.append(("Mercúrio pós-retrógrado", "Mercúrio retrógrado: confirme por escrito" if mer_retro else "Mercúrio direto", ef))
    # fase da Lua
    ang = (lua - P["sol"][0]) % 360
    ef = 0.03 if 0 < ang < 180 and objetivo not in ("Saúde",) else (-0.02 if ang >= 180 else 0.0)
    camadas.append(("Fase da Lua", ("crescente (começos)" if ang < 180 else "minguante (soltar, revisar)"), ef))
    # numerologia (peso baixo)
    if hoje_pessoa:
        camadas.append(("Numerologia", f"dia pessoal {hoje_pessoa['dia_pessoal']['valor']} ({hoje_pessoa['dia_pessoal'].get('tema', '')})",
                        0.02 if hoje_pessoa["dia_pessoal"]["valor"] in (1, 4, 8) and objetivo in ("Profissão", "Dinheiro") else 0.0))
    camadas.append(("Feng Shui", "módulo sem peso até 20 retornos", 0.0))
    camadas.append(("Ano chinês", "módulo sem peso até 20 retornos", 0.0))
    total = 0.5 + sum(e * peso.get(c, 1.0) for c, _, e in camadas)
    return {"nota": round(total, 3), "camadas": [{"camada": c, "o_que": t, "efeito": round(e, 3), "peso": peso.get(c, 1.0)} for c, t, e in camadas], "hora_planetaria": h,
            "lua_vazia": vazia}


def buscar(natal, objetivo, dia, hora_marcada, fuso, lat, lon, margem="chegar", peso=None, hoje_pessoa=None):
    hh, mm = [int(x) for x in hora_marcada.split(":")]
    alvo = hh * 60 + mm
    passos = {"nada": [alvo], "chegar": list(range(max(0, alvo - 90), alvo + 1, 10)), "horario": list(range(6 * 60, 22 * 60 + 1, 10)),
              "dia": list(range(6 * 60, 22 * 60 + 1, 10))}[margem if margem in ("nada", "chegar", "horario", "dia") else "chegar"]
    serie = [(m, avaliar(natal, objetivo, dia, m, fuso, lat, lon, peso, hoje_pessoa)) for m in passos]
    marcada = avaliar(natal, objetivo, dia, alvo, fuso, lat, lon, peso, hoje_pessoa)
    melhor_m, melhor = max(serie, key=lambda x: x[1]["nota"])
    faixa = [m for m, a in serie if a["nota"] >= melhor["nota"] - 0.03]
    ini, fim = min(faixa), max(faixa) + 9
    outro_dia = None
    if margem == "dia":
        d0 = datetime.date.fromisoformat(dia)
        cand = []
        for k in range(1, 8):
            d1 = (d0 + datetime.timedelta(days=k)).isoformat()
            s = avaliar(natal, objetivo, d1, alvo, fuso, lat, lon, peso, hoje_pessoa)
            cand.append((s["nota"], d1))
        outro_dia = max(cand)
    dif = melhor["nota"] - marcada["nota"]
    if margem == "nada":
        texto = f"Horário fixo {hora_marcada}: nota {marcada['nota']:.2f}. {'Atenção: ' if marcada['nota'] < 0.45 else ''}use as camadas abaixo para saber onde reforçar."
    else:
        texto = (f"Melhor faixa: {_min(ini)} a {_min(fim)} (nota {melhor['nota']:.2f}). "
                 + (f"Às {hora_marcada} também serve (diferença pequena: {marcada['nota']:.2f} contra {melhor['nota']:.2f})." if dif <= 0.04 else
                    f"Às {hora_marcada} fica pior ({marcada['nota']:.2f} contra {melhor['nota']:.2f})."))
    if outro_dia and outro_dia[0] > melhor["nota"] + 0.05:
        texto += f" Outro dia melhor: {outro_dia[1]} (nota {outro_dia[0]:.2f})."
    elif margem != "nada":
        texto += " Não vale remarcar o dia."
    return {"texto": texto, "faixa": f"{_min(ini)}–{_min(fim)}", "melhor": melhor, "marcada": marcada, "melhor_min": melhor_m,
            "serie": [(m, a["nota"]) for m, a in serie], "outro_dia": outro_dia}
