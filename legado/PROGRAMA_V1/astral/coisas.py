# -*- coding: utf-8 -*-
"""ASTRAL · MAPA DE COISAS E EVENTOS (Claude, 20/11/2026). Além de pessoas, o programa faz o mapa de uma coisa ou evento pela data (e hora,
se souber) em que "nasceu": empresa, loteria, casamento, viagem. Primeiro exemplo pronto: a Mega-Sena.
Fontes conferidas: o 1º concurso da Mega-Sena foi em 11/03/1996 (Olhar Digital; Times Brasil diz "em Brasília"); a Caixa organiza a Mega desde
março de 1996 (Wikipédia). A hora do 1º sorteio não foi achada em fonte confiável: o mapa sai SEM hora (sem casas e sem ascendente).
Sorteios: concurso e data vêm do arquivo local eventos_mega.json (montado da planilha do doug); a análise usa 20:00 (horário atual dos
sorteios, quartas e sábados, horário de Brasília) e o local do 1º sorteio (Brasília).
HONESTIDADE: é leitura simbólica. Astrologia e numerologia NÃO preveem números de loteria; a estatística da Mega fica com o MCR/SUTIL."""
import json
import os
from . import alvo as AL
from . import cidades as CID
from . import dados as D
from . import efemerides as E
from . import tradicoes as TR

AQUI = os.path.dirname(os.path.abspath(__file__))
AVISO_MEGA = ("Leitura simbólica, não previsão: nenhum mapa astral ou número de numerologia indica dezenas da Mega-Sena. Cada sorteio é independente "
              "e todas as combinações têm a mesma chance. A estatística da Mega fica com o MCR/SUTIL.")
_b = CID.localizar("Brasília - DF")
MEGA = {"nome": "Mega-Sena", "nome_registro": "Mega Sena", "data": "1996-03-11", "hora": None, "cidade": _b["rotulo"], "lat": _b["lat"],
        "lon": _b["lon"], "zona": _b["zona"], "tipo": "evento",
        "fontes": ["Olhar Digital (25/05/2026): concurso nº 1 em 11 de março de 1996",
                   "Times Brasil: o primeiro concurso aconteceu em 11 de março de 1996, em Brasília",
                   "Wikipédia (Mega-Sena): organizada pela Caixa desde março de 1996; sorteios às quartas e sábados, 20:00 de Brasília"]}
HORA_SORTEIO = "20:00"


def mapa_mega():
    return D.calcular_mapa(dict(MEGA))


def sorteios():
    with open(os.path.join(AQUI, "eventos_mega.json"), encoding="utf-8") as f:
        return json.load(f)["sorteios"]


def numerologia_mega(hoje=None):
    return TR.numerologia_completa(MEGA["nome_registro"], MEGA["data"], None, hoje)


def leve(mapa, concurso, data):
    """Linha da tabela de sorteios: Lua, número do dia e os 2 aspectos mais fortes do céu do sorteio sobre o mapa da Mega."""
    a, m, d = [int(x) for x in data.split("-")]
    fu = AL._fuso_pessoa(mapa["pessoa"], a, m, d, 20.0)
    jd = D._jd(a, m, d, 20.0, fu)
    its, pos = AL._transitos(mapa, jd, fu, com_janela=False)
    n = TR.numerologia(MEGA["nome_registro"], MEGA["data"], __import__("datetime").date(a, m, d))
    du = TR.reduz(sum(int(c) for c in data.replace("-", "")))
    return {"concurso": concurso, "data": data, "lua": E.SIGNOS[E.signo_idx(pos["lua"])][0], "dia_universal": du,
            "dia_pessoal_mega": n["dia_pessoal"]["valor"], "aspectos": [f"{x['astro']} {x['glifo']} {x['alvo']} ({x['forca']})" for x in its[:2]],
            "nota": int(round(AL._nota(its)))}


def tabela(ultimos=20):
    m = mapa_mega()
    s = sorteios()
    return [leve(m, c, d) for c, d in s[-ultimos:]]


# ------------------------------------------------------------------ V5 (21/11): tabela completa, ESTÁVEL, para o MCR/SUTIL
# Comando: python astral.py mega-tabela [--inicio N] [--fim N] [--saida arquivo.csv|arquivo.json]
# NÃO mudar nomes nem ordem destas colunas sem subir VERSAO_TABELA (outros programas leem este arquivo).
VERSAO_TABELA = "astral_mega_tabela_v1"
CORPOS_TABELA = ("sol", "lua", "mer", "ven", "mar", "jup", "sat", "ura", "net", "plu", "nod")
COLUNAS_TABELA = (["concurso", "data", "hora_usada", "fuso_usado", "jd_ut", "dia_semana"]
                  + [f"{c}_lon" for c in CORPOS_TABELA] + [f"{c}_signo" for c in CORPOS_TABELA]
                  + ["lua_fase", "lua_fase_angulo", "retrogrados", "dia_universal", "dia_pessoal_mega", "ano_pessoal_mega",
                     "aspecto_1", "aspecto_2", "aspecto_3", "n_aspectos", "nota_simbolica"])
SEMANA = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]


def linha_tabela(mapa, concurso, data, hora=HORA_SORTEIO):
    import datetime as _d
    a, m, d = [int(x) for x in data.split("-")]
    h = D._hora_dec(hora)
    fu = AL._fuso_pessoa(mapa["pessoa"], a, m, d, h)
    jd = D._jd(a, m, d, h, fu)
    its, _ = AL._transitos(mapa, jd, fu, com_janela=False)
    pos = E.posicoes(jd)
    n = TR.numerologia(MEGA["nome_registro"], MEGA["data"], _d.date(a, m, d))
    ang = (pos["lua"][0] - pos["sol"][0]) % 360
    from . import textos as T
    fase = min(T.FASES_LUA, key=lambda f: abs(((ang - f[0] + 180) % 360) - 180))
    r = {"concurso": int(concurso), "data": data, "hora_usada": hora, "fuso_usado": fu, "jd_ut": round(jd, 5), "dia_semana": SEMANA[_d.date(a, m, d).weekday()]}
    for c in CORPOS_TABELA:
        r[f"{c}_lon"] = round(pos[c][0], 4)
    for c in CORPOS_TABELA:
        r[f"{c}_signo"] = E.SIGNOS[E.signo_idx(pos[c][0])][0]
    r.update({"lua_fase": fase[1], "lua_fase_angulo": round(ang, 1),
              "retrogrados": "|".join(D.NOMES[c] for c in CORPOS_TABELA if c not in ("sol", "lua", "nod") and pos[c][1] < 0),
              "dia_universal": TR.reduz(sum(int(c) for c in data.replace("-", ""))), "dia_pessoal_mega": n["dia_pessoal"]["valor"],
              "ano_pessoal_mega": n["ano_pessoal"]["valor"] if isinstance(n.get("ano_pessoal"), dict) else n.get("ano_pessoal"),
              "n_aspectos": len(its), "nota_simbolica": int(round(AL._nota(its)))})
    for i in range(3):
        r[f"aspecto_{i + 1}"] = f"{its[i]['astro']} {its[i]['glifo']} {its[i]['alvo']} ({its[i]['forca']})" if i < len(its) else ""
    return {k: r[k] for k in COLUNAS_TABELA}      # mesma ordem no CSV e no JSON


def tabela_completa(inicio=None, fim=None):
    m = mapa_mega()
    return [linha_tabela(m, c, d) for c, d in sorteios() if (inicio is None or c >= inicio) and (fim is None or c <= fim)]


def gravar_tabela(linhas, caminho):
    import csv
    meta = {"versao": VERSAO_TABELA, "colunas": list(COLUNAS_TABELA), "linhas": len(linhas), "aviso": AVISO_MEGA,
            "hora": f"todas as linhas usam {HORA_SORTEIO} de Brasília (horário atual dos sorteios); a hora real de sorteios antigos pode ter sido outra",
            "mapa_base": "Mega-Sena, 11/03/1996, Brasília, sem hora (aspectos contra o mapa SEM ascendente e casas)",
            "calculo": E.versao_calculo()}
    os.makedirs(os.path.dirname(os.path.abspath(caminho)), exist_ok=True)
    if caminho.lower().endswith(".json"):
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump({"meta": meta, "sorteios": linhas}, f, ensure_ascii=False, indent=0)
    else:
        with open(caminho, "w", encoding="utf-8-sig", newline="") as f:      # utf-8 com BOM: abre certo no Excel
            w = csv.DictWriter(f, fieldnames=COLUNAS_TABELA, delimiter=";")
            w.writeheader()
            w.writerows(linhas)
        with open(os.path.splitext(caminho)[0] + "_meta.json", "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=1)
    return caminho


def detalhe(concurso):
    """Dia alvo completo do sorteio sobre o mapa da Mega (todas as técnicas, cestinhos, céu, numerologia)."""
    data = dict(sorteios()).get(int(concurso))
    if not data:
        raise ValueError(f"concurso {concurso} não está no arquivo local")
    m = mapa_mega()
    return data, D.calcular_dia(m, data, HORA_SORTEIO)
