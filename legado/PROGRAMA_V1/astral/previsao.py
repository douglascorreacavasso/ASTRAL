# -*- coding: utf-8 -*-
"""ASTRAL · itens da lista de domingo (v8.2) que faltavam: leitura por ponto com código B-xxxx, configurações do mapa (T-quadrado etc.),
trânsitos com início/exato/fim, calendário do mês, progressões, arco solar, revolução solar e grade de áreas no tempo.
Tudo calculado pelas efemérides próprias; texto com palavras próprias, combinado por regra (ponto × signo, ponto × casa, aspecto × par)."""
import datetime
from . import dados as D, efemerides as E, textos as T

LENTOS = ("jup", "sat", "ura", "net", "plu")
ALVOS = ("sol", "lua", "mer", "ven", "mar", "jup", "sat", "asc", "mc")
ORBE_TRANS = {"jup": 2.0, "sat": 2.0, "ura": 1.5, "net": 1.5, "plu": 1.5}
ANG = {"conj": 0, "opos": 180, "quad": 90, "trig": 120, "sext": 60}
AREAS4 = {"Dinheiro": ("jup", "ven", "sat", "plu"), "Profissão": ("sat", "sol", "mc", "jup"), "Amor": ("ven", "lua", "mar"), "Saúde": ("mar", "sol", "lua", "sat")}


def _jd_dia(d, h=12.0):
    return E.jd_de(d.year, d.month, d.day, h)


def _lon(cid, jd):
    return E._lon_corpo(cid, E.jd_tt(jd))


def _dif(a, b):
    return ((a - b + 180) % 360) - 180


# ------------------------------------------------------------------ leitura por ponto (códigos B-xxxx)
PONTOS_LEITURA = ["sol", "lua", "asc", "mer", "ven", "mar", "jup", "sat", "ura", "net", "plu", "mc", "nod"]


def leitura_pontos(mapa):
    out = []
    ids = [p["id"] for p in D_pontos(mapa)]
    for pid in PONTOS_LEITURA:
        p = next((x for x in mapa["pontos"] if x["id"] == pid), None)
        if not p:
            continue
        pi, si = PONTOS_LEITURA.index(pid), p["signo"]
        s = T.S[si]
        casa = p.get("casa")
        txt = (f"{p['nome']} em {p['signo_nome']}: o tema de {T.PLANETA_TEMA[pid]} se expressa {T.ESTILO_SIGNO[si]}. "
               f"{p['signo_nome']} traz {T.ELEMENTO_TXT[E.SIGNOS[si][2]]} e {T.MODO_TXT[E.SIGNOS[si][3]]}; palavras-chave: {', '.join(s['pal']).lower()}.")
        if pid == "sol":
            txt += f" Aqui você {s['ess']}."
        if pid == "lua":
            txt += f" Emocionalmente, {T.LUA[si]}."
        if pid == "asc":
            txt += f" Primeira impressão: {T.ASC[si]}."
        if p["retro"]:
            txt += " Retrógrado: o tema é vivido mais por dentro, com revisão antes de agir."
        itens = [(f"B-{pi:02d}{si:02d}", txt)]
        if casa:
            itens.append((f"B-{pi:02d}C{casa:02d}", f"Na casa {casa} ({T.CASA_TEMA[casa]}): é nesse campo da vida que {p['nome']} se mostra mais."))
        asp = [a for a in mapa["aspectos"] if pid in (a["a"], a["b"]) and "nod" not in (a["a"], a["b"]) and "lil" not in (a["a"], a["b"])][:3]
        for a in asp:
            outro = a["b"] if a["a"] == pid else a["a"]
            out_i = ids.index(outro) if outro in ids else 0
            itens.append((f"B-A{pi:02d}{out_i:02d}{a['tipo']}", f"{p['nome']} {a['glifo']} {D.NOMES[outro]} (orbe {E.fmt_grau(a['orbe'])}): {T.ASPECTO_TXT[a['tipo']]}."))
        out.append({"ponto": p["nome"], "camada": "signo" + (" · casa" if casa else "") + (" · aspectos" if asp else ""), "itens": itens})
    return out


def D_pontos(mapa):
    return mapa["pontos"]


# ------------------------------------------------------------------ configurações do mapa
def configuracoes(mapa):
    P = {p["id"]: p for p in mapa["pontos"] if p["id"] not in ("asc", "mc", "nod", "lil")}
    A = {frozenset((a["a"], a["b"])): a["tipo"] for a in mapa["aspectos"] if a["a"] in P and a["b"] in P}
    res = []
    ids = list(P)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if A.get(frozenset((a, b))) == "opos":
                for c in ids:
                    if c not in (a, b) and A.get(frozenset((a, c))) == "quad" and A.get(frozenset((b, c))) == "quad":
                        res.append(("T-quadrado", f"{D.NOMES[a]} ☍ {D.NOMES[b]} com ápice em {D.NOMES[c]}", "tensão que pede ação no ponto do ápice"))
    for i, a in enumerate(ids):
        for j in range(i + 1, len(ids)):
            for k in range(j + 1, len(ids)):
                x, y, z = ids[i], ids[j], ids[k]
                if A.get(frozenset((x, y))) == A.get(frozenset((y, z))) == A.get(frozenset((x, z))) == "trig":
                    res.append(("Grande trígono", f"{D.NOMES[x]}, {D.NOMES[y]} e {D.NOMES[z]}", "talento que flui; cuidado com a acomodação"))
    for s in range(12):
        no = [D.NOMES[i] for i in ids if P[i]["signo"] == s]
        if len(no) >= 3:
            res.append(("Stellium", f"{len(no)} pontos em {E.SIGNOS[s][0]}: {', '.join(no)}", "muita energia concentrada nesse signo"))
    for a in ids:
        for b in ids:
            for c in ids:
                if len({a, b, c}) == 3 and b < c and A.get(frozenset((b, c))) == "sext" and A.get(frozenset((a, b))) == "quin" and A.get(frozenset((a, c))) == "quin":
                    res.append(("Yod", f"{D.NOMES[b]} ⚹ {D.NOMES[c]} apontando para {D.NOMES[a]}", "ajuste constante; sensação de missão específica"))
    ger = [(a, b) for a in ("ura", "net", "plu") for b in ("ura", "net", "plu") if a < b and A.get(frozenset((a, b))) == "conj"]
    for a, b in ger:
        res.append(("Conjunção de geração", f"{D.NOMES[a]} ☌ {D.NOMES[b]}", "marca de geração: vale para todos os nascidos nessa época"))
    return res


# ------------------------------------------------------------------ trânsitos com início / exato / fim
def transitos_ativos(mapa, hoje, antes=300, depois=300, passo=2):
    alvos = [p for p in mapa["pontos"] if p["id"] in ALVOS]
    d0 = hoje - datetime.timedelta(days=antes)
    n = (antes + depois) // passo + 1
    series = {c: [(_lon(c, _jd_dia(d0 + datetime.timedelta(days=i * passo)))) for i in range(n)] for c in LENTOS}
    eventos = []
    for c in LENTOS:
        for al in alvos:
            for k, ang in ANG.items():
                orb = ORBE_TRANS[c]
                alvo = (al["lon"] + ang) % 360 if k != "conj" else al["lon"]
                alvos2 = {alvo, (al["lon"] - ang) % 360}
                for alv in alvos2:
                    dist = [abs(_dif(l, alv)) for l in series[c]]
                    i = 0
                    while i < n:
                        if dist[i] <= orb:
                            j = i
                            while j + 1 < n and dist[j + 1] <= orb:
                                j += 1
                            im = min(range(i, j + 1), key=lambda t: dist[t])
                            eventos.append({"planeta": c, "aspecto": k, "alvo": al["id"], "ini": d0 + datetime.timedelta(days=i * passo), "exato": d0 + datetime.timedelta(days=im * passo),
                                            "fim": d0 + datetime.timedelta(days=j * passo), "orbe_min": round(dist[im], 2)})
                            i = j + 1
                        else:
                            i += 1
    seen, out = set(), []
    for e in sorted(eventos, key=lambda x: (x["ini"], x["planeta"])):
        ch = (e["planeta"], e["aspecto"], e["alvo"], e["exato"])
        if ch in seen:
            continue
        seen.add(ch)
        out.append(e)
    return out


def frase_transito(e):
    tom = T.ASPECTO_TOM[e["aspecto"]]
    plan = D.NOMES[e["planeta"]]
    tema = T.PLANETA_TEMA[e["planeta"]]
    alvo = D.NOMES[e["alvo"]]
    base = {1: "apoio e abertura", 0: "intensificação", -1: "pressão que pede ajuste"}[1 if tom > 0 else (0 if tom == 0 else -1)]
    if e["aspecto"] == "conj" and e["planeta"] in ("sat", "plu"):
        base = "pressão que pede maturidade"
    return f"{plan} {D.GLIFO_ASP[e['aspecto']]} {alvo} natal: {base} em {tema}, aplicado a {T.PLANETA_TEMA.get(e['alvo'], 'ponto do mapa')}."


# ------------------------------------------------------------------ grade 4 áreas × passado/presente/futuro
def grade_areas(mapa, hoje):
    ev = transitos_ativos(mapa, hoje, antes=730, depois=730, passo=3)
    grade = {a: {"Passado": [], "Presente": [], "Futuro": []} for a in AREAS4}
    for e in ev:
        for area, pls in AREAS4.items():
            if e["planeta"] in pls or e["alvo"] in pls:
                col = "Presente" if e["ini"] <= hoje <= e["fim"] else ("Passado" if e["fim"] < hoje else "Futuro")
                grade[area][col].append(e)
    for a in grade:
        for c in grade[a]:
            lst = grade[a][c]
            lst.sort(key=lambda e: e["orbe_min"])
            grade[a][c] = lst[:2]
    return grade


# ------------------------------------------------------------------ calendário do mês
def calendario_mes(ano, mes):
    d0 = datetime.date(ano, mes, 1)
    d1 = (d0 + datetime.timedelta(days=32)).replace(day=1)
    n = (d1 - d0).days
    ev = []
    ant = {c: None for c in ("sol", "lua", "mer", "ven", "mar", "jup", "sat")}
    prev = None
    for i in range(-1, n + 1):
        d = d0 + datetime.timedelta(days=i)
        jd = _jd_dia(d, 12.0)
        L = {c: _lon(c, jd) for c in ant}
        Lm = {c: _lon(c, jd + 0.5) for c in ("mer", "ven", "mar", "jup", "sat")}
        cur = {"fase": (L["lua"] - L["sol"]) % 360, "sol_signo": E.signo_idx(L["sol"]), "vel": {c: _dif(Lm[c], L[c]) for c in Lm}}
        if prev and d0 <= d < d1:
            for lim, nome in ((0, "Lua nova"), (90, "Quarto crescente"), (180, "Lua cheia"), (270, "Quarto minguante")):
                if (prev["fase"] - lim + 180) % 360 - 180 < 0 <= (cur["fase"] - lim + 180) % 360 - 180 and abs((cur["fase"] - prev["fase"] + 180) % 360 - 180) < 30:
                    ev.append((d, nome, f"em {E.SIGNOS[E.signo_idx(L['lua'])][0]}"))
            if cur["sol_signo"] != prev["sol_signo"]:
                ev.append((d, "Sol entra em " + E.SIGNOS[cur["sol_signo"]][0], "início de uma estação do zodíaco"))
            for c in cur["vel"]:
                if prev["vel"][c] > 0 > cur["vel"][c]:
                    ev.append((d, f"{D.NOMES[c]} fica retrógrado", "revisar, confirmar por escrito" if c == "mer" else "tema desse planeta pede revisão"))
                if prev["vel"][c] < 0 < cur["vel"][c]:
                    ev.append((d, f"{D.NOMES[c]} volta a andar direto", "retomar com cuidado"))
        prev = cur
    return sorted(ev, key=lambda x: x[0])


# ------------------------------------------------------------------ progressões, arco solar, revolução solar
def _jd_nasc(mapa):
    return mapa["jd_ut"]


def progressoes(mapa, alvo):
    a, m, d = [int(x) for x in mapa["pessoa"]["data"].split("-")]
    idade = (alvo - datetime.date(a, m, d)).days / 365.2422
    jd = _jd_nasc(mapa) + idade
    pos = E.posicoes(jd)
    natal = {p["id"]: p for p in mapa["pontos"]}
    prog = []
    for c in ("sol", "lua", "mer", "ven", "mar"):
        lon = pos[c][0]
        prog.append({"id": c, "nome": D.NOMES[c], "lon": lon, "signo": E.SIGNOS[E.signo_idx(lon)][0], "grau": E.fmt_grau(lon)})
    asp = []
    for p in prog:
        for n in natal.values():
            r = D._asp(p["lon"], n["lon"], 0.2, ("conj", "opos", "quad", "trig", "sext"))
            if r and n["id"] not in ("lil", "nod"):
                asp.append(f"{p['nome']} progredido {D.GLIFO_ASP[r[0]]} {n['nome']} natal (orbe {E.fmt_grau(r[1])})")
    arco = (pos["sol"][0] - natal["sol"]["lon"]) % 360
    arcos = [{"nome": p["nome"], "lon": (p["lon"] + arco) % 360, "signo": E.SIGNOS[E.signo_idx(p["lon"] + arco)][0], "grau": E.fmt_grau(p["lon"] + arco)}
             for p in mapa["pontos"] if p["id"] in ("sol", "lua", "mer", "ven", "mar", "jup", "sat", "asc", "mc")]
    return {"idade": round(idade, 2), "progredidos": prog, "aspectos": asp, "arco": round(arco, 2), "arco_solar": arcos}


def revolucao_solar(mapa, ano):
    lon_n = [p for p in mapa["pontos"] if p["id"] == "sol"][0]["lon"]
    a, m, d = [int(x) for x in mapa["pessoa"]["data"].split("-")]
    lo = E.jd_de(ano, m, d, 0.0) - 2
    hi = lo + 4
    f = lambda jd: _dif(_lon("sol", jd), lon_n)
    for _ in range(40):
        mid = (lo + hi) / 2
        if f(mid) < 0:
            lo = mid
        else:
            hi = mid
    jd = (lo + hi) / 2
    lat, lon = float(mapa["pessoa"]["lat"]), float(mapa["pessoa"]["lon"])
    pos = E.posicoes(jd)
    cas = E.casas(jd, lat, lon, mapa.get("sistema_casas") or "placidus") if mapa["hora_conhecida"] else None
    cus = cas["cuspides"] if cas else None
    pts = [D._pto(i, D.NOMES[i], pos[i][0], pos[i][1], cus) for i in pos]
    if cas:
        pts += [D._pto("asc", "Ascendente", cas["asc"], 0, cus), D._pto("mc", "Meio do Céu", cas["mc"], 0, cus)]
    z = int(jd + 0.5)
    ut = datetime.datetime(2000, 1, 1, 12) + datetime.timedelta(days=jd - 2451545.0)
    return {"quando_ut": ut.strftime("%d/%m/%Y %H:%M UT"), "pontos": pts, "asc": E.SIGNOS[E.signo_idx(cas["asc"])][0] if cas else None}
