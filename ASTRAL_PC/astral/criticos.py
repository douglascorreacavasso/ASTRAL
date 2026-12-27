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
