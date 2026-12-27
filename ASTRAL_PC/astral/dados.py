# -*- coding: utf-8 -*-
"""ASTRAL · camada de DADOS. Um só cálculo; os formatos de saída só reorganizam os 'blocos' que saem daqui.
Três modos: 'natal' (mapa normal), 'dia' (um dia/hora específicos sobre o mapa) e 'casal' (cruzamento de duas pessoas)."""
import math
import datetime
from . import efemerides as E
from . import textos as T
from . import tradicoes as TR

ORBES = {"conj": 8, "opos": 8, "quad": 7, "trig": 7, "sext": 5, "quin": 3}
ANGULOS = {"conj": 0, "opos": 180, "quad": 90, "trig": 120, "sext": 60, "quin": 150}
NOME_ASP = {"conj": "Conjunção", "opos": "Oposição", "quad": "Quadratura", "trig": "Trígono", "sext": "Sextil", "quin": "Quincúncio"}
GLIFO_ASP = {"conj": "☌", "opos": "☍", "quad": "□", "trig": "△", "sext": "⚹", "quin": "⚻"}
NOMES = {c[0]: c[1] for c in E.CORPOS}
NOMES.update({"asc": "Ascendente", "mc": "Meio do Céu"})
GLIFOS = {c[0]: c[2] for c in E.CORPOS}
GLIFOS.update({"asc": "AC", "mc": "MC"})
LUMINARES = ("sol", "lua")
RAPIDOS = ("lua", "sol", "mer", "ven", "mar")


def _hora_dec(h):
    hh, mm = (h.split(":") + ["0"])[:2]
    return int(hh) + int(mm) / 60.0


def _ut(pessoa):
    a, m, d = [int(x) for x in pessoa["data"].split("-")]
    h = _hora_dec(pessoa["hora"]) if pessoa.get("hora") else 12.0
    fuso = pessoa.get("fuso")
    aviso = ""
    if fuso is None:
        zona = pessoa.get("zona")
        if zona and pessoa.get("verao", True):      # V2 (19/11): histórico completo de fuso e horário de verão pela tabela local da tzdb
            fuso, aviso = E.fuso_local(zona, a, m, d, h)
        if fuso is None:
            fuso, aviso = E.fuso_brasil(a, m, d, h, usa_verao=pessoa.get("verao", True))
        # V5 (21/11): antes da hora oficial (1914) vale a hora média do LUGAR, não a da cidade-sede da zona (Rio 1850 errava 14 min)
        if pessoa.get("lon") is not None and E.em_hora_media_local(zona or "America/Sao_Paulo", a, m, d, h):
            fuso = round(float(pessoa["lon"]) / 15.0, 6)
            aviso = f"antes da hora oficial: usei a hora média local do lugar (longitude ÷ 15 = UTC{fuso:+.2f} h)"
    return a, m, d, h, float(fuso), aviso


def _jd(a, m, d, h, fuso):
    ut = h - fuso
    dias = 0
    if ut >= 24:
        ut -= 24
        dias = 1
    elif ut < 0:
        ut += 24
        dias = -1
    return E.jd_de(a, m, d, ut) + dias


def _asp(l1, l2, fator=1.0, so=None):
    dist = abs(l1 - l2) % 360
    if dist > 180:
        dist = 360 - dist
    best = None
    for k, ang in ANGULOS.items():
        o = abs(dist - ang)
        lim = ORBES[k] * fator
        if so and k not in so:
            continue
        if o <= lim and (best is None or o < best[1]):
            best = (k, o, lim)
    return best


def _pto(i, nome, lon, vel=0.0, cus=None):
    s = E.signo_idx(lon)
    return {"id": i, "nome": nome, "glifo": GLIFOS.get(i, "?"), "lon": round(lon, 4), "signo": s, "signo_nome": E.SIGNOS[s][0],
            "grau": E.fmt_grau(lon), "retro": vel < 0 and i not in ("nod", "lil", "sol", "lua"), "vel": round(vel, 4),
            "casa": E.casa_de(lon, cus) if cus else None}


def aspectos_entre(P1, P2, mesmo=False, fator=1.0, so=None, rapido_orbe=False):
    out = []
    for i, a in enumerate(P1):
        for j, b in enumerate(P2):
            if mesmo and j <= i:
                continue
            if {a["id"], b["id"]} == {"asc", "mc"}:
                continue
            f = fator * (1.25 if (a["id"] in LUMINARES or b["id"] in LUMINARES) else 1.0)
            if rapido_orbe:
                f = fator * (0.5 if (a["id"] in RAPIDOS or b["id"] in RAPIDOS) else 0.4)
            r = _asp(a["lon"], b["lon"], f, so)
            if r:
                k, o, lim = r
                out.append({"a": a["id"], "b": b["id"], "tipo": k, "nome": NOME_ASP[k], "glifo": GLIFO_ASP[k], "orbe": round(o, 3),
                            "forca": round(max(0.0, 1 - o / lim), 3), "tom": T.ASPECTO_TOM[k]})
    out.sort(key=lambda x: x["orbe"])
    return out


def _reduz(n, mestres=(11, 22, 33)):
    while n > 9 and n not in mestres:
        n = sum(int(c) for c in str(n))
    return n


def calcular_mapa(pessoa, sistema="placidus", fator_orbe=1.0):
    a, m, d, h, fuso, aviso = _ut(pessoa)
    hora_ok = bool(pessoa.get("hora"))
    jd = _jd(a, m, d, h, fuso)
    pos = E.posicoes(jd)
    lat, lon = float(pessoa["lat"]), float(pessoa["lon"])
    cas = E.casas(jd, lat, lon, sistema) if hora_ok else None
    cus = cas["cuspides"] if cas else None
    pontos = [_pto(i, NOMES[i], pos[i][0], pos[i][1], cus) for i in [c[0] for c in E.CORPOS]]
    if cas:
        pontos.append(_pto("asc", "Ascendente", cas["asc"], 0, cus))
        pontos.append(_pto("mc", "Meio do Céu", cas["mc"], 0, cus))
    asp = aspectos_entre(pontos, pontos, mesmo=True, fator=fator_orbe)
    # Lua incerta quando a hora é desconhecida
    lua_prov = None
    if not hora_ok:
        l0 = E.posicoes(_jd(a, m, d, 0.0, fuso))["lua"][0]
        l1 = E.posicoes(_jd(a, m, d, 23.99, fuso))["lua"][0]
        if E.signo_idx(l0) != E.signo_idx(l1):
            lua_prov = [E.SIGNOS[E.signo_idx(l0)][0], E.SIGNOS[E.signo_idx(l1)][0]]
    # elementos / modos / polaridade (pesos por importância)
    peso = {"sol": 3, "lua": 3, "asc": 3, "mer": 2, "ven": 2, "mar": 2, "mc": 1.5, "jup": 1, "sat": 1, "ura": .5, "net": .5, "plu": .5}
    el = {k: 0.0 for k in ("fogo", "terra", "ar", "água")}
    mo = {k: 0.0 for k in ("cardinal", "fixo", "mutável")}
    for p in pontos:
        if p["id"] in peso:
            el[E.SIGNOS[p["signo"]][2]] += peso[p["id"]]
            mo[E.SIGNOS[p["signo"]][3]] += peso[p["id"]]
    por_sinal = {}
    for p in pontos:
        if p["id"] in peso:
            por_sinal.setdefault(p["signo"], []).append(p["id"])
    sol = next(p for p in pontos if p["id"] == "sol")
    lua = next(p for p in pontos if p["id"] == "lua")
    ascp = next((p for p in pontos if p["id"] == "asc"), None)
    ang = (lua["lon"] - sol["lon"]) % 360
    fase = min(T.FASES_LUA, key=lambda f: abs(((ang - f[0] + 180) % 360) - 180))
    # V2 (19/11): os planetas agora erram ~0,002° (VSOP87); o que pesa é a HORA de nascimento. Avisa quando ela pode mudar o signo.
    avisos = [x for x in (aviso, cas["aviso"] if cas else "", E.precisao_aviso(jd)) if x]
    if E.juliano(a, m, d):   # V5 (21/11)
        avisos.append("data antes de 15/10/1582: lida no calendário juliano, o usado na época")
    for p in pontos:
        borda = min(p["lon"] % 30, 30 - p["lon"] % 30)
        if p["id"] == "lua" and borda < 0.5:
            avisos.append(f"Lua a {borda:.2f}° da virada de signo: 1 hora de diferença no nascimento muda ~0,5°")
        elif p["id"] in ("asc", "mc") and borda < 1.0:
            avisos.append(f"{p['nome']} a {borda:.2f}° da virada de signo: 4 minutos de diferença no nascimento mudam ~1°")
        elif p["id"] not in ("lua", "asc", "mc") and borda < 0.01:
            avisos.append(f"{p['nome']} está praticamente na virada de signo ({borda * 3600:.0f}\")")
    if not hora_ok:
        avisos.append("hora de nascimento desconhecida: sem ascendente, casas e Meio do Céu; Lua pode mudar de signo no dia")
    a_, m_, d_ = [int(x) for x in pessoa["data"].split("-")]
    caminho = TR.reduz(TR.reduz(d_) + TR.reduz(m_) + TR.reduz(a_))   # mesma regra da tela Outras tradições (dia, mês e ano reduzidos à parte)
    return {
        "modo": "natal", "pessoa": {k: pessoa.get(k) for k in ("nome", "nome_registro", "data", "hora", "cidade", "lat", "lon", "sangue", "foto", "fuso", "zona", "sexo")},
        "fuso_usado": fuso, "jd_ut": round(jd, 5), "hora_conhecida": hora_ok, "sistema_casas": (cas["sistema"] if cas else None),
        "cuspides": [round(c, 4) for c in cus] if cus else None, "pontos": pontos, "aspectos": asp,
        "elementos": el, "modos": mo, "por_signo": {str(k): v for k, v in por_sinal.items()},
        "sol": sol["signo"], "lua": lua["signo"], "lua_provavel": lua_prov, "asc": (ascp["signo"] if ascp else None),
        "fase_lua": {"angulo": round(ang, 1), "nome": fase[1], "tema": fase[2]},
        "caminho_de_vida": caminho, "avisos": avisos,
        # V2 (19/11): versão do cálculo gravada em cada mapa e o fuso histórico por extenso (desenho, tela 02)
        "versao_calculo": E.versao_calculo(),
        "fuso_texto": E.fuso_historico_texto(pessoa.get("zona") or ("America/Sao_Paulo" if pessoa.get("fuso") is None and pessoa.get("verao", True) else None),
                                             a, m, d, h) if hora_ok else "",
    }


# ----------------------------------------------------------------------------------------- modo DIA
def _score(valor):
    return max(5, min(95, int(round(valor))))


def calcular_dia(mapa, data, hora="12:00", lat=None, lon=None, fuso=None, fator_orbe=1.0):
    pe = mapa["pessoa"]
    lat = float(lat if lat is not None else pe["lat"])
    lon = float(lon if lon is not None else pe["lon"])
    a, m, d = [int(x) for x in data.split("-")]
    hora_informada = bool(hora)          # V3 (20/11): DIA ALVO — a hora é opcional; sem hora vale o dia inteiro (cálculo ao meio-dia)
    hora = hora or "12:00"
    h = _hora_dec(hora)
    # V2 (19/11): o dia usa o fuso da pessoa (zona da cidade, ou fuso fixo informado), não sempre o de Brasília
    if fuso is not None:
        fu = fuso
    elif pe.get("zona"):
        fu = E.fuso_local(pe["zona"], a, m, d, h)[0]
    elif pe.get("fuso") is not None:
        fu = float(pe["fuso"])
    else:
        fu = None
    if fu is None:
        fu = E.fuso_brasil(a, m, d, h)[0]
    jd = _jd(a, m, d, h, fu)
    voc = E.lua_fora_de_curso(jd)
    voc_txt = (f"Lua fora de curso de {E.jd_para_data(voc['inicio_ut'], fu):%d/%m %H:%M} a {E.jd_para_data(voc['fim_ut'], fu):%d/%m %H:%M} "
               f"(depois entra em {voc['proximo_signo']})")
    pos = E.posicoes(jd)
    trans = [_pto(i, NOMES[i], pos[i][0], pos[i][1], mapa["cuspides"]) for i in [c[0] for c in E.CORPOS]]
    natal = [p for p in mapa["pontos"]]
    asp = aspectos_entre(trans, natal, fator=fator_orbe, rapido_orbe=True, so=("conj", "opos", "quad", "trig", "sext"))
    tp = {p["id"]: p for p in trans}
    ang = (tp["lua"]["lon"] - tp["sol"]["lon"]) % 360
    fase = min(T.FASES_LUA, key=lambda f: abs(((ang - f[0] + 180) % 360) - 180))
    # pontuação por área
    areas = {}
    for area, pesos in T.AREA_PLANETAS.items():
        v = 50.0
        mot = []
        for x in asp:
            w = max(pesos.get(x["a"], 0), pesos.get(x["b"], 0) * 0.8)
            if w <= 0 or x["tipo"] == "conj" and x["a"] in ("sat", "plu", "mar") and x["b"] in ("sol", "lua", "ven"):
                if w <= 0:
                    continue
            tom = x["tom"] if x["tipo"] != "conj" else (-0.6 if x["a"] in ("sat", "plu", "mar", "net") else 0.8)
            lento = 1.0 if x["a"] in ("jup", "sat", "ura", "net", "plu") else 0.7
            v += 13 * w * tom * x["forca"] * lento
            mot.append(f"{NOMES[x['a']]} {x['glifo']} {NOMES[x['b']]} natal")
        # clima da Lua do dia
        sl = E.SIGNOS[tp["lua"]["signo"]][2]
        if area in ("Amor", "Família"):
            v += 4 if sl == "água" else 0
        if area in ("Trabalho", "Saúde e energia"):
            v += 4 if sl in ("fogo", "terra") else 0
        if area == "Comunicação":
            v += 4 if sl == "ar" else 0
        if tp["mer"]["retro"] and area in ("Comunicação", "Trabalho"):
            v -= 8
        if tp["ven"]["retro"] and area in ("Amor", "Dinheiro"):
            v -= 6
        sc = _score(v)
        areas[area] = {"nota": sc, "faixa": ("em alta" if sc >= 62 else "atenção" if sc <= 38 else "estável"), "porque": mot[:3],
                       "dica": T.CONSELHO_AREA[area][0] if sc >= 50 else T.CONSELHO_AREA[area][1]}
    # curva horária da Lua (24 pontos)
    alvo = [p for p in natal if p["id"] in ("sol", "lua", "asc", "mer", "ven", "mar", "jup", "sat")]
    curva = []
    for hh in range(0, 24):
        # V5 (21/11): no dia da troca do horário de verão cada hora usa o fuso dela (antes todas usavam o da hora escolhida)
        fh = E.fuso_local(pe["zona"], a, m, d, float(hh))[0] if (fuso is None and pe.get("zona")) else None
        jh = _jd(a, m, d, float(hh), fu if fh is None else fh)
        lh = E.posicoes(jh)["lua"][0]
        v = 50.0
        for n in alvo:
            r = _asp(lh, n["lon"], 0.4, ("conj", "opos", "quad", "trig", "sext"))
            if r:
                k, o, lim = r
                tom = T.ASPECTO_TOM[k] if k != "conj" else (-0.5 if n["id"] in ("mar", "sat") else 0.8)
                v += 18 * tom * (1 - o / lim)
        curva.append({"hora": f"{hh:02d}:00", "nota": _score(v)})
    mx = max(curva, key=lambda c: c["nota"])
    mn = min(curva, key=lambda c: c["nota"])
    retro = [p["nome"] for p in trans if p["retro"]]
    # V3 (20/11): a nota de cada área vem do cestinho do DIA ALVO (todas as técnicas juntas), para não haver duas notas diferentes
    alvo = _alvo().analisar(mapa, data, hora if hora_informada else None, fu)
    for area, c in alvo["cestinhos"].items():
        if area in areas:
            areas[area].update({"nota": c["nota"], "faixa": c["faixa"], "dica": c["dica"],
                                "porque": [f"{x['astro']} {x['glifo']} {x['alvo']} natal" for x in c["itens"][:3]]})
    return {
        "modo": "dia", "natal": mapa, "data": data, "hora": hora, "fuso_usado": fu, "jd_ut": round(jd, 5), "transitos": trans,
        "aspectos": asp, "fase_lua": {"angulo": round(ang, 1), "nome": fase[1], "tema": fase[2]}, "lua_signo": tp["lua"]["signo"],
        "sol_signo": tp["sol"]["signo"], "retrogrados": retro, "areas": areas, "curva": curva,
        "melhor_hora": mx, "pior_hora": mn,
        "lua_fora_de_curso": {"vazia_na_hora": voc["vazia"], "inicio": E.jd_para_data(voc["inicio_ut"], fu).strftime("%Y-%m-%d %H:%M"),
                              "fim": E.jd_para_data(voc["fim_ut"], fu).strftime("%Y-%m-%d %H:%M"), "texto": voc_txt},
        "avisos": [("AGORA: " if voc["vazia"] else "Próxima: ") + voc_txt, "Eclipses não são calculados nesta versão",
                   "Dia e hora são heurísticas de reflexão, não previsão"],
        "hora_informada": hora_informada,
        "alvo": alvo,
    }


def _alvo():
    from . import alvo as A      # importado aqui para não criar ciclo (alvo usa dados)
    return A


# ----------------------------------------------------------------------------------------- modo CASAL
def _meio(l1, l2):
    d = ((l2 - l1 + 180) % 360) - 180
    return (l1 + d / 2) % 360


def calcular_casal(mA, mB, fator_orbe=1.0):
    PA, PB = mA["pontos"], mB["pontos"]
    asp = aspectos_entre(PA, PB, fator=fator_orbe, so=("conj", "opos", "quad", "trig", "sext"))
    areas = {}
    peso_par = T.AREA_PLANETAS
    for area, pesos in peso_par.items():
        v = 50.0
        mot = []
        for x in asp:
            wa, wb = pesos.get(x["a"], 0), pesos.get(x["b"], 0)
            w = math.sqrt(wa * wb) if wa and wb else max(wa, wb) * 0.35
            if w <= 0:
                continue
            tom = x["tom"] if x["tipo"] != "conj" else (-0.4 if {x["a"], x["b"]} & {"sat", "plu", "mar"} and not {x["a"], x["b"]} & {"ven", "jup"} else 0.9)
            v += 20 * w * tom * x["forca"]
            mot.append(f"{NOMES[x['a']]} de {mA['pessoa']['nome']} {x['glifo']} {NOMES[x['b']]} de {mB['pessoa']['nome']}")
        # elementos dos Sóis e das Luas
        for k in ("sol", "lua"):
            ea = E.SIGNOS[mA[k]][2]
            eb = E.SIGNOS[mB[k]][2]
            comp = {("fogo", "ar"), ("ar", "fogo"), ("terra", "água"), ("água", "terra")}
            if ea == eb or (ea, eb) in comp:
                v += 3
            else:
                v -= 2
        sc = _score(v)
        areas[area] = {"nota": sc, "faixa": ("harmonia" if sc >= 62 else "atrito" if sc <= 38 else "equilíbrio"), "porque": mot[:3]}
    geral = _score(sum(a["nota"] for a in areas.values()) / len(areas))
    # relação entre os Sóis por distância de signos
    dist = (mB["sol"] - mA["sol"]) % 12
    dist = min(dist, 12 - dist)
    rel_nome = {0: "mesmo signo: se espelham", 1: "signos vizinhos: aprendem a se entender", 2: "sextil: se ajudam com iniciativa",
                3: "quadratura: atrito que faz crescer", 4: "trígono: fluem juntos", 5: "quincúncio: ajustes constantes", 6: "opostos: se completam e se testam"}[dist]
    # mapa composto (ponto médio)
    comp = {k: _meio(next(p for p in PA if p["id"] == k)["lon"], next(p for p in PB if p["id"] == k)["lon"]) for k in ("sol", "lua", "ven", "mar")}
    compasc = None
    if mA["hora_conhecida"] and mB["hora_conhecida"]:
        compasc = _meio(next(p for p in PA if p["id"] == "asc")["lon"], next(p for p in PB if p["id"] == "asc")["lon"])
    # sobreposição de casas (B nas casas de A)
    sobre = []
    if mA["cuspides"]:
        for k in ("sol", "lua", "ven", "mar"):
            pb = next(p for p in PB if p["id"] == k)
            sobre.append({"planeta": NOMES[k], "de": mB["pessoa"]["nome"], "casa_em": mA["pessoa"]["nome"], "casa": E.casa_de(pb["lon"], mA["cuspides"])})
    avisos = ["Compatibilidade é leitura simbólica: nenhuma nota decide uma relação"]
    if not (mA["hora_conhecida"] and mB["hora_conhecida"]):
        avisos.append("sem a hora de uma das pessoas, o mapa composto e as casas ficam incompletos")
    return {"modo": "casal", "A": mA, "B": mB, "aspectos": asp, "areas": areas, "geral": geral, "relacao_sois": rel_nome,
            "fator_orbe": fator_orbe,
            "composto": {k: {"lon": round(v, 3), "signo": E.signo_idx(v), "signo_nome": E.SIGNOS[E.signo_idx(v)][0]} for k, v in comp.items()},
            "composto_asc": ({"lon": round(compasc, 3), "signo_nome": E.SIGNOS[E.signo_idx(compasc)][0]} if compasc is not None else None),
            "sobreposicao": sobre, "avisos": avisos}


# ----------------------------------------------------------------------------------------- BLOCOS (neutros)
def _ord(lista, chave, pesos):
    if not pesos:
        return [(f"{chave}:{i}", t) for i, t in enumerate(lista)]
    ids = [(f"{chave}:{i}", t) for i, t in enumerate(lista)]
    return sorted(ids, key=lambda x: -pesos.get(x[0], 1.0))


def blocos_natal(mapa, pesos=None):
    s = T.S[mapa["sol"]]
    chave = f"sol{mapa['sol']}"
    nome = mapa["pessoa"]["nome"] or "Você"
    lua_txt = T.LUA[mapa["lua"]]
    ln = E.SIGNOS[mapa["lua"]][0]
    luatitulo = ln if not mapa["lua_provavel"] else "(provavelmente) " + " ou ".join(mapa["lua_provavel"])
    asc = mapa["asc"]
    pers = (f"Você é alguém que {s['ess']}. Sua Lua em {ln} {lua_txt}."
            + (f" Seu ascendente em {E.SIGNOS[asc][0]} {T.ASC[asc]}." if asc is not None else "")
            + f" Em resumo: {', '.join(s['pal']).lower()}, com o tema de fundo de {T.ELEMENTO_TXT[E.SIGNOS[mapa['sol']][2]]}.")
    pedra = {"nome": s["pedra"], "significado": s["sig"], "frase": s["fr"],
             "origem": (f"Por quê {s['pedra']}? É a pedra tradicional do seu signo solar ({E.SIGNOS[mapa['sol']][0]}) nas listas de pedras por signo. "
                        "Cada signo tem a sua; é tradição simbólica, não efeito comprovado. Mudou o signo solar, muda a pedra.")}
    sangue = None
    if mapa["pessoa"].get("sangue"):
        g = mapa["pessoa"]["sangue"].upper().replace("+", "").replace("-", "").strip()
        sangue = {"tipo": mapa["pessoa"]["sangue"], "adjetivos": T.SANGUE.get(g, []), "nota": T.SANGUE_NOTA}
    B = []
    B.append({"id": "identidade", "tipo": "identidade", "titulo": "Meu Mapa Astral", "nome": nome,
              "solar": {"rotulo": "Signo Solar", "valor": E.SIGNOS[mapa["sol"]][0], "glifo": E.SIGNOS[mapa["sol"]][1]},
              "lunar": {"rotulo": "Signo Lunar", "valor": luatitulo, "glifo": E.SIGNOS[mapa["lua"]][1] if not mapa["lua_provavel"] else "",
                        "provavel": bool(mapa["lua_provavel"])},
              "ascendente": ({"rotulo": "Ascendente", "valor": E.SIGNOS[asc][0], "glifo": E.SIGNOS[asc][1]} if asc is not None else None),
              "nascimento": f"{'/'.join(reversed(str(mapa['pessoa']['data']).split('-')))} {mapa['pessoa'].get('hora') or '(hora desconhecida)'} · {mapa['pessoa'].get('cidade') or ''}"})
    B.append({"id": "pedra", "tipo": "quadro", "titulo": "Minha Pedra", "itens": pedra})
    if sangue:
        B.append({"id": "sangue", "tipo": "quadro", "titulo": "Tipo Sanguíneo", "itens": sangue})
    B.append({"id": "personalidade", "tipo": "paragrafo", "titulo": "Minha Personalidade", "texto": pers, "ids": [chave + ":ess"]})
    B.append({"id": "positivos", "tipo": "lista", "titulo": "Meus Pontos Positivos", "itens": _ord(s["pos"], f"pos:{mapa['sol']}", pesos)})
    B.append({"id": "negativos", "tipo": "lista", "titulo": "Meus Pontos Negativos", "itens": _ord(s["neg"], f"neg:{mapa['sol']}", pesos)})
    B.append({"id": "desafios", "tipo": "lista", "titulo": "Desafios do Meu Mapa", "itens": _ord(s["des"], f"des:{mapa['sol']}", pesos)})
    B.append({"id": "forca", "tipo": "paragrafo", "titulo": "Minha Força", "texto": s["forca"], "ids": [f"forca:{mapa['sol']}"]})
    B.append({"id": "lado", "tipo": "paragrafo", "titulo": "Meu Lado Desafiador", "texto": s["lado"], "ids": [f"lado:{mapa['sol']}"]})
    B.append({"id": "conselho", "tipo": "paragrafo", "titulo": "Meu Conselho Astrológico",
              "texto": s["conselho"] + f" E lembre que sua Lua em {ln} {T.LUA[mapa['lua']]}: respeite esse ritmo.", "ids": [f"conselho:{mapa['sol']}"]})
    B.append({"id": "palavras", "tipo": "palavras", "titulo": "Palavras", "itens": s["pal"] + ["Real", "Único"]})
    B.append({"id": "rodape", "tipo": "paragrafo", "titulo": "", "texto": f"Você é um mistério lindo, {nome.split()[0]}."})
    B.append({"id": "elementos", "tipo": "barras", "titulo": "Elementos e modos",
              "itens": [(k, round(v, 1), T.ELEMENTO_TXT[k]) for k, v in mapa["elementos"].items()] + [(k, round(v, 1), T.MODO_TXT[k]) for k, v in mapa["modos"].items()]})
    B.append({"id": "posicoes", "tipo": "tabela", "titulo": "Posições dos planetas",
              "colunas": ["Ponto", "Signo", "Casa", "Grau", "Tema"],
              "linhas": [[p["nome"], p["signo_nome"], p["casa"] or "–", p["grau"] + (" ℞" if p["retro"] else ""), T.PLANETA_TEMA.get(p["id"], "")] for p in mapa["pontos"]]})
    B.append({"id": "aspectos", "tipo": "tabela", "titulo": "Aspectos principais", "colunas": ["Ponto", "Aspecto", "Ponto", "Orbe", "Leitura"],
              "linhas": [[NOMES[x["a"]], x["nome"] + " " + x["glifo"], NOMES[x["b"]], E.fmt_grau(x["orbe"]), T.ASPECTO_TXT[x["tipo"]]] for x in mapa["aspectos"][:14]]})
    if mapa["cuspides"]:
        B.append({"id": "casas", "tipo": "tabela", "titulo": "Casas", "colunas": ["Casa", "Começa em", "Tema"],
                  "linhas": [[i + 1, f"{E.SIGNOS[E.signo_idx(c)][0]} {E.fmt_grau(c)}", T.CASA_TEMA[i + 1]] for i, c in enumerate(mapa["cuspides"])]})
    B.append({"id": "numerologia", "tipo": "quadro", "titulo": "Numerologia (caminho de vida)",
              "itens": {"numero": mapa["caminho_de_vida"], "tema": T.NUM[mapa["caminho_de_vida"]]}})
    # V4 (20/11): numerologia completa do nome e da data (nome de registro, se informado) ligada ao mapa
    nc = TR.numerologia_completa(mapa["pessoa"].get("nome_registro") or nome, mapa["pessoa"]["data"], mapa["pessoa"].get("hora"))
    B.append({"id": "numerologia_completa", "tipo": "quadro", "titulo": f"Numerologia de {nc['nome_usado'].title()}",
              "itens": {x["numero"]: f"{x['valor']} · {x['tema']}" for x in nc["numeros"] if x["numero"] not in ("Dia universal",)}
              | {"Lições cármicas": ", ".join(map(str, nc["licoes_carmicas"])) or "nenhuma",
                 "Pináculo atual": next((f"{p['valor']} · {p['tema']} ({p['idades']} anos)" for p in nc["pinaculos"]
                                         if _na_faixa(p["idades"], mapa["pessoa"]["data"])), "")}})
    B.append({"id": "lua_nasc", "tipo": "paragrafo", "titulo": "A Lua no seu nascimento",
              "texto": f"{mapa['fase_lua']['nome']}: {mapa['fase_lua']['tema']}."})
    B.append({"id": "avisos", "tipo": "aviso", "titulo": "Avisos", "itens": mapa["avisos"]})
    return B


def _na_faixa(idades, data_nasc):
    a, m, d = [int(x) for x in data_nasc.split("-")]
    hoje = datetime.date.today()
    idade = hoje.year - a - ((hoje.month, hoje.day) < (m, d))
    ini, _, fim = idades.replace("+", "–999").partition("–")
    return int(ini) <= idade <= int(fim)


def blocos_dia(d):
    nat = d["natal"]
    nome = nat["pessoa"]["nome"] or "Você"
    sig = E.SIGNOS
    B = [{"id": "identidade", "tipo": "identidade", "titulo": "Meu Dia no Céu", "nome": nome,
          "solar": {"rotulo": "Sol do dia", "valor": sig[d["sol_signo"]][0], "glifo": sig[d["sol_signo"]][1]},
          "lunar": {"rotulo": "Lua do dia", "valor": sig[d["lua_signo"]][0], "glifo": sig[d["lua_signo"]][1], "provavel": False},
          "ascendente": None, "nascimento": f"{d['data']} {d['hora'] if d.get('hora_informada', True) else '(dia inteiro)'}"},
         {"id": "fase", "tipo": "paragrafo", "titulo": "Clima da Lua",
          "texto": f"{d['fase_lua']['nome']}: {d['fase_lua']['tema']}. Lua em {sig[d['lua_signo']][0]} ({T.ELEMENTO_TXT[sig[d['lua_signo']][2]]})."},
         {"id": "areas", "tipo": "barras", "titulo": "Áreas do dia",
          "itens": [(k, v["nota"], f"{v['faixa']} · {v['dica']}") for k, v in d["areas"].items()]}]
    B += blocos_alvo(d)
    ordem = sorted(d["areas"].items(), key=lambda kv: -kv[1]["nota"])
    B.append({"id": "favoravel", "tipo": "lista", "titulo": "Favorável hoje", "itens": [(f"fav:{k}", f"{k}: {v['dica']}") for k, v in ordem[:3]]})
    B.append({"id": "cuidado", "tipo": "lista", "titulo": "Cuidado hoje", "itens": [(f"cui:{k}", f"{k}: {v['dica']}") for k, v in ordem[-3:][::-1]]})
    B.append({"id": "janelas", "tipo": "paragrafo", "titulo": "Melhor e pior horário (pela Lua)",
              "texto": f"Melhor perto das {d['melhor_hora']['hora']} (nota {d['melhor_hora']['nota']}); mais delicado perto das {d['pior_hora']['hora']} (nota {d['pior_hora']['nota']}). "
                       "Se o compromisso for sério, chegue cedo e use a janela boa."})
    B.append({"id": "curva", "tipo": "curva", "titulo": "Curva do dia (hora a hora)", "itens": [(c["hora"], c["nota"]) for c in d["curva"]]})
    B.append({"id": "retro", "tipo": "paragrafo", "titulo": "Retrógrados",
              "texto": ("Retrógrados no dia: " + ", ".join(d["retrogrados"]) + ".") if d["retrogrados"] else "Nenhum planeta pessoal retrógrado afeta o dia."})
    B.append({"id": "aspectos", "tipo": "tabela", "titulo": "Trânsitos sobre o seu mapa", "colunas": ["Céu de hoje", "Aspecto", "Seu mapa", "Orbe", "Leitura"],
              "linhas": [[NOMES[x["a"]], x["nome"] + " " + x["glifo"], NOMES[x["b"]] + " natal", E.fmt_grau(x["orbe"]), T.ASPECTO_TXT[x["tipo"]]] for x in d["aspectos"][:14]]})
    B.append({"id": "posicoes", "tipo": "tabela", "titulo": "Céu do momento", "colunas": ["Ponto", "Signo", "Casa natal", "Grau", "Tema"],
              "linhas": [[p["nome"], p["signo_nome"], p["casa"] or "–", p["grau"] + (" ℞" if p["retro"] else ""), T.PLANETA_TEMA.get(p["id"], "")] for p in d["transitos"]]})
    top = ordem[0]
    B.append({"id": "conselho", "tipo": "paragrafo", "titulo": "Conselho do dia",
              "texto": f"Aposte em {top[0].lower()} e respeite o ritmo da Lua em {sig[d['lua_signo']][0]}. {T.CONSELHO_AREA[ordem[-1][0]][1]}"})
    B.append({"id": "avisos", "tipo": "aviso", "titulo": "Avisos", "itens": d["avisos"] + nat["avisos"]})
    return B


def _forca_txt(f):
    return "forte" if f >= 60 else "média" if f >= 30 else "fraca"


def _verbo(x):
    """Palavra simples para o usuário final: o aspecto ajuda, pressiona ou intensifica."""
    return "ajuda" if x["tom"] > 0 else ("pressiona" if x["tom"] < 0 else "intensifica")


def item_txt(x, curto=False):
    """Uma linha simples (usuário final) para um item do dia alvo: astro, verbo, ponto do mapa, casa, horário e força."""
    if x["tecnica"] == "numerologia":
        return f"{x['astro']} ({x['alvo']}) · o dia inteiro · {_forca_txt(x['forca'])}"
    t = f"{x['astro']} {_verbo(x)} {x['alvo']} do seu mapa"
    if x.get("casa_natal") and not curto:
        t += f" (casa {x['casa_natal']}: {T.CASA_TEMA[x['casa_natal']]})"
    return t + f" · de {x.get('de', '—')} a {x.get('ate', '—')} · {_forca_txt(x['forca'])}"


def blocos_alvo(d):
    """V3 (20/11): blocos do DIA ALVO — cestinhos por área com cada correspondência (astro, aspecto, casa, área, horário, força)."""
    A = d.get("alvo")
    if not A:
        return []
    B = []
    quando = f"{A['data']}" + (f" às {A['hora']}" if A["hora_informada"] else " (dia inteiro)")
    for area, c in sorted(A["cestinhos"].items(), key=lambda kv: -kv[1]["nota"]):
        its = [(f"ca:{area}:{i}", item_txt(x)) for i, x in enumerate(c["itens"][:5])]
        if not its:
            its = [(f"ca:{area}:0", "Nenhum aspecto forte nesta área para o momento escolhido.")]
        B.append({"id": f"cesto_{area}", "tipo": "lista", "titulo": f"Cestinho · {area} · {c['nota']} ({c['faixa']})", "itens": its,
                  "dica": c["dica"], "janela": c["janela"]})
    L = A["lua"]
    hp = A["hora_planetaria"]
    B.append({"id": "alvo_ceu", "tipo": "quadro", "titulo": f"O céu de {quando}", "itens": {
        "Lua": f"{L['grau']} {L['signo']} · {L['fase']}" + (f" · casa natal {L['casa_natal']}" if L["casa_natal"] else ""),
        "Lua fora de curso": ("SIM, " if L["fora_de_curso"] else "não; próxima: ") + L["voc_texto"],
        "Hora planetária": (f"{hp['planeta']} ({hp['de']}–{hp['ate']})" if hp else f"sem hora escolhida: Sol nasce {A['sol_nasce']} e se põe {A['sol_poe']}"),
        "Casas ativadas": "; ".join(f"casa {c} ({a}): {', '.join(ns)}" for c, ns, a in A["casas_ativadas"][:4]) or "sem hora de nascimento",
        "Revolução solar": A["retornos"]["solar"]["texto"], "Retorno lunar": A["retornos"]["lunar"]["texto"],
        "Numerologia": f"dia pessoal {A['numerologia']['dia_pessoal']} ({A['numerologia']['tema']}) · mês {A['numerologia']['mes_pessoal']} · ano {A['numerologia']['ano_pessoal']}",
        "BaZi do dia": f"{A['bazi']['dia']['tronco']}{A['bazi']['dia']['ramo']} ({A['bazi']['dia']['elemento']} {A['bazi']['dia']['polaridade']}, {A['bazi']['dia']['animal']}) · {A['bazi']['relacao']}",
        "Tarô": f"Sol do dia: {A['taro']['sol']['maior']} / {A['taro']['sol']['menor']} · Lua: {A['taro']['lua']['maior']} / {A['taro']['lua']['menor']} · dia pessoal: {A['taro']['dia_pessoal']}"}})
    B.append({"id": "alvo_tabela", "tipo": "tabela", "titulo": f"Correspondências de {quando} (todas)",
              "colunas": ["Técnica", "Astro", "Aspecto", "Natal", "Casa natal", "Casa do astro", "Áreas", "De", "Exato", "Até", "Orbe", "Força"],
              "linhas": [[x["tecnica"], x["astro"], x["aspecto"] + " " + x["glifo"] + ("" if x["aplicando"] is None else (" aplicando" if x["aplicando"] else " separando")),
                          x["alvo"], x.get("casa_natal") or "–", x.get("casa_transito") or "–", ", ".join(x["areas"]), x.get("de", "—"), x.get("exato", "—"),
                          x.get("ate", "—"), E.fmt_grau(x["orbe"]), x["forca"]] for x in A["itens"]]})
    return B


def blocos_casal(c):
    A, Bm = c["A"], c["B"]
    na, nb = A["pessoa"]["nome"] or "A", Bm["pessoa"]["nome"] or "B"
    sig = E.SIGNOS
    af = sorted(c["areas"].items(), key=lambda kv: -kv[1]["nota"])
    forte = [x for x in c["aspectos"] if x["tom"] > 0][:10]
    tens = [x for x in c["aspectos"] if x["tom"] < 0][:8]
    L = []
    L.append({"id": "identidade", "tipo": "identidade", "titulo": "Nós Dois no Mapa", "nome": f"{na} & {nb}",
              "solar": {"rotulo": f"Sol de {na}", "valor": sig[A["sol"]][0], "glifo": sig[A["sol"]][1]},
              "lunar": {"rotulo": f"Sol de {nb}", "valor": sig[Bm["sol"]][0], "glifo": sig[Bm["sol"]][1], "provavel": False},
              "ascendente": None, "nascimento": f"Compatibilidade geral: {c['geral']}%"})
    L.append({"id": "relacao", "tipo": "paragrafo", "titulo": "Como vocês se encontram",
              "texto": f"{sig[A['sol']][0]} e {sig[Bm['sol']][0]}: {c['relacao_sois']}. Luas: {sig[A['lua']][0]} e {sig[Bm['lua']][0]}."})
    L.append({"id": "areas", "tipo": "barras", "titulo": "Áreas da relação", "itens": [(k, v["nota"], v["faixa"]) for k, v in af]})
    L.append({"id": "fortes", "tipo": "lista", "titulo": "Pontos fortes do casal",
              "itens": [(f"cf:{x['a']}{x['b']}{x['tipo']}", f"{NOMES[x['a']]} de {na} {x['glifo']} {NOMES[x['b']]} de {nb}: {T.ASPECTO_TXT[x['tipo']]}") for x in forte]})
    L.append({"id": "atritos", "tipo": "lista", "titulo": "Pontos de atrito",
              "itens": [(f"ca:{x['a']}{x['b']}{x['tipo']}", f"{NOMES[x['a']]} de {na} {x['glifo']} {NOMES[x['b']]} de {nb}: {T.ASPECTO_TXT[x['tipo']]}") for x in tens]})
    L.append({"id": "desafios", "tipo": "lista", "titulo": "Desafios do casal",
              "itens": [(f"cd:{i}", t) for i, t in enumerate([
                  f"Combinar o ritmo emocional ({T.LUA[A['lua']].split(' e ')[0]} × {T.LUA[Bm['lua']].split(' e ')[0]})",
                  "Dizer o que incomoda antes de virar mágoa", "Respeitar o que cada um precisa para se sentir seguro",
                  "Equilibrar tempo juntos e tempo próprio", "Não transformar diferença em disputa"])]})
    L.append({"id": "forca", "tipo": "paragrafo", "titulo": "A força da relação",
              "texto": f"A área mais harmoniosa é {af[0][0].lower()} ({af[0][1]['nota']}%). Usem isso como base quando o resto apertar."})
    L.append({"id": "lado", "tipo": "paragrafo", "titulo": "O lado delicado",
              "texto": f"A área que pede mais cuidado é {af[-1][0].lower()} ({af[-1][1]['nota']}%). Conversem sobre isso antes que vire hábito."})
    L.append({"id": "conselho", "tipo": "paragrafo", "titulo": "Conselho para o casal",
              "texto": "Escolham uma pergunta por semana (\"o que você precisa de mim agora?\") e respondam sem se defender."})
    comp = c["composto"]
    L.append({"id": "composto", "tipo": "quadro", "titulo": "Mapa composto (ponto médio)",
              "itens": {"Sol composto": comp["sol"]["signo_nome"], "Lua composta": comp["lua"]["signo_nome"], "Vênus composta": comp["ven"]["signo_nome"],
                        "Marte composto": comp["mar"]["signo_nome"], **({"Ascendente composto": c["composto_asc"]["signo_nome"]} if c["composto_asc"] else {})}})
    L.append({"id": "aspectos", "tipo": "tabela", "titulo": "Aspectos entre os dois mapas", "colunas": [f"{na}", "Aspecto", f"{nb}", "Orbe", "Leitura"],
              "linhas": [[NOMES[x["a"]], x["nome"] + " " + x["glifo"], NOMES[x["b"]], E.fmt_grau(x["orbe"]), T.ASPECTO_TXT[x["tipo"]]] for x in c["aspectos"][:16]]})
    if c["sobreposicao"]:
        L.append({"id": "sobrepos", "tipo": "tabela", "titulo": f"Planetas de {nb} nas casas de {na}", "colunas": ["Planeta", "Casa", "Tema"],
                  "linhas": [[s["planeta"], s["casa"], T.CASA_TEMA[s["casa"]]] for s in c["sobreposicao"]]})
    L.append({"id": "avisos", "tipo": "aviso", "titulo": "Avisos", "itens": c["avisos"] + A["avisos"] + Bm["avisos"]})
    return L


def blocos(dados, pesos=None):
    return {"natal": blocos_natal, "dia": blocos_dia, "casal": blocos_casal}[dados["modo"]](dados) if dados["modo"] != "natal" else blocos_natal(dados, pesos)
