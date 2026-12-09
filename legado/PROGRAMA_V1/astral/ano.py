# -*- coding: utf-8 -*-
"""ASTRAL · MAPA CRONOLÓGICO DO ANO (Claude, 20/11/2026).
Linha do tempo de 12 meses com os melhores e os piores períodos por área (Amor, Finanças, Trabalho, Saúde, Viagens, Decisões), cada um com os
motivos astrais e um "apontamento" na linguagem do programa ("Melhor janela para Finanças: de 03/03 a 21/04, por causa de Júpiter △ Sol").
Método: para cada dia (meio-dia local), os trânsitos de Sol a Plutão sobre o mapa natal (a Lua fica de fora: muda rápido demais para o ano),
pesados por área (planetas e casas de cada área), mais Mercúrio e Vênus retrógrados; média móvel de 7 dias; janelas = trechos seguidos
acima de 58 (melhores) ou abaixo de 42 (piores)."""
import datetime
import math
from . import alvo as AL
from . import dados as D
from . import efemerides as E

AREAS_ANO = {
    "Amor": {"pl": ("ven", "lua", "mar"), "casas": (5, 7)},
    "Finanças": {"pl": ("jup", "ven", "plu"), "casas": (2, 8)},
    "Trabalho": {"pl": ("sat", "sol", "mc", "jup", "mar"), "casas": (6, 10)},
    "Saúde": {"pl": ("mar", "sol", "sat", "asc"), "casas": (1, 6, 12)},
    "Viagens": {"pl": ("jup", "mer"), "casas": (3, 9)},
    "Decisões": {"pl": ("mer", "sat", "sol", "asc"), "casas": (1, 10)},
}
ALTO, BAIXO = 58, 42


def _pertence(x, area):
    a = AREAS_ANO[area]
    return (x["astro_id"] in a["pl"] or x["alvo_id"] in a["pl"] or (x.get("casa_natal") in a["casas"]) or (x.get("casa_transito") in a["casas"]))


def _retro(cid, jd):
    l0 = E._lon_corpo(cid, E.jd_tt(jd))
    l1 = E._lon_corpo(cid, E.jd_tt(jd + 1))
    return ((l1 - l0 + 180) % 360) - 180 < 0


def _janelas(dias, serie, acima=True, lim=None, min_dias=4):
    lim = lim if lim is not None else (ALTO if acima else BAIXO)
    res, ini = [], None
    for i, v in enumerate(serie + [50]):
        ok = v >= lim if acima else v <= lim
        if ok and ini is None:
            ini = i
        elif not ok and ini is not None:
            if i - ini >= min_dias:
                res.append((ini, i - 1, sum(abs(serie[k] - 50) for k in range(ini, i))))
            ini = None
    res.sort(key=lambda r: -r[2])
    return res[:2]


def cronologico(mapa, inicio=None, dias=365):
    inicio = inicio or datetime.date.today()
    pe = mapa["pessoa"]
    brutos = {a: [] for a in AREAS_ANO}
    motivos = []
    datas = []
    for k in range(dias):
        dd = inicio + datetime.timedelta(days=k)
        fu = AL._fuso_pessoa(pe, dd.year, dd.month, dd.day, 12.0)
        jd = D._jd(dd.year, dd.month, dd.day, 12.0, fu)
        its, _ = AL._transitos(mapa, jd, fu, com_janela=False)
        its = [x for x in its if x["astro_id"] != "lua"]
        mer_r, ven_r = _retro("mer", jd), _retro("ven", jd)
        dia_mot = {}
        for area in AREAS_ANO:
            s = sum(x["tom"] * x["forca"] for x in its if _pertence(x, area))
            if mer_r and area in ("Decisões", "Viagens"):
                s -= 25
            if ven_r and area in ("Amor", "Finanças"):
                s -= 20
            brutos[area].append(50 + 45 * math.tanh(s / 110.0))
            dia_mot[area] = [f"{x['astro']} {x['glifo']} {x['alvo']}" for x in its if _pertence(x, area) and x["forca"] >= 20][:3] \
                + (["Mercúrio retrógrado"] if mer_r and area in ("Decisões", "Viagens") else []) + (["Vênus retrógrada"] if ven_r and area in ("Amor", "Finanças") else [])
        motivos.append(dia_mot)
        datas.append(dd)
    res = {"inicio": inicio.isoformat(), "dias": dias, "areas": {}}
    for area, serie in brutos.items():
        suave = [sum(serie[max(0, i - 3):i + 4]) / len(serie[max(0, i - 3):i + 4]) for i in range(len(serie))]
        mes = {}
        for dd, v in zip(datas, suave):
            mes.setdefault(f"{dd.year}-{dd.month:02d}", []).append(v)
        meses = {m: round(sum(v) / len(v)) for m, v in mes.items()}

        def janela(r, tipo):
            i, j, _ = r
            cont = {}
            for k in range(i, j + 1):
                for mt in motivos[k][area]:
                    cont[mt] = cont.get(mt, 0) + 1
            top = [m for m, _ in sorted(cont.items(), key=lambda kv: -kv[1])[:3]]
            ini, fim = datas[i], datas[j]
            frase = (f"{'Melhor' if tipo == 'melhor' else 'Período mais delicado'} para {area}: de {ini:%d/%m/%Y} a {fim:%d/%m/%Y}"
                     + (f", por causa de {', '.join(top)}" if top else "") + ".")
            return {"tipo": tipo, "ini": ini.isoformat(), "fim": fim.isoformat(), "nota_media": round(sum(suave[i:j + 1]) / (j - i + 1)), "motivos": top,
                    "apontamento": frase}
        melhores = [janela(r, "melhor") for r in _janelas(datas, suave, True)]
        piores = [janela(r, "pior") for r in _janelas(datas, suave, False)]
        if not melhores:       # ano sem trecho acima do limite: mostra o melhor trecho de 7 dias
            i = max(range(len(suave) - 6), key=lambda k: sum(suave[k:k + 7]))
            melhores = [janela((i, i + 6, 0), "melhor")]
        if not piores:
            i = min(range(len(suave) - 6), key=lambda k: sum(suave[k:k + 7]))
            piores = [janela((i, i + 6, 0), "pior")]
        res["areas"][area] = {"meses": meses, "melhores": melhores, "piores": piores, "serie": [round(v) for v in suave[::7]]}
    return res


def svg_ano(cron, largura=1000):
    """Faixas coloridas (uma por área) ao longo dos 12 meses: verde = melhor, vermelho = pior; marcadores nas janelas."""
    W, esq, alt = largura, 110, 34
    areas = list(cron["areas"])
    H = 40 + alt * len(areas)
    ini = datetime.date.fromisoformat(cron["inicio"])
    X = lambda d: esq + (d - ini).days / cron["dias"] * (W - esq - 10)
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="mapa cronológico do ano" font-family="Segoe UI, Arial">']
    for k in range(13):
        d = (ini.replace(day=1) + datetime.timedelta(days=32 * k)).replace(day=1)
        if ini <= d <= ini + datetime.timedelta(days=cron["dias"]):
            o.append(f'<line x1="{X(d):.1f}" y1="22" x2="{X(d):.1f}" y2="{H}" stroke="#3b3566"/><text x="{X(d) + 2:.1f}" y="16" font-size="11" fill="#b9b2dc">{d:%m/%y}</text>')
    for n, area in enumerate(areas):
        y = 26 + n * alt
        o.append(f'<text x="{esq - 8}" y="{y + 18}" font-size="13" fill="#ece8f6" text-anchor="end">{area}</text>')
        for m, v in cron["areas"][area]["meses"].items():
            a, b = [int(x) for x in m.split("-")]
            d0 = max(ini, datetime.date(a, b, 1))
            d1 = (datetime.date(a, b, 1) + datetime.timedelta(days=32)).replace(day=1)
            cor = "#4ade80" if v >= 55 else "#f87171" if v <= 45 else "#a5a1c8"
            op = min(0.85, 0.25 + abs(v - 50) / 20)
            o.append(f'<rect x="{X(d0):.1f}" y="{y + 4}" width="{max(1, X(min(d1, ini + datetime.timedelta(days=cron["dias"]))) - X(d0)):.1f}" height="{alt - 10}" '
                     f'fill="{cor}" fill-opacity="{op:.2f}"><title>{area} {m}: {v}</title></rect>')
        for j in cron["areas"][area]["melhores"] + cron["areas"][area]["piores"]:
            a, b = datetime.date.fromisoformat(j["ini"]), datetime.date.fromisoformat(j["fim"])
            o.append(f'<rect x="{X(a):.1f}" y="{y + 1}" width="{max(3, X(b) - X(a)):.1f}" height="4" fill="{"#fde68a" if j["tipo"] == "melhor" else "#fb7185"}">'
                     f'<title>{j["apontamento"]}</title></rect>')
    o.append("</svg>")
    return "".join(o)
