# -*- coding: utf-8 -*-
"""ASTRAL · auditoria OFFLINE (Claude, 22/11/2026). Prova que o cálculo roda inteiro dentro do programa, sem internet e sem API de fora.
1) Estática: nenhum módulo do motor importa biblioteca de rede nem tem endereço http(s) fora de comentário/texto de fonte.
2) Dinâmica: bloqueia TODA conexão que não seja 127.0.0.1 (e a resolução de nomes) e roda os críticos + os 3 modos em todos os formatos.
3) Arquivos locais exigidos existem (efemérides VSOP87D, fusos, municípios).
Uso:  python auditar_offline.py        (saída 0 = tudo certo)"""
import ast
import os
import re
import socket
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, RAIZ)
PROIBIDOS = {"urllib", "urllib.request", "urllib3", "requests", "http.client", "httpx", "aiohttp", "ftplib", "smtplib", "telnetlib", "socket", "websocket",
             "websockets", "webbrowser", "xmlrpc", "pyswisseph", "swisseph", "kerykeion", "flatlib", "geopy", "timezonefinder"}
URL = re.compile(r"https?://", re.I)
falhas = []


def estatica():
    n = 0
    for pasta in (os.path.join(RAIZ, "astral"),):
        for nome in sorted(os.listdir(pasta)):
            if not nome.endswith(".py"):
                continue
            caminho = os.path.join(pasta, nome)
            src = open(caminho, encoding="utf-8").read()
            n += 1
            arv = ast.parse(src)
            for no in ast.walk(arv):
                mods = []
                if isinstance(no, ast.Import):
                    mods = [a.name for a in no.names]
                elif isinstance(no, ast.ImportFrom) and no.module:
                    mods = [no.module]
                for m in mods:
                    if m in PROIBIDOS or m.split(".")[0] in PROIBIDOS:
                        falhas.append(f"{nome}: importa '{m}' (rede ou biblioteca de fora)")
                if isinstance(no, ast.Constant) and isinstance(no.value, str) and URL.search(no.value) and "w3.org" not in no.value:
                    falhas.append(f"{nome}: endereço na string: {no.value[:60]!r}")
    print(f"[estática] {n} módulos do motor lidos")


def arquivos_locais():
    for f in ("astral/efem_tabelas.json", "astral/fusos_brasil.json", "astral/municipios_br.json"):
        p = os.path.join(RAIZ, f)
        ok = os.path.isfile(p) and os.path.getsize(p) > 1000
        print(f"[arquivo local] {f}: {'ok' if ok else 'FALTA'}")
        if not ok:
            falhas.append("arquivo local ausente: " + f)


def bloquear_rede():
    real_connect, real_gai = socket.socket.connect, socket.getaddrinfo
    tentativas = []

    def connect(self, addr, *a, **k):
        host = addr[0] if isinstance(addr, tuple) else str(addr)
        if host not in ("127.0.0.1", "::1", "localhost"):
            tentativas.append(host)
            raise OSError(f"REDE BLOQUEADA pela auditoria: {host}")
        return real_connect(self, addr, *a, **k)

    def gai(host, *a, **k):
        if host not in ("127.0.0.1", "::1", "localhost", None, ""):
            tentativas.append(str(host))
            raise OSError(f"DNS BLOQUEADO pela auditoria: {host}")
        return real_gai(host, *a, **k)
    socket.socket.connect, socket.getaddrinfo = connect, gai
    return tentativas


def dinamica():
    tent = bloquear_rede()
    from astral import criticos as C, dados as D, formatos as F
    t = time.time()
    res = C.rodar_todos()
    ruins = [r for r in res if not r[1]]
    print(f"[dinâmica] críticos com a rede bloqueada: {len(res) - len(ruins)} de {len(res)} passaram ({time.time() - t:.0f} s)")
    for n, ok, d in ruins:
        falhas.append(f"crítico falhou: {n} | {d[:160]}")
    mA, mB = D.calcular_mapa(C.PESSOA_A), D.calcular_mapa(C.PESSOA_B)
    modos = {"natal": mA, "dia": D.calcular_dia(mA, "2026-11-22", "10:00"), "casal": D.calcular_casal(mA, mB)}
    total = 0
    for nome, d in modos.items():
        for f in F.REGISTRO:
            try:
                F.gerar(d, f)
                total += 1
            except ModuleNotFoundError as e:
                print(f"   (aviso) {nome}/{f}: falta o módulo {e.name} neste Python (não é rede)")
            except Exception as e:  # noqa
                falhas.append(f"{nome}/{f}: {e!r}")
    print(f"[dinâmica] {total} saídas geradas nos 3 modos")
    if tent:
        falhas.append("tentativa de rede: " + ", ".join(sorted(set(tent))))
    print(f"[dinâmica] tentativas de rede bloqueadas: {len(tent)}")


if __name__ == "__main__":
    estatica()
    arquivos_locais()
    dinamica()
    if falhas:
        print("\nFALHOU:")
        for f in falhas:
            print(" -", f)
        sys.exit(1)
    print("\nPASSOU: o cálculo roda inteiro no programa, offline, sem API de fora.")
