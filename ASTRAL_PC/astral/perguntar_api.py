# -*- coding: utf-8 -*-
"""ASTRAL · tela 'Perguntar ao céu' (06/12): pergunta livre + resposta em palavras de leigo. Cola o motor (eletiva) com a tela (perguntar.py)."""
import datetime
import html
from . import cidades as CID, efemerides as E, eletiva as EL, perguntar as P
from .cidades import FUSO_PADRAO, SEM_VERAO

ESC = html.escape


class PerguntarMixin:
    # ------------------------------------------------------------------ local e fuso da pessoa (o céu não muda; o relógio sim)
    def _local_pessoa(self, p):
        loc = CID.localizar(p.get("cidade", "") or "")
        zona = p.get("zona") or (loc or {}).get("zona")
        chave = p.get("cidade_chave")
        lat, lon = float(p["lat"]), float(p["lon"])

        def local(dia, minutos):
            if zona:
                fu = E.fuso_local(zona, dia.year, dia.month, dia.day, minutos / 60.0)[0]
                if fu is not None:
                    return lat, lon, fu
            fu = FUSO_PADRAO.get(chave, E.fuso_brasil(dia.year, dia.month, dia.day, minutos / 60.0, usa_verao=chave not in SEM_VERAO)[0])
            return lat, lon, fu
        return local

    # ------------------------------------------------------------------ a tela
    def _form_perguntar(self, pre):
        hoje = datetime.date.today()
        ex = "".join(f'<button type="button" data-acao="exemplo" data-txt="{ESC(t)}">{ESC(t)}</button>' for t in P.EXEMPLOS)
        chips = ('<label><input type="radio" name="assunto" value="" checked><span>Deixar o ASTRAL entender</span></label>'
                 + "".join(f'<label><input type="radio" name="assunto" value="{o}"><span>{ESC(P.OBJ_ROTULO[o])}</span></label>' for o in EL.OBJETIVOS))
        auto = " data-auto=\"1\"" if pre.get("evento") else ""
        return ('<div class="caixa"><h2>Pergunte ao céu do seu jeito</h2><form data-acao="perguntar"' + auto + '>'
                '<label>Escreva a pergunta como falaria com um amigo. Pode dizer o assunto e a data, ou deixar sem data que eu procuro as melhores.'
                f'<textarea name="pergunta" rows="3" placeholder="Ex.: quando é o melhor momento para eu conhecer alguém novo?">{ESC(pre.get("evento", ""))}</textarea></label>'
                f'<div class="dh-ex">{ex}</div>'
                f'<div class="linha"><div class="chips"><span class="aviso">Assunto:</span>{chips}</div></div>'
                '<details><summary class="aviso">Opcional: procurar só dentro de um período</summary><div class="linha"><label>De <input type="date" name="ini"></label>'
                '<label>até <input type="date" name="fim"></label></div></details>'
                + (f'<input type="hidden" name="dia_form" value="{ESC(pre.get("dia", ""))}"><input type="hidden" name="hora_form" value="{ESC(pre.get("hora", ""))}">' if pre.get("evento") else "")
                + '<div class="linha"><button class="bt">Perguntar ao céu</button></div></form>'
                '<p class="aviso">O ASTRAL lê a sua pergunta, escolhe o assunto, procura os melhores dias no seu mapa e diz, hora a hora, o que fazer. '
                'Leitura de reflexão: não substitui orientação médica, jurídica ou financeira.</p></div>')

    # ------------------------------------------------------------------ a resposta
    def acao_perguntar(self, p, d):
        hoje = datetime.date.today()
        txt = " ".join(str(d.get("pergunta") or "").split())[:400]
        if not txt:
            raise ValueError("Escreva a pergunta (por exemplo: quando é o melhor momento para eu conhecer alguém novo?).")
        forcado = (d.get("assunto") or "").strip() or None
        ent = P.entender(txt, hoje, forcado)
        try:
            if d.get("dia_form") and d["dia_form"] != hoje.isoformat() and ent["dia"] is None:       # a data da tela inicial só vale se o usuário mexeu nela
                ent["dia"] = datetime.date.fromisoformat(d["dia_form"])
                ent["hora"] = ent["hora"] or (d.get("hora_form") or None)
            if d.get("ini") and d.get("fim"):
                ent["dia"], ent["ini"], ent["fim"] = None, datetime.date.fromisoformat(d["ini"]), datetime.date.fromisoformat(d["fim"])
        except ValueError:
            raise ValueError("Data inválida.")
        if ent["objetivo"] is None:
            chips = "".join(f'<label><input type="radio" name="assunto" value="{o}"><span>{ESC(P.OBJ_ROTULO[o])}</span></label>' for o in EL.OBJETIVOS)
            return {"html": P.CSS + self._cx("Sobre qual assunto é a sua pergunta?",
                                             f'<p>Não consegui saber o assunto de “{ESC(txt)}”. Escolha um:</p><form data-acao="perguntar"><input type="hidden" name="pergunta" value="{ESC(txt)}">'
                                             f'<div class="linha"><div class="chips">{chips}</div></div><div class="linha"><button class="bt">Perguntar</button></div></form>')}
        obj, sub = ent["objetivo"], ent["sub"]
        m = self.mapa(p)
        local = self._local_pessoa(p)
        peso = self._pesos_camadas(p["id"], obj)["pesos"]
        if ent["dia"]:
            return {"html": self._resp_dia(p, m, obj, sub, ent, local, peso, txt, hoje)}
        ini, fim = ent["ini"], min(ent["fim"], ent["ini"] + datetime.timedelta(days=366))
        if fim < hoje:
            raise ValueError("Esse período já passou. Pergunte sobre hoje ou o futuro.")
        ini = max(ini, hoje)
        return {"html": self._resp_periodo(p, m, obj, sub, ent, local, peso, txt, ini, fim)}

    def _serie_dia(self, m, obj, dia, local, peso, num=None):
        iso = dia.isoformat()
        serie, cam = [], {}
        for k in range(144):
            lat, lon, fu = local(dia, k * 10)
            r = EL.avaliar(m, obj, iso, k * 10, fu, lat, lon, peso, num)
            serie.append((k * 10, r["nota"]))
            cam[k * 10] = r["camadas"]
        return serie, cam

    def _bloco_dia(self, m, obj, sub, dia, local, peso, marcada=None, titulo="O dia, hora a hora"):
        serie, cam = self._serie_dia(m, obj, dia, local, peso)
        util = [(mi, n) for mi, n in serie if 6 * 60 <= mi <= 23 * 60 + 50]
        mel = max(util, key=lambda x: x[1])[0]
        pio = min(util, key=lambda x: x[1])[0]
        faixas = P.faixas_do_dia(serie)
        corpo = (P.grafico_dia(serie, faixas, marcada, None, mel, pio)
                 + '<h3 style="margin:16px 0 4px;color:var(--ouro);font-weight:500">O que fazer em cada horário</h3>'
                 + P.html_faixas(faixas, dict(serie), obj, sub, camadas_em=lambda mi: cam[min(143 * 10, (mi // 10) * 10)]))
        return self._cx(f"{titulo} — {P._quando(dia)}", corpo), serie, faixas, mel, pio, cam

    def _cards_dias(self, dias_sel, todos, rotulo_k):
        h = '<div class="dh-cards">'
        for x in dias_sel:
            cl = P.classe(x["score"], todos)
            mot = P.motivos(x["camadas"], self._obj_atual, 3)
            h += (f'<div class="dh-card" style="--c:{P.COR[cl]}"><div class="k">{P.ICONE[cl]} {rotulo_k or P.TXT_NIVEL[cl]}</div><div class="d">{P._quando(x["dia"])}</div>'
                  f'<div class="j">Melhor por volta das {P._hhmm(x["min_max"])}</div><ul>' + "".join(f"<li>{ESC(t)}</li>" for _, t in mot) + "</ul></div>")
        return h + "</div>"

    def _resp_periodo(self, p, m, obj, sub, ent, local, peso, txt, ini, fim):
        self._obj_atual = obj
        dias = P.varrer(m, obj, ini, fim, local, peso)
        ordenados = sorted(dias, key=lambda x: -x["score"])
        melhores = P._separados(ordenados, 3)
        piores = P._separados([x for x in reversed(ordenados) if P.classe(x["score"], dias) == "delicado"], 2)
        primeiro = melhores[0]
        n = len(dias)
        rot = ent["rotulo"] or P.OBJ_ROTULO.get(obj, obj)
        cab = (f'<div class="dh-entendi">Você perguntou: <b>“{ESC(txt)}”</b><br>Entendi o assunto como <b>{ESC(rot)}</b>. Procurei em <b>{n} dias</b>, de {ini:%d/%m/%Y} a {fim:%d/%m/%Y}.</div>')
        resp = (f'<div class="dh-resp"><div class="dh-sel">⭐</div><div class="t">O melhor momento é <b>{P._quando(primeiro["dia"])}</b>, '
                f'por volta das <b>{P._hhmm(primeiro["min_max"])}</b>.'
                + (f' Em segundo lugar: <b>{P._quando(melhores[1]["dia"])}</b>' + (f' e <b>{P._quando(melhores[2]["dia"])}</b>' if len(melhores) > 2 else "") + "." if len(melhores) > 1 else "")
                + "</div></div>")
        bloco, serie, faixas, mel, pio, cam = self._bloco_dia(m, obj, sub, primeiro["dia"], local, peso, None, "Como aproveitar o melhor dia, hora a hora")
        h = P.CSS + self._cx("Resposta", cab + resp)
        h += self._cx("Os melhores momentos", self._cards_dias(melhores, dias, "melhor momento"))
        h += self._cx("O período inteiro, dia a dia", P.calendario_html(dias, melhores))
        h += bloco
        if piores:
            h += self._cx("Vá com calma nestes dias", self._cards_dias(piores, dias, "pede cuidado")
                          + '<p class="aviso">Não é proibição: é o momento em que o seu mapa pede mais atenção para esse assunto.</p>')
        h += '<p class="aviso">Leitura de reflexão (astrologia não é ciência exata). Use como apoio para decidir, não como ordem.</p>'
        return h

    def _resp_dia(self, p, m, obj, sub, ent, local, peso, txt, hoje):
        self._obj_atual = obj
        dia = ent["dia"]
        if dia < hoje:
            raise ValueError("Essa data já passou. Pergunte sobre hoje ou uma data futura.")
        ini = max(hoje, dia - datetime.timedelta(days=15))
        fim = dia + datetime.timedelta(days=15)
        dias = P.varrer(m, obj, ini, fim, local, peso)
        x0 = next(x for x in dias if x["dia"] == dia)
        cl = P.classe(x0["score"], dias)
        bloco, serie, faixas, mel, pio, cam = self._bloco_dia(m, obj, sub, dia, local, peso,
                                                              int(ent["hora"][:2]) * 60 + int(ent["hora"][3:]) if ent.get("hora") else None)
        rot = ent["rotulo"] or P.OBJ_ROTULO.get(obj, obj)
        melhores = P._separados([x for x in sorted(dias, key=lambda x: -x["score"]) if x["dia"] != dia], 3)
        rank = 1 + sum(1 for x in dias if x["score"] > x0["score"])
        mot = P.motivos(x0["camadas"], obj, 3)
        cab = (f'<div class="dh-entendi">Você perguntou: <b>“{ESC(txt)}”</b><br>Entendi o assunto como <b>{ESC(rot)}</b> e a data <b>{P._quando(dia)}</b>'
               + (f" às <b>{ent['hora']}</b>" if ent.get("hora") else "") + f". Comparei com os {len(dias)} dias em volta.</div>")
        resp = (f'<div class="dh-resp"><div class="dh-sel">{P.ICONE[cl]}</div><div class="t"><b>{P._quando(dia)}</b> {P.VEREDITO[cl]} para {ESC(rot.lower())}. '
                f'É o <b>{rank}º melhor</b> dia entre {len(dias)}.<br><span style="font-size:19px;color:#e8d28a">{ESC(P.conselho(obj, sub, cl))}</span></div></div>')
        if ent.get("hora"):
            mm = int(ent["hora"][:2]) * 60 + int(ent["hora"][3:])
            f = next((f for f in faixas if f["ini"] <= mm < f["fim"]), None)
            if f:
                resp += (f'<p style="font-size:18px">Às <b>{ent["hora"]}</b> você está numa faixa {P.ICONE[f["nivel"]]} <b>{P.TXT_NIVEL[f["nivel"]]}</b> '
                         f'({P._hhmm(f["ini"])}–{P._hhmm(f["fim"])}). O melhor horário do dia é perto das <b>{P._hhmm(mel)}</b>.</p>')
        por = ("<ul>" + "".join(f'<li>{"✅" if s == "+" else "⚠️"} {ESC(t)}</li>' for s, t in mot) + "</ul>") if mot else '<p class="aviso">Nada pesa muito para esse dia: ele fica no meio do caminho.</p>'
        h = P.CSS + self._cx("Resposta", cab + resp) + self._cx("Por que o céu diz isso", por)
        h += bloco
        if melhores:
            h += self._cx("Se você puder escolher, estas datas por perto são melhores", self._cards_dias(melhores, dias, "melhor momento"))
        h += self._cx("Os dias em volta", P.calendario_html(dias, melhores))
        h += '<p class="aviso">Leitura de reflexão (astrologia não é ciência exata). Use como apoio para decidir, não como ordem.</p>'
        return h
