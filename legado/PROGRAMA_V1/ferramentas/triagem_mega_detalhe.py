# -*- coding: utf-8 -*-
"""ASTRAL · triagem HONESTA do mapa detalhado dos sorteios da Mega (Claude, 22/11/2026). Programa fora do Nerael; só lê arquivos.
Pergunta: alguma coluna do céu do sorteio (astral_mega_detalhe_v1) se relaciona com a forma do sorteio (soma, pares, baixas, amplitude...
e com cada dezena de 1 a 60) MAIS do que o acaso permitiria?
Método: correlação de Spearman de TODAS as colunas contra TODOS os alvos (milhares de pares) e, como régua do acaso, o mesmo cálculo com as linhas
dos sorteios EMBARALHADAS (permutação: um sorteio da Mega não depende do dia, então embaralhar é exatamente a hipótese de que não há relação).
Um achado só conta se o maior |r| REAL passar do percentil 95 dos maiores |r| embaralhados. Entre milhares de pares, alguns passam sozinhos: isto é o que a régua mede.
Uso:  python triagem_mega_detalhe.py DETALHE.csv SORTEIOS.csv CALCULOS.csv [saida.json] [permutacoes=500]"""
import csv
import json
import math
import sys
import time

import numpy as np


def ler(caminho, sep=";"):
    with open(caminho, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=sep))


def ranks(m):
    """ranks médios por coluna (Spearman = Pearson dos ranks)"""
    out = np.empty_like(m, dtype=float)
    for j in range(m.shape[1]):
        col = m[:, j]
        ordem = np.argsort(col, kind="mergesort")
        r = np.empty(len(col))
        r[ordem] = np.arange(len(col))
        # empates: média dos ranks iguais
        vals, inv, cont = np.unique(col, return_inverse=True, return_counts=True)
        soma = np.bincount(inv, weights=r)
        out[:, j] = (soma / cont)[inv]
    return out


def padroniza(r):
    r = r - r.mean(0)
    dp = r.std(0)
    dp[dp == 0] = 1.0
    return r / dp


def main():
    det_csv, sor_csv, calc_csv = sys.argv[1:4]
    saida = sys.argv[4] if len(sys.argv) > 4 else "triagem_mega_detalhe.json"
    nperm = int(sys.argv[5]) if len(sys.argv) > 5 else 500
    det = {int(r["concurso"]): r for r in ler(det_csv)}
    sor = {int(r["concurso"]): r for r in ler(sor_csv)}
    cal = {int(r["concurso"]): r for r in ler(calc_csv)}
    conc = sorted(set(det) & set(sor) & set(cal))
    excl = {"concurso", "data", "jd_ut", "dia_semana"}
    cols = [c for c in next(iter(det.values())) if c not in excl]
    F = []
    usados = []
    for c in cols:
        try:
            v = [float(det[k][c]) for k in conc]
        except (ValueError, TypeError):
            continue
        if np.std(v) > 0:
            F.append(v)
            usados.append(c)
    F = np.array(F).T
    alvos, nomes = [], []
    for nome in ("pares", "primos", "soma", "amplitude", "baixas_1a30", "consecutivos", "mult3", "moldura", "fibonacci", "maior_salto", "menor_salto", "primeira_dezena", "ultima_dezena"):
        try:
            v = [float(cal[k][nome]) for k in conc]
        except (ValueError, KeyError):
            continue
        if np.std(v) > 0:
            alvos.append(v)
            nomes.append(nome)
    for n in range(1, 61):
        v = [1.0 if str(n) in {sor[k][f"d{i}"] for i in range(1, 7)} else 0.0 for k in conc]
        alvos.append(v)
        nomes.append(f"dezena_{n:02d}")
    T = np.array(alvos).T
    n = len(conc)
    RF, RT = padroniza(ranks(F)), padroniza(ranks(T))
    R = RF.T @ RT / n
    rng = np.random.default_rng(20261122)
    maximos, maximos_resumo = [], []
    idx_resumo = [i for i, t in enumerate(nomes) if not t.startswith("dezena_")]
    t0 = time.time()
    for _ in range(nperm):
        P = RT[rng.permutation(n)]
        Rp = np.abs(RF.T @ P / n)
        maximos.append(Rp.max())
        maximos_resumo.append(Rp[:, idx_resumo].max())
    lim95, lim99 = float(np.percentile(maximos, 95)), float(np.percentile(maximos, 99))
    lim95r = float(np.percentile(maximos_resumo, 95))
    achados = []
    ordem = np.dstack(np.unravel_index(np.argsort(-np.abs(R).ravel()), R.shape))[0][:15]
    for i, j in ordem:
        achados.append({"coluna_do_ceu": usados[i], "alvo": nomes[j], "r": round(float(R[i, j]), 4), "passa_percentil95_do_acaso": bool(abs(R[i, j]) > lim95), "passa_percentil99": bool(abs(R[i, j]) > lim99)})
    # confirmação em metades: o que passou da régua precisa aparecer também nos sorteios da 2ª metade (nunca usados para escolher)
    meio = n // 2
    for a in achados:
        if a["passa_percentil95_do_acaso"]:
            i, j = usados.index(a["coluna_do_ceu"]), nomes.index(a["alvo"])
            r1 = float((RF[:meio, i] * RT[:meio, j]).mean())
            r2 = float((RF[meio:, i] * RT[meio:, j]).mean())
            a.update(r_1a_metade=round(r1, 4), r_2a_metade=round(r2, 4), confirma_na_2a_metade=bool(np.sign(r1) == np.sign(r2) and abs(r2) >= 0.5 * abs(R[i, j]) and abs(r2) > lim95 / 1.5))
    # PROVA SEM TRAPAÇA: escolhe o melhor par SÓ com a 1ª metade e mede na 2ª (nunca vista), como um único teste (z = r*sqrt(n))
    R1 = RF[:meio].T @ RT[:meio] / meio
    ii, jj = np.unravel_index(np.argmax(np.abs(R1)), R1.shape)
    r2 = float((RF[meio:, ii] * RT[meio:, jj]).mean())
    n2 = n - meio
    resultado_metade = {"par_escolhido_na_1a_metade": f"{usados[ii]} × {nomes[jj]}", "r_1a_metade": round(float(R1[ii, jj]), 4), "r_2a_metade": round(r2, 4),
                        "z_2a_metade": round(r2 * math.sqrt(n2), 2), "confirmou": bool(abs(r2 * math.sqrt(n2)) >= 1.96 and np.sign(r2) == np.sign(R1[ii, jj]))}
    pares = R.size
    esperado_falsos = pares * 0.05
    sig = int((np.abs(R) > lim95).sum())
    resultado = {"versao": "triagem_mega_detalhe_v1", "sorteios_usados": n, "colunas_do_ceu": len(usados), "alvos": len(nomes), "pares_testados": pares, "permutacoes": nperm,
                 "limite_acaso_p95_do_maior_r": round(lim95, 4), "limite_acaso_p99": round(lim99, 4),
                 "pares_acima_do_limite": sig, "esperado_so_por_acaso_a_5pct_sem_correcao": round(esperado_falsos),
                 "maior_r_real": round(float(np.abs(R).max()), 4), "maior_r_so_alvos_resumo": round(float(np.abs(R[:, idx_resumo]).max()), 4), "limite_p95_so_resumo": round(lim95r, 4),
                 "tempo_s": round(time.time() - t0, 1), "prova_escolher_na_1a_metade_medir_na_2a": resultado_metade,
                 "leitura": ("NENHUM par passa da régua do acaso: o céu do sorteio não explica a forma do sorteio nem as dezenas, nesta triagem linear."
                             if sig == 0 else ("%d par(es) passa(m) raspando da régua, mas NENHUM se confirma na 2ª metade dos sorteios: nível do acaso." % sig
                                              if not any(a.get("confirma_na_2a_metade") for a in achados) else "Há par que se confirma na 2ª metade: congelar a regra e testar em sorteios futuros.")),
                 "aviso": "Triagem linear de Spearman. Não procura relações não lineares nem de combinações de colunas (isso é do MCR/SUTIL). Programa fora do Nerael.",
                 "maiores_correlacoes": achados}
    with open(saida, "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in resultado.items() if k != "maiores_correlacoes"}, ensure_ascii=False, indent=1))
    for a in achados[:8]:
        print(a)


if __name__ == "__main__":
    main()
