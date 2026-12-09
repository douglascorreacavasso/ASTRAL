# -*- coding: utf-8 -*-
"""ASTRAL V1 · programa de mapa astral (linha de comando e menu em português).
Uso rápido:
  astral.py                       → menu perguntando tudo
  astral.py natal  --nome Marina --data 1993-07-29 --hora 20:00 --cidade "São Paulo" [--sangue A+] [--foto C:\\x.jpg]
  astral.py dia    (mesmos dados da pessoa) --quando 2026-11-19 --quando-hora 16:15
  astral.py casal  --nome Marina --data ... --nome2 Lucas --data2 ... [--hora2 ...] --cidade2 "Rio de Janeiro"
  astral.py retorno --episodio ID --nota 0.8 --texto "gostei"     |  astral.py frase pos:3:7 sim|nao
  astral.py testar    (críticos)     astral.py simular 30    (o programa treina sozinho, origem simulação)
  astral.py mega-detalhe [--inicio N] [--fim N] [--saida x.csv|x.json]   (mapa detalhado de cada sorteio, ~100 colunas)
  astral.py mega-tabela [--inicio N] [--fim N] [--saida x.csv|x.json]   (tabela astrológica ESTÁVEL dos sorteios; ver LEIAME)
Formatos: use --formatos todos (padrão) ou uma lista: cartao,roda,matriz,ficha,relatorio,pdf,whatsapp,frase,json,csv,stories"""
import argparse
import datetime
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from astral import dados as D, formatos as F, criticos as C  # noqa: E402

from astral.cidades import CIDADES, FUSO_PADRAO, SEM_VERAO  # noqa: E402
from astral import cidades as CID  # noqa: E402


def _cidade(txt, lat=None, lon=None):
    loc = CID.localizar(txt)            # V2 (19/11): 5.570 municípios do IBGE no arquivo local, com zona de fuso
    if loc and lat is None and CID.exigir_estado(loc):
        raise SystemExit(CID.exigir_estado(loc))
    if loc and lat is None:
        return loc["rotulo"], loc["lat"], loc["lon"], loc["zona"]
    k = (txt or "").strip().lower()
    for nome, (la, lo) in CIDADES.items():
        if k.startswith(nome) and lat is None:
            return nome, la, lo, None
    if lat is not None and lon is not None:
        return txt or "local informado", float(lat), float(lon), (loc["zona"] if loc else None)
    raise SystemExit(f"Cidade '{txt}' não está na lista. Informe --lat e --lon (graus decimais; sul e oeste negativos).")


def _pessoa(nome, data, hora, cidade, lat, lon, fuso, sangue, foto, sexo=None):
    c, la, lo, zona = _cidade(cidade, lat, lon)
    datetime.date.fromisoformat(data)
    if hora:
        datetime.datetime.strptime(hora, "%H:%M")
    p = {"nome": nome, "data": data, "hora": hora or None, "cidade": c if zona else c.title(), "lat": la, "lon": lo, "sangue": sangue, "foto": foto,
         "sexo": sexo}
    if fuso is not None:
        p["fuso"] = float(fuso)
    elif zona:
        p["zona"] = zona
    elif c in FUSO_PADRAO:
        p["fuso"] = FUSO_PADRAO[c]
    if c in SEM_VERAO and fuso is None and c not in FUSO_PADRAO:
        p["verao"] = False
    return p


def _pasta(modo, nome):
    raiz = os.environ.get("ASTRAL_SAIDA") or os.path.join(AQUI, "saidas")     # ASTRAL_SAIDA: pasta isolada (testes)
    base = os.path.join(raiz, f"{datetime.datetime.now():%Y%m%d_%H%M%S}_{modo}_{nome.replace(' ', '_')}")
    os.makedirs(base, exist_ok=True)
    return base


def _gerar(dados, formatos, prefixo, aprend=None, nivel=None):
    pesos = aprend.pesos() if aprend else None
    pasta = _pasta(dados["modo"], prefixo)
    lista = F.formatos_do_nivel(nivel or "ambos") if formatos in (None, "todos") else [x.strip() for x in formatos.split(",")]
    eps = []
    for f in lista:
        caminho = F.gravar(dados, f, os.path.join(pasta, F.nivel_de(f)), prefixo, pesos)   # V3: subpasta usuario / profissional
        ep = aprend.registrar_geracao(dados, f, caminho) if aprend else None
        eps.append(ep)
        print(f"  ✔ {F.REGISTRO[f][0]}: {caminho}" + (f"  (episódio {ep})" if ep else ""))
    return pasta


def _aprend():
    try:
        from astral.gep_astral import Aprendizado
        return Aprendizado()
    except Exception as e:  # o programa funciona mesmo sem o grafo
        print("  (aviso: grafo GEP indisponível:", e, ")")
        return None


def _menu():
    print("ASTRAL · mapa astral em 3 modos\n 1) Mapa normal   2) Um dia específico   3) Cruzar duas pessoas")
    modo = input("Escolha 1, 2 ou 3: ").strip()
    ask = lambda t, d="": (input(f"{t}" + (f" [{d}]" if d else "") + ": ").strip() or d)
    n1 = ask("Nome", "Pessoa")
    d1 = ask("Data de nascimento (AAAA-MM-DD)")
    h1 = ask("Hora (HH:MM, vazio se não souber)")
    c1 = ask("Cidade")
    s1 = ask("Tipo sanguíneo (opcional, ex.: A+)")
    ns = ["natal", "dia", "casal"][int(modo) - 1] if modo in "123" else "natal"
    argv = [ns, "--nome", n1, "--data", d1, "--cidade", c1] + (["--hora", h1] if h1 else []) + (["--sangue", s1] if s1 else [])
    if ns == "dia":
        argv += ["--quando", ask("Dia (AAAA-MM-DD)", str(datetime.date.today())), "--quando-hora", ask("Hora do compromisso", "12:00")]
    if ns == "casal":
        argv += ["--nome2", ask("Nome da outra pessoa"), "--data2", ask("Data (AAAA-MM-DD)"), "--cidade2", ask("Cidade")]
        h2 = ask("Hora (vazio se não souber)")
        argv += (["--hora2", h2] if h2 else [])
    return argv


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", nargs="?", default="menu")
    ap.add_argument("extra", nargs="*")
    for a in ("nome", "data", "hora", "cidade", "lat", "lon", "fuso", "sangue", "foto", "nome2", "data2", "hora2", "cidade2", "lat2", "lon2", "fuso2",
              "sangue2", "quando", "quando-hora", "formatos", "episodio", "nota", "texto", "sexo", "sexo2", "nome-registro", "nivel", "dias",
              "inicio", "fim", "saida"):
        ap.add_argument("--" + a)
    ap.add_argument("--sem-grafo", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "menu":
        a = ap.parse_args(_menu())
    if a.cmd == "mega-detalhe":
        # 22/11: mapa detalhado de CADA sorteio da Mega (astral_mega_detalhe_v1), para o MCR/SUTIL. Offline; só escreve o arquivo pedido.
        from astral import mega_detalhe as MD
        t0 = datetime.datetime.now()
        linhas = MD.tabela(int(a.inicio) if a.inicio else None, int(a.fim) if a.fim else None, lambda n: print(f"  ...{n} sorteios", flush=True))
        destino = a.saida or os.path.join(os.environ.get("ASTRAL_SAIDA") or os.path.join(AQUI, "saidas"), f"mega_detalhe_{t0:%Y%m%d_%H%M%S}.csv")
        MD.gravar(linhas, destino)
        print(f"{len(linhas)} sorteios · {MD.VERSAO} · {len(MD.COLUNAS)} colunas · {(datetime.datetime.now() - t0).total_seconds():.0f} s")
        print("arquivo:", os.path.abspath(destino))
        return 0
    if a.cmd == "mega-tabela":
        # V5 (21/11): comando ESTÁVEL para o MCR/SUTIL (ver LEIAME). Não grava no grafo nem nos DADOS; só escreve o arquivo pedido.
        from astral import coisas as CO
        t0 = datetime.datetime.now()
        linhas = CO.tabela_completa(int(a.inicio) if a.inicio else None, int(a.fim) if a.fim else None)
        destino = a.saida or os.path.join(os.environ.get("ASTRAL_SAIDA") or os.path.join(AQUI, "saidas"), f"mega_tabela_{t0:%Y%m%d_%H%M%S}.csv")
        CO.gravar_tabela(linhas, destino)
        print(f"{len(linhas)} sorteios · {CO.VERSAO_TABELA} · {(datetime.datetime.now() - t0).total_seconds():.0f} s")
        print("AVISO:", CO.AVISO_MEGA)
        print("arquivo:", os.path.abspath(destino))
        return 0
    if a.cmd == "testar":
        res = C.rodar_todos()
        for n, ok, d in res:
            print(("PASSOU " if ok else "FALHOU ") + "- " + n + ((" | " + d) if not ok else ""))
        print(f"\n{sum(1 for r in res if r[1])} de {len(res)} críticos passaram")
        return 0 if all(r[1] for r in res) else 1
    ap_ = None if a.sem_grafo else _aprend()
    if a.cmd == "retorno":
        ap_.retorno_geracao(a.episodio, float(a.nota), a.texto or "")
        print("retorno gravado no grafo")
        return 0
    if a.cmd == "frase":
        fid, v = a.extra[0], a.extra[1].lower()
        print("novo peso:", ap_.retorno_frase(fid, v in ("sim", "s", "1", "bom")))
        return 0
    if a.cmd == "simular":
        import random
        n = int(a.extra[0]) if a.extra else 20
        rnd = random.Random(7)
        ok = 0
        for i in range(n):
            ano, mes, dia = rnd.randint(1960, 2010), rnd.randint(1, 12), rnd.randint(1, 28)
            p = {"nome": f"Sim{i}", "data": f"{ano}-{mes:02d}-{dia:02d}", "hora": f"{rnd.randint(0, 23):02d}:{rnd.randint(0, 59):02d}" if rnd.random() > .2 else None,
                 "lat": rnd.uniform(-33, 5), "lon": rnd.uniform(-70, -35), "cidade": "sim", "sangue": rnd.choice(["A+", "O-", "B+", None])}
            m = D.calcular_mapa(p)
            for f in ("cartao", "ficha", "whatsapp"):
                try:
                    ext, c = F.gerar(m, f)
                    good = bool(c)
                    if ext == "html":
                        t = C._Tags()
                        t.feed(c)
                        good = good and not t.erro and not t.pilha
                except Exception:
                    good = False
                ok += good
                if ap_:
                    ep = ap_.registrar_geracao(m, f, origem="simulacao_propria")
                    ap_.g.feedback(ep, 0.9 if good else 0.1, "simulação própria: gerou sem erro" if good else "simulação própria: falhou", origem="simulacao_propria")
        print(f"simulação própria: {ok} de {n * 3} gerações boas")
        return 0
    p1 = _pessoa(a.nome or "Pessoa", a.data, a.hora, a.cidade, a.lat, a.lon, a.fuso, a.sangue, a.foto, a.sexo)
    if a.nome_registro:
        p1["nome_registro"] = a.nome_registro
    fo = ap_.fator_orbe() if ap_ else 1.0
    m1 = D.calcular_mapa(p1, fator_orbe=fo)
    if a.cmd == "natal":
        dados = m1
    elif a.cmd in ("dia", "alvo"):        # V3 (20/11): DIA ALVO — data obrigatória, hora opcional (--quando-hora)
        dados = D.calcular_dia(m1, a.quando or str(datetime.date.today()), a.quando_hora or None, fator_orbe=fo)
    elif a.cmd == "casal":
        p2 = _pessoa(a.nome2 or "Pessoa 2", a.data2, a.hora2, a.cidade2, a.lat2, a.lon2, a.fuso2, a.sangue2, None, a.sexo2)
        dados = D.calcular_casal(m1, D.calcular_mapa(p2, fator_orbe=fo), fator_orbe=fo)
    else:
        ap.error("comando desconhecido")
    for av in (dados.get("avisos") or []):
        print("  ⚠", av)
    pasta = _gerar(dados, a.formatos, (a.nome or "pessoa").replace(" ", "_"), ap_, a.nivel)
    print("Pronto. Pasta:", pasta)
    if ap_:
        ap_.fechar()
    return 0


if __name__ == "__main__":
    sys.exit(main())
