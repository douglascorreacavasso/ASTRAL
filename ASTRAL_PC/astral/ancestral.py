# -*- coding: utf-8 -*-
"""Mapa simbólico ancestral/transgeracional para eventos com hora e local.

Esta extensão não afirma causalidade. Ela expõe, de modo reproduzível, os
indicadores usados pela astrogenealogia (eixos IV-X, casas IV/VIII/XII,
nodos e planetas geracionais) para que outro programa possa testá-los.
"""
from __future__ import annotations

from . import efemerides as E

CORPOS = ("sol", "lua", "mer", "ven", "mar", "jup", "sat", "ura", "net", "plu", "nod")
GERACIONAIS = ("sat", "ura", "net", "plu")
CASAS_ANCESTRAIS = (4, 8, 12)
ASPECTOS = (0.0, 60.0, 90.0, 120.0, 180.0)


def _dist(a: float, b: float) -> float:
    return abs((a - b + 180.0) % 360.0 - 180.0)


def _proximidade_aspecto(a: float, b: float, orbe: float = 6.0) -> float:
    erro = min(abs(_dist(a, b) - ang) for ang in ASPECTOS)
    return max(0.0, 1.0 - erro / orbe)


def calcular(jd_ut: float, lat: float, lon: float, sistema: str = "placidus") -> dict:
    pos = E.posicoes(jd_ut)
    casas = E.casas(jd_ut, lat, lon, sistema)
    cuspides = casas["cuspides"]
    casa_corpo = {c: E.casa_de(pos[c][0], cuspides) for c in CORPOS}
    ocupacao = {h: sum(casa_corpo[c] == h for c in CORPOS) for h in CASAS_ANCESTRAIS}
    ic = cuspides[3]
    mc = casas["mc"]
    nodo_norte = pos["nod"][0]
    nodo_sul = (nodo_norte + 180.0) % 360.0
    eixo = sum(_proximidade_aspecto(pos[c][0], ic) + _proximidade_aspecto(pos[c][0], mc) for c in GERACIONAIS)
    nodal = sum(_proximidade_aspecto(pos[c][0], nodo_sul) for c in GERACIONAIS)
    agua = sum(ocupacao.values())
    dominante = max(CASAS_ANCESTRAIS, key=lambda h: (ocupacao[h], -h))
    return {
        "versao": "mapa_ancestral_evento_v1",
        "asc_lon": round(casas["asc"], 6), "mc_lon": round(mc, 6), "ic_lon": round(ic, 6),
        "nodo_norte_lon": round(nodo_norte, 6), "nodo_sul_lon": round(nodo_sul, 6),
        "ocupacao_casa4": ocupacao[4], "ocupacao_casa8": ocupacao[8], "ocupacao_casa12": ocupacao[12],
        "ocupacao_triada": agua, "casa_ancestral_dominante": dominante,
        "ativacao_eixo_iv_x": round(eixo, 6), "ativacao_nodo_sul": round(nodal, 6),
        "sat_casa": casa_corpo["sat"], "ura_casa": casa_corpo["ura"],
        "net_casa": casa_corpo["net"], "plu_casa": casa_corpo["plu"], "nod_casa": casa_corpo["nod"],
        "assinatura_ancestral": f"{int(ic//30):02d}-{dominante:02d}-{casa_corpo['sat']:02d}-{casa_corpo['plu']:02d}-{casa_corpo['nod']:02d}",
        "nota": "camada simbólica experimental; exige validação estatística fora da amostra",
    }
