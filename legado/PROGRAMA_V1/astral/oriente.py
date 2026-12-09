# -*- coding: utf-8 -*-
"""ASTRAL · tradições do Oriente (Claude, 20/11/2026), 100% offline.
VÉDICA (Jyotish): zodíaco sideral com ayanamsa de Lahiri (igual ao SIDM_LAHIRI da Swiss Ephemeris), signos (rashis), casas de signo inteiro a
partir do ascendente sideral (lagna), as 27 nakshatras com pada e regente, e o Vimshottari dasha (mahadasha e antardasha) a partir da Lua.
CHINESA: mapa do ano (animal e elemento pelo Li Chun), relações do ramo do ano com os ramos do BaZi da pessoa (choque, harmonia de seis,
trindade, dano, mesmo ramo = Tai Sui) e Ki das 9 estrelas (estrela do nascimento e do ano)."""
import datetime
from . import efemerides as E
from . import tradicoes as TR

RASHIS = ["Mesha (Áries)", "Vrishabha (Touro)", "Mithuna (Gêmeos)", "Karka (Câncer)", "Simha (Leão)", "Kanya (Virgem)", "Tula (Libra)",
          "Vrishchika (Escorpião)", "Dhanu (Sagitário)", "Makara (Capricórnio)", "Kumbha (Aquário)", "Meena (Peixes)"]
NAKSHATRAS = ["Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra", "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni",
              "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha", "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha", "Shravana",
              "Dhanishta", "Shatabhisha", "Purva Bhadrapada", "Uttara Bhadrapada", "Revati"]
DASHA_ORDEM = ["Ketu", "Vênus", "Sol", "Lua", "Marte", "Rahu", "Júpiter", "Saturno", "Mercúrio"]
DASHA_ANOS = {"Ketu": 7, "Vênus": 20, "Sol": 6, "Lua": 10, "Marte": 7, "Rahu": 18, "Júpiter": 16, "Saturno": 19, "Mercúrio": 17}
ANO_DASHA = 365.25          # dias por ano no dasha (convenção mais usada)
GRAHAS = [("sol", "Surya (Sol)"), ("lua", "Chandra (Lua)"), ("mar", "Mangala (Marte)"), ("mer", "Budha (Mercúrio)"), ("jup", "Guru (Júpiter)"),
          ("ven", "Shukra (Vênus)"), ("sat", "Shani (Saturno)"), ("nod", "Rahu (nodo norte)")]
BENEFICO = {"Júpiter": 1, "Vênus": 1, "Mercúrio": 0.5, "Lua": 0.5, "Sol": -0.3, "Marte": -0.7, "Saturno": -0.8, "Rahu": -0.6, "Ketu": -0.5}
KARAKA = {"Vênus": ("Amor", "Finanças"), "Júpiter": ("Finanças", "Viagens", "Decisões"), "Saturno": ("Trabalho",), "Marte": ("Saúde", "Trabalho"),
          "Sol": ("Trabalho", "Decisões"), "Lua": ("Amor", "Saúde"), "Mercúrio": ("Decisões", "Viagens", "Trabalho"), "Rahu": ("Viagens", "Finanças"),
          "Ketu": ("Saúde", "Decisões")}


def _data(jd_ut, fuso):
    return E.jd_para_data(jd_ut, fuso)


def vedico(mapa):
    """Mapa védico: posições siderais, lagna, casas de signo inteiro, nakshatras e Vimshottari dasha."""
    jd = mapa["jd_ut"]
    fu = mapa["fuso_usado"]
    ayan = E.ayanamsa_lahiri(jd)
    pts = {p["id"]: p for p in mapa["pontos"]}
    lagna = E.sideral(pts["asc"]["lon"], jd) if "asc" in pts else None
    out = []
    for cid, nome in GRAHAS + [("ketu", "Ketu (nodo sul)")] + ([("asc", "Lagna (ascendente)")] if lagna is not None else []):
        lon_t = (pts["nod"]["lon"] + 180) % 360 if cid == "ketu" else pts[cid]["lon"]
        s = E.sideral(lon_t, jd)
        r = int(s // 30)
        nk = int(s // (360 / 27))
        pada = int((s % (360 / 27)) // (360 / 108)) + 1
        casa = ((r - int(lagna // 30)) % 12) + 1 if lagna is not None else None
        out.append({"id": cid, "nome": nome, "lon": round(s, 4), "grau": E.fmt_grau(s), "rashi": RASHIS[r], "casa": casa,
                    "nakshatra": NAKSHATRAS[nk], "pada": pada, "regente_nak": DASHA_ORDEM[nk % 9], "retro": pts.get(cid, {}).get("retro", False)})
    # Vimshottari a partir da Lua
    lua = next(x for x in out if x["id"] == "lua")["lon"]
    nk = int(lua // (360 / 27))
    feito = (lua % (360 / 27)) / (360 / 27)
    i0 = nk % 9
    nasc = _data(jd, fu)
    inicio = nasc - datetime.timedelta(days=feito * DASHA_ANOS[DASHA_ORDEM[i0]] * ANO_DASHA)
    dashas, t = [], inicio
    for k in range(9 + 1):
        senhor = DASHA_ORDEM[(i0 + k) % 9]
        dur = DASHA_ANOS[senhor] * ANO_DASHA
        sub, ts = [], t
        for j in range(9):
            s2 = DASHA_ORDEM[(i0 + k + j) % 9]
            d2 = dur * DASHA_ANOS[s2] / 120.0
            sub.append({"senhor": s2, "ini": ts, "fim": ts + datetime.timedelta(days=d2)})
            ts += datetime.timedelta(days=d2)
        dashas.append({"senhor": senhor, "ini": t, "fim": t + datetime.timedelta(days=dur), "antardashas": sub})
        t += datetime.timedelta(days=dur)
    return {"ayanamsa": round(ayan, 6), "ayanamsa_txt": f"Lahiri {E.fmt_grau(ayan, True)} (graus {int(ayan)})", "lagna": lagna, "pontos": out,
            "nakshatra_lua": {"nome": NAKSHATRAS[nk], "regente": DASHA_ORDEM[i0], "percorrido": round(feito, 4),
                              "saldo_anos": round((1 - feito) * DASHA_ANOS[DASHA_ORDEM[i0]], 3)},
            "dashas": dashas}


def dasha_em(ved, quando):
    """(mahadasha, antardasha) vigentes no datetime dado."""
    for md in ved["dashas"]:
        if md["ini"] <= quando < md["fim"]:
            ad = next((a for a in md["antardashas"] if a["ini"] <= quando < a["fim"]), None)
            return md, ad
    return None, None


# ------------------------------------------------------------------ chinesa: mapa do ano
CHOQUE = 6
SEIS_HARMONIAS = [{0, 1}, {2, 11}, {3, 10}, {4, 9}, {5, 8}, {6, 7}]
TRINDADES = [({8, 0, 4}, "Água"), ({11, 3, 7}, "Madeira"), ({2, 6, 10}, "Fogo"), ({5, 9, 1}, "Metal")]
DANOS = [{0, 7}, {1, 6}, {2, 5}, {3, 4}, {8, 11}, {9, 10}]
KI = {1: ("Água", "1 Branco"), 2: ("Terra", "2 Preto"), 3: ("Madeira", "3 Verde-jade"), 4: ("Madeira", "4 Verde"), 5: ("Terra", "5 Amarelo"),
      6: ("Metal", "6 Branco"), 7: ("Metal", "7 Vermelho"), 8: ("Terra", "8 Branco"), 9: ("Fogo", "9 Roxo")}


def ki_estrela(ano):
    """Estrela principal do Ki das 9 estrelas para o ano (já ajustado pelo Li Chun): 11 − soma dos dígitos reduzida."""
    s = TR.reduz(sum(int(c) for c in str(ano)), False)
    k = 11 - s
    while k > 9:
        k -= 9
    return k


def _ano_li_chun(data):
    a, m, d = [int(x) for x in data.split("-")]
    lc = TR.li_chun(a)
    return a - 1 if (m, d) < (lc[1], lc[2]) else a


def relacao_ramos(r1, r2):
    if r1 == r2:
        return "mesmo ramo", -0.3
    if (r1 - r2) % 12 == CHOQUE:
        return "choque (冲)", -1.0
    if {r1, r2} in SEIS_HARMONIAS:
        return "harmonia de seis (六合)", 1.0
    for g, el in TRINDADES:
        if r1 in g and r2 in g:
            return f"trindade de {el} (三合)", 0.7
    if {r1, r2} in DANOS:
        return "dano (害)", -0.5
    return "neutro", 0.0


def ano_chines_pessoa(mapa, ano_alvo):
    """Mapa do ano chinês para a pessoa: pilar do ano, relações com os ramos do BaZi, relação de elementos com o mestre do dia, Ki 9 estrelas."""
    pe = mapa["pessoa"]
    bz = TR.bazi(pe["data"], pe.get("hora"), pe["lon"], mapa["fuso_usado"])
    i = (ano_alvo - 4) % 60
    tronco, ramo = i % 10, i % 12
    rel = []
    for k, v in bz["pilares"].items():
        rr = [x[0] for x in TR.RAMOS].index(v["ramo"])
        txt, tom = relacao_ramos(ramo, rr)
        rel.append({"pilar": k, "ramo": v["ramo"] + " " + v["animal"], "relacao": txt, "tom": tom})
    ramo_ano_nasc = [x[0] for x in TR.RAMOS].index(bz["pilares"]["ano"]["ramo"])
    tai_sui = "ano do próprio animal (Tai Sui: cautela)" if ramo == ramo_ano_nasc else ("choque com o Tai Sui (ano de mudanças)" if (ramo - ramo_ano_nasc) % 12 == 6 else "")
    el_ano = TR.TRONCOS[tronco][1]
    el_eu = bz["pilares"]["dia"]["elemento"]
    from .alvo import _bazi_relacao
    k_nasc = ki_estrela(_ano_li_chun(pe["data"]))
    k_ano = ki_estrela(ano_alvo)
    return {"ano": ano_alvo, "pilar": TR.TRONCOS[tronco][0] + TR.RAMOS[ramo][0], "elemento": el_ano, "polaridade": TR.TRONCOS[tronco][2],
            "animal": TR.RAMOS[ramo][1], "relacoes": rel, "tai_sui": tai_sui, "elemento_relacao": _bazi_relacao(el_ano, el_eu),
            "mestre_do_dia": bz["mestre_do_dia"], "ki_nascimento": {"estrela": k_nasc, "nome": KI[k_nasc][1], "elemento": KI[k_nasc][0]},
            "ki_ano": {"estrela": k_ano, "nome": KI[k_ano][1], "elemento": KI[k_ano][0], "relacao": _bazi_relacao(KI[k_ano][0], KI[k_nasc][0])}}
