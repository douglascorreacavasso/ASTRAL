# -*- coding: utf-8 -*-
"""ASTRAL · TÉCNICAS, parte 2 (Claude, 07/12/2026): o que o doug trouxe na lista do GPT e ainda faltava no motor.
Mapa dracônico e sinastria dracônica, mapas de persona (Peter Orban e Ingrid Zinnel), mapas divisionais védicos (vargas D1–D60, regras de
Parashara), estrelas fixas (catálogo curto embutido, precessão de 50,29"/ano), declinações (paralelos), revoluções planetárias (Sol a Saturno),
profecção mensal, fase da Lua progredida, sete idades de Ptolomeu, eclipse pré-natal, multicomposto do grupo e regentes esotéricos.
Cada função devolve (linhas, testemunhos) no mesmo formato de tecnicas.py, para entrar no cruzamento."""
import datetime
import math

from . import efemerides as E
from . import dados as D
from . import tecnicas as TC

N, SIG, _t, _lon, _sig, _dist, _grau, _casa, _n360 = TC.N, TC.SIG, TC._t, TC._lon, TC._sig, TC._dist, TC._grau, TC._casa, TC._n360
_tabela = TC._tabela

# ------------------------------------------------------------------ estrelas fixas: longitude eclíptica J2000 (graus) — catálogo curto, ±0,1°
ESTRELAS = [("Alcyone (Plêiades)", 60.00, "ambição, visão, perdas pelo excesso"), ("Algol", 56.17, "intensidade, perder a cabeça, força crua"),
            ("Aldebaran", 69.79, "integridade, sucesso com honra"), ("Rigel", 76.83, "ensino, habilidade técnica"),
            ("Capella", 81.85, "curiosidade, honrarias"), ("Betelgeuse", 88.75, "sucesso marcial, fortuna"),
            ("Sirius", 104.08, "brilho, fama, paixão"), ("Canopus", 104.97, "viagens, educação, liderança"),
            ("Castor", 110.23, "intelecto, escrita, altos e baixos"), ("Pollux", 113.22, "coragem, crueldade possível, esporte"),
            ("Procyon", 115.78, "ascensão rápida e queda rápida"), ("Regulus", 149.83, "realeza, sucesso se evitar a vingança"),
            ("Denebola", 171.62, "contra a corrente, críticas"), ("Vindemiatrix", 189.93, "colheita tardia, perdas"),
            ("Algorab", 193.45, "estratégia, cuidado com enganos"), ("Spica", 203.83, "dom, talento, proteção"),
            ("Arcturus", 204.23, "caminho próprio, prosperidade por mudança"), ("Zuben Elgenubi", 195.08, "reformas sociais, justiça"),
            ("Zuben Eschamali", 199.37, "ambição honrada"), ("Alphecca", 222.30, "dom artístico, honra"),
            ("Antares", 249.77, "intensidade, obsessão, coragem"), ("Ras Alhague", 262.43, "cura, saber oculto"),
            ("Centro Galáctico", 266.85, "visão maior, propósito coletivo"), ("Vega", 285.32, "carisma, arte, magia"),
            ("Altair", 301.78, "ousadia, ação rápida"), ("Deneb Algedi", 323.55, "lei, justiça, sabedoria"),
            ("Fomalhaut", 333.87, "ideal, sonho, risco de queda"), ("Deneb Adige", 335.33, "inteligência, idealismo"),
            ("Achernar", 345.32, "sucesso em cargos públicos, fé"), ("Markab", 353.48, "honra, riscos com fogo e lâmina"),
            ("Scheat", 359.37, "independência, infortúnio por teimosia")]
PRECESSAO = 50.29 / 3600.0          # graus por ano

# regentes esotéricos (Alice Bailey): o "regente da alma" do signo
ESOTERICO = ["mer", "Vulcano", "ven", "net", "sol", "lua", "ura", "mar", "Terra", "sat", "jup", "plu"]

# ------------------------------------------------------------------ vargas (Parashara)
MOVEL, FIXO = (0, 3, 6, 9), (1, 4, 7, 10)
VARGAS = [(2, "Hora", "recursos e riqueza"), (3, "Drekkana", "irmãos, iniciativa e coragem"), (4, "Chaturthamsha", "casa, imóveis e fortuna"),
          (7, "Saptamsha", "filhos e descendência"), (9, "Navamsha", "casamento, dharma e maturidade"), (10, "Dashamsha", "carreira"),
          (12, "Dwadashamsha", "pais e ancestralidade"), (16, "Shodashamsha", "confortos e veículos"), (20, "Vimshamsha", "práticas espirituais"),
          (24, "Chaturvimshamsha", "estudo e conhecimento"), (27, "Saptavimshamsha", "forças e fraquezas"), (30, "Trimshamsha", "adversidades"),
          (40, "Khavedamsha", "influências boas e ruins (linha materna)"), (45, "Akshavedamsha", "caráter (linha paterna)"),
          (60, "Shashtiamsha", "carma e temas profundos")]
RASHI_CURTO = ["Mes", "Vri", "Mit", "Kar", "Sim", "Kan", "Tul", "Vrc", "Dha", "Mak", "Kum", "Mee"]


def varga(lon_sideral, n):
    """Signo (0–11) do ponto no mapa divisional Dn, pelas regras de Parashara."""
    s = int(lon_sideral // 30) % 12
    g = lon_sideral % 30
    k = int(g // (30.0 / n))
    impar = s % 2 == 0                   # Áries (índice 0) é signo ímpar
    if n == 2:
        return (4 if k == 0 else 3) if impar else (3 if k == 0 else 4)
    if n == 3:
        return (s + 4 * k) % 12
    if n == 4:
        return (s + 3 * k) % 12
    if n == 7:
        return (s + k) % 12 if impar else (s + 6 + k) % 12
    if n == 9:
        ini = {"fogo": 0, "terra": 9, "ar": 6, "água": 3}[E.SIGNOS[s][2]]
        return (ini + k) % 12
    if n == 10:
        return (s + k) % 12 if impar else (s + 8 + k) % 12
    if n == 12:
        return (s + k) % 12
    if n in (16, 45):
        ini = 0 if s in MOVEL else (4 if s in FIXO else 8)
        return (ini + k) % 12
    if n == 20:
        ini = 0 if s in MOVEL else (8 if s in FIXO else 4)
        return (ini + k) % 12
    if n == 24:
        return ((4 if impar else 3) + k) % 12
    if n == 27:
        ini = {"fogo": 0, "terra": 3, "ar": 6, "água": 9}[E.SIGNOS[s][2]]
        return (ini + k) % 12
    if n == 30:
        tab = [(5, 0), (10, 10), (18, 8), (25, 2), (30, 6)] if impar else [(5, 1), (12, 5), (20, 11), (25, 9), (30, 7)]
        return next(sig for fim, sig in tab if g < fim)
    if n == 40:
        return ((0 if impar else 6) + k) % 12
    if n == 60:
        return (s + k) % 12
    return s


def quadro_sul(pontos_por_signo, titulo):
    """Quadro do sul da Índia (signos fixos nas casinhas, Peixes no canto de cima à esquerda), como nas imagens que o doug mandou."""
    pos = {11: (0, 0), 0: (0, 1), 1: (0, 2), 2: (0, 3), 10: (1, 0), 3: (1, 3), 9: (2, 0), 4: (2, 3), 8: (3, 0), 7: (3, 1), 6: (3, 2), 5: (3, 3)}
    cel = {}
    for s, (r, c) in pos.items():
        cel[(r, c)] = f'<div class="vg-c" style="grid-row:{r + 1};grid-column:{c + 1}"><small>{RASHI_CURTO[s]}</small>{"<br>".join(pontos_por_signo.get(s, []))}</div>'
    meio = f'<div class="vg-m" style="grid-row:2/4;grid-column:2/4">{titulo}</div>'
    return f'<div class="vg">{"".join(cel.values())}{meio}</div>'


# ------------------------------------------------------------------ utilidades de busca
def _cruzamento(corpo, alvo, jd0, passo, max_dias):
    """Primeiro instante depois de jd0 em que o corpo passa pela longitude alvo (para frente)."""
    f = lambda j: ((TC.L1(corpo, j) - alvo + 180) % 360) - 180
    a, va = jd0, f(jd0)
    for _ in range(int(max_dias / passo)):
        b = a + passo
        vb = f(b)
        if va < 0 <= vb and vb - va < 90:
            for _ in range(32):
                m = (a + b) / 2
                if f(m) < 0:
                    a = m
                else:
                    b = m
            return (a + b) / 2
        a, va = b, vb
    return None


def _lua_nova_antes(jd):
    el = lambda j: (TC.L1("lua", j) - TC.L1("sol", j)) % 360
    e0 = el(jd)
    a = jd - e0 / 12.19 - 2
    b = jd - max(0.0, e0 / 12.19 - 2)
    g = lambda j: ((el(j)) + 180) % 360 - 180
    for _ in range(40):
        m = (a + b) / 2
        if g(m) < 0:
            a = m
        else:
            b = m
    return (a + b) / 2


# ================================================================== extras por área
def extra1(mapa, ctx):
    """Mapas de persona: para cada ponto natal, o mapa do instante em que o Sol chega a esse grau no 1º ano de vida (no lugar do nascimento)."""
    out, tes = [], []
    if not mapa.get("hora_conhecida"):
        return [("Mapas de persona (Orban e Zinnel)", "Precisam da hora de nascimento.", None)], tes
    L = _lon(mapa)
    jd0, lat, lon = mapa["jd_ut"], float(mapa["pessoa"]["lat"]), float(mapa["pessoa"]["lon"])
    linhas = []
    for pid, tema in (("lua", "emocional"), ("mer", "intelectual"), ("ven", "afetiva"), ("mar", "instintiva"), ("jup", "filosófica"), ("sat", "disciplinadora"),
                      ("ura", "rebelde"), ("net", "imaginativa"), ("plu", "transformadora"), ("asc", "identidade exterior"), ("mc", "identidade pública")):
        ini = jd0 + ((L[pid] - L["sol"]) % 360) / 1.0197 - 2.5          # o Sol anda entre 0,95° e 1,02° por dia
        jd = _cruzamento("sol", L[pid], max(jd0 + 0.001, ini), 1.0, 8)
        if jd is None:
            continue
        pm = TC._mapa_jd(jd, lat, lon)
        Lp = _lon(pm)
        sol_c = next(p["casa"] for p in pm["pontos"] if p["id"] == "sol")
        linhas.append([f"{N[pid]} ({tema})", f"{E.jd_para_data(jd, mapa.get('fuso_usado', -3.0)):%d/%m/%Y}", SIG[_sig(Lp["asc"])], SIG[_sig(Lp["mc"])], f"casa {sol_c}", SIG[_sig(Lp["lua"])]])
        tes.append(_t("Mapas de persona", 1, sol_c, pid if pid in TC.SETE + TC.MODERNOS else None, 0, 0.5, f"persona {tema}: Sol na casa {sol_c}"))
    out.append(("Mapas de persona (Peter Orban e Ingrid Zinnel)", "Um mapa para cada parte da personalidade: o instante, depois do nascimento, em que o Sol chega ao grau "
                "daquele ponto. Ascendente e Meio do Céu de cada persona mostram como essa parte se apresenta.",
                _tabela(["Persona", "Data", "Ascendente", "Meio do Céu", "Sol", "Lua"], linhas)))
    return out, tes


def extra2(mapa, ctx):
    """Dwadashamsha (D12, pais e ancestrais) entra também na astrogenealogia."""
    L = _lon(mapa)
    jd = mapa["jd_ut"]
    linhas = []
    for pid in ("sol", "lua", "sat", "nod", "asc"):
        if pid in L:
            s = E.sideral(L[pid], jd)
            linhas.append([N[pid], SIG[int(s // 30)], SIG[varga(s, 12)]])
    return [("D12 védico (Dwadashamsha): pais e ancestrais", "Na tradição védica, o mapa D12 é o dos pais e da linhagem. Sol = pai, Lua = mãe.",
             _tabela(["Ponto", "Signo sideral", "Signo no D12"], linhas))], []


def extra3(mapa, ctx):
    out, tes = [], []
    outros = ctx.get("familia") or []
    if not outros:
        return out, tes
    L = _lon(mapa)
    b = outros[0]
    Lb = _lon(b)
    dra = {k: _n360(v - L["nod"]) for k, v in L.items() if k in TC.SETE + TC.MODERNOS + ("asc", "mc")}
    cont = []
    for a, la in dra.items():
        for k, lb in Lb.items():
            if k in TC.SETE + ("asc", "mc") and _dist(la, lb) <= 2:
                cont.append([f"seu {N[a]} dracônico", N[k] + f" de {b['pessoa'].get('nome')}", f"{_dist(la, lb):.1f}°"])
                tes.append(_t("Sinastria dracônica", 3, 7, a if a in TC.SETE else None, 0, 0.8, f"dracônico {N[a]} × {N[k]}"))
    out.append((f"Sinastria dracônica com {b['pessoa'].get('nome')}", "Seu mapa da alma (dracônico) sobre o mapa natal da outra pessoa: contatos até 2° "
                "são lidos como ligação de propósito.", _tabela(["Seu ponto", "Ponto da outra pessoa", "Orbe"], cont) if cont else None))
    todos = [mapa] + outros
    if len(todos) >= 3:
        lin = []
        for pid in ("sol", "lua", "mer", "ven", "mar", "jup", "sat"):
            xs = [math.cos(math.radians(_lon(m)[pid])) for m in todos]
            ys = [math.sin(math.radians(_lon(m)[pid])) for m in todos]
            med = _n360(math.degrees(math.atan2(sum(ys), sum(xs))))
            lin.append([N[pid], TC._gs(med)])
        out.append((f"Mapa multicomposto do grupo ({len(todos)} pessoas)", "Ponto médio de cada planeta entre todos do grupo (média circular).",
                    _tabela(["Planeta", "Posição do grupo"], lin)))
    return out, tes


def extra4(mapa, ctx):
    L = _lon(mapa)
    out, tes = [], []
    # dracônico
    nn = L["nod"]
    lin = []
    for pid in ("sol", "lua", "mer", "ven", "mar", "jup", "sat", "ura", "net", "plu", "asc", "mc"):
        if pid in L:
            d = _n360(L[pid] - nn)
            lin.append([N[pid], TC._gs(L[pid]), TC._gs(d)])
    sol_d, asc_d = _n360(L["sol"] - nn), (_n360(L["asc"] - nn) if "asc" in L else None)
    out.append(("Mapa dracônico (o \"mapa da alma\")", f"Fórmula: posição dracônica = posição natal − Nodo Norte (o nodo vai para 0° de Áries). Sol dracônico em <b>{SIG[_sig(sol_d)]}</b>"
                + (f", Ascendente dracônico em <b>{SIG[_sig(asc_d)]}</b>" if asc_d is not None else "") + ". As distâncias entre os planetas não mudam; mudam os signos.",
                _tabela(["Ponto", "Signo natal", "Posição dracônica"], lin)))
    # pontos dracônicos que caem sobre pontos natais
    for pid in ("sol", "lua", "ven", "mar", "jup", "sat"):
        d = _n360(L[pid] - nn)
        for k in ("sol", "lua", "asc", "mc"):
            if k in L and _dist(d, L[k]) <= 1.5:
                tes.append(_t("Dracônico", 4, _casa(mapa, L[k]), pid, 0, 0.8, f"{N[pid]} dracônico sobre {N[k]}"))
    # regente esotérico
    if "asc" in L:
        r = ESOTERICO[_sig(L["asc"])]
        out.append(("Regente esotérico (Alice Bailey)", f"Ascendente em {SIG[_sig(L['asc'])]}: o regente da alma é <b>{N.get(r, r)}</b> "
                    f"(o regente comum é {N[TC.regente(_sig(L['asc']))]}). Na astrologia esotérica, ele mostra o propósito por trás da personalidade.", None))
        if r in N:
            tes.append(_t("Regente esotérico", 4, _casa(mapa, L[r]), r, 0, 0.7, "regente da alma"))
    # eclipse pré-natal (solar): última Lua nova antes do nascimento com o Sol perto do eixo dos nodos
    jd = mapa["jd_ut"]
    achado = None
    for _ in range(14):
        ln = _lua_nova_antes(jd)
        so, no = TC.L1("sol", ln), TC.L1("nod", ln)
        if min(_dist(so, no), _dist(so, (no + 180) % 360)) <= 17.0:
            achado = (ln, so)
            break
        jd = ln - 1
    if achado:
        ln, lon = achado
        casa = _casa(mapa, lon)
        perto = [N[k] for k in ("sol", "lua", "mer", "ven", "mar", "jup", "sat", "asc", "mc") if k in L and _dist(L[k], lon) <= 3]
        out.append(("Eclipse solar pré-natal", f"O último eclipse do Sol antes do nascimento foi em {TC._dt(ln)} a {TC._gs(lon)}"
                    + (f", na sua casa {casa}" if casa else "") + (f", sobre {', '.join(perto)}" if perto else "") + ". Na tradição, mostra o tema que a pessoa veio resolver.", None))
        if casa:
            tes.append(_t("Eclipse pré-natal", 4, casa, None, 0, 1.0, "eclipse pré-natal"))
    # estrelas fixas
    ano = int(mapa["pessoa"]["data"][:4])
    est = []
    for nome, lon0, sent in ESTRELAS:
        lon = _n360(lon0 + (ano - 2000) * PRECESSAO)
        for pid in ("sol", "lua", "mer", "ven", "mar", "jup", "sat", "asc", "mc", "nod"):
            if pid in L and _dist(L[pid], lon) <= 1.0:
                est.append([nome, N[pid], f"{_dist(L[pid], lon):.2f}°", sent])
                tes.append(_t("Estrelas fixas", 4, _casa(mapa, L[pid]), pid if pid in TC.SETE else None, 0, 0.9, f"{N[pid]} em {nome}"))
    out.append(("Estrelas fixas (conjunção até 1°)", "Catálogo curto das estrelas mais usadas, com a precessão até o ano do nascimento.",
                _tabela(["Estrela", "Ponto", "Orbe", "Tradição"], est) if est else None))
    return out, tes


def extra5(mapa, ctx):
    L, hoje = _lon(mapa), ctx["hoje"]
    out, tes = [], []
    dn = TC._data_nasc(mapa)
    idade_f = (hoje - dn).days / 365.25
    # profecção mensal
    if "asc" in L:
        pr = TC.profeccao(mapa, hoje)
        ult = datetime.date(hoje.year if (hoje.month, hoje.day) >= (dn.month, dn.day) else hoje.year - 1, dn.month, min(dn.day, 28))
        meses = (hoje.year - ult.year) * 12 + hoje.month - ult.month - (1 if hoje.day < ult.day else 0)
        sm = (pr["signo"] + meses) % 12
        out.append(("Profecção mensal", f"Mês {meses + 1} do ano pessoal: signo de {SIG[sm]}, senhor do mês <b>{N[TC.REGENTE[sm]]}</b>.", None))
        ctx.setdefault("senhores", []).append(("Profecção mensal", TC.REGENTE[sm], "mês atual"))
    # sete idades de Ptolomeu
    idades = [(4, "lua", "infância, crescer e ser cuidado"), (14, "mer", "aprender e falar"), (22, "ven", "afeto e desejo"), (41, "sol", "afirmação e carreira"),
              (56, "mar", "ambição e esforço"), (68, "jup", "colheita e sabedoria"), (999, "sat", "recolhimento")]
    pl, txt = next((p, t) for lim, p, t in idades if idade_f < lim)
    out.append(("Sete idades de Ptolomeu", f"Aos {int(idade_f)} anos você está na idade de <b>{N[pl]}</b>: {txt}.", None))
    ctx.setdefault("senhores", []).append(("Idades de Ptolomeu", pl, "idade da vida"))
    # fase da Lua progredida
    jd_p = mapa["jd_ut"] + idade_f
    ang = (TC.L1("lua", jd_p) - TC.L1("sol", jd_p)) % 360
    fases = ["Lua nova (começo de ciclo)", "crescente (lutar pelo novo)", "quarto crescente (crise de ação)", "gibosa (ajustar)", "cheia (colher e ver claro)",
             "disseminadora (ensinar)", "quarto minguante (crise de consciência)", "balsâmica (soltar e preparar)"]
    f = fases[int(ang // 45)]
    falta = (360 - ang) / 12.19 * 1.0
    out.append(("Fase da Lua progredida (ciclo de ~30 anos)", f"Fase atual: <b>{f}</b> ({ang:.0f}° entre Sol e Lua progredidos). "
                f"Próxima Lua nova progredida em cerca de {(360 - ang) / 12.2:.1f} anos.", None))
    # revoluções planetárias
    jd_h = E.jd_de(hoje.year, hoje.month, hoje.day, 12)
    lin = []
    for c, passo, maxd in (("sol", 1, 370), ("lua", 0.5, 30), ("mer", 1, 420), ("ven", 1, 600), ("mar", 2, 800), ("jup", 5, 4400), ("sat", 10, 10800)):
        r = _cruzamento(c, L[c], jd_h, passo, maxd)
        if r:
            lin.append([f"Revolução de {N[c]}", TC._dt(r)])
    out.append(("Revoluções planetárias (próximo retorno de cada planeta ao lugar do nascimento)", "Cada retorno abre um ciclo do tema daquele planeta "
                "(Mercúrio: ideias e contratos; Vênus: amor e dinheiro; Marte: energia e brigas).", _tabela(["Revolução", "Data (hora de Brasília)"], lin)))
    return out, tes


def extra9(mapa, ctx):
    out, tes = [], []
    jd = mapa["jd_ut"]
    dec = {}
    for c in ("sol", "lua", "mer", "ven", "mar", "jup", "sat", "ura", "net", "plu"):
        try:
            dec[c] = E.equatorial(c, jd)[1]
        except Exception:
            pass
    lin = []
    ids = list(dec)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            if abs(dec[a] - dec[b]) <= 1.0:
                lin.append([N[a], "paralelo", N[b], f"{abs(dec[a] - dec[b]):.2f}°"])
                tes.append(_t("Declinações", 9, _casa(mapa, _lon(mapa)[a]), a if a in TC.SETE else None, 0, 0.5, f"paralelo {N[a]}–{N[b]}"))
            elif abs(dec[a] + dec[b]) <= 1.0:
                lin.append([N[a], "contraparalelo", N[b], f"{abs(dec[a] + dec[b]):.2f}°"])
    fora = [N[c] for c, d in dec.items() if abs(d) > 23.44]
    out.append(("Declinações: paralelos e contraparalelos", "Planetas na mesma declinação (norte ou sul do equador) agem como uma conjunção escondida; "
                "contraparalelo, como uma oposição." + (f" Fora dos limites (além de 23,44°): {', '.join(fora)} — energia sem freio, original." if fora else ""),
                _tabela(["Planeta", "Tipo", "Planeta", "Diferença"], lin) if lin else None))
    return out, tes


def area13(mapa, ctx):
    """Védica: mapas divisionais (vargas) — signos siderais (Lahiri) divididos pelas regras de Parashara."""
    out, tes = [], []
    L = _lon(mapa)
    jd = mapa["jd_ut"]
    ids = [k for k in ("asc", "sol", "lua", "mar", "mer", "jup", "ven", "sat", "nod", "nos") if k in L]
    curto = {"asc": "Asc", "sol": "Sol", "lua": "Lua", "mar": "Mar", "mer": "Mer", "jup": "Jup", "ven": "Ven", "sat": "Sat", "nod": "Rahu", "nos": "Ketu"}
    sid = {k: E.sideral(L[k], jd) for k in ids}
    d1 = {}
    for k in ids:
        d1.setdefault(int(sid[k] // 30), []).append(curto[k])
    quadros = [quadro_sul(d1, "Rashi<br>(D-1)")]
    tab = []
    vargottama = [N[k] for k in ids if int(sid[k] // 30) == varga(sid[k], 9)]
    for n, nome, tema in VARGAS:
        por = {}
        for k in ids:
            por.setdefault(varga(sid[k], n), []).append(curto[k])
        quadros.append(quadro_sul(por, f"{nome}<br>(D-{n})"))
        tab.append([f"D{n}", nome, tema] + [SIG[varga(sid[k], n)][:3] for k in ids])
    out.append(("Mapas divisionais (vargas) — quadro do sul da Índia", f"Zodíaco sideral (Lahiri). Cada mapa divide o signo em n partes com regras próprias "
                f"(não é o mesmo que os harmônicos ocidentais). Vargottama (mesmo signo no D1 e no D9, sinal de força): {', '.join(vargottama) or 'nenhum'}.",
                {"html": '<div class="vg-grade">' + "".join(quadros) + "</div>"}))
    out.append(("Tabela dos vargas", "", _tabela(["Mapa", "Nome", "Tema"] + [curto[k] for k in ids], tab)))
    for k in ids:
        if k in TC.SETE and int(sid[k] // 30) == varga(sid[k], 9):
            tes.append(_t("Vargottama (D1 = D9)", 13, _casa(mapa, L[k]), k, 1, 1.0, f"{N[k]} vargottama"))
        if k in TC.SETE:
            d10 = varga(sid[k], 10)
            if TC.REGENTE[d10] == k:
                tes.append(_t("Dashamsha (D10)", 13, 10, k, 1, 0.8, f"{N[k]} em domicílio no D10"))
    return out, tes


EXTRAS = {1: extra1, 2: extra2, 3: extra3, 4: extra4, 5: extra5, 9: extra9}
