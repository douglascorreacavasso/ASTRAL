# -*- coding: utf-8 -*-
"""ASTRAL · formatos de saída. TODOS leem os mesmos 'blocos' (dados.blocos) e funcionam nos 3 modos.
Cores suaves (conforto visual do doug): sem neon, sem piscar, sem listras."""
import base64
import csv
import html
import io
import json
import math
import os
from . import dados as D
from . import efemerides as E
from . import textos as T

ESC = html.escape
VS = "︎"
COR_EL = {"fogo": "#e0a077", "terra": "#a8b88a", "ar": "#9ec4dc", "água": "#a9b1dc"}
COR_ASP = {"conj": "#d9c27a", "opos": "#d98b8b", "quad": "#d98b8b", "trig": "#8fb2dc", "sext": "#8fb2dc", "quin": "#8fc9a0"}
DASH = {"conj": "", "opos": "", "quad": "7 4", "trig": "", "sext": "1.5 3.5", "quin": "9 3 2 3"}


def _pontos_roda(dados):
    """(pontos internos, pontos externos, aspectos entre eles, asc, cuspides, rótulo_centro)"""
    m = dados["modo"]
    if m == "natal":
        return dados["pontos"], None, [a for a in dados["aspectos"] if a["tipo"] != "quin" or True], _asc(dados), dados["cuspides"], "natal"
    if m == "dia":
        nat = dados["natal"]
        return nat["pontos"], dados["transitos"], dados["aspectos"], _asc(nat), nat["cuspides"], "natal + " + dados["data"]
    A, B = dados["A"], dados["B"]
    return A["pontos"], B["pontos"], dados["aspectos"], _asc(A), A["cuspides"], "casal"


def _asc(mapa):
    for p in mapa["pontos"]:
        if p["id"] == "asc":
            return p["lon"]
    return 0.0


def _espalhar(lst, sep):
    L = sorted([dict(p, pos=p["lon"]) for p in lst], key=lambda x: x["lon"])
    for _ in range(60):
        mexeu = False
        for i in range(len(L)):
            a, b = L[i], L[(i + 1) % len(L)]
            d = (b["pos"] - a["pos"]) % 360
            if len(L) > 1 and d < sep:
                f = (sep - d) / 2
                a["pos"] -= f
                b["pos"] += f
                mexeu = True
        if not mexeu:
            break
    return L


CLARO = {'fill="#1d1a33"': 'fill="#ffffff"', 'fill="#26224a"': 'fill="#f6f3fc"', 'fill="#16132a"': 'fill="#ffffff"', 'fill="#fff"': 'fill="#2a2440"',
         'stroke="#fff"': 'stroke="#2a2440"', 'fill="#ece8f6"': 'fill="#2a2440"', 'fill="#d6d0f2"': 'fill="#4a4270"', 'fill="#cfc8ef"': 'fill="#4a4270"',
         'stroke="#ffffff"': 'stroke="#6a6290"', 'fill="#e8d28a"': 'fill="#8a6d1a"'}


def roda_svg(dados, tam=640, nomes=False, claro=False):
    s = _roda_svg(dados, tam, nomes)
    if claro:
        for a, b in CLARO.items():
            s = s.replace(a, b)
    return s


def _roda_svg(dados, tam=640, nomes=False):
    inn, out, asp, asc, cus, centro = _pontos_roda(dados)
    S = tam
    cx = cy = S / 2
    ext = S / 2 - (58 if out else 8)
    R0, R1 = ext, ext - 44
    R4 = S * (0.20 if out else 0.23)
    Rp = (R1 - 14 + R4) / 2 + 8
    P = lambda l, r: (cx + r * math.cos(math.pi + math.radians(l - asc)), cy - r * math.sin(math.pi + math.radians(l - asc)))
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}" width="{S}" height="{S}" role="img" aria-label="Roda astrológica ({centro})">',
         f'<rect width="{S}" height="{S}" rx="18" fill="#1d1a33"/>',
         f'<circle cx="{cx}" cy="{cy}" r="{R0}" fill="#26224a" stroke="#c9b27a" stroke-opacity=".6"/>']
    for i in range(12):
        a0, a1 = i * 30, i * 30 + 30
        x0, y0 = P(a0, R0); x1, y1 = P(a1, R0); x2, y2 = P(a1, R1); x3, y3 = P(a0, R1)
        el = E.SIGNOS[i][2]
        o.append(f'<path d="M{x0:.1f},{y0:.1f} A{R0},{R0} 0 0 0 {x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f} A{R1},{R1} 0 0 1 {x3:.1f},{y3:.1f}Z" '
                 f'fill="{COR_EL[el]}" fill-opacity=".18" stroke="#c9b27a" stroke-opacity=".35"/>')
        gx, gy = P(a0 + 15, (R0 + R1) / 2)
        o.append(f'<text x="{gx:.1f}" y="{gy:.1f}" text-anchor="middle" dominant-baseline="central" fill="{COR_EL[el]}" font-size="20" '
                 f'font-family="Segoe UI Symbol,Arial">{E.SIGNOS[i][1]}{VS}</text>')
        if nomes:
            nx, ny = P(a0 + 15, (R0 + R1) / 2 - 14)
            o.append(f'<text x="{nx:.1f}" y="{ny:.1f}" text-anchor="middle" dominant-baseline="central" fill="#ece8f6" font-size="9">{E.SIGNOS[i][0]}</text>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{R1}" fill="none" stroke="#c9b27a" stroke-opacity=".5"/>')
    if nomes:      # régua de graus (1°, 5° e 10°) como nos mapas natais padrão
        seg = []
        for g in range(360):
            c = 7 if g % 10 == 0 else 4.5 if g % 5 == 0 else 2.2
            xa, ya = P(g, R1); xb, yb = P(g, R1 + c)
            seg.append(f"M{xa:.1f},{ya:.1f}L{xb:.1f},{yb:.1f}")
        o.append(f'<path d="{"".join(seg)}" stroke="#c9b27a" stroke-opacity=".55" stroke-width=".7" fill="none"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{R4}" fill="#16132a" stroke="#c9b27a" stroke-opacity=".45"/>')
    if cus:
        for i, c in enumerate(cus):
            ang4 = i % 3 == 0
            a, b = P(c, R1 - 10)
            cc, d = P(c, R4)
            o.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{cc:.1f}" y2="{d:.1f}" stroke="{"#d9c27a" if ang4 else "#ffffff"}" '
                     f'stroke-opacity="{1 if ang4 else .3}" stroke-width="{1.8 if ang4 else .8}"/>')
            w = (cus[(i + 1) % 12] - c) % 360
            hx, hy = P(c + w / 2, R4 + 9)
            o.append(f'<text x="{hx:.1f}" y="{hy:.1f}" text-anchor="middle" dominant-baseline="central" fill="#cfc8ef" font-size="10">{i + 1}</text>')
    byid_i = {p["id"]: p for p in inn}
    byid_o = {p["id"]: p for p in out} if out else {}
    for x in asp:
        if x["tipo"] == "conj":
            continue
        pa = byid_o.get(x["a"]) if dados["modo"] == "dia" else byid_i.get(x["a"])
        pb = byid_i.get(x["b"]) if dados["modo"] != "casal" else byid_o.get(x["b"])
        if dados["modo"] == "casal":
            pa, pb = byid_i.get(x["a"]), byid_o.get(x["b"])
        if not pa or not pb:
            continue
        x1, y1 = P(pa["lon"], R4); x2, y2 = P(pb["lon"], R4)
        o.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{COR_ASP[x["tipo"]]}" stroke-width="1.3" '
                 f'stroke-dasharray="{DASH[x["tipo"]]}" stroke-opacity="{max(.4, x["forca"]):.2f}"/>')
    for p in _espalhar([q for q in inn if q["id"] not in ("asc", "mc")], 8):
        a, b = P(p["lon"], R1); c, d = P(p["lon"], R1 - 8)
        o.append(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{d:.1f}" stroke="#fff" stroke-width="1.3"/>')
        gx, gy = P(p["pos"], Rp + 8)
        o.append(f'<text x="{gx:.1f}" y="{gy:.1f}" text-anchor="middle" dominant-baseline="central" fill="#fff" font-size="18" '
                 f'font-family="Segoe UI Symbol,Arial">{p["glifo"]}{VS}</text>')
        dx, dy = P(p["pos"], Rp - 12)
        o.append(f'<text x="{dx:.1f}" y="{dy:.1f}" text-anchor="middle" dominant-baseline="central" fill="#d6d0f2" font-size="8.5">'
                 f'{int(p["lon"] % 30)}°{"℞" if p["retro"] else ""}</text>')
    if out:
        o.append(f'<circle cx="{cx}" cy="{cy}" r="{S / 2 - 4}" fill="none" stroke="#d9c27a" stroke-opacity=".35" stroke-dasharray="2 3"/>')
        for p in _espalhar([q for q in out if q["id"] not in ("asc", "mc")], 7):
            gx, gy = P(p["pos"], R0 + 24)
            o.append(f'<text x="{gx:.1f}" y="{gy:.1f}" text-anchor="middle" dominant-baseline="central" fill="#e8d28a" font-size="15" '
                     f'font-family="Segoe UI Symbol,Arial">{p["glifo"]}{VS}</text>')
    for nm, lon in (("AC", asc),) + ((("MC", [p for p in inn if p["id"] == "mc"][0]["lon"]),) if any(p["id"] == "mc" for p in inn) else ()):
        x, y = P(lon + 4, R1 - 26)
        o.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" fill="#e8d28a" font-size="11" font-weight="700">{nm}</text>')
    o.append(f'<text x="{cx}" y="{cy - 4}" text-anchor="middle" fill="#e8d28a" fill-opacity=".6" font-size="11" letter-spacing="3">ASTRAL</text>'
             f'<text x="{cx}" y="{cy + 11}" text-anchor="middle" fill="#cfc8ef" fill-opacity=".6" font-size="8.5">{ESC(centro)}</text></svg>')
    return "".join(o)


# ------------------------------------------------------------------------------------------ CSS compartilhado
CSS = """
:root{--fundo:#1b1830;--caixa:#241f42;--borda:#8f7fc0;--texto:#ece8f6;--suave:#b9b2dc;--ouro:#e8d28a;--lilas:#c9b8f2}
*{box-sizing:border-box}body{margin:0;background:var(--fundo);color:var(--texto);font-family:Georgia,'Segoe UI',serif;font-size:17px;line-height:1.5}
.cartao{max-width:980px;margin:0 auto;padding:22px 16px 40px}
h1,h2,h3{font-weight:500;margin:0}.titulo{font-size:34px;color:var(--lilas);text-align:center;letter-spacing:.5px}
.sub{text-align:center;color:var(--suave);font-size:19px;margin:4px 0 16px}
.topo{display:grid;grid-template-columns:minmax(220px,1fr) 1.3fr;gap:16px;align-items:start}
.foto{aspect-ratio:1/1;border-radius:50%;background:#35305f;display:flex;align-items:center;justify-content:center;font-size:90px;color:var(--lilas);overflow:hidden;border:2px solid var(--borda)}
.foto img{width:100%;height:100%;object-fit:cover}
.dados div.l{display:flex;gap:10px;align-items:baseline;margin:8px 0;font-size:19px}.dados .r{color:var(--suave)}
.caixa{background:var(--caixa);border:1px solid var(--borda);border-radius:14px;padding:14px 16px}
.caixa h2{font-size:21px;color:var(--lilas);text-align:center;margin-bottom:8px}
.grade{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:14px;margin-top:16px}
.caixa ul{margin:0;padding:0;list-style:none}.caixa li{padding:3px 0 3px 22px;position:relative}.caixa li:before{content:"✦";position:absolute;left:0;color:var(--ouro);font-size:13px;top:6px}
.barra{display:grid;grid-template-columns:130px 1fr 44px;gap:8px;align-items:center;margin:7px 0}.trilho{background:#35305f;border-radius:8px;height:14px;overflow:hidden}
.trilho i{display:block;height:100%;background:#9d8ad8;border-radius:8px}.nota{text-align:right;color:var(--ouro)}.dica{grid-column:1/4;color:var(--suave);font-size:15px;margin-top:-4px}
.pal{display:flex;gap:10px;justify-content:center;flex-wrap:wrap;color:var(--lilas);font-style:italic}
.rodape{text-align:center;font-size:24px;color:var(--lilas);margin-top:22px;font-style:italic}
.aviso{font-size:14px;color:var(--suave)}
table{border-collapse:collapse;width:100%;font-size:15px}td,th{border-bottom:1px solid #3b3566;padding:6px 8px;text-align:left}th{color:var(--ouro);font-weight:500}
.roda{display:flex;justify-content:center;margin:16px 0}.roda svg{max-width:100%;height:auto}
@media print{body{background:#fff;color:#111}.caixa{background:#fff;border-color:#888}}
"""


def _pagina(titulo, corpo, extra=""):
    return (f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{ESC(titulo)}</title><style>{CSS}{extra}</style></head><body>{corpo}</body></html>')


def _foto_html(dados):
    p = dados["pessoa"] if dados["modo"] == "natal" else None
    if p and p.get("foto") and os.path.exists(p["foto"]):
        ext = os.path.splitext(p["foto"])[1].lower().strip(".") or "jpeg"
        with open(p["foto"], "rb") as f:
            return f'<div class="foto"><img alt="foto" src="data:image/{ext};base64,{base64.b64encode(f.read()).decode()}"></div>'
    ini = (p["nome"][:1] if p and p.get("nome") else "☾")
    return f'<div class="foto">{ESC(ini)}</div>'


def _bloco_html(b, completo=False):
    t, ti = b["tipo"], ESC(b["titulo"])
    if t == "paragrafo":
        return f'<div class="caixa" data-bloco="{b["id"]}">' + (f"<h2>{ti}</h2>" if ti else "") + f"<p>{ESC(b['texto'])}</p></div>"
    if t == "lista":
        return f'<div class="caixa" data-bloco="{b["id"]}"><h2>{ti}</h2><ul>' + "".join(f'<li data-fid="{ESC(i)}">{ESC(x)}</li>' for i, x in b["itens"]) + "</ul></div>"
    if t == "quadro":
        it = b["itens"]
        if "nome" in it:
            return (f'<div class="caixa" data-bloco="{b["id"]}"><h2>{ti}</h2><p style="text-align:center;font-size:26px;margin:4px 0">{ESC(it["nome"])}</p>'
                    f'<p style="text-align:center">{ESC(it["significado"])}</p><p class="aviso" style="text-align:center">{ESC(it["frase"])}</p>'
                    + (f'<p class="porque">{ESC(it["origem"])}</p>' if it.get("origem") else "") + '</div>')
        if "adjetivos" in it:
            return (f'<div class="caixa" data-bloco="{b["id"]}"><h2>{ti}</h2><p style="text-align:center;font-size:28px;margin:4px 0">{ESC(it["tipo"])}</p>'
                    f'<p style="text-align:center">{ESC(", ".join(it["adjetivos"]))}</p><p class="aviso" style="text-align:center">{ESC(it["nota"])}</p></div>')
        if "numero" in it:
            return f'<div class="caixa" data-bloco="{b["id"]}"><h2>{ti}</h2><p style="text-align:center;font-size:28px;margin:4px 0">{it["numero"]}</p><p style="text-align:center">{ESC(it["tema"])}</p></div>'
        return f'<div class="caixa" data-bloco="{b["id"]}"><h2>{ti}</h2><ul>' + "".join(f"<li><b>{ESC(k)}:</b> {ESC(str(v))}</li>" for k, v in it.items()) + "</ul></div>"
    if t == "barras":
        mx = max(1.0, max(v for _, v, _ in b["itens"]))
        topo = 100.0 if mx <= 100 and b["id"] != "elementos" else mx
        h = f'<div class="caixa" data-bloco="{b["id"]}"><h2>{ti}</h2>'
        for k, v, d in b["itens"]:
            h += f'<div class="barra"><span>{ESC(k)}</span><span class="trilho"><i style="width:{min(100, v / topo * 100):.0f}%"></i></span><span class="nota">{v:g}</span><span class="dica">{ESC(d)}</span></div>'
        return h + "</div>"
    if t == "palavras":
        return '<div class="pal">' + "".join(f"<span>{ESC(x)}.</span>" for x in b["itens"]) + "</div>"
    if t == "curva":
        pts = b["itens"]
        w, hh = 560, 120
        xs = [i * w / (len(pts) - 1) for i in range(len(pts))]
        ys = [hh - 10 - (v / 100) * (hh - 20) for _, v in pts]
        d = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(zip(xs, ys)))
        return (f'<div class="caixa" data-bloco="{b["id"]}"><h2>{ti}</h2><svg viewBox="0 0 {w} {hh + 18}" width="100%" role="img" aria-label="curva por hora">'
                f'<path d="{d}" fill="none" stroke="#b5a3ee" stroke-width="2.5"/>'
                + "".join(f'<text x="{xs[i]:.0f}" y="{hh + 14}" font-size="9" fill="#b9b2dc" text-anchor="middle">{pts[i][0][:2]}</text>' for i in range(0, len(pts), 3))
                + "</svg></div>")
    if t == "tabela" and completo:
        return (f'<div class="caixa" data-bloco="{b["id"]}"><h2>{ti}</h2><div style="overflow-x:auto"><table><tr>' + "".join(f"<th>{ESC(str(c))}</th>" for c in b["colunas"]) + "</tr>"
                + "".join("<tr>" + "".join(f"<td>{ESC(str(c))}</td>" for c in l) + "</tr>" for l in b["linhas"]) + "</table></div></div>")
    if t == "aviso" and completo:
        return f'<div class="aviso" data-bloco="{b["id"]}"><b>{ti}:</b> ' + " · ".join(ESC(x) for x in b["itens"]) + "</div>"
    return ""


def fmt_cartao(dados, pesos=None):
    """MODO VITRINE (06/12): nome, quatro signos, roda grande e subdados. Ver vitrine.py."""
    from . import vitrine as V
    return V.cartao(dados, D.blocos(dados, pesos), roda_svg, _bloco_html, _pagina)


def fmt_roda(dados, pesos=None):
    return "svg", roda_svg(dados, 720, nomes=True)


def fmt_matriz(dados, pesos=None):
    modo = dados["modo"]
    if modo == "natal":
        pts = dados["pontos"]
        linhas = pts
        colunas = pts
        tri = True
        cel = lambda a, b: next((x for x in dados["aspectos"] if {x["a"], x["b"]} == {a["id"], b["id"]}), None)
    elif modo == "dia":
        linhas, colunas, tri = dados["transitos"], dados["natal"]["pontos"], False
        cel = lambda a, b: next((x for x in dados["aspectos"] if x["a"] == a["id"] and x["b"] == b["id"]), None)
    else:
        linhas, colunas, tri = dados["A"]["pontos"], dados["B"]["pontos"], False
        cel = lambda a, b: next((x for x in dados["aspectos"] if x["a"] == a["id"] and x["b"] == b["id"]), None)
    h = '<div class="caixa"><h2>Matriz de aspectos</h2><div style="overflow-x:auto"><table style="table-layout:fixed;min-width:%dpx"><tr><th></th>' % (46 * len(colunas) + 120)
    for c in colunas:
        h += f'<th style="text-align:center">{ESC(c["glifo"])}</th>'
    h += "</tr>"
    for i, a in enumerate(linhas):
        h += f'<tr><th>{ESC(a["glifo"])} {ESC(a["nome"])}</th>'
        for j, b in enumerate(colunas):
            if tri and j >= i:
                h += "<td></td>"
                continue
            x = cel(a, b)
            h += (f'<td style="text-align:center;color:{COR_ASP[x["tipo"]]}" title="{ESC(x["nome"])} orbe {E.fmt_grau(x["orbe"])}">{x["glifo"]}<br>'
                  f'<span style="font-size:10px;color:#b9b2dc">{int(x["orbe"])}°</span></td>' if x else "<td></td>")
        h += "</tr>"
    h += "</table></div></div>"
    return "html", _pagina("Matriz de aspectos", f'<div class="cartao">{h}</div>')


def fmt_ficha(dados, pesos=None):
    B = D.blocos(dados, pesos)
    idn = next(b for b in B if b["tipo"] == "identidade")
    corpo = f'<div class="roda">{roda_svg(dados, 560, nomes=True)}</div>'
    corpo += "".join(f'<div style="margin-top:14px">{_bloco_html(b, True)}</div>' for b in B if b["tipo"] != "identidade")
    cab = (f'<h1 class="titulo">{ESC(idn["titulo"])}</h1><div class="sub">{ESC(idn["nome"])} · {ESC(idn["nascimento"])}</div>')
    return "html", _pagina("Ficha · " + idn["nome"], f'<div class="cartao">{cab}{corpo}</div>')


def fmt_relatorio(dados, pesos=None):
    B = D.blocos(dados, pesos)
    o = []
    for b in B:
        t = b["tipo"]
        if t == "identidade":
            o.append(f"# {b['titulo']} — {b['nome']}\n")
            for k in ("solar", "lunar", "ascendente"):
                if b[k]:
                    o.append(f"- **{b[k]['rotulo']}:** {b[k]['valor']} {b[k].get('glifo', '')}")
            o.append(f"- {b['nascimento']}\n")
            continue
        if b["titulo"]:
            o.append(f"## {b['titulo']}\n")
        if t == "paragrafo":
            o.append(b["texto"] + "\n")
        elif t == "lista":
            o += [f"- {x}" for _, x in b["itens"]] + [""]
        elif t == "quadro":
            o += [f"- **{k}:** {v}" for k, v in (b["itens"].items() if isinstance(b["itens"], dict) else [])] + [""]
        elif t == "barras":
            o += [f"- {k}: **{v:g}** — {d}" for k, v, d in b["itens"]] + [""]
        elif t == "palavras":
            o.append(" ".join(x + "." for x in b["itens"]) + "\n")
        elif t == "curva":
            o.append(" ".join(f"{h[:2]}h:{v}" for h, v in b["itens"]) + "\n")
        elif t == "tabela":
            o.append("| " + " | ".join(map(str, b["colunas"])) + " |")
            o.append("|" + "---|" * len(b["colunas"]))
            o += ["| " + " | ".join(str(c) for c in l) + " |" for l in b["linhas"]] + [""]
        elif t == "aviso":
            o += [f"- {x}" for x in b["itens"]] + [""]
    return "md", "\n".join(o)


def _barra_wa(v):
    n = max(0, min(10, round(v / 10)))
    return "▰" * n + "▱" * (10 - n)


def _sel_wa(v):
    return "🟢" if v >= 62 else "🔴" if v <= 38 else "🟡"


def _lista_wa(itens, n, marca="•"):
    return [f"{marca} {x}" for _, x in itens[:n]]


def fmt_whatsapp(dados, pesos=None):
    """Texto pronto para colar no WhatsApp: *negrito*, _itálico_, blocos separados e barras. Pronto para mandar a um amigo."""
    B = {b["id"]: b for b in D.blocos(dados, pesos)}
    i = B["identidade"]
    SEP = "━━━━━━━━━━━━━━"
    L = [f"🌙 *{i['titulo'].upper()}*", f"✨ *{i['nome']}*", f"📅 {i['nascimento']}", SEP]
    if dados["modo"] == "natal":
        L.append("🔭 *O SEU CÉU DE NASCIMENTO*")
        L.append(f"☀️ *Sol:* {i['solar']['valor']} {i['solar'].get('glifo', '')} _(a sua essência)_")
        L.append(f"🌙 *Lua:* {i['lunar']['valor']} {i['lunar'].get('glifo', '')} _(o seu mundo emocional)_")
        if i["ascendente"]:
            L.append(f"⬆️ *Ascendente:* {i['ascendente']['valor']} {i['ascendente'].get('glifo', '')} _(a primeira impressão)_")
        mc = next((p for p in dados["pontos"] if p["id"] == "mc"), None)
        if mc:
            L.append(f"🏔️ *Meio do Céu:* {mc['signo_nome']} _(a vocação e o auge)_")
        L += ["", SEP, f"💎 *SUA PEDRA: {B['pedra']['itens']['nome']}*", f"_{B['pedra']['itens']['significado']}_",
              f"ℹ️ É a pedra tradicional do seu signo solar ({i['solar']['valor']}), pela lista clássica de pedras por signo. É tradição simbólica, não efeito comprovado.", ""]
        if B.get("sangue") and B["sangue"]["itens"].get("adjetivos"):
            L.append(f"🩸 *Tipo {B['sangue']['itens']['tipo']}* (tradição popular): " + ", ".join(B["sangue"]["itens"]["adjetivos"]))
            L.append("")
        L += [SEP, "🪞 *QUEM VOCÊ É*", B["personalidade"]["texto"], "", "💪 *SUA FORÇA*", B["forca"]["texto"], "", "✅ *PONTOS POSITIVOS*"]
        L += _lista_wa(B["positivos"]["itens"], 5, "✨")
        L += ["", "⚠️ *PONTOS DE ATENÇÃO*"] + _lista_wa(B["negativos"]["itens"], 3, "🔸")
        L += ["", "🌱 *DESAFIOS DO SEU MAPA*"] + _lista_wa(B["desafios"]["itens"], 3, "🔹")
        L += ["", "🌿 *O SEU LADO DESAFIADOR*", B["lado"]["texto"]]
        el = B["elementos"]["itens"]
        L += ["", "🔥 *ELEMENTOS E MODOS*"] + [f"{k}: {_barra_wa(v * 10 if v <= 10 else v)} {v:g}" for k, v, _ in el[:4]]
        L += ["", f"🔢 *Caminho de vida {B['numerologia']['itens']['numero']}:* {B['numerologia']['itens']['tema']}", "", SEP,
              "🧭 *CONSELHO DO SEU MAPA*", B["conselho"]["texto"], "", "🔑 _" + " · ".join(B["palavras"]["itens"]) + "_"]
    elif dados["modo"] == "dia":
        L += [f"🌗 *A LUA HOJE*", B["fase"]["texto"], "", "📊 *COMO ESTÁ CADA ÁREA* (0–100)"]
        for k, v, d in B["areas"]["itens"]:
            L.append(f"{_sel_wa(v)} *{k}* {_barra_wa(v)} {v}")
            L.append(f"   _{d}_")
        for cid in ("favoravel", "cuidado"):
            if cid in B:
                L += ["", ("✅ *FAVORECE*" if cid == "favoravel" else "⚠️ *CUIDADO*")] + _lista_wa(B[cid]["itens"], 3, "•")
        L += ["", f"⏰ *HORÁRIOS*", B["janelas"]["texto"]]
        if "retro" in B:
            L += ["", "↩️ " + B["retro"]["texto"]]
        L += ["", SEP, "🧭 *CONSELHO DO DIA*", B["conselho"]["texto"]]
    else:
        L += ["💞 *A QUÍMICA DE VOCÊS*", B["relacao"]["texto"], "", "📊 *ÁREAS DA RELAÇÃO* (0–100)"]
        for k, v, d in B["areas"]["itens"]:
            L.append(f"{_sel_wa(v)} *{k}* {_barra_wa(v)} {v}")
        L += ["", "💚 *O QUE FUNCIONA*"] + _lista_wa(B["fortes"]["itens"], 4, "✨")
        L += ["", "🔥 *ONDE ATRITA*"] + _lista_wa(B["atritos"]["itens"], 4, "🔸")
        L += ["", "🌱 *PARA CRESCER JUNTOS*"] + _lista_wa(B["desafios"]["itens"], 3, "🔹")
        L += ["", SEP, "💪 *A FORÇA DO CASAL*", B["forca"]["texto"], "", "🧭 *CONSELHO*", B["conselho"]["texto"]]
    L += ["", SEP, "_Leitura de reflexão: astrologia não é ciência exata._", "🔮 _Feito no ASTRAL_"]
    return "txt", "\n".join(L)


def fmt_frase(dados, pesos=None):
    B = {b["id"]: b for b in D.blocos(dados, pesos)}
    i = B["identidade"]
    if dados["modo"] == "natal":
        s = f"{i['nome']}: Sol em {i['solar']['valor']}, Lua em {i['lunar']['valor']}" + (f", ascendente {i['ascendente']['valor']}" if i["ascendente"] else "") + "."
    elif dados["modo"] == "dia":
        top = max(dados["areas"].items(), key=lambda kv: kv[1]["nota"])
        s = f"{i['nome']} em {dados['data']}: {dados['fase_lua']['nome']} em {i['lunar']['valor']}, melhor área {top[0].lower()} ({top[1]['nota']})."
    else:
        s = f"{i['nome']}: compatibilidade {dados['geral']}% — {dados['relacao_sois']}."
    return "txt", s


def fmt_json(dados, pesos=None):
    return "json", json.dumps({"dados": dados, "blocos": D.blocos(dados, pesos)}, ensure_ascii=False, indent=1)


def fmt_csv(dados, pesos=None):
    B = D.blocos(dados, pesos)
    s = io.StringIO()
    w = csv.writer(s, delimiter=";")
    for b in B:
        if b["tipo"] == "tabela":
            w.writerow([f"# {b['titulo']}"])
            w.writerow(b["colunas"])
            w.writerows(b["linhas"])
        elif b["tipo"] == "barras":
            w.writerow([f"# {b['titulo']}"])
            w.writerow(["item", "nota", "detalhe"])
            w.writerows(b["itens"])
    return "csv", s.getvalue()


def fmt_stories(dados, pesos=None):
    """Cartões 9:16 de tamanho fixo (corrige o bug da área cinza gigante). Ver vitrine.py."""
    from . import vitrine as V
    return V.stories(dados, D.blocos(dados, pesos), roda_svg, _pagina)


def _blocos_publicos(B):
    """V3 (20/11): nível usuário final — sem tabelas técnicas, sem curva e só o primeiro aviso."""
    out = [b for b in B if b["tipo"] not in ("tabela", "curva", "aviso")]
    av = next((b for b in B if b["tipo"] == "aviso"), None)
    if av:
        out.append(dict(av, itens=["Leitura de reflexão: astrologia não é ciência exata."]))
    return out


def fmt_pdf(dados, pesos=None):
    """PDF do usuário final (bonito e simples)."""
    return _pdf(dados, pesos, completo=False)


def fmt_pdf_pro(dados, pesos=None):
    """PDF profissional (todas as tabelas)."""
    return _pdf(dados, pesos, completo=True)


def _pdf(dados, pesos=None, completo=True):
    B = D.blocos(dados, pesos)
    if not completo:
        B = _blocos_publicos(B)
    try:
        import reportlab  # noqa: F401
    except ImportError:      # V2 (19/11): sem reportlab (ex.: ASTRAL.bat), o PDF sai pelo gerador próprio, sem biblioteca
        return "pdf", _FX.pdf_simples(B)
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib import colors
    ss = getSampleStyleSheet()
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, title="ASTRAL")
    fl = []
    clean = lambda s: ESC(str(s)).translate({0x2103: None, 0x211e: None}).replace("℞", "(R)")
    for b in B:
        if b["tipo"] == "identidade":
            fl.append(Paragraph(clean(b["titulo"] + " - " + b["nome"]), ss["Title"]))
            for k in ("solar", "lunar", "ascendente"):
                if b[k]:
                    fl.append(Paragraph(clean(f"{b[k]['rotulo']}: {b[k]['valor']}"), ss["Normal"]))
            continue
        if b["titulo"]:
            fl.append(Spacer(1, 8))
            fl.append(Paragraph(clean(b["titulo"]), ss["Heading2"]))
        t = b["tipo"]
        if t == "paragrafo":
            fl.append(Paragraph(clean(b["texto"]), ss["Normal"]))
        elif t == "lista":
            for _, x in b["itens"]:
                fl.append(Paragraph("- " + clean(x), ss["Normal"]))
        elif t == "quadro" and isinstance(b["itens"], dict):
            for k, v in b["itens"].items():
                fl.append(Paragraph(clean(f"{k}: {v}"), ss["Normal"]))
        elif t == "barras":
            for k, v, d in b["itens"]:
                fl.append(Paragraph(clean(f"{k}: {v:g} - {d}"), ss["Normal"]))
        elif t == "tabela":
            data = [[Paragraph(clean(c), ss["BodyText"]) for c in l] for l in [b["colunas"]] + b["linhas"]]
            tb = Table(data, repeatRows=1)
            tb.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), .3, colors.grey), ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey), ("FONTSIZE", (0, 0), (-1, -1), 7)]))
            fl.append(tb)
        elif t == "aviso":
            for x in b["itens"]:
                fl.append(Paragraph("- " + clean(x), ss["Italic"]))
    doc.build(fl)
    return "pdf", buf.getvalue()


REGISTRO = {
    "cartao": ("Cartão social (como o 'Meu Mapa Astral')", fmt_cartao), "stories": ("Stories em tela cheia (9:16)", fmt_stories),
    "roda": ("Roda astrológica em SVG", fmt_roda), "matriz": ("Matriz de aspectos", fmt_matriz), "ficha": ("Ficha completa com roda e tabelas", fmt_ficha),
    "relatorio": ("Relatório em Markdown", fmt_relatorio), "pdf": ("Relatório em PDF", fmt_pdf), "whatsapp": ("Mensagem curta com emojis", fmt_whatsapp),
    "frase": ("Uma frase-resumo", fmt_frase), "json": ("Dados completos em JSON", fmt_json), "csv": ("Tabelas em CSV (planilha)", fmt_csv),
}


# V2 (19/11): 7 formatos novos (calendário .ics, AAF, A4, carrossel, linha do tempo, áudio, compatibilidade) — ver formatos_extra.py
from . import formatos_extra as _FX  # noqa: E402
REGISTRO.update(_FX.REGISTRO_EXTRA)
# V3 (20/11): dois níveis — usuário final (bonito e simples) e profissional (completo)
REGISTRO["pdf"] = ("Relatório em PDF (usuário final)", fmt_pdf)
REGISTRO["pdf_pro"] = ("Relatório em PDF completo (profissional)", fmt_pdf_pro)
NIVEIS = _FX.NIVEIS
from .celestial import fmt_celestial, fmt_celestial_svg
REGISTRO["celestial"] = ("Cartao celestial (HTML)", fmt_celestial)
REGISTRO["celestial_svg"] = ("Cartao celestial (SVG)", fmt_celestial_svg)
NIVEIS = {k: list(v) for k, v in NIVEIS.items()}
NIVEIS["usuario"].extend(["celestial", "celestial_svg"])


def formatos_do_nivel(nivel):
    """'usuario', 'profissional' ou 'ambos' → lista de formatos."""
    if nivel in NIVEIS:
        return list(NIVEIS[nivel])
    return list(REGISTRO)


def nivel_de(formato):
    return next((n for n, fs in NIVEIS.items() if formato in fs), "profissional")


def gerar(dados, formato, pesos=None):
    ext, conteudo = REGISTRO[formato][1](dados, pesos)
    return ext, conteudo


def gravar(dados, formato, pasta, prefixo, pesos=None):
    ext, c = gerar(dados, formato, pesos)
    os.makedirs(pasta, exist_ok=True)
    caminho = os.path.join(pasta, f"{prefixo}__{formato}.{ext}")
    with open(caminho, "wb" if isinstance(c, bytes) else "w", **({} if isinstance(c, bytes) else {"encoding": "utf-8", "newline": "\n"})) as f:
        f.write(c)
    return caminho
