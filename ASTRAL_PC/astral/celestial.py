"""Cartao celestial ASTRAL: SVG local, sem ativos pessoais ou consultas externas.

Os dados e a geometria da roda vem exclusivamente dos mapas calculados pelo
motor nativo. As estrelas sao ornamentais, e nao posicoes astronomicas.
"""
import html
import random
from . import casal_cruzado as CC
from . import dados as D

ESC = html.escape
W, H = 1800, 1250
GOLD = "#f2d98a"
PALE = "#f7f2ff"
MUTE = "#bcb6d9"
KEYS = ("sol", "lua", "asc", "mer", "ven", "mar")


def _txt(x, y, value, size=28, color=PALE, anchor="start", serif=False):
    font = "Georgia, serif" if serif else "Segoe UI, Arial, sans-serif"
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'text-anchor="{anchor}" font-family="{font}">{ESC(str(value))}</text>')


def _fit(x, y, value, max_width=590, max_size=29, min_size=16, color=PALE):
    text = str(value)
    size = min(max_size, max(min_size, int(max_width / max(1, len(text)) / .57)))
    # Texto longo permanece integral no DOM; textLength evita corte ou sobreposicao.
    stretch = f' textLength="{max_width}" lengthAdjust="spacingAndGlyphs"' if len(text) * size * .57 > max_width else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-family="Segoe UI, Arial, sans-serif"{stretch}><title>{ESC(text)}</title>{ESC(text)}</text>')


def _box(x, y, w, h):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="29" fill="url(#cel_panel)" stroke="#aa8c54" stroke-width="1.6"/>'


def _name(mapa):
    return mapa["pessoa"].get("nome") or "Mapa natal"


def _nasc(mapa):
    p = mapa["pessoa"]
    data = str(p.get("data") or "").split("-")
    data = "/".join(reversed(data)) if len(data) == 3 else str(p.get("data") or "")
    hora = p.get("hora") or "hora desconhecida"
    return " | ".join(str(x) for x in (data, hora, p.get("cidade")) if x)


def _pts(mapa):
    return {p["id"]: p for p in mapa["pontos"]}


def _point_text(p, key):
    if key not in p:
        return f"{D.NOMES[key]}: n\u00e3o calculado"
    item = p[key]
    return f"{item['nome']}  {item['signo_nome']}  {item['grau']}" + (" R" if item.get("retro") else "")


def _aspect_text(a):
    if not a:
        return "Nenhum aspecto pontuado neste grupo"
    return f"{D.NOMES[a['a']]} {a['nome'].lower()} {D.NOMES[a['b']]} | orbe {a['orbe']:.2f}\u00b0"


def _starfield():
    rnd = random.Random(1877)  # estetica estavel; nao depende de dados pessoais.
    return ''.join(f'<circle cx="{rnd.uniform(45,W-45):.1f}" cy="{rnd.uniform(45,H-45):.1f}" '
                   f'r="{rnd.choice([.55,.8,1.05,1.45])}" fill="#fff0ba" opacity="{rnd.uniform(.14,.52):.2f}"/>'
                   for _ in range(250))


def svg(dados):
    # Importacao tardia: formatos registra esta funcao apos definir a roda nativa.
    from .formatos import roda_svg
    modo = dados["modo"]
    if modo == "casal":
        titulo, subtitulo = "Sinastria Celestial", "DOIS MAPAS | SINASTRIA POR CONTATOS"
        mapa = dados["A"]
    elif modo == "dia":
        titulo, subtitulo = "C\u00e9u de Tr\u00e2nsitos", "MAPA NATAL + TR\u00c2NSITOS DO DIA"
        mapa = dados["natal"]
    else:
        titulo, subtitulo = "Mapa Celestial", "MAPA NATAL | ASTROLOGIA SIMB\u00d3LICA"
        mapa = dados
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="cel_title cel_desc">',
         f'<title id="cel_title">{titulo}</title><desc id="cel_desc">Roda calculada pelo ASTRAL. Estrelas decorativas; interpreta\u00e7\u00e3o simb\u00f3lica.</desc>',
         '<defs><radialGradient id="cel_bg"><stop stop-color="#290d55"/><stop offset=".65" stop-color="#15182e"/><stop offset="1" stop-color="#080f1b"/></radialGradient>'
         '<linearGradient id="cel_gold"><stop stop-color="#fff1b6"/><stop offset=".5" stop-color="#b88d40"/><stop offset="1" stop-color="#f2d98a"/></linearGradient>'
         '<linearGradient id="cel_panel" x2="0" y2="1"><stop stop-color="#27213d"/><stop offset="1" stop-color="#111b2c"/></linearGradient></defs>',
         '<rect width="1800" height="1250" fill="url(#cel_bg)"/>', _starfield(),
         '<rect x="28" y="28" width="1744" height="1194" rx="42" fill="none" stroke="url(#cel_gold)" stroke-width="3"/>'
         '<rect x="41" y="41" width="1718" height="1168" rx="34" fill="none" stroke="#ad915e" opacity=".45"/>',
         _txt(900, 92, "ASTRAL  |  VITRINE CELESTIAL", 21, GOLD, "middle"),
         _txt(900, 156, titulo, 57, GOLD, "middle", True), _txt(900,193,subtitulo,19,MUTE,"middle"),
         _box(67, 217, 1000, 923), _box(1083, 217, 650, 923)]
    # Roda verdadeira preserva orientacao, casas, glifos, orbes e posicionamento.
    # Uma janela SVG externa mantem o viewBox nativo e nao reinterpreta angulos.
    o += ['<svg x="104" y="258" width="926" height="810" viewBox="0 0 820 820" preserveAspectRatio="xMidYMid meet">',
          roda_svg(dados, 820, nomes=True), '</svg>', _txt(567,1106,"RODA NATIVA ASTRAL  |  ESTRELAS DECORATIVAS",18,GOLD,"middle")]
    if modo == "casal":
        A, B = dados["A"], dados["B"]
        analise = CC.analise(A, B, float(dados.get("fator_orbe", 1.0)))
        for m, y in ((A, 267), (B, 405)):
            o.extend([_fit(1110,y,_name(m),max_size=29,color=GOLD),_fit(1110,y+29,_nasc(m),max_size=20,color=MUTE)])
            p = _pts(m)
            for j,k in enumerate(("sol","lua","asc")):
                o.append(_fit(1110,y+58+j*24,_point_text(p,k),max_size=21))
        o += [_txt(1110,555,"AFINIDADES SIMB\u00d3LICAS",22,GOLD),_txt(1110,622,analise["geral"],63,GOLD,serif=True),
              _txt(1220,615,"/ 100 | sinastria por temas",26,MUTE),_fit(1110,652,analise["rotulo"],max_size=22),
              _txt(1110,680,f"Nota por \u00e1reas: {dados['geral']}/100 (algoritmo distinto)",18,MUTE)]
        for i,v in enumerate(analise["temas"].values()):
            y=711+i*42; score=int(v["nota"]); color="#e6c875" if score >= 62 else "#b8a9d9" if score >= 44 else "#e399a0"
            o += [_fit(1110,y,v["nome"],max_width=520,max_size=21),_txt(1700,y,score,21,color,"end"),
                  f'<rect x="1110" y="{y+8}" width="590" height="6" rx="3" fill="#544665"/>',
                  f'<rect x="1110" y="{y+8}" width="{590*score/100:.1f}" height="6" rx="3" fill="{color}"/>']
        for i,(label,group) in enumerate((("AFINIDADE",analise["fortes"]),("PONTO DE ATEN\u00c7\u00c3O",analise["atritos"]))):
            y=1015+i*50
            o.extend([_txt(1110,y,label,17,GOLD),_fit(1110,y+25,_aspect_text(group[0] if group else None),max_size=20)])
    else:
        o += [_fit(1110,270,_name(mapa),max_size=36,color=GOLD),_fit(1110,306,_nasc(mapa),max_size=21,color=MUTE)]
        if modo=="dia":
            o.append(_fit(1110,341,"Tr\u00e2nsitos: "+str(dados.get("data","")),max_size=22,color=GOLD))
        else:
            o.append(_fit(1110,341,"Casas: "+str(mapa.get("sistema_casas") or "n\u00e3o calculadas"),max_size=22,color=GOLD))
        p = _pts(mapa)
        keys = list(KEYS)+[k for k in p if k not in KEYS]
        for i,k in enumerate(keys[:15]):
            y=395+i*44
            o.extend([_fit(1110,y,_point_text(p,k),max_size=25),f'<line x1="1110" x2="1700" y1="{y+13}" y2="{y+13}" stroke="#685779" opacity=".45"/>'])
        o.append(_fit(1110,1085,"Sem hora conhecida: ascendente e casas indispon\u00edveis" if not mapa.get("hora_conhecida") else "Posi\u00e7\u00f5es conforme efem\u00e9rides do ASTRAL",max_size=19,color=MUTE))
    o += [_txt(900,1180,"LEITURA ASTROL\u00d3GICA SIMB\u00d3LICA  |  N\u00c3O \u00c9 PREVIS\u00c3O NEM PROBABILIDADE",19,MUTE,"middle"), '</svg>']
    return ''.join(o)


def fmt_celestial_svg(dados, pesos=None):
    return "svg", svg(dados)


def fmt_celestial(dados, pesos=None):
    return "html", ('<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">'
                    '<meta name="viewport" content="width=device-width, initial-scale=1">'
                    '<title>ASTRAL | Vitrine celestial</title><style>body{margin:0;background:#080f1b;color:white}'
                    'main{max-width:1500px;margin:0 auto;padding:12px}main>svg{width:100%;height:auto;display:block}'
                    '@media print{main{padding:0;max-width:none}body{background:white}main>svg{print-color-adjust:exact;-webkit-print-color-adjust:exact}}'
                    '</style></head><body><main>'+svg(dados)+'</main></body></html>')
