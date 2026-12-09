# -*- coding: utf-8 -*-
"""ASTRAL · outras tradições (tela 09 e 10 do desenho): numerologia pitagórica, BaZi (quatro pilares), Kua/Feng Shui, Tarô por signo e decanato.
Contas próprias, escritas por Claude em 18/11/2026 a partir do desenho TELAS_V2 (PESQUISA.md). Cada resultado traz a conta à vista."""
import datetime
import math
import unicodedata
from . import efemerides as E

LETRAS = {c: n for n, grupo in enumerate(["AJS", "BKT", "CLU", "DMV", "ENW", "FOX", "GPY", "HQZ", "IR"], 1) for c in grupo}
PARTICULAS = {"DA", "DE", "DO", "DOS", "DAS", "E"}


def limpa(nome, particulas=True):
    s = unicodedata.normalize("NFKD", nome).encode("ascii", "ignore").decode().upper().replace("'", "").replace("-", " ")
    ps = [p for p in s.split() if p.isalpha()]
    if not particulas:
        ps = [p for p in ps if p not in PARTICULAS]
    return ps


def reduz(n, mestres=True):
    while n > 9 and not (mestres and n in (11, 22, 33)):
        n = sum(int(c) for c in str(n))
    return n


def numerologia(nome, data, hoje=None, particulas=True):
    hoje = hoje or datetime.date.today()
    a, m, d = [int(x) for x in data.split("-")]
    ps = limpa(nome, particulas)
    partes = []
    for p in ps:
        v = [(c, LETRAS[c]) for c in p]
        partes.append({"palavra": p, "letras": v, "soma": sum(x for _, x in v)})
    total = sum(p["soma"] for p in partes)
    vog = sum(LETRAS[c] for p in ps for c in p if c in "AEIOU")
    con = total - vog
    cv_parts = (reduz(d), reduz(m), reduz(a))
    cv = reduz(sum(cv_parts))
    ap = reduz(reduz(d, False) + reduz(m, False) + reduz(hoje.year, False), False)
    mp = reduz(ap + hoje.month, False)
    dp = reduz(mp + sum(int(c) for c in str(hoje.day)), False)
    tema = {1: "começar", 2: "cooperar", 3: "expressar", 4: "organizar", 5: "mudar", 6: "cuidar", 7: "estudar", 8: "realizar", 9: "encerrar",
            11: "intuir", 22: "construir em grande", 33: "servir"}
    alt = reduz(sum(reduz(p["soma"]) for p in partes))
    return {
        "regra": ("1. Tira o acento (Ã→A, É→E). 2. Ç conta como C. 3. Apóstrofo e hífen somem. 4. Partículas (da, de, do, dos, das, e) "
                  + ("contam" if particulas else "NÃO contam") + ". 5. Y é consoante. 6. Use o nome de registro."),
        "palavras": partes, "total": total,
        "caminho_de_vida": {"valor": cv, "conta": f"{d}→{cv_parts[0]} · {m}→{cv_parts[1]} · {a}→{cv_parts[2]} · soma {sum(cv_parts)} → {cv}", "tema": tema.get(cv, "")},
        "expressao": {"valor": reduz(total), "conta": f"{total} → {reduz(total)}", "alternativo": f"reduzindo cada nome: {alt} (método não usado)"},
        "alma": {"valor": reduz(vog), "conta": f"vogais {vog} → {reduz(vog)}"},
        "personalidade": {"valor": reduz(con), "conta": f"consoantes {con} → {reduz(con)}"},
        "ano_pessoal": {"valor": ap, "conta": f"{reduz(d, False)}+{reduz(m, False)}+{reduz(hoje.year, False)} → {ap}", "tema": tema.get(ap, "")},
        "mes_pessoal": {"valor": mp, "conta": f"{ap}+{hoje.month} → {mp}"},
        "dia_pessoal": {"valor": dp, "conta": f"{mp}+{sum(int(c) for c in str(hoje.day))} → {dp}", "tema": tema.get(dp, "")},
    }


# ----------------------------------------------------------------------------------------- BaZi
TRONCOS = [("甲", "Madeira", "Yang"), ("乙", "Madeira", "Yin"), ("丙", "Fogo", "Yang"), ("丁", "Fogo", "Yin"), ("戊", "Terra", "Yang"),
           ("己", "Terra", "Yin"), ("庚", "Metal", "Yang"), ("辛", "Metal", "Yin"), ("壬", "Água", "Yang"), ("癸", "Água", "Yin")]
RAMOS = [("子", "Rato"), ("丑", "Boi"), ("寅", "Tigre"), ("卯", "Coelho"), ("辰", "Dragão"), ("巳", "Serpente"), ("午", "Cavalo"), ("未", "Cabra"),
         ("申", "Macaco"), ("酉", "Galo"), ("戌", "Cão"), ("亥", "Porco")]


def _jdn(a, m, d):
    return int(E.jd_de(a, m, d, 12.0) + 0.5)


def _sol_lon(jd_ut):
    return E.posicoes(jd_ut)["sol"][0]


def li_chun(ano):
    """data (ano,mes,dia) em que o Sol chega a 315° (Li Chun), por bisseção; fica entre 3 e 5 de fevereiro."""
    lo, hi = E.jd_de(ano, 2, 2, 0.0), E.jd_de(ano, 2, 6, 0.0)
    for _ in range(40):
        mid = (lo + hi) / 2
        l = _sol_lon(mid)
        if l < 100 or l >= 315:
            hi = mid
        else:
            lo = mid
    dia = hi
    # converte para data gregoriana simples
    z = int(dia + 0.5)
    a = int((z - 1867216.25) / 36524.25)
    A = z + 1 + a - a // 4
    B = A + 1524
    C = int((B - 122.1) / 365.25)
    D = int(365.25 * C)
    Ee = int((B - D) / 30.6001)
    dd = B - D - int(30.6001 * Ee)
    mm = Ee - 1 if Ee < 14 else Ee - 13
    return (C - 4716 if mm > 2 else C - 4715, mm, dd, dia)


def _equacao_tempo_min(jd):
    T = (jd - 2451545.0) / 36525.0
    L0 = (280.46646 + 36000.76983 * T) % 360
    M = (357.52911 + 35999.05029 * T) % 360
    import math
    y = math.tan(math.radians(23.4393 / 2)) ** 2
    e = 0.016708634
    eq = (y * math.sin(2 * math.radians(L0)) - 2 * e * math.sin(math.radians(M)) + 4 * e * y * math.sin(math.radians(M)) * math.cos(2 * math.radians(L0))
          - 0.5 * y * y * math.sin(4 * math.radians(L0)) - 1.25 * e * e * math.sin(2 * math.radians(M)))
    return 4 * math.degrees(eq)


def bazi(data, hora=None, lon=None, fuso=-3.0):
    a, m, d = [int(x) for x in data.split("-")]
    jd_meio = E.jd_de(a, m, d, 12.0 - fuso)
    # V2 (19/11): ano e mês pelo INSTANTE do nascimento (antes: meio-dia). Quem nasce no dia de um 'jie' (ex.: 4/fev)
    # antes da hora exata do Sol chegar ao grau ainda é do mês/ano anterior.
    jd_nasc = jd_meio
    if hora:
        hh_, mm_ = [int(x) for x in hora.split(":")[:2]]
        jd_nasc = E.jd_de(a, m, d, hh_ + mm_ / 60.0 - fuso)
    sl = _sol_lon(jd_nasc)
    lc = li_chun(a)
    antes = jd_nasc < lc[3]
    ano_bazi = a - 1 if antes else a
    iy = (ano_bazi - 4) % 60
    mes_n = int(((sl - 315) % 360) // 30)
    ramo_m = (2 + mes_n) % 12
    tronco_m = ((iy % 10 % 5) * 2 + 2 + mes_n) % 10
    # V5 (21/11): o pilar do dia segue o MESMO dia solar usado no pilar da hora. Antes o dia vinha do calendário civil e a hora do Sol:
    # 23:50 e 00:10 (ambos na mesma noite solar) ganhavam pilares do dia diferentes.
    desloc = 0
    if hora:
        hh, mm = [int(x) for x in hora.split(":")[:2]]
        corr = (4 * (float(lon) - fuso * 15) if lon is not None else 0.0) + _equacao_tempo_min(jd_meio)
        desloc = int(math.floor((hh * 60 + mm + corr) / 1440.0))
    idia = (_jdn(a, m, d) + desloc + 49) % 60
    p = {"ano": (iy % 10, iy % 12), "mes": (tronco_m, ramo_m), "dia": (idia % 10, idia % 12)}
    out = {"li_chun": f"{lc[2]:02d}/{lc[1]:02d}/{lc[0]}", "ano_bazi": ano_bazi}
    solar = None
    if hora:
        t = (hh * 60 + mm + corr) % 1440
        solar = t
        ramo_h = int(((t / 60) + 1) % 24 // 2)
        tronco_h = (((p["dia"][0] % 5) * 2) + ramo_h) % 10
        p["hora"] = (tronco_h, ramo_h)
        out["hora_solar"] = f"{int(t // 60):02d}:{int(t % 60):02d}"
        out["hora_conta"] = f"{hora} {'+' if corr >= 0 else '−'} {abs(corr):.0f} min (longitude e equação do tempo) = {out['hora_solar']}"
        if t >= 23 * 60:
            out["aviso"] = "hora solar entre 23h e 0h (hora do Rato): algumas escolas já contam o dia seguinte no pilar do dia"
        if desloc:
            out["aviso"] = (f"a hora solar verdadeira cai no dia {'anterior' if desloc < 0 else 'seguinte'} do calendário: o pilar do dia usa esse dia solar"
                            + ("; algumas escolas já contam a hora do Rato (23h–0h) como dia seguinte" if t >= 23 * 60 else ""))
    nomes = {}
    cont = {"Madeira": 0, "Fogo": 0, "Terra": 0, "Metal": 0, "Água": 0}
    for k, (t, r) in p.items():
        T = TRONCOS[t]
        nomes[k] = {"tronco": T[0], "ramo": RAMOS[r][0], "elemento": T[1], "polaridade": T[2], "animal": RAMOS[r][1]}
        cont[T[1]] += 1
    out.update({"pilares": nomes, "elementos": cont, "mestre_do_dia": f"{TRONCOS[p['dia'][0]][0]} ({TRONCOS[p['dia'][0]][1]} {TRONCOS[p['dia'][0]][2]})"})
    return out


def ano_chines(ano):
    i = (ano - 4) % 60
    return {"ano": ano, "pilar": TRONCOS[i % 10][0] + RAMOS[i % 12][0], "elemento": TRONCOS[i % 10][1], "animal": RAMOS[i % 12][1]}


# ----------------------------------------------------------------------------------------- Kua
KUA_DIR = {  # (Sheng Qi, Tian Yi, Yan Nian, Fu Wei), desfavoráveis (Huo Hai, Wu Gui, Liu Sha, Jue Ming)
    1: ("SE E S N", "O NE NO SO"), 2: ("NE O NO SO", "E SE S N"), 3: ("S N SE E", "SO NO NE O"), 4: ("N S E SE", "NO SO O NE"),
    6: ("O NE SO NO", "SE E N S"), 7: ("NO SO NE O", "S N SE E"), 8: ("SO NO O NE", "N S E SE"), 9: ("E SE N S", "NE O SO NO")}
KUA_NOMES = ["Sheng Qi (prosperidade)", "Tian Yi (saúde)", "Yan Nian (relações)", "Fu Wei (estabilidade)"]
KUA_RUINS = ["Huo Hai (perdas)", "Wu Gui (obstáculos)", "Liu Sha (conflitos)", "Jue Ming (esgotamento)"]


def kua(data, sexo):
    a, m, d = [int(x) for x in data.split("-")]
    lc = li_chun(a)
    if (m, d) < (lc[1], lc[2]):
        a -= 1
    s = reduz(sum(int(c) for c in str(a)[-2:]), False)
    masc = sexo.upper().startswith("M")
    if a < 2000:
        k = reduz((10 - s) if masc else (5 + s), False)
    else:
        k = reduz((9 - s) if masc else (6 + s), False)
    if k == 5:
        k = 2 if masc else 8
    bom, mau = KUA_DIR[k]
    return {"kua": k, "grupo": "Leste" if k in (1, 3, 4, 9) else "Oeste", "conta": f"ano {a} → dígitos {s}; {'masculino' if masc else 'feminino'} → {k}",
            "favoraveis": dict(zip(KUA_NOMES, bom.split())), "desfavoraveis": dict(zip(KUA_RUINS, mau.split()))}


# ----------------------------------------------------------------------------------------- Tarô (Golden Dawn)
MAIORES = {0: ("O Imperador", "IV"), 1: ("O Hierofante", "V"), 2: ("Os Enamorados", "VI"), 3: ("O Carro", "VII"), 4: ("A Força", "VIII"),
           5: ("O Eremita", "IX"), 6: ("A Justiça", "XI"), 7: ("A Morte", "XIII"), 8: ("A Temperança", "XIV"), 9: ("O Diabo", "XV"),
           10: ("A Estrela", "XVII"), 11: ("A Lua", "XVIII")}
PLANETA_MAIOR = {"sol": ("O Sol", "XIX"), "lua": ("A Sacerdotisa", "II"), "mer": ("O Mago", "I"), "ven": ("A Imperatriz", "III"),
                 "mar": ("A Torre", "XVI"), "jup": ("A Roda da Fortuna", "X"), "sat": ("O Mundo", "XXI")}
# decanatos: (carta menor, regente caldeu) em ordem de signo, 3 por signo
DEC = [("2 de Paus", "Marte"), ("3 de Paus", "Sol"), ("4 de Paus", "Vênus"), ("5 de Ouros", "Mercúrio"), ("6 de Ouros", "Lua"), ("7 de Ouros", "Saturno"),
       ("8 de Espadas", "Júpiter"), ("9 de Espadas", "Marte"), ("10 de Espadas", "Sol"), ("2 de Copas", "Vênus"), ("3 de Copas", "Mercúrio"), ("4 de Copas", "Lua"),
       ("5 de Paus", "Saturno"), ("6 de Paus", "Júpiter"), ("7 de Paus", "Marte"), ("8 de Ouros", "Sol"), ("9 de Ouros", "Vênus"), ("10 de Ouros", "Mercúrio"),
       ("2 de Espadas", "Lua"), ("3 de Espadas", "Saturno"), ("4 de Espadas", "Júpiter"), ("5 de Copas", "Marte"), ("6 de Copas", "Sol"), ("7 de Copas", "Vênus"),
       ("8 de Paus", "Mercúrio"), ("9 de Paus", "Lua"), ("10 de Paus", "Saturno"), ("2 de Ouros", "Júpiter"), ("3 de Ouros", "Marte"), ("4 de Ouros", "Sol"),
       ("5 de Espadas", "Vênus"), ("6 de Espadas", "Mercúrio"), ("7 de Espadas", "Lua"), ("8 de Copas", "Saturno"), ("9 de Copas", "Júpiter"), ("10 de Copas", "Marte")]


def carta_de(lon):
    s = E.signo_idx(lon)
    dec = int((lon % 30) // 10)
    menor, reg = DEC[s * 3 + dec]
    return {"maior": MAIORES[s][0] + f" ({MAIORES[s][1]})", "decanato": f"{dec + 1}º decanato de {E.SIGNOS[s][0]}", "regente": reg, "menor": menor}


def taro_do_mapa(pontos):
    return [{"ponto": p["nome"], "posicao": f"{p['grau']} {E.SIGNOS[p['signo']][1]}", **carta_de(p["lon"])} for p in pontos
            if p["id"] in ("sol", "lua", "asc", "mc", "mer", "ven", "mar", "jup", "sat")]


# ----------------------------------------------------------------------------------------- V4 (20/11): NUMEROLOGIA COMPLETA
TEMA_NUM = {1: "começar, liderar", 2: "cooperar, sentir", 3: "expressar, criar", 4: "organizar, construir", 5: "mudar, viajar", 6: "cuidar, família",
            7: "estudar, interiorizar", 8: "realizar, dinheiro e poder", 9: "concluir, servir", 11: "intuir, inspirar", 22: "construir em grande", 33: "servir com amor",
            0: "escolha livre"}
DIVIDAS = {13: "trabalho com disciplina", 14: "moderação e liberdade com limite", 16: "humildade, recomeço do ego", 19: "aprender a pedir ajuda"}
# área da vida que cada número favorece (liga a numerologia aos cartões/cestinhos)
NUM_AREAS = {1: ("Trabalho", "Decisões"), 2: ("Amor", "Família"), 3: ("Comunicação", "Amor"), 4: ("Trabalho", "Dinheiro"), 5: ("Viagens", "Comunicação"),
             6: ("Família", "Amor"), 7: ("Saúde e energia",), 8: ("Dinheiro", "Trabalho"), 9: ("Família", "Decisões"), 11: ("Comunicação", "Decisões"),
             22: ("Trabalho", "Dinheiro"), 33: ("Família", "Amor")}


def _cadeia(n, mestres=True):
    """Valores intermediários da redução (para achar dívida cármica)."""
    c = [n]
    while n > 9 and not (mestres and n in (11, 22, 33)):
        n = sum(int(x) for x in str(n))
        c.append(n)
    return c


def numerologia_completa(nome, data, hora=None, hoje=None, particulas=True):
    """Todos os números clássicos (pitagórica), cada um com a conta e o tema. Data AAAA-MM-DD; hora HH:MM opcional."""
    hoje = hoje or datetime.date.today()
    base = numerologia(nome, data, hoje, particulas)
    a, m, d = [int(x) for x in data.split("-")]
    ps = limpa(nome, particulas)
    letras = [LETRAS[c] for p in ps for c in p if c in LETRAS]
    cv = base["caminho_de_vida"]["valor"]
    ex = base["expressao"]["valor"]
    rd, rm, ra = reduz(d, False), reduz(m, False), reduz(a, False)
    d1, d2 = abs(rd - rm), abs(rd - ra)
    des = [d1, d2, abs(d1 - d2), abs(rm - ra)]
    p1, p2 = reduz(rd + rm), reduz(rd + ra)
    pin = [p1, p2, reduz(p1 + p2), reduz(rm + ra)]
    fim1 = 36 - reduz(cv, False)
    idades = [f"0–{fim1}", f"{fim1 + 1}–{fim1 + 9}", f"{fim1 + 10}–{fim1 + 18}", f"{fim1 + 19}+"]
    presentes = set(letras)
    licoes = [n for n in range(1, 10) if n not in presentes]
    cont = {n: letras.count(n) for n in range(1, 10)}
    maxc = max(cont.values()) if cont else 0
    paixao = [n for n, c in cont.items() if c == maxc and c > 0]
    iniciais = [LETRAS[p[0]] for p in ps if p and p[0] in LETRAS]
    vog = sum(LETRAS[c] for p in ps for c in p if c in "AEIOU")
    cons = sum(letras) - vog
    dividas = sorted({x for total in (sum(int(c) for c in data.replace("-", "")), d, sum(letras), vog, cons, rd + rm + ra) for x in _cadeia(total) if x in DIVIDAS})
    itens = [
        ("Caminho de vida", cv, base["caminho_de_vida"]["conta"]),
        ("Expressão (destino)", ex, base["expressao"]["conta"]),
        ("Alma (motivação)", base["alma"]["valor"], base["alma"]["conta"]),
        ("Personalidade (impressão)", base["personalidade"]["valor"], base["personalidade"]["conta"]),
        ("Aniversário", reduz(d), f"dia {d} → {reduz(d)}"),
        ("Maturidade", reduz(cv + ex), f"caminho {cv} + expressão {ex} → {reduz(cv + ex)}"),
        ("Equilíbrio", reduz(sum(iniciais)), f"iniciais {'+'.join(map(str, iniciais))} → {reduz(sum(iniciais))}"),
        ("Paixão oculta", paixao[0] if paixao else 0, f"número que mais se repete no nome ({maxc} vezes): {', '.join(map(str, paixao))}"),
        ("Subconsciente (força interior)", 9 - len(licoes), f"9 − {len(licoes)} lições cármicas"),
        ("Ano pessoal", base["ano_pessoal"]["valor"], base["ano_pessoal"]["conta"]),
        ("Mês pessoal", base["mes_pessoal"]["valor"], base["mes_pessoal"]["conta"]),
        ("Dia pessoal", base["dia_pessoal"]["valor"], base["dia_pessoal"]["conta"]),
        ("Dia universal", reduz(sum(int(c) for c in hoje.strftime("%Y%m%d"))), f"{hoje:%d/%m/%Y}: soma dos dígitos"),
    ]
    if hora:
        hh, mm = [int(x) for x in hora.split(":")]
        itens.append(("Hora de nascimento", reduz(hh + mm), f"{hh}+{mm} → {reduz(hh + mm)}"))
    return {"nome_usado": " ".join(ps), "regra": base["regra"], "palavras": base["palavras"], "total": base["total"],
            "numeros": [{"numero": n, "valor": v, "conta": c, "tema": TEMA_NUM.get(v, "")} for n, v, c in itens],
            "desafios": [{"periodo": p, "valor": v} for p, v in zip(("1º (juventude)", "2º (meio da vida)", "principal", "3º (maturidade)"), des)],
            "pinaculos": [{"idades": i, "valor": v, "tema": TEMA_NUM.get(v, "")} for i, v in zip(idades, pin)],
            "licoes_carmicas": licoes, "dividas_carmicas": [{"numero": x, "tema": DIVIDAS[x]} for x in dividas],
            "contagem_letras": cont}
