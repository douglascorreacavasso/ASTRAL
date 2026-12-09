# -*- coding: utf-8 -*-
"""Base LOCAL de cidades (offline). V2 (Claude, 19/11/2026): os 5.570 municípios do IBGE com latitude, longitude e zona de fuso
(arquivo municipios_br.json, montado uma vez por ferramentas/construir_cidades.py) + algumas cidades de fora do Brasil.
Nada aqui usa internet: a busca é só no arquivo."""
import json
import os
import re
import unicodedata

AQUI = os.path.dirname(os.path.abspath(__file__))

# lista antiga (mantida para compatibilidade com quem ainda importa CIDADES)
CIDADES = {  # capitais: lat, lon
    "rio branco": (-9.9747, -67.8243), "maceió": (-9.6658, -35.7353), "macapá": (0.0349, -51.0694), "manaus": (-3.1190, -60.0217),
    "salvador": (-12.9714, -38.5014), "fortaleza": (-3.7319, -38.5267), "brasília": (-15.7939, -47.8828), "vitória": (-20.3155, -40.3128),
    "goiânia": (-16.6869, -49.2648), "são luís": (-2.5307, -44.3068), "cuiabá": (-15.6014, -56.0979), "campo grande": (-20.4697, -54.6201),
    "belo horizonte": (-19.9167, -43.9345), "belém": (-1.4558, -48.5044), "joão pessoa": (-7.1195, -34.8450), "curitiba": (-25.4284, -49.2733),
    "recife": (-8.0476, -34.8770), "teresina": (-5.0892, -42.8019), "rio de janeiro": (-22.9068, -43.1729), "natal": (-5.7945, -35.2110),
    "porto alegre": (-30.0346, -51.2177), "porto velho": (-8.7612, -63.9004), "boa vista": (2.8235, -60.6758), "florianópolis": (-27.5949, -48.5482),
    "são paulo": (-23.5505, -46.6333), "aracaju": (-10.9472, -37.0731), "palmas": (-10.1689, -48.3317), "santos": (-23.9608, -46.3336),
    "campinas": (-22.9099, -47.0626), "lisboa": (38.7223, -9.1393)}
FUSO_PADRAO = {"rio branco": -5.0, "manaus": -4.0, "cuiabá": -4.0, "campo grande": -4.0, "porto velho": -4.0, "boa vista": -4.0, "lisboa": 0.0}
SEM_VERAO = {"salvador", "fortaleza", "são luís", "belém", "joão pessoa", "recife", "teresina", "natal", "aracaju", "maceió", "macapá", "palmas", "lisboa"}

EXTERIOR = [["Lisboa", "PT", 38.7223, -9.1393, "Europe/Lisbon", 1], ["Porto", "PT", 41.1579, -8.6291, "Europe/Lisbon", 0]]
_BASE = None


def _sem_acento(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower().strip()


def base():
    global _BASE
    if _BASE is None:
        with open(os.path.join(AQUI, "municipios_br.json"), encoding="utf-8") as f:
            _BASE = json.load(f)["cidades"] + EXTERIOR
    return _BASE


def rotulo(c):
    return f"{c[0]} - {c[1]}"


def localizar(txt):
    """Acha a cidade digitada ('Campina Grande do Sul - PR', 'campina grande do sul', 'Curitiba, PR'). Devolve dict ou None.
    Regra: nome exato (sem acento) + UF se informada; sem UF e com nomes repetidos, prefere a capital e depois a 1ª da lista."""
    t = " ".join(_sem_acento(txt or "").replace(",", " ").replace("/", " ").split())
    if not t:
        return None
    uf = None
    m = re.match(r"^(.+?)\s*(?:-\s*|\s+)([a-z]{2})$", t)
    if m and m.group(2).upper() in {c[1] for c in base()}:
        t, uf = m.group(1).strip(" -"), m.group(2).upper()
    achados = [c for c in base() if _sem_acento(c[0]) == t and (uf is None or c[1] == uf)]
    if not achados:
        return None
    achados.sort(key=lambda c: -c[5])
    c = achados[0]
    return {"nome": c[0], "uf": c[1], "rotulo": rotulo(c), "lat": c[2], "lon": c[3], "zona": c[4], "repetida": len(achados) > 1,
            "uf_informada": uf is not None, "homonimos": [rotulo(x) for x in achados]}


def exigir_estado(loc):
    """Desenho (tela 02): estado obrigatório quando há cidades com o mesmo nome. Devolve a mensagem de erro ou ''."""
    if loc and loc["repetida"] and not loc["uf_informada"]:
        return (f"Há {len(loc['homonimos'])} cidades com esse nome: escolha com o estado, por exemplo "
                + "; ".join(loc["homonimos"][:6]) + ("…" if len(loc["homonimos"]) > 6 else "") + ".")
    return ""


def nomes_para_lista():
    return [rotulo(c) for c in base()]
