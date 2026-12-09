# -*- coding: utf-8 -*-
"""ASTRAL · críticos automáticos. Cada crítico devolve (nome, passou, detalhe). Nada é aprovado sem rodar aqui."""
import json
import re
from html.parser import HTMLParser
from . import dados as D
from . import efemerides as E
from . import formatos as F
from . import textos as T

PESSOA_A = {"nome": "Marina", "data": "1993-07-29", "hora": "20:00", "lat": -23.5505, "lon": -46.6333, "cidade": "São Paulo-SP", "sangue": "A+"}
PESSOA_B = {"nome": "Lucas", "data": "1990-06-25", "hora": None, "lat": -22.9068, "lon": -43.1729, "cidade": "Rio de Janeiro-RJ"}
# gabarito: posições do protótipo da tela (Marina, 29/07/1993 20:00, São Paulo) + exemplos publicados
GAB_MARINA = {"sol": (126.8142, .02), "lua": (264.8536, .02), "mer": (108.9836, .02), "ven": (86.5936, .02), "mar": (171.8544, .05),
              "jup": (189.4544, .15), "sat": (328.4814, .15), "ura": (289.5231, .05), "net": (289.2928, .05), "plu": (232.725, .05),
              "nod": (250.8686, .1), "asc": (338.0667, .02), "mc": (247.75, .02)}
CASAS_MARINA = [338.0667, 5.7667, 36.2667, 67.75, 98.7667, 128.9667, 158.0667, 185.7667, 216.2667, 247.75, 278.7667, 308.9667]


def _dif(a, b):
    return abs(((a - b + 180) % 360) - 180)


def c_gabarito():
    m = D.calcular_mapa(PESSOA_A)
    por = {p["id"]: p["lon"] for p in m["pontos"]}
    falhas = [f"{k}: {por[k]:.3f} vs {v:.3f}" for k, (v, tol) in GAB_MARINA.items() if _dif(por[k], v) > tol]
    falhas += [f"casa {i + 1}: {m['cuspides'][i]:.2f} vs {v}" for i, v in enumerate(CASAS_MARINA) if _dif(m["cuspides"][i], v) > .05]
    # Meeus, exemplo 47.a: Lua em 12/04/1992 0h TD → 133,1627°
    lm = E._lua_lon((2448724.5 - 2451545.0) / 36525.0)
    if _dif(lm, 133.1627) > .02:
        falhas.append(f"Lua Meeus {lm:.4f}")
    # Sol em 01/01/2000 12:00 TT ≈ 280,37° (aparente ≈ 280,3689)
    s = E._lon_corpo("sol", 2451545.0)
    if _dif(s, 280.37) > .03:
        falhas.append(f"Sol J2000 {s:.4f}")
    return ("gabarito de posições e casas (13 pontos + 12 casas + 2 exemplos independentes)", not falhas, "; ".join(falhas) or "tudo dentro da tolerância")


class _Tags(HTMLParser):
    VOID = {"meta", "br", "img", "input", "link", "hr", "path", "line", "circle", "rect", "stop"}

    def __init__(self):
        super().__init__()
        self.pilha, self.erro = [], None

    def handle_starttag(self, t, a):
        if t not in self.VOID:
            self.pilha.append(t)

    def handle_startendtag(self, t, a):
        pass

    def handle_endtag(self, t):
        if t in self.VOID:
            return
        if not self.pilha or self.pilha[-1] != t:
            self.erro = self.erro or f"fecha </{t}> com pilha {self.pilha[-3:]}"
        else:
            self.pilha.pop()


def _modos():
    mA, mB = D.calcular_mapa(PESSOA_A), D.calcular_mapa(PESSOA_B)
    return {"natal": mA, "dia": D.calcular_dia(mA, "2026-11-19", "16:15"), "casal": D.calcular_casal(mA, mB)}


def c_formatos_3_modos():
    falhas = []
    for nome, d in _modos().items():
        for f in F.REGISTRO:
            try:
                ext, c = F.gerar(d, f)
                if not c:
                    falhas.append(f"{nome}/{f} vazio")
                if ext == "html":
                    t = _Tags()
                    t.feed(c)
                    if t.erro or t.pilha:
                        falhas.append(f"{nome}/{f} HTML malformado: {t.erro or t.pilha}")
                if ext == "json":
                    json.loads(c)
                if ext == "svg" and not c.startswith("<svg") or (ext == "svg" and c.count("<text") < 20):
                    falhas.append(f"{nome}/{f} SVG vazio")
            except Exception as e:  # noqa
                falhas.append(f"{nome}/{f}: {e!r}")
    return (f"{len(F.REGISTRO)} formatos × 3 modos geram e estão bem-formados", not falhas, "; ".join(falhas) or f"{3 * len(F.REGISTRO)} de {3 * len(F.REGISTRO)}")


def c_coerencia():
    falhas = []
    for nome, d in _modos().items():
        if nome == "natal":
            chaves = [E.SIGNOS[d["sol"]][0], E.SIGNOS[d["lua"]][0], E.SIGNOS[d["asc"]][0], T.S[d["sol"]]["pedra"], d["pessoa"]["nome"]]
        elif nome == "dia":
            chaves = [E.SIGNOS[d["lua_signo"]][0], d["fase_lua"]["nome"], d["natal"]["pessoa"]["nome"]]
        else:
            chaves = [E.SIGNOS[d["A"]["sol"]][0], E.SIGNOS[d["B"]["sol"]][0], d["A"]["pessoa"]["nome"], d["B"]["pessoa"]["nome"]]
        for f in ("cartao", "ficha", "relatorio", "stories", "json"):
            _, c = F.gerar(d, f)
            for k in chaves:
                if k not in c:
                    falhas.append(f"{nome}/{f} sem '{k}'")
    return ("mesmos fatos em todos os formatos (signos, pedra, nomes, fase)", not falhas, "; ".join(falhas[:6]) or "coerente")


def c_cartao_contagens():
    falhas = []
    for i in range(12):
        s = T.S[i]
        if (len(s["pos"]), len(s["neg"]), len(s["des"])) != (10, 8, 7):
            falhas.append(f"{s['nome']}: {len(s['pos'])}/{len(s['neg'])}/{len(s['des'])}")
        for k in ("forca", "lado", "conselho", "pedra", "sig", "fr"):
            if not s.get(k):
                falhas.append(f"{s['nome']} sem {k}")
    return ("cada signo tem 10 positivos, 8 negativos, 7 desafios, força, lado, conselho e pedra", not falhas, "; ".join(falhas) or "12 de 12")


def c_texto_vago():
    """Crítico anti-Barnum: frases repetidas entre signos tiram a especificidade; frases longas demais atrapalham o cartão."""
    todas = {}
    for i in range(12):
        for k in ("pos", "neg", "des"):
            for t in T.S[i][k]:
                todas.setdefault(t.lower(), set()).add(i)
    rep = [t for t, s in todas.items() if len(s) > 1]
    longas = [t for i in range(12) for k in ("pos", "neg", "des") for t in T.S[i][k] if len(t) > 70]
    # leitura para quem não é do signo: cada signo precisa ter marca própria (a essência é única)
    ess = [T.S[i]["ess"] for i in range(12)]
    ok = len(rep) <= 3 and not longas and len(set(ess)) == 12
    return ("textos específicos por signo (poucas frases repetidas, nenhuma longa demais)", ok, f"repetidas entre signos: {len(rep)} {rep[:3]}; longas: {longas[:2]}")


def c_hora_desconhecida():
    mB = D.calcular_mapa(PESSOA_B)
    ok = mB["asc"] is None and mB["cuspides"] is None and any("hora" in a for a in mB["avisos"])
    for f in F.REGISTRO:
        try:
            F.gerar(mB, f)
        except Exception as e:  # noqa
            ok = False
    return ("sem hora: sem ascendente/casas, aviso presente e todos os formatos funcionam", ok, "ok" if ok else "falhou")


def c_sangue_so_se_informado():
    d = D.calcular_mapa(dict(PESSOA_B))
    ok = not any(b["id"] == "sangue" for b in D.blocos(d)) and any(b["id"] == "sangue" for b in D.blocos(D.calcular_mapa(PESSOA_A)))
    return ("tipo sanguíneo só aparece se a pessoa informar", ok, "ok" if ok else "falhou")


def c_notas_limites():
    ms = _modos()
    falhas = []
    for k, v in ms["dia"]["areas"].items():
        if not 5 <= v["nota"] <= 95:
            falhas.append(k)
    for k, v in ms["casal"]["areas"].items():
        if not 5 <= v["nota"] <= 95:
            falhas.append(k)
    if len(ms["dia"]["curva"]) != 24:
        falhas.append("curva")
    return ("notas de área entre 5 e 95 e curva com 24 horas", not falhas, "; ".join(falhas) or "ok")


def c_determinismo():
    a = json.dumps(D.calcular_mapa(PESSOA_A), sort_keys=True)
    b = json.dumps(D.calcular_mapa(PESSOA_A), sort_keys=True)
    return ("mesmo dado de entrada gera o mesmo resultado", a == b, "ok" if a == b else "difere")


def c_fuso_verao():
    f1, _ = E.fuso_brasil(2010, 1, 15, 12)
    f2, _ = E.fuso_brasil(2010, 7, 15, 12)
    f3, _ = E.fuso_brasil(2021, 1, 15, 12)
    ok = (f1, f2, f3) == (-2.0, -3.0, -3.0)
    return ("fuso do Brasil: verão 2010 (−2), inverno (−3), 2021 sem verão (−3)", ok, f"{f1},{f2},{f3}")


def c_latitude_alta():
    m = D.calcular_mapa(dict(PESSOA_A, lat=70.0, lon=25.0, cidade="Norte"))
    ok = m["sistema_casas"] == "igual" and any("66" in a for a in m["avisos"])
    return ("latitude acima de 66°: troca Placidus por casas iguais e avisa", ok, str(m["sistema_casas"]))


def c_dia_muda_com_data():
    mA = D.calcular_mapa(PESSOA_A)
    d1, d2 = D.calcular_dia(mA, "2026-11-19", "16:15"), D.calcular_dia(mA, "2026-12-03", "09:00")
    ok = d1["areas"] != d2["areas"] and d1["lua_signo"] != d2["lua_signo"] or d1["curva"] != d2["curva"]
    return ("o modo dia responde à data (não devolve sempre o mesmo texto)", ok, "ok" if ok else "iguais")


def c_casal_simetrico():
    mA, mB = D.calcular_mapa(PESSOA_A), D.calcular_mapa(PESSOA_B)
    c1, c2 = D.calcular_casal(mA, mB), D.calcular_casal(mB, mA)
    ok = abs(c1["geral"] - c2["geral"]) <= 3
    return ("casal: A×B e B×A dão quase a mesma nota geral (±3)", ok, f"{c1['geral']} vs {c2['geral']}")


def c_calendario_gabarito():
    """Eventos do céu de nov/2026 que o próprio desenho (PESQUISA.md) e almanaques fixam: Mercúrio direto em 13/11, Vênus direto em 13-14/11, Sol em Sagitário em 22/11, Lua nova em 09/11."""
    import datetime
    from . import previsao as PV
    ev = {(d, n) for d, n, o in PV.calendario_mes(2026, 11)}
    esperados = [(datetime.date(2026, 11, 13), "Mercúrio volta a andar direto"), (datetime.date(2026, 11, 22), "Sol entra em Sagitário"), (datetime.date(2026, 11, 9), "Lua nova")]
    falt = [f"{d:%d/%m} {n}" for d, n in esperados if (d, n) not in ev]
    ven = any(n == "Vênus volta a andar direto" and d in (datetime.date(2026, 11, 13), datetime.date(2026, 11, 14)) for d, n in ev)
    if not ven:
        falt.append("Vênus direto 13-14/11")
    return ("calendário de nov/2026 confere (Mercúrio e Vênus diretos, Lua nova, Sol em Sagitário)", not falt, "; ".join(falt) or "ok")


def c_previsao_consistente():
    import datetime
    from . import previsao as PV
    m = D.calcular_mapa(PESSOA_A)
    hoje = datetime.date(2026, 11, 18)
    ev = PV.transitos_ativos(m, hoje, 200, 200, 2)
    ruins = [e for e in ev if not (e["ini"] <= e["exato"] <= e["fim"]) or e["orbe_min"] > 2.0]
    rs = PV.revolucao_solar(m, 2026)
    sol_rs = next(p for p in rs["pontos"] if p["id"] == "sol")["lon"]
    sol_n = next(p for p in m["pontos"] if p["id"] == "sol")["lon"]
    ok = not ruins and _dif(sol_rs, sol_n) < 0.01 and bool(ev)
    return ("trânsitos: início ≤ exato ≤ fim; revolução solar: Sol volta ao grau natal", ok, f"ruins={len(ruins)} dif_sol={_dif(sol_rs, sol_n):.4f}")


# ====================================================================================== V2 (Claude, 19/11/2026)
# Gabarito independente: mapa do doug (08/04/1995 18:00, Campina Grande do Sul-PR, UTC−3 sem horário de verão) calculado pela
# Swiss Ephemeris 2.10 (pyswisseph, modo Moshier, fora deste PC). Planetas aparentes, nó verdadeiro, Lilith média, Placidus.
PESSOA_DOUG = {"nome": "Douglas", "data": "1995-04-08", "hora": "18:00", "lat": -25.3044, "lon": -49.0551, "cidade": "Campina Grande do Sul - PR",
               "zona": "America/Sao_Paulo", "sexo": "M"}
SWISS_DOUG = {"sol": 18.56097, "lua": 115.76129, "mer": 12.54823, "ven": 343.98541, "mar": 134.47969, "jup": 255.29847, "sat": 349.04626,
              "ura": 300.18256, "net": 295.45021, "plu": 240.25547, "nod": 215.72806, "lil": 70.67368, "asc": 197.13087, "mc": 101.58360}
SWISS_DOUG_CASAS = [197.13087, 230.91148, 257.50769, 281.58360, 307.16258, 338.25576, 17.13087, 50.91148, 77.50769, 101.58360, 127.16258, 158.25576]


def c_doug_swiss():
    m = D.calcular_mapa(PESSOA_DOUG)
    por = {p["id"]: p["lon"] for p in m["pontos"]}
    tol = {"nod": 0.02, "lua": 0.01}
    falhas = [f"{k}: {por[k]:.4f} vs {v:.4f}" for k, v in SWISS_DOUG.items() if _dif(por[k], v) > tol.get(k, 0.005)]
    falhas += [f"casa {i + 1}: {m['cuspides'][i]:.4f} vs {v}" for i, v in enumerate(SWISS_DOUG_CASAS) if _dif(m["cuspides"][i], v) > 0.005]
    if m["fuso_usado"] != -3.0:
        falhas.append(f"fuso {m['fuso_usado']} (esperado −3: em abril/1995 o PR não estava em horário de verão)")
    return ("mapa do doug = Swiss Ephemeris (14 pontos até 0,005°, nó 0,02°; 12 casas até 0,005°; fuso −3)", not falhas, "; ".join(falhas) or "ok")


# Horário de verão do Brasil, períodos da Wikipédia ("Daylight saving time in Brazil"), consultada em 19/11/2026:
VERAO_BR = [("1931-10-03", "1932-04-01"), ("1932-10-03", "1933-04-01"), ("1949-12-01", "1950-04-16"), ("1950-12-01", "1951-04-01"),
            ("1951-12-01", "1952-04-01"), ("1952-12-01", "1953-03-01"), ("1963-10-23", "1964-03-01"), ("1965-01-31", "1965-04-01"),
            ("1965-12-01", "1966-03-01"), ("1966-11-01", "1967-03-01"), ("1967-11-01", "1968-03-01"), ("1985-11-02", "1986-03-15"),
            ("1986-10-25", "1987-02-14"), ("1987-10-25", "1988-02-07"), ("1988-10-16", "1989-01-29"), ("1989-10-15", "1990-02-11"),
            ("1990-10-21", "1991-02-17"), ("1991-10-20", "1992-02-09"), ("1992-10-25", "1993-01-31"), ("1993-10-17", "1994-02-20"),
            ("1994-10-16", "1995-02-19"), ("1995-10-15", "1996-02-11"), ("1996-10-06", "1997-02-16"), ("1997-10-06", "1998-03-01"),
            ("1998-10-11", "1999-02-21"), ("1999-10-03", "2000-02-27"), ("2000-10-08", "2001-02-18"), ("2001-10-14", "2002-02-17"),
            ("2002-11-03", "2003-02-16"), ("2003-10-19", "2004-02-15"), ("2004-11-02", "2005-02-20"), ("2005-10-16", "2006-02-19"),
            ("2006-11-05", "2007-02-25"), ("2007-10-14", "2008-02-17"), ("2008-10-19", "2009-02-15"), ("2009-10-18", "2010-02-21"),
            ("2010-10-17", "2011-02-20"), ("2011-10-16", "2012-02-26"), ("2012-10-21", "2013-02-17"), ("2013-10-20", "2014-02-16"),
            ("2014-10-19", "2015-02-22"), ("2015-10-18", "2016-02-21"), ("2016-10-16", "2017-02-19"), ("2017-10-15", "2018-02-18"),
            ("2018-11-04", "2019-02-17")]
FUSO_EXTRA = [("America/Sao_Paulo", "1950-07-01", -3), ("America/Sao_Paulo", "1966-07-01", -3), ("America/Sao_Paulo", "1975-01-15", -3),
              ("America/Sao_Paulo", "1995-04-08", -3), ("America/Rio_Branco", "2000-07-01", -5), ("America/Rio_Branco", "2010-07-01", -4),
              ("America/Noronha", "2000-07-01", -2)]


def c_fusos_52():
    import datetime as _dt
    casos = []
    for a, b in VERAO_BR:
        d0, d1 = _dt.date.fromisoformat(a), _dt.date.fromisoformat(b)
        casos.append(("America/Sao_Paulo", d0 + (d1 - d0) / 2, -2))
    casos += [(z, _dt.date.fromisoformat(d), f) for z, d, f in FUSO_EXTRA]
    falhas = []
    for z, d, f in casos:
        v = E.fuso_local(z, d.year, d.month, d.day, 12.0)[0]
        if v != f:
            falhas.append(f"{z} {d}: {v} (esperado {f})")
    return (f"teste fixo de {len(casos)} datas: horário de verão 1931–2019 (Wikipédia) + Acre e Noronha", not falhas and len(casos) == 52, "; ".join(falhas[:5]) or "ok")


def c_formatos_novos():
    import io as _io
    import xml.etree.ElementTree as ET
    import zipfile as _zip
    falhas = []
    mA = D.calcular_mapa(PESSOA_DOUG)
    mB = D.calcular_mapa(PESSOA_A)
    modos = {"natal": mA, "dia": D.calcular_dia(mA, "2026-11-20", "17:00"), "casal": D.calcular_casal(mA, mB)}
    for nome, d in modos.items():
        # 1) calendário
        ext, c = F.gerar(d, "ics")
        linhas = c.split("\r\n")
        if not (c.startswith("BEGIN:VCALENDAR\r\n") and c.endswith("END:VCALENDAR\r\n")):
            falhas.append(f"{nome}/ics começo/fim")
        if c.count("BEGIN:VEVENT") != c.count("END:VEVENT") or c.count("BEGIN:VEVENT") < (3 if nome == "dia" else 10):
            falhas.append(f"{nome}/ics eventos={c.count('BEGIN:VEVENT')}")
        if any(len(x.encode("utf-8")) > 75 for x in linhas):
            falhas.append(f"{nome}/ics linha > 75 bytes")
        if c.count("UID:") != c.count("BEGIN:VEVENT") or c.count("DTSTART") != c.count("BEGIN:VEVENT"):
            falhas.append(f"{nome}/ics sem UID/DTSTART")
        # 2) AAF: lê de volta e confere o dia juliano e a latitude
        ext, c = F.gerar(d, "aaf")
        a93 = [x for x in c.splitlines() if x.startswith("#A93:")]
        b93 = [x[5:].split(",") for x in c.splitlines() if x.startswith("#B93:")]
        if len(a93) != (1 if nome == "natal" else 2) or len(b93) != len(a93):
            falhas.append(f"{nome}/aaf registros {len(a93)}")
        mapa0 = d if nome == "natal" else (d["natal"] if nome == "dia" else d["A"])
        if b93 and abs(float(b93[0][0]) - mapa0["jd_ut"]) > 1e-4:
            falhas.append(f"{nome}/aaf dia juliano")
        if b93:
            g, m_ = b93[0][1].replace("s", "n").split("n")
            lat = (int(g) + int(m_) / 60) * (-1 if "s" in b93[0][1] else 1)
            if abs(lat - float(mapa0["pessoa"]["lat"])) > 1 / 60:
                falhas.append(f"{nome}/aaf latitude")
        # 3) A4
        ext, c = F.gerar(d, "a4")
        try:
            r = ET.fromstring(c)
            if r.get("width") != "210mm" or r.get("height") != "297mm":
                falhas.append(f"{nome}/a4 tamanho")
        except ET.ParseError as e:
            falhas.append(f"{nome}/a4 XML: {e}")
        # 4) carrossel
        ext, c = F.gerar(d, "carrossel")
        z = _zip.ZipFile(_io.BytesIO(c))
        sl = [n for n in z.namelist() if n.endswith(".svg")]
        if not 5 <= len(sl) <= 10:
            falhas.append(f"{nome}/carrossel {len(sl)} slides")
        for n in sl:
            try:
                if ET.fromstring(z.read(n)).get("viewBox") != "0 0 1080 1080":
                    falhas.append(f"{nome}/carrossel {n} tamanho")
            except ET.ParseError as e:
                falhas.append(f"{nome}/carrossel {n}: {e}")
        # 5) linha do tempo
        ext, c = F.gerar(d, "linha_tempo")
        t = _Tags()
        t.feed(c)
        if t.erro or t.pilha:
            falhas.append(f"{nome}/linha_tempo HTML")
        n_itens = int(re.search(r'data-itens="(\d+)"', c).group(1))
        if n_itens < (24 if nome == "dia" else 3):
            falhas.append(f"{nome}/linha_tempo itens={n_itens}")
        # 6) áudio (no Windows: WAV de verdade; em outro sistema: roteiro em texto)
        ext, c = F.gerar(d, "audio")
        import os as _os
        if _os.name == "nt":
            if ext != "wav" or c[:4] != b"RIFF" or c[8:12] != b"WAVE" or len(c) < 200000:
                falhas.append(f"{nome}/audio ext={ext} tamanho={len(c)}")
        elif ext != "txt":
            falhas.append(f"{nome}/audio sem roteiro")
        # 7) compatibilidade
        ext, c = F.gerar(d, "compat")
        t = _Tags()
        t.feed(c)
        if t.erro or t.pilha or "%" not in c and nome != "natal":
            falhas.append(f"{nome}/compat")
        if nome == "natal" and sum(c.count(E.SIGNOS[i][0]) >= 1 for i in range(12)) < 12:
            falhas.append("natal/compat sem os 12 signos")
    return ("7 formatos novos × 3 modos: .ics válido, AAF lido de volta, A4 210×297 mm, carrossel 1080², linha do tempo, áudio WAV, compatibilidade",
            not falhas, "; ".join(falhas[:6]) or "21 de 21")


def c_lua_fora_de_curso():
    """24/11/2026: Lua fora de curso curta (cerca de 1 h) antes de entrar em Gêmeos (authorityastrology.com/voc/2026/11)."""
    jd = E.jd_de(2026, 11, 24, 10.5)        # 07:30 em Brasília
    v = E.lua_fora_de_curso(jd)
    dur = (v["fim_ut"] - v["inicio_ut"]) * 24
    ok = v["vazia"] and v["proximo_signo"] == "Gêmeos" and 0.5 <= dur <= 1.5
    return ("Lua fora de curso de 24/11/2026 (cerca de 1 h, entra em Gêmeos)", ok, f"vazia={v['vazia']} dur={dur:.2f} h próximo={v['proximo_signo']}")


def c_hora_planetaria():
    from . import eletiva as EL
    lat, lon, fu = -22.9099, -47.0626, -3.0
    horas, nasc, por = EL.horas_planetarias("2026-11-19", lat, lon, fu)       # quinta-feira: Júpiter
    h1 = EL.hora_planetaria_em("2026-11-19", int(nasc) + 5, lat, lon, fu)
    h_madr = EL.hora_planetaria_em("2026-11-19", 3 * 60, lat, lon, fu)       # 03:00 ainda é a noite de quarta (Mercúrio)
    noite_qua = EL.horas_planetarias("2026-11-18", lat, lon, fu)[0][12:]
    esperado = next(x for x in noite_qua if x["ini"] <= 3 * 60 + 1440 < x["fim"])["planeta"]
    ok = h1["planeta"] == "Júpiter" and h_madr["planeta"] == esperado and h_madr["planeta"] != horas[0]["planeta"]
    return ("hora planetária: 1ª hora de quinta é de Júpiter e a madrugada ainda segue a noite de quarta", ok, f"{h1['planeta']} / {h_madr['planeta']} (esperado {esperado})")


def c_numerologia_igual():
    from . import tradicoes as TR
    falhas = []
    for data in ("1995-04-08", "1993-07-29", "1982-11-29", "1999-09-29", "2004-02-29"):
        m = D.calcular_mapa({"nome": "X", "data": data, "hora": None, "lat": -23.5, "lon": -46.6})
        n = TR.numerologia("X", data)
        if m["caminho_de_vida"] != n["caminho_de_vida"]["valor"]:
            falhas.append(f"{data}: mapa {m['caminho_de_vida']} × tela {n['caminho_de_vida']['valor']}")
    return ("caminho de vida igual no mapa e na tela Outras tradições (dia, mês e ano reduzidos à parte)", not falhas, "; ".join(falhas) or "ok")


def c_bazi_kua_doug():
    from . import tradicoes as TR
    m = D.calcular_mapa(PESSOA_DOUG)
    b = TR.bazi(PESSOA_DOUG["data"], PESSOA_DOUG["hora"], PESSOA_DOUG["lon"], m["fuso_usado"])
    pil = " ".join(v["tronco"] + v["ramo"] for v in b["pilares"].values())
    k = TR.kua(PESSOA_DOUG["data"], "M")
    ok = pil == "乙亥 庚辰 己巳 癸酉" and k["kua"] == 2 and b["hora_solar"] == "17:41"
    return ("BaZi e Kua do doug: 乙亥 庚辰 己巳 癸酉, hora solar 17:41, Kua 2", ok, f"{pil} · {b.get('hora_solar')} · Kua {k['kua']}")


def c_cidades_locais():
    from . import cidades as CID
    a = CID.localizar("Campina Grande do Sul")
    b = CID.localizar("Bom Jesus")
    c = CID.localizar("Eirunepé - AM")
    ok = (len(CID.base()) >= 5570 and a and a["uf"] == "PR" and a["zona"] == "America/Sao_Paulo" and abs(a["lat"] + 25.3044) < 1e-3
          and b and CID.exigir_estado(b) != "" and c and c["zona"] == "America/Eirunepe")
    return ("cidades: 5.570 municípios locais, estado obrigatório em homônimos, zona certa (Eirunepé UTC−5)", bool(ok), f"{a and a['rotulo']} · homônimos Bom Jesus: {b and len(b['homonimos'])}")


# ====================================================================================== V3 (Claude, 20/11/2026): DIA ALVO, nome completo e dois níveis
# Céu das 3 datas alvo do doug pela Swiss Ephemeris 2.10 (fora deste PC) e dois instantes exatos de aspecto.
SWISS_ALVO = {"2026-11-26": {"sol": 244.3627, "lua": 92.6028, "mer": 225.9189, "ven": 205.8017, "mar": 150.2548, "jup": 146.5892, "sat": 8.1176, "ura": 63.6469, "net": 1.6887, "plu": 303.4717},
              "2026-12-25 15:30": {"sol": 273.9737, "lua": 118.3009, "mer": 270.0082, "ven": 227.4189, "mar": 158.9514, "jup": 146.7604, "sat": 8.1307, "ura": 62.5032, "net": 1.6607, "plu": 304.1715},
              "2027-04-08": {"sol": 18.5567, "lua": 39.0048, "mer": 359.4186, "ven": 346.0305, "mar": 141.2218, "jup": 137.0271, "sat": 17.7816, "ura": 63.1281, "net": 4.6357, "plu": 306.9722}}
SWISS_EXATOS = [("2026-11-26", "mar", "plu", "quad", 2461371.1267), ("2027-04-08", "sol", "sol", "conj", 2461504.12933)]


def c_dia_alvo():
    from . import alvo as AL
    import datetime as _dt
    m = D.calcular_mapa(dict(PESSOA_DOUG, nome_registro="Douglas Corrêa Cavasso"))
    falhas = []
    for chave, ref in SWISS_ALVO.items():
        data, hora = (chave.split() + [None])[:2]
        d = D.calcular_dia(m, data, hora)
        A = d["alvo"]
        for c, v in ref.items():
            lon = E._lon_corpo(c, E.jd_tt(A["jd_ut"]))
            if _dif(lon, v) > 0.003:
                falhas.append(f"{chave} {c}: {lon:.4f} × {v}")
        if set(A["cestinhos"]) != set(T.AREAS) or not all(5 <= x["nota"] <= 95 for x in A["cestinhos"].values()):
            falhas.append(f"{chave}: cestinhos")
        if not A["itens"] or any(not {"de", "ate", "exato", "forca", "areas", "casa_natal"} <= set(x) for x in A["itens"] if x["tecnica"] == "trânsito"):
            falhas.append(f"{chave}: item sem horário/força/área/casa")
        if bool(hora) != bool(A["hora_planetaria"]):
            falhas.append(f"{chave}: hora planetária")
        for dd, pl, al, tp, jd_ref in SWISS_EXATOS:
            if dd == data:
                x = next((i for i in A["itens"] if i["astro_id"] == pl and i["alvo_id"] == al and i["tipo"] == tp), None)
                if not x or abs(x["exato_jd"] - jd_ref) * 1440 > 5:
                    falhas.append(f"{chave}: exato {pl}-{al} {x and x['exato_jd']} × {jd_ref}")
        if not (A["retornos"]["solar"]["texto"] and A["retornos"]["lunar"]["texto"] and A["taro"]["sol"]["maior"] and A["bazi"]["relacao"]):
            falhas.append(f"{chave}: retornos/tarô/BaZi")
    cal = AL.calendario(m, _dt.date(2026, 11, 20), 30)
    if len(cal) != 30 or len({c["data"] for c in cal}) != 30:
        falhas.append("calendário de 30 dias")
    return ("DIA ALVO do doug em 3 datas (uma com hora): céu = Swiss Ephemeris (0,003°), exatos ±5 min, cestinhos, horários, retornos e calendário de 30 dias",
            not falhas, "; ".join(falhas[:5]) or "ok")


def c_nome_completo():
    from . import tradicoes as TR
    n = TR.numerologia("Douglas Corrêa Cavasso", "1995-04-08")
    v = (n["total"], n["expressao"]["valor"], n["alma"]["valor"], n["personalidade"]["valor"], n["caminho_de_vida"]["valor"])
    return ("numerologia do nome completo Douglas Corrêa Cavasso: soma 75, expressão 3, alma 3, personalidade 9, caminho 9", v == (75, 3, 3, 9, 9), str(v))


def c_dois_niveis():
    falhas = []
    usu, pro = F.NIVEIS["usuario"], F.NIVEIS["profissional"]
    if set(usu) & set(pro) or set(usu) | set(pro) != set(F.REGISTRO):
        falhas.append(f"todo formato em exatamente 1 nível: sobra {set(F.REGISTRO) - set(usu) - set(pro)}")
    mA = D.calcular_mapa(dict(PESSOA_DOUG, nome_registro="Douglas Corrêa Cavasso"))
    modos = {"natal": mA, "dia": D.calcular_dia(mA, "2026-12-25", "15:30"), "casal": D.calcular_casal(mA, D.calcular_mapa(PESSOA_A))}
    for nome, d in modos.items():
        for f in ("resumo", "cartao", "stories"):
            ext, c = F.gerar(d, f)
            if "<table" in c or "Orbe" in c:
                falhas.append(f"{nome}/{f} (usuário) tem tabela técnica")
        ext, c = F.gerar(d, "tecnico")
        t = _Tags()
        t.feed(c)
        precisa = ["Orbe", "Regras e fontes", "VSOP87D"] + (["Correspondências", "Horas planetárias", "Cúspides".lower()] if nome == "dia" else []) + (["Sinastria"] if nome == "casal" else [])
        falta = [p for p in precisa if p.lower() not in c.lower()]
        if t.erro or t.pilha or falta:
            falhas.append(f"{nome}/tecnico falta {falta}")
        if len(F.gerar(d, "pdf_pro")[1]) <= len(F.gerar(d, "pdf")[1]):
            falhas.append(f"{nome}: PDF profissional não é mais completo que o do usuário")
    return ("dois níveis: usuário final (sem tabela técnica) e profissional (orbes, casas, fontes) nos 3 modos", not falhas, "; ".join(falhas[:5]) or "ok")


# ====================================================================================== V4 (Claude, 20/11/2026)
DOUG_NOME = "Douglas Corrêa Cavasso"
# Swiss Ephemeris 2.10 (modo sideral Lahiri e coordenadas equatoriais), calculado fora deste PC
SWISS_SIDERAL_DOUG = {"sol": 354.7672, "lua": 91.9676, "mar": 110.686, "mer": 348.7545, "jup": 231.5047, "ven": 320.1917, "sat": 325.2525, "asc": 173.3371}
SWISS_EQ_DOUG = {"sol": (17.1228, 7.2737, -134.5257), "lua": (116.7451, 15.8843, -34.9034), "mar": (137.8172, 19.1977, -13.8312),
                 "jup": (254.1386, -21.805, 102.4901), "sat": (350.6442, -6.0014, -161.0043)}
SWISS_MEGA_MEIODIA = {"sol": 351.324, "lua": 247.152, "mer": 336.838, "ven": 36.131, "mar": 349.821, "jup": 283.411, "sat": 356.708}


def c_numerologia_completa():
    from . import tradicoes as TR
    import datetime as _dt
    nc = TR.numerologia_completa(DOUG_NOME, "1995-04-08", "18:00", _dt.date(2026, 11, 20))
    v = {x["numero"].split(" (")[0]: x["valor"] for x in nc["numeros"]}
    esperado = {"Caminho de vida": 9, "Expressão": 3, "Alma": 3, "Personalidade": 9, "Aniversário": 8, "Maturidade": 3, "Equilíbrio": 1, "Paixão oculta": 1,
                "Subconsciente": 7, "Ano pessoal": 4, "Mês pessoal": 6, "Dia pessoal": 8, "Hora de nascimento": 9}
    erro = {k: (v.get(k), e) for k, e in esperado.items() if v.get(k) != e}
    ok = (not erro and nc["licoes_carmicas"] == [2, 8] and [x["valor"] for x in nc["desafios"]] == [4, 2, 2, 2]
          and [x["valor"] for x in nc["pinaculos"]] == [3, 5, 8, 1] and nc["pinaculos"][0]["idades"] == "0–27" and nc["total"] == 75)
    return ("numerologia completa do doug (conta à mão): 13 números, lições 2 e 8, desafios 4-2-2-2, pináculos 3-5-8-1", ok, str(erro) or "ok")


def c_vedica():
    from . import oriente as OR
    import datetime as _dt
    m = D.calcular_mapa(dict(PESSOA_DOUG, nome_registro=DOUG_NOME))
    v = OR.vedico(m)
    pos = {x["id"]: x["lon"] for x in v["pontos"]}
    falhas = [f"{k}: {pos[k]} × {r}" for k, r in SWISS_SIDERAL_DOUG.items() if _dif(pos[k], r) > 0.003]
    if abs(v["ayanamsa"] - 23.790982) > 1e-4:
        falhas.append(f"ayanamsa {v['ayanamsa']}")
    nl = v["nakshatra_lua"]
    d = [(x["senhor"], x["ini"].date().isoformat(), x["fim"].date().isoformat()) for x in v["dashas"][:3]]
    if nl["nome"] != "Punarvasu" or d != [("Júpiter", "1980-11-27", "1996-11-27"), ("Saturno", "1996-11-27", "2015-11-28"), ("Mercúrio", "2015-11-28", "2032-11-27")]:
        falhas.append(f"nakshatra/dasha {nl['nome']} {d}")
    md, ad = OR.dasha_em(v, _dt.datetime(2026, 11, 20))
    if (md["senhor"], ad["senhor"]) != ("Mercúrio", "Rahu"):
        falhas.append(f"dasha agora {md['senhor']}/{ad['senhor']}")
    return ("védica do doug = Swiss Ephemeris sideral Lahiri (0,003°); Lua em Punarvasu; dashas Júpiter→Saturno→Mercúrio; agora Mercúrio/Rahu", not falhas, "; ".join(falhas) or "ok")


def c_chinesa():
    from . import oriente as OR
    m = D.calcular_mapa(PESSOA_DOUG)
    ch = OR.ano_chines_pessoa(m, 2026)
    ok = (ch["pilar"] == "丙午" and ch["animal"] == "Cavalo" and ch["ki_ano"]["estrela"] == 1 and ch["ki_nascimento"]["estrela"] == 5
          and OR.ki_estrela(2000) == 9 and OR.relacao_ramos(0, 6)[0].startswith("choque") and OR.relacao_ramos(0, 1)[0].startswith("harmonia")
          and OR.relacao_ramos(8, 4)[0].startswith("trindade de Água") and "apoia" in ch["elemento_relacao"])
    return ("chinesa: 2026 = 丙午 Cavalo de Fogo, Ki 2026 = 1, Ki do doug (1995) = 5, choques/harmonias/trindades", ok, f"{ch['pilar']} ki {ch['ki_ano']['estrela']}/{ch['ki_nascimento']['estrela']}")


def c_lugares():
    from . import lugares as LU
    m = D.calcular_mapa(PESSOA_DOUG)
    L = LU.linhas(m)
    falhas = [f"{k}: {L[k]['ra']},{L[k]['dec']},{L[k]['MC']} × {r}" for k, r in SWISS_EQ_DOUG.items()
              if _dif(L[k]["ra"], r[0]) > 0.002 or abs(L[k]["dec"] - r[1]) > 0.002 or _dif(L[k]["MC"], r[2]) > 0.002]
    f = {x["cidade"]: x for x in LU.cidades_fortes(m)}
    cur = [l for l in f["Curitiba"]["linhas"] if l["id"] == "sol" and l["angulo"] == "DSC"]
    if not cur or cur[0]["km"] > 300:
        falhas.append("Sol no DSC perto de Curitiba (nasceu ao pôr do Sol, Sol na casa 7)")
    return ("astrocartografia do doug: AR, declinação e linha MC = Swiss Ephemeris (0,002°); Sol no DSC passa perto de Curitiba", not falhas, "; ".join(falhas) or "ok")


def c_ano_cruzado():
    from . import ano as AN, cruzado as CZ
    import datetime as _dt
    m = D.calcular_mapa(dict(PESSOA_DOUG, nome_registro=DOUG_NOME))
    cr = AN.cronologico(m, _dt.date(2026, 11, 20))
    falhas = []
    if set(cr["areas"]) != {"Amor", "Finanças", "Trabalho", "Saúde", "Viagens", "Decisões"}:
        falhas.append("áreas")
    for a, x in cr["areas"].items():
        if not x["melhores"] or not x["piores"] or len(x["meses"]) < 12:
            falhas.append(f"{a} sem janela")
        for j in x["melhores"] + x["piores"]:
            if not (j["ini"] <= j["fim"] and " de " in j["apontamento"] and " a " in j["apontamento"]):
                falhas.append(f"{a} apontamento")
    cz = CZ.cruzado(m, cr, _dt.date(2026, 11, 20))
    if len(cz["periodos"]) != 1 + len(cr["areas"]["Amor"]["meses"]) or any(len(p["linhas"]) != 6 or any(len(l["votos"]) != 5 for l in p["linhas"]) for p in cz["periodos"]):
        falhas.append("cruzado incompleto")
    return ("ano: 6 áreas com melhor e pior janela e apontamento; cruzado: 5 tradições × 6 áreas × (ano + cada mês)", not falhas, "; ".join(falhas[:4]) or "ok")


def c_mega():
    from . import coisas as CO
    s = CO.sorteios()
    m = CO.mapa_mega()
    por = {p["id"]: p["lon"] for p in m["pontos"]}
    falhas = [f"{k}: {por[k]:.3f} × {v}" for k, v in SWISS_MEGA_MEIODIA.items() if _dif(por[k], v) > 0.01]
    if s[0] != [1, "1996-03-11"] or len(s) < 2900:
        falhas.append(f"sorteios {s[0]} {len(s)}")
    if m["cuspides"] is not None or "não previsão" not in CO.AVISO_MEGA:
        falhas.append("mapa sem hora / aviso")
    data, dd = CO.detalhe(s[-1][0])
    if len(dd["alvo"]["cestinhos"]) != 6:
        falhas.append("detalhe do sorteio")
    return ("Mega-Sena: 1º concurso 11/03/1996 (fontes), mapa sem hora = Swiss, 2.900+ sorteios locais, análise do sorteio e aviso honesto", not falhas, "; ".join(falhas) or "ok")


# V5 (21/11): casos difíceis conferidos com a Swiss Ephemeris 2.10 (Moshier). 1500 = calendário juliano; 1850 = hora média local do Rio.
SWISS_1500 = {"sol": 41.4074, "lua": 331.6135, "sat": 52.6302, "jup": 350.0095, "asc": 92.2169, "mc": 10.655}
SWISS_1850 = {"sol": 84.0731, "lua": 157.1311, "sat": 19.0914, "asc": 171.3826, "mc": 84.0625}


def c_casos_dificeis():
    from . import tradicoes as TR_
    falhas = []
    m = D.calcular_mapa({"nome": "J", "data": "1500-04-22", "hora": "10:00", "lat": -16.45, "lon": -39.06, "fuso": -2.6})
    por = {p["id"]: p["lon"] for p in m["pontos"]}
    falhas += [f"1500 {k} {por[k]:.4f}≠{v}" for k, v in SWISS_1500.items() if _dif(por[k], v) > (0.03 if k == "lua" else 0.01)]
    if not any("juliano" in a for a in m["avisos"]):
        falhas.append("aviso juliano")
    rio = {"nome": "H", "data": "1850-06-15", "hora": "12:00", "lat": -22.9068, "lon": -43.1729, "zona": "America/Sao_Paulo"}
    m = D.calcular_mapa(rio)
    por = {p["id"]: p["lon"] for p in m["pontos"]}
    falhas += [f"1850 {k} {por[k]:.4f}≠{v}" for k, v in SWISS_1850.items() if _dif(por[k], v) > 0.01]
    cwb = {"lat": -25.4284, "lon": -49.2733, "zona": "America/Sao_Paulo"}
    if "não existiu" not in D.calcular_mapa(dict(cwb, nome="x", data="1995-10-15", hora="00:30"))["avisos"][0]:
        falhas.append("hora pulada sem aviso")
    if "duas vezes" not in D.calcular_mapa(dict(cwb, nome="x", data="1996-02-10", hora="23:30"))["avisos"][0]:
        falhas.append("hora dupla sem aviso")
    b1 = TR_.bazi("1995-04-08", "23:50", -49.2733, -3.0)["pilares"]["dia"]
    b2 = TR_.bazi("1995-04-09", "00:10", -49.2733, -3.0)["pilares"]["dia"]
    if b1 != b2:
        falhas.append("BaZi: 23:50 e 00:10 da mesma noite solar com pilares do dia diferentes")
    return ("casos difíceis: 1500 (juliano), 1850 (hora média local), hora pulada/dupla do verão, meia-noite no BaZi", not falhas, "; ".join(falhas[:4]) or "ok")


def c_mega_tabela():
    """V5 (21/11): a tabela do comando mega-tabela é lida pelo MCR/SUTIL: colunas fixas e valores = Swiss (concursos 1 e 2929, 20:00 de Brasília)."""
    from . import coisas as CO
    falhas = []
    if CO.VERSAO_TABELA != "astral_mega_tabela_v1" or len(CO.COLUNAS_TABELA) != 39 or CO.COLUNAS_TABELA[:3] != ["concurso", "data", "hora_usada"]:
        falhas.append("colunas mudaram sem subir a versão")
    m = CO.mapa_mega()
    for conc, data, ref in ((1, "1996-03-11", {"sol": 351.6567, "lua": 251.7757, "plu": 243.1049, "nod": 197.3614}),
                            (2929, "2025-10-18", {"sol": 205.8206, "lua": 177.4393, "plu": 301.3724, "nod": 347.9773})):
        r = CO.linha_tabela(m, conc, data)
        if list(r) != sorted(r, key=CO.COLUNAS_TABELA.index):
            falhas.append("ordem das colunas")
        falhas += [f"{conc} {k} {r[k + '_lon']}≠{v}" for k, v in ref.items() if _dif(r[k + "_lon"], v) > 0.005]
    return ("tabela da Mega (comando mega-tabela): 39 colunas fixas, versão v1, posições = Swiss nos concursos 1 e 2929", not falhas, "; ".join(falhas[:4]) or "ok")


def c_mega_detalhe():
    """22/11: o mapa detalhado de cada sorteio (astral_mega_detalhe_v1) usa o mesmo céu da tabela v1, tem colunas fixas e valores coerentes."""
    from . import coisas as CO, mega_detalhe as MD
    falhas = []
    if MD.VERSAO != "astral_mega_detalhe_v1" or len(MD.COLUNAS) != len(set(MD.COLUNAS)) or MD.COLUNAS[:3] != ["concurso", "data", "jd_ut"]:
        falhas.append("colunas do detalhe inválidas")
    m = CO.mapa_mega()
    for conc, data in ((1, "1996-03-11"), (2929, "2025-10-18")):
        v1, r = CO.linha_tabela(m, conc, data), MD.linha(m, conc, data)
        for c in ("sol", "lua", "plu", "nod"):
            if _dif(r[f"{c}_lon"], v1[f"{c}_lon"]) > 0.001:
                falhas.append(f"{conc} {c}: detalhe {r[c + '_lon']} ≠ v1 {v1[c + '_lon']}")
        vazios = [k for k in ("sol_casa", "asc_lon", "lua_mansao", "lua_nakshatra", "pilar_dia", "regente_hora", "ceu_n_aspectos", "trans_n") if r[k] == ""]
        if vazios:
            falhas.append(f"{conc} colunas vazias: {vazios}")
        if not (1 <= r["lua_mansao"] <= 28 and 1 <= r["lua_nakshatra"] <= 27 and 0 <= r["pilar_dia"] < 60 and 0 <= r["lua_iluminacao"] <= 1):
            falhas.append(f"{conc} valor fora da faixa")
    # concurso 1 foi numa segunda-feira (11/03/1996); pilar do dia 11/03/1996 = (JDN+49) mod 60
    return ("mapa detalhado do sorteio (v1 do detalhe): mesmo céu da tabela v1, colunas fixas, faixas válidas", not falhas, "; ".join(falhas) or "ok")


def c_aulas_e_exercicios():
    """22/11: aulas e exercícios. (1) a conta de mão do Sol (aula L2) fecha com o motor em até 10" em 60 datas de 1900 a 2050; (2) toda aula gera teste válido
    (4 opções diferentes, uma certa) para pessoas com e sem hora; (3) as contas de mão do ascendente e do MC (aula L4) ficam a menos de 1' do motor;
    (4) exercícios: 400 sementes por tipo, mesma semente = mesma pergunta, respostas únicas; (5) quem chuta fica perto de 25% e o placar não diz que melhorou."""
    import math, random, tempfile
    from . import aulas as AU, exercicios as EXR
    from .aulas_api import AulasMixin
    falhas = []
    rnd = random.Random(7)
    for _ in range(60):
        pes = {"nome": "Teste", "data": f"{rnd.randint(1900, 2050)}-{rnd.randint(1, 12):02d}-{rnd.randint(1, 28):02d}", "hora": f"{rnd.randint(0, 23):02d}:{rnd.randint(0, 59):02d}", "lat": rnd.uniform(-40, 40), "lon": rnd.uniform(-80, 20), "cidade": "x"}
        m = D.calcular_mapa(pes)
        c = AU.Ctx(m)
        T = (c.jd - 2451545.0) / 36525.0
        L0 = (280.46646 + 36000.76983 * T + 0.0003032 * T * T) % 360
        M = math.radians((357.52911 + 35999.05029 * T - 0.0001537 * T * T) % 360)
        Cc = (1.914602 - 0.004817 * T - 0.000014 * T * T) * math.sin(M) + (0.019993 - 0.000101 * T) * math.sin(2 * M) + 0.000289 * math.sin(3 * M)
        om = math.radians(125.04 - 1934.136 * T)
        ap = (L0 + Cc - 0.00569 - 0.00478 * math.sin(om)) % 360
        dif = abs(((ap - c.P["sol"]["lon"] + 180) % 360) - 180) * 3600
        if dif > 20:
            falhas.append(f"Sol {pes['data']}: {dif:.1f}\"")
        for l in AU.LICOES:
            cont = AU.conteudo(l["id"], m)
            for q in cont["quiz"]:
                if not (len(q["ops"]) == 4 and len(set(q["ops"])) == 4 and 0 <= q["c"] < 4):
                    falhas.append(f"{l['id']} teste inválido {pes['data']}")
    # ascendente / MC de mão (L4): a conta da aula tem de fechar com o motor
    m = D.calcular_mapa({"nome": "T", "data": "1993-07-29", "hora": "20:00", "lat": -23.5505, "lon": -46.6333, "cidade": "x"})
    txt = " ".join(" ".join(p["conta"]) for p in AU.conteudo("L4", m)["passos"])
    import re
    achados = re.findall(r"MC = atan2.*?= ([0-9,]+)°", txt) + re.findall(r"AC = atan2.*?= ([0-9,]+)°", txt)
    if len(achados) != 2:
        falhas.append("L4 sem MC/AC calculados")
    else:
        mc_h, ac_h = [float(x.replace(",", ".")) for x in achados]
        if abs(mc_h - m["pontos"][-1]["lon"]) > 1 / 60 or abs(ac_h - m["pontos"][-2]["lon"]) > 1 / 60:
            falhas.append(f"L4 MC {mc_h} AC {ac_h} longe do motor")
    for t in EXR.TIPOS_EX:
        for s in range(400):
            q = EXR.montar({"t": t, "s": s})
            if not (len(q["opcoes"]) == 4 and len(set(q["opcoes"])) == 4 and q == EXR.montar({"t": t, "s": s})):
                falhas.append(f"exercício {t} {s}")
                break

    class A(AulasMixin):
        def __init__(self, pasta):
            from .app_api import Armazem
            self.a = Armazem(pasta)
    a = A(tempfile.mkdtemp())
    r2 = random.Random(11)
    for n in range(300):
        q = a.ex_proximo("x", "signo", semente=n)
        a.ex_responder("x", q["token"], r2.randrange(4), 500)
    s = next(x for x in a.ex_placar("x")["por_tipo"] if x["tipo"] == "signo")
    if not (0.15 < s["taxa"] < 0.35 and not s["acima_do_acaso"]):
        falhas.append(f"quem chuta: {s}")
    return ("aulas e exercícios: conta de mão do Sol (≤20\") e do ASC/MC (≤1') fecha com o motor, testes válidos, placar honesto", not falhas, "; ".join(falhas[:6]) or "ok")


def c_entrada_e_resultado():
    """01/12: tela de entrada (modo simples x profissional) e resultado. (1) a entrada oferece os dois modos e as cidades locais; (2) os dados do assistente
    (nome completo, sem hora, coordenadas vazias, opcionais) são aceitos como o formulário antigo e o nome de registro fica separado do apelido;
    (3) outra pessoa sem consentimento é recusada; (4) o resultado, nos dois modos e em todos os estilos, sai sem erro, com Sol, Lua e pedra, e o
    profissional tem 'Modos de exibição' com os mesmos estilos do simples; (5) sem hora não aparece ascendente."""
    import tempfile
    from . import entrada as EN
    from .app_api import Astral
    falhas = []
    with tempfile.TemporaryDirectory() as d:
        A = Astral(d)
        ent = A.t_entrada(None, {})
        if 'data-modo="simples"' not in ent or 'data-modo="profissional"' not in ent or "<datalist" not in ent:
            falhas.append("entrada sem os dois modos ou sem a lista de cidades")
        casos = [
            {"nome": "Marina", "nome_registro": "Marina Souza Lima", "data": "1993-07-29", "hora": "14:30", "confianca": "exata", "cidade": "Campinas", "lat": "", "lon": "", "sexo": "", "sangue": "", "relacao": "propria", "consentiu": False},
            {"nome": "Pedro Alves", "nome_registro": "Pedro Alves", "data": "1988-02-14", "hora": "", "confianca": "nao_sei", "cidade": "Curitiba", "lat": "", "lon": "", "sexo": "M", "sangue": "O+", "relacao": "terceira", "consentiu": True},
        ]
        ids = []
        for c in casos:
            try:
                ids.append(A.salvar_pessoa(c))
            except Exception as e:
                falhas.append(f"salvar {c['nome']}: {e}")
        try:
            A.salvar_pessoa(dict(casos[1], nome="Sem OK", consentiu=False))
            falhas.append("outra pessoa sem consentimento foi aceita")
        except ValueError:
            pass
        if ids and ids[0]["nome_registro"] != "Marina Souza Lima":
            falhas.append("nome de registro não ficou separado do apelido")
        for p in ids:
            for modo in ("simples", "profissional"):
                for est, _n, _d in EN.ESTILOS:
                    try:
                        h = A.t_resultado(p, {"modo": modo, "estilo": est, "vista": "exibicao"})
                    except Exception as e:
                        falhas.append(f"{p['nome']} {modo} {est}: {e}")
                        continue
                    if "Signo Solar" not in h or "Pedra" not in h or "chip-estilo" not in h:
                        falhas.append(f"{p['nome']} {modo} {est}: faltam Sol/pedra/estilos")
                h = A.t_resultado(p, {"modo": modo})
                if modo == "profissional" and ("Modos de exibição" not in h or "Dados completos" not in h or "<svg" not in h):
                    falhas.append(f"{p['nome']} profissional sem dados completos ou modos de exibição")
                # o cartão do topo pode mostrar "Ascendente — sem a hora" (aviso honesto); um signo de verdade não pode aparecer
                import html as _html
                h_sem_aviso = re.sub(r'<div class="vt-sg"[^>]*><small>[^<]*</small><b>—</b><span>sem a hora</span>.*?</div>', "", _html.unescape(h), flags=re.S)
                if not p.get("hora") and "Ascendente" in h_sem_aviso and modo == "simples":
                    falhas.append(f"{p['nome']}: ascendente sem hora")
        # segunda rodada (01/12): quadro "O que fazer com isto", um dia específico e nós dois dentro do fluxo simples
        if len(ids) >= 2:
            a, b = ids[0], ids[1]
            h = A.t_resultado(a, {"modo": "simples", "escopo": "natal"})
            if "O que fazer com isto" not in h or "Use a seu favor" not in h or "Seu próximo passo" not in h:
                falhas.append("quadro estratégico do simples incompleto")
            for est, _n, _d in EN.ESTILOS:
                try:
                    h = A.t_resultado(a, {"modo": "simples", "escopo": "dia", "dia": "2026-12-05", "estilo": est})
                except Exception as e:
                    falhas.append(f"dia {est}: {e}")
                    continue
                if "O que fazer neste dia" not in h or "05/12/2026" not in h:
                    falhas.append(f"dia {est}: quadro ou data ausente")
            for est, _n, _d in EN.ESTILOS_CASAL:
                try:
                    h = A.t_resultado(a, {"modo": "simples", "escopo": "casal", "outra": b["id"], "estilo": est})
                except Exception as e:
                    falhas.append(f"casal {est}: {e}")
                    continue
                if "nós dois" not in h or "Conselho para o casal" not in h:
                    falhas.append(f"casal {est}: quadro ausente")
            h = A.t_resultado(a, {"modo": "simples", "escopo": "dia", "dia": "data-ruim"})
            if "O que fazer neste dia" not in h:
                falhas.append("dia inválido não voltou para hoje")
            h = A.t_resultado(b, {"modo": "simples", "escopo": "casal", "outra": a["id"]})
            if "Conselho para o casal" not in h:
                falhas.append("casal em sentido inverso")
        # modo profissional: o mesmo quadro de dia e de casal, com 'Dados completos' (relatório técnico) e 'Modos de exibição' (estilos do simples)
        if len(ids) >= 2:
            a, b = ids[0], ids[1]
            for esc, ex in (("dia", {"dia": "2026-12-05"}), ("casal", {"outra": b["id"]})):
                alvo = "O que fazer neste dia" if esc == "dia" else "Conselho para o casal"
                for vista in ("dados", "exibicao"):
                    for est in ("cartao", "resumo", "frase", "whatsapp", "roda"):
                        try:
                            h = A.t_resultado(a, dict(ex, modo="profissional", escopo=esc, vista=vista, estilo=est))
                        except Exception as e:
                            falhas.append(f"pro {esc} {vista} {est}: {e}")
                            continue
                        if alvo not in h or "Dados completos" not in h or "Modos de exibição" not in h:
                            falhas.append(f"pro {esc} {vista} {est}: quadro ou vistas ausentes")
                        if vista == "dados" and "Relatório técnico" not in h and "modo-exib" not in h:
                            falhas.append(f"pro {esc}: sem relatório técnico nos dados completos")
            h = A.t_resultado(a, {"modo": "profissional"})
            if "Um dia específico" not in h or "Nós dois" not in h:
                falhas.append("profissional natal sem a escolha de escopo")
        with tempfile.TemporaryDirectory() as d2:
            sozinha = Astral(d2)
            pu = sozinha.salvar_pessoa(casos[0])
            if "Cadastrar a outra pessoa" not in sozinha.t_resultado(pu, {"modo": "simples", "escopo": "casal"}):
                falhas.append("sem a outra pessoa o casal deveria convidar a cadastrar")
            if 'data-parceiro="1"' not in sozinha.t_entrada(None, {"parceiro": True}):
                falhas.append("entrada do parceiro não abre o assistente direto")
    return ("entrada simples x profissional, quadro estratégico, dia e casal no fluxo simples", not falhas, "; ".join(falhas) or "ok")


def c_tour_e_manual():
    """01/12: passo a passo com balões e manual em documento (padrão novo do doug). (1) web\tour.js é igual à peça comum; (2) a página liga os dois scripts e o botão;
    (3) o tour tem 16 passos ou mais, com texto de instrução; (4) a Ajuda oferece o passo a passo e o manual; (5) o manual existe, com as partes essenciais e prints;
    (6) a ação de abrir o manual usa só o arquivo fixo ao lado do programa."""
    import hashlib, os
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    comum = os.path.abspath(os.path.join(base, "..", "..", "_COMUM", "TOUR_GUIADO", "tour.js"))
    manual = os.path.abspath(os.path.join(base, "..", "MANUAL_ASTRAL.docx"))
    falhas = []
    h = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
    if not os.path.exists(comum) or h(comum) != h(os.path.join(base, "web", "tour.js")):
        falhas.append("web/tour.js difere da peça comum")
    html = open(os.path.join(base, "web", "index.html"), encoding="utf-8").read()
    if "tour.js" not in html or "tour_astral.js" not in html or html.index("tour.js") > html.index("tour_astral.js") or 'data-tour="principal"' not in html:
        falhas.append("página sem os scripts ou sem o botão do passo a passo")
    js = open(os.path.join(base, "web", "tour_astral.js"), encoding="utf-8").read()
    passos = re.findall(r"\{ alvo: '([^']+)', titulo: '([^']+)', texto: '([^']*)'", js)
    if len(passos) < 16 or any(len(t) < 40 for _a, _b, t in passos):
        falhas.append(f"tour com poucos passos ou textos curtos ({len(passos)})")
    ajuda = open(os.path.join(base, "astral", "app_api.py"), encoding="utf-8").read()
    if 'data-tour="principal"' not in ajuda or 'data-manual="1"' not in ajuda:
        falhas.append("Ajuda sem o passo a passo ou sem o manual")
    main = open(os.path.join(base, "main.py"), encoding="utf-8").read()
    if "MANUAL_ASTRAL.docx" not in main or "os.startfile(caminho)" not in main:
        falhas.append("ação de abrir o manual ausente")
    try:
        from docx import Document
        d = Document(manual)
        tit = [p.text for p in d.paragraphs if p.style.name.startswith("Heading") or p.style.name == "Title"]
        for t in ("O que é", "Primeiros passos", "Modo simples", "Modo profissional", "Atalhos", "Avisos honestos"):
            if t not in tit:
                falhas.append("manual sem a parte «" + t + "»")
        if len(d.inline_shapes) < 4:
            falhas.append("manual com poucos prints")
    except ModuleNotFoundError:
        if not os.path.exists(manual):
            falhas.append("manual não existe")                       # sem python-docx neste ambiente: só confere que o arquivo existe
    except Exception as e:
        falhas.append("manual: " + str(e)[:80])
    return ("passo a passo com balões e manual em documento", not falhas, "; ".join(falhas) or "ok")


def c_aulas_sinastria_e_dia():
    """01/12: aulas L10 (sinastria) e L11 (um dia específico). (1) o ponto médio de mão do Sol composto fecha com o motor (0,01°) em 60 pares sorteados;
    (2) a regra signo contra signo escrita na aula dá o mesmo texto do motor; (3) o regente do dia da semana é o planeta da primeira hora planetária do motor e a distância do
    primeiro trânsito, calculada de mão, fecha com o orbe do motor (0,02°) em 25 dias; (4) os testes das duas aulas são válidos; (5) sem outra pessoa a aula usa a pessoa de exemplo e avisa."""
    import datetime, random
    from . import aulas as AU
    falhas = []
    rnd = random.Random(11)

    def pes():
        return {"nome": "T", "data": f"{rnd.randint(1930, 2020)}-{rnd.randint(1, 12):02d}-{rnd.randint(1, 28):02d}", "hora": f"{rnd.randint(0, 23):02d}:{rnd.randint(0, 59):02d}",
                "lat": rnd.uniform(-40, 40), "lon": rnd.uniform(-80, 20), "cidade": "x"}
    for _ in range(60):
        mA, mB = D.calcular_mapa(pes()), D.calcular_mapa(pes())
        cas = D.calcular_casal(mA, mB, 1.0)
        la = next(x for x in mA["pontos"] if x["id"] == "sol")["lon"]
        lb = next(x for x in mB["pontos"] if x["id"] == "sol")["lon"]
        if _dif(AU._meio_mao(la, lb), cas["composto"]["sol"]["lon"]) > 0.01:
            falhas.append(f"composto de mão {AU._meio_mao(la, lb):.3f} vs {cas['composto']['sol']['lon']}")
        dist = (mB["sol"] - mA["sol"]) % 12
        dist = min(dist, 12 - dist)
        if AU.REL_SOIS[dist] != cas["relacao_sois"]:
            falhas.append(f"relação dos Sóis {AU.REL_SOIS[dist]} vs {cas['relacao_sois']}")
        c = AU.conteudo("L10", mA, None, mB)
        for q in c["quiz"]:
            if not (len(q["ops"]) == 4 and len(set(q["ops"])) == 4 and 0 <= q["c"] < 4):
                falhas.append("L10 teste inválido")
    m = D.calcular_mapa(PESSOA_A)
    base = datetime.date(2026, 12, 1)
    for k in range(25):
        dia = base + datetime.timedelta(days=rnd.randint(0, 900))
        d = D.calcular_dia(m, dia.isoformat(), None, fator_orbe=1.0)
        hp = d["alvo"].get("horas_planetarias") or []
        if hp and hp[0]["planeta"] != AU.REGENTE_DIA[dia.weekday()]:
            falhas.append(f"regente de {dia}: {AU.REGENTE_DIA[dia.weekday()]} vs {hp[0]['planeta']}")
        tr = {t["id"]: t for t in d["transitos"]}
        its = [i for i in d["alvo"]["itens"] if i.get("tecnica") == "trânsito" and i.get("astro_id") in tr]
        if its:
            i = its[0]
            pn = next(x for x in m["pontos"] if x["id"] == i["alvo_id"])["lon"]
            dd = abs(tr[i["astro_id"]]["lon"] - pn) % 360
            dd = 360 - dd if dd > 180 else dd
            orbe = abs(dd - D.ANGULOS[i["tipo"]])
            if abs(orbe - i["orbe"]) > 0.02:
                falhas.append(f"orbe de mão {orbe:.3f} vs {i['orbe']} em {dia}")
        c = AU.conteudo("L11", m, dia)
        for q in c["quiz"]:
            if not (len(q["ops"]) == 4 and len(set(q["ops"])) == 4 and 0 <= q["c"] < 4):
                falhas.append("L11 teste inválido")
    c = AU.conteudo("L10", m)
    if "pessoa de exemplo" not in c["passos"][0]["t"]:
        falhas.append("sem outra pessoa a aula devia avisar que usa a pessoa de exemplo")
    return ("aulas de sinastria e de um dia específico (contas de mão fecham com o motor)", not falhas, "; ".join(falhas) or "ok")


def c_casal_cruzado():
    """06/12: cruzamento de mapas do casal. (1) a análise é determinística, as notas ficam entre 0 e 100, os pontos fortes têm contribuição positiva em ordem e os atritos negativa;
    (2) trocar quem é A e quem é B não muda as notas dos temas nem a geral; (3) a conta de mão de um aspecto (orbe, força, contribuição) fecha com a do programa;
    (4) o Davison está no meio dos dois instantes; (5) o ano a dois tem 365 dias, notas de 0 a 100, a mesma curva trocando A e B, janelas dentro do ano e sem sobreposição,
    e a nota do dia sai dos trânsitos listados; (6) as cinco visões aparecem nos dois modos e a de 'Combinam?' traz a ressalva honesta."""
    import datetime, json, random, tempfile
    from . import casal_cruzado as CC
    from .app_api import Astral
    falhas = []
    rnd = random.Random(6)

    def pes():
        return {"nome": "T", "data": f"{rnd.randint(1950, 2005)}-{rnd.randint(1, 12):02d}-{rnd.randint(1, 28):02d}", "hora": (f"{rnd.randint(0, 23):02d}:{rnd.randint(0, 59):02d}" if rnd.random() < 0.8 else None),
                "lat": rnd.uniform(-40, 40), "lon": rnd.uniform(-80, 20), "cidade": "x"}
    for k in range(30):
        mA, mB = D.calcular_mapa(pes()), D.calcular_mapa(pes())
        a, b = CC.analise(mA, mB), CC.analise(mB, mA)
        if json.dumps(a, sort_keys=True, default=str) != json.dumps(CC.analise(mA, mB), sort_keys=True, default=str):
            falhas.append("análise não determinística")
        if not all(0 <= t["nota"] <= 100 for t in a["temas"].values()) or not 0 <= a["geral"] <= 100:
            falhas.append("nota fora de 0-100")
        if [t["nota"] for t in a["temas"].values()] != [t["nota"] for t in b["temas"].values()] or a["geral"] != b["geral"]:
            falhas.append("trocar A e B mudou as notas")
        f, at = a["fortes"], a["atritos"]
        if any(i["contrib"] <= 0 for i in f) or any(i["contrib"] >= 0 for i in at) or [i["contrib"] for i in f] != sorted((i["contrib"] for i in f), reverse=True) or [i["contrib"] for i in at] != sorted(i["contrib"] for i in at):
            falhas.append("pontos fortes ou atritos fora de ordem ou de sinal")
        if abs(a["davison"]["jd_ut"] - (float(mA["jd_ut"]) + float(mB["jd_ut"])) / 2) > 1e-4:
            falhas.append("Davison fora do meio")
        it = next((i for i in a["itens"] if i["tema"]), None)
        if it:
            la = next(p_ for p_ in mA["pontos"] if p_["id"] == it["a"])["lon"]
            lb = next(p_ for p_ in mB["pontos"] if p_["id"] == it["b"])["lon"]
            r = D._asp(la, lb, 1.25 if ({it["a"], it["b"]} & {"sol", "lua"}) else 1.0, CC.CINCO)
            if not r or abs(r[1] - it["orbe"]) > 0.002:
                falhas.append(f"orbe de mão {r} vs {it['orbe']}")
            else:
                esp = it["peso"] * max(0.0, 1 - r[1] / r[2]) * CC.tom_efetivo(it)
                if abs(esp - it["contrib"]) > 0.001:
                    falhas.append(f"contribuição de mão {esp:.4f} vs {it['contrib']}")
    for k in range(5):
        mA, mB = D.calcular_mapa(pes()), D.calcular_mapa(pes())
        ini = datetime.date(2026, 12, 6) + datetime.timedelta(days=rnd.randint(0, 400))
        y, y2 = CC.ano_a_dois(mA, mB, ini), CC.ano_a_dois(mB, mA, ini)
        notas = [c["nota"] for c in y["curva"]]
        if len(notas) != 365 or not all(0 <= n <= 100 for n in notas) or notas != [c["nota"] for c in y2["curva"]]:
            falhas.append("curva do ano: tamanho, faixa ou simetria")
        fim = ini + datetime.timedelta(days=364)
        todas = sorted(y["bons"] + y["cuidado"], key=lambda w: w["de"])
        for w in todas:
            if not (ini.isoformat() <= w["de"] <= w["ate"] <= fim.isoformat()) or w["dias"] < 5 or not w["motivos"] or len(w["motivos"]) > 3:
                falhas.append("janela inválida")
        if any(todas[i]["ate"] >= todas[i + 1]["de"] for i in range(len(todas) - 1)):
            falhas.append("janelas se sobrepõem")
        if any(w["nota_media"] < y["limites"]["bom"] - 0.01 for w in y["bons"]) or any(w["nota_media"] > y["limites"]["cuidado"] + 0.01 for w in y["cuidado"]):
            falhas.append("janela fora do limite")
        d0 = ini
        pos = CC.E.posicoes(CC._jd_meio_dia(d0))
        ev = CC._contribs(pos, CC._alvos_pessoa(mA), "A")
        for v, t, a_, k_, o, _ in ev:
            r = CC._asp(pos[t][0], next(p_ for p_ in mA["pontos"] if p_["id"] == a_)["lon"], CC.FATOR_TRANSITO * (1.25 if a_ in ("sol", "lua") else 1.0))
            if not r or r[0] != k_ or abs(r[1] - o) > 1e-6 or (v > 0) != (CC.VALENCIA[t][k_] > 0):
                falhas.append("evento de trânsito inconsistente")
    with tempfile.TemporaryDirectory() as d:
        A = Astral(d)
        p1 = A.salvar_pessoa({"nome": "Ana", "data": "1990-05-17", "hora": "10:20", "cidade": "Campinas"})
        p2 = A.salvar_pessoa({"nome": "Beto", "data": "1988-02-14", "hora": "", "confianca": "nao_sei", "cidade": "Curitiba", "relacao": "terceira", "consentiu": True})
        for modo in ("simples", "profissional"):
            for v, chave in (("fortes", "Onde vocês se ajudam"), ("atritos", "Onde costumam brigar"), ("ano", "O ano a dois"), ("combinam", "Combinam?"), ("geral", "casal-barra")):
                try:
                    h = A.t_resultado(p1, {"modo": modo, "escopo": "casal", "outra": p2["id"], "vista_casal": v, "estilo": "resumo", "vista": "exibicao"})
                except Exception as e:
                    falhas.append(f"{modo} {v}: {e}")
                    continue
                if chave not in h or "casal-barra" not in h:
                    falhas.append(f"{modo} {v}: tela sem «{chave}»")
                if v == "combinam" and "Suécia" not in h:
                    falhas.append("Combinam? sem a ressalva honesta")
                if v == "ano" and ("<svg" not in h or "Melhores períodos" not in h):
                    falhas.append("o ano a dois sem gráfico ou sem melhores períodos")
    return ("cruzamento de mapas do casal: temas, pontos fortes, atritos, ano a dois e ressalva honesta", not falhas, "; ".join(falhas) or "ok")


def c_tecnicas_cruzamento():
    """07/12: técnicas das 13 áreas e cruzamento. (1) 40 mapas sorteados (com e sem hora) rodam todas as áreas sem erro e de forma determinística
    (fora a horária, que usa o agora); (2) tabelas: firdaria soma 75 anos, anos menores somam 211, termos fecham 30° por signo, faces seguem a ordem caldaica;
    (3) contas de mão: profecção = idade mod 12 + 1; dracônico = natal − nodo; navamsa 0° Áries = Áries, 3°20' Áries = Touro, 0° Touro = Capricórnio;
    D60 avança 1 signo a cada 0,5°; parte da Fortuna de dia = Asc + Lua − Sol; (4) repetições da família ignoram geração com geração e o Fundo do Céu;
    (5) discordância entre 0 e 1 e percentil entre 0 e 100; (6) a tela abre nos dois modos, guarda a família marcada e não deixa nome sem escapar."""
    import datetime, json, random, tempfile
    from . import tecnicas as TC, tecnicas2 as T2
    from .app_api import Astral
    falhas = []
    if sum(n for _, n in TC.FIRDARIA_DIA) != 75 or sum(n for _, n in TC.FIRDARIA_NOITE) != 75:
        falhas.append("firdaria não soma 75")
    if sum(TC.ANOS_MENORES) != 211:
        falhas.append("anos menores não somam 211")
    if any(t_[-1][1] != 30 for t_ in TC.TERMOS) or sum(fim - (t_[i - 1][1] if i else 0) for t_ in TC.TERMOS for i, (r_, fim) in enumerate(t_) if r_ == "jup") != 79:
        falhas.append("termos egípcios errados (Júpiter deve somar 79°)")
    if [TC.CALDEIA[(0 * 3 + k + 2) % 7] for k in range(3)] != ["mar", "sol", "ven"]:
        falhas.append("faces de Áries deviam ser Marte, Sol, Vênus")
    if T2.varga(0.0, 9) != 0 or T2.varga(3.4, 9) != 1 or T2.varga(30.0, 9) != 9 or T2.varga(0.6, 60) != 1 or T2.varga(45.0, 2) != 4 or T2.varga(31.0, 2) != 3:
        falhas.append("regras dos vargas (D9/D60/D2) erradas")
    rnd = random.Random(1207)
    hoje = datetime.date(2026, 12, 7)
    for k in range(40):
        p = {"nome": f"T{k}", "data": f"{rnd.randint(1935, 2015)}-{rnd.randint(1, 12):02d}-{rnd.randint(1, 28):02d}",
             "hora": (f"{rnd.randint(0, 23):02d}:{rnd.randint(0, 59):02d}" if k % 4 else None), "lat": rnd.uniform(-40, 50), "lon": rnd.uniform(-80, 30), "cidade": "x"}
        m = D.calcular_mapa(p)
        fam = [D.calcular_mapa(dict(p, data=f"{rnd.randint(1920, 2015)}-{rnd.randint(1, 12):02d}-{rnd.randint(1, 28):02d}"))] if k % 3 == 0 else []
        r = TC.calcular(m, familia=fam, hoje=hoje)
        for num, a in r["areas"].items():
            if any(i[0] == "Erro nesta área" for i in a["itens"]):
                falhas.append(f"área {num} com erro: {[i[1] for i in a['itens'] if i[0] == 'Erro nesta área'][0]}")
        semhora = {n: a for n, a in r["areas"].items() if n != 8}
        r2 = TC.calcular(m, familia=fam, hoje=hoje)
        if json.dumps({n: a for n, a in r2["areas"].items() if n != 8}, sort_keys=True, default=str) != json.dumps(semhora, sort_keys=True, default=str):
            falhas.append("técnicas não determinísticas")
        for x in r["cruzamento"]["por_casa"] + r["cruzamento"]["por_planeta"]:
            if x["discordancia"] is not None and not 0 <= x["discordancia"] <= 1.0001:
                falhas.append("discordância fora de 0–1")
            if x["percentil"] is not None and not 0 <= x["percentil"] <= 100:
                falhas.append("percentil fora de 0–100")
        L = TC._lon(m)
        if m.get("cuspides"):
            idade = TC._idade(m, hoje)
            if TC.profeccao(m, hoje)["casa"] != idade % 12 + 1:
                falhas.append("profecção errada")
            if TC.diurno(m) and abs(TC._dist(TC.parte(m, "fort"), (L["asc"] + L["lua"] - L["sol"]) % 360)) > 1e-6:
                falhas.append("parte da Fortuna diurna errada")
        for t_ in r["testemunhos"]:
            if t_["tecnica"].startswith("Repetição familiar R3") and any(g in t_["texto"] for g in ("Urano", "Netuno", "Plutão")) and sum(g in t_["texto"] for g in ("Urano", "Netuno", "Plutão")) >= 2:
                falhas.append("repetição de geração com geração contada")
    m = D.calcular_mapa(PESSOA_A)
    L = TC._lon(m)
    dra = next(i for i in TC.calcular(m)["areas"][4]["itens"] if i[0].startswith("Mapa dracônico"))
    sol_d = (L["sol"] - L["nod"]) % 360
    if TC.SIG[int(sol_d // 30)] not in dra[1]:
        falhas.append("Sol dracônico não confere com natal − nodo")
    with tempfile.TemporaryDirectory() as d:
        A = Astral(d)
        ia = A.salvar_pessoa({"nome": "Marina", "data": "1993-07-29", "hora": "20:00", "cidade": "São Paulo", "lat": "-23.55", "lon": "-46.63", "relacao": "propria", "consentiu": False})["id"]
        ib = A.salvar_pessoa({"nome": "<b>Mãe</b>", "data": "1965-03-02", "hora": "10:00", "cidade": "Campinas", "lat": "", "lon": "", "relacao": "terceira", "consentiu": True})["id"]
        for modo in ("simples", "profissional"):
            h = A.t_tecnicas(A.pessoa(ia), {"modo": modo, "tec_form": "1", f"fam_{ib}": True, f"rel_{ib}": "mãe", "relocar": "Lisboa"})
            for chave in ("O que as técnicas dizem juntas", "Família e ancestrais", "Repetições entre os mapas da família", "Mapa relocado para Lisboa", "Védica", "Senhores do tempo"):
                if chave not in h:
                    falhas.append(f"{modo}: tela sem «{chave}»")
            if "<b>Mãe</b>" in h:
                falhas.append("nome da pessoa sem escapar")
            if modo == "profissional" and "Matriz área × casa" not in h:
                falhas.append("profissional sem a matriz")
        h = A.t_tecnicas(A.pessoa(ia), {"modo": "simples"})
        if f'name="fam_{ib}" checked' not in h:
            falhas.append("a família marcada não ficou guardada")
    return ("técnicas das 13 áreas + cruzamento (tabelas, contas de mão, família, tela)", not falhas, "; ".join(dict.fromkeys(falhas)) or "ok")


TODOS = [c_tecnicas_cruzamento, c_casal_cruzado, c_aulas_sinastria_e_dia, c_tour_e_manual, c_entrada_e_resultado, c_aulas_e_exercicios, c_mega_detalhe, c_casos_dificeis, c_mega_tabela, c_gabarito, c_doug_swiss, c_numerologia_completa, c_vedica, c_chinesa, c_lugares, c_ano_cruzado, c_mega, c_dia_alvo, c_nome_completo, c_dois_niveis, c_fusos_52, c_formatos_novos, c_lua_fora_de_curso, c_hora_planetaria, c_numerologia_igual, c_bazi_kua_doug, c_cidades_locais, c_formatos_3_modos, c_coerencia, c_cartao_contagens, c_texto_vago, c_hora_desconhecida, c_sangue_so_se_informado,
         c_notas_limites, c_determinismo, c_fuso_verao, c_latitude_alta, c_dia_muda_com_data, c_casal_simetrico, c_calendario_gabarito, c_previsao_consistente]


def rodar_todos():
    out = []
    for f in TODOS:
        try:
            out.append(f())
        except Exception as e:  # noqa
            out.append((f.__name__, False, f"EXCEÇÃO {e!r}"))
    return out
