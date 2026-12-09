# -*- coding: utf-8 -*-
"""ASTRAL · tela "Técnicas e cruzamento" (Claude, 07/12/2026, pedido do doug). Mostra as 13 áreas de tecnicas.py/tecnicas2.py e o cruzamento
entre elas, de um jeito fácil no modo simples (resumo em palavras, áreas fechadas) e completo no profissional (números, tabelas, matriz).
A família marcada e a cidade de relocação ficam guardadas por pessoa (DADOS/tecnicas_<id>.json)."""
import html
import re

from . import dados as D, tecnicas as TC, lugares as LG

ESC = html.escape
RELACOES = ["", "mãe", "pai", "avó", "avô", "bisavó", "bisavô", "irmã", "irmão", "filha", "filho", "tia", "tio", "prima", "primo",
            "parceiro(a)", "amigo(a)", "sócio(a)", "outro"]
ICONE = {1: "◐", 2: "⌂", 3: "∞", 4: "☊", 5: "◷", 6: "⌖", 7: "♑", 8: "?", 9: "✶", 10: "☾", 11: "♃", 12: "✚", 13: "ॐ"}


class TecnicasMixin:
    def _tec_escolhas(self, p, x):
        arq = f"tecnicas_{re.sub(r'[^A-Za-z0-9_-]', '', str(p['id']))}.json"
        salvo = self.a.ler(arq, {"familia": {}, "relocar": ""})
        if x.get("tec_form"):
            fam = {}
            for q in self.pessoas():
                if q["id"] != p["id"] and x.get(f"fam_{q['id']}"):
                    fam[q["id"]] = str(x.get(f"rel_{q['id']}") or "")[:20]
            salvo = {"familia": fam, "relocar": str(x.get("relocar") or "")[:60]}
            self.a.gravar(arq, salvo)
        return salvo

    def t_tecnicas(self, p, x):
        simples = (x.get("modo") or "simples") == "simples"
        esc = self._tec_escolhas(p, x)
        familia = []
        for q in self.pessoas():
            if q["id"] in esc["familia"]:
                try:
                    m = D.calcular_mapa(self._para_motor(q), self.cfg["casas"], self.cfg["fator_orbe"])
                    m["_parentesco"] = esc["familia"][q["id"]]
                    familia.append(m)
                except Exception:
                    pass
        reloc = None
        if esc.get("relocar"):
            c = next((c for c in LG.MUNDO if c[0] == esc["relocar"]), None)
            if c:
                reloc = {"nome": c[0], "lat": c[2], "lon": c[3]}
        mapa = self.mapa(p)
        r = TC.calcular(mapa, familia=familia, relocar=reloc)
        return (self._tec_topo(p, r, simples) + self._tec_form(p, esc) + self._tec_cruzamento(r, simples) + self._tec_areas(r, simples)
                + '<p class="tec-nota">Leitura simbólica. As técnicas são tradições de interpretação, sem comprovação científica de previsão ou diagnóstico; '
                  'concordância entre técnicas não prova nada, serve para refletir. A parte médica é só histórica.</p>')

    # ------------------------------------------------------------------ partes da tela
    def _tec_topo(self, p, r, simples):
        cz = r["cruzamento"]
        foco = cz["foco"]
        foco_txt = "—" if foco is None else ("concentrado" if foco >= 0.25 else ("equilibrado" if foco >= 0.12 else "espalhado"))
        return (f'<div class="caixa tec-topo"><h2>Técnicas e cruzamento · {ESC(p["nome"])}</h2>'
                f'<p>{len(r["areas"])} áreas da astrologia, cada uma com técnicas calculadas sobre o seu mapa. Depois o programa cruza tudo: onde várias técnicas '
                f'<b>diferentes</b> apontam para o mesmo assunto, isso aparece em destaque.</p>'
                f'<div class="tec-kpi"><div><b>{cz["tecnicas"]}</b><span>técnicas usadas</span></div><div><b>{cz["total"]}</b><span>testemunhos</span></div>'
                f'<div><b>{foco_txt}</b><span>foco do mapa</span></div><div><b>{"dia" if r["diurno"] else ("noite" if r["diurno"] is False else "—")}</b>'
                f'<span>seita</span></div></div></div>')

    def _tec_form(self, p, esc):
        outros = [q for q in self.pessoas() if q["id"] != p["id"]]
        lin = []
        for q in outros:
            marc = " checked" if q["id"] in esc["familia"] else ""
            rel = esc["familia"].get(q["id"], "")
            ops = "".join(f'<option value="{ESC(o)}"{" selected" if o == rel else ""}>{ESC(o) or "parentesco…"}</option>' for o in RELACOES)
            lin.append(f'<label class="tec-pes"><input type="checkbox" name="fam_{ESC(q["id"])}"{marc}> <span>{ESC(q["nome"])} <small>{ESC(q["data"])}</small></span>'
                       f'<select name="rel_{ESC(q["id"])}">{ops}</select></label>')
        cidades = "".join(f'<option{" selected" if c[0] == esc.get("relocar") else ""}>{ESC(c[0])}</option>' for c in sorted(LG.MUNDO, key=lambda c: c[0]))
        corpo = ('<div class="tec-pess">' + "".join(lin) + '</div>') if lin else '<p>Ainda não há outras pessoas calculadas. Cadastre pai, mãe, avós, irmãos ou o par em "Novo mapa" para cruzar os mapas da família.</p>'
        return (f'<form class="caixa tec-form" data-acao="aba" data-aba="tecnicas"><input type="hidden" name="tec_form" value="1">'
                f'<h2>Família, grupo e lugar</h2><p class="tec-sub">Marque as pessoas para a astrogenealogia (repetições entre gerações), o mapa Davison, '
                f'a sinastria dracônica e o mapa do grupo. A primeira marcada é usada no Davison.</p>{corpo}'
                f'<div class="tec-linha"><label>Morar em outra cidade (mapa relocado): <select name="relocar"><option value="">nenhuma</option>{cidades}</select></label>'
                f'<button class="mini">Atualizar o cruzamento</button></div></form>')

    def _tec_barra(self, it, rotulo, maximo, simples):
        larg = 100 * it["n_tecnicas"] / maximo if maximo else 0
        tom = it["tom"]
        cor = "tec-bom" if tom > 0.15 else ("tec-tenso" if tom < -0.15 else "tec-neutro")
        conc = {"concordam": "as técnicas concordam", "parcial": "concordam em parte", "discordam": "as técnicas discordam", "neutro": "sem tom definido"}[it["concordancia"]]
        pct = it.get("percentil")
        raro = pct is not None and pct >= 95
        extra = "" if simples else (f' · discordância {it["discordancia"]:.2f}' if it["discordancia"] is not None else "") + (f' · percentil {pct}' if pct is not None else "")
        itens = "".join(f"<li>{ESC(t)}</li>" for t in it["itens"])
        return (f'<details class="tec-bar {cor}"><summary><span class="tec-rot">{rotulo}</span><span class="tec-trilho"><i style="width:{larg:.0f}%"></i></span>'
                f'<span class="tec-n">{it["n_tecnicas"]}</span>{"<em class=tec-raro>raro</em>" if raro else ""}</summary>'
                f'<p>{it["n_tecnicas"]} técnicas de {it["n_areas"]} áreas · {conc}{extra}.</p><ul>{itens}</ul></details>')

    def _tec_cruzamento(self, r, simples):
        cz = r["cruzamento"]
        casas = cz["por_casa"][:6 if simples else 12]
        plan = [x for x in cz["por_planeta"] if x["alvo"] in TC.N][:6 if simples else 12]
        mx_c = max([c["n_tecnicas"] for c in casas] or [1])
        mx_p = max([c["n_tecnicas"] for c in plan] or [1])
        h_c = "".join(self._tec_barra(c, f'Casa {c["alvo"]} · {ESC(TC.CASA_TEMA[c["alvo"]])}', mx_c, simples) for c in casas)
        h_p = "".join(self._tec_barra(c, f'{ESC(TC.N[c["alvo"]])} · {ESC(TC.PLANETA_TEMA.get(c["alvo"], ""))}', mx_p, simples) for c in plan)
        # resumo em palavras
        frases = []
        for c in cz["por_casa"][:3]:
            conc = {"concordam": "e elas concordam no tom", "parcial": "com tons em parte diferentes", "discordam": "mas puxando para lados opostos",
                    "neutro": ""}[c["concordancia"]]
            raro = " Isso é raro: poucos mapas têm tanta convergência aí." if (c.get("percentil") or 0) >= 95 else ""
            frases.append(f'<li><b>{TC.CASA_TEMA[c["alvo"]].capitalize()}</b> (casa {c["alvo"]}): {c["n_tecnicas"]} técnicas diferentes apontam para cá, {conc}.{raro}</li>')
        tempo = cz["tempo"][:5]
        h_t = "".join(f'<li><b>{ESC(TC.N.get(x["planeta"], x["planeta"]))}</b>: ' + "; ".join(f'{ESC(s)} ({ESC(q)})' for s, q in x["sistemas"]) +
                      (f' <em class="tec-raro">{x["n_familias"]} tradições</em>' if x["n_familias"] >= 2 else "") + "</li>" for x in tempo)
        if tempo and tempo[0]["n_familias"] >= 2:
            frases.append(f'<li>No tempo, <b>{ESC(TC.N.get(tempo[0]["planeta"], ""))}</b> é escolhido como regente do período por {tempo[0]["n_familias"]} tradições ao mesmo tempo: '
                          f'o tema dele ({ESC(TC.PLANETA_TEMA.get(tempo[0]["planeta"], ""))}) está em evidência agora.</li>')
        base = "" if cz["tem_base"] else '<p class="tec-sub">A comparação com mapas de controle ainda não foi gerada neste computador.</p>'
        matriz = "" if simples else self._tec_matriz(r)
        return (f'<div class="caixa tec-cruz"><h2>O que as técnicas dizem juntas</h2><ul class="tec-frases">{"".join(frases)}</ul>'
                f'<div class="grade tec-grade"><div><h3>Assuntos (casas) mais apontados</h3>{h_c}</div><div><h3>Planetas mais citados</h3>{h_p}</div></div>'
                f'<h3>Senhores do tempo agora</h3><p class="tec-sub">Cada sistema de tempo escolhe um planeta para o período. Quando tradições diferentes escolhem o mesmo, '
                f'ele ganha destaque.</p><ul class="tec-tempo">{h_t}</ul>{base}{matriz}'
                f'<p class="tec-sub">Toque em uma barra para ver quais técnicas apontaram. Verde = tom favorável, cobre = tom de tensão, cinza = neutro. '
                f'"Raro" = mais convergência do que 95% dos mapas de controle.</p></div>')

    def _tec_matriz(self, r):
        m = r["cruzamento"]["matriz"]
        mx = max([v for a in m.values() for v in a.values()] or [1])
        cab = "".join(f"<th>{h}</th>" for h in range(1, 13))
        lin = []
        for num, a in r["areas"].items():
            cel = "".join(f'<td style="--v:{m.get(num, {}).get(h, 0) / mx:.2f}">{m.get(num, {}).get(h, "") or ""}</td>' for h in range(1, 13))
            lin.append(f'<tr><th>{ICONE.get(num, "")} {ESC(a["nome"])}</th>{cel}</tr>')
        return (f'<h3>Matriz área × casa</h3><p class="tec-sub">Quantos testemunhos cada área deu para cada casa. Colunas escuras = várias áreas olhando o mesmo assunto.</p>'
                f'<div class="tec-matriz"><table><tr><th>Área</th>{cab}</tr>{"".join(lin)}</table></div>')

    def _tec_item(self, titulo, texto, tab):
        h = f'<h4>{ESC(titulo)}</h4>' + (f'<p>{texto}</p>' if texto else "")
        if isinstance(tab, dict) and tab.get("html"):
            h += tab["html"]
        elif isinstance(tab, dict) and tab.get("linhas"):
            h += ('<div class="tec-tab"><table><tr>' + "".join(f"<th>{ESC(c)}</th>" for c in tab["cab"]) + "</tr>" +
                  "".join("<tr>" + "".join(f"<td>{ESC(str(v))}</td>" for v in l) + "</tr>" for l in tab["linhas"]) + "</table></div>")
        return f'<div class="tec-item">{h}</div>'

    def _tec_areas(self, r, simples):
        out = []
        for num, a in r["areas"].items():
            itens = "".join(self._tec_item(t, txt, tab) for t, txt, tab in a["itens"])
            aberto = "" if simples else (" open" if num in (2, 5) else "")
            out.append(f'<details class="caixa tec-area"{aberto}><summary><span class="tec-ic">{ICONE.get(num, "")}</span><span><b>{num}. {ESC(a["nome"])}</b>'
                       f'<small>{ESC(a["desc"])}</small></span><span class="tec-cont">{len(a["itens"])} técnicas · {a["n_testemunhos"]} testemunhos</span></summary>'
                       f'{itens}</details>')
        return "".join(out)
