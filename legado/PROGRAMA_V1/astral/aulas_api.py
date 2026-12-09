# -*- coding: utf-8 -*-
"""ASTRAL · telas AULAS e EXERCÍCIOS + gravação do progresso (pedido do doug, 22/11/2026). Claude (infraestrutura).
Misturado na classe Astral (usa self.a, self.mapa, self._cx e ESC). O progresso fica em DADOS\\aulas.json e DADOS\\exercicios.json, por pessoa."""
import datetime
import html
import json

from . import aulas as AU
from . import exercicios as EXR

ESC = html.escape


class AulasMixin(EXR.ExerciciosMixin):

    def _conteudo(self, p, lid):
        """a aula montada para a pessoa ativa; as de duas pessoas (sinastria) usam a primeira outra pessoa cadastrada, ou uma pessoa de exemplo"""
        outro = None
        if lid == "L10":
            outras = [q for q in self.pessoas() if q["id"] != p["id"]]
            if outras:
                outro = self.mapa(outras[-1])
        return AU.conteudo(lid, self.mapa(p), None, outro)
    # ------------------------------------------------------------------ progresso
    def _au(self):
        return self.a.ler("aulas.json", {"alunos": {}})

    def _aluno(self, dados, pid):
        return dados["alunos"].setdefault(pid, {"passos": {}, "quiz": {}, "foco": []})

    def aula_passo(self, pid, licao, passo, feito=True):
        if licao not in AU.POR_ID:
            raise ValueError("aula desconhecida")
        d = self._au()
        al = self._aluno(d, pid)
        lst = set(al["passos"].get(licao, []))
        (lst.add if feito else lst.discard)(int(passo))
        al["passos"][licao] = sorted(lst)
        self.a.gravar("aulas.json", d)
        return {"feitos": al["passos"][licao]}

    def aula_quiz(self, p, licao, respostas):
        c = self._conteudo(p, licao)
        quiz = c["quiz"]
        if len(respostas) != len(quiz):
            raise ValueError("responda todas as perguntas")
        det, certas = [], 0
        for q, r in zip(quiz, respostas):
            try:
                r = int(r)
            except (TypeError, ValueError):
                raise ValueError("resposta inválida")
            ok = r == q["c"]
            certas += ok
            det.append({"ok": ok, "certa": q["ops"][q["c"]], "explicacao": q["e"]})
        d = self._au()
        al = self._aluno(d, p["id"])
        reg = al["quiz"].setdefault(licao, {"melhor": 0, "tentativas": 0})
        reg["tentativas"] += 1
        reg["melhor"] = max(reg["melhor"], certas)
        reg["ultima"] = datetime.datetime.now().isoformat(timespec="seconds")
        self.a.gravar("aulas.json", d)
        return {"acertos": certas, "total": len(quiz), "detalhe": det, "melhor": reg["melhor"]}

    def aula_foco(self, pid, dados):
        antes, depois = int(dados.get("antes", -1)), int(dados.get("depois", -1))
        if not (0 <= antes <= 5 and 0 <= depois <= 5):
            raise ValueError("notas de 0 a 5")
        tec = str(dados.get("tecnica", ""))
        if tec not in {t["id"] for t in AU.TECNICAS_FOCO}:
            raise ValueError("técnica desconhecida")
        d = self._au()
        al = self._aluno(d, pid)
        al["foco"].append({"quando": datetime.datetime.now().isoformat(timespec="seconds"), "tecnica": tec, "antes": antes, "depois": depois})
        al["foco"] = al["foco"][-500:]
        self.a.gravar("aulas.json", d)
        return self._resumo_foco(al["foco"])

    @staticmethod
    def _resumo_foco(foco):
        por = {}
        for f in foco:
            por.setdefault(f["tecnica"], []).append(f["depois"] - f["antes"])
        out = []
        for t in AU.TECNICAS_FOCO:
            v = por.get(t["id"], [])
            out.append({"tecnica": t["nome"], "n": len(v), "media": round(sum(v) / len(v), 2) if v else None})
        return {"por_tecnica": out, "total": len(foco),
                "aviso": "É a SUA nota de 0 a 5 antes e depois. A média da mudança não prova que a técnica causou a mudança (pode ser descanso ou outra coisa); serve para você comparar técnicas."}

    # ------------------------------------------------------------------ telas
    def t_aulas(self, p, x):
        lid = (x or {}).get("licao")
        al = self._au()["alunos"].get(p["id"], {"passos": {}, "quiz": {}, "foco": []})
        if lid:
            return self._aula_html(p, lid, al)
        cards = ""
        for l in AU.LICOES:
            c = self._conteudo(p, l["id"])
            n = len(c["passos"])
            feitos = len(al["passos"].get(l["id"], []))
            qz = al["quiz"].get(l["id"])
            prog = f"passos {feitos}/{n}" + (f" · teste: melhor {qz['melhor']}/{len(c['quiz'])}" if qz else " · teste não feito")
            cards += (f'<form class="caixa" data-acao="aba" data-aba="aulas"><input type="hidden" name="licao" value="{l["id"]}"><h2>{ESC(l["id"])} · {ESC(l["titulo"])}</h2>'
                      f'<p>{ESC(l["resumo"])}</p><p class="aviso">nível: {ESC(l["nivel"])} · {ESC(prog)}</p><button class="bt">Abrir a aula</button></form>')
        cards += (f'<form class="caixa" data-acao="aba" data-aba="aulas"><input type="hidden" name="licao" value="C1"><h2>C1 · Concentração para estudar</h2>'
                  f'<p>Quatro técnicas curtas e o seu registro de antes e depois.</p><p class="aviso">{len(al["foco"])} registro(s)</p><button class="bt">Abrir</button></form>')
        intro = self._cx("Aulas: aprenda a fazer os cálculos passo a passo",
                         "<p>Cada aula usa os números do mapa da pessoa ativa, mostra a conta de mão e compara com o que o programa calculou. Depois vem um teste de 3 perguntas, "
                         "as técnicas diferentes do mesmo assunto e um botão para treinar na aba <b>Exercícios</b>. Comece pelas de nível \"começo\".</p>"
                         '<p class="aviso">Tudo offline. Os testes são calculados na hora, sem gabarito digitado. A astrologia é tratada como leitura simbólica: as contas são astronomia e aritmética exatas.</p>')
        return intro + '<div class="grade">' + cards + "</div>"

    def _aula_html(self, p, lid, al):
        c = self._conteudo(p, lid)
        voltar = '<form class="linha" data-acao="aba" data-aba="aulas"><button class="mini">← todas as aulas</button></form>'
        if c.get("foco"):
            return voltar + self._foco_html(al)
        feitos = set(al["passos"].get(lid, []))
        passos = ""
        for i, s in enumerate(c["passos"]):
            conta = ("<pre class=\"conta\">" + ESC("\n".join(s["conta"])) + "</pre>") if s["conta"] else ""
            ok = i in feitos
            passos += self._cx(s["t"], f'<p>{ESC(s["txt"])}</p>{conta}<button class="mini" data-aula="passo" data-licao="{lid}" data-passo="{i}">{"✓ entendi" if ok else "Entendi este passo"}</button>')
        tec = self._cx("Técnicas diferentes", "<ul>" + "".join(f"<li>{ESC(t)}</li>" for t in c["tecnicas"]) + "</ul>") if c["tecnicas"] else ""
        quiz = ""
        if c["quiz"]:
            qs = ""
            for i, q in enumerate(c["quiz"]):
                qs += f'<p><b>{i + 1}. {ESC(q["p"])}</b></p><div class="opcoes">' + "".join(
                    f'<label><input type="radio" name="q{i}" value="{j}"> {"ABCD"[j]}) {ESC(o)}</label>' for j, o in enumerate(q["ops"])) + "</div>"
            qz = al["quiz"].get(lid)
            quiz = self._cx("Teste de compreensão", f'<form data-aula="quiz" data-licao="{lid}">{qs}<button class="bt">Conferir</button></form><div class="resultado-quiz"></div>'
                            + (f'<p class="aviso">Melhor resultado até agora: {qz["melhor"]}/{len(c["quiz"])} em {qz["tentativas"]} tentativa(s).</p>' if qz else ""))
        treinar = (f'<form class="linha" data-acao="aba" data-aba="exercicios"><input type="hidden" name="tipo" value="{ESC(c.get("treinar", ""))}">'
                   f'<button class="bt">Treinar este assunto (aba Exercícios)</button></form>') if c.get("treinar") else ""
        cab = self._cx(f'{c["id"]} · {c["titulo"]}', f'<p>{ESC(c["resumo"])}</p><p class="aviso">nível: {ESC(c["nivel"])} · pessoa: {ESC(p["nome"])}</p>')
        return voltar + cab + passos + tec + quiz + treinar

    def _foco_html(self, al):
        cards = ""
        for t in AU.TECNICAS_FOCO:
            cards += (f'<div class="caixa"><h2>{ESC(t["nome"])} <span class="aviso">{t["min"]} min</span></h2><p>{ESC(t["como"])}</p><p class="aviso">Quando: {ESC(t["quando"])}</p>'
                      f'<div class="linha"><label>Como está a concentração agora? (0 a 5)<select id="foco-antes-{t["id"]}">{"".join(f"<option>{i}</option>" for i in range(6))}</select></label>'
                      f'<button class="bt" data-aula="foco-ini" data-tec="{t["id"]}" data-min="{t["min"]}">Começar</button></div>'
                      f'<div class="foco-palco" id="palco-{t["id"]}"></div></div>')
        r = self._resumo_foco(al["foco"])
        linhas = "".join(f'<tr><td>{ESC(x["tecnica"])}</td><td>{x["n"]}</td><td>{"—" if x["media"] is None else f"{x["media"]:+.2f}"}</td></tr>' for x in r["por_tecnica"])
        return (self._cx("Concentração para estudar", "<p>Concentrar é treinar atenção em uma coisa só. Escolha uma técnica, anote como estava antes, faça, e anote como ficou depois. "
                         "Sem promessa: o programa só guarda as suas notas e mostra a média da mudança por técnica.</p>") + '<div class="grade">' + cards + "</div>"
                + self._cx("Seu registro", f'<table><tr><th>Técnica</th><th>Registros</th><th>Mudança média (depois − antes)</th></tr>{linhas}</table><p class="aviso">{ESC(r["aviso"])}</p>'))

    def t_exercicios(self, p, x):
        tipo = (x or {}).get("tipo") or None
        if tipo and tipo not in EXR.TIPOS_EX:
            tipo = None
        q = self.ex_proximo(p["id"], tipo)
        pl = self.ex_placar(p["id"])
        opts = '<option value="">Misturado</option>' + "".join(f'<option value="{k}"{" selected" if k == tipo else ""}>{ESC(v)}</option>' for k, v in EXR.TIPOS_EX.items())
        ops = "".join(f'<button class="mini opc-ex" data-ex="op" data-i="{i}">{"ABCD"[i]}) {ESC(o)}</button>' for i, o in enumerate(q["opcoes"]))
        quest = (f'<form class="linha" data-acao="aba" data-aba="exercicios"><label>Assunto <select name="tipo">{opts}</select></label><button class="mini">Trocar</button></form>'
                 f'<p class="aviso">{ESC(q["tipo_nome"])}{" · item novo" if q["caixa"] is None else " · caixa " + str(q["caixa"])}</p>'
                 f'<div id="ex-q" data-token=\'{ESC(json.dumps(q["token"]))}\' data-tipo="{ESC(tipo or "")}"><p style="font-size:1.1em"><b>{ESC(q["enunciado"])}</b></p><div class="opcoes">{ops}</div><div id="ex-res"></div></div>')
        linhas = "".join(f'<tr><td>{ESC(t["nome"])}</td><td>{t["n"]}</td><td>{"—" if t["taxa"] is None else f"{t["taxa"]:.0%}"}</td>'
                         f'<td>{"poucos dados" if t["z"] is None else ("acima" if t["acima_do_acaso"] else "no nível do acaso") + f" (z {t["z"]})"}</td>'
                         f'<td>{"—" if t["tempo_medio_s"] is None else str(t["tempo_medio_s"]) + " s"}</td><td class="aviso">{ESC(t["tendencia"])}</td></tr>' for t in pl["por_tipo"])
        placar = (f'<p class="aviso">{pl["total"]} resposta(s) · {pl["itens_vistos"]} item(ns) vistos · caixas 0 a 4: {" · ".join(map(str, pl["caixas"]))}</p>'
                  f'<table><tr><th>Assunto</th><th>n</th><th>Acertos</th><th>Contra o acaso</th><th>Tempo</th><th>Tendência</th></tr>{linhas}</table><p class="aviso">{ESC(pl["aviso"])}</p>')
        return '<div class="grade">' + self._cx("Exercício de cálculo", quest) + self._cx("Placar e melhoramento", placar) + "</div>"
