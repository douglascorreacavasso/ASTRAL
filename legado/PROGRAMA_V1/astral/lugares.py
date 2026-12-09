# -*- coding: utf-8 -*-
"""ASTRAL · MAPOLOGIA / ASTROCARTOGRAFIA (Claude, 20/11/2026), 100% offline.
Para o instante do nascimento, calcula onde no mundo cada planeta estava no Meio do Céu (MC), no Fundo do Céu (IC), nascendo (ASC) ou se
pondo (DSC). Perto dessas linhas (até ~800 km) a tradição diz que o tema do planeta fica mais forte para a pessoa.
Método: ascensão reta e declinação aparentes do planeta (efemérides do ASTRAL) e tempo sideral de Greenwich; linha MC: longitude onde o
tempo sideral local = ascensão reta; ASC/DSC: ângulo horário de altura zero (cos H = −tg φ · tg δ), sem refração. Conferido com a Swiss Ephemeris."""
import math
from . import efemerides as E
from . import cidades as CID

PLANETAS = ("sol", "lua", "mer", "ven", "mar", "jup", "sat", "ura", "net", "plu")
NOMES = {c[0]: c[1] for c in E.CORPOS}
ORBE_KM = 800
SENTIDO = {"sol": "brilho, reconhecimento, vitalidade", "lua": "lar, emoção, público", "mer": "estudo, comunicação, comércio",
           "ven": "amor, beleza, dinheiro fácil", "mar": "energia, coragem, conflito", "jup": "sorte, expansão, oportunidades",
           "sat": "trabalho duro, responsabilidade, peso", "ura": "mudança súbita, liberdade", "net": "sonho, inspiração, confusão",
           "plu": "transformação profunda, poder"}
ANGULO_TXT = {"MC": "carreira e imagem pública", "IC": "casa, família e raízes", "ASC": "o jeito de ser e o corpo", "DSC": "parcerias e relações"}
MUNDO = [("Lisboa", "Portugal", 38.7223, -9.1393), ("Porto", "Portugal", 41.1579, -8.6291), ("Madri", "Espanha", 40.4168, -3.7038),
         ("Barcelona", "Espanha", 41.3874, 2.1686), ("Paris", "França", 48.8566, 2.3522), ("Londres", "Reino Unido", 51.5074, -0.1278),
         ("Dublin", "Irlanda", 53.3498, -6.2603), ("Roma", "Itália", 41.9028, 12.4964), ("Milão", "Itália", 45.4642, 9.19), ("Berlim", "Alemanha", 52.52, 13.405),
         ("Amsterdã", "Países Baixos", 52.3676, 4.9041), ("Zurique", "Suíça", 47.3769, 8.5417), ("Viena", "Áustria", 48.2082, 16.3738),
         ("Estocolmo", "Suécia", 59.3293, 18.0686), ("Moscou", "Rússia", 55.7558, 37.6173), ("Istambul", "Turquia", 41.0082, 28.9784),
         ("Cairo", "Egito", 30.0444, 31.2357), ("Joanesburgo", "África do Sul", -26.2041, 28.0473), ("Luanda", "Angola", -8.839, 13.2894),
         ("Maputo", "Moçambique", -25.9692, 32.5732), ("Lagos", "Nigéria", 6.5244, 3.3792), ("Dubai", "Emirados Árabes", 25.2048, 55.2708),
         ("Mumbai", "Índia", 19.076, 72.8777), ("Nova Délhi", "Índia", 28.6139, 77.209), ("Bangcoc", "Tailândia", 13.7563, 100.5018),
         ("Singapura", "Singapura", 1.3521, 103.8198), ("Pequim", "China", 39.9042, 116.4074), ("Xangai", "China", 31.2304, 121.4737),
         ("Tóquio", "Japão", 35.6762, 139.6503), ("Seul", "Coreia do Sul", 37.5665, 126.978), ("Sydney", "Austrália", -33.8688, 151.2093),
         ("Auckland", "Nova Zelândia", -36.8485, 174.7633), ("Honolulu", "EUA", 21.3069, -157.8583), ("Los Angeles", "EUA", 34.0522, -118.2437),
         ("São Francisco", "EUA", 37.7749, -122.4194), ("Vancouver", "Canadá", 49.2827, -123.1207), ("Cidade do México", "México", 19.4326, -99.1332),
         ("Chicago", "EUA", 41.8781, -87.6298), ("Toronto", "Canadá", 43.6532, -79.3832), ("Nova York", "EUA", 40.7128, -74.006),
         ("Miami", "EUA", 25.7617, -80.1918), ("Orlando", "EUA", 28.5384, -81.3789), ("Havana", "Cuba", 23.1136, -82.3666),
         ("Bogotá", "Colômbia", 4.711, -74.0721), ("Lima", "Peru", -12.0464, -77.0428), ("Santiago", "Chile", -33.4489, -70.6693),
         ("Buenos Aires", "Argentina", -34.6037, -58.3816), ("Montevidéu", "Uruguai", -34.9011, -56.1645), ("Assunção", "Paraguai", -25.2637, -57.5759)]


def _norm180(x):
    return ((x + 180) % 360) - 180


def linhas(mapa):
    """{planeta: {"ra", "dec", "MC": lon, "IC": lon, "ASC": [(lat, lon)], "DSC": [(lat, lon)]}} para o instante de nascimento."""
    jd = mapa["jd_ut"]
    gast = E.tempo_sideral(jd, 0.0)
    out = {}
    for c in PLANETAS:
        ra, dec = E.equatorial(c, jd)
        mc = _norm180(ra - gast)
        asc, dsc = [], []
        for lat in range(-66, 67, 2):
            x = -math.tan(math.radians(lat)) * math.tan(math.radians(dec))
            if abs(x) <= 1:
                H = math.degrees(math.acos(x))
                asc.append((lat, _norm180(ra - H - gast)))
                dsc.append((lat, _norm180(ra + H - gast)))
        out[c] = {"ra": round(ra, 4), "dec": round(dec, 4), "MC": round(mc, 4), "IC": round(_norm180(mc + 180), 4), "ASC": asc, "DSC": dsc}
    return out


def _lon_linha(ra, dec, gast, lat, angulo):
    if angulo == "MC":
        return _norm180(ra - gast)
    if angulo == "IC":
        return _norm180(ra - gast + 180)
    x = -math.tan(math.radians(lat)) * math.tan(math.radians(dec))
    if abs(x) > 1:
        return None
    H = math.degrees(math.acos(x))
    return _norm180(ra - H - gast) if angulo == "ASC" else _norm180(ra + H - gast)


def cidades_fortes(mapa, lista=None, orbe_km=ORBE_KM):
    """Para cada cidade, os planetas cujas linhas passam a menos de orbe_km (distância leste-oeste na latitude da cidade)."""
    jd = mapa["jd_ut"]
    gast = E.tempo_sideral(jd, 0.0)
    eq = {c: E.equatorial(c, jd) for c in PLANETAS}
    if lista is None:
        lista = [(c[0], "Brasil - " + c[1], c[2], c[3]) for c in CID.base() if c[5] == 1 and c[1] != "PT"] + MUNDO
    res = []
    for nome, pais, lat, lon in lista:
        achados = []
        for c, (ra, dec) in eq.items():
            for ang in ("MC", "IC", "ASC", "DSC"):
                ll = _lon_linha(ra, dec, gast, lat, ang)
                if ll is None:
                    continue
                km = abs(_norm180(lon - ll)) * 111.32 * math.cos(math.radians(lat))
                if km <= orbe_km:
                    achados.append({"planeta": NOMES[c], "id": c, "angulo": ang, "km": int(round(km)),
                                    "leitura": f"{NOMES[c]} no {ang}: {SENTIDO[c]} ligado a {ANGULO_TXT[ang]}"})
        achados.sort(key=lambda a: a["km"])
        res.append({"cidade": nome, "pais": pais, "lat": lat, "lon": lon, "linhas": achados})
    return res


def por_planeta(fortes, n=6):
    """As cidades mais perto da linha de cada planeta."""
    out = {}
    for c in PLANETAS:
        lst = [(x["km"], f["cidade"], f["pais"], x["angulo"]) for f in fortes for x in f["linhas"] if x["id"] == c]
        out[NOMES[c]] = sorted(lst)[:n]
    return out


def svg_mundo(mapa, fortes, largura=1000):
    """Mapa-múndi simples (grade de latitude e longitude, sem contorno de países) com as linhas e as cidades."""
    L = linhas(mapa)
    W, H = largura, largura // 2
    X = lambda lon: (lon + 180) / 360 * W
    Y = lambda lat: (90 - lat) / 180 * H
    cor = {"sol": "#facc15", "lua": "#e5e7eb", "mer": "#7dd3fc", "ven": "#f9a8d4", "mar": "#f87171", "jup": "#86efac", "sat": "#a8a29e",
           "ura": "#67e8f9", "net": "#a5b4fc", "plu": "#c084fc"}
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H + 30}" width="100%" role="img" aria-label="linhas planetárias no mundo">',
         f'<rect width="{W}" height="{H}" fill="#0f1230"/>']
    for lon in range(-180, 181, 30):
        o.append(f'<line x1="{X(lon):.1f}" y1="0" x2="{X(lon):.1f}" y2="{H}" stroke="#2a2f5a"/><text x="{X(lon) + 2:.1f}" y="{H + 12}" font-size="9" fill="#9aa">{lon}°</text>')
    for lat in range(-60, 61, 30):
        o.append(f'<line x1="0" y1="{Y(lat):.1f}" x2="{W}" y2="{Y(lat):.1f}" stroke="#2a2f5a"/><text x="2" y="{Y(lat) - 2:.1f}" font-size="9" fill="#9aa">{lat}°</text>')
    for c, v in L.items():
        for ang in ("MC", "IC"):
            o.append(f'<line x1="{X(v[ang]):.1f}" y1="0" x2="{X(v[ang]):.1f}" y2="{H}" stroke="{cor[c]}" stroke-width="1.4" stroke-dasharray="{"" if ang == "MC" else "5 4"}">'
                     f'<title>{NOMES[c]} {ang}</title></line>')
        for ang, dash in (("ASC", ""), ("DSC", "2 3")):
            pts = v[ang]
            seg = []
            for (la, lo) in pts:
                if seg and abs(lo - seg[-1][1]) > 180:
                    o.append(f'<polyline points="{" ".join(f"{X(b):.1f},{Y(a):.1f}" for a, b in seg)}" fill="none" stroke="{cor[c]}" stroke-width="1.1" stroke-dasharray="{dash}"/>')
                    seg = []
                seg.append((la, lo))
            if seg:
                o.append(f'<polyline points="{" ".join(f"{X(b):.1f},{Y(a):.1f}" for a, b in seg)}" fill="none" stroke="{cor[c]}" stroke-width="1.1" stroke-dasharray="{dash}">'
                         f'<title>{NOMES[c]} {ang}</title></polyline>')
    for f in fortes:
        o.append(f'<circle cx="{X(f["lon"]):.1f}" cy="{Y(f["lat"]):.1f}" r="{3 if f["linhas"] else 1.8}" fill="{"#fde68a" if f["linhas"] else "#667"}">'
                 f'<title>{f["cidade"]} ({f["pais"]})</title></circle>')
    leg = "".join(f'<tspan fill="{cor[c]}">■ {NOMES[c]}  </tspan>' for c in PLANETAS)
    o.append(f'<text x="4" y="{H + 26}" font-size="10" fill="#ccc">{leg}— linha cheia: MC e ASC; tracejada: IC e DSC. Sem contorno de países (mapa offline).</text></svg>')
    return "".join(o)
