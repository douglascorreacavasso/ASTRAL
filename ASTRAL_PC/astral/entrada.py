# -*- coding: utf-8 -*-
"""ASTRAL · tela de ENTRADA (modo simples × profissional) e tela de RESULTADO. Claude, 01/12/2026 (infraestrutura).

Pedido do doug (feedback inicial, 01/12): a primeira tela pergunta "modo simples ou profissional?"; depois os campos vêm um por vez, grandes
(nome completo, data, hora, local); no profissional aparecem os opcionais, os preenchidos somem e o Calcular fica sempre à mão. O resultado do
simples é bonito e direcionado; o do profissional tem todos os dados e uma opção "Modos de exibição" com os mesmos estilos do simples.
Segunda rodada (01/12, mesma conversa): o simples ganhou o quadro "O que fazer com isto" e os dois outros modos de saída dentro do fluxo
(um dia específico e nós dois / casal).

Aqui só ficam as telas do servidor. O assistente de campos roda na tela (web\\entrada.js) e entrega tudo ao salvar_pessoa de sempre,
então nenhum cálculo novo foi criado: os dados vêm do mesmo mapa (self.mapa), de calcular_dia e calcular_casal e dos mesmos formatos de saída
(astral.formatos)."""
import datetime
import html

from . import cidades as CID
from . import dados as D
from . import formatos as F

ESC = html.escape

# (código do formato, nome na tela, o que é)
ESTILOS = [
    ("celestial", "Celestial", "mapa celestial com roda nativa e dados calculados"),
    ("celestial_svg", "Celestial SVG", "mapa celestial vetorial editável"),
    ("cartao", "Cartão", "o cartão «Meu Mapa Astral» com pedra, pontos fortes, desafios e conselho"),
    ("resumo", "Resumo", "uma página curta e direta"),
    ("stories", "Stories", "formato vertical para compartilhar"),
    ("roda", "Roda", "só o desenho do mapa"),
    ("frase", "Frase", "uma frase que resume o mapa"),
    ("whatsapp", "WhatsApp", "texto pronto para mandar numa conversa"),
    ("linha_tempo", "Linha do tempo", "o que vem pela frente, em ordem"),
    ("calendario", "Calendário", "os dias importantes do mês"),
    ("a4", "Folha A4", "uma folha para imprimir"),
]
POR_CODIGO = {c: (n, d) for c, n, d in ESTILOS}
# o estilo "Compatibilidade" só faz sentido para duas pessoas
ESTILOS_CASAL = [e for e in ESTILOS if e[0] == "celestial"] + [("compat", "Compatibilidade", "como os dois se encontram, área por área")] + [e for e in ESTILOS if e[0] not in ("calendario", "celestial")]
ESCOPOS = [("natal", "Meu mapa"), ("dia", "Um dia específico"), ("casal", "Nós dois")]


def _lista_estilos(escopo):
    return ESTILOS_CASAL if escopo == "casal" else ESTILOS


class EntradaMixin:
    # ------------------------------------------------------------------ entrada
    def t_entrada(self, p, x):
        """Primeira tela. O assistente é montado por web\\entrada.js dentro de #entrada-fluxo; aqui vêm os dois cartões de modo,
        a lista de cidades (arquivo local do IBGE, sem internet) e os mapas já calculados para abrir de novo.
        Com parceiro=1 o assistente abre direto, para cadastrar a outra pessoa do modo "Nós dois"."""
        cid = "".join(f"<option value='{ESC(k)}'>" for k in CID.nomes_para_lista())
        feitos = "".join(
            f'<li><b>{ESC(q["nome"])}</b> · {q["data"]} {q.get("hora") or "sem hora"} · {ESC(q.get("cidade") or "")} '
            f'<button class="mini" data-acao="abrir_pessoa" data-id="{q["id"]}">abrir</button></li>' for q in self.pessoas())
        mapas = f'<div class="caixa" id="entrada-feitos"><h2>Mapas já calculados</h2><ul>{feitos}</ul></div>' if feitos else ""
        parc = ' data-parceiro="1"' if x.get("parceiro") else ""
        return (
            f'<div id="entrada"{parc}>'
            '<div id="entrada-modo"><div class="entrada-titulo">Como você quer usar o ASTRAL?</div>'
            '<div class="entrada-cartoes">'
            '<button class="entrada-cartao" data-entrada="modo" data-modo="simples"><b>Modo simples</b>'
            '<span>Poucas perguntas e uma resposta bonita e direta, com o que mais importa para você.</span></button>'
            '<button class="entrada-cartao" data-entrada="modo" data-modo="profissional"><b>Modo profissional</b>'
            '<span>Os mesmos dados de entrada com campos opcionais, e na resposta todos os dados do mapa mais as formas de exibição.</span></button>'
            '</div></div>'
            '<div id="entrada-fluxo" hidden></div>'
            f'<datalist id="cidades">{cid}</datalist>'
            '</div>' + ("" if parc else mapas)
            + '<p class="aviso">Os dados ficam só neste computador. Ferramenta de reflexão: não substitui decisões práticas nem orientação médica, jurídica ou financeira.</p>')

    # ------------------------------------------------------------------ exibição
    def _exibir(self, dados, estilo, escopo="natal"):
        """os dados no estilo pedido, no mesmo gerador dos arquivos exportados (astral.formatos)"""
        nomes = dict((c, (n, d)) for c, n, d in _lista_estilos(escopo))
        nomes["tecnico"] = ("Relatório técnico", "todos os dados do cálculo")
        if estilo not in nomes:
            estilo = _lista_estilos(escopo)[0][0]
        ext, c = F.gerar(dados, estilo, self.pesos_frases())
        if isinstance(c, bytes):
            return '<p class="aviso">Este estilo gera um arquivo; use Config. → Exportar.</p>'
        if ext == "html":
            return f'<iframe class="modo-exib" title="{ESC(nomes[estilo][0])}" sandbox="allow-same-origin" srcdoc="{ESC(c)}"></iframe>'
        if ext == "svg":
            return f'<div class="modo-svg">{c}</div>'
        if estilo == "frase":
            return f'<p class="modo-frase">{ESC(c.strip())}</p>'
        return f'<button class="mini copiar-bt" data-acao="copiar">📋 Copiar texto</button><pre class="modo-txt">{ESC(c)}</pre>'

    def _chips_estilo(self, estilo, escopo="natal", extra=None, vista=None):
        """botões de estilo: cada um é um submit do mesmo formulário, que leva os campos escondidos (escopo, dia, outra pessoa...)"""
        oc = "".join(f'<input type="hidden" name="{k}" value="{ESC(str(v))}">' for k, v in dict(extra or {}, escopo=escopo, **({"vista": vista} if vista else {})).items())
        bt = "".join(
            f'<button name="estilo" value="{c}" class="chip-estilo{" on" if c == estilo else ""}" title="{ESC(d)}">{ESC(n)}</button>' for c, n, d in _lista_estilos(escopo))
        return f'<form class="chips-estilo" data-acao="aba" data-aba="resultado">{oc}<span class="aviso">Estilo:</span>{bt}</form>'

    # ------------------------------------------------------------------ quadro "O que fazer com isto"
    @staticmethod
    def _quadro(titulo, cartoes, rodape=""):
        cs = "".join(f'<div class="caixa quadro-cartao"><h2>{ESC(t)}</h2><p>{ESC(txt)}</p></div>' for t, txt in cartoes if txt)
        return (f'<div class="quadro-estrategico"><div class="quadro-titulo">{ESC(titulo)}</div><div class="grade">{cs}</div>'
                + (f'<p class="aviso">{ESC(rodape)}</p>' if rodape else "") + '</div>')

    @staticmethod
    def _txt(B, bid):
        return next((b.get("texto", "") for b in B if b["id"] == bid), "")

    def _quadro_natal(self, m):
        """Quatro cartões: o que usar, o que cuidar, o céu de hoje (um cálculo do dia) e o próximo passo. Tudo vem dos blocos do próprio mapa."""
        B = D.blocos(m)
        hoje = datetime.date.today()
        d = D.calcular_dia(m, hoje.isoformat(), None, fator_orbe=self.cfg["fator_orbe"])
        ces = sorted(d["alvo"]["cestinhos"].items(), key=lambda kv: -kv[1]["nota"])
        agora = ""
        if ces:
            a, b = ces[0], ces[-1]
            agora = f"Hoje favorece {a[0].lower()} ({a[1]['nota']}): {a[1]['dica']} Pede mais cuidado {b[0].lower()} ({b[1]['nota']}): {b[1]['dica']}"
        lua = d["alvo"]["lua"]
        if lua.get("fora_de_curso") or d.get("lua_fora_de_curso", {}).get("vazia_na_hora"):
            agora += " A Lua está fora de curso agora: melhor não começar nada importante neste período."
        return self._quadro("O que fazer com isto", [
            ("Use a seu favor", self._txt(B, "forca")), ("Cuide de", self._txt(B, "lado")),
            (f"No céu de hoje ({hoje:%d/%m})", agora), ("Seu próximo passo", self._txt(B, "conselho"))],
            "Leitura de reflexão: a ordem das prioridades vem das notas do dia sobre o seu mapa e das frases do próprio mapa.")

    def _quadro_dia(self, d, rotulo):
        ces = sorted(d["alvo"]["cestinhos"].items(), key=lambda kv: -kv[1]["nota"])
        a = ces[0] if ces else None
        b = ces[-1] if ces else None
        mh, ph = d.get("melhor_hora"), d.get("pior_hora")
        voc = d.get("lua_fora_de_curso") or {}
        lua = d["alvo"]["lua"]
        return self._quadro(f"O que fazer neste dia ({rotulo})", [
            ("Aproveite", f"{a[0]}: {a[1]['dica']}" if a else ""),
            ("Atenção", f"{b[0]}: {b[1]['dica']}" if b else ""),
            ("Melhor e pior horário", (f"Melhor horário: {mh['hora']} (nota {mh['nota']}). Mais delicado: {ph['hora']} (nota {ph['nota']})." if mh and ph else "")),
            ("Lua", f"{lua['signo']}, {lua['fase'].lower()}: {lua['tema']}." + (f" {voc['texto']}." if voc.get("texto") else ""))],
            "Sem hora informada o horário mostrado é o do dia inteiro; informe a hora para o cálculo ficar mais preciso." if not d.get("hora_informada") else "")

    def _quadro_casal(self, c):
        B = D.blocos(c)
        ar = next((b for b in B if b["id"] == "areas"), None)
        areas = ""
        if ar and ar["itens"]:
            its = sorted(ar["itens"], key=lambda t: -t[1])
            areas = f"Mais afinados em {its[0][0].lower()} ({its[0][1]}); mais trabalho em {its[-1][0].lower()} ({its[-1][1]})."
        return self._quadro("O que fazer com isto (nós dois)", [
            ("O que une vocês", self._txt(B, "forca")), ("O que pede cuidado", self._txt(B, "lado")),
            ("Por área", areas), ("Conselho para o casal", self._txt(B, "conselho"))],
            "Leitura de reflexão sobre a relação; não substitui conversa, terapia ou decisões práticas.")

    # ------------------------------------------------------------------ resultado
    def _cabecalho_resultado(self, B, modo_txt, sem_essenciais=False):
        idn = next(b for b in B if b["tipo"] == "identidade")
        essencial = "" if sem_essenciais else "".join(
            f'<div class="essencial"><small>{ESC(r["rotulo"])}</small><b>{ESC(r["valor"])} {ESC(r.get("glifo", ""))}</b></div>'
            for r in (idn["solar"], idn["lunar"], idn["ascendente"]) if r)
        pedra = next((b for b in B if b["id"] == "pedra"), None)
        if pedra:
            essencial += f'<div class="essencial"><small>Pedra</small><b>{ESC(pedra["itens"]["nome"])}</b></div>'
        return (f'<div class="resultado-cab"><div><div class="entrada-titulo" style="font-size:30px;text-align:left;margin:0">{ESC(idn["nome"])}</div>'
                f'<p class="sub">{ESC(idn["nascimento"])} · {ESC(modo_txt)}</p></div><div class="essenciais">{essencial}</div></div>')

    def _escolha_escopo(self, escopo):
        bt = "".join(f'<button name="escopo" value="{v}" class="chip-estilo{" on" if v == escopo else ""}">{ESC(n)}</button>' for v, n in ESCOPOS)
        return f'<form class="chips-estilo escopo" data-acao="aba" data-aba="resultado"><span class="aviso">Ver:</span>{bt}</form>'

    def _outra_pessoa(self, p, x):
        ps = [q for q in self.pessoas() if q["id"] != p["id"]]
        if x.get("outra"):
            q = next((q for q in ps if q["id"] == x["outra"]), None)
            if q:
                return q, ps
        return (ps[-1] if ps else None), ps

    def _corpo_saida(self, modo, dados, escopo, estilo, vista, extra, avisos):
        """simples: estilos; profissional: abas 'Dados completos' (relatório técnico) e 'Modos de exibição' (os mesmos estilos do simples)"""
        nomes = dict((c, d) for c, _n, d in _lista_estilos(escopo))
        if modo == "simples":
            return self._chips_estilo(estilo, escopo, extra) + f'<p class="aviso">{ESC(nomes.get(estilo, ""))}.</p>' + self._exibir(dados, estilo, escopo) + avisos
        oc = "".join(f'<input type="hidden" name="{k}" value="{ESC(str(v))}">' for k, v in dict(extra, escopo=escopo, estilo=estilo).items())
        sub = "".join(f'<button name="vista" value="{v}" class="chip-estilo{" on" if v == vista else ""}">{ESC(n)}</button>'
                      for v, n in (("dados", "Dados completos"), ("exibicao", "Modos de exibição")))
        troca = f'<form class="chips-estilo" data-acao="aba" data-aba="resultado">{oc}{sub}</form>'
        if vista == "exibicao":
            corpo = (self._chips_estilo(estilo, escopo, extra, vista="exibicao") + f'<p class="aviso">{ESC(nomes.get(estilo, ""))}. Estes são os mesmos estilos do modo simples.</p>'
                     + self._exibir(dados, estilo, escopo))
        else:
            corpo = '<p class="aviso">Relatório técnico completo (posições, aspectos, trânsitos e tabelas) deste cálculo.</p>' + self._exibir(dados, "tecnico", escopo)
        return troca + corpo + avisos

    def _resultado_simples(self, p, x, m, modo="simples"):
        escopo = x.get("escopo") if x.get("escopo") in ("natal", "dia", "casal") else "natal"
        est_ok = [c for c, _n, _d in _lista_estilos(escopo)]
        estilo = x.get("estilo") if x.get("estilo") in est_ok else est_ok[0]
        topo = self._escolha_escopo(escopo)
        vista = x.get("vista") if x.get("vista") in ("dados", "exibicao") else ("exibicao" if escopo == "casal" else "dados")     # o relatório técnico do casal é pesado: só quando pedido
        rot = "modo simples" if modo == "simples" else "modo profissional"
        aviso = ('<p class="aviso">Leitura de reflexão (astrologia não é ciência exata). Quer ver todos os dados? Troque para o modo profissional no botão do topo.</p>' if modo == "simples"
                 else '<p class="aviso">Leitura de reflexão (astrologia não é ciência exata).</p>')
        if escopo == "natal":
            B = D.blocos(m)
            from . import vitrine as V
            return (self._cabecalho_resultado(B, "modo simples", True) + topo + V.hero(m, B, F.roda_svg) + self._quadro_natal(m) + self._chips_estilo(estilo, "natal")
                    + f'<p class="aviso">{ESC(POR_CODIGO[estilo][1])}.</p>' + self._exibir(m, estilo, "natal") + aviso)
        if escopo == "dia":
            hoje = datetime.date.today().isoformat()
            try:
                dia = datetime.date.fromisoformat(str(x.get("dia") or hoje)).isoformat()
            except ValueError:
                dia = hoje
            hora = str(x.get("hora_dia") or "").strip() or None
            if hora:
                try:
                    datetime.datetime.strptime(hora, "%H:%M")
                except ValueError:
                    hora = None
            d = D.calcular_dia(m, dia, hora, fator_orbe=self.cfg["fator_orbe"])
            B = D.blocos(m)
            form = (f'<form class="chips-estilo" data-acao="aba" data-aba="resultado"><input type="hidden" name="escopo" value="dia"><input type="hidden" name="estilo" value="{ESC(estilo)}"><input type="hidden" name="vista" value="{ESC(vista)}">'
                    f'<label>Dia <input type="date" name="dia" value="{ESC(dia)}"></label><label>Hora (opcional) <input type="time" name="hora_dia" value="{ESC(hora or "")}"></label>'
                    '<button class="bt">Ver este dia</button></form>')
            ex = {"dia": dia, "hora_dia": hora or ""}
            return (self._cabecalho_resultado(B, rot + " · um dia") + topo + form + self._quadro_dia(d, datetime.date.fromisoformat(dia).strftime("%d/%m/%Y"))
                    + self._corpo_saida(modo, d, "dia", estilo, vista, ex, aviso))
        q, ps = self._outra_pessoa(p, x)
        if q is None:
            convite = ('<div class="caixa"><h2>Quem é a outra pessoa?</h2><p>Para ver o mapa dos dois, cadastre a outra pessoa com nome, data, hora e cidade. '
                       'Ela precisa saber e concordar.</p><button class="bt" data-acao="parceiro">Cadastrar a outra pessoa</button></div>')
            return self._cabecalho_resultado(D.blocos(m), rot + " · nós dois") + topo + convite + aviso
        c = D.calcular_casal(m, self.mapa(q), self.cfg["fator_orbe"])
        B = D.blocos(c)
        opts = "".join(f'<option value="{ESC(r["id"])}"{" selected" if r["id"] == q["id"] else ""}>{ESC(r["nome"])}</option>' for r in ps)
        escolha = (f'<form class="chips-estilo" data-acao="aba" data-aba="resultado"><input type="hidden" name="escopo" value="casal"><input type="hidden" name="estilo" value="{ESC(estilo)}"><input type="hidden" name="vista" value="{ESC(vista)}">'
                   f'<label>Com quem <select name="outra">{opts}</select></label><button class="mini">Trocar</button>'
                   '<button class="mini" type="button" data-acao="parceiro">Cadastrar outra pessoa</button></form>')
        vista_casal = x.get("vista_casal") if x.get("vista_casal") in ("geral", "fortes", "atritos", "ano", "combinam") else "geral"
        barra = self._casal_barra(vista_casal, q["id"], estilo, vista)
        if vista_casal != "geral":
            return self._cabecalho_resultado(B, rot + " · nós dois") + topo + escolha + barra + self._casal_vista_html(vista_casal, m, self.mapa(q), x) + aviso
        return (self._cabecalho_resultado(B, rot + " · nós dois") + topo + escolha + barra + self._quadro_casal(c)
                + self._corpo_saida(modo, c, "casal", estilo, vista, {"outra": q["id"]}, aviso))

    def t_resultado(self, p, x):
        m = self.mapa(p)
        modo = "profissional" if x.get("modo") == "profissional" else "simples"
        if modo == "simples":
            return self._resultado_simples(p, x, m)
        if x.get("escopo") in ("dia", "casal"):
            return self._resultado_simples(p, x, m, modo="profissional")
        estilo = x.get("estilo") if x.get("estilo") in POR_CODIGO else "celestial"
        vista = x.get("vista") if x.get("vista") in ("dados", "exibicao") else "dados"
        B = D.blocos(m)
        cab = self._cabecalho_resultado(B, "modo profissional") + self._escolha_escopo("natal")
        sub = "".join(
            f'<button name="vista" value="{v}" class="chip-estilo{" on" if v == vista else ""}">{ESC(n)}</button>'
            for v, n in (("dados", "Dados completos"), ("exibicao", "Modos de exibição")))
        troca = f'<form class="chips-estilo" data-acao="aba" data-aba="resultado"><input type="hidden" name="estilo" value="{ESC(estilo)}">{sub}</form>'
        if vista == "exibicao":
            corpo = (self._chips_estilo(estilo, "natal", vista="exibicao") + f'<p class="aviso">{ESC(POR_CODIGO[estilo][1])}. Estes são os mesmos estilos do modo simples.</p>'
                     + self._exibir(m, estilo, "natal"))
        else:
            corpo = (self.t_mapa(p, x) + self.t_aspectos(p, x)
                     + self._cx("Mais dados", '<p>As outras telas (Leitura, Áreas no tempo, Trânsitos, Ano, Tradições, Dia alvo…) estão nas abas acima e usam este mesmo mapa.</p>'))
        return cab + troca + corpo
