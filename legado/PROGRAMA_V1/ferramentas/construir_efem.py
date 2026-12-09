# -*- coding: utf-8 -*-
"""ASTRAL · constrói o arquivo LOCAL de efemérides (astral/efem_tabelas.json) a partir das tabelas publicadas no
PyMeeus 0.5.12 (VSOP87D de Bretagnon & Francou; Lua de Meeus cap. 47 / ELP-2000/82; Plutão de Meeus cap. 37).
Roda UMA vez, com o pacote já baixado; o programa depois só lê o JSON (100% offline).
Não executa o código do pacote: lê só as listas com ast.literal_eval.
Uso: python construir_efem.py <pasta_pymeeus> <saida.json>"""
import ast, json, os, sys

CORTE = 1e-6      # rad (≈0,2"): termos menores que isso, já multiplicados por |t|^n com t=0,2 milênio, saem
T_MAX = 0.2       # ±200 anos em torno de 2000 (1800-2200)


def listas(caminho, nomes):
    arv = ast.parse(open(caminho, encoding="utf-8").read())
    out = {}
    for no in arv.body:
        if isinstance(no, ast.Assign) and len(no.targets) == 1 and getattr(no.targets[0], "id", None) in nomes:
            out[no.targets[0].id] = ast.literal_eval(no.value)
    return out


def corta(series, escala=1e-8, corte=CORTE):
    res = []
    for n, s in enumerate(series):
        res.append([[round(a * escala, 12), b, c] for a, b, c in s if abs(a * escala) * (T_MAX ** n) >= corte])
    return res


def main(pasta, saida):
    out = {"fonte": "VSOP87D (Bretagnon & Francou 1988) truncada em 1e-6 rad; Lua: Meeus cap. 47; Plutão: Meeus cap. 37. Tabelas lidas do PyMeeus 0.5.12.",
           "vsop": {}}
    for chave, arq in (("mer", "Mercury"), ("ven", "Venus"), ("ter", "Earth"), ("mar", "Mars"), ("jup", "Jupiter"), ("sat", "Saturn"),
                       ("ura", "Uranus"), ("net", "Neptune")):
        L = listas(os.path.join(pasta, arq + ".py"), {"VSOP87_L", "VSOP87_B", "VSOP87_R"})
        corte_r = 1e-6 if chave in ("mer", "ven", "ter", "mar") else 1e-5
        out["vsop"][chave] = {"L": corta(L["VSOP87_L"]), "B": corta(L["VSOP87_B"]), "R": corta(L["VSOP87_R"], corte=corte_r)}
    M = listas(os.path.join(pasta, "Moon.py"), {"PERIODIC_TERMS_LR_TABLE", "PERIODIC_TERMS_B_TABLE"})
    out["lua_lr"] = M["PERIODIC_TERMS_LR_TABLE"]
    out["lua_b"] = M["PERIODIC_TERMS_B_TABLE"]
    P = listas(os.path.join(pasta, "Pluto.py"), {"PLUTO_ARGUMENT", "PLUTO_LONGITUDE", "PLUTO_LATITUDE", "PLUTO_RADIUS_VECTOR"})
    out["plutao"] = {"arg": P["PLUTO_ARGUMENT"], "lon": P["PLUTO_LONGITUDE"], "lat": P["PLUTO_LATITUDE"], "rad": P["PLUTO_RADIUS_VECTOR"]}
    with open(saida, "w", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    n = sum(len(s) for v in out["vsop"].values() for k in v.values() for s in k)
    print("termos VSOP:", n, "bytes:", os.path.getsize(saida))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
