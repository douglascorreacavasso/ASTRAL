# -*- coding: utf-8 -*-
"""ASTRAL · EXERCÍCIOS de cálculo (pedido do doug, 22/11/2026). Claude (infraestrutura).

Treino das contas que as aulas ensinam. Quatro opções, uma certa; a certa é CALCULADA na hora pelas mesmas funções do programa
(nada de gabarito digitado). A pergunta vem de uma semente (token): a tela não recebe a resposta e o programa recalcula ao conferir.
Melhoramento por caixas (Leitner): acertou sobe de caixa, errou volta para a 0 e volta logo. Placar honesto: acaso = 25%;
só diz 'acima do acaso' com 10+ respostas e z ≥ 1,64; a tendência só aparece com 40+ respostas do assunto."""
import datetime
import math
import random

from . import dados as D
from . import efemerides as E
from . import eletiva as EL
from . import tradicoes as TR

ACASO = 0.25
SIGNOS = [s[0] for s in E.SIGNOS]
TIPOS_EX = {
    "signo": "Longitude → signo",
    "grau": "Graus dentro do signo",
    "dms": "Graus decimais → graus e minutos",
    "aspecto": "Que aspecto é (distância e orbe)",
    "casa": "Em que casa está o planeta",
    "numerologia": "Redução numerológica",
    "regente": "Regente do dia da semana",
    "elemento": "Elemento e modo do signo",
}
REG = ["Lua", "Marte", "Mercúrio", "Júpiter", "Vênus", "Saturno", "Sol"]      # segunda = 0
DIAS = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]


def _f(x, n=1):
    return f"{x:.{n}f}".replace(".", ",")


def _opc(rng, certa, erradas):
    erradas = [e for e in dict.fromkeys(erradas) if e != certa]
    rng.shuffle(erradas)
    ops = [certa] + erradas[:3]
    if len(ops) < 4:
        raise ValueError("poucas opções")
    rng.shuffle(ops)
    return ops, ops.index(certa)


def _q_signo(r):
    lon = round(r.uniform(0, 360), 2)
    i = int(lon // 30)
    ops, c = _opc(r, SIGNOS[i], [SIGNOS[(i + k) % 12] for k in (1, 2, 11, 6, 3)])
    return {"enunciado": f"Um planeta está em {_f(lon, 2)}° de longitude. Em que signo ele está?", "opcoes": ops, "correta": c,
            "explicacao": f"{_f(lon, 2)} ÷ 30 = {i} resto {_f(lon % 30, 2)}: o signo de índice {i} (0 = Áries) é {SIGNOS[i]}.", "chave": f"signo|{int(lon // 5)}"}


def _q_grau(r):
    lon = round(r.uniform(0, 360), 2)
    g = int(lon % 30)
    ops, c = _opc(r, f"{g}°", [f"{(g + k) % 30}°" for k in (1, 3, 7, 11, 15)])
    return {"enunciado": f"A longitude é {_f(lon, 2)}°. Quantos graus (parte inteira) dentro do signo?", "opcoes": ops, "correta": c,
            "explicacao": f"O resto da divisão por 30 é {_f(lon % 30, 2)}: {g}° de {SIGNOS[int(lon // 30)]}.", "chave": f"grau|{int(lon)}"}


def _q_dms(r):
    g = round(r.uniform(0, 29.99), 3)
    certa = E.fmt_grau(g)
    d = int(g)
    m = int((g - d) * 60)
    ops, c = _opc(r, certa, [f"{d}°{(m + k) % 60:02d}'" for k in (5, 11, 23, 37)] + [f"{(d + 1) % 30}°{m:02d}'"])
    return {"enunciado": f"Converta {_f(g, 3)}° (dentro do signo) para graus e minutos.", "opcoes": ops, "correta": c,
            "explicacao": f"A parte inteira é {d}°; a decimal {_f(g - d, 3)} × 60 = {_f((g - d) * 60, 2)}' → {certa}.", "chave": f"dms|{int(g * 10)}"}


def _q_aspecto(r):
    k = r.choice(list(D.ANGULOS))
    ang = D.ANGULOS[k]
    desvio = r.choice([0.4, 1.2, 2.5, 3.6]) * r.choice([-1, 1])
    if r.random() < 0.3:                        # distância que não cabe em nenhum orbe
        a, b = round(r.uniform(0, 360), 1), None
        for _ in range(100):
            b = round(r.uniform(0, 360), 1)
            dd = abs(a - b) % 360
            dd = 360 - dd if dd > 180 else dd
            if D._asp(a, b, 1.0) is None:
                break
        certa, expl = "nenhum aspecto", f"a distância {_f(dd, 1)}° não cabe em nenhum orbe da tabela"
    else:
        a = round(r.uniform(0, 360), 1)
        b = round((a + ang + desvio) % 360, 1)
        dd = abs(a - b) % 360
        dd = 360 - dd if dd > 180 else dd
        res = D._asp(a, b, 1.0)
        certa = D.NOME_ASP[res[0]] if res else "nenhum aspecto"
        expl = (f"a distância {_f(dd, 1)}° está a {_f(res[1], 1)}° de {D.ANGULOS[res[0]]}° (folga {res[2]}°)" if res else f"a distância {_f(dd, 1)}° não cabe em nenhum orbe")
    ops, c = _opc(r, certa, [x for x in ["Conjunção", "Oposição", "Quadratura", "Trígono", "Sextil", "nenhum aspecto"] if x != certa])
    return {"enunciado": f"Dois planetas, em {_f(a, 1)}° e {_f(b, 1)}°. Que aspecto fazem (orbes: conjunção e oposição 8°, quadratura e trígono 7°, sextil 5°, quincúncio 3°)?", "opcoes": ops, "correta": c,
            "explicacao": expl[0].upper() + expl[1:] + ".", "chave": f"aspecto|{certa}"}


def _q_casa(r):
    asc = round(r.uniform(0, 360), 1)
    cus = [(asc + 30 * i) % 360 for i in range(12)]
    pl = round(r.uniform(0, 360), 1)
    casa = E.casa_de(pl, cus)
    ops, c = _opc(r, f"casa {casa}", [f"casa {((casa + k - 1) % 12) + 1}" for k in (1, 2, 5, 11, 6)])
    return {"enunciado": f"Casas iguais a partir do ascendente em {_f(asc, 1)}° (cada casa tem 30°). Um planeta em {_f(pl, 1)}° está em que casa?", "opcoes": ops, "correta": c,
            "explicacao": f"({_f(pl, 1)} − {_f(asc, 1)}) mod 360 = {_f((pl - asc) % 360, 1)}; ÷ 30 = {_f(((pl - asc) % 360) / 30, 2)} → parte inteira {int(((pl - asc) % 360) // 30)} + 1 = casa {casa}.", "chave": "casa|iguais"}


def _q_numerologia(r):
    n = r.choice([r.randint(10, 99), r.randint(100, 999), r.randint(1960, 2030)])
    certa = TR.reduz(n)
    cadeia = [n]
    x = n
    while x > 9 and x not in (11, 22, 33):
        x = sum(int(ch) for ch in str(x))
        cadeia.append(x)
    ops, c = _opc(r, str(certa), [str(v) for v in range(1, 10)] + ["11", "22"])
    return {"enunciado": f"Reduza {n} a um dígito, mantendo os números mestres 11, 22 e 33.", "opcoes": ops, "correta": c,
            "explicacao": " → ".join(str(v) for v in cadeia) + (" (número mestre: não reduz)." if certa in (11, 22, 33) else "."), "chave": f"numero|{n % 10}|{certa}"}


def _q_regente(r):
    d = datetime.date(2026, 1, 1) + datetime.timedelta(days=r.randrange(0, 700))
    reg = REG[d.weekday()]
    ops, c = _opc(r, reg, [x for x in ["Sol", "Lua", "Marte", "Mercúrio", "Júpiter", "Vênus", "Saturno"] if x != reg])
    return {"enunciado": f"Qual é o planeta regente de {DIAS[d.weekday()]} ({d:%d/%m/%Y})?", "opcoes": ops, "correta": c,
            "explicacao": f"Segunda: Lua · terça: Marte · quarta: Mercúrio · quinta: Júpiter · sexta: Vênus · sábado: Saturno · domingo: Sol. {DIAS[d.weekday()].capitalize()} = {reg}.", "chave": f"regente|{d.weekday()}"}


def _q_elemento(r):
    i = r.randrange(12)
    certa = f"{E.SIGNOS[i][2]} · {E.SIGNOS[i][3]}"
    todos = [f"{e} · {m}" for e in ("fogo", "terra", "ar", "água") for m in ("cardinal", "fixo", "mutável")]
    ops, c = _opc(r, certa, todos)
    return {"enunciado": f"{SIGNOS[i]} é de que elemento e modo?", "opcoes": ops, "correta": c,
            "explicacao": f"Índice {i}: elemento = {i} mod 4 = {i % 4} ({E.SIGNOS[i][2]}), modo = {i} mod 3 = {i % 3} ({E.SIGNOS[i][3]}).", "chave": f"elemento|{i}"}


_FAB = {"signo": _q_signo, "grau": _q_grau, "dms": _q_dms, "aspecto": _q_aspecto, "casa": _q_casa, "numerologia": _q_numerologia, "regente": _q_regente, "elemento": _q_elemento}


def montar(token):
    if token.get("t") not in _FAB:
        raise ValueError("tipo de exercício desconhecido")
    q = _FAB[token["t"]](random.Random(f"astral-ex|{token['t']}|{token['s']}"))
    q["tipo"] = token["t"]
    return q


def publica(q, token):
    return {"token": token, "tipo": q["tipo"], "tipo_nome": TIPOS_EX[q["tipo"]], "enunciado": q["enunciado"], "opcoes": q["opcoes"], "chave": q["chave"]}


def _peso(item):
    if not item:
        return 3.0
    return 1.0 / (1 + item["caixa"]) ** 2 * (1.5 if item["erros"] > item["acertos"] else 1.0)


def _z(a, n):
    return None if n < 10 else (a - n * ACASO) / math.sqrt(n * ACASO * (1 - ACASO))


def _tendencia(oks):
    if len(oks) < 40:
        return "ainda sem dados suficientes (preciso de 40 respostas deste assunto)"
    a, b = sum(oks[-20:]) / 20, sum(oks[-40:-20]) / 20
    if a - b >= 0.15:
        return f"melhorando: {a:.0%} nas últimas 20 contra {b:.0%} nas 20 anteriores"
    if b - a >= 0.15:
        return f"caindo: {a:.0%} nas últimas 20 contra {b:.0%} nas 20 anteriores"
    return f"estável: {a:.0%} contra {b:.0%}"


class ExerciciosMixin:
    """usa self.a (Armazem com ler/gravar). 'aluno' = id da pessoa ativa."""

    def _ex(self):
        return self.a.ler("exercicios.json", {"alunos": {}})

    def ex_proximo(self, aluno, tipo=None, semente=None):
        tipos = [tipo] if tipo else list(TIPOS_EX)
        if any(t not in _FAB for t in tipos):
            raise ValueError("tipo de exercício desconhecido")
        itens = self._ex()["alunos"].get(aluno, {}).get("itens", {})
        rng = random.Random(semente) if semente is not None else random.SystemRandom()
        cand = []
        for _ in range(40):
            tk = {"t": rng.choice(tipos), "s": rng.randrange(10 ** 9)}
            try:
                q = montar(tk)
            except ValueError:
                continue
            cand.append((_peso(itens.get(q["chave"])), tk, q))
        if not cand:
            # Normal native generator remains the default. Only mixed mode can broaden
            # its objective after failure; never silently switch an explicit topic.
            if not tipo and getattr(self,"cain_base",None) and aluno:
                from .cain_study import fallback_exercise
                tk,q=fallback_exercise(self.cain_base,aluno,rng)
                result=publica(q,tk)
                result["caixa"]=itens[q["chave"]]["caixa"] if q["chave"] in itens else None
                result["origem"]="cain_r24_fallback"
                return result
            raise ValueError("Nenhum exercício válido encontrado para o assunto.")
        tot = sum(w for w, _, _ in cand)
        x = rng.random() * tot
        for w, tk, q in cand:
            x -= w
            if x <= 0:
                break
        r = publica(q, tk)
        r["caixa"] = itens[q["chave"]]["caixa"] if q["chave"] in itens else None
        return r

    def ex_responder(self, aluno, token, escolha, ms=0):
        q = montar(token)
        try:
            escolha = int(escolha)
        except (TypeError, ValueError):
            raise ValueError("escolha inválida")
        if not 0 <= escolha < 4:
            raise ValueError("escolha fora das opções")
        ok = escolha == q["correta"]
        r = {"acertou": ok, "correta": q["correta"], "certa_texto": q["opcoes"][q["correta"]], "explicacao": q["explicacao"], "gravado": False}
        if not aluno:
            return r
        dados = self._ex()
        pf = dados["alunos"].setdefault(aluno, {"itens": {}, "hist": []})
        it = pf["itens"].setdefault(q["chave"], {"caixa": 0, "acertos": 0, "erros": 0, "ultimo": ""})
        it["acertos" if ok else "erros"] += 1
        it["caixa"] = min(4, it["caixa"] + 1) if ok else 0
        it["ultimo"] = datetime.datetime.now().isoformat(timespec="seconds")
        pf["hist"].append({"q": it["ultimo"], "tipo": q["tipo"], "chave": q["chave"], "ok": ok, "ms": max(0, min(int(ms or 0), 600000))})
        pf["hist"] = pf["hist"][-3000:]
        self.a.gravar("exercicios.json", dados)
        r.update(gravado=True, caixa=it["caixa"])
        return r

    def ex_placar(self, aluno):
        pf = self._ex()["alunos"].get(aluno, {"itens": {}, "hist": []})
        por = {}
        for h in pf["hist"]:
            d = por.setdefault(h["tipo"], {"oks": [], "ms": []})
            d["oks"].append(1 if h["ok"] else 0)
            if h["ms"]:
                d["ms"].append(h["ms"])
        out = []
        for t, nome in TIPOS_EX.items():
            d = por.get(t, {"oks": [], "ms": []})
            n, a = len(d["oks"]), sum(d["oks"])
            z = _z(a, n)
            out.append({"tipo": t, "nome": nome, "n": n, "acertos": a, "taxa": round(a / n, 3) if n else None, "z": round(z, 2) if z is not None else None,
                        "acima_do_acaso": bool(z is not None and z >= 1.64), "tempo_medio_s": round(sum(d["ms"]) / len(d["ms"]) / 1000, 1) if d["ms"] else None,
                        "tendencia": _tendencia(d["oks"])})
        caixas = [0] * 5
        for it in pf["itens"].values():
            caixas[it["caixa"]] += 1
        return {"por_tipo": out, "total": len(pf["hist"]), "caixas": caixas, "itens_vistos": len(pf["itens"]),
                "aviso": "Acaso = 25% (4 opções). 'Acima do acaso' só aparece com 10+ respostas e z ≥ 1,64."}
