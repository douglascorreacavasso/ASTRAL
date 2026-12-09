# -*- coding: utf-8 -*-
"""ASTRAL · as 34 regras de dia e hora (astrologia eletiva), cada uma com fonte. V5 (Claude, 21/11/2026), pedido no documento de domingo
(tela 13 "as 34 regras com fonte" e tela 08 "regras usadas com fonte").
Ordem de exame (desenho, item 12883): 1) condição da Lua, 2) Ascendente e seu regente, 3) regente do assunto, 4) horas e dia, 5) céu e mapa da pessoa.
As regras são as clássicas da eleição de horário. Fontes:
  Dorotheus de Sidon, Carmen Astrologicum, livro V (séc. I) · Guido Bonatti, Liber Astronomiae, tratado 7 (séc. XIII)
  William Lilly, Christian Astrology (1647) · Vivian Robson, Electional Astrology (1937) · Cafe Astrology (Lua fora de curso)
  horas caldeias (ordem de Saturno a Lua, tradição helenística) · regra própria do ASTRAL (numerologia, peso baixo).
Importante: as regras MOSTRAM o que vale no horário; a nota de Dia e hora continua vindo das camadas de eletiva.py (pesos com retorno)."""
from . import efemerides as E
from . import eletiva as EL

REGENTE = {0: "mar", 1: "ven", 2: "mer", 3: "lua", 4: "sol", 5: "mer", 6: "ven", 7: "mar", 8: "jup", 9: "sat", 10: "sat", 11: "jup"}
NOME = {"sol": "Sol", "lua": "Lua", "mer": "Mercúrio", "ven": "Vênus", "mar": "Marte", "jup": "Júpiter", "sat": "Saturno"}
CASA_ASSUNTO = {"Profissão": 10, "Dinheiro": 2, "Amor": 7, "Saúde": 1, "Viagem": 9, "Assinar contrato": 7, "Mudança de casa": 4}
PLANETA_HORA = {"Profissão": ("Sol", "Júpiter"), "Dinheiro": ("Júpiter", "Vênus"), "Amor": ("Vênus", "Lua"), "Saúde": ("Sol", "Júpiter"),
                "Viagem": ("Mercúrio", "Júpiter"), "Assinar contrato": ("Mercúrio", "Júpiter"), "Mudança de casa": ("Lua", "Júpiter")}
DOROTEU, BONATTI, LILLY, ROBSON = "Doroteu, Carmen Astrologicum V", "Bonatti, Liber Astronomiae, trat. 7", "Lilly, Christian Astrology (1647)", "Robson, Electional Astrology (1937)"
CAFE, CALDEIA, ASTRAL = "Cafe Astrology (Lua fora de curso)", "horas caldeias (tradição helenística)", "regra própria do ASTRAL (peso baixo)"
FIXOS, CARDINAIS, MUTAVEIS = (1, 4, 7, 10), (0, 3, 6, 9), (2, 5, 8, 11)
TODOS_OBJ = None


def _sep(a, b):
    return ((a - b + 180) % 360) - 180


def _aplica(c, alvo_id, angulos, orbe=8.0):
    """Lua aplicando (chegando) a um aspecto com o planeta, dentro do orbe, antes de mudar de signo."""
    l0, l1 = c["P"]["lua"][0], c["P2"]["lua"][0]
    p0, p1 = c["P"][alvo_id][0], c["P2"][alvo_id][0]
    for ang in angulos:
        for s in ((1, -1) if ang not in (0, 180) else (1,)):
            d0, d1 = abs(_sep(l0, p0 + s * ang)), abs(_sep(l1, p1 + s * ang))
            if d0 <= orbe and d1 < d0 and (l0 % 30) + d0 < 30:
                return True
    return False


def _casa(c, lon):
    return E.casa_de(lon, c["cas"]["cuspides"])


def _combusto(c, cid):
    return cid != "sol" and abs(_sep(c["P"][cid][0], c["P"]["sol"][0])) <= 8.5


def _regente_assunto(c):
    casa = CASA_ASSUNTO[c["obj"]]
    return REGENTE[E.signo_idx(c["cas"]["cuspides"][casa - 1])]


# (id, grupo, objetivos ou None, efeito: +1 favorece / −1 evitar, texto, fonte, teste)
REGRAS = [
    ("R01", "Lua", None, -1, "Lua fora de curso: evitar começar", f"{LILLY}; {CAFE}", lambda c: c["voc"]),
    ("R02", "Lua", None, -1, "Lua na Via Combusta (15° Libra a 15° Escorpião)", f"{BONATTI}; {ROBSON}", lambda c: 195 <= c["P"]["lua"][0] < 225),
    ("R03", "Lua", None, -1, "Lua escondida no Sol (até 8°30' dele: Lua nova/combusta)", ROBSON, lambda c: abs(_sep(c["P"]["lua"][0], c["P"]["sol"][0])) <= 8.5),
    ("R04", "Lua", None, +1, "Lua crescente (aumentando de luz): bom para começos", f"{DOROTEU}; {ROBSON}", lambda c: 8.5 < (c["P"]["lua"][0] - c["P"]["sol"][0]) % 360 < 172),
    ("R05", "Lua", None, -1, "Lua cheia (oposta ao Sol): fim de ciclo, ruim para começar", ROBSON, lambda c: abs(abs(_sep(c["P"]["lua"][0], c["P"]["sol"][0])) - 180) <= 8),
    ("R06", "Lua", None, -1, "Lua em queda (Escorpião) ou exílio (Capricórnio)", LILLY, lambda c: E.signo_idx(c["P"]["lua"][0]) in (7, 9)),
    ("R07", "Lua", None, +1, "Lua forte: em Touro (exaltação) ou Câncer (domicílio)", LILLY, lambda c: E.signo_idx(c["P"]["lua"][0]) in (1, 3)),
    ("R08", "Lua", None, +1, "Lua aplicando a Júpiter ou Vênus", f"{DOROTEU}; {ROBSON}", lambda c: _aplica(c, "jup", (0, 60, 120)) or _aplica(c, "ven", (0, 60, 120))),
    ("R09", "Lua", None, -1, "Lua aplicando por conjunção, quadratura ou oposição a Marte ou Saturno", f"{DOROTEU}; {ROBSON}",
     lambda c: _aplica(c, "mar", (0, 90, 180)) or _aplica(c, "sat", (0, 90, 180))),
    ("R10", "Lua", None, -1, "Lua no último grau do signo (29°): assunto muda antes de firmar", ROBSON, lambda c: c["P"]["lua"][0] % 30 >= 29),
    ("R11", "Lua", None, -1, "Lua nas casas 6, 8 ou 12 do céu do momento", f"{BONATTI}; {ROBSON}", lambda c: _casa(c, c["P"]["lua"][0]) in (6, 8, 12)),
    ("R12", "Lua", None, -1, "Lua aplicando a um planeta retrógrado: atrasos e voltas", f"{LILLY}; {ROBSON}",
     lambda c: any(c["P"][p][1] < 0 and _aplica(c, p, (0, 60, 90, 120, 180)) for p in ("mer", "ven", "mar", "jup", "sat"))),
    ("R13", "Lua", None, +1, "Lua rápida (mais de 13° por dia): o assunto anda depressa", LILLY, lambda c: c["P"]["lua"][1] > 13.2),
    ("R14", "Lua", ("Mudança de casa", "Assinar contrato", "Dinheiro"), +1, "Lua em signo fixo para o que deve durar", ROBSON,
     lambda c: E.signo_idx(c["P"]["lua"][0]) in FIXOS),
    ("R15", "Ascendente e regente", None, -1, "Ascendente nos 3 primeiros ou 3 últimos graus do signo (cedo ou tarde demais)", f"{LILLY}; {ROBSON}",
     lambda c: c["cas"]["asc"] % 30 < 3 or c["cas"]["asc"] % 30 > 27),
    ("R16", "Ascendente e regente", None, -1, "Regente do Ascendente retrógrado", ROBSON, lambda c: c["P"][REGENTE[E.signo_idx(c["cas"]["asc"])]][1] < 0),
    ("R17", "Ascendente e regente", None, -1, "Regente do Ascendente queimado pelo Sol (até 8°30')", LILLY, lambda c: _combusto(c, REGENTE[E.signo_idx(c["cas"]["asc"])])),
    ("R18", "Ascendente e regente", None, +1, "Júpiter ou Vênus na casa 1 ou 10 do momento", ROBSON, lambda c: any(_casa(c, c["P"][p][0]) in (1, 10) for p in ("jup", "ven"))),
    ("R19", "Ascendente e regente", None, -1, "Marte ou Saturno na casa 1 ou 10 do momento", ROBSON, lambda c: any(_casa(c, c["P"][p][0]) in (1, 10) for p in ("mar", "sat"))),
    ("R20", "Ascendente e regente", None, +1, "Ascendente no ritmo do objetivo (fixo: durar; cardinal: começar já; mutável: viajar e trocar)", ROBSON,
     lambda c: E.signo_idx(c["cas"]["asc"]) in {"Mudança de casa": FIXOS, "Assinar contrato": FIXOS, "Dinheiro": FIXOS, "Viagem": MUTAVEIS}.get(c["obj"], CARDINAIS)),
    ("R21", "Regente do assunto", None, +1, "Regente da casa do assunto direto (não retrógrado)", ROBSON, lambda c: c["P"][_regente_assunto(c)][1] >= 0),
    ("R22", "Regente do assunto", None, -1, "Regente da casa do assunto nas casas 6, 8 ou 12", ROBSON, lambda c: _casa(c, c["P"][_regente_assunto(c)][0]) in (6, 8, 12)),
    ("R23", "Regente do assunto", None, +1, "Regente do assunto e regente do Ascendente em aspecto (o assunto 'se completa')", LILLY,
     lambda c: any(abs(abs(_sep(c["P"][_regente_assunto(c)][0], c["P"][REGENTE[E.signo_idx(c["cas"]["asc"])]][0])) - a) <= 6 for a in (0, 60, 120))),
    ("R24", "Regente do assunto", ("Assinar contrato", "Viagem", "Profissão"), -1, "Mercúrio retrógrado: contratos, viagens e papéis pedem conferência", f"{ROBSON}; {CAFE}",
     lambda c: c["P"]["mer"][1] < 0),
    ("R25", "Regente do assunto", ("Amor", "Dinheiro"), -1, "Vênus retrógrada: não é hora de começar namoro nem compra de valor", ROBSON, lambda c: c["P"]["ven"][1] < 0),
    ("R26", "Regente do assunto", ("Saúde", "Mudança de casa", "Profissão"), -1, "Marte retrógrado: evitar começar obra, cirurgia eletiva ou disputa", ROBSON,
     lambda c: c["P"]["mar"][1] < 0),
    ("R27", "Regente do assunto", ("Dinheiro", "Profissão"), +1, "Júpiter forte (Sagitário, Peixes ou Câncer)", LILLY, lambda c: E.signo_idx(c["P"]["jup"][0]) in (8, 11, 3)),
    ("R28", "Horas e dia", None, +1, "Hora planetária do planeta do objetivo", f"{CALDEIA}; {LILLY}", lambda c: c["hora"]["planeta"] in PLANETA_HORA[c["obj"]]),
    ("R29", "Horas e dia", None, -1, "Hora de Saturno para começar", CALDEIA, lambda c: c["hora"]["planeta"] == "Saturno"),
    ("R30", "Horas e dia", None, +1, "Dia da semana regido pelo planeta do objetivo", CALDEIA, lambda c: EL.REGENTE_DIA[c["dia_semana"]] in PLANETA_HORA[c["obj"]]),
    ("R31", "Horas e dia", ("Assinar contrato", "Amor"), -1, "Hora de Marte para contrato ou encontro", CALDEIA, lambda c: c["hora"]["planeta"] == "Marte"),
    ("R32", "Céu e mapa da pessoa", ("Profissão", "Assinar contrato"), -1, "Sol em quadratura ou oposição a Saturno no céu: autoridade dura", ROBSON,
     lambda c: any(abs(abs(_sep(c["P"]["sol"][0], c["P"]["sat"][0])) - a) <= 6 for a in (90, 180))),
    ("R33", "Céu e mapa da pessoa", None, +1, "Lua do momento em trígono ou sextil ao Sol do seu mapa", f"{ROBSON} (eleição pela natividade)",
     lambda c: any(abs(abs(_sep(c["P"]["lua"][0], c["natal"]["sol"])) - a) <= 6 for a in (60, 120))),
    ("R34", "Céu e mapa da pessoa", ("Profissão", "Dinheiro"), +1, "Dia pessoal 1, 4 ou 8 na numerologia", ASTRAL, lambda c: c.get("dia_pessoal") in (1, 4, 8)),
]
assert len(REGRAS) == 34 and len({r[0] for r in REGRAS}) == 34


def tabela():
    """As 34 regras para a tela de Configurações (sem calcular nada)."""
    return [{"id": i, "grupo": g, "objetivos": "todos" if o is None else ", ".join(o), "efeito": "favorece" if e > 0 else "evitar", "texto": t, "fonte": f}
            for i, g, o, e, t, f, _ in REGRAS]


def checar(natal, objetivo, dia, minutos, fuso, lat, lon, dia_pessoal=None):
    """Quais das 34 regras valem no minuto local dado. Devolve só as que se aplicam ao objetivo, com 'vale' True/False."""
    import datetime
    jd = EL._jd_local(dia, minutos, fuso)
    sistema = "placidus" if abs(lat) <= 66 else "igual"
    c = {"P": E.posicoes(jd), "P2": E.posicoes(jd + 0.05), "cas": E.casas(jd, lat, lon, sistema), "obj": objetivo,
         "voc": E.lua_fora_de_curso(jd)["vazia"], "hora": EL.hora_planetaria_em(dia, minutos, lat, lon, fuso),
         "dia_semana": datetime.date.fromisoformat(dia).weekday(), "natal": {p["id"]: p["lon"] for p in natal["pontos"]}, "dia_pessoal": dia_pessoal}
    out = []
    for i, g, o, e, t, f, teste in REGRAS:
        if o is not None and objetivo not in o:
            continue
        try:
            vale = bool(teste(c))
        except Exception as ex:       # regra que não deu para conferir aparece como tal, não some
            vale = None
            t = f"{t} (não conferida: {type(ex).__name__})"
        out.append({"id": i, "grupo": g, "efeito": e, "texto": t, "fonte": f, "vale": vale})
    return out
