# -*- coding: utf-8 -*-
"""ASTRAL · lógica das 14 telas (TELAS_V2/NAVEGACAO.md). Cada tela devolve um fragmento HTML; o navegador só o coloca na janela.
Dados guardados em PROGRAMA\\DADOS (pessoas, sugestões, retornos, pesos, configurações). Nada vai para a internet."""
import datetime
import hashlib
import html
import json
import os
import random
import re
import time
from . import dados as D, efemerides as E, formatos as F, textos as T, tradicoes as TR, eletiva as EL, previsao as PV
from .cidades import CIDADES, FUSO_PADRAO, SEM_VERAO
from . import cidades as CID

try:
    from .uso_do_grafo import UsoDoGrafo
except ImportError:          # versão do navegador, que não traz o sqlite3: segue sem o grafo
    UsoDoGrafo = None

ESC = html.escape
DIAS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]
MIN_RETORNOS = 20
CONTROLE = ["Você vai sentir que já conhecia alguém no lugar.", "Alguém vai lhe dizer algo que o faz pensar.", "Você vai achar que o tempo passou mais rápido ou mais devagar.",
            "Uma pessoa próxima vai querer falar com você sobre um assunto antigo.", "Vai surgir uma pequena surpresa durante o dia.",
            "Você vai lembrar de algo que tinha esquecido."]
FRASE = {
    "Hora planetária": lambda o, e: f"O horário cai na hora de {o.split()[0]}: " + ("favorece o objetivo." if e > 0 else "pede mais cuidado." if e < 0 else "neutro."),
    "Lua do momento": lambda o, e: ("A Lua do momento ajuda: conversas e começos fluem." if e > 0 else "A Lua do momento aperta: chegue com margem e evite começar às pressas." if e < 0 else "A Lua do momento fica neutra."),
    "Trânsito pessoal": lambda o, e: ("Há um trânsito lento a seu favor no seu mapa: " if e > 0 else "Há um trânsito lento exigente no seu mapa: ") + o + ".",
    "Mercúrio pós-retrógrado": lambda o, e: "Algum detalhe combinado vai precisar ser confirmado por escrito.",
    "Fase da Lua": lambda o, e: "A fase da Lua favorece começar." if e > 0 else "A fase da Lua pede revisar mais do que começar.",
    "Numerologia": lambda o, e: "O dia pessoal pede método: " + o + ".",
}


def _agora():
    return datetime.datetime.now().isoformat(timespec="seconds")


def _grafico_10min(serie, marcada_min, r, ctrl):
    """V5 (21/11): SVG da nota do dia inteiro de 10 em 10 min (tela 08 do desenho), com faixa melhor, hora marcada e horário de controle."""
    L, A, ml, mb = 860, 220, 40, 26
    ns = [n for _, n in serie]
    lo, hi = min(ns + [0.45]) - 0.02, max(ns + [0.55]) + 0.02
    X = lambda m: ml + (L - ml - 8) * m / 1440.0
    Y = lambda n: 8 + (A - mb - 8) * (1 - (n - lo) / (hi - lo))
    pts = " ".join(f"{X(m):.1f},{Y(n):.1f}" for m, n in serie)
    a, b = [int(x[:2]) * 60 + int(x[3:5]) for x in (r["faixa"].split("–") + [r["faixa"]])[:2]]
    eixo = "".join(f'<line x1="{X(h * 60):.1f}" y1="8" x2="{X(h * 60):.1f}" y2="{A - mb}" stroke="#ffffff14"/><text x="{X(h * 60):.1f}" y="{A - 8}" fill="#b9b2dc" font-size="11" text-anchor="middle">{h:02d}h</text>'
                   for h in range(0, 25, 3))
    meio = f'<line x1="{ml}" y1="{Y(0.5):.1f}" x2="{L - 8}" y2="{Y(0.5):.1f}" stroke="#ffffff30" stroke-dasharray="2 4"/><text x="4" y="{Y(0.5) + 4:.1f}" fill="#b9b2dc" font-size="11">0,50</text>'
    cm = ctrl.get("hora")
    ctrl_svg = (f'<line x1="{X(int(cm[:2]) * 60 + int(cm[3:])):.1f}" y1="8" x2="{X(int(cm[:2]) * 60 + int(cm[3:])):.1f}" y2="{A - mb}" stroke="#c9b8f2" stroke-dasharray="5 4"/>' if cm else "")
    return (f'<svg viewBox="0 0 {L} {A}" width="100%" role="img" aria-label="nota do dia de 10 em 10 minutos">'
            f'<rect x="{X(a):.1f}" y="8" width="{max(2.0, X(b) - X(a)):.1f}" height="{A - mb - 8}" fill="#eab30826"/>{eixo}{meio}'
            f'<polyline points="{pts}" fill="none" stroke="#fde68a" stroke-width="2"/>'
            f'<line x1="{X(marcada_min):.1f}" y1="8" x2="{X(marcada_min):.1f}" y2="{A - mb}" stroke="#ffffff" stroke-width="1.5"/>{ctrl_svg}</svg>')


from .aulas_api import AulasMixin  # noqa: E402
from .entrada import EntradaMixin  # noqa: E402
from .casal_telas import CasalTelasMixin  # noqa: E402
from .perguntar_api import PerguntarMixin  # noqa: E402
from .tecnicas_api import TecnicasMixin  # noqa: E402  (07/12: 13 áreas + cruzamento)

class Armazem:
    def __init__(self, pasta):
        self.pasta = pasta
        os.makedirs(pasta, exist_ok=True)

    def ler(self, nome, padrao):
        # V5 (21/11, varredor do SUTIL): o erro era engolido sem aviso. Agora fica anotado em self.problemas (a barra de situação mostra)
        self.problemas = getattr(self, "problemas", [])
        for c in (os.path.join(self.pasta, nome), os.path.join(self.pasta, nome) + ".bak"):
            if not os.path.exists(c):
                continue
            try:
                with open(c, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                self.problemas.append(f"{os.path.basename(c)} não pôde ser lido ({type(e).__name__}); tentei a cópia")
        return padrao

    def gravar(self, nome, valor):
        c = os.path.join(self.pasta, nome)
        tmp = c + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(valor, f, ensure_ascii=False, indent=1)
            f.flush()
            os.fsync(f.fileno())
        if os.path.exists(c):
            # V5 (21/11): se o arquivo atual estiver estragado, ele NÃO substitui a cópia boa (.bak); fica guardado à parte
            try:
                with open(c, "r", encoding="utf-8") as f:
                    json.load(f)
                os.replace(c, c + ".bak")
            except Exception:
                os.replace(c, c + ".estragado")
        os.replace(tmp, c)


class Astral(PerguntarMixin, AulasMixin, EntradaMixin, CasalTelasMixin, TecnicasMixin):
    publico = False          # True só na versão do GitHub/celular (api_web.py): sem grafo à vista, sem agenda CMP 19

    def __init__(self, pasta_dados, gep=None):
        self.a = Armazem(pasta_dados)
        self.gep = gep
        self.uso = UsoDoGrafo(os.path.join(pasta_dados, "grafo-aprendizado.sqlite"), "ASTRAL") if UsoDoGrafo and not self.publico else None
        self._cache = {}
        # V5 (21/11): só cria pessoas.json se ele NÃO existe. Antes, um arquivo estragado (e sem .bak) era trocado por uma lista vazia
        if not os.path.exists(os.path.join(pasta_dados, "pessoas.json")) and not os.path.exists(os.path.join(pasta_dados, "pessoas.json.bak")):
            self.a.gravar("pessoas.json", [])
        self.cfg = dict({"casas": "placidus", "particulas": True, "aspectos_menores": True, "nomes": False, "fator_orbe": 1.0}, **self.a.ler("config.json", {}))

    # ------------------------------------------------------------------ pessoas
    def pessoas(self):
        return self.a.ler("pessoas.json", [])

    def pessoa(self, pid):
        ps = self.pessoas()
        if pid:
            for p in ps:
                if p["id"] == pid:
                    return p
        return ps[0] if ps else None

    def _para_motor(self, p):
        m = {"nome": p["nome"], "data": p["data"], "hora": p.get("hora") or None, "lat": p["lat"], "lon": p["lon"], "cidade": p.get("cidade"),
             "sangue": p.get("sangue") or None, "foto": p.get("foto") or None, "nome_registro": p.get("nome_registro") or None, "sexo": p.get("sexo") or None}
        if p.get("zona"):                      # V2 (19/11): zona da cidade (tabela local da tzdb) decide fuso e horário de verão
            m["zona"] = p["zona"]
        elif p.get("fuso") is not None:
            m["fuso"] = p["fuso"]
        elif p.get("cidade_chave") in SEM_VERAO:
            m["verao"] = False
        return m

    def mapa(self, p):
        chave = (p["id"], self.cfg["casas"], self.cfg["fator_orbe"], p["data"], p.get("hora"), p["lat"], p["lon"], p.get("nome_registro"))
        if chave not in self._cache:
            self._cache = {chave: D.calcular_mapa(self._para_motor(p), self.cfg["casas"], self.cfg["fator_orbe"])}
        return self._cache[chave]

    @staticmethod
    def _limpo(valor, rotulo, maximo):
        """bancada de ataque (01/12): campo de texto precisa ser texto, sem caracteres de controle e com tamanho limitado"""
        if valor is None:
            valor = ""
        if not isinstance(valor, str):
            raise ValueError(f"{rotulo} inválido.")
        valor = re.sub(r"[\x00-\x1f\x7f]", " ", valor).strip()
        if len(valor) > maximo:
            raise ValueError(f"{rotulo} longo demais (no máximo {maximo} caracteres).")
        return valor

    def salvar_pessoa(self, d):
        d = dict(d)
        for campo, rot, mx in (("nome", "Nome", 120), ("nome_registro", "Nome de registro", 200), ("cidade", "Cidade", 120), ("sangue", "Tipo sanguíneo", 5), ("hora", "Hora", 5),
                               ("data", "Data", 10), ("sexo", "Sexo", 1), ("confianca", "Confiança", 10), ("relacao", "Relação", 10)):
            if campo in d:
                d[campo] = self._limpo(d[campo], rot, mx)
        nome = str(d.get("nome", "")).strip()
        if not nome:
            raise ValueError("Faltou o nome.")
        try:
            datetime.date.fromisoformat(d.get("data", ""))
        except Exception:
            raise ValueError("Data inválida (use AAAA-MM-DD).")
        hora = (d.get("hora") or "").strip() or None
        if hora:
            try:
                datetime.datetime.strptime(hora, "%H:%M")
            except Exception:
                raise ValueError("Hora inválida (use HH:MM).")
        conf = d.get("confianca", "exata")
        if conf == "nao_sei":
            hora = None
        rel = d.get("relacao", "propria")
        if rel == "terceira" and not d.get("consentiu"):
            raise ValueError('Para outra pessoa, marque "Esta pessoa sabe e concordou".')
        chave = str(d.get("cidade", "")).strip().lower()
        loc = CID.localizar(d.get("cidade", ""))          # V2 (19/11): 5.570 municípios do IBGE, arquivo local
        if CID.exigir_estado(loc) and not (d.get("lat") and d.get("lon")):
            raise ValueError(CID.exigir_estado(loc))
        achou = None if loc else next((k for k in CIDADES if chave.startswith(k)), None)
        if loc:
            lat, lon = loc["lat"], loc["lon"]
        elif achou:
            lat, lon = CIDADES[achou]
        else:
            try:
                lat, lon = float(d["lat"]), float(d["lon"])
            except Exception:
                raise ValueError("Cidade fora da lista: informe latitude e longitude (graus decimais; sul e oeste negativos).")
            if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                raise ValueError("Latitude/longitude fora do limite.")
        p = {"id": d.get("id") or "P" + hashlib.sha1(f"{nome}{time.time()}".encode()).hexdigest()[:8], "nome": nome, "data": d["data"], "hora": hora, "confianca": conf,
             "cidade": (achou or chave).title(), "cidade_chave": achou, "lat": lat, "lon": lon, "sexo": d.get("sexo") or "", "sangue": (d.get("sangue") or "").strip(),
             "relacao": rel, "consentiu": bool(d.get("consentiu")) or rel != "terceira", "criado": _agora(),
             "nome_registro": str(d.get("nome_registro") or "").strip()}   # desenho, tela 02: nome completo de registro, só para a numerologia
        if loc:
            p["cidade"], p["zona"] = loc["rotulo"], loc["zona"]
        elif achou in FUSO_PADRAO:
            p["fuso"] = FUSO_PADRAO[achou]
        ps = [x for x in self.pessoas() if x["id"] != p["id"]] + [p]
        self.a.gravar("pessoas.json", ps)
        return p

    def apagar_pessoa(self, pid):
        ps = self.pessoas()
        alvo = next((x for x in ps if x["id"] == pid), None)
        if not alvo:
            raise ValueError("Pessoa não encontrada.")
        cod = "anon-" + hashlib.sha1(pid.encode()).hexdigest()[:6]
        self.a.gravar("pessoas.json", [x for x in ps if x["id"] != pid])
        self.a.gravar("diario_v33.json", [r for r in self.a.ler("diario_v33.json", []) if r.get("pessoa") != pid])
        sug = self.a.ler("sugestoes.json", [])
        for s in sug:
            if s["pessoa"] == pid:
                s["pessoa"], s["pessoa_nome"] = cod, None
                s["evento"] = "(apagado)"
        self.a.gravar("sugestoes.json", sug)
        return cod

    # ------------------------------------------------------------------ telas
    def aba(self, nome, pid=None, extra=None):
        extra = extra or {}
        p = self.pessoa(pid)
        if not hasattr(self, "t_" + nome):
            raise ValueError("tela desconhecida: " + nome)
        livre = nome in ("pessoas", "config", "ajuda", "coisas", "entrada")
        if p is None and not livre:
            nome, extra = "pessoas", {}
        quem = f"{p['nome']} · {p['data']} {p.get('hora') or 'sem hora'} · {p.get('cidade') or ''}" if p else "ainda sem mapa calculado (escolha o modo na primeira tela)"
        return {"html": getattr(self, "t_" + nome)(p, extra), "pessoa": p["id"] if p else None, "pessoa_nome": quem, "status": self._status()}

    def _status(self):
        """Barra de status do desenho (tela 01): sistema, modo de cálculo, tzdata, cidades, grafo e pesos."""
        vc = E.versao_calculo()
        if self.publico:      # versão do celular: nada de grafo, aprendizado ou caminhos do PC à mostra
            return ('<span>Versão aberta · seus dados ficam só com você (neste navegador ou na pasta DADOS do PC)</span><span class="ok">✓ efemérides próprias (VSOP87D/Meeus), conferidas com a Swiss Ephemeris</span>'
                    f'<span>tzdata {ESC(vc["tzdata"])}</span><span>cidades: base local ({len(CID.base())})</span>')
        sug = len(self.a.ler("sugestoes.json", []))
        return (f'<span>{ESC(self.cfg["casas"].capitalize())} · Tropical · nó verdadeiro</span><span class="ok">✓ efemérides próprias (VSOP87D/Meeus), '
                f'conferidas com a Swiss Ephemeris</span><span>tzdata {ESC(vc["tzdata"])}</span><span>cidades: base local ({len(CID.base())}), sem internet</span>'
                f'<span>sugestões gravadas: {sug}</span><span>pesos parados até {MIN_RETORNOS} retornos</span>'
                + "".join(f'<span class="ruim">⚠ {ESC(x)}</span>' for x in dict.fromkeys(getattr(self.a, "problemas", []))))

    def _cx(self, titulo, corpo, cls=""):
        return f'<div class="caixa {cls}"><h2>{ESC(titulo)}</h2>{corpo}</div>'

    def t_inicio(self, p, x):
        """V3 (20/11): Início como na tela 01 do desenho — saudação, pergunta com objetivo em botões, 'o céu de hoje' em cartões com a
        camada marcada (técnica e casa), pessoas e retornos à esquerda; roda natal + céu de hoje, Lua hoje e conferência à direita."""
        m = self.mapa(p)
        agora = datetime.datetime.now()
        hoje = agora.date()
        d = D.calcular_dia(m, hoje.isoformat(), agora.strftime("%H:%M"), fator_orbe=self.cfg["fator_orbe"])
        A = d["alvo"]
        sig = E.SIGNOS
        saud = "Bom dia" if 5 <= agora.hour < 12 else "Boa tarde" if agora.hour < 18 else "Boa noite"
        cab = (f'<p class="sub">{DIAS[hoje.weekday()].capitalize()}, {hoje:%d/%m/%Y} · {agora:%H:%M} · {d["fase_lua"]["nome"]} em {sig[d["lua_signo"]][0]}</p>'
               f'<div class="saud">{saud}. O que você quer saber do céu?</div>')
        chips = "".join(f'<label><input type="radio" name="objetivo" value="{o}"{" checked" if i == 0 else ""}><span>{o}</span></label>' for i, o in enumerate(EL.OBJETIVOS))
        form = ('<div class="caixa"><form data-acao="ir_dia_hora"><label>Pergunta ou compromisso (a resposta vem primeiro; o mapa técnico fica em "ver detalhes")'
                '<textarea name="evento" rows="2" placeholder="Ex.: tenho entrevista de emprego quinta às 17h em Campinas. Que horário é melhor para chegar?"></textarea></label>'
                f'<div class="linha"><div class="chips"><span class="aviso">Objetivo:</span>{chips}</div></div>'
                f'<div class="linha"><label>Data <input type="date" name="dia" value="{hoje}"></label><label>Hora <input type="time" name="hora" value="17:00"></label>'
                '<button class="bt">Perguntar ao céu</button></div></form></div>')
        cards = ""
        for area, c in sorted(A["cestinhos"].items(), key=lambda kv: -kv[1]["nota"])[:3]:
            x0 = c["itens"][0] if c["itens"] else None
            tags = (f'<span class="tag {"t-tran" if x0["tecnica"] == "trânsito" else "t-prog"}">{ESC(x0["tecnica"])}</span>'
                    + (f'<span class="tag t-casa">casa {x0["casa_natal"]}</span>' if x0.get("casa_natal") else "")) if x0 else ""
            frase = (f"<b>{ESC(D.item_txt(x0, curto=True))}</b>. " if x0 else "")
            cards += f'<div class="caixa"><h2>{ESC(area)} · {c["faixa"]}</h2><p>{frase}{ESC(c["dica"])}</p>{tags}</div>'
        ps = "".join(f'<li><b>{ESC(q["nome"])}</b> · {q["relacao"]} <button class="mini" data-acao="abrir_pessoa" data-id="{q["id"]}">abrir</button></li>' for q in self.pessoas())
        pend = self._pendentes()
        pend_h = "".join(f'<li>{ESC(s["evento"] or s["objetivo"])} · {s["dia"]} {s["hora"]} (sugestão {s["id"]}) <button class="mini" data-acao="aba" data-aba="retorno">responder</button></li>' for s in pend[:3]) or "<li>Nenhum retorno pendente.</li>"
        L = A["lua"]
        lua = self._cx("Lua hoje", f"<p>{ESC(L['grau'])} {ESC(L['signo'])} · {ESC(L['fase'])} ({ESC(L['tema'])}). " + ("<b>Fora de curso agora.</b> " if L["fora_de_curso"] else "")
                       + f"Próxima Lua fora de curso: {ESC(L['voc_texto'])}.</p>")
        vc = E.versao_calculo()
        conf = self._cx("Conferência ao abrir", '<ul><li>Efemérides próprias (VSOP87D/Meeus), conferidas com a Swiss Ephemeris</li><li>Gabarito: ' + self._gabarito_txt()
                        + f'</li><li>tzdata {ESC(vc["tzdata"])} · 52 datas de horário de verão conferidas</li><li>Cidades: base local, sem internet</li><li>Fila de cálculo: 1 por vez</li></ul>')
        esq = (form + f'<h2 class="saud" style="font-size:22px;color:var(--ouro)">O céu de hoje para {ESC(p["nome"])}</h2><div class="grade">{cards}</div>'
               f'<div class="grade" style="margin-top:14px">{self._cx("Pessoas", "<ul>" + ps + "</ul>")}{self._cx("Retornos pendentes", "<ul>" + pend_h + "</ul>")}</div>')
        dir_ = (self._cx("Natal + céu de hoje", f'<div class="roda">{F.roda_svg(d, 360)}</div><p class="aviso">anel de fora: céu de hoje · dentro: natal</p>') + lua + conf)
        return (cab + f'<div class="inicio"><div>{esq}</div><div>{dir_}</div></div>'
                + '<p class="aviso">Ferramenta de reflexão. Não substitui decisões práticas nem orientação médica, jurídica ou financeira.</p>')

    def _t_inicio_v1(self, p, x):
        m = self.mapa(p)
        hoje = datetime.date.today()
        d = D.calcular_dia(m, hoje.isoformat(), datetime.datetime.now().strftime("%H:%M"), fator_orbe=self.cfg["fator_orbe"])
        sig = E.SIGNOS
        cab = f'<p class="sub">{DIAS[hoje.weekday()].capitalize()}, {hoje:%d/%m/%Y} · {d["fase_lua"]["nome"]} · Lua em {sig[d["lua_signo"]][0]}</p>'
        form = ('<div class="caixa"><h2>O que você quer saber do céu?</h2><form data-acao="ir_dia_hora"><textarea name="evento" rows="2" placeholder="Ex.: entrevista de emprego quinta às 17h em Campinas"></textarea>'
                '<div class="linha"><label>Objetivo <select name="objetivo">' + "".join(f"<option>{o}</option>" for o in EL.OBJETIVOS) + '</select></label>'
                f'<label>Data <input type="date" name="dia" value="{hoje}"></label><label>Hora <input type="time" name="hora" value="12:00"></label>'
                '<button class="bt">Perguntar ao céu</button></div></form></div>')
        cards = ""
        ordem = sorted(d["areas"].items(), key=lambda kv: -kv[1]["nota"])
        for k, v in ordem[:2] + ordem[-1:]:
            cards += f'<div class="caixa"><h2>{ESC(k)} · {v["faixa"]}</h2><p>{ESC(v["dica"])}</p><p class="aviso">{ESC("; ".join(v["porque"]) or "clima geral do dia")}</p></div>'
        ps = "".join(f'<li><b>{ESC(q["nome"])}</b> · {q["relacao"]} <button class="mini" data-acao="abrir_pessoa" data-id="{q["id"]}">abrir</button></li>' for q in self.pessoas())
        pend = self._pendentes()
        pend_h = "".join(f'<li>{ESC(s["evento"] or s["objetivo"])} · {s["dia"]} {s["hora"]} (sugestão {s["id"]}) <button class="mini" data-acao="aba" data-aba="retorno">responder</button></li>' for s in pend[:3]) or "<li>Nenhum retorno pendente.</li>"
        tw = f'<div class="roda">{F.roda_svg(d, 420)}</div>'
        vc = E.versao_calculo()
        conf = ('<div class="caixa"><h2>Conferência ao abrir</h2><ul><li>Efemérides: ' + ESC(vc["efemerides"]) + ' · conferido com a Swiss Ephemeris: até 0,002° nos planetas e 0,004° na Lua</li>'
                '<li>Gabarito: ' + self._gabarito_txt() + f'</li><li>Fusos: tzdata {ESC(vc["tzdata"])} (horário de verão 1931–2019, arquivo local)</li>'
                f'<li>Cidades: {len(CID.base())} da base local (IBGE), sem internet</li><li>Placidus · tropical · nó verdadeiro · Lilith média</li><li>Fila de cálculo: 1 por vez</li></ul></div>')
        return (cab + form + '<div class="grade">' + cards + '</div><div class="grade"><div class="caixa"><h2>Pessoas</h2><ul>' + ps + '</ul></div>'
                f'<div class="caixa"><h2>Retornos pendentes</h2><ul>{pend_h}</ul></div></div>' + tw + conf
                + '<p class="aviso">Ferramenta de reflexão. Não substitui decisões práticas nem orientação médica, jurídica ou financeira.</p>')

    def _gabarito_txt(self):
        if "gab" not in self._cache:
            from . import criticos as C
            n, ok, det = C.c_gabarito()
            self._cache["gab"] = ("✓ posições conferidas com o gabarito" if ok else "✗ " + det)
        return self._cache["gab"]

    def _fuso_txt(self, q):
        """'Fuso histórico desta data' (desenho, tela 02)."""
        if not q.get("hora"):
            return "sem hora: fuso não se aplica às casas"
        if q.get("fuso") is not None and not q.get("zona"):
            return f"fuso fixo informado: UTC {q['fuso']:+g}"
        a, m, d = [int(v) for v in q["data"].split("-")]
        hh, mm = [int(v) for v in q["hora"].split(":")]
        return E.fuso_historico_texto(q.get("zona") or "America/Sao_Paulo", a, m, d, hh + mm / 60.0)

    def t_pessoas(self, p, x):
        ps = self.pessoas()
        tab = "".join(f'<tr><td>{ESC(q["nome"])}</td><td>{q["data"]} {q.get("hora") or "sem hora"}</td><td>{ESC(q.get("cidade") or "")}'
                      f'<br><span class="aviso">{ESC(self._fuso_txt(q))}</span></td><td>{q["relacao"]}</td>'
                      f'<td><button class="mini" data-acao="abrir_pessoa" data-id="{q["id"]}">abrir</button> <button class="mini" data-acao="apagar_pessoa" data-id="{q["id"]}">apagar</button></td></tr>' for q in ps)
        cid = "".join(f"<option value='{ESC(k)}'>" for k in CID.nomes_para_lista())
        form = (f'<div class="caixa"><h2>Nova pessoa</h2><form data-acao="salvar_pessoa"><div class="linha"><label>Apelido <input name="nome" required></label>'
                '<label>Nome completo de registro (só para a numerologia, opcional) <input name="nome_registro" size="30"></label><label>Nascimento <input type="date" name="data" required></label>'
                '<label>Hora <input type="time" name="hora"></label><label>Confiança na hora <select name="confianca"><option value="exata">exata</option><option value="15">±15 min</option><option value="60">±1 h</option>'
                '<option value="nao_sei">não sei (mapa sem casas e sem ascendente)</option></select></label></div>'
                f'<div class="linha"><label>Cidade <input name="cidade" list="cidades" placeholder="digite e escolha"><datalist id="cidades">{cid}</datalist></label><label>ou latitude <input name="lat" size="8"></label>'
                '<label>longitude <input name="lon" size="8"></label><label>Sexo (só Feng Shui) <select name="sexo"><option value="">–</option><option value="F">feminino</option><option value="M">masculino</option></select></label>'
                '<label>Tipo sanguíneo (opcional) <input name="sangue" size="4"></label></div><div class="linha"><label>Relação <select name="relacao"><option value="propria">própria</option><option value="terceira">outra pessoa</option><option value="coisa">coisa ou evento</option></select></label>'
                '<label><input type="checkbox" name="consentiu"> Esta pessoa sabe e concordou</label><button class="bt">Calcular mapa</button></div></form></div>')
        return form + self._cx("Pessoas cadastradas", f"<table><tr><th>Nome</th><th>Nascimento</th><th>Cidade</th><th>Relação</th><th></th></tr>{tab}</table>"
                               '<p class="aviso">Os dados ficam só neste computador (pasta DADOS do programa). Apagar uma pessoa remove o perfil; os retornos ficam só com um código.</p>')

    def t_mapa(self, p, x):
        m = self.mapa(p)
        bl = D.blocos(m)
        pos = next(b for b in bl if b["id"] == "posicoes")
        el = next(b for b in bl if b["id"] == "elementos")
        casas = next((b for b in bl if b["id"] == "casas"), None)
        nomes = x.get("nomes", self.cfg["nomes"])
        return (f'<div class="roda">{F.roda_svg(m, 620, nomes=bool(nomes))}</div>' + F._bloco_html(pos, True) + F._bloco_html(el) + (F._bloco_html(casas, True) if casas else "")
                + F._bloco_html(next(b for b in bl if b["id"] == "avisos"), True))

    def t_aspectos(self, p, x):
        m = self.mapa(p)
        cfg = PV.configuracoes(m)
        ch = self._cx("Configurações detectadas", ("<table><tr><th>Figura</th><th>Pontos</th><th>Significado</th></tr>" + "".join(f"<tr><td>{ESC(a)}</td><td>{ESC(b)}</td><td>{ESC(c)}</td></tr>" for a, b, c in cfg) + "</table>") if cfg else "<p>Nenhuma figura (T-quadrado, grande trígono, stellium, Yod) neste mapa.</p>")
        return F.fmt_matriz(m)[1].split('<div class="cartao">', 1)[1].rsplit("</div></body>", 1)[0] + ch + F._bloco_html(next(b for b in D.blocos(m) if b["id"] == "aspectos"), True)

    def t_leitura(self, p, x):
        m = self.mapa(p)
        ap = self.pesos_frases()
        bl = D.blocos(m, ap)
        saida = ""
        for b in bl:
            if b["tipo"] in ("paragrafo", "lista", "quadro") and b["id"] not in ("rodape",):
                h = F._bloco_html(b, True)
                if b["tipo"] == "lista":
                    h = h.replace("<li data-fid=", '<li data-fid=')  # cada frase tem id; botões abaixo
                    for fid, tx in b["itens"]:
                        h = h.replace(f'<li data-fid="{ESC(fid)}">{ESC(tx)}</li>',
                                      f'<li data-fid="{ESC(fid)}">{ESC(tx)} <span class="fb"><button class="mini" data-acao="frase" data-fid="{ESC(fid)}" data-bom="1">faz sentido</button><button class="mini" data-acao="frase" data-fid="{ESC(fid)}" data-bom="0">não</button></span></li>')
                saida += h
        pts = ""
        for pt in PV.leitura_pontos(m):
            li = "".join(f'<li data-fid="{ESC(c)}"><span class="aviso">[{ESC(c)}]</span> {ESC(t)} <span class="fb"><button class="mini" data-acao="frase" data-fid="{ESC(c)}" data-bom="1">faz sentido</button><button class="mini" data-acao="frase" data-fid="{ESC(c)}" data-bom="0">não</button></span></li>' for c, t in pt["itens"])
            pts += f'<div class="caixa"><h2>{ESC(pt["ponto"])} <span class="aviso">camada: {ESC(pt["camada"])}</span></h2><ul>{li}</ul></div>'
        return (self._cx("Leitura por ponto", '<p class="aviso">Cada frase tem um código B-xxxx e é montada por regra (ponto × signo, ponto × casa, aspecto × par). Sem modelo de linguagem. Pontos sem frase aparecem como "ainda sem texto".</p>') + pts
                + '<div class="grade">' + saida + "</div>" + '<p class="aviso">Cada resposta muda só o peso daquela frase e a ordem das listas. Nada é apagado.</p>')

    def pesos_frases(self):
        return self.a.ler("pesos_frases.json", {})

    def acao_frase(self, fid, bom):
        w = self.pesos_frases()
        w[fid] = max(0.1, min(3.0, w.get(fid, 1.0) + (0.25 if bom else -0.25)))
        self.a.gravar("pesos_frases.json", w)
        self._aprender("frase:" + fid, bom, "leitura", "serviu" if bom else "nao_serviu")
        self._gep({"acao": "episodio", "nos": [{"nome": "frase_" + fid.replace(":", "_"), "texto": f"frase {fid}", "tipo": "padrao", "camada": "frases"}], "entrada": f"frase {fid} {'sim' if bom else 'não'}", "origem": "douglas_feedback"})
        return w[fid]

    def t_areas(self, p, x):
        m = self.mapa(p)
        hoje = datetime.date.today().isoformat()
        d = D.calcular_dia(m, x.get("dia", hoje), x.get("hora", "12:00"), fator_orbe=self.cfg["fator_orbe"])
        linhas = ""
        for k, v in d["areas"].items():
            linhas += (f'<tr><td><b>{ESC(k)}</b></td><td>{v["nota"]}</td><td>{v["faixa"]}</td><td>{ESC(v["dica"])}</td><td class="aviso">{ESC("; ".join(v["porque"]))}</td></tr>')
        gr = PV.grade_areas(m, datetime.date.fromisoformat(x.get("dia", hoje)))
        ht = "<table><tr><th></th><th>Passado</th><th>Presente</th><th>Futuro</th></tr>"
        for area, cols in gr.items():
            ht += f"<tr><td><b>{area}</b></td>" + "".join("<td>" + ("<br>".join(f"{ESC(PV.frase_transito(e))}<br><span class='aviso'>trânsito · {e['ini']:%d/%m/%Y} → {e['fim']:%d/%m/%Y} (exato {e['exato']:%d/%m/%Y})</span>" for e in cols[c]) or "<span class='aviso'>nada forte</span>") + "</td>" for c in ("Passado", "Presente", "Futuro")) + "</tr>"
        ht += "</table>"
        return (self._cx("Áreas no tempo: passado, presente e futuro", ht + "<p class='aviso'>Técnica usada: trânsitos dos planetas lentos sobre o seu mapa. Progressões e revolução solar estão em Trânsitos.</p>") + f'<form class="linha" data-acao="aba" data-aba="areas"><label>Dia <input type="date" name="dia" value="{d["data"]}"></label><button class="bt">Ver</button></form>'
                + self._cx("Áreas da vida no dia (técnica: trânsitos)", f"<table><tr><th>Área</th><th>Nota</th><th>Faixa</th><th>O que fazer</th><th>Porque</th></tr>{linhas}</table>")
                + F._bloco_html(next(b for b in D.blocos(d) if b["id"] == "curva")))

    def t_transitos(self, p, x):
        m = self.mapa(p)
        dia = x.get("dia", datetime.date.today().isoformat())
        hora = x.get("hora", "12:00")
        if x.get("passo"):
            d0 = datetime.date.fromisoformat(dia) + datetime.timedelta(days=int(x["passo"]))
            dia = d0.isoformat()
        d = D.calcular_dia(m, dia, hora, fator_orbe=self.cfg["fator_orbe"])
        bl = {b["id"]: b for b in D.blocos(d)}
        nav = (f'<form class="linha" data-acao="aba" data-aba="transitos"><button class="mini" name="passo" value="-1">◀ dia</button><label>Dia <input type="date" name="dia" value="{dia}"></label>'
               f'<label>Hora <input type="time" name="hora" value="{hora}"></label><button class="bt">Calcular</button><button class="mini" name="passo" value="1">dia ▶</button></form>')
        dd = datetime.date.fromisoformat(dia)
        ev = [e for e in PV.transitos_ativos(m, dd, 200, 200, 2) if e["ini"] <= dd <= e["fim"]]
        ev.sort(key=lambda e: e["orbe_min"])
        at = self._cx("Trânsitos ativos (início, exato, fim)", "<table><tr><th>Trânsito</th><th>Início</th><th>Exato</th><th>Fim</th><th>Leitura</th></tr>" + "".join(
            f"<tr><td>{D.NOMES[e['planeta']]} {D.GLIFO_ASP[e['aspecto']]} {D.NOMES[e['alvo']]}</td><td>{e['ini']:%d/%m/%Y}</td><td>{e['exato']:%d/%m/%Y}</td><td>{e['fim']:%d/%m/%Y}</td><td>{ESC(PV.frase_transito(e))}</td></tr>" for e in ev[:14]) + "</table>")
        cal = self._cx(f"Calendário do mês ({dd.month:02d}/{dd.year})", "<table><tr><th>Dia</th><th>Evento do céu</th><th>Nota</th></tr>" + "".join(f"<tr><td>{d:%d/%m}</td><td>{ESC(n)}</td><td>{ESC(o)}</td></tr>" for d, n, o in PV.calendario_mes(dd.year, dd.month)) + "</table>")
        pr = PV.progressoes(m, dd)
        pg = self._cx(f"Progressões secundárias e arco solar (idade {pr['idade']})", "<p class='aviso'>Progressão secundária: um dia depois do nascimento = um ano de vida. Arco solar: todos os pontos andam o mesmo arco do Sol progredido (" + f"{pr['arco']}°).</p><table><tr><th>Progredido</th><th>Signo</th><th>Grau</th></tr>" + "".join(f"<tr><td>{p['nome']}</td><td>{p['signo']}</td><td>{p['grau']}</td></tr>" for p in pr["progredidos"]) + "</table><p>" + ("<br>".join(ESC(a) for a in pr["aspectos"]) or "Nenhum aspecto progredido apertado.") + "</p><table><tr><th>Arco solar</th><th>Signo</th><th>Grau</th></tr>" + "".join(f"<tr><td>{p['nome']}</td><td>{p['signo']}</td><td>{p['grau']}</td></tr>" for p in pr["arco_solar"]) + "</table>")
        rs = PV.revolucao_solar(m, dd.year)
        rsh = self._cx(f"Revolução solar {dd.year}", f"<p>Instante: {rs['quando_ut']}" + (f" · ascendente da revolução: {rs['asc']}" if rs["asc"] else " · sem hora de nascimento, sem ascendente") + "</p><table><tr><th>Ponto</th><th>Signo</th><th>Grau</th></tr>" + "".join(f"<tr><td>{p['nome']}</td><td>{p['signo_nome']}</td><td>{p['grau']}</td></tr>" for p in rs["pontos"]) + "</table><p class='aviso'>Calculada para o local de nascimento. O mapa de aniversário vale um ano e depende da hora exata.</p>")
        return (nav + f'<div class="roda">{F.roda_svg(d, 620, nomes=bool(self.cfg["nomes"]))}</div>' + at + F._bloco_html(bl["fase"]) + F._bloco_html(bl["retro"]) + cal + pg + rsh + F._bloco_html(bl["aspectos"], True) + F._bloco_html(bl["posicoes"], True))

    # ------------------------------------------------------------------ V4 (20/11): ano, lugares, coisas e eventos
    def _corpo(self, dados, formato):
        html_ = F.gerar(dados, formato)[1]
        return html_.split("<body>", 1)[-1].rsplit("</body>", 1)[0]

    def t_ano(self, p, x):
        x = x or {}
        ini = x.get("data") or datetime.date.today().isoformat()
        form = (f'<div class="caixa"><h2>Mapa cronológico do ano</h2><form data-acao="aba" data-aba="ano"><div class="linha"><label>A partir de '
                f'<input type="date" name="data" value="{ESC(ini)}"></label><button class="bt">Montar os 12 meses</button></div></form>'
                '<p class="aviso">Melhores e piores períodos por área (Amor, Finanças, Trabalho, Saúde, Viagens, Decisões), com os motivos de cada janela.</p></div>')
        d = D.calcular_dia(self.mapa(p), ini, None, fator_orbe=self.cfg["fator_orbe"])
        return form + self._corpo(d, "ano")

    def t_lugares(self, p, x):
        return self._corpo(self.mapa(p), "lugares")

    def t_coisas(self, p, x):
        from . import coisas as CO
        x = x or {}
        m = CO.mapa_mega()
        nc = CO.numerologia_mega()
        aviso = f'<div class="caixa" style="border-color:#fbbf24"><h2>Leia antes</h2><p><b>{ESC(CO.AVISO_MEGA)}</b></p></div>'
        fontes = "<ul>" + "".join(f"<li>{ESC(f)}</li>" for f in CO.MEGA["fontes"]) + "</ul>"
        pos = next(F._bloco_html(b, True) for b in D.blocos(m) if b["id"] == "posicoes")
        asp = next(F._bloco_html(b, True) for b in D.blocos(m) if b["id"] == "aspectos")
        num = ("<table><tr><th>Número</th><th>Valor</th><th>Conta</th></tr>" + "".join(f"<tr><td>{ESC(n['numero'])}</td><td>{n['valor']}</td><td>{ESC(n['conta'])}</td></tr>"
                                                                                  for n in nc["numeros"]) + "</table>")
        tab = CO.tabela(20)
        th = ("<table><tr><th>Concurso</th><th>Data</th><th>Lua</th><th>Dia universal</th><th>Dia pessoal da Mega</th><th>Aspectos mais fortes sobre o mapa da Mega</th>"
              "<th>Nota simbólica</th><th></th></tr>" + "".join(
                  f"<tr><td>{t['concurso']}</td><td>{t['data']}</td><td>{ESC(t['lua'])}</td><td>{t['dia_universal']}</td><td>{t['dia_pessoal_mega']}</td>"
                  f"<td>{ESC('; '.join(t['aspectos']))}</td><td>{t['nota']}</td><td><form data-acao=\"aba\" data-aba=\"coisas\"><input type=\"hidden\" name=\"concurso\" value=\"{t['concurso']}\">"
                  f"<button class=\"mini\">ver</button></form></td></tr>" for t in reversed(tab)) + "</table>")
        det = ""
        if x.get("concurso"):
            data, dd = CO.detalhe(int(x["concurso"]))
            bl = D.blocos_alvo(dd)
            det = (self._cx(f"Concurso {x['concurso']} · {data} às {CO.HORA_SORTEIO} (céu do sorteio sobre o mapa da Mega)",
                            '<div class="grade">' + "".join(F._bloco_html(b) for b in bl if b["id"].startswith("cesto_")) + "</div>"
                            + next(F._bloco_html(b) for b in bl if b["id"] == "alvo_ceu") + next(F._bloco_html(b, True) for b in bl if b["id"] == "alvo_tabela")))
        s = CO.sorteios()
        return (aviso + self._cx("Mapa de coisas e eventos: Mega-Sena", f"<p>“Nascimento”: 1º concurso em {CO.MEGA['data'][8:]}/{CO.MEGA['data'][5:7]}/{CO.MEGA['data'][:4]}, "
                                 f"em {ESC(CO.MEGA['cidade'])}, hora desconhecida (mapa sem casas). Sorteios no arquivo local: {len(s)} (do {s[0][0]} em {s[0][1]} ao {s[-1][0]} em {s[-1][1]}).</p>{fontes}")
                + det + self._cx("Últimos 20 sorteios (leitura simbólica)", th) + pos + asp + self._cx("Numerologia da Mega-Sena (nome “Mega Sena” e data do 1º concurso)", num)
                + '<p class="aviso">Você também pode cadastrar outra coisa ou evento em Pessoas (relação: “coisa ou evento”): empresa, casamento, viagem.</p>')

    def t_dia_alvo(self, p, x):
        """V3 (20/11): DIA ALVO — data escolhida (hora opcional): cestinhos por área com astro, aspecto, casa, área, horário e força,
        o céu do momento (Lua, hora planetária, retornos, numerologia, BaZi, Tarô), a tabela completa e o calendário dia a dia."""
        from . import alvo as AL
        x = x or {}
        hoje = datetime.date.today().isoformat()
        dia = x.get("data") or hoje
        hora = (x.get("hora") or "").strip() or None
        dias = int(x.get("dias") or 7)
        form = (f'<div class="caixa"><h2>Dia alvo</h2><form data-acao="aba" data-aba="dia_alvo"><div class="linha"><label>Data <input type="date" name="data" value="{ESC(dia)}"></label>'
                f'<label>Hora (opcional) <input type="time" name="hora" value="{ESC(hora or "")}"></label><label>Calendário <select name="dias">'
                + "".join(f'<option value="{n}"{" selected" if n == dias else ""}>{n} dias</option>' for n in (7, 14, 30)) + '</select></label>'
                '<button class="bt">Ver o que os astros apontam</button></div></form><p class="aviso">Sem hora, vale o dia inteiro (cálculo ao meio-dia) e cada item mostra '
                'de que hora a que hora vale. Fuso: o da cidade de nascimento.</p></div>')
        m = self.mapa(p)
        d = D.calcular_dia(m, dia, hora, fator_orbe=self.cfg["fator_orbe"])
        bl = D.blocos_alvo(d)
        cestos = "".join(F._bloco_html(b).replace('<div class="caixa"', '<div class="caixa cesto"', 1)[:-6]
                         + f'<span class="dica">{ESC(b["dica"])}' + (f' · Lua: {ESC(b["janela"])}' if b.get("janela") else "") + "</span></div>"
                         for b in bl if b["id"].startswith("cesto_"))
        ceu = next(F._bloco_html(b) for b in bl if b["id"] == "alvo_ceu")
        tab = next(F._bloco_html(b, True) for b in bl if b["id"] == "alvo_tabela")
        cal = AL.calendario(m, datetime.date.fromisoformat(dia), dias)
        cal_h = ("<table><tr><th>Dia</th><th>Lua</th>" + "".join(f"<th>{ESC(a)}</th>" for a in T.AREAS) + "<th>Lua fora de curso</th><th>Destaques</th></tr>"
                 + "".join(f"<tr><td>{c['data'][8:]}/{c['data'][5:7]}</td><td>{ESC(c['lua'])}</td>" + "".join(f"<td>{c['notas'][a]}</td>" for a in T.AREAS)
                           + f"<td>{ESC(c['lua_fora_de_curso'])}</td><td>{ESC('; '.join(c['destaques']))}</td></tr>" for c in cal) + "</table>")
        return (form + f'<div class="grade">{cestos}</div>' + ceu + tab + self._cx(f"Calendário dia a dia ({dias} dias)", cal_h))

    def t_dia_hora(self, p, x):
        """06/12: Perguntar ao céu = pergunta livre (perguntar_api) + o compromisso com hora marcada num bloco recolhido."""
        from . import perguntar as PQ
        velho = self._t_dia_hora_compromisso(p, x)
        return (PQ.CSS + self._form_perguntar(x or {}) + '<div id="resposta_pq"></div>'
                '<details class="caixa"><summary><b>Tenho um compromisso com hora marcada</b> (comparar horários do mesmo dia)</summary>' + velho + "</details>")

    def _t_dia_hora_compromisso(self, p, x):
        hoje = datetime.date.today()
        pre = x or {}
        form = ('<div class="caixa"><h2>O compromisso</h2><form data-acao="calcular_dia_hora"><div class="linha"><label>O que é <input name="evento" size="34" value="%s"></label>'
                '<label>Objetivo <select name="objetivo">%s</select></label><label>Dia <input type="date" name="dia" value="%s"></label><label>Hora marcada <input type="time" name="hora" value="%s"></label></div>'
                '<div class="linha"><label>Local do compromisso <input name="cidade" list="cid2" value="%s"><datalist id="cid2">%s</datalist></label><label>Quanto dá para mudar? <select name="margem">'
                '<option value="nada">nada</option><option value="chegar" selected>chegar até 90 min antes</option><option value="horario">outro horário no dia</option><option value="dia">outro dia</option></select></label>'
                '<button class="bt">Calcular</button></div></form><p class="aviso">Fuso do local do evento (não o do PC). Busca em 3 passos: dia → hora → 10 min, só com as camadas do objetivo.</p></div>') % (
            ESC(pre.get("evento", "")), "".join(f'<option{" selected" if o == pre.get("objetivo") else ""}>{o}</option>' for o in EL.OBJETIVOS), pre.get("dia", hoje.isoformat()), pre.get("hora", "17:00"),
            ESC(pre.get("cidade", "")), "".join(f"<option value='{ESC(k)}'>" for k in CID.nomes_para_lista()))
        return form + '<div id="resposta_dh"></div>'

    def acao_dia_hora(self, p, d):
        m = self.mapa(p)
        obj = d.get("objetivo", "Profissão")
        dia, hora = d["dia"], d["hora"]
        chave = str(d.get("cidade", "")).strip().lower()
        loc = CID.localizar(d.get("cidade", "")) or (CID.localizar(p.get("cidade", "")) if not chave else None)
        hh_, mm_ = [int(v) for v in hora.split(":")]
        if loc:        # V2 (19/11): fuso do local do evento pela tabela local da tzdb, na hora marcada
            lat, lon = loc["lat"], loc["lon"]
            fuso = E.fuso_local(loc["zona"], *[int(v) for v in dia.split("-")], hh_ + mm_ / 60.0)[0]
        else:
            achou = next((k for k in CIDADES if chave.startswith(k)), p.get("cidade_chave"))
            lat, lon = CIDADES[achou] if achou else (p["lat"], p["lon"])
            fuso = FUSO_PADRAO.get(achou, E.fuso_brasil(*[int(v) for v in dia.split("-")], hh_ + mm_ / 60.0, usa_verao=achou not in SEM_VERAO)[0])
        num = TR.numerologia(p.get("nome_registro") or p["nome"], p["data"], datetime.date.fromisoformat(dia), self.cfg["particulas"])
        peso = self._pesos_camadas(p["id"], obj)
        r = EL.buscar(m, obj, dia, hora, fuso, lat, lon, d.get("margem", "chegar"), peso["pesos"], num)
        # estabilidade pela hora de nascimento
        estavel = ""
        if p.get("hora") and p.get("confianca", "exata") != "exata" or p.get("hora"):
            igual = 0
            ref = r["faixa"].split("–")[0][:2]
            for dm in (-15, -7, 0, 7, 15):
                hh, mm = [int(v) for v in p["hora"].split(":")]
                t = (hh * 60 + mm + dm) % 1440
                q = dict(self._para_motor(p), hora=f"{t // 60:02d}:{t % 60:02d}")
                mq = D.calcular_mapa(q, self.cfg["casas"])
                rq = EL.buscar(mq, obj, dia, hora, fuso, lat, lon, "nada", peso["pesos"], num)
                igual += 1 if abs(rq["marcada"]["nota"] - r["marcada"]["nota"]) <= 0.04 else 0
            estavel = f'<p><b>Estável?</b> Hora de nascimento −15, −7, 0, +7 e +15 min: {igual} de 5 dão praticamente a mesma nota.</p>'
        # V5 (21/11): gráfico por 10 min do dia inteiro (desenho, tela 08) e horário de controle sorteado gravado junto
        dia_todo = [(k * 10, EL.avaliar(m, obj, dia, k * 10, fuso, lat, lon, peso["pesos"], num)["nota"]) for k in range(144)]
        sid = self._gravar_sugestao(p, d, obj, r, dia_todo)
        sug = next(s for s in self.a.ler("sugestoes.json", []) if s["id"] == sid)
        ctrl = sug.get("controle_horario") or {}
        linhas = "".join(f'<tr><td>{c["camada"]}</td><td>{ESC(c["o_que"])}</td><td>{c["efeito"]:+.2f}</td><td class="aviso">peso {c["peso"]:g}</td></tr>' for c in r["melhor"]["camadas"])
        # V5 (21/11): as 34 regras com fonte, conferidas no melhor horário e na hora marcada (antes: 5 frases fixas)
        from . import regras as RG
        rb = RG.checar(m, obj, dia, r["melhor_min"], fuso, lat, lon, num["dia_pessoal"]["valor"])
        rm = {x["id"]: x for x in RG.checar(m, obj, dia, hh_ * 60 + mm_, fuso, lat, lon, num["dia_pessoal"]["valor"])}
        marca = lambda v, e: "—" if v is None else ("✓" if v else "·") if e > 0 else ("⚠" if v else "·")
        reg = "".join(f'<tr class="{"" if (x["vale"] or rm[x["id"]]["vale"]) else "apagada"}"><td>{x["id"]}</td><td>{ESC(x["grupo"])}</td><td>{ESC(x["texto"])}</td>'
                      f'<td>{marca(x["vale"], x["efeito"])}</td><td>{marca(rm[x["id"]]["vale"], x["efeito"])}</td><td class="aviso">{ESC(x["fonte"])}</td></tr>' for x in rb)
        n_fav = sum(1 for x in rb if x["vale"] and x["efeito"] > 0)
        n_evi = sum(1 for x in rb if x["vale"] and x["efeito"] < 0)
        return {"html": self._cx("Resposta", f"<p style='font-size:20px'>{ESC(r['texto'])}</p>{estavel}<p class='aviso'>Sugestão {sid} gravada agora, antes do evento: o retorno só conta o que foi gravado antes.</p>"
                                 + ("" if self.publico else f'<button class="bt" data-acao="enviar_cmp19" data-id="{sid}">Enviar à agenda única (CMP 19)</button>'))
                + self._cx("O dia inteiro, de 10 em 10 minutos", self._grafico_compromisso(m, obj, dia, fuso, lat, lon, peso["pesos"], num, dia_todo, hh_ * 60 + mm_, r, ctrl))
                + self._cx("O que pesou (no melhor horário)", f"<table><tr><th>Camada</th><th>O que pesou</th><th>Efeito</th><th></th></tr>{linhas}</table>")
                + self._cx(f"Regras usadas, com fonte ({len(rb)} das 34 valem para {obj})",
                           f"<p>No melhor horário: {n_fav} a favor e {n_evi} contra. ✓ favorece e vale · ⚠ é para evitar e vale · · não vale agora.</p>"
                           f"<table><tr><th>Nº</th><th>Grupo</th><th>Regra</th><th>Melhor</th><th>Marcada</th><th>Fonte</th></tr>{reg}</table>"
                           "<p class='aviso'>As regras mostram o que vale em cada horário. A nota vem das camadas acima, com os pesos que só mudam com o seu retorno.</p>")}

    def _grafico_compromisso(self, m, obj, dia, fuso, lat, lon, peso, num, dia_todo, marcada, r, ctrl):
        """06/12: o diagrama de 10 em 10 min agora tem legenda, eixo em palavras e conselho por horário (pedido do doug)."""
        from . import perguntar as PQ
        util = [(mi, n) for mi, n in dia_todo if 6 * 60 <= mi <= 23 * 60 + 50]
        mel, pio = max(util, key=lambda x: x[1])[0], min(util, key=lambda x: x[1])[0]
        cm = ctrl.get("hora")
        faixas = PQ.faixas_do_dia(dia_todo)
        sub = "novo" if False else "geral"
        d0 = datetime.date.fromisoformat(dia)
        cam = lambda mi: EL.avaliar(m, obj, dia, (mi // 10) * 10, fuso, lat, lon, peso, num)["camadas"]
        return (PQ.grafico_dia(dia_todo, faixas, marcada, (int(cm[:2]) * 60 + int(cm[3:])) if cm else None, mel, pio)
                + '<h3 style="margin:16px 0 4px;color:var(--ouro);font-weight:500">O que fazer em cada horário</h3>' + PQ.html_faixas(faixas, dict(dia_todo), obj, "relacao" if obj == "Amor" else sub, camadas_em=cam)
                + (f'<p class="aviso">Horário sorteado para comparar depois com o sugerido: {ESC(cm)} (nota {ctrl.get("nota", 0):.2f}).</p>' if cm else ""))

    def enviar_cmp19(self, sid):
        """V5 (21/11): 'Enviar à agenda única (CMP 19)'. O ASTRAL não tem agenda própria: entrega a faixa num arquivo de troca
        (JSON astral_para_cmp19_v1 + .ics) na pasta de entrada do CMP. O CMP 19 ainda é só desenho; a pasta fica configurável."""
        s = next((x for x in self.a.ler("sugestoes.json", []) if x["id"] == sid), None)
        if not s:
            raise ValueError("Sugestão não encontrada.")
        pasta = self.cfg.get("pasta_cmp19") or os.path.join(os.path.dirname(os.path.abspath(self.a.pasta)), "SAIDA", "para_CMP19")
        os.makedirs(pasta, exist_ok=True)
        ini, fim = (s["faixa"].split("–") + [s["faixa"]])[:2]
        item = {"formato": "astral_para_cmp19_v1", "origem": "ASTRAL (28)", "sugestao": sid, "pessoa_codigo": s["pessoa"], "titulo": s.get("evento") or s["objetivo"],
                "objetivo": s["objetivo"], "dia": s["dia"], "faixa_inicio": ini, "faixa_fim": fim, "hora_marcada": s["hora"], "nota": s["nota"],
                "gravada_em": s["gravada_em"], "aviso": "faixa sugerida por astrologia eletiva: ferramenta de reflexão, não ordem"}
        base = os.path.join(pasta, f"{s['dia']}_{sid}")
        with open(base + ".json", "w", encoding="utf-8") as f:
            json.dump(item, f, ensure_ascii=False, indent=1)
        dt = s["dia"].replace("-", "")
        with open(base + ".ics", "w", encoding="utf-8", newline="\r\n") as f:
            f.write("\n".join(["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//ASTRAL 28//PT-BR", "BEGIN:VEVENT", f"UID:{sid}-{dt}@astral.local",
                               f"DTSTAMP:{datetime.datetime.utcnow():%Y%m%dT%H%M%SZ}", f"DTSTART:{dt}T{ini.replace(':', '')}00", f"DTEND:{dt}T{fim.replace(':', '')}00",
                               f"SUMMARY:{item['titulo']} (faixa ASTRAL)", f"DESCRIPTION:Sugestão {sid} · nota {s['nota']:.2f} · {item['aviso']}", "END:VEVENT", "END:VCALENDAR"]) + "\n")
        s2 = self.a.ler("sugestoes.json", [])
        for x in s2:
            if x["id"] == sid:
                x["enviada_cmp19"] = _agora()
        self.a.gravar("sugestoes.json", s2)
        return base + ".json"

    def _pesos_camadas(self, pid, obj):
        pw = self.a.ler("pesos.json", {})
        return {"pesos": {c: v["peso"] for c, v in pw.get(f"{pid}|{obj}", {}).items()}, "retornos": pw.get(f"{pid}|{obj}|n", 0)}

    def _gravar_sugestao(self, p, d, obj, r, dia_todo=None):
        sug = self.a.ler("sugestoes.json", [])
        sid = f"S-{len(sug) + 1:04d}"
        frases = []
        for c in r["melhor"]["camadas"]:
            if abs(c["efeito"]) >= 0.02 and c["camada"] in FRASE:
                frases.append({"camada": c["camada"], "frase": FRASE[c["camada"]](c["o_que"], c["efeito"]), "controle": False})
        rnd = random.Random(sid)
        frases.append({"camada": "?", "frase": rnd.choice(CONTROLE), "controle": True})
        rnd.shuffle(frases)
        # V5 (21/11): horário de controle sorteado entre os horários que a busca podia escolher (desenho: "o horário sugerido precisa vencer o sorteado")
        serie = r.get("serie") or []
        if len(serie) < 3 and dia_todo:          # horário fixo: sorteia entre 6h e 22h do mesmo dia
            serie = [x for x in dia_todo if 360 <= x[0] <= 1320]
        serie = serie or [(r["melhor_min"], r["melhor"]["nota"])]
        cm, cn = random.Random(sid + "|hora").choice(serie)
        sug.append({"id": sid, "pessoa": p["id"], "pessoa_nome": p["nome"], "objetivo": obj, "evento": d.get("evento", ""), "dia": d["dia"], "hora": d["hora"], "gravada_em": _agora(), "faixa": r["faixa"],
                    "nota": r["melhor"]["nota"], "frases": frases, "retorno": None,
                    "controle_horario": {"hora": f"{cm // 60:02d}:{cm % 60:02d}", "nota": round(cn, 3)}})
        self.a.gravar("sugestoes.json", sug)
        self._gep({"acao": "episodio", "nos": [{"nome": f"objetivo_{obj.lower().replace(' ', '_')}", "texto": obj, "tipo": "conceito", "camada": "objetivos"}] + [{"nome": "camada_" + c["camada"].lower().replace(" ", "_"), "texto": c["camada"], "tipo": "regra", "camada": "camadas"} for c in r["melhor"]["camadas"][:4]],
                   "entrada": f"sugestao {sid}", "origem": "uso_programa"})
        return sid

    def _pendentes(self):
        hoje = _agora()
        return [s for s in self.a.ler("sugestoes.json", []) if s["retorno"] is None and f'{s["dia"]}T{s["hora"]}' <= hoje[:16] and s["gravada_em"] <= f'{s["dia"]}T{s["hora"]}']

    def t_tradicoes(self, p, x):
        hoje = datetime.date.today()
        n = TR.numerologia(p.get("nome_registro") or p["nome"], p["data"], hoje, self.cfg["particulas"])
        pal = "".join(f'<tr><td>{pa["palavra"]}</td><td>{" ".join(f"{c}{v}" for c, v in pa["letras"])}</td><td>{pa["soma"]}</td></tr>' for pa in n["palavras"])
        nums = "".join(f'<tr><td>{k}</td><td>{ESC(v["conta"])}</td><td><b>{v["valor"]}</b> {ESC(v.get("tema", ""))}</td></tr>' for k, v in
                       (("Caminho de vida", n["caminho_de_vida"]), ("Expressão (nome todo)", n["expressao"]), ("Alma (vogais)", n["alma"]), ("Personalidade (consoantes)", n["personalidade"]),
                        (f"Ano pessoal {hoje.year}", n["ano_pessoal"]), (f"Mês pessoal", n["mes_pessoal"]), (f"Dia pessoal {hoje:%d/%m}", n["dia_pessoal"])))
        b = TR.bazi(p["data"], p.get("hora"), p["lon"], self.mapa(p)["fuso_usado"])   # V2: fuso realmente usado no nascimento
        pil = "".join(f'<td style="text-align:center;font-size:26px">{v["tronco"]}{v["ramo"]}<br><span class="aviso">{ {"ano": "Ano", "mes": "Mês", "dia": "Dia", "hora": "Hora"}[k] } · {v["elemento"]} {v["polaridade"]} · {v["animal"]}</span></td>' for k, v in b["pilares"].items())
        ac = TR.ano_chines(hoje.year)
        kua = TR.kua(p["data"], p["sexo"]) if p.get("sexo") else None
        kh = (f'<p><b>Kua {kua["kua"]}</b> · grupo {kua["grupo"]} · conta: {ESC(kua["conta"])}</p><p>Favoráveis: ' + "; ".join(f"{k}: {v}" for k, v in kua["favoraveis"].items())
              + "</p><p>Desfavoráveis: " + "; ".join(f"{k}: {v}" for k, v in kua["desfavoraveis"].items()) + "</p>") if kua else '<p class="aviso">Informe o sexo de registro em Pessoas para calcular o Kua.</p>'
        return (self._cx("Numerologia pitagórica", f'<p class="aviso">{ESC(n["regra"])}</p><table><tr><th>Palavra</th><th>Letras</th><th>Soma</th></tr>{pal}</table><p>Soma total {n["total"]}. {ESC(n["expressao"]["alternativo"])}</p>'
                                    f'<table><tr><th>Número</th><th>Conta</th><th>Valor</th></tr>{nums}</table>')
                + self._cx("Ano chinês e quatro pilares (BaZi)", f"<table><tr>{pil}</tr></table><p>Virada do ano: Li Chun ({b['li_chun']}), não o Ano Novo Lunar. " + (f"Hora solar verdadeira: {ESC(b.get('hora_conta', ''))}. " if b.get("hora_conta") else "Sem hora: sem pilar da hora. ")
                         + f"Mestre do Dia: {b['mestre_do_dia']}.</p><p>{hoje.year}: {ac['pilar']} ({ac['elemento']} · {ac['animal']}).</p><p class='aviso'>Módulo opcional: entra nas sugestões só depois de {MIN_RETORNOS} retornos; até lá, peso 0.</p>")
                + self._cx("Feng Shui · Kua", kh)
                # V4 (20/11): numerologia completa, védica (Jyotish), ano chinês, Ki 9 estrelas, lugares, ano e mapa cruzado
                + self._corpo(self.mapa(p), "cruzado") + F._FX._secao_v4(self.mapa(p), p["nome"], hoje))

    def t_taro(self, p, x):
        m = self.mapa(p)
        linhas = "".join(f'<tr><td>{ESC(t["ponto"])}</td><td>{ESC(t["posicao"])}</td><td>{ESC(t["maior"])}</td><td>{ESC(t["decanato"])} · {t["regente"]}</td><td>{ESC(t["menor"])}</td></tr>' for t in TR.taro_do_mapa(m["pontos"]))
        hoje = E.posicoes(E.jd_de(*[int(v) for v in datetime.date.today().isoformat().split("-")], 15.0))
        ceu = "".join(f"<li>{D.NOMES[k]} {E.fmt_grau(hoje[k][0])} {E.SIGNOS[E.signo_idx(hoje[k][0])][1]} → {TR.carta_de(hoje[k][0])['maior']} · {TR.carta_de(hoje[k][0])['menor']}</li>" for k in ("sol", "lua", "mer"))
        return (self._cx("O seu mapa nas cartas", f'<p class="aviso">Correspondências da tradição Golden Dawn: arcano maior pelo signo, arcano menor pelo decanato (10° de cada signo). As fontes discordam em detalhes.</p>'
                         f"<table><tr><th>Ponto</th><th>Posição</th><th>Arcano maior (signo)</th><th>Decanato e regente</th><th>Arcano menor</th></tr>{linhas}</table>")
                + self._cx("Céu de hoje em cartas", f"<ul>{ceu}</ul><p class='aviso'>Tiragem do programa Tarô (11): ainda não ligado; as posições vêm desta mesma peça de efemérides.</p>"))

    def t_retorno(self, p, x):
        pend = self._pendentes()
        if not pend:
            corpo = "<p>Nenhuma sugestão aguardando retorno. Peça uma sugestão em <b>Dia e hora</b>; depois do compromisso ela aparece aqui.</p>"
        else:
            s = pend[0]
            li = "".join(f'<tr><td>{ESC(f["camada"] if not f["controle"] else "?")}</td><td>{ESC(f["frase"])}</td><td>' + "".join(
                f'<label><input type="radio" name="r{i}" value="{v}"> {t}</label> ' for v, t in (("sim", "sim"), ("parcial", "em parte"), ("nao", "não"))) + "</td></tr>" for i, f in enumerate(s["frases"]))
            corpo = (f'<p>Como foi? <b>{ESC(s["evento"] or s["objetivo"])}</b> · {s["dia"]} {s["hora"]} · sugestão {s["id"]} gravada {s["gravada_em"][:16].replace("T", " ")} (antes do evento ✓)</p>'
                     '<p class="aviso">Responda frase por frase. Uma das frases é de controle (não veio do seu mapa); ela só é revelada depois.</p>'
                     + (f'<p class="aviso">Horário sugerido {ESC(s["faixa"])} (nota {s["nota"]:.2f}) contra o horário de controle sorteado {s["controle_horario"]["hora"]} '
                        f'(nota {s["controle_horario"]["nota"]:.2f}): os dois foram gravados antes do evento.</p>' if s.get("controle_horario") else "")
                     + f'<form data-acao="gravar_retorno" data-id="{s["id"]}"><table><tr><th>Camada</th><th>Frase mostrada antes do evento</th><th>Aconteceu?</th></tr>{li}</table><button class="bt">Gravar retornos</button></form>')
        st = self._estatistica()
        ped = "".join(f'<tr><td>{k.split("|")[1]}</td><td>{v["n"]}</td><td>{"parado" if v["n"] < MIN_RETORNOS else "pode mexer"}</td></tr>' for k, v in st["por_obj"].items())
        return (self._cx("Retorno e aprendizado", corpo)
                + self._cx("Está aprendendo ou é sorte?", f'<p>Frases do mapa: {st["real_sim"]:.0%} de "sim" ({st["real_n"]} respostas). Frases de controle: {st["ctrl_sim"]:.0%} ({st["ctrl_n"]} respostas). Diferença: {st["real_sim"] - st["ctrl_sim"]:+.2f}.'
                          f' {"Ainda sem dados suficientes: os pesos continuam parados." if st["real_n"] < MIN_RETORNOS else "Pesos podem mudar nos objetivos com 20 retornos."}</p>'
                          f'<table><tr><th>Pessoa|Objetivo</th><th>Retornos</th><th>Estado</th></tr>{ped or "<tr><td colspan=3>ainda sem retornos</td></tr>"}</table>'
                          '<p class="aviso">Os pesos só mudam depois de 20 retornos no mesmo objetivo e se as frases certas vencerem as de controle. Pesos por pessoa e por objetivo.</p>'
                          '<button class="mini" data-acao="desfazer_retorno">Desfazer o último</button>'))

    def _estatistica(self):
        sug = [s for s in self.a.ler("sugestoes.json", []) if s["retorno"]]
        rs = rn = cs = cn = 0
        por = {}
        for s in sug:
            for f, r in zip(s["frases"], s["retorno"]["respostas"]):
                v = {"sim": 1.0, "parcial": 0.5, "nao": 0.0}[r]
                if f["controle"]:
                    cs, cn = cs + v, cn + 1
                else:
                    rs, rn = rs + v, rn + 1
            por.setdefault(f'{s["pessoa"]}|{s["objetivo"]}', {"n": 0})["n"] += 1
        return {"real_sim": rs / rn if rn else 0.0, "real_n": rn, "ctrl_sim": cs / cn if cn else 0.0, "ctrl_n": cn, "por_obj": por}

    def acao_retorno(self, sid, respostas):
        sug = self.a.ler("sugestoes.json", [])
        s = next((x for x in sug if x["id"] == sid), None)
        if not s:
            raise ValueError("Sugestão não encontrada.")
        if s["retorno"]:
            return {"ignorado": "esse retorno já foi gravado"}
        if len(respostas) != len(s["frases"]) or any(r not in ("sim", "parcial", "nao") for r in respostas):
            raise ValueError("Responda todas as frases.")
        s["retorno"] = {"respostas": respostas, "quando": _agora()}
        self.a.gravar("sugestoes.json", sug)
        # pesos: só depois de 20 retornos, e só se as frases do mapa vencerem as de controle
        pw = self.a.ler("pesos.json", {})
        chave = f'{s["pessoa"]}|{s["objetivo"]}'
        pw[chave + "|n"] = pw.get(chave + "|n", 0) + 1
        mexeu = False
        st = self._estatistica()
        if pw[chave + "|n"] >= MIN_RETORNOS and st["real_sim"] > st["ctrl_sim"]:
            for f, r in zip(s["frases"], respostas):
                if not f["controle"] and f["camada"] in EL.PESO_BASE:
                    c = pw.setdefault(chave, {}).setdefault(f["camada"], {"peso": 1.0})
                    c["peso"] = round(max(0.2, min(2.0, c["peso"] + {"sim": 0.05, "parcial": 0.0, "nao": -0.05}[r])), 3)
                    mexeu = True
        self.a.gravar("pesos.json", pw)
        nota = sum({"sim": 1.0, "parcial": 0.5, "nao": 0.0}[r] for f, r in zip(s["frases"], respostas) if not f["controle"]) / max(1, sum(1 for f in s["frases"] if not f["controle"]))
        # por camada da sugestão, com as frases de controle à parte: elas medem o acaso e não podem virar acerto do mapa
        for f, resp in zip(s["frases"], respostas):
            if resp != "parcial":
                self._aprender("controle" if f["controle"] else "camada:" + str(f["camada"]), resp == "sim", "objetivo:" + s["objetivo"], resp)
        r = self._gep({"acao": "episodio", "nos": [{"nome": "objetivo_" + s["objetivo"].lower().replace(" ", "_"), "texto": s["objetivo"], "tipo": "conceito", "camada": "objetivos"}], "entrada": f"retorno {sid}", "origem": "douglas_feedback"})
        if r and r.get("episodio"):
            self._gep({"acao": "feedback", "episodio": r["episodio"], "nota": nota, "texto": f"retorno {sid}", "origem": "douglas_feedback"})
        ctrl = next((f for f, r_ in zip(s["frases"], respostas) if f["controle"]), None)
        cr = next((r_ for f, r_ in zip(s["frases"], respostas) if f["controle"]), None)
        return {"controle": ctrl["frase"] if ctrl else "", "respondeu": cr, "pesos_mexeram": mexeu}

    def desfazer_retorno(self):
        sug = self.a.ler("sugestoes.json", [])
        com = [s for s in sug if s["retorno"]]
        if not com:
            raise ValueError("Nenhum retorno para desfazer.")
        ult = max(com, key=lambda s: s["retorno"]["quando"])
        ult["retorno"] = None
        self.a.gravar("sugestoes.json", sug)
        return ult["id"]

    def t_grafo(self, p, x):
        info = self._gep({"acao": "resumo"}) if self.gep else None
        sug = self.a.ler("sugestoes.json", [])
        w = self.pesos_frases()
        topo = sorted(w.items(), key=lambda kv: -kv[1])[:8]
        resumo = (f'<p>Arquivo: <code>{ESC(info["arquivo"])}</code> · nós {info["nos"]} · arestas {info["arestas"]} · episódios {info["episodios"]}</p>' if info else '<p class="aviso">Grafo GEP não conectado nesta janela (o programa funciona, mas não aprende).</p>')
        return self._cx("Grafo do programa (contrato GEP V1)", resumo + "<p>Nós: planetas, signos, aspectos, dias, objetivos. Arestas: \"influência\", com peso e frequência de uso. Ensina: o seu \"fez sentido / não fez\".</p>"
                        f"<p>Sugestões gravadas: {len(sug)} · frases com peso alterado: {len(w)}</p>" + ("<ul>" + "".join(f"<li>{ESC(k)}: peso {v:g}</li>" for k, v in topo) + "</ul>" if topo else "")
                        + '<p class="aviso">Estrutura (regras, fórmulas, receitas) escrita por Claude = infraestrutura; o aprendizado vem só do seu uso e do seu retorno. O programa nunca escreve no cérebro (.ngb).</p>')

    def t_config(self, p, x):
        c = self.cfg
        return self._cx("Configurações", '<form data-acao="salvar_config"><div class="linha"><label>Sistema de casas <select name="casas">' + "".join(f'<option value="{k}"{" selected" if c["casas"] == k else ""}>{k}</option>' for k in ("placidus", "igual", "signo")) + "</select></label>"
                        f'<label>Multiplicador de orbes <input name="fator_orbe" size="4" value="{c["fator_orbe"]}"></label><label><input type="checkbox" name="particulas"{" checked" if c["particulas"] else ""}> Partículas (da, de, do) contam na numerologia</label>'
                        f'<label><input type="checkbox" name="nomes"{" checked" if c["nomes"] else ""}> Mostrar nomes ao lado dos glifos</label><button class="bt">Salvar</button></div></form>'
                        '<p class="aviso">Licença: uso pessoal. O cálculo é próprio (sem Swiss Ephemeris). Zodíaco tropical.</p>') + self._cx("Exportar", '<form data-acao="exportar"><div class="linha"><label>Modo <select name="modo"><option value="natal">mapa normal</option><option value="dia">dia alvo</option><option value="casal">casal</option></select></label>'
                        '<label>Dia (modo dia alvo) <input type="date" name="dia"></label><label>Hora (opcional) <input type="time" name="hora"></label>'
                        '<label>Nível <select name="nivel"><option value="ambos">os dois</option><option value="usuario">usuário final (simples)</option>'
                        '<option value="profissional">profissional (completo)</option></select></label><label>Outra pessoa (casal) <select name="outra">'
                        + "".join(f'<option value="{q["id"]}">{ESC(q["nome"])}</option>' for q in self.pessoas()) + f'</select></label><button class="bt">Gerar os {len(F.REGISTRO)} formatos</button></div></form><div id="exp"></div>')

    def salvar_config(self, d):
        try:
            f = float(str(d.get("fator_orbe", "1")).replace(",", "."))
        except Exception:
            raise ValueError("Multiplicador de orbes inválido.")
        if not 0.5 <= f <= 1.5:
            raise ValueError("Multiplicador de orbes deve ficar entre 0,5 e 1,5.")
        self.cfg.update({"casas": d.get("casas", "placidus"), "fator_orbe": f, "particulas": bool(d.get("particulas")), "nomes": bool(d.get("nomes"))})
        self.a.gravar("config.json", self.cfg)
        self._cache = {}
        return self.cfg

    def exportar(self, p, d, pasta_saida):
        m = self.mapa(p)
        modo = d.get("modo", "natal")
        if modo in ("dia", "alvo"):     # V3 (20/11): dia alvo, hora opcional
            dados = D.calcular_dia(m, d.get("dia") or datetime.date.today().isoformat(), d.get("hora") or None, fator_orbe=self.cfg["fator_orbe"])
        elif modo == "casal":
            q = self.pessoa(d.get("outra"))
            if q is None or q["id"] == p["id"]:
                raise ValueError("Escolha uma segunda pessoa diferente da ativa.")
            dados = D.calcular_casal(m, self.mapa(q), self.cfg["fator_orbe"])
        else:
            dados = m
        nome_seg = re.sub(r"[^\w\-]+", "_", p["nome"], flags=re.UNICODE).strip("_")[:40] or "mapa"          # bancada de ataque: nome vira texto seguro para pasta e arquivo
        if nome_seg.upper() in ("CON", "PRN", "AUX", "NUL") or re.fullmatch(r"(COM|LPT)\d", nome_seg.upper()):
            nome_seg = "mapa_" + nome_seg
        pasta = os.path.join(pasta_saida, f"{datetime.datetime.now():%Y%m%d_%H%M%S}_{modo}_{nome_seg}")
        pesos = self.pesos_frases()
        arqs, pulados = [], []
        nivel = d.get("nivel") or "ambos"          # V3 (20/11): usuario | profissional | ambos (cada nível na sua subpasta)
        for f in F.formatos_do_nivel(nivel):
            try:
                arqs.append(F.gravar(dados, f, os.path.join(pasta, F.nivel_de(f)), nome_seg, pesos))
            except ModuleNotFoundError as e:       # ex.: PDF precisa do reportlab, que a base _NUCLEO_ROBOS não tem
                pulados.append(f"{f}: falta o módulo {e.name} neste ambiente (use astral.py na .venv do projeto para o PDF)")
        self.ultimos_pulados = pulados
        return pasta, arqs

    def t_ajuda(self, p, x):
        """V5 (21/11): tela 14 do desenho: modo instrução com 7 balões, glossário, atalhos e o aviso honesto."""
        bal = ["Barra de ferramentas (à esquerda)", "Abas", "Pessoa ativa", "Roda do mapa", "Etiquetas de camada", "Retorno", "Faixa de situação (rodapé, avisos em amarelo)"]
        glos = [("Ascendente", "o signo que nascia no horizonte leste na hora do nascimento"), ("Casa astral", "uma das 12 fatias do céu local (não é moradia)"),
                ("Aspecto", "ângulo entre dois pontos do mapa (conjunção 0°, sextil 60°, quadratura 90°, trígono 120°, oposição 180°)"),
                ("Orbe", "folga, em graus, para o aspecto ainda contar"), ("Trânsito", "planeta do céu de hoje sobre um ponto do seu mapa"),
                ("Lua fora de curso", "Lua que não faz mais aspecto antes de mudar de signo: tradição pede não começar nada"),
                ("Hora planetária", "cada hora do dia regida por um planeta, na ordem caldeia, do nascer ao pôr do Sol"),
                ("Camada", "cada técnica que entra na nota (trânsito, Lua, hora planetária, numerologia...)"),
                ("Frase de controle", "frase tirada de outra data, às cegas, para medir se o mapa certo vence o acaso")]
        atal = [("F1", "Ajuda"), ("Ctrl+D", "Dia e hora (Perguntar)"), ("Ctrl+E", "Exportar / PDF"), ("Ctrl+N", "Pessoas"), ("N", "mostrar nomes ao lado dos glifos")]
        passo = self._cx("Passo a passo e manual", '<p>O <b>Passo a passo</b> leva você pelas telas, com balões que apontam cada controle e dizem o que fazer primeiro. O <b>manual</b> é um documento curto com os mesmos passos e prints.</p>'
                         '<p><button class="bt" data-tour="principal">Começar o passo a passo</button> <button class="mini" data-manual="1">Abrir o manual (documento)</button></p>')
        return (passo + self._cx("Modo instrução", "<p>Liga sete balões numerados em todas as telas, mostrando para que serve cada parte. Fica ligado até você desligar.</p>"
                         '<p><button class="bt" data-acao="baloes" data-liga="1">Mostrar balões em todas as telas</button> '
                         '<button class="mini" data-acao="baloes" data-liga="0">Desligar</button></p><ol>' + "".join(f"<li>{ESC(b)}</li>" for b in bal) + "</ol>")
                + self._cx("Como usar", "<ol><li><b>Pessoas:</b> cadastre quem vai usar (outra pessoa só com consentimento).</li><li><b>Mapa, Aspectos, Leitura:</b> roda, matriz e texto. Em Leitura, \"faz sentido\" / \"não\" muda a ordem das frases.</li>"
                           "<li><b>Dia e hora:</b> escreva o compromisso; a sugestão é gravada <i>antes</i> do evento, com o gráfico de 10 em 10 min e as 34 regras com fonte.</li><li><b>Retorno:</b> depois do evento, responda frase por frase (uma é de controle).</li>"
                           "<li><b>Config → Exportar:</b> gera os formatos nos 3 modos.</li></ol>")
                + self._cx("Glossário", "<table>" + "".join(f"<tr><td><b>{ESC(a)}</b></td><td>{ESC(b)}</td></tr>" for a, b in glos) + "</table>")
                + self._cx("Atalhos", "<table>" + "".join(f"<tr><td><b>{ESC(a)}</b></td><td>{ESC(b)}</td></tr>" for a, b in atal) + "</table>")
                + self._cx("Aviso honesto", "<p>No teste duplo-cego de Shawn Carlson (Nature, 1985), a astrologia não passou do acaso. Por isso o ASTRAL se apresenta como "
                           "<b>ferramenta de reflexão</b> e mede os próprios acertos contra o acaso (frases de controle e horário sorteado). Não substitui decisões práticas, "
                           "nem orientação médica, jurídica ou financeira.</p>"))

    def _t_ajuda_v1(self, p, x):
        return self._cx("Ajuda (F1)", "<ol><li><b>Pessoas:</b> cadastre quem vai usar (outra pessoa só com consentimento).</li><li><b>Mapa, Aspectos, Leitura:</b> roda, matriz e texto. Em Leitura, \"faz sentido\" / \"não\" muda a ordem das frases.</li>"
                        "<li><b>Dia e hora:</b> escreva o compromisso; a sugestão é gravada <i>antes</i> do evento.</li><li><b>Retorno:</b> depois do evento, responda frase por frase (uma é de controle).</li>"
                        "<li><b>Config → Exportar:</b> gera cartão, roda, matriz, ficha, PDF, WhatsApp e mais, nos 3 modos.</li></ol><p class='aviso'>Ferramenta de reflexão: não substitui decisões práticas, nem orientação médica, jurídica ou financeira.</p>")

    # ------------------------------------------------------------------ GEP
    def _aprender(self, acao, certo, origem, destino):
        if self.uso:
            self.uso.passo(acao, certo, origem=origem, destino=destino)

    def _gep(self, pedido):
        if not self.gep:
            return None
        try:
            return self.gep.pedir(pedido)
        except Exception:
            return None
