# -*- coding: utf-8 -*-
"""ASTRAL · PERGUNTAR AO CÉU (06/12): pergunta livre, melhores datas e conselho por horário em linguagem de leigo.

Pedido do doug: 'quando conheço alguém novo?', 'qual o melhor dia para investir?', 'tenho viagem dia 20, devo?'. O mapa responde com
datas e o MOTIVO, e o dia vira faixas de horário com conselho direto (segure o dinheiro / pode arriscar / procure o amor aqui...).
Usa SÓ o motor que já existe (eletiva.avaliar: camadas com pesos que mudam só com o retorno do usuário). Nada de modelo externo."""
import datetime
import html
import re
import unicodedata
from . import eletiva as EL

ESC = html.escape
MESES = ["janeiro", "fevereiro", "marco", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
MES_BONITO = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
DIAS_SEM = ["segunda", "terca", "quarta", "quinta", "sexta", "sabado", "domingo"]
DIA_BONITO = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]

EXEMPLOS = ["Quando é o melhor momento para eu conhecer alguém novo?", "Qual o melhor dia para fazer um investimento?",
            "Tenho uma viagem dia 20, devo ir? O que o mapa diz?", "Quando é bom para pedir aumento no trabalho?",
            "Vale a pena assinar o contrato na sexta?", "Qual o melhor período para eu me mudar?"]


def _norm(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if unicodedata.category(c) != "Mn")


# (objetivo, subtema, rótulo para a pessoa, palavras)
INTENCOES = [
    ("Amor", "novo", "Amor: conhecer alguém novo", r"conhec\w* (alguem|gente|pessoas|um amor|o amor|meu amor)|arranj\w* (um )?(marido|esposa|namorad\w*|parceir\w*|amor)|(marido|esposa|namorad[oa]|parceir[oa]).{0,12}(novo|nova)|paquer|solteir|encontr\w* (um|o) amor|achar (um )?amor|primeiro encontro|ficar com alguem|crush"),
    ("Amor", "relacao", "Amor: a relação que já existe", r"namorad|marido|esposa|casament|casar|relacionament|noivad|pedir em|reconcili|voltar com|conversa sobre (a )?relacao|meu amor|amor|romanc"),
    ("Dinheiro", "geral", "Dinheiro e investimento", r"invest|dinheiro|financ|comprar|compra|vender|venda|acao|acoes|bolsa|poupar|emprestimo|salario|negocio|lucro|cripto|bitcoin|tesouro|aposta"),
    ("Profissão", "geral", "Trabalho e carreira", r"emprego|trabalh|entrevista|promoc|carreira|chefe|reuniao|curriculo|concurso|profiss|aumento|demissao|pedir demissao|empresa|projeto"),
    ("Viagem", "geral", "Viagem", r"viaj|voo|passagem|ferias|viagem|passeio|cruzeiro|mochilao|aeroporto|estrada"),
    ("Mudança de casa", "geral", "Mudança de casa", r"mudar|mudanca|apartamento|casa nova|imovel|alugar|aluguel|comprar (uma )?casa|reforma"),
    ("Assinar contrato", "geral", "Contrato e documentos", r"contrato|assinar|assinatura|escritura|documento|fechar negocio|acordo|sociedade|registro"),
    ("Saúde", "geral", "Saúde e cuidados", r"saude|cirurgia|operac|consulta|exame|tratamento|medic|dieta|emagrec|academia|dentista|parto|vacina"),
]
OBJ_ROTULO = {"Amor": "Amor", "Dinheiro": "Dinheiro", "Profissão": "Trabalho", "Viagem": "Viagem", "Mudança de casa": "Mudança de casa", "Assinar contrato": "Contrato", "Saúde": "Saúde"}


def entender(texto, hoje, objetivo=None):
    """Lê a pergunta livre e devolve assunto, dia (ou período) e hora, tudo em palavras simples."""
    n = _norm(texto or "")
    obj = sub = rot = None
    for o, s, r, rx in INTENCOES:
        if re.search(rx, n):
            obj, sub, rot = o, s, r
            break
    if objetivo and objetivo in EL.OBJETIVOS:                 # a escolha manual (botões) manda mais que a leitura do texto
        if objetivo != obj:
            sub = "novo" if objetivo == "Amor" and ("novo" in n or "alguem" in n) else "geral"
        obj = objetivo
        rot = next((r for o, s, r, _ in INTENCOES if o == obj and s == sub), None) or OBJ_ROTULO.get(obj, obj)
    dia, hora, ini, fim = None, None, None, None
    m = re.search(r"\b(\d{1,2})\s*h(?:\s*(\d{2}))?\b|\bas (\d{1,2})(?::(\d{2}))?(?!\d)", n)
    if m:
        hh = int(m.group(1) or m.group(3))
        mm = int(m.group(2) or m.group(4) or 0)
        if 0 <= hh < 24 and 0 <= mm < 60:
            hora = f"{hh:02d}:{mm:02d}"
    mes_rx = "|".join(MESES + ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"])
    def _mes(nome):
        for i, mm_ in enumerate(MESES):
            if mm_.startswith(nome[:3]):
                return i + 1
    try:
        if (m := re.search(r"\b(\d{1,2})/(\d{1,2})(?:/(\d{2,4}))?\b", n)):
            a = int(m.group(3)) if m.group(3) else hoje.year
            a += 2000 if a < 100 else 0
            dia = datetime.date(a, int(m.group(2)), int(m.group(1)))
            if not m.group(3) and dia < hoje:
                dia = datetime.date(a + 1, dia.month, dia.day)
        elif (m := re.search(rf"\b(\d{{1,2}}) de ({mes_rx})\b(?: de (\d{{4}}))?", n)):
            a = int(m.group(3)) if m.group(3) else hoje.year
            dia = datetime.date(a, _mes(m.group(2)), int(m.group(1)))
            if not m.group(3) and dia < hoje:
                dia = datetime.date(a + 1, dia.month, dia.day)
        elif (m := re.search(r"\bdia (\d{1,2})\b", n)):
            d = int(m.group(1))
            ano, mes = hoje.year, hoje.month
            if d < hoje.day:
                mes += 1
                if mes > 12:
                    mes, ano = 1, ano + 1
            dia = datetime.date(ano, mes, d)
        elif "depois de amanha" in n:
            dia = hoje + datetime.timedelta(days=2)
        elif "amanha" in n:
            dia = hoje + datetime.timedelta(days=1)
        elif re.search(r"\bhoje\b", n):
            dia = hoje
        elif (m := re.search(r"\b(?:proxim[ao] |na |no |nesta |neste |esta |este )?(segunda|terca|quarta|quinta|sexta|sabado|domingo)\b", n)):
            alvo = DIAS_SEM.index(m.group(1))
            dia = hoje + datetime.timedelta(days=(alvo - hoje.weekday()) % 7 or 7)
    except ValueError:
        dia = None
    if dia is None:
        if (m := re.search(r"proxim\w* (\d+) (dia|semana|mes|meses)", n)):
            k = int(m.group(1)) * {"dia": 1, "semana": 7, "mes": 30, "meses": 30}[m.group(2)]
            ini, fim = hoje, hoje + datetime.timedelta(days=min(k, 366))
        elif re.search(r"semana que vem|proxima semana", n):
            ini = hoje + datetime.timedelta(days=(7 - hoje.weekday()))
            fim = ini + datetime.timedelta(days=6)
        elif re.search(r"mes que vem|proximo mes", n):
            a, mm_ = (hoje.year + (hoje.month == 12), hoje.month % 12 + 1)
            ini = datetime.date(a, mm_, 1)
            fim = (datetime.date(a + (mm_ == 12), mm_ % 12 + 1, 1) - datetime.timedelta(days=1))
        elif re.search(r"ano que vem|proximo ano", n):
            ini, fim = datetime.date(hoje.year + 1, 1, 1), datetime.date(hoje.year + 1, 12, 31)
        elif re.search(r"(este|esse|neste|nesse) ano|fim do ano|ate dezembro", n):
            ini, fim = hoje, datetime.date(hoje.year, 12, 31)
        elif (m := re.search(rf"\b(?:em |no mes de |de )?({'|'.join(MESES)})\b", n)):
            mm_ = _mes(m.group(1))
            a = hoje.year + (1 if mm_ < hoje.month else 0)
            ini = datetime.date(a, mm_, 1) if not (a == hoje.year and mm_ == hoje.month) else hoje
            fim = datetime.date(a + (mm_ == 12), mm_ % 12 + 1, 1) - datetime.timedelta(days=1)
        else:
            ini, fim = hoje, hoje + datetime.timedelta(days=60)
    return {"objetivo": obj, "sub": sub or "geral", "rotulo": rot, "dia": dia, "hora": hora, "ini": ini, "fim": fim}


# ------------------------------------------------------------------ varredura de dias
def _quando(d):
    return f"{DIA_BONITO[d.weekday()]}, {d:%d/%m}"


def varrer(mapa, obj, ini, fim, local, peso=None):
    """local(dia_date, minutos) -> (lat, lon, fuso). Devolve uma linha por dia: {dia, score, nota_max, min_max, camadas}."""
    n = (fim - ini).days + 1
    amostras = (9 * 60, 14 * 60, 19 * 60) if n <= 31 else ((11 * 60, 17 * 60) if n <= 180 else (14 * 60,))     # celular fraco: menos amostras quanto maior o período
    out = []
    for k in range(n):
        d = ini + datetime.timedelta(days=k)
        iso = d.isoformat()
        melhor = None
        notas = []
        for mi in amostras:
            lat, lon, fu = local(d, mi)
            r = EL.avaliar(mapa, obj, iso, mi, fu, lat, lon, peso)
            notas.append(r["nota"])
            if melhor is None or r["nota"] > melhor[1]["nota"]:
                melhor = (mi, r)
        out.append({"dia": d, "score": 0.5 * sum(notas) / len(notas) + 0.5 * max(notas), "nota_max": melhor[1]["nota"], "min_max": melhor[0],
                    "camadas": melhor[1]["camadas"], "vazia": melhor[1]["lua_vazia"]})
    return out


def _separados(lista, k, folga=4):
    esc = []
    for x in lista:
        if all(abs((x["dia"] - y["dia"]).days) >= folga for y in esc):
            esc.append(x)
        if len(esc) == k:
            break
    return esc


def classe(score, dias):
    """Cor do dia relativa ao período perguntado (quartis) com trava absoluta: o céu nunca é 100% bom nem 100% ruim."""
    ss = sorted(d["score"] for d in dias)
    q = lambda f: ss[min(len(ss) - 1, int(f * (len(ss) - 1)))]
    hi, lo = q(0.75), q(0.25)
    if score >= hi and score >= 0.53:
        return "bom"
    if score <= lo and score <= 0.50:
        return "delicado"
    return "medio"


COR = {"bom": "#79c28f", "medio": "#e0c576", "delicado": "#e59aa8"}
ICONE = {"bom": "🟢", "medio": "🟡", "delicado": "🔴"}
TXT_NIVEL = {"bom": "favorável", "medio": "neutro", "delicado": "pede cuidado"}


# ------------------------------------------------------------------ motivos em palavras simples
HORA_DICA = {
    "Amor": {"Vênus": "encontros, flerte e carinho", "Lua": "intimidade e conversa de coração", "Júpiter": "otimismo e gente nova", "Sol": "aparecer e ser notado",
             "Mercúrio": "conversar e mandar mensagem", "Marte": "atração, mas também briga", "Saturno": "frieza e distância"},
    "Dinheiro": {"Júpiter": "investir e crescer", "Vênus": "ganhos e negociação agradável", "Sol": "decidir com autoridade", "Mercúrio": "contas, números e propostas",
                 "Lua": "gasto por emoção", "Marte": "decisões impulsivas", "Saturno": "cortar e guardar"},
    "Profissão": {"Sol": "se destacar e decidir", "Júpiter": "crescer e ser reconhecido", "Vênus": "boas relações no trabalho", "Mercúrio": "reuniões e propostas",
                  "Lua": "oscilação de humor", "Marte": "conflito e pressa", "Saturno": "trabalho duro e disciplina"},
}
GEN_DICA = {"Sol": "decidir e se destacar", "Lua": "sentimento e rotina", "Mercúrio": "conversar e resolver papelada", "Vênus": "harmonia e conforto",
            "Marte": "ação, mas com pressa", "Júpiter": "crescer e ter sorte", "Saturno": "cautela e limites"}


def motivos(camadas, obj, ate=3):
    """Traduz as camadas do motor em frases de leigo. Só as que pesaram."""
    out = []
    for c in sorted(camadas, key=lambda c: -abs(c["efeito"])):
        nome, ef, o = c["camada"], c["efeito"], c["o_que"]
        if nome == "Trânsito pessoal" and abs(ef) >= 0.03:
            out.append(("+" if ef > 0 else "-", "Planetas grandes do céu estão bem posicionados com o seu mapa para esse assunto" if ef > 0
                        else "Planetas pesados do céu estão pressionando o seu mapa nesse assunto, então pede mais cuidado"))
        elif nome == "Lua do momento":
            if "fora de curso" in o:
                out.append(("-", "A Lua está “fora de curso”: o que se começa nessa hora costuma não render, melhor esperar"))
            elif ef >= 0.03:
                out.append(("+", "A Lua forma bons ângulos com os planetas: o clima emocional ajuda"))
            elif ef <= -0.03:
                out.append(("-", "A Lua forma ângulos tensos: o clima fica mais pesado e irritável"))
        elif nome == "Hora planetária" and abs(ef) >= 0.03:
            pl = o.split(" ")[0]
            dica = (HORA_DICA.get(obj) or {}).get(pl) or GEN_DICA.get(pl, "")
            out.append(("+" if ef > 0 else "-", f"É a hora de {pl}: " + (f"favorece {dica}" if ef > 0 else f"não ajuda esse assunto ({dica})")))
        elif nome == "Mercúrio pós-retrógrado" and ef < 0:
            out.append(("-", "Mercúrio está retrógrado: confirme tudo por escrito e releia antes de assinar ou enviar"))
        elif nome == "Fase da Lua" and abs(ef) >= 0.02:
            out.append(("+" if ef > 0 else "-", "Lua crescente: boa fase para começar coisas" if ef > 0 else "Lua minguante: melhor para fechar ciclos e revisar do que para começar"))
    return out[:ate]


# conselho por faixa de horário: objetivo -> (subtema) -> nível -> frase direta
CONSELHO = {
    ("Dinheiro", "geral"): {"bom": "Pode investir, negociar, pedir desconto ou fechar compra. Dá para arriscar um pouco mais, com a cabeça no lugar.",
                            "medio": "Hora de rotina: pague contas, organize planilhas e pesquise. Sem decisões grandes de dinheiro.",
                            "delicado": "Segure o dinheiro: evite investir, emprestar, parcelar ou fazer compra grande. Cuidado com gasto por impulso."},
    ("Amor", "novo"): {"bom": "Ótima janela para conhecer gente: saia, aceite convite, puxe conversa ou marque aquele encontro.",
                       "medio": "Dá para conversar e se divertir, mas sem esperar muito. Bom para se arrumar, postar, marcar para depois.",
                       "delicado": "Evite primeiro encontro e decisões do coração agora. Mais risco de mal-entendido ou de se iludir. Deixe para outra faixa."},
    ("Amor", "relacao"): {"bom": "Hora boa para conversa sincera, resolver pendência, fazer um programa a dois ou fazer um pedido importante.",
                          "medio": "Convivência tranquila. Bom para ficar junto sem pressão; deixe os assuntos delicados para outra faixa.",
                          "delicado": "Evite cobrar resposta, discutir a relação ou tomar decisão sobre ela. O clima tende a esquentar à toa."},
    ("Profissão", "geral"): {"bom": "Apresente ideias, peça o que você quer, faça a reunião ou a entrevista importante. Quem decide está mais receptivo.",
                             "medio": "Tarefas de rotina e organização rendem. Deixe as grandes decisões para a faixa verde.",
                             "delicado": "Evite decidir, assinar ou confrontar o chefe. Use para tarefas simples e para revisar o que já fez."},
    ("Viagem", "geral"): {"bom": "Bom para sair, embarcar ou comprar passagem. O caminho tende a ser tranquilo.",
                          "medio": "Dá para ir, mas confira horários e documentos duas vezes.",
                          "delicado": "Se puder, evite sair ou fechar a viagem agora. Mais chance de atraso, pressa ou imprevisto. Confira tudo em dobro."},
    ("Assinar contrato", "geral"): {"bom": "Bom momento para assinar e fechar. Ainda assim, leia tudo.",
                                    "medio": "Pode assinar se o contrato já foi bem lido; evite mudar cláusulas na hora.",
                                    "delicado": "Evite assinar agora. Releia, confirme por escrito e deixe para outra faixa."},
    ("Mudança de casa", "geral"): {"bom": "Bom para mudar, entregar as chaves ou fechar o imóvel. Tende a fluir.",
                                   "medio": "Dá para organizar caixas e resolver detalhes, sem decidir o grande passo.",
                                   "delicado": "Evite o grande passo agora (entrega, fechamento, caminhão). Use para empacotar e conferir."},
    ("Saúde", "geral"): {"bom": "Boa hora para consulta, exame, começar tratamento ou treino. Seu corpo coopera mais.",
                         "medio": "Cuide da rotina: água, sono, caminhada leve. Sem mudanças bruscas.",
                         "delicado": "Evite esforço grande ou procedimento que dê para adiar. Descanse e preste atenção ao corpo."},
}
VEREDITO = {"bom": "é um BOM momento", "medio": "é um momento NEUTRO: dá para fazer, sem esperar muito", "delicado": "pede CUIDADO: se puder, escolha outra data"}


def conselho(obj, sub, nivel):
    return (CONSELHO.get((obj, sub)) or CONSELHO.get((obj, "geral")) or CONSELHO[("Profissão", "geral")])[nivel]


# ------------------------------------------------------------------ o dia, hora a hora
def faixas_do_dia(serie, vazias=None, min_ini=6 * 60, min_fim=23 * 60 + 50, minimo=60):
    """serie = [(minuto, nota)] de 10 em 10 min. Devolve faixas [{ini, fim, nivel}] relativas ao próprio dia."""
    pts = [(m, n) for m, n in serie if min_ini <= m <= min_fim]
    if not pts:
        return []
    ns = [n for _, n in pts]
    # suaviza (média móvel de 3 passos) para não picotar o dia
    suave = [sum(ns[max(0, i - 2):i + 3]) / len(ns[max(0, i - 2):i + 3]) for i in range(len(ns))]
    media = sum(suave) / len(suave)
    ss = sorted(suave)
    q25, q65 = ss[int(0.25 * (len(ss) - 1))], ss[int(0.65 * (len(ss) - 1))]
    plano = (q65 - q25) < 0.03                    # dia sem variação: tudo neutro (não invento faixa)

    def nivel(n):
        if plano:
            return "medio"
        lv = "bom" if n >= q65 else ("delicado" if n <= q25 else "medio")
        if lv == "delicado" and media >= 0.62:        # dia forte no geral: a hora mais fraca ainda não é "ruim"
            return "medio"
        if lv == "bom" and media <= 0.48:             # dia fraco no geral: a hora mais forte só "dá para fazer"
            return "medio"
        return lv
    cur = []
    for (m, _), n in zip(pts, suave):
        lv = nivel(n)
        if cur and cur[-1]["nivel"] == lv:
            cur[-1]["fim"] = m + 10
        else:
            cur.append({"ini": m, "fim": m + 10, "nivel": lv})
    # absorve faixas curtas
    mudou = True
    while mudou and len(cur) > 1:
        mudou = False
        for i, f in enumerate(cur):
            if f["fim"] - f["ini"] < minimo:
                viz = i - 1 if i > 0 else i + 1
                cur[viz]["ini"] = min(cur[viz]["ini"], f["ini"])
                cur[viz]["fim"] = max(cur[viz]["fim"], f["fim"])
                del cur[i]
                mudou = True
                break
        j = 0
        while j < len(cur) - 1:
            if cur[j]["nivel"] == cur[j + 1]["nivel"]:
                cur[j]["fim"] = cur[j + 1]["fim"]
                del cur[j + 1]
            else:
                j += 1
    return cur


def _hhmm(m):
    m = min(m, 24 * 60)
    return f"{m // 60:02d}:{m % 60:02d}"


# ------------------------------------------------------------------ gráfico do dia (com legenda e eixo em palavras)
def grafico_dia(serie, faixas, marcada=None, controle=None, melhor=None, pior=None):
    L, A, ml, mt, mb = 940, 340, 78, 66, 40
    ns = [n for _, n in serie]
    lo, hi = min(ns + [0.42]) - 0.015, max(ns + [0.58]) + 0.015
    X = lambda m: ml + (L - ml - 14) * m / 1440.0
    Y = lambda n: mt + (A - mt - mb) * (1 - (n - lo) / (hi - lo))
    o = [f'<svg viewBox="0 0 {L} {A}" width="100%" role="img" aria-label="como o dia se comporta, de 10 em 10 minutos" font-family="Segoe UI, Arial">']
    for f in faixas:
        o.append(f'<rect x="{X(f["ini"]):.1f}" y="{mt}" width="{max(2, X(f["fim"]) - X(f["ini"])):.1f}" height="{A - mt - mb}" fill="{COR[f["nivel"]]}" fill-opacity=".18"/>'
                 f'<text x="{(X(f["ini"]) + X(f["fim"])) / 2:.1f}" y="{mt - 30}" font-size="20" text-anchor="middle">{ICONE[f["nivel"]]}</text>')
    for h in range(0, 25, 2):
        o.append(f'<line x1="{X(h * 60):.1f}" y1="{mt}" x2="{X(h * 60):.1f}" y2="{A - mb}" stroke="#ffffff18"/>'
                 f'<text x="{X(h * 60):.1f}" y="{A - 16}" fill="#cfc8ef" font-size="15" text-anchor="middle">{h:02d}h</text>')
    for v, nome in ((0.55, "bom"), (0.5, "neutro"), (0.45, "delicado")):
        if lo < v < hi:
            o.append(f'<line x1="{ml}" y1="{Y(v):.1f}" x2="{L - 14}" y2="{Y(v):.1f}" stroke="#ffffff30" stroke-dasharray="3 5"/>'
                     f'<text x="{ml - 8}" y="{Y(v) + 5:.1f}" fill="#cfc8ef" font-size="15" text-anchor="end">{nome}</text>')
    pts = " ".join(f"{X(m):.1f},{Y(n):.1f}" for m, n in serie)
    o.append(f'<polyline points="{pts}" fill="none" stroke="#f1dd9b" stroke-width="3.2" stroke-linejoin="round"/>')
    if controle:
        o.append(f'<line x1="{X(controle):.1f}" y1="{mt}" x2="{X(controle):.1f}" y2="{A - mb}" stroke="#c9b8f2" stroke-width="2" stroke-dasharray="6 5"/>')
    if marcada is not None:
        o.append(f'<line x1="{X(marcada):.1f}" y1="{mt}" x2="{X(marcada):.1f}" y2="{A - mb}" stroke="#ffffff" stroke-width="2.5"/>'
                 f'<text x="{min(X(marcada) + 6, L - 140):.1f}" y="{A - mb - 8}" fill="#ffffff" font-size="15" font-weight="600">sua hora {_hhmm(marcada)}</text>')
    if melhor is not None:
        yy = Y(dict(serie)[melhor])
        o.append(f'<circle cx="{X(melhor):.1f}" cy="{yy:.1f}" r="9" fill="#79c28f" stroke="#1b1830" stroke-width="3"/>'
                 f'<text x="{X(melhor):.1f}" y="{yy - 15:.1f}" fill="#79c28f" font-size="16" font-weight="700" text-anchor="middle">melhor {_hhmm(melhor)}</text>')
    if pior is not None:
        yy = Y(dict(serie)[pior])
        o.append(f'<circle cx="{X(pior):.1f}" cy="{yy:.1f}" r="9" fill="#e59aa8" stroke="#1b1830" stroke-width="3"/>'
                 f'<text x="{X(pior):.1f}" y="{(yy - 15) if yy > A - mb - 34 else (yy + 28):.1f}" fill="#e59aa8" font-size="16" font-weight="700" text-anchor="middle">pior {_hhmm(pior)}</text>')
    o.append("</svg>")
    leg = ('<div class="dh-leg"><span><i style="background:#f1dd9b"></i>Linha dourada: como o dia se comporta, de 10 em 10 minutos (quanto mais alta, melhor)</span>'
           '<span><i style="background:#79c28f"></i>🟢 faixa verde: horário favorável</span><span><i style="background:#e0c576"></i>🟡 faixa amarela: neutro</span>'
           '<span><i style="background:#e59aa8"></i>🔴 faixa rosa: pede cuidado</span>'
           + ('<span><i style="background:#fff"></i>Traço branco: a hora que você marcou</span>' if marcada is not None else "")
           + ('<span><i style="background:#c9b8f2"></i>Traço tracejado: horário sorteado para comparar depois com o sugerido</span>' if controle else "") + "</div>")
    return "".join(o) + leg


CSS = """
<style>
.dh-leg{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:6px 16px;margin:8px 0 2px;font-size:15px;color:#d9d3f0}
.dh-leg i{display:inline-block;width:26px;height:10px;border-radius:5px;margin-right:8px;vertical-align:middle}
.dh-faixa{display:grid;grid-template-columns:150px 1fr;gap:6px 16px;border-left:7px solid var(--c);background:#221d44;border-radius:12px;padding:11px 14px;margin:9px 0}
.dh-faixa .h{font-size:22px;color:#f3eefc;font-family:Georgia,serif}.dh-faixa .h small{display:block;font-size:13px;letter-spacing:1.5px;text-transform:uppercase;color:var(--c);font-family:'Segoe UI',Arial}
.dh-faixa .c{font-size:18px;color:#f3eefc;line-height:1.45}.dh-faixa .m{font-size:14.5px;color:#bdb4de;margin-top:4px}
.dh-resp{display:flex;gap:16px;align-items:center;flex-wrap:wrap}
.dh-sel{font-size:54px;line-height:1}
.dh-resp .t{font-size:23px;line-height:1.35;flex:1;min-width:240px;color:#f3eefc}
.dh-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:12px;margin:8px 0}
.dh-card{background:linear-gradient(170deg,#272150,#1c1838);border:1px solid #5d5090;border-top:5px solid var(--c);border-radius:14px;padding:12px 15px}
.dh-card .d{font-size:21px;color:#f3eefc;font-family:Georgia,serif}.dh-card .k{font-size:13px;letter-spacing:1.5px;text-transform:uppercase;color:var(--c)}
.dh-card .j{font-size:16px;color:#e8d28a;margin:4px 0}.dh-card ul{margin:6px 0 0;padding-left:18px;font-size:15px;color:#cfc8ef}
.dh-cal{display:grid;grid-template-columns:repeat(7,1fr);gap:5px;max-width:560px}
.dh-cal b{font-size:12px;text-align:center;color:#bdb4de;letter-spacing:1px}
.dh-cal div.dia{aspect-ratio:1.15/1;border-radius:9px;display:flex;flex-direction:column;align-items:center;justify-content:center;background:var(--c);color:#1b1830;font-size:15px;font-weight:600;position:relative}
.dh-cal div.v{background:transparent}
.dh-cal div.dia small{font-size:11px;font-weight:400}
.dh-cal div.dia.top{outline:3px solid #fff}
.dh-mes{font-size:15px;color:#e8d28a;letter-spacing:3px;text-transform:uppercase;margin:14px 0 6px}
.dh-ex{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0}.dh-ex button{background:#2b2558;border:1px solid #5d5090;color:#ece8f6;border-radius:18px;padding:7px 14px;font-size:15px;cursor:pointer}
.dh-entendi{font-size:15px;color:#bdb4de;background:#1c1838;border:1px dashed #4a4079;border-radius:10px;padding:8px 12px;margin:8px 0}
@media(max-width:640px){.dh-faixa{grid-template-columns:1fr}}
</style>
"""


def html_faixas(faixas, serie_dict, obj, sub, lua_vazia=None, camadas_em=None):
    """Lista de faixas com o conselho direto. camadas_em(minuto) -> camadas (para dar o motivo)."""
    h = ""
    for f in faixas:
        meio = (f["ini"] + f["fim"]) // 2
        mot = motivos(camadas_em(meio), obj, 5) if camadas_em else []
        pref = "-" if f["nivel"] == "delicado" else "+"
        mot = ([x for x in mot if x[0] == pref][:2] + [x for x in mot if x[0] != pref][:1]) if f["nivel"] != "medio" else mot[:2]
        pontos = "".join(f'<li>{"✅" if sn == "+" else "⚠️"} {ESC(t)}</li>' for sn, t in mot)
        h += (f'<div class="dh-faixa" style="--c:{COR[f["nivel"]]}"><div class="h"><small>{ICONE[f["nivel"]]} {TXT_NIVEL[f["nivel"]]}</small>{_hhmm(f["ini"])} – {_hhmm(f["fim"])}</div>'
              f'<div><div class="c">{ESC(conselho(obj, sub, f["nivel"]))}</div>' + (f'<div class="m"><b>Por quê:</b><ul style="margin:3px 0 0;padding-left:0;list-style:none">{pontos}</ul></div>' if pontos else "") + "</div></div>")
    return h


def calendario_html(dias, top):
    """Calendário em quadradinhos (semana de segunda a domingo), cor = nota do dia relativa ao período."""
    por = {d["dia"]: d for d in dias}
    ini, fim = dias[0]["dia"], dias[-1]["dia"]
    out = ""
    mes = None
    d = ini - datetime.timedelta(days=ini.weekday())
    tops = {t["dia"] for t in top}
    while d <= fim:
        if d.month != mes and (d >= ini or d + datetime.timedelta(days=6) >= ini):
            ref = max(d, ini)
            if ref.month != mes:
                if mes is not None:
                    out += "</div>"
                mes = ref.month
                out += f'<div class="dh-mes">{MES_BONITO[mes - 1]} {ref.year}</div><div class="dh-cal">' + "".join(f"<b>{x}</b>" for x in ("seg", "ter", "qua", "qui", "sex", "sáb", "dom"))
        if d.month != mes and d > ini and d.day == 1:
            out += "</div>"
            mes = d.month
            out += f'<div class="dh-mes">{MES_BONITO[mes - 1]} {d.year}</div><div class="dh-cal">' + "".join(f"<b>{x}</b>" for x in ("seg", "ter", "qua", "qui", "sex", "sáb", "dom"))
            out += '<div class="v"></div>' * d.weekday()
        if ini <= d <= fim and d.month == mes:
            x = por[d]
            cl = classe(x["score"], dias)
            out += (f'<div class="dia{" top" if d in tops else ""}" style="--c:{COR[cl]}" title="{_quando(d)}: {TXT_NIVEL[cl]}">{d.day}'
                    + ("<small>★</small>" if d in tops else ("<small>⚠</small>" if cl == "delicado" else "")) + "</div>")
        else:
            out += '<div class="v"></div>'
        d += datetime.timedelta(days=1)
    out += "</div>"
    out += ('<div class="dh-leg" style="margin-top:12px"><span><i style="background:#79c28f"></i>🟢 verde: dias mais favoráveis do período</span><span><i style="background:#e0c576"></i>🟡 amarelo: neutro</span>'
            '<span><i style="background:#e59aa8"></i>🔴 rosa: pede cuidado (⚠)</span><span>★ com contorno branco: os melhores momentos</span></div>')
    return out
