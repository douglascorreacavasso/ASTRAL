# -*- coding: utf-8 -*-
"""ASTRAL · versão PÚBLICA para celular (GitHub Pages), 06/12.

Roda dentro do navegador (Pyodide): o MESMO motor e as MESMAS telas do programa do PC, sem servidor. Os dados da pessoa (mapas, histórico,
aulas) ficam no navegador de quem usa (IndexedDB), nunca num servidor. O grafo/aprendizado existe por baixo do sistema, mas não aparece nem
se baixa (decisão do doug, 06/12). O mesmo módulo serve o "ASTRAL para PC" baixado do GitHub (ASTRAL_PC.py), com a pasta SAIDA ligada.

Este arquivo só faz o que o main.py faz para o PC: despachar /api/astral/aba e /api/astral/acao para a classe Astral."""
import json
import os
import traceback

from .app_api import Astral

_A = None
_SAIDA = None


def criar(pasta_dados="/dados", saida=None):
    """saida = pasta onde 'Exportar' grava os arquivos (só no ASTRAL para PC); no navegador fica None e o celular usa Copiar texto/imprimir."""
    global _A, _SAIDA
    _SAIDA = saida
    os.makedirs(pasta_dados, exist_ok=True)
    _A = Astral(pasta_dados, None)
    _A.publico = True               # esconde o grafo/aprendizado, o envio para o CMP 19 e a exportação para pasta
    return _A


def _despachar(A, rota, d):
    if rota == "/api/astral/aba":
        return A.aba(str(d.get("aba", "inicio")), d.get("pessoa"), d.get("extra") or {})
    if rota != "/api/astral/acao":
        raise ValueError("rota desconhecida: " + str(rota))
    ac = d.get("acao")
    if ac == "backup_v38":
        from .backup_v38 import dispatch
        return dispatch(A,d)
    if ac == "laboratorio_lista":
        return [{"id": p["id"], "nome": p["nome"]} for p in A.pessoas()]
    if ac == "laboratorio_v36":
        from .laboratorio_v36 import despachar
        return despachar(A,d)
    if ac == "laboratorio_v35":
        from .laboratorio_v35 import despachar
        return despachar(A,d)
    if ac == "laboratorio_v34":
        from .laboratorio_v34 import despachar
        return despachar(A,d)
    if ac in ("laboratorio_v33", "diario_v33"):
        from .laboratorio_v33 import despachar
        return despachar(A,d)
    if ac == "laboratorio_v32":
        from .laboratorio_v32 import despachar
        return despachar(A,d)
    if ac == "laboratorio_v3":
        from .laboratorio_v3 import calc
        p = A.pessoa(d.get("pessoa"))
        if p is None: raise ValueError("Cadastre uma pessoa primeiro.")
        return calc(A.mapa(p), d.get("n", 5))
    if ac == "salvar_pessoa":
        return {"pessoa": A.salvar_pessoa(d.get("dados") or {})["id"]}
    if ac == "apagar_pessoa":
        return {"codigo": A.apagar_pessoa(d["id"])}
    if ac in ("calcular_dia_hora", "perguntar", "aula_passo", "aula_quiz", "aula_foco", "ex_proximo", "ex_responder", "ex_placar", "exportar"):
        p = A.pessoa(d.get("pessoa"))
        if p is None:
            raise ValueError("Cadastre uma pessoa primeiro.")
        dd = d.get("dados") or {}
        if ac == "calcular_dia_hora":
            return A.acao_dia_hora(p, dd)
        if ac == "perguntar":
            return A.acao_perguntar(p, dd)
        if ac == "aula_passo":
            return A.aula_passo(p["id"], str(d.get("licao")), d.get("passo"), bool(d.get("feito", True)))
        if ac == "aula_quiz":
            return A.aula_quiz(p, str(d.get("licao")), d.get("respostas") or [])
        if ac == "aula_foco":
            return A.aula_foco(p["id"], dd)
        if ac == "ex_proximo":
            return A.ex_proximo(p["id"], d.get("tipo") or None)
        if ac == "ex_responder":
            return A.ex_responder(p["id"], d.get("token") or {}, d.get("escolha"), d.get("ms") or 0)
        if ac == "ex_placar":
            return A.ex_placar(p["id"])
        if _SAIDA:
            os.makedirs(_SAIDA, exist_ok=True)
            pasta, arqs = A.exportar(p, dd, _SAIDA)
            return {"pasta": pasta, "arquivos": arqs, "pulados": getattr(A, "ultimos_pulados", [])}
        raise ValueError("No celular, use o botão Copiar texto ou imprima a página (menu do navegador). A exportação para pasta é do programa do PC.")
    if ac == "frase":
        return {"peso": A.acao_frase(str(d["fid"]), bool(d["bom"]))}
    if ac == "gravar_retorno":
        return A.acao_retorno(d["id"], d.get("respostas") or [])
    if ac == "desfazer_retorno":
        return {"desfeito": A.desfazer_retorno()}
    if ac == "salvar_config":
        return {"config": A.salvar_config(d.get("dados") or {})}
    raise ValueError("ação desconhecida: " + str(ac))


def chamar(rota, corpo_json):
    """Devolve JSON: {"ok": {...}} ou {"erro": "mensagem em português"}. Nunca levanta exceção para o JavaScript."""
    try:
        return json.dumps({"ok": _despachar(_A, rota, json.loads(corpo_json or "{}"))}, ensure_ascii=False)
    except ValueError as e:
        return json.dumps({"erro": str(e)}, ensure_ascii=False)
    except Exception as e:                       # erro de programa: mensagem curta para a pessoa, detalhe no console do navegador
        traceback.print_exc()
        return json.dumps({"erro": "Algo deu errado no cálculo (" + type(e).__name__ + "). Tente de novo; se repetir, recarregue a página."}, ensure_ascii=False)
