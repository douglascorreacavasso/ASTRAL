# -*- coding: utf-8 -*-
"""ASTRAL · telas do CRUZAMENTO DE MAPAS DO CASAL (06/12/2026): Pontos fortes, Onde atritam, O ano a dois e Combinam?
Misturado na classe Astral (usa self.mapa, self.cfg, self._cx). A conta está em casal_cruzado.py; aqui só a apresentação.
Cores suaves, sem piscar (conforto visual do doug)."""
import datetime
import html

from . import casal_cruzado as CC

ESC = html.escape
VISTAS = [("geral", "Visão geral"), ("fortes", "Pontos fortes"), ("atritos", "Onde atritam"), ("ano", "O ano a dois"), ("combinam", "Combinam?")]
MESES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def _br(iso):
    return datetime.date.fromisoformat(iso).strftime("%d/%m/%Y")


def _o(x):
    return f"{x:.1f}".replace(".", ",")


class CasalTelasMixin:
    def _casal_barra(self, vista, outra_id, estilo, modo_vista):
        oc = (f'<input type="hidden" name="escopo" value="casal"><input type="hidden" name="outra" value="{ESC(outra_id)}">'
              f'<input type="hidden" name="estilo" value="{ESC(estilo)}"><input type="hidden" name="vista" value="{ESC(modo_vista)}">')
        bt = "".join(f'<button name="vista_casal" value="{v}" class="chip-estilo{" on" if v == vista else ""}">{ESC(n)}</button>' for v, n in VISTAS)
        return f'<form class="chips-estilo casal-barra" data-acao="aba" data-aba="resultado">{oc}<span class="aviso">O cruzamento:</span>{bt}</form>'

    # ------------------------------------------------------------------ pontos de cada item
    def _item_html(self, i, atrito=False):
        t = CC.TEMA_NOME[i["tema"]]
        cor = "t-casa" if not atrito else "t-prog"
        extra = f'<p class="aviso">Como lidar: {ESC(i["como_lidar"])}</p>' if atrito and i.get("como_lidar") else ""
        return (f'<div class="caixa quadro-cartao"><h2>{ESC(CC.NOMES[i["a"]])} de {ESC(i["de_a"])} {ESC(i["glifo"])} {ESC(CC.NOMES[i["b"]])} de {ESC(i["de_b"])}</h2>'
                f'<p>{ESC(i["texto"][:1].upper() + i["texto"][1:])}.</p><span class="tag {cor}">{ESC(t)}</span><span class="tag">{ESC(i["nome"])} · orbe {_o(i["orbe"])}° · força {int(i["forca"] * 100)}%</span>{extra}</div>')

    def _tabela_aspectos(self, a):
        linhas = "".join(f'<tr><td>{ESC(CC.NOMES[i["a"]])} de {ESC(i["de_a"])}</td><td>{ESC(i["glifo"])} {ESC(i["nome"])}</td><td>{ESC(CC.NOMES[i["b"]])} de {ESC(i["de_b"])}</td>'
                         f'<td>{_o(i["orbe"])}°</td><td>{ESC(i["rotulo"])}</td><td>{ESC(CC.TEMA_NOME.get(i["tema"], "—") if i["tema"] else "—")}</td></tr>' for i in a["itens"])
        return (f'<details><summary class="aviso">Todos os {len(a["itens"])} aspectos entre os dois mapas</summary><div style="overflow-x:auto"><table><tr><th>De</th><th>Aspecto</th><th>Com</th><th>Orbe</th><th>Tom</th><th>Tema</th></tr>{linhas}</table></div></details>')

    def _barras_temas(self, a):
        h = ""
        for k, t in a["temas"].items():
            h += (f'<div class="barra"><span>{ESC(t["nome"])}</span><span class="trilho"><i style="width:{t["nota"]}%"></i></span><span class="nota">{t["nota"]}</span>'
                  f'<span class="dica">{t["n"]} aspecto(s) entram nesta nota</span></div>')
        return h

    # ------------------------------------------------------------------ as quatro visões
    def _vista_fortes(self, a):
        if not a["fortes"]:
            return self._cx("Pontos fortes", "<p>Nenhum aspecto harmonioso forte entre os dois mapas com os orbes usados. Isso não quer dizer que não haja afinidade: a leitura simbólica só olha estes contatos.</p>")
        cards = "".join(self._item_html(i) for i in a["fortes"])
        return (self._cx("Onde vocês se ajudam", f'<p>Os contatos harmoniosos mais exatos e de mais peso entre o mapa de {ESC(a["A"])} e o de {ESC(a["B"])}. Quanto mais exato o aspecto, mais pesa.</p>')
                + f'<div class="grade">{cards}</div>' + self._cx("Por tema", self._barras_temas(a)) + self._tabela_aspectos(a))

    def _vista_atritos(self, a):
        if not a["atritos"]:
            return self._cx("Onde atritam", "<p>Nenhum aspecto tenso forte entre os dois mapas com os orbes usados.</p>")
        cards = "".join(self._item_html(i, True) for i in a["atritos"])
        return (self._cx("Onde costumam brigar", f'<p>Os contatos tensos mais exatos e de mais peso entre os dois mapas. São pontos de atenção, não sentença: cada um vem com uma sugestão de como conversar sobre ele.</p>')
                + f'<div class="grade">{cards}</div>' + self._tabela_aspectos(a))

    def _vista_combinam(self, a, mA, mB):
        c, dv = a["composto"], a["davison"]["planetas"]
        comp = ", ".join(f'{CC.NOMES[k]} em {v["signo"]}' for k, v in c.items())
        dav = ", ".join(f'{CC.NOMES[k]} em {v["signo"]}' for k, v in dv.items())
        peso_linhas = "".join(f'<tr><td>{ESC(" com ".join(CC.NOMES[x] if x != "asc" else "Ascendente" for x in sorted(par)) if len(par) > 1 else CC.NOMES[next(iter(par))] + " com " + CC.NOMES[next(iter(par))])}</td><td>{ESC(CC.TEMA_NOME[t])}</td><td>{p}</td></tr>'
                              for par, (t, p) in sorted(CC.PESOS.items(), key=lambda kv: (-kv[1][1], CC.TEMA_NOME[kv[1][0]])))
        quadro = (f'<div class="essenciais"><div class="essencial"><small>Nota dos contatos entre os mapas</small><b>{a["geral"]} de 100</b></div>'
                  f'<div class="essencial"><small>Mais afinados em</small><b>{ESC(a["mais_afinado"])}</b></div><div class="essencial"><small>Mais trabalho em</small><b>{ESC(a["mais_trabalho"])}</b></div></div>')
        return (self._cx("Combinam?", f'<p>Pelo cruzamento dos dois mapas: <b>{ESC(a["rotulo"])}</b>.</p>{quadro}'
                         '<p class="aviso">A porcentagem do topo da tela vem do cálculo por áreas da vida (amor, trabalho, dinheiro…); a nota daqui vem dos contatos entre os dois mapas, por tema. São dois resumos diferentes dos mesmos mapas e podem diferir.</p>'
                         '<p class="aviso">Esta é uma leitura simbólica, para conversar. Estudos com milhões de casamentos (Suécia, 1968 a 2001; Inglaterra e País de Gales) não acharam efeito da compatibilidade '
                         'de signos sobre casar ou se separar. O que importa é o que vocês fazem com o que veem aqui.</p>')
                + self._cx("Por tema (50 é o meio)", self._barras_temas(a))
                + self._cx("Mapa composto e céu médio dos dois (Davison)", f'<p><b>Composto</b> (ponto médio de cada planeta): {ESC(comp)}.</p><p><b>Davison</b> (o céu na data e hora médias dos dois nascimentos): {ESC(dav)}.</p>'
                           '<p class="aviso">O composto descreve a relação como um terceiro mapa; o Davison é um céu de verdade, por isso aceita trânsitos (é o que o "ano a dois" usa).</p>')
                + f'<details><summary class="aviso">Como o programa calcula (pesos à vista)</summary><p>contribuição = peso × força do aspecto × tom (+ harmônico, − tenso). A nota do tema é 50 mais o saldo, com limite em 0 e 100. '
                  f'Cada escola de astrologia pesa de um jeito e não há consenso: esta tabela é do programa, é transparente e pode ser ajustada.</p><div style="overflow-x:auto"><table><tr><th>Par</th><th>Tema</th><th>Peso</th></tr>{peso_linhas}</table></div>'
                  '<p class="aviso">Pesquisa feita antes, com fontes, em PESQUISA_SINASTRIA_CASAL_06DEZ.md na pasta do projeto.</p></details>')

    def _svg_ano(self, y):
        W, H, ml, mt, mb = 760, 200, 34, 12, 26
        n = len(y["curva"])
        X = lambda i: ml + (W - ml - 8) * i / max(1, n - 1)
        Y = lambda v: mt + (H - mt - mb) * (1 - (min(80, max(20, v)) - 20) / 60.0)
        base = datetime.date.fromisoformat(y["inicio"])
        idx = lambda iso: (datetime.date.fromisoformat(iso) - base).days
        faixas = ""
        for lista, cor in ((y["bons"], "rgba(156,207,168,.28)"), (y["cuidado"], "rgba(224,160,160,.26)")):
            for w in lista:
                x0, x1 = X(idx(w["de"])), X(idx(w["ate"]))
                faixas += f'<rect x="{x0:.1f}" y="{mt}" width="{max(3, x1 - x0):.1f}" height="{H - mt - mb}" fill="{cor}"/>'
        pts = " ".join(f'{X(i):.1f},{Y(c["nota"]):.1f}' for i, c in enumerate(y["curva"]))
        ticks = ""
        for i, c in enumerate(y["curva"]):
            d = datetime.date.fromisoformat(c["data"])
            if d.day == 1 or i == 0:
                ticks += f'<line x1="{X(i):.1f}" y1="{H - mb}" x2="{X(i):.1f}" y2="{H - mb + 4}" stroke="#b9b2dc"/><text x="{X(i):.1f}" y="{H - 8}" font-size="11" fill="#b9b2dc" text-anchor="middle">{MESES[d.month - 1]}</text>'
        grade = "".join(f'<line x1="{ml}" y1="{Y(v):.1f}" x2="{W - 8}" y2="{Y(v):.1f}" stroke="rgba(255,255,255,.14)" stroke-dasharray="{"4 4" if v == 50 else "1 5"}"/><text x="{ml - 4}" y="{Y(v) + 4:.1f}" font-size="10" fill="#b9b2dc" text-anchor="end">{v}</text>' for v in (30, 50, 70))
        return (f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="nota do casal dia a dia no próximo ano">{faixas}{grade}'
                f'<polyline points="{pts}" fill="none" stroke="#e8d28a" stroke-width="2.2" stroke-linejoin="round"/>{ticks}</svg>')

    def _periodos_html(self, lista, vazio):
        if not lista:
            return f"<p>{ESC(vazio)}</p>"
        h = ""
        for w in lista[:5]:
            motivos = "".join(f'<li>{ESC(m["planeta"])} em {ESC(m["aspecto"].lower())} com {ESC(m["alvo"])} de {ESC(m["de"])} (mais exato em {_br(m["exato"])})</li>' for m in w["motivos"])
            h += (f'<div class="caixa quadro-cartao"><h2>{_br(w["de"])} a {_br(w["ate"])} · {w["dias"]} dias</h2><p>Nota média {_o(w["nota_media"])} de 100.</p><ul>{motivos}</ul></div>')
        return f'<div class="grade">{h}</div>'

    def _vista_ano(self, mA, mB, a, inicio):
        y = CC.ano_a_dois(mA, mB, inicio)
        retros = "".join(f'<li><b>{ESC(k)} retrógrado:</b> ' + (", ".join(f'{_br(p["de"])} a {_br(p["ate"])}' for p in v) or "nenhum período neste ano") + "</li>" for k, v in y["retrogradacoes"].items())
        meses = "".join(f'<div class="barra"><span>{MESES[int(m["mes"][5:]) - 1]}/{m["mes"][:4]}</span><span class="trilho"><i style="width:{max(2, min(100, (m["nota"] - 20) / 60 * 100)):.0f}%"></i></span><span class="nota">{_o(m["nota"])}</span><span class="dica"></span></div>' for m in y["meses"])
        form = (f'<form class="chips-estilo" data-acao="aba" data-aba="resultado"><input type="hidden" name="escopo" value="casal"><input type="hidden" name="vista_casal" value="ano">'
                f'<label>A partir de <input type="date" name="ano_inicio" value="{ESC(y["inicio"])}"></label><button class="bt">Ver este ano</button></form>')
        return (self._cx("O ano a dois", f'<p>Dia a dia, de {_br(y["inicio"])} em diante: os trânsitos de Júpiter, Vênus, Saturno, Marte, Plutão e Urano sobre os planetas pessoais de {ESC(a["A"])}, de {ESC(a["B"])} e do céu médio dos dois (Davison). '
                         f'A curva é a nota do casal (50 é o meio); as faixas verdes são os melhores períodos e as vermelhas pedem cuidado, sempre comparando com o resto deste ano.</p>' + form + self._svg_ano(y))
                + self._cx("Melhores períodos juntos", self._periodos_html(y["bons"], "Neste ano nenhum período se destaca para cima."))
                + self._cx("Períodos que pedem cuidado", self._periodos_html(y["cuidado"], "Neste ano nenhum período se destaca para baixo.")
                           + "<p class='aviso'>Cuidado não é sentença: é um momento em que as conversas difíceis costumam pesar mais. Combinem de antemão o que vão evitar discutir no calor da hora.</p>")
                + self._cx("Mês a mês", meses) + self._cx("Retrogradações do ano", f"<ul>{retros}</ul><p class='aviso'>Tradicionalmente pedem revisar, conversar de novo e não assinar nada às pressas (Mercúrio), repensar o afeto e o dinheiro (Vênus) e adiar o que é impulsivo (Marte).</p>")
                + f'<p class="aviso">{ESC(y["aviso"])}</p>')

    def _casal_vista_html(self, vista, mA, mB, x):
        a = CC.analise(mA, mB, self.cfg["fator_orbe"])
        if vista == "fortes":
            return self._vista_fortes(a)
        if vista == "atritos":
            return self._vista_atritos(a)
        if vista == "combinam":
            return self._vista_combinam(a, mA, mB)
        try:
            inicio = datetime.date.fromisoformat(str(x.get("ano_inicio") or datetime.date.today().isoformat()))
        except ValueError:
            inicio = datetime.date.today()
        return self._vista_ano(mA, mB, a, inicio)
