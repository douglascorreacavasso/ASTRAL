# -*- coding: utf-8 -*-
"""ASTRAL · MAPA DETALHADO DE CADA SORTEIO DA MEGA (Claude, 22/11/2026, pedido do doug). 100% offline, só arquivos locais.
Diferente da tabela v1 (`astral_mega_tabela_v1`, que NÃO muda): esta é `astral_mega_detalhe_v1`, mais larga, para o MCR/SUTIL procurarem padrões.
Para cada concurso calcula o CÉU do sorteio (20:00 de Brasília, hora atual dos sorteios; sorteios antigos podem ter sido em outra hora) como um mapa completo:
  - cada corpo: longitude, declinação, velocidade, casa (casas Placidus para São Paulo, onde a Caixa sorteia), dignidade clássica;
  - ascendente e Meio do Céu do momento; elementos, modos e a maior concentração em um signo;
  - aspectos entre os corpos do céu (contagem por tipo, orbe mínima) e trânsitos sobre o mapa da Mega (contagem por tipo, força, Sol/Lua/Mercúrio natais);
  - Lua: fase, iluminação, mansão (1–28), nakshatra (1–27, Lahiri), fora de curso, distância ao nodo (eclipse), declinação;
  - dia: regente do dia, regente da hora planetária, pilar do dia (BaZi), numerologia do dia e da Mega.
HONESTIDADE: leitura simbólica; nada aqui prevê dezenas. Quem mede se existe padrão (contra o acaso) é o MCR/SUTIL."""
import datetime as _dt
import math
import os
from . import alvo as AL
from . import coisas as CO
from . import dados as D
from . import efemerides as E
from . import eletiva as EL
from . import tradicoes as TR

VERSAO = "astral_mega_detalhe_v1"
SP = (-23.5505, -46.6333)             # Caixa Econômica Federal, Espaço Loterias (São Paulo)
CORPOS = ("sol", "lua", "mer", "ven", "mar", "jup", "sat", "ura", "net", "plu", "nod")
CLASSICOS = ("sol", "lua", "mer", "ven", "mar", "jup", "sat")
# dignidades clássicas: signo (0=Áries) de domicílio, exaltação, detrimento e queda
DOM = {"sol": (4,), "lua": (3,), "mer": (2, 5), "ven": (1, 6), "mar": (0, 7), "jup": (8, 11), "sat": (9, 10)}
EXA = {"sol": 0, "lua": 1, "mer": 5, "ven": 11, "mar": 9, "jup": 3, "sat": 6}
TIPOS = ("conj", "opos", "quad", "trig", "sext")
SEMANA = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]
REGENTE_DIA = ["Lua", "Marte", "Mercúrio", "Júpiter", "Vênus", "Saturno", "Sol"]
PLANETA_N = {"Sol": 0, "Lua": 1, "Mercúrio": 2, "Vênus": 3, "Marte": 4, "Júpiter": 5, "Saturno": 6}


def _alt_sol_rapido(jd, lat, lon):
    """mesma conta de eletiva._alt_sol, mas calcula só o Sol (a versão original calcula os 12 corpos: 40x mais lenta para 3.000 sorteios)"""
    sol = E._lon_corpo("sol", E.jd_tt(jd))
    eps = math.radians(23.4392911)
    ra = math.atan2(math.sin(math.radians(sol)) * math.cos(eps), math.cos(math.radians(sol)))
    dec = math.asin(math.sin(eps) * math.sin(math.radians(sol)))
    h = math.radians(E.tempo_sideral(jd, lon)) - ra
    return math.degrees(math.asin(math.sin(math.radians(lat)) * math.sin(dec) + math.cos(math.radians(lat)) * math.cos(dec) * math.cos(h)))


def _regente_hora(data, h, fu):
    original = EL._alt_sol
    EL._alt_sol = _alt_sol_rapido
    try:
        return EL.hora_planetaria_em(data, int(round(h * 60)), SP[0], SP[1], fu)["planeta"]
    except Exception:
        return ""
    finally:
        EL._alt_sol = original


def _dig(c, signo):
    if signo in DOM[c]:
        return 5
    if EXA[c] == signo:
        return 4
    if (signo + 6) % 12 in DOM[c]:
        return -5
    if (EXA[c] + 6) % 12 == signo:
        return -4
    return 0


def colunas():
    cols = ["concurso", "data", "jd_ut"]
    for c in CORPOS:
        cols += [f"{c}_lon", f"{c}_dec", f"{c}_vel", f"{c}_casa"]
    cols += [f"{c}_dig" for c in CLASSICOS]
    cols += ["asc_lon", "mc_lon", "asc_signo", "mc_signo"]
    cols += ["el_fogo", "el_terra", "el_ar", "el_agua", "modo_cardinal", "modo_fixo", "modo_mutavel", "max_no_signo", "n_retrogrados"]
    cols += [f"ceu_{t}" for t in TIPOS] + ["ceu_n_aspectos", "ceu_orbe_min", "ceu_tensao"]
    cols += [f"trans_{t}" for t in TIPOS] + ["trans_n", "trans_forca_max", "trans_forca_soma", "trans_sol_natal", "trans_lua_natal", "trans_mer_natal"]
    cols += ["lua_fase_angulo", "lua_iluminacao", "lua_mansao", "lua_nakshatra", "lua_fora_de_curso", "lua_dist_nodo", "lua_signo"]
    cols += ["dia_semana", "regente_dia", "regente_hora", "pilar_dia", "dia_universal", "dia_pessoal_mega", "ano_pessoal_mega"]
    return cols


COLUNAS = colunas()


def linha(mapa, concurso, data, hora=CO.HORA_SORTEIO):
    a, m, d = [int(x) for x in data.split("-")]
    h = D._hora_dec(hora)
    fu = AL._fuso_pessoa(mapa["pessoa"], a, m, d, h)
    jd = D._jd(a, m, d, h, fu)
    pos = E.posicoes(jd)
    cas = E.casas(jd, SP[0], SP[1])
    cus = cas["cuspides"]
    r = {"concurso": int(concurso), "data": data, "jd_ut": round(jd, 5)}
    sinais = []
    for c in CORPOS:
        lon, vel = pos[c][0], pos[c][1]
        try:
            dec = E.equatorial(c, jd)[1]
        except Exception:
            dec = ""
        r[f"{c}_lon"], r[f"{c}_vel"] = round(lon, 4), round(vel, 4)
        r[f"{c}_dec"] = round(dec, 3) if dec != "" else ""
        r[f"{c}_casa"] = E.casa_de(lon, cus)
        sinais.append(E.signo_idx(lon))
    for c in CLASSICOS:
        r[f"{c}_dig"] = _dig(c, E.signo_idx(pos[c][0]))
    r.update({"asc_lon": round(cas["asc"], 4), "mc_lon": round(cas["mc"], 4), "asc_signo": E.signo_idx(cas["asc"]), "mc_signo": E.signo_idx(cas["mc"])})
    # elementos, modos e concentração (10 corpos, sem o nodo)
    el = {"fogo": 0, "terra": 0, "ar": 0, "água": 0}
    mo = {"cardinal": 0, "fixo": 0, "mutável": 0}
    cont = {}
    for c in CORPOS[:10]:
        s = E.signo_idx(pos[c][0])
        el[E.SIGNOS[s][2]] += 1
        mo[E.SIGNOS[s][3]] += 1
        cont[s] = cont.get(s, 0) + 1
    r.update({"el_fogo": el["fogo"], "el_terra": el["terra"], "el_ar": el["ar"], "el_agua": el["água"], "modo_cardinal": mo["cardinal"],
              "modo_fixo": mo["fixo"], "modo_mutavel": mo["mutável"], "max_no_signo": max(cont.values()),
              "n_retrogrados": sum(1 for c in ("mer", "ven", "mar", "jup", "sat", "ura", "net", "plu") if pos[c][1] < 0)})
    # aspectos entre os corpos do céu
    ceu = [D._pto(c, D.NOMES[c], pos[c][0], pos[c][1], cus) for c in CORPOS[:10]]
    asp = D.aspectos_entre(ceu, ceu, mesmo=True, so=TIPOS)
    for t in TIPOS:
        r[f"ceu_{t}"] = sum(1 for x in asp if x["tipo"] == t)
    r["ceu_n_aspectos"] = len(asp)
    r["ceu_orbe_min"] = min((x["orbe"] for x in asp), default="")
    r["ceu_tensao"] = sum(1 for x in asp if x["tom"] < 0) - sum(1 for x in asp if x["tom"] > 0)
    # trânsitos sobre o mapa da Mega
    its, _ = AL._transitos(mapa, jd, fu, com_janela=False)
    for t in TIPOS:
        r[f"trans_{t}"] = 0
    for x in its:
        k = x.get("tipo") or x.get("aspecto")
        if k in TIPOS:
            r[f"trans_{k}"] += 1
    fs = [x["forca"] for x in its]
    r.update({"trans_n": len(its), "trans_forca_max": round(max(fs), 3) if fs else 0, "trans_forca_soma": round(sum(fs), 3)})
    for nat, nome in (("sol", "Sol"), ("lua", "Lua"), ("mer", "Mercúrio")):
        r[f"trans_{nat}_natal"] = sum(1 for x in its if x.get("alvo") == nome)
    # Lua
    lua, sol, nod = pos["lua"][0], pos["sol"][0], pos["nod"][0]
    ang = (lua - sol) % 360
    voc = E.lua_fora_de_curso(jd)
    r.update({"lua_fase_angulo": round(ang, 2), "lua_iluminacao": round((1 - math.cos(math.radians(ang))) / 2, 4),
              "lua_mansao": int(lua // (360 / 28)) + 1, "lua_nakshatra": int(E.sideral(lua, jd) // (360 / 27)) + 1,
              "lua_fora_de_curso": int(bool(voc["vazia"])), "lua_dist_nodo": round(abs(((lua - nod + 90) % 180) - 90), 3), "lua_signo": E.signo_idx(lua)})
    # dia
    dd = _dt.date(a, m, d)
    hp = _regente_hora(data, h, fu)
    n = TR.numerologia(CO.MEGA["nome_registro"], CO.MEGA["data"], dd)
    jdn = int(E.jd_de(a, m, d, 12.0) + 0.5)
    r.update({"dia_semana": SEMANA[dd.weekday()], "regente_dia": PLANETA_N[REGENTE_DIA[dd.weekday()]], "regente_hora": PLANETA_N.get(hp, ""),
              "pilar_dia": (jdn + 49) % 60, "dia_universal": TR.reduz(sum(int(c) for c in data.replace("-", ""))),
              "dia_pessoal_mega": n["dia_pessoal"]["valor"], "ano_pessoal_mega": n["ano_pessoal"]["valor"] if isinstance(n.get("ano_pessoal"), dict) else n.get("ano_pessoal")})
    return {k: r.get(k, "") for k in COLUNAS}


def tabela(inicio=None, fim=None, progresso=None):
    m = CO.mapa_mega()
    out = []
    for c, d in CO.sorteios():
        if (inicio is None or c >= inicio) and (fim is None or c <= fim):
            out.append(linha(m, c, d))
            if progresso and len(out) % 500 == 0:
                progresso(len(out))
    return out


def gravar(linhas, caminho):
    import csv
    import json
    meta = {"versao": VERSAO, "colunas": list(COLUNAS), "linhas": len(linhas), "aviso": CO.AVISO_MEGA, "hora": f"todas as linhas usam {CO.HORA_SORTEIO} de Brasília",
            "casas": f"Placidus para São Paulo {SP} (local do sorteio da Caixa)", "mapa_base": "Mega-Sena, 11/03/1996, Brasília, sem hora",
            "calculo": E.versao_calculo(), "legenda": {"lon": "longitude 0–360", "dec": "declinação em graus", "vel": "graus por dia", "casa": "1–12", "dig": "+5 domicílio, +4 exaltação, −4 queda, −5 detrimento",
                       "signo": "0=Áries … 11=Peixes", "regente": "0=Sol 1=Lua 2=Mercúrio 3=Vênus 4=Marte 5=Júpiter 6=Saturno", "pilar_dia": "0–59 (BaZi)", "ceu_tensao": "aspectos tensos menos harmônicos"}}
    os.makedirs(os.path.dirname(os.path.abspath(caminho)), exist_ok=True)
    if caminho.lower().endswith(".json"):
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump({"meta": meta, "sorteios": linhas}, f, ensure_ascii=False)
    else:
        with open(caminho, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLUNAS, delimiter=";")
            w.writeheader()
            w.writerows(linhas)
        with open(os.path.splitext(caminho)[0] + "_meta.json", "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=1)
    return caminho
