# -*- coding: utf-8 -*-
"""ASTRAL · formatos de saída NOVOS (Claude, 19/11/2026), escolhidos depois de pesquisar o que apps e sites de astrologia oferecem:
  ics         calendário (.ics) com trânsitos, lunações, retrógrados e Lua fora de curso — abre no Google Agenda, Outlook, celular
  aaf         arquivo de troca de mapa (AAF, #A93/#B93), lido por Astrolog, Solar Fire, Stellium e outros programas
  a4          folha A4 para imprimir (SVG 210×297 mm, fundo branco)
  carrossel   pacote .zip com 6 a 10 imagens quadradas (1080×1080) para postar em sequência
  linha_tempo linha do tempo (12 meses nos modos mapa e casal; 24 horas no modo dia)
  audio       leitura narrada (.wav) com a voz pt-BR do Windows (SAPI, offline); sem voz, sai o roteiro em texto
  compat      cartão de compatibilidade (casal: os dois; mapa: com quais signos combina; dia: afinidade do dia)
Todos funcionam nos 3 modos, leem os mesmos dados de dados.py e não usam internet."""
import datetime
import hashlib
import html
import io
import os
import re
import subprocess
import tempfile
import textwrap
import zipfile
from . import dados as D
from . import efemerides as E
from . import formatos as F
from . import textos as T

ESC = html.escape
NOME_MES = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def _hoje(dados):
    r = dados.get("_referencia")
    return datetime.date.fromisoformat(r) if r else datetime.date.today()


def _mapas(dados):
    """[(rótulo, mapa natal)] conforme o modo."""
    if dados["modo"] == "natal":
        return [(dados["pessoa"]["nome"] or "Você", dados)]
    if dados["modo"] == "dia":
        return [(dados["natal"]["pessoa"]["nome"] or "Você", dados["natal"])]
    return [(dados["A"]["pessoa"]["nome"] or "A", dados["A"]), (dados["B"]["pessoa"]["nome"] or "B", dados["B"])]


def _titulo(dados):
    idn = next(b for b in D.blocos(dados) if b["tipo"] == "identidade")
    return idn


# =============================================================================================== ICS (calendário)
def _ics_esc(s):
    return str(s).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def _ics_dobra(linha):
    """Quebra em linhas de até 75 bytes (RFC 5545), sem partir letra acentuada."""
    out, atual = [], ""
    for ch in linha:
        lim = 75 if not out else 74
        if len((atual + ch).encode("utf-8")) > lim:
            out.append(atual)
            atual = ch
        else:
            atual += ch
    out.append(atual)
    return "\r\n ".join(out)


def _ev(resumo, desc, ini, fim=None, dia_inteiro=False):
    return {"resumo": resumo, "desc": desc, "ini": ini, "fim": fim, "dia": dia_inteiro}


def _ics_texto(eventos, nome_cal):
    agora = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//ASTRAL//Mapa astral offline//PT", "CALSCALE:GREGORIAN", "METHOD:PUBLISH",
         "X-WR-CALNAME:" + _ics_esc(nome_cal), "X-WR-TIMEZONE:UTC"]
    for e in eventos:
        uid = hashlib.sha1(f"{e['resumo']}|{e['ini']}".encode("utf-8")).hexdigest()[:20] + "@astral.local"
        L += ["BEGIN:VEVENT", "UID:" + uid, "DTSTAMP:" + agora]
        if e["dia"]:
            fim = e["fim"] or e["ini"]
            L += ["DTSTART;VALUE=DATE:" + e["ini"].strftime("%Y%m%d"), "DTEND;VALUE=DATE:" + (fim + datetime.timedelta(days=1)).strftime("%Y%m%d"),
                  "TRANSP:TRANSPARENT"]
        else:
            fim = e["fim"] or (e["ini"] + datetime.timedelta(hours=1))
            L += ["DTSTART:" + e["ini"].strftime("%Y%m%dT%H%M%SZ"), "DTEND:" + fim.strftime("%Y%m%dT%H%M%SZ")]
        L += ["SUMMARY:" + _ics_esc(e["resumo"]), "DESCRIPTION:" + _ics_esc(e["desc"] + "\n(ASTRAL: leitura de reflexão, não previsão)"), "END:VEVENT"]
    L.append("END:VCALENDAR")
    return "\r\n".join(_ics_dobra(x) for x in L) + "\r\n"


def _eventos_transitos(nome, mapa, hoje, alvos=None, prefixo=""):
    from . import previsao as PV
    ev = []
    for e in PV.transitos_ativos(mapa, hoje, antes=90, depois=365, passo=2):
        if e["fim"] < hoje or e["ini"] > hoje + datetime.timedelta(days=365):
            continue
        if alvos and e["alvo"] not in alvos:
            continue
        res = f"{prefixo}{D.NOMES[e['planeta']]} {D.GLIFO_ASP[e['aspecto']]} {D.NOMES[e['alvo']]} natal (exato {e['exato']:%d/%m})"
        ev.append(_ev(res, PV.frase_transito(e) + f" Do dia {e['ini']:%d/%m/%Y} ao dia {e['fim']:%d/%m/%Y}; mais forte perto de {e['exato']:%d/%m/%Y}.",
                      e["ini"], e["fim"], True))
    return ev


def _eventos_ceu(hoje, meses=12):
    from . import previsao as PV
    ev = []
    a, m = hoje.year, hoje.month
    for _ in range(meses):
        for d, nome, obs in PV.calendario_mes(a, m):
            if d >= hoje:
                ev.append(_ev(nome + (f" {obs}" if obs.startswith("em ") else ""), obs, d, None, True))
        m += 1
        if m > 12:
            a, m = a + 1, 1
    return ev


def _evento_revolucao(nome, mapa, hoje):
    from . import previsao as PV
    a, m, d = [int(x) for x in mapa["pessoa"]["data"].split("-")]
    ano = hoje.year if (m, d) >= (hoje.month, hoje.day) else hoje.year + 1
    rs = PV.revolucao_solar(mapa, ano)
    ini = datetime.datetime.strptime(rs["quando_ut"], "%d/%m/%Y %H:%M UT")
    return _ev(f"Revolução solar de {nome}", f"O Sol volta ao grau exato do nascimento de {nome}: começa o ano astrológico pessoal."
               + (f" Ascendente da revolução: {rs['asc']}." if rs["asc"] else ""), ini, ini + datetime.timedelta(minutes=30))


def fmt_ics(dados, pesos=None):
    hoje = _hoje(dados)
    modo = dados["modo"]
    if modo == "natal":
        nome = dados["pessoa"]["nome"] or "Você"
        ev = _eventos_transitos(nome, dados, hoje) + _eventos_ceu(hoje) + [_evento_revolucao(nome, dados, hoje)]
        cal = f"ASTRAL · {nome} · próximos 12 meses"
    elif modo == "dia":
        nat = dados["natal"]
        nome = nat["pessoa"]["nome"] or "Você"
        fu = dados["fuso_usado"]
        a, m, d = [int(x) for x in dados["data"].split("-")]
        hh, mm = [int(x) for x in dados["hora"].split(":")]
        ini = datetime.datetime(a, m, d, hh, mm) - datetime.timedelta(hours=fu)
        areas = "; ".join(f"{k}: {v['nota']} ({v['faixa']})" for k, v in dados["areas"].items())
        ev = [_ev(f"Compromisso de {nome} (ASTRAL)", f"{dados['fase_lua']['nome']}, Lua em {E.SIGNOS[dados['lua_signo']][0]}. Áreas: {areas}.", ini)]
        mh = int(dados["melhor_hora"]["hora"][:2])
        ini2 = datetime.datetime(a, m, d, mh) - datetime.timedelta(hours=fu)
        ev.append(_ev(f"Melhor horário pela Lua (nota {dados['melhor_hora']['nota']})", "Janela mais favorável do dia pela posição da Lua.", ini2))
        voc = dados.get("lua_fora_de_curso")
        if voc:
            vi = datetime.datetime.strptime(voc["inicio"], "%Y-%m-%d %H:%M") - datetime.timedelta(hours=fu)
            vf = datetime.datetime.strptime(voc["fim"], "%Y-%m-%d %H:%M") - datetime.timedelta(hours=fu)
            ev.append(_ev("Lua fora de curso", voc["texto"] + ". Tradição: evitar começar coisas novas nesse intervalo.", vi, vf))
        cal = f"ASTRAL · dia {dados['data']} · {nome}"
    else:
        ev = []
        for (nome, mapa), pref in zip(_mapas(dados), ("A", "B")):
            ev += _eventos_transitos(nome, mapa, hoje, alvos=("sol", "lua", "ven", "mar"), prefixo=f"[{nome}] ")
            ev.append(_evento_revolucao(nome, mapa, hoje))
        ev += [e for e in _eventos_ceu(hoje) if "Lua" in e["resumo"] and ("nova" in e["resumo"] or "cheia" in e["resumo"])]
        cal = f"ASTRAL · {dados['A']['pessoa']['nome']} & {dados['B']['pessoa']['nome']}"
    ev.sort(key=lambda e: (e["ini"] if isinstance(e["ini"], datetime.datetime) else datetime.datetime.combine(e["ini"], datetime.time())))
    return "ics", _ics_texto(ev, cal)


# =============================================================================================== AAF (troca de mapas)
def _aaf_coord(v, pos, neg, larg):
    s = pos if v >= 0 else neg
    v = abs(v)
    g = int(v)
    m = int(round((v - g) * 60))
    if m == 60:
        g, m = g + 1, 0
    return f"{g:0{larg}d}{s}{m:02d}"


def _aaf_fuso(pessoa, data, fuso_usado):
    """(fuso padrão, flag de horário de verão)."""
    zona = pessoa.get("zona")
    if not zona:
        return fuso_usado, 0
    a, m, d = [int(x) for x in data.split("-")]
    outro = datetime.date(a, m, d) + datetime.timedelta(days=182)
    f2 = E.fuso_local(zona, outro.year, outro.month, outro.day, 12.0)[0]
    padrao = min(fuso_usado, f2 if f2 is not None else fuso_usado)
    return padrao, int(fuso_usado > padrao)


def _aaf_par(nome, sexo, data, hora, cidade, lat, lon, jd, fuso_usado, pessoa):
    partes = (nome or "Pessoa").replace(",", " ").split()
    primeiro, sobrenome = partes[0], (" ".join(partes[1:]) or "*")
    a, m, d = [int(x) for x in data.split("-")]
    cid = (cidade or "local").replace(",", " ")
    if " - " in cid:
        c, uf = cid.rsplit(" - ", 1)
        local = f"{c},{uf} ({'PT' if uf == 'PT' else 'BR'})"
    else:
        local = f"{cid},(BR)"
    padrao, dst = _aaf_fuso(pessoa, data, fuso_usado)
    hz = abs(padrao)
    tz = f"{int(hz)}h{'w' if padrao < 0 else 'e'}{int(round((hz - int(hz)) * 60)):02d}"
    sx = {"M": "m", "F": "f"}.get((sexo or "").upper()[:1], "*")
    a93 = f"#A93:{sobrenome},{primeiro},{sx},{d}.{m}.{a},{hora or '12:00'},{local}"
    b93 = f"#B93:{jd:.5f},{_aaf_coord(lat, 'n', 's', 2)},{_aaf_coord(lon, 'e', 'w', 3)},{tz},{dst}"
    return [a93, b93]


def _aaf_mapa(mapa):
    p = mapa["pessoa"]
    return _aaf_par(p["nome"], p.get("sexo"), p["data"], p.get("hora"), p.get("cidade"), float(p["lat"]), float(p["lon"]), mapa["jd_ut"],
                    mapa["fuso_usado"], p)


def fmt_aaf(dados, pesos=None):
    L = ["#: AAF (Astrodienst Astrological Format) gerado pelo ASTRAL. #A93 = dados de nascimento; #B93 = dia juliano (UT), latitude,",
         "#: longitude, fuso padrão e horário de verão (1 = sim). Importa em Astrolog, Solar Fire, Stellium e outros."]
    if dados["modo"] == "natal":
        L += _aaf_mapa(dados)
        if not dados["hora_conhecida"]:
            L.append("#: hora desconhecida: gravado 12:00")
    elif dados["modo"] == "dia":
        nat = dados["natal"]
        L += _aaf_mapa(nat)
        p = nat["pessoa"]
        L += _aaf_par("Momento " + dados["data"], None, dados["data"], dados["hora"], p.get("cidade"), float(p["lat"]), float(p["lon"]),
                      dados["jd_ut"], dados["fuso_usado"], p)
    else:
        L += _aaf_mapa(dados["A"]) + _aaf_mapa(dados["B"])
    return "aaf", "\n".join(L) + "\n"


# =============================================================================================== A4 para impressão
CLARO = F.CLARO


def _roda_embutida(dados, x, y, lado, claro=False):
    s = F.roda_svg(dados, 720, nomes=True)
    s = s.replace('width="720" height="720"', f'x="{x}" y="{y}" width="{lado}" height="{lado}"', 1)
    if claro:
        for a, b in CLARO.items():
            s = s.replace(a, b)
    return s


def _linhas_blocos(B, largura, max_itens=6):
    """Texto simples (linhas já quebradas) a partir dos blocos."""
    out = []
    for b in B:
        t = b["tipo"]
        if t in ("identidade", "palavras", "curva"):
            continue
        if b.get("titulo"):
            out.append(("t", b["titulo"]))
        if t == "paragrafo":
            out += [("n", x) for x in textwrap.wrap(b["texto"], largura)]
        elif t == "lista":
            for _, x in b["itens"][:max_itens]:
                w = textwrap.wrap("• " + x, largura)
                out += [("n", w[0])] + [("n", "  " + z) for z in w[1:]]
        elif t == "quadro" and isinstance(b["itens"], dict):
            for k, v in list(b["itens"].items())[:max_itens]:
                out += [("n", z) for z in textwrap.wrap(f"{k}: {v if not isinstance(v, list) else ', '.join(v)}", largura)]
        elif t == "barras":
            out += [("n", f"{k}: {v:g}") for k, v, _ in b["itens"]]
        elif t == "tabela":
            for l in b["linhas"][:14]:
                out += [("n", z) for z in textwrap.wrap(" · ".join(str(c) for c in l[:4]), largura)]
        elif t == "aviso":
            for x in b["itens"][:4]:
                out += [("a", z) for z in textwrap.wrap(x, largura)]
        out.append(("n", ""))
    return out


def fmt_a4(dados, pesos=None):
    B = D.blocos(dados, pesos)
    idn = next(b for b in B if b["tipo"] == "identidade")
    W, H = 2100, 2970                        # décimos de milímetro
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 {W} {H}" font-family="Georgia, serif">',
         f'<rect width="{W}" height="{H}" fill="#ffffff"/>',
         f'<text x="{W / 2}" y="140" text-anchor="middle" font-size="78" fill="#3b2f73">{ESC(idn["titulo"])}</text>',
         f'<text x="{W / 2}" y="215" text-anchor="middle" font-size="44" fill="#4a4270">{ESC(idn["nome"])} · {ESC(idn["nascimento"])}</text>']
    linha_id = " · ".join(f'{x["rotulo"]}: {x["valor"]}' for x in (idn["solar"], idn["lunar"], idn["ascendente"]) if x)
    o.append(f'<text x="{W / 2}" y="280" text-anchor="middle" font-size="36" fill="#2a2440">{ESC(linha_id)}</text>')
    o.append(_roda_embutida(dados, 550, 320, 1000, claro=True))
    linhas = _linhas_blocos(B, 52)
    col, y, x0 = 0, 1400, 140
    for tipo, txt in linhas:
        if y > H - 120:
            col += 1
            y = 1400
            if col > 1:
                o.append(f'<text x="{W - 140}" y="{H - 60}" text-anchor="end" font-size="26" fill="#777">continua no relatório completo (formato ficha ou PDF)</text>')
                break
        x = x0 + col * 960
        cor, tam = {"t": ("#3b2f73", 34), "n": ("#222222", 27), "a": ("#666666", 23)}[tipo]
        if txt:
            o.append(f'<text x="{x}" y="{y}" font-size="{tam}" fill="{cor}"{" font-weight=\"bold\"" if tipo == "t" else ""}>{ESC(txt)}</text>')
        y += tam + 12
    o.append(f'<text x="{W / 2}" y="{H - 25}" text-anchor="middle" font-size="22" fill="#888">ASTRAL · leitura de reflexão (astrologia não é ciência exata) · gerado offline</text></svg>')
    return "svg", "".join(o)


# =============================================================================================== Carrossel (zip de imagens quadradas)
def _slide(n, total, titulo, linhas, extra=""):
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080" viewBox="0 0 1080 1080" font-family="Georgia, serif">',
         '<rect width="1080" height="1080" fill="#1d1a33"/>', '<rect x="30" y="30" width="1020" height="1020" rx="36" fill="none" stroke="#8f7fc0" stroke-opacity=".6"/>',
         f'<text x="540" y="140" text-anchor="middle" font-size="54" fill="#c9b8f2">{ESC(titulo)}</text>']
    y = 240
    for tipo, txt in linhas[:15]:
        tam, cor = (44, "#e8d28a") if tipo == "t" else (38, "#ece8f6")
        if txt:
            o.append(f'<text x="90" y="{y}" font-size="{tam}" fill="{cor}">{ESC(txt)}</text>')
        y += tam + 14
    o.append(extra)
    o.append(f'<text x="540" y="1035" text-anchor="middle" font-size="26" fill="#b9b2dc">{n}/{total} · ASTRAL</text></svg>')
    return "".join(o)


def fmt_carrossel(dados, pesos=None):
    B = D.blocos(dados, pesos)
    idn = next(b for b in B if b["tipo"] == "identidade")
    capa = [("t", "")] + [("t", f'{x["rotulo"]}: {x["valor"]}') for x in (idn["solar"], idn["lunar"], idn["ascendente"]) if x] + [("n", ""), ("n", idn["nascimento"][:40])]
    slides = [("☾ " + idn["titulo"] + " ☽", capa, ""), (idn["nome"][:30], [], _roda_embutida(dados, 140, 170, 800))]
    for b in B:
        if b["tipo"] in ("paragrafo", "lista", "barras", "quadro") and b.get("titulo") and len(slides) < 9:
            ls = [x for x in _linhas_blocos([dict(b, titulo="")], 40, 6) if x[1]]
            if ls:
                slides.append((b["titulo"][:30], ls, ""))
    slides.append(("Para lembrar", [("n", z) for z in textwrap.wrap(F.fmt_frase(dados)[1], 40)] + [("n", ""), ("a", "Leitura de reflexão:"), ("a", "astrologia não é ciência exata.")], ""))
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for i, (t, ls, ex) in enumerate(slides, 1):
            z.writestr(f"slide_{i:02d}.svg", _slide(i, len(slides), t, ls, ex))
        z.writestr("LEIA-ME.txt", "Carrossel do ASTRAL: abra os slides na ordem (slide_01, slide_02...). São imagens SVG 1080×1080;\r\n"
                                  "para postar, abra no navegador e salve como imagem, ou use um conversor SVG→PNG.\r\n")
    return "zip", buf.getvalue()


# =============================================================================================== Linha do tempo
COR_PLANETA = {"Sol": "#e8c46a", "Lua": "#c9cfe0", "Mercúrio": "#9ec4dc", "Vênus": "#e2a8c4", "Marte": "#e08a7a", "Júpiter": "#a8b88a", "Saturno": "#9a90b8"}


def _simb_html(simbolos, cor="#ece8f6"):
    return f'<span style="font-family:\'Segoe UI Symbol\',Arial,sans-serif;color:{cor}">{simbolos}</span>'


TOM_COR = {1: "#8fb8e4", 0: "#e0c576", -1: "#e59aa8"}      # harmonia, fusão/intensidade, tensão
TOM_NOME = {1: "apoio e abertura", 0: "intensidade (fusão)", -1: "pressão que pede ajuste"}
TOM_ICONE = {1: "▲", 0: "◆", -1: "▼"}


def _legenda_ano(casal, nomes_cores):
    it = [(f'<svg width="38" height="14"><rect x="1" y="2" width="36" height="10" rx="5" fill="{TOM_COR[1]}" fill-opacity=".85"/></svg>', "Barra azul = período de apoio e abertura"),
          (f'<svg width="38" height="14"><rect x="1" y="2" width="36" height="10" rx="5" fill="{TOM_COR[0]}" fill-opacity=".85"/></svg>', "Barra dourada = período intenso (fusão)"),
          (f'<svg width="38" height="14"><rect x="1" y="2" width="36" height="10" rx="5" fill="{TOM_COR[-1]}" fill-opacity=".85"/></svg>', "Barra rosa = período de pressão que pede ajuste"),
          ('<svg width="38" height="14"><rect x="1" y="2" width="36" height="10" rx="5" fill="#8d87aa" fill-opacity=".8"/></svg>', "Barra cinza ℞ = planeta retrógrado: revisar, não ter pressa"),
          ('<svg width="20" height="16"><circle cx="10" cy="8" r="6" fill="#f2dd8f" stroke="#1b1830" stroke-width="2"/></svg>', "Bolinha amarela = o dia EXATO, o pico do trânsito (quando ele é mais forte)"),
          ('<svg width="20" height="16"><line x1="10" y1="0" x2="10" y2="16" stroke="#ffffff" stroke-width="2" stroke-dasharray="3 2"/></svg>', "Linha branca = hoje")]
    if casal:
        it += [(f'<svg width="14" height="14"><circle cx="7" cy="7" r="6" fill="{c}"/></svg>', f"Ponto de cor = {n}") for n, c in nomes_cores]
    s = "".join(f'<div class="lg">{i}<span>{ESC(t)}</span></div>' for i, t in it)
    simb = ("<div class='lg2'><b>Como ler os símbolos:</b> "
            f"{_simb_html('☉')} Sol · {_simb_html('☽')} Lua · {_simb_html('☿')} Mercúrio · {_simb_html('♀')} Vênus · {_simb_html('♂')} Marte · {_simb_html('♃')} Júpiter · "
            f"{_simb_html('♄')} Saturno · {_simb_html('♅')} Urano · {_simb_html('♆')} Netuno · {_simb_html('♇')} Plutão · AC Ascendente · MC Meio do Céu<br>"
            f"{_simb_html('☌')} encontro (fusão) · {_simb_html('△')} trígono (fluxo fácil) · {_simb_html('⚹')} sextil (oportunidade) · "
            f"{_simb_html('□')} quadratura (tensão que move) · {_simb_html('☍')} oposição (equilíbrio entre dois lados)</div>")
    return f'<div class="tl-leg">{s}</div>{simb}'


CSS_TL = """
.tl-leg{display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:8px 18px;margin:4px 0 12px}
.tl-leg .lg{display:flex;align-items:center;gap:10px;font-size:15.5px;color:#d9d3f0}
.lg2{font-size:15.5px;line-height:1.9;color:#cfc8ef;background:#1c1838;border:1px solid #4a4079;border-radius:12px;padding:10px 14px;margin-bottom:6px}
.lg2 b{color:#e8d28a}
.tl-cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:12px}
.tl-c{background:linear-gradient(170deg,#272150,#1c1838);border:1px solid #5d5090;border-left:6px solid var(--c);border-radius:14px;padding:12px 14px}
.tl-c .s{font-size:30px;letter-spacing:4px;font-family:'Segoe UI Symbol',Arial,sans-serif;color:#f3eefc}
.tl-c .n{font-size:17px;color:#f3eefc;margin-top:2px}.tl-c .d{font-size:15px;color:#e8d28a;margin:3px 0}
.tl-c .t{font-size:15px;color:#cfc8ef;line-height:1.45}
.tl-c .k{display:inline-block;font-size:12.5px;letter-spacing:1px;text-transform:uppercase;color:#1b1830;background:var(--c);border-radius:8px;padding:1px 8px;margin-bottom:4px}
"""


def _linha_ano(dados, hoje):
    from . import previsao as PV
    fim = hoje + datetime.timedelta(days=365)
    barras = []          # (ini, fim, exato, símbolos, nome por extenso, cor, tom, frase, dono)
    pessoas = ["#a99be6", "#e8a77c"]
    casal = dados["modo"] == "casal"
    nomes_cores = []
    for k, (nome, mapa) in enumerate(_mapas(dados)):
        nomes_cores.append((nome, pessoas[k]))
        for e in PV.transitos_ativos(mapa, hoje, antes=60, depois=365, passo=2):
            if e["fim"] < hoje or e["ini"] > fim:
                continue
            if casal and e["alvo"] not in ("sol", "lua", "ven", "mar", "asc"):
                continue
            tom = T.ASPECTO_TOM[e["aspecto"]]
            tom = 1 if tom > 0 else (0 if tom == 0 else -1)
            simb = f'{D.GLIFOS[e["planeta"]]}{F.VS} {D.GLIFO_ASP[e["aspecto"]]} {D.GLIFOS[e["alvo"]]}{F.VS if e["alvo"] not in ("asc", "mc") else ""}'
            ext = f'{D.NOMES[e["planeta"]]} · {D.NOME_ASP[e["aspecto"]]} · {D.NOMES[e["alvo"]]}'
            barras.append((max(e["ini"], hoje), min(e["fim"], fim), e["exato"], simb, ext, TOM_COR[tom], tom, PV.frase_transito(e), nome if casal else "", pessoas[k] if casal else None))
    ret = {}
    a, m = hoje.year, hoje.month
    for _ in range(13):
        for d, nome, obs in PV.calendario_mes(a, m):
            for pl in ("Mercúrio", "Vênus", "Marte"):
                if nome == f"{pl} fica retrógrado":
                    ret.setdefault(pl, []).append([d, None])
                if nome == f"{pl} volta a andar direto":
                    if ret.get(pl) and ret[pl][-1][1] is None:
                        ret[pl][-1][1] = d
                    else:
                        ret.setdefault(pl, []).append([hoje, d])
        m += 1
        if m > 12:
            a, m = a + 1, 1
    glifo_pl = {"Mercúrio": "☿", "Vênus": "♀", "Marte": "♂"}
    for pl, ps in ret.items():
        for i, f in ps:
            f = f or fim
            if f >= hoje and i <= fim:
                barras.append((max(i, hoje), min(f, fim), None, f"{glifo_pl[pl]}{F.VS} ℞", f"{pl} retrógrado", "#8d87aa", None,
                               "Fase de revisar, confirmar por escrito e não ter pressa para começar coisas novas com esse assunto.", "", None))
    barras.sort(key=lambda b: b[0])
    W, esq, alt = 980, 310, 40
    topo = 64
    H = topo + alt * max(1, len(barras)) + 24
    x = lambda d: esq + (d - hoje).days / 365.0 * (W - esq - 24)
    o = [f'<svg viewBox="0 0 {W} {H}" width="100%" role="img" aria-label="linha do tempo de 12 meses" font-family="Segoe UI, Arial">']
    for i in range(len(barras)):
        if i % 2 == 0:
            o.append(f'<rect x="0" y="{topo + i * alt}" width="{W}" height="{alt}" fill="#ffffff" fill-opacity=".035"/>')
    mes = (hoje.replace(day=1))
    for k in range(13):
        d = (mes + datetime.timedelta(days=32 * k)).replace(day=1)
        if hoje <= d <= fim:
            o.append(f'<line x1="{x(d):.1f}" y1="{topo - 14}" x2="{x(d):.1f}" y2="{H - 8}" stroke="#4a4079"/>'
                     f'<text x="{x(d) + 4:.1f}" y="{topo - 22}" font-size="17" fill="#cfc8ef" font-weight="600">{NOME_MES[d.month - 1]}</text>'
                     f'<text x="{x(d) + 4:.1f}" y="{topo - 6}" font-size="12" fill="#9f96c9">{d.year}</text>')
    for i, (a_, b_, ex, simb, ext, cor, tom, desc, dono, cdono) in enumerate(barras):
        y = topo + i * alt
        if cdono:
            o.append(f'<circle cx="14" cy="{y + alt / 2:.1f}" r="6" fill="{cdono}"><title>{ESC(dono)}</title></circle>')
        o.append(f'<text x="{esq - 12}" y="{y + alt / 2 + 8:.1f}" font-size="27" fill="#f3eefc" text-anchor="end" font-family="Segoe UI Symbol, Arial">{ESC(simb)}</text>'
                 f'<text x="{28 if cdono else 10}" y="{y + alt / 2 + 5:.1f}" font-size="15" fill="#b9b2dc">{ESC(ext[:27])}</text>'
                 f'<rect x="{x(a_):.1f}" y="{y + 7}" width="{max(5, x(b_) - x(a_)):.1f}" height="{alt - 14}" rx="9" fill="{cor}" fill-opacity=".85">'
                 f'<title>{ESC(ext)}: {a_:%d/%m/%Y} a {b_:%d/%m/%Y}. {ESC(desc)}</title></rect>')
        if ex and hoje <= ex <= fim:
            o.append(f'<circle cx="{x(ex):.1f}" cy="{y + alt / 2:.1f}" r="8" fill="#f2dd8f" stroke="#1b1830" stroke-width="2.5"><title>Dia exato: {ex:%d/%m/%Y}</title></circle>')
    o.append(f'<line x1="{x(hoje):.1f}" y1="{topo - 14}" x2="{x(hoje):.1f}" y2="{H - 8}" stroke="#ffffff" stroke-width="2" stroke-dasharray="5 4"/>'
             f'<text x="{x(hoje) + 6:.1f}" y="{H - 10}" font-size="13" fill="#ffffff">hoje</text></svg>')
    cards = []
    for a_, b_, ex, simb, ext, cor, tom, desc, dono, cdono in barras:
        k = TOM_NOME[tom] if tom is not None else "retrógrado ℞"
        cards.append(f'<div class="tl-c" style="--c:{cor}"><span class="k">{ESC(k)}</span><div class="s">{ESC(simb)}</div><div class="n">{ESC(ext)}'
                     + (f' · {ESC(dono)}' if dono else "") + f'</div><div class="d">{a_:%d/%m/%Y} a {b_:%d/%m/%Y}' + (f' · pico em {ex:%d/%m} ●' if ex else "") + f'</div><div class="t">{ESC(desc)}</div></div>')
    return "".join(o), '<div class="tl-cards">' + "".join(cards) + "</div>", len(barras), _legenda_ano(casal, nomes_cores)


COR_HORA = {"Sol": "#e8c46a", "Lua": "#c9cfe0", "Mercúrio": "#9ec4dc", "Vênus": "#e2a8c4", "Marte": "#e08a7a", "Júpiter": "#a8b88a", "Saturno": "#9a90b8"}
GLIFO_HORA = {"Sol": "☉", "Lua": "☽", "Mercúrio": "☿", "Vênus": "♀", "Marte": "♂", "Júpiter": "♃", "Saturno": "♄"}
HORA_DICA = {"Sol": "autoridade, brilhar, decisões", "Lua": "emoções, casa, família", "Mercúrio": "conversar, estudar, contratos", "Vênus": "amor, beleza, dinheiro fácil",
             "Marte": "ação, coragem, esforço físico", "Júpiter": "crescer, investir, viajar", "Saturno": "disciplina, trabalho duro, limites"}


def _linha_dia(dados):
    from . import eletiva as EL
    nat = dados["natal"]
    lat, lon, fu = float(nat["pessoa"]["lat"]), float(nat["pessoa"]["lon"]), dados["fuso_usado"]
    horas, nasc, por = EL.horas_planetarias(dados["data"], lat, lon, fu)
    W, esq = 980, 100
    x = lambda minutos: esq + max(0, min(1440, minutos)) / 1440.0 * (W - esq - 24)
    o = [f'<svg viewBox="0 0 {W} 400" width="100%" role="img" aria-label="linha do tempo do dia" font-family="Segoe UI, Arial">']
    for h in range(0, 25, 2):
        o.append(f'<line x1="{x(h * 60):.1f}" y1="34" x2="{x(h * 60):.1f}" y2="372" stroke="#4a4079"/><text x="{x(h * 60):.1f}" y="24" font-size="16" fill="#cfc8ef" text-anchor="middle">{h:02d}h</text>')
    ant = (datetime.date.fromisoformat(dados["data"]) - datetime.timedelta(days=1)).isoformat()
    horas_ant = EL.horas_planetarias(ant, lat, lon, fu)[0]
    n_horas = 0
    for h in [dict(z, ini=z["ini"] - 1440, fim=z["fim"] - 1440) for z in horas_ant[12:]] + horas:
        if h["fim"] <= 0 or h["ini"] >= 1440:
            continue
        n_horas += 1
        a, b = x(h["ini"]), x(h["fim"])
        o.append(f'<rect x="{a:.1f}" y="44" width="{max(1, b - a):.1f}" height="64" fill="{COR_HORA[h["planeta"]]}" fill-opacity=".6" stroke="#1b1830" stroke-width="2">'
                 f'<title>Hora de {h["planeta"]}: {EL._min(h["ini"])}–{EL._min(h["fim"])}. {HORA_DICA[h["planeta"]]}</title></rect>')
        if b - a > 30:
            o.append(f'<text x="{(a + b) / 2:.1f}" y="84" font-size="26" fill="#1b1830" text-anchor="middle" font-family="Segoe UI Symbol, Arial">{GLIFO_HORA[h["planeta"]]}</text>')
    o.append(f'<text x="{esq - 10}" y="72" font-size="14" fill="#ece8f6" text-anchor="end">Hora do</text><text x="{esq - 10}" y="90" font-size="14" fill="#ece8f6" text-anchor="end">planeta</text>')
    voc = dados.get("lua_fora_de_curso")
    if voc:
        d0 = datetime.datetime.fromisoformat(dados["data"])
        vi = (datetime.datetime.strptime(voc["inicio"], "%Y-%m-%d %H:%M") - d0).total_seconds() / 60
        vf = (datetime.datetime.strptime(voc["fim"], "%Y-%m-%d %H:%M") - d0).total_seconds() / 60
        if vf > 0 and vi < 1440:
            o.append(f'<rect x="{x(vi):.1f}" y="128" width="{max(3, x(vf) - x(vi)):.1f}" height="34" rx="6" fill="#e59aa8" fill-opacity=".75"><title>{ESC(voc["texto"])}</title></rect>'
                     f'<text x="{(x(max(vi, 0)) + x(min(vf, 1440))) / 2:.1f}" y="150" font-size="14" fill="#1b1830" text-anchor="middle">Lua fora de curso</text>')
    o.append(f'<text x="{esq - 10}" y="150" font-size="14" fill="#ece8f6" text-anchor="end">Lua vazia?</text>')
    base, alto = 365, 190
    pts = " ".join(f"{x(i * 60 + 30):.1f},{base - c['nota'] * (base - alto) / 100:.1f}" for i, c in enumerate(dados["curva"]))
    o.append(f'<line x1="{esq}" y1="{base - 50 * (base - alto) / 100:.1f}" x2="{W - 24}" y2="{base - 50 * (base - alto) / 100:.1f}" stroke="#ffffff40" stroke-dasharray="3 5"/>'
             f'<text x="{esq - 10}" y="{base - 50 * (base - alto) / 100 + 5:.1f}" font-size="13" fill="#b9b2dc" text-anchor="end">50 = neutro</text>'
             f'<polyline points="{pts}" fill="none" stroke="#c4b5f5" stroke-width="4" stroke-linejoin="round"/>'
             f'<text x="{esq - 10}" y="{alto + 6}" font-size="14" fill="#ece8f6" text-anchor="end">Nota da</text><text x="{esq - 10}" y="{alto + 24}" font-size="14" fill="#ece8f6" text-anchor="end">Lua (0–100)</text>')
    hh, mm = [int(v) for v in dados["hora"].split(":")]
    o.append(f'<line x1="{x(hh * 60 + mm):.1f}" y1="34" x2="{x(hh * 60 + mm):.1f}" y2="376" stroke="#f2dd8f" stroke-width="3"/>'
             f'<circle cx="{x(hh * 60 + mm):.1f}" cy="34" r="8" fill="#f2dd8f"/>'
             f'<text x="{min(x(hh * 60 + mm) + 10, W - 190):.1f}" y="176" font-size="16" fill="#f2dd8f" font-weight="600">compromisso às {dados["hora"]}</text>')
    o.append("</svg>")
    leg_h = "".join(f'<div class="lg"><svg width="26" height="16"><rect width="26" height="16" rx="4" fill="{COR_HORA[p]}" fill-opacity=".7"/></svg><span>{GLIFO_HORA[p]} {p}: {HORA_DICA[p]}</span></div>' for p in COR_HORA)
    legenda = (f'<div class="tl-leg">{leg_h}'
               '<div class="lg"><svg width="26" height="16"><rect width="26" height="16" rx="4" fill="#e59aa8" fill-opacity=".75"/></svg><span>Lua fora de curso: bom para descansar e concluir, ruim para começar algo importante</span></div>'
               '<div class="lg"><svg width="26" height="16"><polyline points="0,12 8,6 16,10 26,2" fill="none" stroke="#c4b5f5" stroke-width="3"/></svg><span>Linha lilás: a nota da Lua hora a hora (acima de 50 = favorável)</span></div>'
               '<div class="lg"><svg width="26" height="16"><line x1="13" y1="0" x2="13" y2="16" stroke="#f2dd8f" stroke-width="3"/></svg><span>Linha amarela: a hora do seu compromisso</span></div></div>')
    lista = (f'<div class="tl-c" style="--c:#e8c46a"><span class="k">Sol</span><div class="n">Sol nasce {EL._min(nasc)} e se põe {EL._min(por)}</div><div class="t">As horas planetárias dividem o dia (e a noite) em 12 partes desiguais.</div></div>'
             f'<div class="tl-c" style="--c:#8fb8e4"><span class="k">Melhor hora</span><div class="n">{dados["melhor_hora"]["hora"]}</div><div class="t">É onde a Lua dá a nota mais alta do dia.</div></div>'
             f'<div class="tl-c" style="--c:#e59aa8"><span class="k">Hora delicada</span><div class="n">{dados["pior_hora"]["hora"]}</div><div class="t">Evite decisões grandes aqui, se puder.</div></div>'
             + (f'<div class="tl-c" style="--c:#e59aa8"><span class="k">Lua fora de curso</span><div class="t">{ESC(voc["texto"])}</div></div>' if voc else ""))
    return "".join(o), '<div class="tl-cards">' + lista + "</div>", n_horas, legenda


def fmt_linha_tempo(dados, pesos=None):
    idn = _titulo(dados)
    if dados["modo"] == "dia":
        svg, lista, n, legenda = _linha_dia(dados)
        tit = f"Linha do tempo do dia {dados['data'][8:]}/{dados['data'][5:7]}/{dados['data'][:4]}"
        como = "Cada faixa colorida do alto é uma hora planetária (a ‘hora do planeta’). A linha lilás é a nota da Lua; acima de 50 é favorável."
    else:
        svg, lista, n, legenda = _linha_ano(dados, _hoje(dados))
        tit = "Linha do tempo dos próximos 12 meses"
        como = "Cada linha é um trânsito (um planeta do céu de hoje tocando um ponto do seu mapa). A barra mostra de quando a quando ele está ativo."
    corpo = (f'<div class="cartao"><h1 class="titulo">{ESC(tit)}</h1><div class="sub">{ESC(idn["nome"])}</div>'
             f'<div class="caixa"><h2>Como ler</h2><p style="font-size:17px">{ESC(como)}</p>{legenda}</div>'
             f'<div class="caixa" data-itens="{n}" style="margin-top:14px;overflow-x:auto"><div style="min-width:760px">{svg}</div></div>'
             f'<div class="caixa" style="margin-top:14px"><h2>Detalhes, em palavras simples</h2>{lista}</div>'
             f'<p class="aviso" style="text-align:center">Passe o mouse (ou toque) nas barras para ver o detalhe. Leitura de reflexão, não previsão.</p></div>')
    return "html", F._pagina(tit + " · " + idn["nome"], corpo, CSS_TL)


# =============================================================================================== Áudio narrado
def _roteiro(dados):
    B = {b["id"]: b for b in D.blocos(dados)}
    i = B["identidade"]
    if dados["modo"] == "natal":
        partes = [f"Mapa astral de {i['nome']}.", f"Sol em {i['solar']['valor']}, Lua em {i['lunar']['valor']}"
                  + (f", ascendente em {i['ascendente']['valor']}." if i["ascendente"] else "."),
                  B["personalidade"]["texto"], "Sua força: " + B["forca"]["texto"], "Seu lado desafiador: " + B["lado"]["texto"],
                  "Conselho: " + B["conselho"]["texto"]]
    elif dados["modo"] == "dia":
        top = sorted(dados["areas"].items(), key=lambda kv: -kv[1]["nota"])
        partes = [f"{i['nome']}, o seu dia {datetime.date.fromisoformat(dados['data']):%d/%m/%Y}.", B["fase"]["texto"],
                  f"A área mais favorável é {top[0][0].lower()}, com nota {top[0][1]['nota']}. A que pede cuidado é {top[-1][0].lower()}, com nota {top[-1][1]['nota']}.",
                  B["janelas"]["texto"], (dados.get("lua_fora_de_curso") or {}).get("texto", "") + ".", "Conselho do dia: " + B["conselho"]["texto"]]
    else:
        partes = [f"{i['nome']}.", f"Compatibilidade geral de {dados['geral']} por cento.", B["relacao"]["texto"], B["forca"]["texto"],
                  B["lado"]["texto"], B["conselho"]["texto"]]
    partes.append("Lembrete: esta é uma leitura de reflexão. Astrologia não é ciência exata.")
    txt = " ".join(p for p in partes if p and p != ".")
    txt = re.sub(r"[^\w\s.,;:!?%()\-–'\"áéíóúâêôãõçàÁÉÍÓÚÂÊÔÃÕÇÀ]", " ", txt)
    return re.sub(r"\s+", " ", txt).strip()


def _falar_wav(texto):
    """Gera WAV com a voz do Windows (System.Speech/SAPI, sem internet). Devolve bytes ou None."""
    if os.name != "nt":
        return None
    with tempfile.TemporaryDirectory() as tmp:
        arq_txt, arq_wav = os.path.join(tmp, "roteiro.txt"), os.path.join(tmp, "leitura.wav")
        with open(arq_txt, "w", encoding="utf-8") as f:
            f.write(texto)
        ps = ("Add-Type -AssemblyName System.Speech;$s=New-Object System.Speech.Synthesis.SpeechSynthesizer;"
              "$v=$s.GetInstalledVoices()|Where-Object{$_.VoiceInfo.Culture.Name -eq 'pt-BR' -and $_.Enabled}|Select-Object -First 1;"
              "if($v){$s.SelectVoice($v.VoiceInfo.Name)};$s.Rate=-1;$s.SetOutputToWaveFile($env:ASTRAL_WAV);"
              "$s.Speak([IO.File]::ReadAllText($env:ASTRAL_TXT,[Text.Encoding]::UTF8));$s.Dispose()")
        try:
            subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", ps], env=dict(os.environ, ASTRAL_WAV=arq_wav, ASTRAL_TXT=arq_txt),
                           timeout=240, capture_output=True, creationflags=0x08000000)
        except Exception:
            return None
        if os.path.exists(arq_wav) and os.path.getsize(arq_wav) > 2000:
            with open(arq_wav, "rb") as f:
                return f.read()
    return None


def fmt_audio(dados, pesos=None):
    txt = _roteiro(dados)
    wav = _falar_wav(txt)
    if wav:
        return "wav", wav
    return "txt", "Roteiro para leitura em voz alta (este computador não tem a voz do Windows em português):\n\n" + txt + "\n"


# =============================================================================================== Cartão de compatibilidade
REL_SIGNOS = {0: (75, "mesmo signo: se espelham"), 1: (45, "vizinhos: ritmos diferentes"), 2: (80, "sextil: se ajudam"), 3: (35, "quadratura: atrito que faz crescer"),
              4: (90, "trígono: fluem juntos"), 5: (40, "quincúncio: ajustes constantes"), 6: (65, "opostos: se completam e se testam")}


def _rel(s1, s2):
    d = (s2 - s1) % 12
    return REL_SIGNOS[min(d, 12 - d)]


def _signo_de(mapa, pid):
    p = next((x for x in mapa["pontos"] if x["id"] == pid), None)
    return p["signo"] if p else None


def _tabela_12(pesos_signos):
    """pesos_signos: [(signo, peso)] → [(signo_alvo, nota)] para os 12 signos."""
    tot = sum(w for s, w in pesos_signos if s is not None)
    res = []
    for alvo in range(12):
        v = sum(w * _rel(s, alvo)[0] for s, w in pesos_signos if s is not None) / tot
        res.append((alvo, int(round(v))))
    return res


def _barras_html(itens):
    return "".join(f'<div class="barra"><span>{ESC(k)}</span><span class="trilho"><i style="width:{v:.0f}%"></i></span><span class="nota">{v:g}</span>'
                   f'<span class="dica">{ESC(d)}</span></div>' for k, v, d in itens)


def fmt_compat(dados, pesos=None):
    sig = E.SIGNOS
    modo = dados["modo"]
    if modo == "casal":
        A, Bm = dados["A"], dados["B"]
        na, nb = A["pessoa"]["nome"], Bm["pessoa"]["nome"]
        pares = []
        for pid, rot in (("sol", "Sol"), ("lua", "Lua"), ("ven", "Vênus"), ("mar", "Marte")):
            sa, sb = _signo_de(A, pid), _signo_de(Bm, pid)
            v, txt = _rel(sa, sb)
            pares.append((f"{rot}: {sig[sa][0]} × {sig[sb][0]}", v, txt))
        fortes = [x for x in dados["aspectos"] if x["tom"] > 0][:3]
        tens = [x for x in dados["aspectos"] if x["tom"] < 0][:3]
        corpo = (f'<div class="caixa" style="text-align:center"><h2>{ESC(na)} & {ESC(nb)}</h2><p style="font-size:64px;margin:0;color:var(--ouro)">{dados["geral"]}%</p>'
                 f'<p>{ESC(dados["relacao_sois"])}</p></div>'
                 f'<div class="grade"><div class="caixa"><h2>Áreas</h2>{_barras_html([(k, v["nota"], v["faixa"]) for k, v in dados["areas"].items()])}</div>'
                 f'<div class="caixa"><h2>Signos lado a lado</h2>{_barras_html(pares)}</div>'
                 f'<div class="caixa"><h2>O que une</h2><ul>' + "".join(f"<li>{D.NOMES[x['a']]} de {ESC(na)} {x['glifo']} {D.NOMES[x['b']]} de {ESC(nb)}</li>" for x in fortes) + "</ul></div>"
                 f'<div class="caixa"><h2>O que pede cuidado</h2><ul>' + "".join(f"<li>{D.NOMES[x['a']]} de {ESC(na)} {x['glifo']} {D.NOMES[x['b']]} de {ESC(nb)}</li>" for x in tens) + "</ul></div></div>")
        tit, nome = "Cartão de compatibilidade", f"{na} & {nb}"
    elif modo == "natal":
        nome = dados["pessoa"]["nome"]
        pes = [(_signo_de(dados, "sol"), 0.4), (_signo_de(dados, "lua"), 0.3), (_signo_de(dados, "ven"), 0.2), (_signo_de(dados, "asc"), 0.1)]
        tab = sorted(_tabela_12(pes), key=lambda x: -x[1])
        corpo = (f'<div class="caixa"><h2>Com quais signos você combina</h2><p class="aviso">Regra simples e à vista: relação entre signos (trígono 90, sextil 80, mesmo signo 75, '
                 f'opostos 65, vizinhos 45, quincúncio 40, quadratura 35), pesando Sol 40%, Lua 30%, Vênus 20% e ascendente 10%.</p>'
                 + _barras_html([(f"{sig[s][1]} {sig[s][0]}", v, _rel(_signo_de(dados, 'sol'), s)[1]) for s, v in tab]) + "</div>"
                 f'<div class="grade"><div class="caixa"><h2>Mais fácil</h2><ul>' + "".join(f"<li>{sig[s][0]}</li>" for s, v in tab[:3]) + "</ul></div>"
                 f'<div class="caixa"><h2>Pede mais conversa</h2><ul>' + "".join(f"<li>{sig[s][0]}</li>" for s, v in tab[-3:]) + "</ul></div></div>")
        tit = "Cartão de compatibilidade"
    else:
        nat = dados["natal"]
        nome = nat["pessoa"]["nome"]
        lua_d = dados["lua_signo"]
        pes_eu = [(_signo_de(nat, "sol"), .5), (_signo_de(nat, "lua"), .3), (_signo_de(nat, "ven"), .2)]
        af = int(round(sum(w * _rel(s, lua_d)[0] for s, w in pes_eu) / sum(w for _, w in pes_eu)))
        tab = sorted(_tabela_12([(lua_d, .7), (dados["sol_signo"], .3)]), key=lambda x: -x[1])
        corpo = (f'<div class="caixa" style="text-align:center"><h2>Afinidade do dia {ESC(dados["data"])}</h2><p style="font-size:64px;margin:0;color:var(--ouro)">{af}%</p>'
                 f'<p>Lua do dia em {sig[lua_d][0]} × seu Sol em {sig[nat["sol"]][0]}: {ESC(_rel(nat["sol"], lua_d)[1])}</p></div>'
                 f'<div class="grade"><div class="caixa"><h2>Áreas de relação hoje</h2>{_barras_html([(k, v["nota"], v["faixa"]) for k, v in dados["areas"].items() if k in ("Amor", "Família", "Comunicação")])}</div>'
                 f'<div class="caixa"><h2>Signos em sintonia com o dia</h2><ul>' + "".join(f"<li>{sig[s][0]} ({v})</li>" for s, v in tab[:4]) + "</ul></div></div>")
        tit = "Cartão de compatibilidade do dia"
    c = (f'<div class="cartao"><h1 class="titulo">☾ {ESC(tit)} ☽</h1><div class="sub">{ESC(nome)}</div>{corpo}'
         f'<p class="aviso" style="text-align:center;margin-top:18px">Compatibilidade é leitura simbólica: nenhuma nota decide uma relação. Gerado pelo ASTRAL.</p></div>')
    return "html", F._pagina(tit + " · " + nome, c)


REGISTRO_EXTRA = {
    "ics": ("Calendário .ics (trânsitos, Lua, retrógrados)", fmt_ics), "aaf": ("Arquivo de troca de mapa AAF (Astrolog, Solar Fire)", fmt_aaf),
    "a4": ("Folha A4 para imprimir (SVG)", fmt_a4), "carrossel": ("Carrossel de imagens quadradas (.zip)", fmt_carrossel),
    "linha_tempo": ("Linha do tempo (12 meses ou 24 horas)", fmt_linha_tempo), "audio": ("Leitura narrada (.wav, voz do Windows)", fmt_audio),
    "compat": ("Cartão de compatibilidade", fmt_compat),
}


# =============================================================================================== PDF sem biblioteca (reserva)
def pdf_simples(B):
    """PDF de texto (A4, Helvetica, acentos do português) escrito à mão, para quando o reportlab não estiver instalado
    (é o caso do ASTRAL.bat, que usa a base _NUCLEO_ROBOS). Sem internet e sem dependência."""
    linhas = []
    for tipo, txt in _linhas_blocos(B, 92, 12):
        linhas.append((tipo, txt))
    idn = next(b for b in B if b["tipo"] == "identidade")
    topo = [("T", f"{idn['titulo']} - {idn['nome']}"), ("n", idn["nascimento"])] + [("n", f"{x['rotulo']}: {x['valor']}") for x in (idn["solar"], idn["lunar"], idn["ascendente"]) if x] + [("n", "")]
    linhas = topo + linhas + [("a", "ASTRAL - leitura de reflexão (astrologia não é ciência exata). Gerado offline.")]

    def enc(s):
        s = s.replace("•", "-").replace("–", "-").replace("—", "-").replace("℞", "(R)")
        b = s.encode("cp1252", "replace")
        return b.replace(b"\\", b"\\\\").replace(b"(", b"\\(").replace(b")", b"\\)")

    paginas, atual, y = [], [], 800
    for tipo, txt in linhas:
        tam = {"T": 16, "t": 12, "n": 10, "a": 8}[tipo]
        if y < 50:
            paginas.append(atual)
            atual, y = [], 800
        fonte = "/F2" if tipo in ("T", "t") else "/F1"
        if txt:
            atual.append(b"BT " + fonte.encode() + b" %d Tf 50 %d Td (" % (tam, y) + enc(txt) + b") Tj ET")
        y -= tam + 4
    paginas.append(atual)
    objs = [b"<< /Type /Catalog /Pages 2 0 R >>", None,
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>"]
    kids = []
    for pg in paginas:
        corpo = b"\n".join(pg)
        objs.append(b"<< /Length %d >>\nstream\n" % len(corpo) + corpo + b"\nendstream")
        objs.append(b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents %d 0 R >>" % len(objs))
        kids.append(len(objs))
    objs[1] = b"<< /Type /Pages /Kids [" + b" ".join(b"%d 0 R" % k for k in kids) + b"] /Count %d >>" % len(kids)
    out = io.BytesIO()
    out.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    pos = []
    for i, o in enumerate(objs, 1):
        pos.append(out.tell())
        out.write(b"%d 0 obj\n" % i + o + b"\nendobj\n")
    xref = out.tell()
    out.write(b"xref\n0 %d\n0000000000 65535 f \n" % (len(objs) + 1) + b"".join(b"%010d 00000 n \n" % p for p in pos))
    out.write(b"trailer\n<< /Size %d /Root 1 0 R /Info << /Title (ASTRAL) /Producer (ASTRAL offline) >> >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, xref))
    return out.getvalue()


# =============================================================================================== V3 (20/11): DOIS NÍVEIS
# (a) usuário final: bonito e simples, só o que mais interessa; (b) profissional: tudo, com orbes, casas, tabelas e fontes.
FONTES_GERAIS = [
    ("Efemérides", "VSOP87D (Bretagnon & Francou, 1988) truncada; Lua: Meeus, Astronomical Algorithms, cap. 47; Plutão: Meeus cap. 37; "
                   "conferido com a Swiss Ephemeris 2.10 (até 6\" nos planetas)"),
    ("Casas", "Placidus (padrão do astro.com), Igual e Signo Inteiro; acima de 66° de latitude usa Igual"),
    ("Nodo e Lilith", "nodo verdadeiro osculante; Lilith = apogeu médio projetado na eclíptica (como a Swiss Ephemeris)"),
    ("Fusos", "IANA tzdb (pacote tzdata 2026.6), tabela local; horário de verão do Brasil 1931–2019"),
    ("Cidades", "IBGE, 5.570 municípios (github.com/kelvins/municipios-brasileiros)"),
    ("Aspectos", "conjunção/oposição 8°, quadratura/trígono 7°, sextil 5°, quincúncio 3° (×1,25 com Sol ou Lua); trânsitos: Lua 3°, pessoais 2°, lentos 1,5–2°"),
    ("Dia e hora", "horas caldeias desiguais; Lua fora de curso (Cafe Astrology); regras eletivas (Kerykeion · eletiva)"),
    ("Tarô", "Golden Dawn: arcano maior pelo signo, menor pelo decanato (regentes caldeus)"),
    ("Numerologia", "pitagórica; dia, mês e ano reduzidos à parte; mestres 11, 22, 33"),
    ("BaZi e Kua", "ano pelo Li Chun (Sol a 315°), meses pelos 12 'jie', hora solar verdadeira; Kua pela fórmula do ano e do sexo de registro"),
]


FONTES_V4 = [
    ("Védica", "ayanamsa de Lahiri = 23,857092° em J2000 + precessão geral (igual ao SIDM_LAHIRI da Swiss Ephemeris; conferido); 27 nakshatras de 13°20'; "
               "Vimshottari dasha (120 anos: Ketu 7, Vênus 20, Sol 6, Lua 10, Marte 7, Rahu 18, Júpiter 16, Saturno 19, Mercúrio 17)"),
    ("Chinesa", "ramos: choque (6 de distância), harmonia de seis (六合), trindades (三合), danos (害); Ki 9 estrelas = 11 − soma dos dígitos do ano"),
    ("Astrocartografia", "linhas MC/IC/ASC/DSC pela ascensão reta e declinação no nascimento e o tempo sideral de Greenwich; orbe de 800 km"),
    ("Ano", "trânsitos diários Sol–Plutão sobre o natal, por área; média de 7 dias; janelas acima de 58 / abaixo de 42"),
    ("Cruzado", "voto +1/0/−1 de cada tradição por área; concordam = 3 ou mais no mesmo sentido e nenhum contra"),
]


def _tab(titulo, colunas, linhas):
    return (f'<div class="caixa" style="margin-top:14px"><h2>{ESC(titulo)}</h2><div style="overflow-x:auto"><table><tr>' + "".join(f"<th>{ESC(str(c))}</th>" for c in colunas)
            + "</tr>" + "".join("<tr>" + "".join(f"<td>{ESC(str(c))}</td>" for c in l) + "</tr>" for l in linhas) + "</table></div></div>")


def _aplica(a, b, ang):
    """Aplicando ou separando, pelas velocidades do momento."""
    d0 = abs(abs(((a["lon"] - b["lon"] + 180) % 360) - 180) - ang)
    la, lb = a["lon"] + a.get("vel", 0) * 0.1, b["lon"] + b.get("vel", 0) * 0.1
    d1 = abs(abs(((la - lb + 180) % 360) - 180) - ang)
    return "aplicando" if d1 < d0 else "separando" if d1 > d0 else "fixo"


def _secao_mapa(m, rotulo):
    from . import previsao as PV
    from . import tradicoes as TR
    pe = m["pessoa"]
    h = []
    h.append(_tab(f"{rotulo}: dados de entrada", ["Campo", "Valor"], [
        ["Data e hora local", f"{pe['data']} {pe.get('hora') or '(hora desconhecida)'}"], ["Local", f"{pe.get('cidade')} ({float(pe['lat']):.4f}; {float(pe['lon']):.4f})"],
        ["Fuso usado", f"UTC {m['fuso_usado']:+g}"], ["Fuso histórico", m.get("fuso_texto") or "—"], ["Dia juliano (UT)", m["jd_ut"]],
        ["Casas", m["sistema_casas"] or "sem hora: sem casas"], ["Versão do cálculo", "; ".join(f"{k}: {v}" for k, v in (m.get("versao_calculo") or {}).items())]]))
    by = {p["id"]: p for p in m["pontos"]}
    h.append(_tab(f"{rotulo}: posições (eclíptica aparente, tropical)", ["Ponto", "Longitude", "Signo e grau", "Casa", "Velocidade °/dia", "℞"],
                  [[p["nome"], f"{p['lon']:.4f}°", f"{E.fmt_grau(p['lon'], True)} {p['signo_nome']}", p["casa"] or "–", f"{p['vel']:+.4f}", "℞" if p["retro"] else ""]
                   for p in m["pontos"]]))
    if m["cuspides"]:
        h.append(_tab(f"{rotulo}: cúspides", ["Casa", "Começa em", "Tema"], [[i + 1, f"{E.fmt_grau(c, True)} {E.SIGNOS[E.signo_idx(c)][0]}", T.CASA_TEMA[i + 1]]
                                                                                for i, c in enumerate(m["cuspides"])]))
    h.append(_tab(f"{rotulo}: aspectos (todos)", ["Ponto", "Aspecto", "Ponto", "Orbe", "Movimento", "Força"],
                  [[D.NOMES[x["a"]], f"{x['nome']} {x['glifo']}", D.NOMES[x["b"]], E.fmt_grau(x["orbe"], True), _aplica(by[x["a"]], by[x["b"]], D.ANGULOS[x["tipo"]]),
                    f"{x['forca']:.2f}"] for x in m["aspectos"]]))
    conf = PV.configuracoes(m)
    if conf:
        h.append(_tab(f"{rotulo}: configurações", ["Figura", "Pontos", "Leitura"], conf))
    n = TR.numerologia(pe.get("nome_registro") or pe["nome"], pe["data"])
    h.append(_tab(f"{rotulo}: numerologia (nome usado: {' '.join(p['palavra'] for p in n['palavras'])})", ["Número", "Conta", "Valor"],
                  [[k, n[c]["conta"], n[c]["valor"]] for k, c in (("Caminho de vida", "caminho_de_vida"), ("Expressão", "expressao"), ("Alma", "alma"),
                                                                    ("Personalidade", "personalidade"), ("Ano pessoal", "ano_pessoal"))]))
    b = TR.bazi(pe["data"], pe.get("hora"), pe["lon"], m["fuso_usado"])
    linhas = [[k, v["tronco"] + v["ramo"], f"{v['elemento']} {v['polaridade']}", v["animal"]] for k, v in b["pilares"].items()]
    h.append(_tab(f"{rotulo}: BaZi (Li Chun {b['li_chun']}; {b.get('hora_conta', 'sem hora')})", ["Pilar", "Tronco e ramo", "Elemento", "Animal"], linhas))
    if pe.get("sexo"):
        k = TR.kua(pe["data"], pe["sexo"])
        h.append(_tab(f"{rotulo}: Kua {k['kua']} (grupo {k['grupo']}; {k['conta']})", ["Direção", "Sentido"],
                      list(k["favoraveis"].items()) + list(k["desfavoraveis"].items())))
    h.append(_tab(f"{rotulo}: Tarô (Golden Dawn)", ["Ponto", "Posição", "Arcano maior", "Decanato · regente", "Arcano menor"],
                  [[t["ponto"], t["posicao"], t["maior"], f"{t['decanato']} · {t['regente']}", t["menor"]] for t in TR.taro_do_mapa(m["pontos"])]))
    return "".join(h)


def _secao_alvo(dados):
    A = dados["alvo"]
    h = [_tab(f"Dia alvo {A['data']} {A['hora'] or '(dia inteiro, cálculo ao meio-dia)'}: correspondências", [
        "Técnica", "Astro", "Aspecto", "Natal", "Casa natal", "Casa do astro", "Áreas", "De", "Exato", "Até", "Orbe", "Movimento", "Força"],
        [[x["tecnica"], x["astro"], f"{x['aspecto']} {x['glifo']}", x["alvo"], x.get("casa_natal") or "–", x.get("casa_transito") or "–", ", ".join(x["areas"]),
          x.get("de", "—"), x.get("exato", "—"), x.get("ate", "—"), E.fmt_grau(x["orbe"], True),
          "" if x["aplicando"] is None else ("aplicando" if x["aplicando"] else "separando"), x["forca"]] for x in A["itens"]])]
    h.append(_tab("Cestinhos (nota por área, todas as técnicas)", ["Área", "Nota", "Faixa", "Itens", "Janela da Lua", "Dica"],
                  [[k, v["nota"], v["faixa"], len(v["itens"]), v["janela"] or "—", v["dica"]] for k, v in A["cestinhos"].items()]))
    L = A["lua"]
    h.append(_tab("Momento", ["Item", "Valor", "Fonte"], [
        ["Lua", f"{L['grau']} {L['signo']} · {L['fase']} · casa natal {L['casa_natal'] or '–'}", A["fontes"]["Lua"]],
        ["Lua fora de curso", ("sim · " if L["fora_de_curso"] else "não · ") + L["voc_texto"], A["fontes"]["Lua"]],
        ["Hora planetária", (f"{A['hora_planetaria']['planeta']} {A['hora_planetaria']['de']}–{A['hora_planetaria']['ate']}" if A["hora_planetaria"] else "sem hora escolhida"),
         A["fontes"]["hora planetária"]],
        ["Casas ativadas", "; ".join(f"{c} ({a}): {', '.join(ns)}" for c, ns, a in A["casas_ativadas"]) or "—", "trânsitos nas casas natais"],
        ["Revolução solar", A["retornos"]["solar"]["texto"], A["fontes"]["revolução solar"]],
        ["Retorno lunar", A["retornos"]["lunar"]["texto"], A["fontes"]["retorno lunar"]],
        ["Progressões", f"idade {A['progressao_idade']} anos", A["fontes"]["progressão"]],
        ["Numerologia", f"{A['numerologia']['nome']}: dia pessoal {A['numerologia']['dia_pessoal']} ({A['numerologia']['conta']}), mês {A['numerologia']['mes_pessoal']}, "
                        f"ano {A['numerologia']['ano_pessoal']}", A["fontes"]["numerologia"]],
        ["BaZi do dia", f"{A['bazi']['dia']['tronco']}{A['bazi']['dia']['ramo']} · mestre natal {A['bazi']['mestre_natal']} · {A['bazi']['relacao']}", A["fontes"]["BaZi"]],
        ["Tarô", f"Sol {A['taro']['sol']['maior']} / {A['taro']['sol']['menor']}; Lua {A['taro']['lua']['maior']} / {A['taro']['lua']['menor']}; "
                 f"dia pessoal {A['taro']['dia_pessoal']}", A["fontes"]["Tarô"]]]))
    h.append(_tab(f"Horas planetárias (Sol nasce {A['sol_nasce']}, se põe {A['sol_poe']})", ["#", "Planeta", "De", "Até"],
                  [[i + 1, x["planeta"], x["de"], x["ate"]] for i, x in enumerate(A["horas_planetarias"])]))
    return "".join(h)


def fmt_tecnico(dados, pesos=None):
    """Relatório PROFISSIONAL: todas as posições com segundos e velocidade, cúspides, todos os aspectos com orbe e movimento,
    configurações, tradições com a conta, dia alvo completo, sinastria completa e as fontes de cada regra."""
    idn = _titulo(dados)
    modo = dados["modo"]
    if modo == "natal":
        corpo = _secao_mapa(dados, "Mapa")
    elif modo == "dia":
        corpo = _secao_alvo(dados) + _secao_mapa(dados["natal"], "Mapa natal")
        corpo += _tab("Céu do momento", ["Ponto", "Longitude", "Signo e grau", "Casa natal", "Velocidade", "℞"],
                      [[p["nome"], f"{p['lon']:.4f}°", f"{E.fmt_grau(p['lon'], True)} {p['signo_nome']}", p["casa"] or "–", f"{p['vel']:+.4f}", "℞" if p["retro"] else ""]
                       for p in dados["transitos"]])
    else:
        A, Bm = dados["A"], dados["B"]
        corpo = _tab("Sinastria: todos os aspectos", [A["pessoa"]["nome"], "Aspecto", Bm["pessoa"]["nome"], "Orbe", "Força"],
                     [[D.NOMES[x["a"]], f"{x['nome']} {x['glifo']}", D.NOMES[x["b"]], E.fmt_grau(x["orbe"], True), f"{x['forca']:.2f}"] for x in dados["aspectos"]])
        corpo += _tab("Mapa composto (ponto médio)", ["Ponto", "Longitude", "Signo"],
                      [[k, f"{v['lon']:.3f}°", v["signo_nome"]] for k, v in dados["composto"].items()]
                      + ([["Ascendente", f"{dados['composto_asc']['lon']:.3f}°", dados["composto_asc"]["signo_nome"]]] if dados["composto_asc"] else []))
        sob = []
        for X, Y in ((A, Bm), (Bm, A)):
            if X["cuspides"]:
                for p in Y["pontos"]:
                    if p["id"] in ("sol", "lua", "mer", "ven", "mar", "jup", "sat"):
                        sob.append([f"{p['nome']} de {Y['pessoa']['nome']}", f"casa {E.casa_de(p['lon'], X['cuspides'])} de {X['pessoa']['nome']}"])
        if sob:
            corpo += _tab("Sobreposição de casas (nos dois sentidos)", ["Planeta", "Cai na"], sob)
        corpo += _tab("Áreas da relação", ["Área", "Nota", "Faixa", "Por quê"], [[k, v["nota"], v["faixa"], "; ".join(v["porque"])] for k, v in dados["areas"].items()])
        corpo += _secao_mapa(A, A["pessoa"]["nome"]) + _secao_mapa(Bm, Bm["pessoa"]["nome"])
    corpo += "".join(_secao_v4(m, nome, _inicio(dados)) for nome, m in _mapas(dados))      # V4: numerologia completa, védica, chinesa, lugares, ano, cruzado
    corpo += _tab("Regras e fontes", ["Item", "Regra / fonte"], FONTES_GERAIS + FONTES_V4)
    av = dados.get("avisos") or []
    corpo += f'<p class="aviso">Avisos: {" · ".join(ESC(x) for x in av) or "nenhum"}</p>'
    c = (f'<div class="cartao" style="max-width:1200px"><h1 class="titulo">Relatório técnico · {ESC(idn["titulo"])}</h1><div class="sub">{ESC(idn["nome"])} · '
         f'{ESC(idn["nascimento"])}</div>{corpo}</div>')
    return "html", F._pagina("Técnico · " + idn["nome"], c, "td,th{font-size:13px;padding:4px 6px}")


def fmt_resumo(dados, pesos=None):
    """Relatório CURTO para o usuário final: o essencial em poucas linhas, sem tabela e sem jargão."""
    B = {b["id"]: b for b in D.blocos(dados, pesos)}
    idn = B["identidade"]
    modo = dados["modo"]
    caixa = lambda t, x: f'<div class="caixa" style="margin-top:12px"><h2>{ESC(t)}</h2>{x}</div>'
    if modo == "natal":
        corpo = (caixa("Quem você é", f"<p>{ESC(B['personalidade']['texto'])}</p>")
                 + caixa("Seus pontos fortes", "<ul>" + "".join(f"<li>{ESC(x)}</li>" for _, x in B["positivos"]["itens"][:3]) + "</ul>")
                 + caixa("Seu desafio", f"<p>{ESC(B['desafios']['itens'][0][1])}</p>") + caixa("Conselho", f"<p>{ESC(B['conselho']['texto'])}</p>"))
    elif modo == "dia":
        A = dados["alvo"]
        top = sorted(A["cestinhos"].items(), key=lambda kv: -kv[1]["nota"])
        def frase(area, c):
            its = c["itens"][:2]
            lista = "".join(f"<li>{ESC(D.item_txt(x, curto=True))}</li>" for x in its)
            return caixa(f"{area}: {c['nota']} ({c['faixa']})", f"<p>{ESC(c['dica'])}</p>" + (f"<ul>{lista}</ul>" if lista else "")
                         + (f'<p class="aviso">Melhor janela pela Lua: {ESC(c["janela"])}</p>' if c["janela"] else ""))
        corpo = "".join(frase(k, v) for k, v in top[:3]) + frase(*top[-1])
        L = A["lua"]
        corpo += caixa("O céu do momento", f"<p>Lua em {L['signo']} ({L['fase']}). " + ("A Lua está fora de curso: evite começar coisas novas. " if L["fora_de_curso"] else "")
                       + (f"Hora de {A['hora_planetaria']['planeta']} ({A['hora_planetaria']['de']}–{A['hora_planetaria']['ate']}). " if A["hora_planetaria"] else "")
                       + f"Seu dia pessoal é {A['numerologia']['dia_pessoal']} ({A['numerologia']['tema']}). Carta do dia: {A['taro']['sol']['maior']}.</p>")
    else:
        corpo = (caixa(f"Compatibilidade {dados['geral']}%", f"<p>{ESC(B['relacao']['texto'])}</p>") + caixa("A força", f"<p>{ESC(B['forca']['texto'])}</p>")
                 + caixa("O cuidado", f"<p>{ESC(B['lado']['texto'])}</p>") + caixa("Conselho", f"<p>{ESC(B['conselho']['texto'])}</p>"))
    c = (f'<div class="cartao" style="max-width:640px"><h1 class="titulo">☾ {ESC(idn["titulo"])} ☽</h1><div class="sub">{ESC(idn["nome"])} · {ESC(idn["nascimento"])}</div>'
         f'{corpo}<p class="aviso" style="text-align:center;margin-top:16px">Leitura de reflexão: astrologia não é ciência exata. Gerado pelo ASTRAL.</p></div>')
    return "html", F._pagina("Resumo · " + idn["nome"], c)


def fmt_calendario(dados, pesos=None):
    """Calendário DIA A DIA (30 dias): nota de cada área, a Lua, a Lua fora de curso e os achados mais fortes."""
    from . import alvo as AL
    if dados["modo"] == "dia":
        inicio = datetime.date.fromisoformat(dados["data"])
    else:
        inicio = _hoje(dados)
    corpo = ""
    total = 0
    for nome, mapa in _mapas(dados):
        cal = AL.calendario(mapa, inicio, 30)
        total += len(cal)
        cab = "<tr><th>Dia</th><th>Lua</th>" + "".join(f"<th>{ESC(a)}</th>" for a in T.AREAS) + "<th>Lua fora de curso</th><th>Destaques</th></tr>"
        cor = lambda v: "#8fc9a0" if v >= 62 else "#d98b8b" if v <= 38 else "#ece8f6"
        linhas = "".join(
            f"<tr><td>{datetime.date.fromisoformat(c['data']):%d/%m} {['seg', 'ter', 'qua', 'qui', 'sex', 'sáb', 'dom'][datetime.date.fromisoformat(c['data']).weekday()]}</td>"
            f"<td>{ESC(c['lua'])}</td>" + "".join(f'<td style="color:{cor(c["notas"][a])}">{c["notas"][a]}</td>' for a in T.AREAS)
            + f"<td>{ESC(c['lua_fora_de_curso'])}</td><td>{ESC('; '.join(c['destaques']))}</td></tr>" for c in cal)
        corpo += f'<div class="caixa" style="margin-top:14px"><h2>{ESC(nome)}: 30 dias a partir de {inicio:%d/%m/%Y}</h2><div style="overflow-x:auto"><table>{cab}{linhas}</table></div></div>'
    c = (f'<div class="cartao" style="max-width:1200px" data-dias="{total}"><h1 class="titulo">Calendário dia a dia</h1>{corpo}'
         '<p class="aviso">Notas ao meio-dia de cada dia (verde: em alta; vermelho: atenção). Para o detalhe de um dia, use o Dia alvo.</p></div>')
    return "html", F._pagina("Calendário dia a dia", c, "td,th{font-size:13px;padding:4px 6px;text-align:center}")


NIVEIS = {
    "usuario": ["cartao", "stories", "resumo", "pdf", "whatsapp", "frase", "carrossel", "compat", "audio", "a4", "calendario", "linha_tempo", "ics"],
    "profissional": ["tecnico", "pdf_pro", "ficha", "relatorio", "matriz", "roda", "json", "csv", "aaf"],
}
REGISTRO_EXTRA.update({"tecnico": ("Relatório técnico completo (profissional)", fmt_tecnico), "resumo": ("Relatório curto (usuário final)", fmt_resumo),
                       "calendario": ("Calendário dia a dia (30 dias)", fmt_calendario)})


# =============================================================================================== V4 (20/11): ano, lugares, tradições cruzadas
_CACHE_V4 = {}


def _inicio(dados):
    return datetime.date.fromisoformat(dados["data"]) if dados["modo"] == "dia" else _hoje(dados)


def _chave(m, ini, tipo):
    return (tipo, m["jd_ut"], m["pessoa"].get("nome_registro") or m["pessoa"]["nome"], ini.isoformat())


def cron_de(m, ini):
    from . import ano as AN
    k = _chave(m, ini, "ano")
    if k not in _CACHE_V4:
        _CACHE_V4[k] = AN.cronologico(m, ini)
    return _CACHE_V4[k]


def cruz_de(m, ini):
    from . import cruzado as CZ
    k = _chave(m, ini, "cruz")
    if k not in _CACHE_V4:
        _CACHE_V4[k] = CZ.cruzado(m, cron_de(m, ini), ini)
    return _CACHE_V4[k]


def fmt_ano(dados, pesos=None):
    """MAPA CRONOLÓGICO DO ANO (usuário final): faixas de 12 meses por área e os apontamentos das melhores e piores janelas."""
    from . import ano as AN
    idn = _titulo(dados)
    ini = _inicio(dados)
    corpo = ""
    n = 0
    for nome, m in _mapas(dados):
        cr = cron_de(m, ini)
        ap = "".join(f"<li>{ESC(j['apontamento'])}</li>" for a in cr["areas"].values() for j in a["melhores"][:1])
        cu = "".join(f"<li>{ESC(j['apontamento'])}</li>" for a in cr["areas"].values() for j in a["piores"][:1])
        n += sum(len(a["melhores"]) + len(a["piores"]) for a in cr["areas"].values())
        corpo += (f'<div class="caixa" style="margin-top:14px"><h2>{ESC(nome)}: os próximos 12 meses</h2>{AN.svg_ano(cr)}'
                  '<p class="aviso">Verde: fase boa · vermelho: fase delicada · traço dourado: melhor janela · traço rosa: janela delicada.</p></div>'
                  f'<div class="grade"><div class="caixa"><h2>Melhores janelas</h2><ul>{ap}</ul></div><div class="caixa"><h2>Janelas delicadas</h2><ul>{cu}</ul></div></div>')
    c = (f'<div class="cartao" style="max-width:1100px" data-janelas="{n}"><h1 class="titulo">☾ Mapa do ano ☽</h1><div class="sub">{ESC(idn["nome"])} · a partir de {ini:%d/%m/%Y}</div>'
         f'{corpo}<p class="aviso" style="text-align:center">Pelos trânsitos de Sol a Plutão sobre o mapa de nascimento. Leitura de reflexão, não previsão.</p></div>')
    return "html", F._pagina("Ano · " + idn["nome"], c)


def fmt_lugares(dados, pesos=None):
    """ASTROCARTOGRAFIA (usuário final): onde no Brasil e no mundo cada planeta fica forte."""
    from . import lugares as LU
    idn = _titulo(dados)
    corpo = ""
    n = 0
    for nome, m in _mapas(dados):
        if not m["hora_conhecida"]:
            corpo += f'<div class="caixa"><h2>{ESC(nome)}</h2><p>Sem a hora de nascimento não dá para traçar as linhas (elas andam 15° por hora).</p></div>'
            continue
        fortes = LU.cidades_fortes(m)
        pp = LU.por_planeta(fortes, 4)
        n += sum(1 for f in fortes if f["linhas"])
        lst = "".join(f"<li><b>{ESC(pl)}</b> ({ESC(LU.SENTIDO[[k for k, v in LU.NOMES.items() if v == pl][0]])}): "
                      + (", ".join(f"{ESC(c)} ({ESC(a)}, {km} km)" for km, c, _, a in cs) or "nenhuma cidade da lista perto da linha") + "</li>" for pl, cs in pp.items())
        corpo += (f'<div class="caixa" style="margin-top:14px"><h2>{ESC(nome)}: linhas no mundo</h2>{LU.svg_mundo(m, fortes)}</div>'
                  f'<div class="caixa"><h2>Onde cada planeta fica forte</h2><ul>{lst}</ul></div>')
    c = (f'<div class="cartao" style="max-width:1100px" data-cidades="{n}"><h1 class="titulo">☾ Lugares do seu mapa ☽</h1><div class="sub">{ESC(idn["nome"])} · astrocartografia</div>'
         f'{corpo}<p class="aviso" style="text-align:center">MC: carreira · IC: casa · ASC: jeito de ser · DSC: relações. Perto da linha (até ~800 km) o tema do planeta pesa mais. '
         'Leitura simbólica.</p></div>')
    return "html", F._pagina("Lugares · " + idn["nome"], c)


def _matriz_cruzada(per, completo=False):
    from . import cruzado as CZ
    simb = {1: "✓", 0: "·", -1: "✗"}
    cor = {1: "#86efac", 0: "#b9b2dc", -1: "#fca5a5"}
    cab = "<tr><th>Área</th>" + "".join(f"<th>{t}</th>" for t in CZ.TRADICOES) + "<th>Resultado</th></tr>"
    lin = ""
    for l in per["linhas"]:
        cel = "".join(f'<td style="color:{cor[v["sinal"]]};text-align:center" title="{ESC(v["motivo"])}">{simb[v["sinal"]]}'
                      + (f'<br><span style="font-size:11px">{ESC(v["motivo"][:90])}</span>' if completo else "") + "</td>" for v in l["votos"].values())
        lin += f"<tr><td>{ESC(l['area'])}</td>{cel}<td>{ESC(l['veredito'])}</td></tr>"
    return f"<table>{cab}{lin}</table>"


def fmt_cruzado(dados, pesos=None):
    """MAPA CRUZADO (usuário final): onde ocidental, védica, chinesa, numerologia e tarô concordam ou discordam, por área e por mês."""
    idn = _titulo(dados)
    ini = _inicio(dados)
    corpo = ""
    for nome, m in _mapas(dados):
        cz = cruz_de(m, ini)
        ano = cz["periodos"][0]
        meses = "".join(f'<details><summary>{ESC(p["periodo"])}</summary>{_matriz_cruzada(p)}</details>' for p in cz["periodos"][1:])
        from . import oriente as OR
        md, ad = OR.dasha_em(cz["vedico"], datetime.datetime.combine(ini, datetime.time(12)))
        corpo += (f'<div class="caixa" style="margin-top:14px"><h2>{ESC(nome)}: próximos 12 meses</h2>{_matriz_cruzada(ano)}'
                  f'<p class="aviso">✓ favorece · ✗ pede cuidado · · neutro. Passe o mouse em cada sinal para ver o motivo. Dasha védico agora: '
                  f'{ESC(md["senhor"] if md else "?")} / {ESC(ad["senhor"] if ad else "?")}.</p></div><div class="caixa"><h2>Mês a mês</h2>{meses}</div>')
    c = (f'<div class="cartao" style="max-width:1100px"><h1 class="titulo">☾ Tradições cruzadas ☽</h1><div class="sub">{ESC(idn["nome"])}</div>{corpo}'
         '<p class="aviso" style="text-align:center">Leitura simbólica: tradições concordarem não é prova; use para refletir, não para decidir sozinho.</p></div>')
    return "html", F._pagina("Cruzado · " + idn["nome"], c)


def _secao_v4(m, rotulo, ini):
    """Seções profissionais V4: numerologia completa, védica, chinesa, astrocartografia, ano e cruzado."""
    from . import tradicoes as TR
    from . import oriente as OR
    from . import lugares as LU
    pe = m["pessoa"]
    h = []
    nc = TR.numerologia_completa(pe.get("nome_registro") or pe["nome"], pe["data"], pe.get("hora"), ini)
    h.append(_tab(f"{rotulo}: numerologia completa ({nc['nome_usado']})", ["Número", "Valor", "Conta", "Tema"],
                  [[x["numero"], x["valor"], x["conta"], x["tema"]] for x in nc["numeros"]]
                  + [[f"Desafio {x['periodo']}", x["valor"], "", ""] for x in nc["desafios"]]
                  + [[f"Pináculo {x['idades']} anos", x["valor"], "", x["tema"]] for x in nc["pinaculos"]]
                  + [["Lições cármicas (números que faltam no nome)", ", ".join(map(str, nc["licoes_carmicas"])) or "nenhuma", "", ""],
                     ["Dívidas cármicas", ", ".join(f"{x['numero']} ({x['tema']})" for x in nc["dividas_carmicas"]) or "nenhuma", "13, 14, 16, 19 nas somas", ""]]))
    v = OR.vedico(m)
    h.append(_tab(f"{rotulo}: mapa védico (sideral, ayanamsa {v['ayanamsa_txt']}; casas de signo inteiro)", ["Graha", "Longitude sideral", "Rashi", "Casa", "Nakshatra", "Pada", "Regente"],
                  [[x["nome"], f"{x['lon']:.4f}° ({x['grau']})", x["rashi"], x["casa"] or "–", x["nakshatra"], x["pada"], x["regente_nak"]] for x in v["pontos"]]))
    md_now, ad_now = OR.dasha_em(v, datetime.datetime.combine(ini, datetime.time(12)))
    h.append(_tab(f"{rotulo}: Vimshottari dasha (Lua em {v['nakshatra_lua']['nome']}, saldo ao nascer {v['nakshatra_lua']['saldo_anos']} anos; ano = 365,25 dias)",
                  ["Mahadasha", "Início", "Fim", "Antardasha vigente"],
                  [[d["senhor"], f"{d['ini']:%d/%m/%Y}", f"{d['fim']:%d/%m/%Y}", (f"{ad_now['senhor']} ({ad_now['ini']:%d/%m/%Y}–{ad_now['fim']:%d/%m/%Y})" if md_now is d and ad_now else "")]
                   for d in v["dashas"][:7]]))
    ch = OR.ano_chines_pessoa(m, OR._ano_li_chun(ini.isoformat()))
    h.append(_tab(f"{rotulo}: ano chinês {ch['ano']} {ch['pilar']} ({ch['elemento']} {ch['polaridade']}, {ch['animal']})", ["Item", "Valor"],
                  [[f"Ramo do ano × pilar do {r['pilar']} ({r['ramo']})", r["relacao"]] for r in ch["relacoes"]]
                  + [["Tai Sui", ch["tai_sui"] or "sem choque nem repetição"], ["Elemento do ano × mestre do dia " + ch["mestre_do_dia"], ch["elemento_relacao"]],
                     ["Ki 9 estrelas: nascimento", f"{ch['ki_nascimento']['nome']} ({ch['ki_nascimento']['elemento']})"],
                     ["Ki 9 estrelas: ano", f"{ch['ki_ano']['nome']} ({ch['ki_ano']['elemento']}) · {ch['ki_ano']['relacao']}"]]))
    if m["hora_conhecida"]:
        L = LU.linhas(m)
        h.append(_tab(f"{rotulo}: astrocartografia (linhas no nascimento)", ["Planeta", "AR", "Dec", "Longitude MC", "Longitude IC"],
                      [[LU.NOMES[c], f"{x['ra']:.3f}°", f"{x['dec']:+.3f}°", f"{x['MC']:+.2f}°", f"{x['IC']:+.2f}°"] for c, x in L.items()]))
        fortes = [f for f in LU.cidades_fortes(m) if f["linhas"]]
        h.append(_tab(f"{rotulo}: cidades perto das linhas (até {LU.ORBE_KM} km)", ["Cidade", "Linhas"],
                      [[f"{f['cidade']} ({f['pais']})", "; ".join(f"{x['planeta']} {x['angulo']} {x['km']} km" for x in f["linhas"][:4])] for f in fortes]))
    cr = cron_de(m, ini)
    h.append(_tab(f"{rotulo}: mapa cronológico (12 meses a partir de {ini:%d/%m/%Y})", ["Área", "Tipo", "De", "Até", "Nota média", "Motivos"],
                  [[a, j["tipo"], j["ini"], j["fim"], j["nota_media"], "; ".join(j["motivos"])] for a, x in cr["areas"].items() for j in x["melhores"] + x["piores"]]))
    cz = cruz_de(m, ini)
    h.append(f'<div class="caixa" style="margin-top:14px"><h2>{ESC(rotulo)}: mapa cruzado — próximos 12 meses</h2>{_matriz_cruzada(cz["periodos"][0], True)}</div>')
    return "".join(h)


NIVEIS["usuario"] += ["ano", "lugares", "cruzado"]
REGISTRO_EXTRA.update({"ano": ("Mapa cronológico do ano (melhores e piores períodos)", fmt_ano),
                       "lugares": ("Lugares: astrocartografia no Brasil e no mundo", fmt_lugares),
                       "cruzado": ("Tradições cruzadas (ocidental, védica, chinesa, numerologia, tarô)", fmt_cruzado)})
