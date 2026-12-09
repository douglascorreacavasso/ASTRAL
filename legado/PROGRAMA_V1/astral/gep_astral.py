# -*- coding: utf-8 -*-
"""ASTRAL · camada de aprendizado em grafo (CONTRATO_GEP_V1). Usa a biblioteca única gep.py da FORJA, sem inventar formato.
Arquivo: E:\\NERAEL_GEP\\astral.gep.sqlite. O programa nunca escreve no cérebro (.ngb).
O que aprende (de verdade, não só registra):
  1. peso de cada FRASE (feedback sim/não do doug por frase) → muda a ORDEM das listas no próximo cartão;
  2. nota por geração (episódio) → reforça ou enfraquece as ligações modo/formato/signos;
  3. variáveis ajustáveis (multiplicador de orbe, pesos de áreas) com histórico dos valores.
Autoria: a estrutura (regras, fórmulas, receitas, nomes) é 'claude_infraestrutura'; o aprendizado vem só de uso, retorno do doug e simulação."""
import os
import sys

GEP_DIR = r"C:\Users\Douglas\Downloads\ARCH-NEURAL 3D-MNLS v3\FORJA\CONTRATO_GRAFO_PROGRAMAS"
CAMINHO = os.path.join(os.environ.get("NUCLEO_GEP_DIR", r"E:\NERAEL_GEP"), "astral.gep.sqlite")   # NUCLEO_GEP_DIR só para testes isolados
sys.path.insert(0, GEP_DIR)
from gep import GEP  # noqa: E402
from . import textos as T  # noqa: E402
from . import efemerides as E  # noqa: E402
from . import formatos as F  # noqa: E402


class Aprendizado:
    def __init__(self, caminho=CAMINHO):
        self.g = GEP("astral", caminho, versao_programa="V1", autor="astral")
        self._semeado = self.g.con.execute("SELECT 1 FROM gep_nos WHERE id='astral:regra_area_amor'").fetchone() is not None
        if not self._semeado:
            self.semear()

    # ---------------------------------------------------------------- estrutura (infraestrutura, não é aprendizado)
    def semear(self):
        g, ci = self.g, "claude_infraestrutura"
        with g.lote():
            for i, s in enumerate(E.SIGNOS):
                g.no(f"signo_{i}", s[0], tipo="conceito", camada="signos", fatos={"elemento": s[2], "modo": s[3]}, origem=ci)
            for cid, nome, _ in E.CORPOS:
                g.no(f"planeta_{cid}", nome, tipo="conceito", camada="planetas", origem=ci)
            for m, txt in (("natal", "mapa normal"), ("dia", "mapa de um dia específico"), ("casal", "cruzamento de duas pessoas")):
                g.no(f"modo_{m}", txt, tipo="conceito", camada="modos", origem=ci)
            for f, (desc, _) in F.REGISTRO.items():
                rid = g.no(f"formato_{f}", desc, tipo="receita", camada="formatos", origem=ci)
                for m in ("natal", "dia", "casal"):
                    g.aresta(rid, f"astral:modo_{m}", "receita_de", 1.0, origem=ci)
            for area, pesos in T.AREA_PLANETAS.items():
                rid = g.no(f"regra_area_{area.split()[0].lower()}", f"{area}: soma dos aspectos dos planetas ligados à área", tipo="regra", camada="regras", origem=ci)
                for pl, w in pesos.items():
                    g.aresta(rid, f"astral:planeta_{pl}", "usa", w, origem=ci) if pl in [c[0] for c in E.CORPOS] else None
            fo = g.no("formula_nota_aspecto", "nota = 50 + 13 × peso × tom × força × velocidade", tipo="procedimento", camada="formulas", origem=ci)
            g.no("formula_forca_orbe", "força = 1 − orbe/limite do aspecto", tipo="procedimento", camada="formulas", origem=ci)
            g.aresta(fo, "astral:formula_forca_orbe", "usa", 1.0, origem=ci)
            g.variavel("fator_orbe", 1.0, 0.5, 1.5, "x", de=fo, origem=ci)
            g.variavel("peso_inicial_frase", 1.0, 0.1, 3.0, "x", origem=ci)
            g.no("regra_lua_provavel", "sem hora, se a Lua muda de signo no dia, mostrar 'provavelmente'", tipo="regra", camada="regras", origem=ci)
            g.no("regra_sem_hora_sem_asc", "sem hora, não calcular ascendente nem casas", tipo="regra", camada="regras", origem=ci)
            g.no("regra_tom_honesto", "texto é reflexão, nunca previsão; sangue só se informado", tipo="regra", camada="regras", origem=ci)
        self._semeado = True

    # ---------------------------------------------------------------- uso
    def pesos(self):
        r = self.g.con.execute("SELECT nome, valor FROM gep_variaveis WHERE nome LIKE 'peso\\_%' ESCAPE '\\'").fetchall()
        return {n[len("peso_"):]: v for n, v in r if n != "peso_inicial_frase"}

    def fator_orbe(self):
        r = self.g.con.execute("SELECT valor FROM gep_variaveis WHERE nome='fator_orbe'").fetchone()
        return float(r[0]) if r else 1.0

    def registrar_geracao(self, dados, formato, arquivo=None, origem="uso_programa"):
        nos = [f"astral:modo_{dados['modo']}", f"astral:formato_{formato}"]
        base = dados if dados["modo"] == "natal" else (dados["natal"] if dados["modo"] == "dia" else dados["A"])
        nos += [f"astral:signo_{base['sol']}", f"astral:signo_{base['lua']}"]
        if base["asc"] is not None:
            nos.append(f"astral:signo_{base['asc']}")
        nos = list(dict.fromkeys(nos))     # sem repetir (Sol e Lua no mesmo signo não geram aresta para si mesmo)
        return self.g.episodio(entrada=f"{dados['modo']}:{formato}", saida_arquivo=arquivo, nos=nos, origem=origem)

    def retorno_geracao(self, episodio, nota, texto="", origem="douglas_feedback"):
        self.g.feedback(episodio, nota, texto, origem)

    def retorno_frase(self, frase_id, bom, origem="douglas_feedback"):
        """frase_id como 'pos:3:7' (lista:signo:posição). bom=True sobe o peso, False desce (nunca apaga)."""
        atual = self.pesos().get(frase_id, 1.0)
        novo = max(0.1, min(3.0, atual + (0.25 if bom else -0.25)))
        nid = self.g.no("frase_" + frase_id, f"frase {frase_id}", tipo="padrao", camada="frases", origem="claude_infraestrutura")
        self.g.variavel("peso_" + frase_id, novo, 0.1, 3.0, "x", de=nid, origem=origem)
        a = self.g.aresta(nid, f"astral:signo_{frase_id.split(':')[1]}", "parte_de", 1.0, origem=origem) if frase_id.count(":") >= 2 else None
        if a:
            col = "sucessos" if bom else "falhas"
            self.g.con.execute(f"UPDATE gep_arestas SET usos=usos+1,{col}={col}+1 WHERE id=?", (a,))
            self.g.con.commit()
        return novo

    def estatistica(self):
        c = self.g.con
        return {t: c.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("gep_nos", "gep_arestas", "gep_variaveis", "gep_episodios")}

    def fechar(self):
        self.g.fechar()
