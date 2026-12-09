# -*- coding: utf-8 -*-
"""ASTRAL · SISTEMA DE AULAS (pedido do doug, 22/11/2026). Claude (infraestrutura).

Ensina a fazer os cálculos PASSO A PASSO, com os números do mapa da pessoa ativa (nada de exemplo fixo): cada passo mostra a conta com os
valores reais, e a última linha compara com o que o motor do programa calculou (assim o aluno vê que a conta de mão fecha).
Cada aula tem: passos, técnicas diferentes (o que muda de um método para outro), um teste de 3 perguntas cujas respostas saem das mesmas contas,
e um botão que leva ao exercício do assunto (aba Exercícios). A aula de concentração tem 4 técnicas e um registro honesto: o aluno anota
como estava a concentração antes e depois; o programa mostra a média das mudanças, sem dizer que a técnica causou a mudança.
Tudo offline; usa as funções do próprio motor (efemerides, tradicoes, eletiva, previsao)."""
import datetime
import math
import random

from . import dados as D
from . import efemerides as E
from . import eletiva as EL
from . import previsao as PV
from . import tradicoes as TR

NOMES_SIGNO = [s[0] for s in E.SIGNOS]


def _f(x, n=4):
    return f"{x:.{n}f}".replace(".", ",")


def _opcoes(rng, correta, erradas, n=4):
    erradas = [e for e in dict.fromkeys(erradas) if e != correta]
    rng.shuffle(erradas)
    ops = [correta] + erradas[: n - 1]
    rng.shuffle(ops)
    return ops, ops.index(correta)


def _q(chave, texto, correta, erradas, explicacao):
    rng = random.Random("aula|" + chave)
    ops, i = _opcoes(rng, correta, erradas)
    return {"p": texto, "ops": ops, "c": i, "e": explicacao}


class Ctx:
    """tudo o que as aulas usam do mapa da pessoa ativa"""

    def __init__(self, mapa, hoje=None, outro=None):
        self.m = mapa
        self.outro_exemplo = outro is None
        self.outro = outro if outro is not None else D.calcular_mapa(dict(DEMO_B))
        self.pes = mapa["pessoa"]
        a, mm, d = [int(x) for x in self.pes["data"].split("-")]
        self.ano, self.mes, self.dia = a, mm, d
        self.hora_ok = bool(self.pes.get("hora"))
        hh, mi = ([int(x) for x in self.pes["hora"].split(":")] if self.hora_ok else [12, 0])
        self.h = hh + mi / 60.0
        self.fuso = float(mapa["fuso_usado"])
        self.ut = self.h - self.fuso
        self.jd = float(mapa["jd_ut"])
        self.lat, self.lon = float(self.pes["lat"]), float(self.pes["lon"])
        self.hoje = hoje or datetime.date.today()
        self.P = {p["id"]: p for p in mapa["pontos"]}


def _passo(t, txt, conta=None):
    return {"t": t, "txt": txt, "conta": conta or []}


# ---------------------------------------------------------------------------------------------- L1 relógio → céu
def L1(c):
    ut_dia = c.dia + (1 if c.ut >= 24 else -1 if c.ut < 0 else 0)
    ut = c.ut % 24
    y, mo = (c.ano - 1, c.mes + 12) if c.mes <= 2 else (c.ano, c.mes)
    A = y // 100
    B = 0 if (c.ano, c.mes, c.dia) < (1582, 10, 15) else 2 - A + A // 4
    p1, p2 = math.floor(365.25 * (y + 4716)), int(30.6001 * (mo + 1))
    jd = p1 + p2 + c.dia + B - 1524.5 + c.jd - c.jd + (E.jd_de(c.ano, c.mes, ut_dia, ut) - math.floor(E.jd_de(c.ano, c.mes, ut_dia, 0.0) + 0.5) + 0.5) * 0 + ut / 24.0
    jd = p1 + p2 + ut_dia + B - 1524.5 + ut / 24.0
    T = (jd - 2451545.0) / 36525.0
    passos = [
        _passo("1. Da hora do relógio para o Tempo Universal (UT)",
               "O céu é calculado em UT, a hora de Greenwich. Subtraia o fuso (já com o horário de verão da época) da hora local." + ("" if c.hora_ok else " Esta pessoa não tem hora: usei 12:00 só para a aula."),
               [f"hora local = {c.h:.4f} h ({int(c.h)}:{int(round((c.h % 1) * 60)):02d})", f"fuso usado = {c.fuso:+.1f} h", f"UT = hora local − fuso = {c.h:.4f} − ({c.fuso:+.1f}) = {c.ut:.4f} h"
                + (f" → passa de meia-noite: UT = {ut:.4f} h do dia {ut_dia:02d}" if ut_dia != c.dia else "")]),
        _passo("2. O dia juliano (JD): um número só para a data e a hora",
               "O dia juliano conta os dias corridos desde 1º/jan/4713 a.C. ao meio-dia. Fórmula de Meeus: janeiro e fevereiro contam como meses 13 e 14 do ano anterior.",
               [f"Y = {y}, M = {mo}, D = {ut_dia}", f"A = trunc(Y/100) = {A};  B = 2 − A + trunc(A/4) = {B}  (gregoriano)",
                f"trunc(365,25·(Y+4716)) = {p1};  trunc(30,6001·(M+1)) = {p2}",
                f"JD = {p1} + {p2} + {ut_dia} + {B} − 1524,5 + UT/24 = {_f(jd, 5)}", f"o motor do programa calculou: {_f(c.jd, 5)}  → diferença {abs(jd - c.jd):.5f} dia"]),
        _passo("3. Séculos julianos desde o ano 2000 (T)",
               "Quase toda fórmula de astronomia usa T, o tempo em séculos de 36.525 dias contados a partir de 1º/jan/2000 às 12:00 (JD 2451545).",
               [f"T = (JD − 2451545) / 36525 = ({_f(jd, 5)} − 2451545) / 36525 = {T:.8f}", f"isso é {T * 100:.2f} anos depois de 2000"]),
    ]
    quiz = [_q("L1a|%s" % c.pes["data"], "Qual é o UT desta hora de nascimento (hora local menos o fuso)?", f"{ut:.2f} h", [f"{(c.h + c.fuso) % 24:.2f} h", f"{c.h:.2f} h", f"{(ut + 1) % 24:.2f} h"],
              f"UT = {c.h:.2f} − ({c.fuso:+.1f}) = {c.ut:.2f}."),
            _q("L1b|%s" % c.pes["data"], "O dia juliano conta…", "os dias corridos desde 4713 a.C., ao meio-dia", ["os dias do ano de 1 a 365", "os dias desde o nascimento da pessoa", "as horas desde 1º/jan/2000"],
               "É um contador de dias contínuo: serve para subtrair datas sem se preocupar com meses e anos bissextos."),
            _q("L1c|%s" % c.pes["data"], f"Se o JD é {_f(jd, 1)}, quanto vale T (em séculos desde 2000)?", _f(T, 4), [_f(-T, 4), _f(T * 100, 4), _f(T * 10, 4)],
               "T = (JD − 2451545)/36525.")]
    tecnicas = ["Hora solar verdadeira (aparente): a hora do relógio corrigida pela longitude e pela equação do tempo (±16 min). O BaZi usa essa; o mapa ocidental usa a hora civil.",
                "Horário de verão histórico: o fuso muda de ano para ano. O programa lê a tabela tzdata local (1931–2019) e avisa antes de 1985.",
                "Calendário: antes de 15/10/1582 o dia juliano usa o calendário juliano (B = 0), como a Swiss Ephemeris."]
    return {"passos": passos, "quiz": quiz, "tecnicas": tecnicas}


# ---------------------------------------------------------------------------------------------- L2 Sol
def L2(c):
    T = (c.jd - 2451545.0) / 36525.0
    L0 = (280.46646 + 36000.76983 * T + 0.0003032 * T * T) % 360
    M = (357.52911 + 35999.05029 * T - 0.0001537 * T * T) % 360
    Mr = math.radians(M)
    C = (1.914602 - 0.004817 * T - 0.000014 * T * T) * math.sin(Mr) + (0.019993 - 0.000101 * T) * math.sin(2 * Mr) + 0.000289 * math.sin(3 * Mr)
    verd = (L0 + C) % 360
    om = math.radians(125.04 - 1934.136 * T)
    ap = (verd - 0.00569 - 0.00478 * math.sin(om)) % 360
    motor = c.P["sol"]["lon"]
    dif = (((ap - motor + 180) % 360) - 180) * 3600
    passos = [
        _passo("1. Longitude média do Sol (L0)",
               "O Sol parece andar cerca de 0,9856° por dia. A longitude média é onde ele estaria se andasse sempre na mesma velocidade.",
               [f"T = {T:.8f}", f"L0 = 280,46646 + 36000,76983·T + 0,0003032·T² = {_f(L0, 5)}°"]),
        _passo("2. Anomalia média (M)", "A órbita da Terra é uma elipse: o Sol parece correr mais no inverno do hemisfério norte e menos no verão. M diz em que ponto da elipse a Terra está.",
               [f"M = 357,52911 + 35999,05029·T − 0,0001537·T² = {_f(M, 5)}°"]),
        _passo("3. Equação do centro (C): a correção da elipse",
               "C é a diferença entre a posição real e a média; chega a ±1,9°.",
               [f"C = (1,914602 − 0,004817·T)·sen M + 0,019993·sen 2M + 0,000289·sen 3M", f"C = {_f(C, 5)}°"]),
        _passo("4. Longitude verdadeira e aparente",
               "Soma-se C a L0. Depois tira-se uma correção pequena (aberração e nutação) para a posição APARENTE, a que vemos e que o mapa usa.",
               [f"longitude verdadeira = L0 + C = {_f(verd, 5)}°", f"correção = −0,00569 − 0,00478·sen(125,04 − 1934,136·T) = {_f(-0.00569 - 0.00478 * math.sin(om), 5)}°", f"longitude aparente = {_f(ap, 5)}°"]),
        _passo("5. Do número ao signo",
               "Divida por 30: o quociente é o signo (0 = Áries) e o resto, os graus dentro do signo.",
               [f"{_f(ap, 4)} ÷ 30 = {int(ap // 30)} resto {_f(ap % 30, 4)}  → {NOMES_SIGNO[int(ap // 30)]} {E.fmt_grau(ap)}", f"o motor (VSOP87D) calculou {_f(motor, 4)}° → diferença de {abs(dif):.1f} segundos de arco",
                "A conta de mão fecha com a do programa dentro de alguns segundos de arco (em outras datas, até uns 15\"): o programa usa uma teoria bem mais longa só para ganhar essa precisão."]),
    ]
    quiz = [_q("L2a|%s" % c.pes["data"], f"A longitude aparente do Sol é {_f(ap, 2)}°. Em que signo ele está?", NOMES_SIGNO[int(ap // 30)], [NOMES_SIGNO[(int(ap // 30) + k) % 12] for k in (1, 11, 6)],
               f"{_f(ap, 2)} ÷ 30 = {int(ap // 30)} resto {_f(ap % 30, 2)}: signo de índice {int(ap // 30)} (0 = Áries)."),
            _q("L2b|%s" % c.pes["data"], "A equação do centro (C) serve para…", "corrigir a posição média pela órbita elíptica da Terra", ["converter graus em signos", "descontar o fuso horário", "achar o ascendente"],
               "C vale até ±1,9° e é o que faz o Sol parecer mais rápido ou mais lento ao longo do ano."),
            _q("L2c|%s" % c.pes["data"], "Quantos graus dentro do signo o Sol está (parte inteira)?", f"{int(ap % 30)}°", [f"{(int(ap % 30) + 7) % 30}°", f"{(int(ap % 30) + 12) % 30}°", f"{(int(ap % 30) + 20) % 30}°"],
               f"O resto da divisão por 30 é {_f(ap % 30, 2)}.")]
    tecnicas = ["Método simples (esta aula): 5 termos, erro de segundos de arco para o Sol. Serve para entender e para conferir de cabeça.",
                "VSOP87D (o do programa): centenas de termos por planeta, erro menor que 6 segundos de arco para 1900–2050 (conferido com a Swiss Ephemeris).",
                "Tabelas astronômicas (efemérides prontas): o astrólogo de papel lia a posição do dia em uma tabela e interpolava para a hora. O resultado é o mesmo; o trabalho é diferente."]
    return {"passos": passos, "quiz": quiz, "tecnicas": tecnicas}


# ---------------------------------------------------------------------------------------------- L3 signo, grau, elemento
def L3(c):
    casos = [(k, c.P[k]) for k in ("lua", "mer", "ven", "mar") if k in c.P]
    passos = [_passo("1. O zodíaco é um círculo de 360°, cortado em 12 signos de 30°",
                     "Áries começa em 0°, Touro em 30°, Gêmeos em 60° e assim por diante. Para achar o signo, divida a longitude por 30.",
                     [f"índice do signo = trunc(longitude ÷ 30);  grau no signo = resto"] + [f"{D.NOMES[k]}: {_f(p['lon'], 4)}° ÷ 30 = {int(p['lon'] // 30)} resto {_f(p['lon'] % 30, 4)}  → {p['signo_nome']}" for k, p in casos])]
    k, p = casos[0]
    g = p["lon"] % 30
    gi = int(g)
    mi = int((g - gi) * 60)
    se = round(((g - gi) * 60 - mi) * 60)
    passos += [
        _passo("2. Graus, minutos e segundos", "A parte decimal vira minutos (×60) e segundos (×60 de novo).",
               [f"{D.NOMES[k]}: {_f(g, 4)}° → {gi}° e 0,{str(round(g - gi, 4))[2:]}·60 = {_f((g - gi) * 60, 3)}' → {mi}' e {_f(((g - gi) * 60 - mi) * 60, 1)}\"", f"resultado: {gi}°{mi:02d}'{se:02d}\" de {p['signo_nome']}  (o programa mostra {p['grau']})"]),
        _passo("3. Elemento e modo de cada signo", "Os 12 signos se repetem em ciclos: quatro elementos (fogo, terra, ar, água) e três modos (cardinal, fixo, mutável).",
               ["elemento = índice mod 4: 0 fogo · 1 terra · 2 ar · 3 água", "modo = índice mod 3: 0 cardinal · 1 fixo · 2 mutável"] + [f"{p2['signo_nome']}: índice {p2['signo']} → {E.SIGNOS[p2['signo']][2]} e {E.SIGNOS[p2['signo']][3]}" for _, p2 in casos[:3]]),
    ]
    i = p["signo"]
    quiz = [_q("L3a|%s" % c.pes["data"], f"{D.NOMES[k]} está em {_f(p['lon'], 2)}°. Que signo é?", p["signo_nome"], [NOMES_SIGNO[(i + 1) % 12], NOMES_SIGNO[(i + 11) % 12], NOMES_SIGNO[(i + 6) % 12]], f"{_f(p['lon'], 2)} ÷ 30 = {i} resto {_f(g, 2)}."),
            _q("L3b|%s" % c.pes["data"], f"O signo de índice {i} ({p['signo_nome']}) é de que elemento?", E.SIGNOS[i][2], [e for e in ("fogo", "terra", "ar", "água") if e != E.SIGNOS[i][2]], f"índice {i} mod 4 = {i % 4}."),
            _q("L3c|%s" % c.pes["data"], f"O signo de índice {i} é de que modo?", E.SIGNOS[i][3], [m for m in ("cardinal", "fixo", "mutável") if m != E.SIGNOS[i][3]] + ["móvel"], f"índice {i} mod 3 = {i % 3}.")]
    tecnicas = ["Zodíaco tropical (o do programa e da astrologia ocidental): Áries começa no equinócio de março.",
                "Zodíaco sideral (védico): as constelações fixas; veja a aula sobre tropical × sideral.",
                "Signos como casas inteiras (Signo Inteiro): cada signo vira uma casa; é o sistema de casas mais antigo."]
    return {"passos": passos, "quiz": quiz, "tecnicas": tecnicas}


# ---------------------------------------------------------------------------------------------- L4 ascendente, MC e casas
def L4(c):
    if not c.hora_ok:
        return {"passos": [_passo("Sem hora de nascimento não há ascendente nem casas", "O ascendente muda de signo a cada ~2 horas. Sem a hora, a conta não existe: cadastre a hora (ou use a sensibilidade de ±15 min) para fazer esta aula com o seu mapa.", [])],
                "quiz": [], "tecnicas": ["O mapa sem hora usa só planetas e aspectos (sem casas), como o programa faz."]}
    T = (c.jd - 2451545.0) / 36525.0
    gmst = (280.46061837 + 360.98564736629 * (c.jd - 2451545.0)) % 360
    lst = (gmst + c.lon) % 360
    eps = 23.4392911 - 0.0130042 * T
    r = math.radians
    mc = math.degrees(math.atan2(math.sin(r(lst)), math.cos(r(lst)) * math.cos(r(eps)))) % 360
    if abs(((mc - lst + 180) % 360) - 180) > 90:
        mc = (mc + 180) % 360
    asc = math.degrees(math.atan2(math.cos(r(lst)), -(math.sin(r(lst)) * math.cos(r(eps)) + math.tan(r(c.lat)) * math.sin(r(eps))))) % 360
    if (asc - mc) % 360 > 180:
        asc = (asc + 180) % 360
    am, mm = c.P["asc"]["lon"], c.P["mc"]["lon"]
    passos = [
        _passo("1. Tempo sideral de Greenwich (GMST)", "É o 'relógio das estrelas': o ângulo que o ponto de 0° de Áries fez desde o meridiano de Greenwich. Gira 360,9856° por dia.",
               [f"GMST = 280,46061837 + 360,98564736629·(JD − 2451545) = {_f(gmst, 4)}°"]),
        _passo("2. Tempo sideral local (LST = RAMC)", "Some a longitude do lugar (leste positivo). Esse ângulo, medido no equador, é a ascensão reta do Meio do Céu.",
               [f"longitude = {_f(c.lon, 4)}° (leste positivo)", f"RAMC = GMST + longitude = {_f(lst, 4)}°"]),
        _passo("3. Obliquidade da eclíptica (ε)", "O eixo da Terra é inclinado; a inclinação muda devagar com o tempo.", [f"ε = 23,4392911 − 0,0130042·T = {_f(eps, 5)}°"]),
        _passo("4. Meio do Céu (MC)", "Onde a eclíptica cruza o meridiano do lugar, acima do horizonte.",
               [f"MC = atan2( sen RAMC , cos RAMC · cos ε ) = {_f(mc, 3)}° → {NOMES_SIGNO[int(mc // 30)]} {E.fmt_grau(mc)}", f"o motor calculou {_f(mm, 3)}° (diferença {abs(((mc - mm + 180) % 360) - 180) * 3600:.0f}\" por causa da nutação)"]),
        _passo("5. Ascendente (AC)", "Onde a eclíptica cruza o horizonte leste. Depende da latitude (φ) do lugar.",
               [f"latitude φ = {_f(c.lat, 4)}°", f"AC = atan2( cos RAMC , −( sen RAMC · cos ε + tan φ · sen ε ) ) = {_f(asc, 3)}° → {NOMES_SIGNO[int(asc // 30)]} {E.fmt_grau(asc)}",
                f"o motor calculou {_f(am, 3)}° (diferença {abs(((asc - am + 180) % 360) - 180) * 3600:.0f}\")"]),
    ]
    # técnicas: três sistemas de casas para a mesma pessoa
    tec = []
    cus = {}
    for sis in ("placidus", "igual", "signo"):
        h = E.casas(c.jd, c.lat, c.lon, sis)
        cus[sis] = h["cuspides"]
        tec.append(f"{sis.capitalize()}: casa 2 começa em {NOMES_SIGNO[int(h['cuspides'][1] // 30)]} {E.fmt_grau(h['cuspides'][1])}; casa 10 em {NOMES_SIGNO[int(h['cuspides'][9] // 30)]} {E.fmt_grau(h['cuspides'][9])}; o Sol cai na casa {E.casa_de(c.P['sol']['lon'], h['cuspides'])}.")
    tec += ["Placidus divide o tempo que cada ponto leva para subir (semi-arcos): é o mais usado e o padrão do programa; falha em latitudes acima de 66° (o programa troca por Igual e avisa).",
            "Igual: 12 casas de 30° a partir do ascendente. Signo Inteiro: o signo do ascendente é a casa 1 inteira. Koch, Regiomontanus e Campanus existem, mas o programa não os calcula."]
    s_sol = E.casa_de(c.P["sol"]["lon"], cus["placidus"])
    quiz = [_q("L4a|%s" % c.pes["data"], "Para achar o ascendente, além da hora e da data, que dado do LUGAR é indispensável?", "a latitude", ["só a longitude", "a altitude", "o fuso horário apenas"],
               "O ascendente depende da latitude (φ) na fórmula; a longitude entra no tempo sideral local."),
            _q("L4b|%s" % c.pes["data"], f"O MC calculado de mão deu {_f(mc, 1)}°. Em que signo está?", NOMES_SIGNO[int(mc // 30)], [NOMES_SIGNO[(int(mc // 30) + k) % 12] for k in (1, 6, 11)], f"{_f(mc, 1)} ÷ 30 = {int(mc // 30)}."),
            _q("L4c|%s" % c.pes["data"], "Em que casa (Placidus) o Sol deste mapa está?", f"casa {s_sol}", [f"casa {((s_sol + k - 1) % 12) + 1}" for k in (1, 5, 7)], f"O Sol está em {_f(c.P['sol']['lon'], 2)}° e a casa {s_sol} vai de {_f(cus['placidus'][s_sol - 1], 2)}° até a próxima cúspide.")]
    return {"passos": passos, "quiz": quiz, "tecnicas": tec}


# ---------------------------------------------------------------------------------------------- L5 aspectos
def L5(c):
    a, b = c.P["sol"], c.P["lua"]
    dist = abs(a["lon"] - b["lon"]) % 360
    dist = 360 - dist if dist > 180 else dist
    r = D._asp(a["lon"], b["lon"], 1.25)
    tabela = [f"{D.NOMES_ASP[k] if hasattr(D, 'NOMES_ASP') else D.NOME_ASP[k]}: {D.ANGULOS[k]}° ± {D.ORBES[k]}°" for k in D.ANGULOS]
    passos = [_passo("1. A distância entre dois pontos", "Subtraia as longitudes e fique com o arco menor (no máximo 180°).",
                     [f"Sol = {_f(a['lon'], 3)}°;  Lua = {_f(b['lon'], 3)}°", f"|Sol − Lua| = {_f(abs(a['lon'] - b['lon']), 3)}° → arco menor = {_f(dist, 3)}°"]),
              _passo("2. A tabela de aspectos e orbes", "Cada aspecto é um ângulo exato; o orbe é a folga aceita. O programa usa a tabela abaixo (e 25% a mais quando o Sol ou a Lua participam).", tabela)]
    if r:
        k, o, lim = r
        passos.append(_passo("3. Qual aspecto e qual a força", "Procure o ângulo da tabela mais perto da distância. Se o desvio (orbe) couber na folga, há aspecto. A força é 1 menos o desvio dividido pela folga.",
                             [f"mais perto: {D.NOME_ASP[k]} ({D.ANGULOS[k]}°)", f"orbe = |{_f(dist, 3)} − {D.ANGULOS[k]}| = {_f(o, 3)}°;  folga = {_f(lim, 2)}°", f"força = 1 − {_f(o, 3)}/{_f(lim, 2)} = {_f(1 - o / lim, 2)}"]))
        resp, expl = D.NOME_ASP[k], f"a distância {_f(dist, 1)}° está a {_f(o, 1)}° de {D.ANGULOS[k]}°"
    else:
        passos.append(_passo("3. Sem aspecto", "Nenhum ângulo da tabela fica perto o bastante: Sol e Lua não fazem aspecto neste mapa.", [f"distância {_f(dist, 3)}° fora de todos os orbes"]))
        resp, expl = "nenhum aspecto", f"a distância {_f(dist, 1)}° não cabe em nenhum orbe"
    quiz = [_q("L5a|%s" % c.pes["data"], f"Sol e Lua estão a {_f(dist, 1)}° de distância. Que aspecto fazem?", resp, [x for x in ["Conjunção", "Oposição", "Quadratura", "Trígono", "Sextil", "nenhum aspecto"] if x != resp][:5], expl + "."),
            _q("L5b|%s" % c.pes["data"], "Quanto vale a distância máxima entre dois pontos do círculo?", "180°", ["360°", "90°", "120°"], "Pelo arco menor, nunca passa de 180° (a oposição)."),
            _q("L5c|%s" % c.pes["data"], "O que acontece com a força do aspecto quando o orbe diminui?", "aumenta (aspecto mais exato)", ["diminui", "não muda", "vira oposição"], "força = 1 − orbe/folga: orbe zero = força 1.")]
    tecnicas = ["Orbes largos × estreitos: tradições diferentes usam de 3° a 10° para a conjunção. O programa permite um multiplicador (Config.).",
                "Aspectos por signo (signos inteiros): dois pontos em signos em trígono 'aspectam' mesmo com 8° de diferença; é o método helenístico.",
                "Aplicativo × separativo: quem está se aproximando do ângulo exato pesa mais que quem já passou (o programa mostra a Lua fora de curso por isso)."]
    return {"passos": passos, "quiz": quiz, "tecnicas": tecnicas}


# ---------------------------------------------------------------------------------------------- L6 trânsitos e progressões
def L6(c):
    pr = PV.progressoes(c.m, c.hoje)
    n = c.P["sol"]
    sol_prog = next(p for p in pr["progredidos"] if p["id"] == "sol")
    nasc = datetime.date(c.ano, c.mes, c.dia)
    data_prog = nasc + datetime.timedelta(days=round(pr["idade"]))
    pos_hoje = E.posicoes(E.jd_de(c.hoje.year, c.hoje.month, c.hoje.day, 12.0 - c.fuso))
    sat = pos_hoje["sat"][0]
    d_sat = abs(((sat - n["lon"] + 180) % 360) - 180)
    passos = [
        _passo("1. Trânsito = o céu de agora contra o mapa de nascimento", "Calcule onde os planetas estão no dia que interessa e compare com as posições natais, com a mesma conta de aspectos.",
               [f"dia: {c.hoje:%d/%m/%Y}, 12:00 local", f"Saturno hoje = {_f(sat, 3)}° ({NOMES_SIGNO[int(sat // 30)]});  Sol natal = {_f(n['lon'], 3)}°", f"distância = {_f(d_sat, 2)}° → "
                + (f"{D.NOME_ASP[r[0]]} (orbe {_f(r[1], 2)}°)" if (r := D._asp(sat, n["lon"], 0.5)) else "sem aspecto apertado hoje")]),
        _passo("2. Progressão secundária: um dia depois do nascimento = um ano de vida", "Calcule o céu do dia N depois do nascimento, onde N é a idade em anos. Esse 'céu simbólico' é o mapa progredido.",
               [f"idade em {c.hoje:%d/%m/%Y}: {pr['idade']:.2f} anos", f"data progredida = {nasc:%d/%m/%Y} + {round(pr['idade'])} dias = {data_prog:%d/%m/%Y}", f"Sol progredido = {sol_prog['signo']} {sol_prog['grau']} (natal: {n['signo_nome']} {n['grau']})"]),
        _passo("3. Arco solar: todos os pontos andam o mesmo arco do Sol progredido", "Em vez de calcular cada planeta, soma-se o arco percorrido pelo Sol progredido a todos os pontos natais.",
               [f"arco = Sol progredido − Sol natal = {_f(pr['arco'], 3)}°", f"exemplo: Lua natal {_f(c.P['lua']['lon'], 2)}° + {_f(pr['arco'], 2)}° = {_f((c.P['lua']['lon'] + pr['arco']) % 360, 2)}°"]),
    ]
    quiz = [_q("L6a|%s" % c.pes["data"], "Na progressão secundária, 1 dia depois do nascimento equivale a…", "1 ano de vida", ["1 mês de vida", "1 semana de vida", "10 anos de vida"], "É a regra 'um dia por um ano'."),
            _q("L6b|%s" % c.pes["data"], f"Com idade de {pr['idade']:.1f} anos, quantos dias depois do nascimento é a data progredida (arredondando)?", f"{round(pr['idade'])} dias", [f"{round(pr['idade']) + 30} dias", f"{round(pr['idade']) + 365} dias", f"{round(pr['idade']) * 12 + 5} dias", f"{round(pr['idade']) + 7} dias"], "Um dia por ano: idade em anos = dias."),
            _q("L6c|%s" % c.pes["data"], "Qual a diferença entre transitar e progredir?", "trânsito usa o céu real de hoje; progressão usa um céu simbólico (dia por ano)", ["são a mesma conta com nomes diferentes", "progressão usa só a Lua", "trânsito só vale para planetas lentos"], "Trânsito = céu real; progressão = relógio simbólico.")]
    tecnicas = ["Progressão secundária (dia por ano) × terciária (dia por mês) × arco solar (um arco para tudo) × direções primárias (rotação da esfera): cada uma é um 'relógio' diferente para o tempo.",
                "Revolução solar: o mapa do instante exato em que o Sol volta ao grau natal, a cada aniversário (a aba Trânsitos mostra a sua).",
                "Duração dos trânsitos: planetas lentos (Júpiter a Plutão) levam meses ao redor do aspecto exato; o programa mostra início, exato e fim."]
    return {"passos": passos, "quiz": quiz, "tecnicas": tecnicas}


# ---------------------------------------------------------------------------------------------- L7 numerologia
def L7(c):
    nome = c.pes.get("nome_registro") or c.pes["nome"]
    n = TR.numerologia(nome, c.pes["data"], c.hoje)
    cv = n["caminho_de_vida"]
    passos = [
        _passo("1. A tabela das letras (pitagórica)", "Cada letra vale de 1 a 9, em ordem, voltando ao 1 depois do 9.", ["1: A J S   2: B K T   3: C L U   4: D M V   5: E N W   6: F O X   7: G P Y   8: H Q Z   9: I R", n["regra"]]),
        _passo("2. Valor de cada palavra do nome de registro", "Troque cada letra pelo valor e some por palavra; depois some as palavras.",
               [f"{p['palavra']}: " + " + ".join(str(v) for _, v in p["letras"]) + f" = {p['soma']}" for p in n["palavras"]] + [f"total = {n['total']}"]),
        _passo("3. Reduzir até um dígito (menos 11, 22 e 33)", "Some os dígitos do total até sobrar um número de 1 a 9. Os números mestres 11, 22 e 33 não se reduzem.",
               [f"Expressão: {n['expressao']['conta']}", f"Alma (vogais): {n['alma']['conta']}", f"Personalidade (consoantes): {n['personalidade']['conta']}"]),
        _passo("4. Caminho de vida (da data de nascimento)", "Reduza o dia, o mês e o ano separadamente e some os três resultados.", [cv["conta"]]),
    ]
    quiz = [_q("L7a|%s" % c.pes["data"], f"Reduza o total {n['total']} (de 1 a 9, sem número mestre).", str(n["expressao"]["valor"]) if n["expressao"]["valor"] < 10 else str(TR.reduz(n["total"], False)),
               [str(x) for x in range(1, 10)], f"{n['total']} → soma dos dígitos até caber em 1 dígito (ou mestre: {n['expressao']['valor']})."),
            _q("L7b|%s" % c.pes["data"], "Por que o número 11 não se reduz a 2?", "é um número mestre", ["porque é par", "porque tem dois dígitos iguais", "porque é primo"], "11, 22 e 33 são os números mestres da numerologia pitagórica."),
            _q("L7c|%s" % c.pes["data"], "No caminho de vida, o que se reduz separadamente antes de somar?", "o dia, o mês e o ano", ["só o dia", "só o ano", "as letras do nome"], "Dia, mês e ano são reduzidos cada um e depois somados.")]
    tecnicas = ["Pitagórica (a do programa) × Caldeia: a caldeia usa letras de 1 a 8 e nunca o 9, em uma tabela diferente; os resultados diferem.",
                "Nome de registro × nome usado: a tradição diz que o nome de registro dá o destino e o apelido dá a imagem; o programa deixa escolher (nome-registro).",
                "Partículas (da, de, do): contar ou não contar muda o total; é uma opção em Config. (o programa mostra as duas contas lado a lado quando difere)."]
    return {"passos": passos, "quiz": quiz, "tecnicas": tecnicas}


# ---------------------------------------------------------------------------------------------- L8 hora planetária
def L8(c):
    dia = c.hoje.isoformat()
    horas, nasc, por = EL.horas_planetarias(dia, c.lat, c.lon, c.fuso)
    reg = EL.REGENTE_DIA[c.hoje.weekday()]
    dur_d = (por - nasc) / 12.0
    mm = lambda x: f"{int(x) // 60:02d}:{int(x) % 60:02d}"
    passos = [
        _passo("1. Nascer e pôr do Sol do lugar", "A hora planetária parte do nascer do Sol. Acha-se o instante em que o Sol passa a −0,833° do horizonte (raio do Sol + refração).",
               [f"lugar: {c.pes.get('cidade') or ''} (φ {_f(c.lat, 2)}°, λ {_f(c.lon, 2)}°), dia {c.hoje:%d/%m/%Y}", f"nascer ≈ {mm(nasc)};  pôr ≈ {mm(por)}"]),
        _passo("2. Dividir o dia em 12 horas desiguais", "O período entre o nascer e o pôr se divide em 12 partes iguais (a noite, em outras 12). No verão a hora do dia é mais longa.",
               [f"duração do dia = {mm(por - nasc)};  cada hora planetária do dia = {dur_d:.1f} min (hora comum = 60 min)"]),
        _passo("3. O regente do dia e a ordem caldeia", "O dia da semana tem um planeta regente, que rege a 1ª hora. As horas seguintes seguem a ordem caldeia dos planetas, do mais lento ao mais rápido: Saturno, Júpiter, Marte, Sol, Vênus, Mercúrio, Lua.",
               [f"{c.hoje:%A} → regente = {reg}"] + [f"hora {i + 1}: {h['planeta']} ({mm(h['ini'])}–{mm(h['fim'])})" for i, h in enumerate(horas[:5])]),
    ]
    quiz = [_q("L8a|%s" % dia, f"Qual é o planeta regente de {c.hoje:%A} (dia %s)?" % c.hoje.strftime("%d/%m"), reg, [x for x in ["Sol", "Lua", "Marte", "Mercúrio", "Júpiter", "Vênus", "Saturno"] if x != reg][:5], "O regente do dia rege a 1ª hora depois do nascer do Sol."),
            _q("L8b|%s" % dia, "A hora planetária do dia dura…", "o tempo do nascer ao pôr do Sol dividido por 12", ["sempre 60 minutos", "o dia inteiro dividido por 24", "30 minutos"], "No verão a hora do dia passa de 60 min; no inverno fica menor."),
            _q("L8c|%s" % dia, f"A 1ª hora do dia ({c.hoje:%A}) é regida por…", horas[0]["planeta"], [x for x in ["Sol", "Lua", "Marte", "Mercúrio", "Júpiter", "Vênus", "Saturno"] if x != horas[0]["planeta"]][:5], f"É o regente do dia: {reg}.")]
    tecnicas = ["Horas planetárias (caldeias) × horas iguais de 60 min: a tradição medieval usa as desiguais; algumas escolas modernas usam as iguais.",
                "Regras de astrologia eletiva (escolher o momento): Lua fora de curso, Lua aplicando a maléfico, Mercúrio retrógrado, fase da Lua; cada uma pesa na aba Dia e hora.",
                "Fuso do LOCAL do evento: a conta usa o fuso e a latitude de onde o compromisso acontece, não do PC."]
    return {"passos": passos, "quiz": quiz, "tecnicas": tecnicas}


# ---------------------------------------------------------------------------------------------- L9 tropical × sideral
def L9(c):
    sol = c.P["sol"]["lon"]
    ay = E.ayanamsa_lahiri(c.jd)
    sid = E.sideral(sol, c.jd)
    lua = c.P["lua"]["lon"]
    lua_s = E.sideral(lua, c.jd)
    nak = int(lua_s // (360 / 27)) + 1
    passos = [
        _passo("1. Dois zodíacos", "O tropical conta a partir do equinócio de março; o sideral, a partir das estrelas fixas. Como o equinócio anda para trás ~1° a cada 72 anos (precessão), os dois se afastaram: a diferença se chama ayanamsa.",
               [f"ayanamsa de Lahiri em {c.ano} = {_f(ay, 4)}° (≈ {int(ay)}° {int((ay % 1) * 60)}')"]),
        _passo("2. Passar de tropical para sideral", "Subtraia a ayanamsa (e a nutação) da longitude tropical.",
               [f"Sol tropical = {_f(sol, 3)}° ({NOMES_SIGNO[int(sol // 30)]});  Sol sideral = {_f(sid, 3)}° ({NOMES_SIGNO[int(sid // 30)]})",
                "é por isso que, no sideral, muita gente 'muda de signo' (quase todo mundo recua um signo, exceto quem nasce no começo do signo)."]),
        _passo("3. Nakshatras (as 27 casas lunares do jyotish)", "A Lua sideral dividida em 27 partes de 13°20'.", [f"Lua sideral = {_f(lua_s, 3)}° ÷ 13,3333 = {_f(lua_s / (360 / 27), 3)} → nakshatra nº {nak}"]),
    ]
    quiz = [_q("L9a|%s" % c.pes["data"], "A ayanamsa é…", "a diferença entre o zodíaco tropical e o sideral", ["a velocidade da Lua", "o fuso horário", "o tamanho de uma casa"], "É o afastamento acumulado pela precessão dos equinócios."),
            _q("L9b|%s" % c.pes["data"], f"Sol tropical {_f(sol, 1)}°, ayanamsa {_f(ay, 1)}°. Qual a longitude sideral aproximada?", f"{_f((sol - ay) % 360, 1)}°", [f"{_f((sol + ay) % 360, 1)}°", f"{_f(sol, 1)}°", f"{_f((sol - 2 * ay) % 360, 1)}°"], "sideral = tropical − ayanamsa."),
            _q("L9c|%s" % c.pes["data"], "Quantos nakshatras tem o zodíaco?", "27", ["12", "36", "28"], "360° ÷ 13°20' = 27.")]
    tecnicas = ["Ayanamsa de Lahiri (a do programa e do governo indiano) × Fagan-Bradley (ocidental) × Raman: diferem em frações de grau.",
                "Casas védicas: normalmente Signo Inteiro; a Lua é o ponto principal (o ascendente vem depois).", "Dashas (períodos planetários): a aba Outras tradições calcula a Vimshottari a partir da Lua sideral."]
    return {"passos": passos, "quiz": quiz, "tecnicas": tecnicas}


# ---------------------------------------------------------------------------------------------- concentração (técnicas, sem aula de cálculo)
TECNICAS_FOCO = [
    {"id": "resp", "nome": "Respiração 4-2-6", "min": 3, "como": "Inspire contando 4, segure contando 2, solte contando 6. Repita por 3 minutos, só com o ar e a contagem. O programa guia as fases (devagar, sem piscar).",
     "quando": "antes de estudar uma conta nova ou de ler um mapa."},
    {"id": "olhar", "nome": "Olhar a roda (atenção em um ponto)", "min": 3, "como": "Abra o Mapa e olhe só a roda por 3 minutos. Em ordem: ache o ascendente, o Sol, a Lua; depois conte quantos planetas estão em cada elemento. Se a mente fugir, volte ao ponto onde parou.",
     "quando": "para treinar a leitura visual do mapa."},
    {"id": "pomodoro", "nome": "25 + 5 (um assunto por vez)", "min": 25, "como": "25 minutos em UMA aula (sem trocar de aba) e 5 de pausa. Ao fim, escreva em uma frase o que aprendeu.",
     "quando": "para sessões longas."},
    {"id": "ensinar", "nome": "Explicar em voz alta", "min": 5, "como": "Depois da aula, explique o cálculo em voz alta como se ensinasse alguém, sem olhar a tela. Onde travar, volte ao passo.",
     "quando": "para fixar o que entendeu."},
]


# ---------------------------------------------------------------------------------------------- L10 sinastria (dois mapas)
DEMO_B = {"nome": "Pessoa de exemplo", "data": "1990-06-25", "hora": "09:00", "lat": -22.9068, "lon": -43.1729, "cidade": "Rio de Janeiro", "relacao": "propria"}
REL_SOIS = {0: "mesmo signo: se espelham", 1: "signos vizinhos: aprendem a se entender", 2: "sextil: se ajudam com iniciativa", 3: "quadratura: atrito que faz crescer",
            4: "trígono: fluem juntos", 5: "quincúncio: ajustes constantes", 6: "opostos: se completam e se testam"}
COMPAT = {("fogo", "ar"), ("ar", "fogo"), ("terra", "água"), ("água", "terra")}


def _meio_mao(a, b):
    """ponto médio pelo arco menor: soma/2 e, se os dois estão a mais de 180°, soma 180°"""
    m = (a + b) / 2.0
    if abs(a - b) > 180:
        m += 180
    return m % 360


def L10(c):
    mA = c.m
    mB = c.outro
    nomeA, nomeB = mA["pessoa"]["nome"], mB["pessoa"]["nome"]
    ex = " (pessoa de exemplo: cadastre outra pessoa em Pessoas para usar a sua)" if c.outro_exemplo else ""
    casal = D.calcular_casal(mA, mB, 1.0)
    sA, sB = mA["sol"], mB["sol"]
    dist = (sB - sA) % 12
    dist = min(dist, 12 - dist)
    passos = [_passo("1. Dois mapas, uma relação" + ex, "Sinastria é pôr dois mapas lado a lado. O programa calcula cada mapa como sempre e depois compara os dois: signos, aspectos entre os planetas de um e os do outro, elementos e um mapa único no meio (o composto).",
                     [f"{nomeA}: Sol em {NOMES_SIGNO[sA]}, Lua em {NOMES_SIGNO[mA['lua']]}", f"{nomeB}: Sol em {NOMES_SIGNO[sB]}, Lua em {NOMES_SIGNO[mB['lua']]}"]),
              _passo("2. Os dois Sóis, signo contra signo", "Conte quantos signos separam os dois Sóis (0 a 6, pelo caminho mais curto). Cada distância tem um jeito de se encontrar.",
                     [f"signo de {nomeA} = {sA} ({NOMES_SIGNO[sA]});  signo de {nomeB} = {sB} ({NOMES_SIGNO[sB]})", f"(({sB} − {sA}) mod 12) = {(sB - sA) % 12} → pelo caminho curto = {dist}",
                      f"distância {dist}: {REL_SOIS[dist]}", f"o programa diz: {casal['relacao_sois']}"])]
    # aspectos entre os dois mapas: o mais exato entre planetas (sem ângulos)
    planetas = {"sol", "lua", "mer", "ven", "mar", "jup", "sat", "ura", "net", "plu"}
    asp = [x for x in casal["aspectos"] if x["a"] in planetas and x["b"] in planetas]
    if asp:
        x = min(asp, key=lambda t: t["orbe"])
        la = next(p for p in mA["pontos"] if p["id"] == x["a"])["lon"]
        lb = next(p for p in mB["pontos"] if p["id"] == x["b"])["lon"]
        d_ = abs(la - lb) % 360
        d_ = 360 - d_ if d_ > 180 else d_
        ang = D.ANGULOS[x["tipo"]]
        passos.append(_passo("3. Os aspectos entre um mapa e o outro", "É a mesma conta da aula de aspectos, mas com um planeta de cada mapa. O programa lista todos; aqui está o mais exato entre planetas.",
                             [f"{D.NOMES[x['a']]} de {nomeA} = {_f(la, 3)}°;  {D.NOMES[x['b']]} de {nomeB} = {_f(lb, 3)}°", f"arco menor = {_f(d_, 3)}°;  mais perto da tabela: {D.NOME_ASP[x['tipo']]} ({ang}°)",
                              f"orbe = |{_f(d_, 3)} − {ang}| = {_f(abs(d_ - ang), 3)}°", f"o programa diz: {x['nome']}, orbe {_f(x['orbe'], 3)}°"]))
        resp_asp, expl_asp = D.NOME_ASP[x["tipo"]], f"{_f(d_, 1)}° de distância fica a {_f(abs(d_ - ang), 2)}° de {ang}°"
        q_asp = f"{D.NOMES[x['a']]} de {nomeA} a {_f(d_, 1)}° de {D.NOMES[x['b']]} de {nomeB}: que aspecto é esse?"
    else:
        passos.append(_passo("3. Os aspectos entre um mapa e o outro", "Neste par nenhum aspecto entre planetas entrou na lista (orbes curtos).", []))
        resp_asp, expl_asp, q_asp = None, "", ""
    ea, eb = E.SIGNOS[mA["sol"]][2], E.SIGNOS[mB["sol"]][2]
    ela, elb = E.SIGNOS[mA["lua"]][2], E.SIGNOS[mB["lua"]][2]
    regra = lambda a, b: "soma 3" if (a == b or (a, b) in COMPAT) else "tira 2"
    passos.append(_passo("4. Elementos: Sol com Sol e Lua com Lua", "Fogo combina com ar, terra combina com água, e elemento igual também combina. Cada par que combina soma 3 pontos à nota de cada área; cada par que não combina tira 2. Fogo e ar se estimulam; terra e água se nutrem.",
                         [f"Sóis: {ea} e {eb} → {regra(ea, eb)}", f"Luas: {ela} e {elb} → {regra(ela, elb)}"]))
    cs = casal["composto"]["sol"]
    la = next(p for p in mA["pontos"] if p["id"] == "sol")["lon"]
    lb = next(p for p in mB["pontos"] if p["id"] == "sol")["lon"]
    mao = _meio_mao(la, lb)
    passos.append(_passo("5. O mapa composto: o ponto médio", "Para cada ponto, tire a média das duas longitudes pelo arco menor. Se os dois estão a mais de 180° um do outro, a média simples cai do lado errado do círculo: some 180°. O resultado é um mapa 'da relação'.",
                         [f"Sol de {nomeA} = {_f(la, 3)}°;  Sol de {nomeB} = {_f(lb, 3)}°", f"({_f(la, 3)} + {_f(lb, 3)}) ÷ 2" + (" + 180" if abs(la - lb) > 180 else "") + f" = {_f(mao, 3)}° → {NOMES_SIGNO[int(mao // 30)]}",
                          f"o programa diz: {_f(cs['lon'], 3)}° ({cs['signo_nome']})"]))
    passos.append(_passo("6. A nota geral e o que ela não é", "A nota de cada área sai dos aspectos e dos elementos; a geral é a média das áreas. Nenhuma nota decide uma relação: é um mapa de tendências para conversar.",
                         [f"{k}: {v['nota']} ({v['faixa']})" for k, v in casal["areas"].items()] + [f"nota geral: {casal['geral']}"]))
    quiz = [_q("L10a|%s|%s" % (mA["pessoa"]["data"], mB["pessoa"]["data"]), f"Sol de {nomeA} em {NOMES_SIGNO[sA]} e Sol de {nomeB} em {NOMES_SIGNO[sB]}: quantos signos de distância (pelo caminho curto)?", str(dist),
               [x for x in "0123456" if x != str(dist)], f"(({sB} − {sA}) mod 12) = {(sB - sA) % 12} → {dist}."),
            _q("L10b|%s|%s" % (mA["pessoa"]["data"], mB["pessoa"]["data"]), f"Sóis em {ea} e em {eb}: o que a regra faz com a nota de cada área?", regra(ea, eb), [x for x in ("soma 3", "tira 2", "não muda", "zera a nota") if x != regra(ea, eb)],
               "Elemento igual ou compatível (fogo com ar, terra com água) soma 3; senão tira 2."),
            _q("L10c|%s|%s" % (mA["pessoa"]["data"], mB["pessoa"]["data"]), f"O Sol composto de {nomeA} e {nomeB} (ponto médio de {_f(la, 1)}° e {_f(lb, 1)}°) cai em que signo?", NOMES_SIGNO[int(mao // 30)],
               [x for x in NOMES_SIGNO if x != NOMES_SIGNO[int(mao // 30)]][:8], f"ponto médio = {_f(mao, 2)}° → {NOMES_SIGNO[int(mao // 30)]}.")]
    if resp_asp:
        quiz[1] = _q("L10d|%s|%s" % (mA["pessoa"]["data"], mB["pessoa"]["data"]), q_asp, resp_asp, [x for x in ["Conjunção", "Oposição", "Quadratura", "Trígono", "Sextil"] if x != resp_asp], expl_asp + ".")
    tecnicas = ["Sinastria × composto: a sinastria compara os dois mapas (quem toca quem); o composto cria um terceiro mapa, o da relação. Os dois se completam.",
                "Mapa de Davison: em vez da média das posições, usa a data e o lugar médios dos dois nascimentos. É outra tradição de mapa de relação (não calculada aqui).",
                "Sobreposição de casas: em que casa do mapa de um cai cada planeta do outro. O programa mostra para o Sol, a Lua, Vênus e Marte (precisa da hora dos dois).",
                "Compatibilidade é leitura simbólica: converse sobre os pontos de atrito; nenhuma nota decide uma relação."]
    return {"passos": passos, "quiz": quiz, "tecnicas": tecnicas}


# ---------------------------------------------------------------------------------------------- L11 um dia específico
REGENTE_DIA = ["Lua", "Marte", "Mercúrio", "Júpiter", "Vênus", "Saturno", "Sol"]          # segunda a domingo (ordem caldeia pelos dias)
DIAS_SEM = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]


def L11(c):
    m = c.m
    dia = c.hoje
    d = D.calcular_dia(m, dia.isoformat(), None, fator_orbe=1.0)
    tr = {t["id"]: t for t in d["transitos"]}
    passos = [_passo("1. O céu daquele dia", "Para um dia específico o programa calcula as posições de todos os planetas naquele dia (ao meio-dia, se você não disser a hora) e as compara com o seu mapa. A Lua anda 12° a 15° por dia, por isso é ela que mais muda de um dia para o outro.",
                     [f"dia: {dia:%d/%m/%Y} ({DIAS_SEM[dia.weekday()]})", f"Sol: {_f(tr['sol']['lon'], 3)}° ({tr['sol']['signo_nome']})", f"Lua: {_f(tr['lua']['lon'], 3)}° → {_f(tr['lua']['lon'], 3)} ÷ 30 = {int(tr['lua']['lon'] // 30)} resto {_f(tr['lua']['lon'] % 30, 2)} → {NOMES_SIGNO[int(tr['lua']['lon'] // 30)]}",
                      f"o programa diz: Lua em {NOMES_SIGNO[d['lua_signo']]}, {d['fase_lua']['nome']}"])]
    its = [i for i in d["alvo"]["itens"] if i.get("tecnica") == "trânsito" and i.get("astro_id") in tr]
    resp_asp = None
    if its:
        i = its[0]
        pn = next(p for p in m["pontos"] if p["id"] == i["alvo_id"])["lon"]
        lt = tr[i["astro_id"]]["lon"]
        dd = abs(lt - pn) % 360
        dd = 360 - dd if dd > 180 else dd
        ang = D.ANGULOS[i["tipo"]]
        passos.append(_passo("2. Trânsitos: o céu do dia sobre o seu mapa", "É a conta de aspectos de novo: um planeta do céu do dia contra um ponto do seu mapa. O mais forte do dia vem primeiro.",
                             [f"{i['astro']} no céu = {_f(lt, 3)}°;  {i['alvo']} no seu mapa = {_f(pn, 3)}°", f"arco menor = {_f(dd, 3)}° → mais perto: {i['aspecto']} ({ang}°);  orbe = {_f(abs(dd - ang), 3)}°",
                              f"o programa diz: {i['aspecto']}, orbe {_f(i['orbe'], 3)}°, força {i['forca']} de 100"]))
        resp_asp, expl_asp = i["aspecto"], f"{_f(dd, 1)}° de distância fica a {_f(abs(dd - ang), 2)}° de {ang}°"
        q_asp = f"{i['astro']} do dia a {_f(dd, 1)}° de {i['alvo']} no seu mapa: que aspecto é esse?"
    else:
        passos.append(_passo("2. Trânsitos: o céu do dia sobre o seu mapa", "Neste dia nenhum trânsito entrou na lista.", []))
    ces = sorted(d["alvo"]["cestinhos"].items(), key=lambda kv: -kv[1]["nota"])
    passos.append(_passo("3. A nota de cada área", "Cada trânsito empurra as áreas da vida que o planeta rege: aspectos suaves somam, tensos subtraem, e quanto mais exato o aspecto, mais pesa. A nota vai de 0 a 100 e 50 é o meio.",
                         [f"{k}: {v['nota']} ({v['faixa']})" for k, v in ces] + [f"mais favorecida: {ces[0][0]};  pede mais cuidado: {ces[-1][0]}"]))
    voc = d.get("lua_fora_de_curso") or {}
    passos.append(_passo("4. Lua fora de curso", "A Lua fica 'fora de curso' desde o último aspecto que faz até entrar no signo seguinte. A tradição manda não começar nada importante nesse intervalo.",
                         [voc.get("texto") or "neste dia a Lua não fica fora de curso"]))
    reg = REGENTE_DIA[dia.weekday()]
    hp = d["alvo"].get("horas_planetarias") or []
    passos.append(_passo("5. O planeta do dia e as horas planetárias", "Cada dia da semana tem um regente: segunda, Lua; terça, Marte; quarta, Mercúrio; quinta, Júpiter; sexta, Vênus; sábado, Saturno; domingo, Sol. A primeira hora depois do nascer do Sol é dele; as seguintes seguem a ordem caldeia (Saturno, Júpiter, Marte, Sol, Vênus, Mercúrio, Lua).",
                         [f"{DIAS_SEM[dia.weekday()]} → regente {reg}"] + ([f"o programa diz: primeira hora ({hp[0]['de']}) é de {hp[0]['planeta']}"] if hp else [])))
    mh, ph = d.get("melhor_hora"), d.get("pior_hora")
    passos.append(_passo("6. O melhor e o pior horário", "O programa repete a conta hora por hora e guarda a de nota mais alta e a de mais baixa. Sem a hora que você informou, vale o dia inteiro; com a hora, o cálculo fica mais preciso.",
                         [f"melhor horário: {mh['hora']} (nota {mh['nota']});  mais delicado: {ph['hora']} (nota {ph['nota']})"] if mh and ph else ["sem curva por hora neste dia"]))
    quiz = [_q("L11a|%s" % dia.isoformat(), f"{dia:%d/%m/%Y} cai numa {DIAS_SEM[dia.weekday()]}. Que planeta rege esse dia?", reg, [x for x in ["Sol", "Lua", "Marte", "Mercúrio", "Júpiter", "Vênus", "Saturno"] if x != reg][:6], f"{DIAS_SEM[dia.weekday()]} → {reg}."),
            _q("L11b|%s|%s" % (dia.isoformat(), m["pessoa"]["data"]), f"A Lua do dia está em {_f(tr['lua']['lon'], 1)}°. Em que signo?", NOMES_SIGNO[int(tr['lua']['lon'] // 30)], [x for x in NOMES_SIGNO if x != NOMES_SIGNO[int(tr['lua']['lon'] // 30)]][:8],
               f"{_f(tr['lua']['lon'], 1)} ÷ 30 = {int(tr['lua']['lon'] // 30)} → {NOMES_SIGNO[int(tr['lua']['lon'] // 30)]}."),
            _q("L11c|%s|%s" % (dia.isoformat(), m["pessoa"]["data"]), "A nota de uma área do dia vale 50. O que isso quer dizer?", "no meio: nem favorece nem pesa", ["muito favorável", "muito difícil", "o cálculo falhou"], "A escala vai de 0 a 100 e 50 é o ponto neutro.")]
    if resp_asp:
        quiz[2] = _q("L11d|%s|%s" % (dia.isoformat(), m["pessoa"]["data"]), q_asp, resp_asp, [x for x in ["Conjunção", "Oposição", "Quadratura", "Trígono", "Sextil"] if x != resp_asp], expl_asp + ".")
    tecnicas = ["Hora informada × dia inteiro: com a hora, os trânsitos e a Lua ficam mais precisos (a Lua muda de signo em cerca de 2 dias e meio).",
                "Dia alvo × trânsitos de longo prazo: o dia específico olha o céu daquele dia; as aulas L6 e a tela Áreas no tempo olham meses e anos (planetas lentos).",
                "Escolha de dia e hora (aba Perguntar ao céu): em vez de só olhar um dia, compara vários horários para um compromisso e mostra os de melhor nota.",
                "Nenhuma nota decide nada: o dia é um clima, e o seu compromisso continua sendo seu."]
    return {"passos": passos, "quiz": quiz, "tecnicas": tecnicas}


def aula_concentracao():
    return {"id": "C1", "titulo": "Concentração para estudar", "nivel": "todos", "resumo": "Quatro técnicas curtas e um registro seu: como estava a concentração antes e depois.", "foco": True,
            "passos": [], "quiz": [], "tecnicas": []}


LICOES = [
    {"id": "L1", "titulo": "Do relógio ao céu: UT, dia juliano e T", "nivel": "começo", "fn": L1, "treinar": "tempo",
     "resumo": "Como a data e a hora viram um número único (o dia juliano) que todo cálculo usa."},
    {"id": "L2", "titulo": "A posição do Sol, passo a passo", "nivel": "começo", "fn": L2, "treinar": "signo",
     "resumo": "Longitude média, anomalia, equação do centro: a conta de mão que fecha com a do programa."},
    {"id": "L3", "titulo": "Longitude, signo, grau, elemento e modo", "nivel": "começo", "fn": L3, "treinar": "signo",
     "resumo": "Como um número de 0 a 360 vira Leão 6°49', fogo e fixo."},
    {"id": "L4", "titulo": "Ascendente, Meio do Céu e casas", "nivel": "meio", "fn": L4, "treinar": "casa",
     "resumo": "Tempo sideral, ε, MC e AC com os números do seu mapa; Placidus × Igual × Signo Inteiro."},
    {"id": "L5", "titulo": "Aspectos: distância, orbe e força", "nivel": "começo", "fn": L5, "treinar": "aspecto",
     "resumo": "Quando dois planetas fazem aspecto e quanto ele pesa."},
    {"id": "L6", "titulo": "Trânsitos, progressões e arco solar", "nivel": "meio", "fn": L6, "treinar": "aspecto",
     "resumo": "O céu de hoje contra o seu mapa e o relógio 'um dia por um ano'."},
    {"id": "L7", "titulo": "Numerologia pitagórica", "nivel": "começo", "fn": L7, "treinar": "numerologia",
     "resumo": "Letras viram números; reduzir; números mestres; caminho de vida."},
    {"id": "L8", "titulo": "Hora planetária e escolha de dia e hora", "nivel": "meio", "fn": L8, "treinar": "regente",
     "resumo": "Nascer e pôr do Sol, 12 horas desiguais e a ordem caldeia."},
    {"id": "L9", "titulo": "Tropical × sideral (védico)", "nivel": "profissional", "fn": L9, "treinar": "signo",
     "resumo": "Ayanamsa de Lahiri, Sol sideral e nakshatras."},
    {"id": "L10", "titulo": "Sinastria: o mapa de duas pessoas", "nivel": "meio", "fn": L10, "treinar": "aspecto",
     "resumo": "Signo contra signo, aspectos entre os dois mapas, elementos e o mapa composto."},
    {"id": "L11", "titulo": "Um dia específico: o céu daquele dia sobre o seu mapa", "nivel": "meio", "fn": L11, "treinar": "regente",
     "resumo": "Trânsitos do dia, nota por área, Lua fora de curso, regente do dia e melhor horário."},
]
POR_ID = {l["id"]: l for l in LICOES}


def conteudo(licao_id, mapa, hoje=None, outro=None):
    """a aula montada com os números do mapa (passos, técnicas, teste)"""
    if licao_id == "C1":
        return aula_concentracao()
    if licao_id not in POR_ID:
        raise ValueError("aula desconhecida: " + str(licao_id))
    base = {k: v for k, v in POR_ID[licao_id].items() if k != "fn"}
    base.update(POR_ID[licao_id]["fn"](Ctx(mapa, hoje, outro)))
    return base
