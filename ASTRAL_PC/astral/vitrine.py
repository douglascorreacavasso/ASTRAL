# -*- coding: utf-8 -*-
"""ASTRAL · MODO VITRINE (06/12): o cartão bonito e o Stories do modo simples.

Pedido do doug: o cartão não pode ter círculo só com a inicial. Layout "folha A4": nome em cima, os signos Solar/Lunar/Ascendente/Meio do Céu
alinhados embaixo do nome, a roda grande e detalhada (padrão de mapa natal) e os subdados embaixo. Cores suaves (sem neon, sem piscar).
O Stories é uma galeria de cartões 9:16 de tamanho fixo (antes: seções de 100vh dentro de um iframe que crescia sem parar = área cinza enorme)."""
import base64
import html
import os
from . import efemerides as E
from . import textos as T

ESC = html.escape
VS = "︎"
COR_EL = {"fogo": "#e8ab82", "terra": "#b4c496", "ar": "#a6cce4", "água": "#b3bbe6"}

CSS_VITRINE = """
body{background:radial-gradient(ellipse at 50% -10%,#2c2556 0,#17142f 55%,#100e22 100%) fixed;color:#efeaf8}
.vt{max-width:1040px;margin:0 auto;padding:26px 18px 44px;position:relative}
.vt-topo{text-align:center;position:relative;padding:6px 0 4px}
.vt-orn{color:#d8bf86;letter-spacing:12px;font-size:15px}
.vt-rot{font-size:15px;letter-spacing:7px;color:#d8bf86;text-transform:uppercase;margin-top:4px}
.vt-nome{font-family:Georgia,'Times New Roman',serif;font-weight:400;font-size:clamp(34px,6vw,58px);color:#f3eefc;margin:8px 0 2px;letter-spacing:1px}
.vt-nasc{color:#bdb4de;font-size:17px}
.vt-foto{width:92px;height:92px;border-radius:50%;object-fit:cover;border:2px solid #d8bf86;margin:0 auto 8px;display:block}
.vt-quatro{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:22px 0 10px}
.vt-sg{background:linear-gradient(170deg,#2a2452,#1d1938);border:1px solid #5d5090;border-top:3px solid var(--c);border-radius:16px;padding:12px 8px 12px;text-align:center}
.vt-sg small{display:block;font-size:12px;letter-spacing:2.5px;text-transform:uppercase;color:#bdb4de}
.vt-sg b{display:block;font-size:46px;line-height:1.1;color:var(--c);font-weight:400;font-family:'Segoe UI Symbol',Arial,sans-serif}
.vt-sg span{display:block;font-size:20px;color:#f3eefc;font-family:Georgia,serif}
.vt-sg em{display:block;font-size:12.5px;color:#9f96c9;font-style:normal;margin-top:2px}
.vt-roda{margin:12px auto 6px;max-width:860px}
.vt-roda svg{width:100%;height:auto;display:block;border-radius:22px;box-shadow:0 8px 40px #0008}
.vt-papel{display:none}
.vt-sec{display:flex;align-items:center;gap:12px;margin:30px 0 12px;color:#d8bf86;font-size:15px;letter-spacing:5px;text-transform:uppercase;justify-content:center}
.vt-sec:before,.vt-sec:after{content:"";height:1px;flex:1;background:linear-gradient(90deg,transparent,#8a7a4c,transparent)}
.vt-leg{display:grid;grid-template-columns:repeat(auto-fill,minmax(205px,1fr));gap:8px}
.vt-pl{display:grid;grid-template-columns:34px 1fr;grid-template-rows:auto auto;column-gap:8px;background:#221d44;border:1px solid #4a4079;border-radius:12px;padding:7px 10px;align-items:center}
.vt-pl b{grid-row:1/3;font-size:27px;color:#f3eefc;text-align:center;font-weight:400;font-family:'Segoe UI Symbol',Arial,sans-serif}
.vt-pl span{font-size:16px;color:#f3eefc}.vt-pl i{font-style:normal;font-size:14px;color:#bdb4de}
.vt-lenda{display:flex;flex-wrap:wrap;gap:6px 18px;justify-content:center;color:#a79fcf;font-size:13.5px;margin:8px 0 0}
.vt-lenda svg{vertical-align:middle;margin-right:5px}
.vt .grade{grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:16px}
.vt .caixa{background:linear-gradient(170deg,#272150,#1c1838);border:1px solid #5d5090;border-radius:18px;padding:16px 18px;box-shadow:inset 0 1px 0 #ffffff14}
.vt .caixa h2{font-size:19px;color:#d8bf86;letter-spacing:2px;text-transform:uppercase;font-weight:400;border-bottom:1px solid #4a4079;padding-bottom:8px;margin-bottom:10px}
.vt .caixa li:before{color:#d8bf86}
.vt .pal{font-size:21px;margin-top:20px}
.vt .rodape{font-size:30px;color:#f3eefc;margin-top:26px}
.vt .aviso{color:#a79fcf}
.vt-pedra .porque{margin:8px 0 0;font-size:14.5px;color:#bdb4de;border-top:1px dashed #4a4079;padding-top:8px;text-align:left}
@media(max-width:700px){.vt-quatro{grid-template-columns:repeat(2,1fr)}}
@media print{
 body{background:#fff!important;color:#222}
 .vt-tela{display:none}.vt-papel{display:block}
 .vt .caixa,.vt-sg,.vt-pl{background:#fff!important;border-color:#8a7fb0!important;box-shadow:none!important;color:#222}
 .vt-nome,.vt-sg span,.vt-pl span,.vt .rodape,.vt-pl b{color:#2a2440!important}
 .vt-sg small,.vt-nasc,.vt-pl i,.vt .aviso,.vt-lenda{color:#555!important}
 .vt-rot,.vt-orn,.vt-sec,.vt .caixa h2{color:#8a6d1a!important}
 .vt-roda svg{box-shadow:none}.vt{-webkit-print-color-adjust:exact;print-color-adjust:exact}
 .vt .caixa,.vt-sg{break-inside:avoid}
}
"""


def _mc(dados):
    pts = dados["pontos"] if dados["modo"] == "natal" else (dados["natal"]["pontos"] if dados["modo"] == "dia" else None)
    if not pts:
        return None
    return next((p for p in pts if p["id"] == "mc"), None)


def _chip(rotulo, signo_idx, extra="", simbolo=None, vazio=""):
    if signo_idx is None:
        return (f'<div class="vt-sg" style="--c:#6f66a0"><small>{ESC(rotulo)}</small><b>—</b><span>sem a hora</span><em>{ESC(vazio)}</em></div>')
    nome, glifo, el = E.SIGNOS[signo_idx][:3]
    return (f'<div class="vt-sg" style="--c:{COR_EL[el]}"><small>{ESC(rotulo)}</small><b>{glifo}{VS}</b><span>{ESC(nome)}</span>'
            f'<em>{ESC(extra or ("signo de " + el))}</em></div>')


def _idx(nome):
    for i, s in enumerate(E.SIGNOS):
        if s[0] == nome:
            return i
    return None


def _quatro(dados, idn):
    """Solar, Lunar, Ascendente e Meio do Céu lado a lado (a pedido do doug: 'alinhados embaixo do nome')."""
    sol = _idx(idn["solar"]["valor"]) if idn["solar"] else None
    lunar = idn["lunar"]
    li = _idx(lunar["valor"].split(" ")[0]) if lunar else None
    asc = idn["ascendente"]
    ai = _idx(asc["valor"]) if asc else None
    mc = _mc(dados)
    mi = mc["signo"] if mc else None
    prov = "provável (sem a hora)" if lunar and lunar.get("provavel") else ""
    quatro = [_chip("Signo Solar", sol, "o brilho, a essência"), _chip("Signo Lunar", li, prov or "o mundo emocional"),
              _chip("Ascendente", ai, "a primeira impressão", vazio="informe a hora de nascimento") if dados["modo"] == "natal" or ai is not None
              else _chip("Ascendente", None, vazio="só no mapa natal"),
              _chip("Meio do Céu", mi, "a vocação, o auge", vazio="informe a hora de nascimento") if dados["modo"] != "casal" else _chip("Meio do Céu", None, vazio="só no mapa natal")]
    return '<div class="vt-quatro">' + "".join(quatro) + "</div>"


def _pontos_natal(dados):
    if dados["modo"] == "natal":
        return dados["pontos"]
    if dados["modo"] == "dia":
        return dados["natal"]["pontos"]
    return None


def _legenda_planetas(dados):
    pts = _pontos_natal(dados)
    if not pts:
        return ""
    cel = []
    for p in pts:
        sg = E.SIGNOS[p["signo"]]
        casa = f' · casa {p["casa"]}' if p.get("casa") else ""
        cel.append(f'<div class="vt-pl"><b>{ESC(p["glifo"])}{VS if p["id"] not in ("asc", "mc") else ""}</b><span>{ESC(p["nome"])}{" ℞" if p.get("retro") else ""}</span>'
                   f'<i>{sg[1]}{VS} {ESC(sg[0])} {ESC(p["grau"])}{casa}</i></div>')
    return '<div class="vt-sec">Onde está cada astro</div><div class="vt-leg">' + "".join(cel) + "</div>"


def _legenda_roda(com_asc=True):
    return ('<div class="vt-lenda"><span>Anel externo: os 12 signos (cor = elemento)</span><span>Números 1–12: as casas</span>'
            '<span>Símbolos brancos: planetas e o grau em que estão</span><span>Linhas coloridas: aspectos (azul = harmonia, rosa = tensão, dourado = fusão)</span>'
            + ('<span>AC = Ascendente · MC = Meio do Céu</span>' if com_asc else '') + '</div>')


def _foto(dados):
    p = dados["pessoa"] if dados["modo"] == "natal" else None
    if p and p.get("foto") and os.path.exists(p["foto"]):
        ext = os.path.splitext(p["foto"])[1].lower().strip(".") or "jpeg"
        with open(p["foto"], "rb") as f:
            return f'<img class="vt-foto" alt="foto" src="data:image/{ext};base64,{base64.b64encode(f.read()).decode()}">'
    return ""


def cartao(dados, B, roda_svg, bloco_html, pagina):
    """Devolve ('html', página). Só a pessoa cadastrada com foto de verdade mostra foto; nunca mais o círculo com a inicial."""
    idn = next(b for b in B if b["tipo"] == "identidade")
    rest = [b for b in B if b["tipo"] != "identidade"]
    quadros = [b for b in rest if b["tipo"] == "quadro" and b["id"] in ("pedra", "sangue")]
    corpo = [b for b in rest if not (b["tipo"] == "quadro" and b["id"] in ("pedra", "sangue", "numerologia", "composto"))
             and b["tipo"] not in ("palavras", "tabela", "aviso") and b["id"] != "rodape"]
    ex = [b for b in rest if b["id"] in ("numerologia", "composto")]
    pal = "".join(bloco_html(b) for b in rest if b["tipo"] == "palavras")
    rod = next((b["texto"] for b in rest if b["id"] == "rodape"), "")
    cx = "".join(bloco_html(b).replace('<div class="caixa"', '<div class="caixa vt-pedra"' if b["id"] == "pedra" else '<div class="caixa"', 1) for b in quadros + corpo + ex)
    roda = (f'<div class="vt-roda vt-tela">{roda_svg(dados, 760, nomes=True)}</div>'
            f'<div class="vt-roda vt-papel">{roda_svg(dados, 760, nomes=True, claro=True)}</div>')
    c = (f'<div class="cartao vt"><div class="vt-topo">{_foto(dados)}<div class="vt-orn">✦ ☾ ✦</div><div class="vt-rot">{ESC(idn["titulo"])}</div>'
         f'<h1 class="vt-nome">{ESC(idn["nome"])}</h1><div class="vt-nasc">{ESC(idn["nascimento"])}</div></div>'
         f'{_quatro(dados, idn)}{roda}{_legenda_roda(bool(idn.get("ascendente")))}{_legenda_planetas(dados)}'
         f'<div class="vt-sec">Seus detalhes</div><div class="grade">{cx}</div>{pal}<div class="rodape">{ESC(rod)}</div>'
         f'<p class="aviso" style="text-align:center;margin-top:18px">Leitura de reflexão (astrologia não é ciência exata). Gerado pelo ASTRAL.</p></div>')
    return "html", pagina(idn["titulo"] + " · " + idn["nome"], c, CSS_VITRINE)


# ================================================================================================ STORIES (cartões 9:16 de tamanho fixo)
CSS_STORIES = """
body{background:#100e22;margin:0}
.st-galeria{display:flex;flex-wrap:wrap;gap:18px;justify-content:center;padding:20px 12px 30px}
.st{width:340px;height:604px;border-radius:26px;position:relative;overflow:hidden;display:flex;flex-direction:column;padding:34px 22px 22px;color:#f3eefc;
 border:1px solid #6d609f;box-shadow:0 6px 28px #0007;flex:none}
.st-prog{position:absolute;left:16px;right:16px;top:12px;display:flex;gap:4px}
.st-prog i{flex:1;height:3px;border-radius:3px;background:#ffffff30}.st-prog i.on{background:#e6d19a}
.st-tit{font-size:15px;letter-spacing:4px;text-transform:uppercase;color:#e6d19a;text-align:center;margin:6px 0 10px}
.st-cx{flex:1;display:flex;flex-direction:column;justify-content:center;gap:10px;min-height:0;overflow:hidden}
.st p{margin:0;line-height:1.45}.st ul{margin:0;padding:0;list-style:none}.st li{padding:4px 0 4px 22px;position:relative;line-height:1.35}
.st li:before{content:"✦";position:absolute;left:0;color:#e6d19a;font-size:12px;top:7px}
.st-n{text-align:right;color:#bdb4de;font-size:12px;margin-top:6px}
.st-capa{align-items:center;text-align:center}
.st-capa .nome{font-family:Georgia,serif;font-size:40px;line-height:1.1;margin:6px 0}
.st-capa .sg{display:grid;grid-template-columns:1fr 1fr;gap:8px;width:100%;margin-top:6px}
.st-capa .sg div{background:#ffffff12;border-radius:14px;padding:6px 4px;font-size:14px}
.st-capa .sg b{display:block;font-size:30px;font-weight:400;font-family:'Segoe UI Symbol',Arial,sans-serif}
.st-capa svg{width:210px;height:210px;border-radius:18px}
.st-barra{display:grid;grid-template-columns:96px 1fr 34px;gap:6px;align-items:center;margin:3px 0;font-size:14px}
.st-barra .tr{background:#ffffff1e;border-radius:6px;height:10px;overflow:hidden}.st-barra .tr i{display:block;height:100%;background:#e6d19a}
.st-big{font-size:46px;text-align:center;font-family:Georgia,serif;line-height:1.1}
.st-pal{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;font-size:24px;font-style:italic;color:#e6d19a}
.st-leg{font-size:12.5px;color:#bdb4de;text-align:center}
"""

FUNDOS = ["linear-gradient(165deg,#2e2760,#161230)", "linear-gradient(165deg,#1f3558,#14122e)", "linear-gradient(165deg,#4b2552,#16122e)",
          "linear-gradient(165deg,#22425a,#17132f)", "linear-gradient(165deg,#3b2a63,#1a1535)", "linear-gradient(165deg,#523246,#17122d)"]


def _fonte(chars):
    return 19 if chars < 170 else 17 if chars < 300 else 15.5 if chars < 460 else 14


def _story_conteudo(b):
    t = b["tipo"]
    if t == "paragrafo":
        tx = b["texto"]
        return f'<p style="font-size:{_fonte(len(tx))}px">{ESC(tx)}</p>', len(tx)
    if t == "lista":
        itens = [x for _, x in b["itens"]][:6]
        n = sum(len(x) for x in itens)
        return f'<ul style="font-size:{_fonte(n * 0.6)}px">' + "".join(f"<li>{ESC(x)}</li>" for x in itens) + "</ul>", n
    if t == "quadro":
        it = b["itens"]
        if "nome" in it:
            porque = f'<p class="st-leg">{ESC(it["origem"])}</p>' if it.get("origem") else ""
            return (f'<div class="st-big">{ESC(it["nome"])}</div><p style="text-align:center;font-size:18px">{ESC(it["significado"])}</p>'
                    f'<p style="text-align:center;font-size:14px;color:#bdb4de">{ESC(it["frase"])}</p>{porque}'), 0
        if "adjetivos" in it:
            return (f'<div class="st-big">{ESC(it["tipo"])}</div><p style="text-align:center;font-size:18px">{ESC(", ".join(it["adjetivos"]))}</p>'
                    f'<p class="st-leg">{ESC(it["nota"])}</p>'), 0
        if "numero" in it:
            return f'<div class="st-big">{it["numero"]}</div><p style="text-align:center;font-size:18px">{ESC(it["tema"])}</p>', 0
        return "<ul>" + "".join(f"<li><b>{ESC(k)}:</b> {ESC(str(v))}</li>" for k, v in list(it.items())[:6]) + "</ul>", 0
    if t == "barras":
        mx = max(1.0, max(v for _, v, _ in b["itens"]))
        topo = 100.0 if mx <= 100 and b["id"] != "elementos" else mx
        return "".join(f'<div class="st-barra"><span>{ESC(k)}</span><span class="tr"><i style="width:{min(100, v / topo * 100):.0f}%"></i></span><b>{v:g}</b></div>'
                       for k, v, _ in b["itens"][:9]), 0
    if t == "palavras":
        return '<div class="st-pal">' + "".join(f"<span>{ESC(x)}.</span>" for x in b["itens"]) + "</div>", 0
    return "", 0


def stories(dados, B, roda_svg, pagina):
    idn = next(b for b in B if b["tipo"] == "identidade")
    cartoes = []
    quatro = [("☉", "Solar", idn["solar"]), ("☽", "Lunar", idn["lunar"]), ("AC", "Ascendente", idn["ascendente"])]
    mc = _mc(dados)
    if mc:
        quatro.append(("MC", "Meio do Céu", {"valor": E.SIGNOS[mc["signo"]][0], "glifo": E.SIGNOS[mc["signo"]][1]}))
    sg = "".join(f'<div><b>{ESC(x["glifo"]) if x and x.get("glifo") else g}</b>{ESC(r)}<br><span style="color:#e6d19a">{ESC(x["valor"]) if x else "sem a hora"}</span></div>'
                 for g, r, x in quatro)
    capa = (f'<div class="st-tit">{ESC(idn["titulo"])}</div><div class="st-cx st-capa"><div class="nome">{ESC(idn["nome"])}</div>'
            f'<div class="sg">{sg}</div>{roda_svg(dados, 420)}</div>')
    corpo = []
    for b in B:
        if b["tipo"] == "identidade":
            continue
        h, _ = _story_conteudo(b)
        if h:
            corpo.append((b.get("titulo") or "", h))
    total = len(corpo) + 1
    prog = lambda n: '<div class="st-prog">' + "".join(f'<i class="{"on" if i <= n else ""}"></i>' for i in range(total)) + "</div>"
    cartoes.append(f'<section class="st" style="background:{FUNDOS[0]}">{prog(0)}{capa}<div class="st-n">1/{total}</div></section>')
    for k, (tit, h) in enumerate(corpo, start=1):
        cartoes.append(f'<section class="st" style="background:{FUNDOS[k % len(FUNDOS)]}">{prog(k)}<div class="st-tit">{ESC(tit)}</div>'
                       f'<div class="st-cx">{h}</div><div class="st-n">{k + 1}/{total}</div></section>')
    corpo_html = (f'<div class="st-galeria" data-cartoes="{total}">' + "".join(cartoes) + "</div>"
                  '<p class="aviso" style="text-align:center;padding:0 16px 20px;font-size:14px">Cada cartão tem proporção de Stories (9:16). Use os botões acima da moldura para baixar cada um como foto (1080×1920, já com o texto) e postar no status. Leitura de reflexão.</p>')
    return "html", pagina("Stories · " + idn["nome"], corpo_html, CSS_STORIES)


def hero(dados, B, roda_svg):
    """Topo da tela 'Meu mapa' (modo simples): os quatro signos e a roda grande, como no cartão. Só o mapa natal."""
    idn = next(b for b in B if b["tipo"] == "identidade")
    return (f'<div class="vt-hero">{_quatro(dados, idn)}<div class="vt-roda">{roda_svg(dados, 700, nomes=True)}</div>{_legenda_roda(bool(idn.get("ascendente")))}</div>')
