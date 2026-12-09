# -*- coding: utf-8 -*-
"""ASTRAL · DIA ALVO (Claude, 20/11/2026). Pedido original do doug (lista v6: "apontar para dias específicos sugestões de acordo com o
sentido, seja financeiro, amor etc.") e telas 06/07/08 do desenho.
A pessoa escolhe uma data e, se quiser, uma hora. A partir do mapa de nascimento o programa junta TUDO o que aponta para aquele momento:
trânsitos sobre o natal (com começo, exato e fim de cada aspecto), progressões secundárias, revolução solar e retorno lunar vigentes,
casas ativadas, hora planetária, Lua (signo, fase, casa natal, fora de curso), numerologia do dia pessoal, BaZi do dia e cartas do Tarô.
Cada achado vai para os "cestinhos" (cartões) das áreas da vida, com astro, aspecto, casa, área, de que hora a que hora vale e a força.
calendario() faz o mesmo, mais leve, para dias seguidos."""
import datetime
from . import dados as D
from . import efemerides as E
from . import textos as T
from . import tradicoes as TR

TRANSITO = ("lua", "sol", "mer", "ven", "mar", "jup", "sat", "ura", "net", "plu")
ALVOS_NATAIS = ("sol", "lua", "mer", "ven", "mar", "jup", "sat", "ura", "net", "plu", "asc", "mc")
ORBE = {"lua": 3.0, "sol": 2.0, "mer": 2.0, "ven": 2.0, "mar": 2.0, "jup": 2.0, "sat": 2.0, "ura": 1.5, "net": 1.5, "plu": 1.5}
PESO = {"lua": 0.5, "sol": 0.7, "mer": 0.6, "ven": 0.6, "mar": 0.7, "jup": 0.9, "sat": 0.9, "ura": 1.0, "net": 1.0, "plu": 1.0}
PASSO = {"lua": (1 / 24, 4), "sol": (0.25, 30), "mer": (0.25, 40), "ven": (0.25, 40), "mar": (0.5, 90), "jup": (1, 400), "sat": (1, 400),
         "ura": (2, 800), "net": (2, 800), "plu": (2, 800)}
ANG = {"conj": 0, "sext": 60, "quad": 90, "trig": 120, "opos": 180}
CASA_AREA = {1: "Saúde e energia", 2: "Dinheiro", 3: "Comunicação", 4: "Família", 5: "Amor", 6: "Trabalho", 7: "Amor", 8: "Dinheiro",
             9: "Comunicação", 10: "Trabalho", 11: "Comunicação", 12: "Saúde e energia"}
ARCANO_NUM = {1: "O Mago (I)", 2: "A Sacerdotisa (II)", 3: "A Imperatriz (III)", 4: "O Imperador (IV)", 5: "O Hierofante (V)", 6: "Os Enamorados (VI)",
              7: "O Carro (VII)", 8: "A Força (VIII)", 9: "O Eremita (IX)", 11: "A Justiça (XI)", 22: "O Louco (0)", 33: "O Mundo (XXI)"}
GERA = {"Madeira": "Fogo", "Fogo": "Terra", "Terra": "Metal", "Metal": "Água", "Água": "Madeira"}
CONTROLA = {"Madeira": "Terra", "Terra": "Água", "Água": "Fogo", "Fogo": "Metal", "Metal": "Madeira"}
FONTES = {"trânsito": "trânsito (efemérides VSOP87/Meeus; orbes do ASTRAL)", "progressão": "progressão secundária (1 dia = 1 ano)",
          "revolução solar": "revolução solar (Sol volta ao grau natal)", "retorno lunar": "retorno lunar (Lua volta ao grau natal)",
          "hora planetária": "horas caldeias desiguais (nascer e pôr do Sol do local)", "Lua": "Lua do momento e Lua fora de curso (Cafe Astrology)",
          "numerologia": "numerologia pitagórica, dia pessoal", "BaZi": "BaZi: pilar do dia e ciclo dos 5 elementos", "Tarô": "Golden Dawn: signo e decanato"}


def _nota(itens):
    """Nota da área (5 a 95): 50 + soma de tom × força, amortecida (muitos aspectos não passam do teto à toa)."""
    import math
    s = sum(x["tom"] * x["forca"] for x in itens)
    return 50 + 42 * math.tanh(s / 120.0)


def _lon(cid, jd_ut):
    return E._lon_corpo(cid, E.jd_tt(jd_ut))


def _norm(x):
    return ((x + 180) % 360) - 180


def _fuso_pessoa(pe, a, m, d, h):
    if pe.get("zona"):
        f = E.fuso_local(pe["zona"], a, m, d, h)[0]
        if f is not None:
            return f
    if pe.get("fuso") is not None:
        return float(pe["fuso"])
    return E.fuso_brasil(a, m, d, h)[0]


def _janela(cid, jd0, alvo, lim):
    """(início, exato, fim) em JD UT do aspecto que está ativo em jd0 (|separação| <= lim)."""
    passo, maximo = PASSO[cid]
    f = lambda t: _norm(_lon(cid, t) - alvo)

    def borda(sentido):
        a = jd0
        n = int(maximo / passo)
        for _ in range(n):
            b = a + sentido * passo
            if abs(f(b)) > lim:
                for _ in range(40):
                    m = (a + b) / 2
                    if abs(f(m)) > lim:
                        b = m
                    else:
                        a = m
                return (a + b) / 2, True
            a = b
        return a, False

    ini, ok_i = borda(-1)
    fim, ok_f = borda(1)
    # exato: cruzamento do zero mais perto de jd0 (no retrógrado pode haver mais de um)
    n = max(8, int((fim - ini) / passo))
    ts = [ini + (fim - ini) * i / n for i in range(n + 1)]
    vs = [f(t) for t in ts]
    zeros = []
    for i in range(n):
        if (vs[i] <= 0 <= vs[i + 1]) or (vs[i] >= 0 >= vs[i + 1]):
            a, b = ts[i], ts[i + 1]
            fa = vs[i]
            for _ in range(40):
                m = (a + b) / 2
                fm = f(m)
                if (fm <= 0) == (fa <= 0):
                    a, fa = m, fm
                else:
                    b = m
            zeros.append((a + b) / 2)
    exato = min(zeros, key=lambda z: abs(z - jd0)) if zeros else ts[min(range(n + 1), key=lambda i: abs(vs[i]))]
    return ini if ok_i else None, exato, fim if ok_f else None, bool(zeros)


def _fmt(jd, fu, so_data=False):
    if jd is None:
        return "—"
    d = E.jd_para_data(jd, fu)
    return d.strftime("%d/%m/%Y") if so_data else d.strftime("%d/%m/%Y %H:%M")


def _areas_do_item(planeta, alvo, casa_tr, casa_nat):
    s = []
    for c in (casa_nat, casa_tr):
        if c and CASA_AREA[c] not in s:
            s.append(CASA_AREA[c])
    for area, pes in T.AREA_PLANETAS.items():
        if (pes.get(alvo, 0) >= 0.8 or pes.get(planeta, 0) >= 0.9) and area not in s:
            s.append(area)
    return s


def _transitos(mapa, jd, fu, com_janela=True):
    natal = {p["id"]: p for p in mapa["pontos"] if p["id"] in ALVOS_NATAIS}
    cus = mapa["cuspides"]
    itens = []
    pos = {c: _lon(c, jd) for c in TRANSITO}
    pos2 = {c: _lon(c, jd + 0.01) for c in TRANSITO}
    for c in TRANSITO:
        for nid, n in natal.items():
            for k, ang in ANG.items():
                for s in ((1, -1) if ang not in (0, 180) else (1,)):
                    alvo = (n["lon"] + s * ang) % 360
                    d = _norm(pos[c] - alvo)
                    lim = ORBE[c] * (1.0 if nid not in ("asc", "mc") or c in ("lua", "sol", "mer", "ven", "mar", "jup", "sat") else 1.0)
                    if abs(d) > lim:
                        continue
                    aplic = abs(_norm(pos2[c] - alvo)) < abs(d)
                    forca = int(round(100 * (1 - abs(d) / lim) * PESO[c]))
                    casa_tr = E.casa_de(pos[c], cus) if cus else None
                    casa_nat = n.get("casa")
                    it = {"tecnica": "trânsito", "astro": D.NOMES[c], "astro_id": c, "aspecto": D.NOME_ASP[k], "glifo": D.GLIFO_ASP[k], "tipo": k,
                          "alvo": D.NOMES[nid], "alvo_id": nid, "casa_transito": casa_tr, "casa_natal": casa_nat, "orbe": round(abs(d), 3),
                          "aplicando": aplic, "forca": forca, "tom": T.ASPECTO_TOM[k] if k != "conj" else (-0.6 if c in ("sat", "plu", "mar", "net") else 0.8),
                          "areas": _areas_do_item(c, nid, casa_tr, casa_nat)}
                    if com_janela:
                        ini, ex, fim, real = _janela(c, jd, alvo, lim)
                        so_data = c not in ("lua",)
                        it.update({"de": _fmt(ini, fu, so_data and c not in ("sol", "mer", "ven", "mar")),
                                   "exato": _fmt(ex, fu) + ("" if real else " (não chega a exato: é o ponto mais perto)"), "exato_real": real,
                                   "ate": _fmt(fim, fu, so_data and c not in ("sol", "mer", "ven", "mar")), "exato_jd": round(ex, 5)})
                    itens.append(it)
    itens.sort(key=lambda x: -x["forca"])
    return itens, pos


def _progressoes(mapa, data, fu):
    a, m, d = [int(x) for x in mapa["pessoa"]["data"].split("-")]
    idade = (data - datetime.date(a, m, d)).days / 365.2422
    jd = mapa["jd_ut"] + idade
    pos = E.posicoes(jd)
    natal = {p["id"]: p for p in mapa["pontos"] if p["id"] in ALVOS_NATAIS}
    itens = []
    for c in ("sol", "lua", "mer", "ven", "mar", "asc_p"):
        if c == "asc_p":
            continue
        lon, vel = pos[c]
        for nid, n in natal.items():
            for k, ang in ANG.items():
                for s in ((1, -1) if ang not in (0, 180) else (1,)):
                    dd = _norm(lon - (n["lon"] + s * ang))
                    if abs(dd) <= 1.0:
                        anos = abs(1.0 / vel) if vel else 99
                        exato = data + datetime.timedelta(days=-dd / vel * 365.2422 if vel else 0)
                        itens.append({"tecnica": "progressão", "astro": D.NOMES[c] + " progredido", "astro_id": c, "aspecto": D.NOME_ASP[k], "glifo": D.GLIFO_ASP[k],
                                      "tipo": k, "alvo": D.NOMES[nid], "alvo_id": nid, "casa_transito": E.casa_de(lon, mapa["cuspides"]) if mapa["cuspides"] else None,
                                      "casa_natal": n.get("casa"), "orbe": round(abs(dd), 3), "aplicando": None,
                                      "forca": int(round(100 * (1 - abs(dd)) * 0.8)), "tom": T.ASPECTO_TOM[k] if k != "conj" else 0.5,
                                      "areas": _areas_do_item(c, nid, None, n.get("casa")),
                                      "de": (exato - datetime.timedelta(days=anos * 365.2422)).strftime("%m/%Y"), "exato": exato.strftime("%d/%m/%Y"),
                                      "ate": (exato + datetime.timedelta(days=anos * 365.2422)).strftime("%m/%Y")})
    return itens, round(idade, 2)


def _retorno_lunar(mapa, jd):
    l0 = next(p["lon"] for p in mapa["pontos"] if p["id"] == "lua")
    f = lambda t: _norm(_lon("lua", t) - l0)
    b = jd
    a = b - 0.25
    for _ in range(130):
        if f(a) < 0 <= f(b):
            break
        b, a = a, a - 0.25
    for _ in range(40):
        m = (a + b) / 2
        if f(m) < 0:
            a = m
        else:
            b = m
    t = (a + b) / 2
    cas = E.casas(t, float(mapa["pessoa"]["lat"]), float(mapa["pessoa"]["lon"])) if mapa["hora_conhecida"] else None
    return t, cas


def _bazi_relacao(el_dia, el_eu):
    if el_dia == el_eu:
        return "mesmo elemento: o dia reforça você"
    if GERA[el_dia] == el_eu:
        return f"{el_dia} alimenta {el_eu}: o dia apoia você"
    if GERA[el_eu] == el_dia:
        return f"{el_eu} alimenta {el_dia}: o dia pede que você dê energia"
    if CONTROLA[el_dia] == el_eu:
        return f"{el_dia} controla {el_eu}: dia de pressão e cobrança"
    return f"{el_eu} controla {el_dia}: dia em que você tem domínio"


def analisar(mapa, data, hora=None, fuso=None):
    """Tudo o que aponta para a data (AAAA-MM-DD) e, se dada, a hora (HH:MM). Devolve o dicionário 'alvo'."""
    pe = mapa["pessoa"]
    a, m, d = [int(x) for x in data.split("-")]
    h = D._hora_dec(hora) if hora else 12.0
    fu = fuso if fuso is not None else _fuso_pessoa(pe, a, m, d, h)
    jd = D._jd(a, m, d, h, fu)
    dia = datetime.date(a, m, d)
    trans, pos = _transitos(mapa, jd, fu)
    progs, idade = _progressoes(mapa, dia, fu)
    itens = trans + progs
    # revolução solar vigente e retorno lunar
    from . import previsao as PV
    ano_rs = a if (m, d) >= tuple(int(x) for x in pe["data"].split("-")[1:]) else a - 1
    rs = PV.revolucao_solar(mapa, ano_rs)
    sol_rs = next(p for p in rs["pontos"] if p["id"] == "sol")
    rl_jd, rl_cas = _retorno_lunar(mapa, jd)
    retornos = {"solar": {"quando": rs["quando_ut"], "asc": rs["asc"], "casa_sol": sol_rs.get("casa"),
                          "texto": f"Revolução solar de {rs['quando_ut']}" + (f": ascendente em {rs['asc']}, Sol na casa {sol_rs['casa']} da revolução "
                                                                              f"({T.CASA_TEMA[sol_rs['casa']]})" if rs["asc"] else "")},
                "lunar": {"quando": _fmt(rl_jd, fu), "asc": E.SIGNOS[E.signo_idx(rl_cas["asc"])][0] if rl_cas else None,
                          "texto": f"Retorno lunar em {_fmt(rl_jd, fu)}" + (f": ascendente do mês em {E.SIGNOS[E.signo_idx(rl_cas['asc'])][0]}" if rl_cas else "")}}
    # casas ativadas (onde estão os planetas do céu no mapa natal)
    casas = {}
    if mapa["cuspides"]:
        for c in TRANSITO:
            casas.setdefault(E.casa_de(pos[c], mapa["cuspides"]), []).append(D.NOMES[c])
    ativadas = sorted(casas.items(), key=lambda kv: -sum(PESO[[k for k, v in D.NOMES.items() if v == n][0]] for n in kv[1]))
    # Lua
    voc = E.lua_fora_de_curso(jd)
    ang = (pos["lua"] - pos["sol"]) % 360
    fase = min(T.FASES_LUA, key=lambda f_: abs(((ang - f_[0] + 180) % 360) - 180))
    lua = {"signo": E.SIGNOS[E.signo_idx(pos["lua"])][0], "grau": E.fmt_grau(pos["lua"]), "fase": fase[1], "tema": fase[2],
           "casa_natal": E.casa_de(pos["lua"], mapa["cuspides"]) if mapa["cuspides"] else None,
           "fora_de_curso": voc["vazia"], "voc_texto": f"fora de curso de {_fmt(voc['inicio_ut'], fu)} a {_fmt(voc['fim_ut'], fu)} (depois entra em {voc['proximo_signo']})"}
    # hora planetária
    from . import eletiva as EL
    lat, lon = float(pe["lat"]), float(pe["lon"])
    horas, nasc, por = EL.horas_planetarias(data, lat, lon, fu)
    hp = None
    if hora:
        x = EL.hora_planetaria_em(data, int(round(h * 60)), lat, lon, fu)
        hp = {"planeta": x["planeta"], "de": EL._min(x["ini"]), "ate": EL._min(x["fim"]), **({"aviso": x["aviso"]} if x.get("aviso") else {})}
    horas_txt = [{"planeta": x["planeta"], "de": EL._min(x["ini"]), "ate": EL._min(x["fim"])} for x in horas]
    # numerologia, BaZi, Tarô
    nome_num = pe.get("nome_registro") or pe.get("nome") or "X"
    num = TR.numerologia(nome_num, pe["data"], dia)
    bz_dia = TR.bazi(data, hora, lon, fu)
    bz_nat = TR.bazi(pe["data"], pe.get("hora"), lon, mapa["fuso_usado"])
    el_dia, el_eu = bz_dia["pilares"]["dia"]["elemento"], bz_nat["pilares"]["dia"]["elemento"]
    dp = num["dia_pessoal"]["valor"]
    taro = {"sol": TR.carta_de(pos["sol"]), "lua": TR.carta_de(pos["lua"]), "dia_pessoal": ARCANO_NUM.get(dp, ARCANO_NUM.get(TR.reduz(dp, False)))}
    # V4 (20/11): a numerologia do dia entra nos cestinhos (dia pessoal → áreas que ele favorece)
    itens.append({"tecnica": "numerologia", "astro": f"Dia pessoal {dp}", "astro_id": "num", "aspecto": "favorece", "glifo": "#", "tipo": "num",
                  "alvo": num["dia_pessoal"].get("tema", ""), "alvo_id": "num", "casa_transito": None, "casa_natal": None, "orbe": 0.0, "aplicando": None,
                  "forca": 25, "tom": 0.5, "areas": list(TR.NUM_AREAS.get(dp, ())), "de": f"{dia:%d/%m/%Y} 00:00", "exato": f"{dia:%d/%m/%Y}",
                  "ate": f"{dia:%d/%m/%Y} 23:59"})
    # cestinhos
    cest = {}
    for area in T.AREAS:
        its = [x for x in itens if area in x["areas"]]
        v = _nota(its)
        if lua["fora_de_curso"] and area in ("Trabalho", "Dinheiro"):
            v -= 5
        if hp and area in ("Trabalho",) and hp["planeta"] in ("Sol", "Júpiter"):
            v += 4
        if hp and area == "Amor" and hp["planeta"] in ("Vênus", "Lua"):
            v += 4
        nota = max(5, min(95, int(round(v))))
        luas = [x for x in its if x["astro_id"] == "lua"]
        cest[area] = {"nota": nota, "faixa": "em alta" if nota >= 62 else "atenção" if nota <= 38 else "estável", "itens": its,
                      "janela": (f"{luas[0]['de'][-5:]}–{luas[0]['ate'][-5:]} (Lua {luas[0]['glifo']} {luas[0]['alvo']})" if luas else ""),
                      "dica": T.CONSELHO_AREA[area][0] if nota >= 50 else T.CONSELHO_AREA[area][1]}
    return {"data": data, "hora": hora, "hora_informada": bool(hora), "fuso": fu, "jd_ut": round(jd, 5), "itens": itens, "cestinhos": cest,
            "progressao_idade": idade, "retornos": retornos, "casas_ativadas": [(c, ns, CASA_AREA[c]) for c, ns in ativadas],
            "lua": lua, "hora_planetaria": hp, "horas_planetarias": horas_txt, "sol_nasce": EL._min(nasc), "sol_poe": EL._min(por),
            "numerologia": {"nome": nome_num, "dia_pessoal": dp, "tema": num["dia_pessoal"].get("tema", ""), "mes_pessoal": num["mes_pessoal"]["valor"],
                            "ano_pessoal": num["ano_pessoal"]["valor"], "conta": num["dia_pessoal"]["conta"]},
            "bazi": {"dia": bz_dia["pilares"]["dia"], "hora": bz_dia["pilares"].get("hora"), "mestre_natal": bz_nat["mestre_do_dia"],
                     "relacao": _bazi_relacao(el_dia, el_eu)},
            "taro": taro, "fontes": FONTES}


def calendario(mapa, inicio, dias=30):
    """Dia a dia (12:00 local): notas por área, a Lua e os 2 achados mais fortes de cada dia."""
    out = []
    pe = mapa["pessoa"]
    for k in range(dias):
        dd = inicio + datetime.timedelta(days=k)
        fu = _fuso_pessoa(pe, dd.year, dd.month, dd.day, 12.0)
        jd = D._jd(dd.year, dd.month, dd.day, 12.0, fu)
        its, pos = _transitos(mapa, jd, fu, com_janela=False)
        notas = {area: max(5, min(95, int(round(_nota([x for x in its if area in x["areas"]]))))) for area in T.AREAS}
        voc = E.lua_fora_de_curso(jd - 0.5)
        voc_dia = voc["fim_ut"] > jd - 0.5 and voc["inicio_ut"] < jd + 0.5
        out.append({"data": dd.isoformat(), "lua": E.SIGNOS[E.signo_idx(pos["lua"])][0], "notas": notas,
                    "destaques": [f"{x['astro']} {x['glifo']} {x['alvo']} ({x['forca']})" for x in its[:2]],
                    "lua_fora_de_curso": (f"{_fmt(voc['inicio_ut'], fu)[-5:]}–{_fmt(voc['fim_ut'], fu)[-5:]}" if voc_dia else "")})
    return out
