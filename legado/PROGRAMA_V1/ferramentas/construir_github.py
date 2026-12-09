# -*- coding: utf-8 -*-
"""ASTRAL · monta o pacote PÚBLICO para celular (GitHub Pages) e o "ASTRAL para PC" que vai junto para baixar.

Uso (na pasta do programa):
    python ferramentas\\construir_github.py [--saida E:\\PROJETOS\\ASTRAL\\GITHUB_ASTRAL_CELULAR]

O que sai: uma pasta estática (index.html + motor Python em .zip + scripts) que roda DENTRO do navegador, em qualquer celular, sem servidor,
e publico/ASTRAL_para_PC.zip (o mesmo programa rodando no computador de quem baixar, com QR + PIN para o celular conversar com ele).
Dados de cada pessoa ficam no navegador dela (ou na pasta DADOS do PC). O grafo/aprendizado existe por baixo do sistema, mas NÃO aparece e NÃO se
baixa (decisão do doug, 06/12). Nada do cérebro NERAEL (.ngb) entra no pacote."""
import argparse
import json
import os
import re
import shutil
import sys
import zipfile

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, ".."))
WEB = os.path.join(RAIZ, "web")
PKG = os.path.join(RAIZ, "astral")
EXCLUI_PY = {"criticos.py", "gep_astral.py", "casal_cruzado.py.v1"}
WEB_ARQ = ["app.js", "aulas.js", "entrada.js", "tour.js", "tour_astral.js", "estilo.css", "celular_base.css", "celular.css", "manifest.json", "publico.js", "painel_celular.js", "stories_foto.js", "abertura.js"]
MARCA = ".astral_build"


def empacotar_motor(destino_zip):
    n = 0
    with zipfile.ZipFile(destino_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for nome in sorted(os.listdir(PKG)):
            cam = os.path.join(PKG, nome)
            if not os.path.isfile(cam) or ".antes_" in nome or nome in EXCLUI_PY:
                continue
            if nome.endswith(".py") or nome.endswith(".json"):
                z.write(cam, "astral/" + nome)
                n += 1
    return n


PC = os.path.join(AQUI, "pc")
CELULAR_COMUM = os.path.abspath(os.path.join(RAIZ, "..", "..", "_COMUM", "CELULAR"))
CEL_ARQ = ["celular.py", "qr_simples.py", "rede_local.py", "painel.py"]
WEB_PC = [a for a in WEB_ARQ if a != "publico.js"]


def empacotar_pc(destino_zip):
    """ASTRAL_para_PC.zip: o servidor local (stdlib), o motor, as telas e o acesso do celular com PIN. Sem o cérebro, sem dados, sem GEP."""
    n = 0
    raiz = "ASTRAL_PC/"
    with zipfile.ZipFile(destino_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for nome in sorted(os.listdir(PKG)):
            cam = os.path.join(PKG, nome)
            if os.path.isfile(cam) and ".antes_" not in nome and nome not in EXCLUI_PY and (nome.endswith(".py") or nome.endswith(".json")):
                z.write(cam, raiz + "astral/" + nome)
                n += 1
        for f in WEB_PC:
            z.write(os.path.join(WEB, f), raiz + "web/" + f)
            n += 1
        z.write(os.path.join(WEB, "index.html"), raiz + "web/index.html")
        for f in ("ASTRAL_PC.py", "ABRIR_ASTRAL.bat", "ABRIR_ASTRAL_CELULAR.bat", "LEIA-ME.txt"):
            z.write(os.path.join(PC, f), raiz + f)
            n += 1
        for f in CEL_ARQ:
            z.write(os.path.join(CELULAR_COMUM, f), raiz + "celular/" + f)
            n += 1
        z.writestr(raiz + "DADOS/LEIA-ME.txt", "Aqui ficam os seus mapas e o historico. Para apagar tudo, feche o programa e apague esta pasta.\n")
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", default=r"E:\PROJETOS\ASTRAL\GITHUB_ASTRAL_CELULAR")
    ap.add_argument("--pyodide", default="https://cdn.jsdelivr.net/pyodide/v0.27.7/full/", help="endereço do Pyodide (pasta com pyodide.js); use uma cópia local para funcionar sem internet")
    ap.add_argument("--versao", default="1")
    a = ap.parse_args()
    saida = os.path.abspath(a.saida)
    if saida.lower().startswith("c:\\") and "ARCH-NEURAL" in saida:
        sys.exit("Não gere dentro da pasta do cérebro. Use o disco E:.")
    if os.path.isdir(saida) and not os.path.exists(os.path.join(saida, MARCA)) and os.listdir(saida):
        sys.exit(f"A pasta {saida} não é de um build anterior e não está vazia. Escolha outra ou esvazie.")
    if os.path.isdir(saida):
        for item in os.listdir(saida):
            if item in (".git",):
                continue                       # preserva o repositório se já existir
            c = os.path.join(saida, item)
            shutil.rmtree(c) if os.path.isdir(c) else os.remove(c)
    os.makedirs(os.path.join(saida, "publico"), exist_ok=True)
    for f in WEB_ARQ:
        shutil.copy2(os.path.join(WEB, f), os.path.join(saida, f))
    cfg = {"pyodide": a.pyodide, "pacote": "publico/astral_pacote.zip", "versao": a.versao}
    html = open(os.path.join(WEB, "index.html"), encoding="utf-8").read()
    html = html.replace('<script src="app.js"></script>', f'<script>window.ASTRAL_CFG={json.dumps(cfg)};</script>\n<script src="publico.js"></script>\n<script src="app.js"></script>', 1)
    html = re.sub(r"<title>.*?</title>", "<title>ASTRAL · Mapa Astral</title>", html, count=1)
    stamp = a.versao + "." + str(int(__import__("time").time()))          # quebra o cache do navegador a cada build (GitHub Pages guarda arquivos por minutos)
    html = re.sub(r'(<(?:script src|link rel="stylesheet" href)="([\w./-]+\.(?:js|css)))"', lambda m: f'{m.group(1)}?v={stamp}"', html)
    cfg["versao"] = stamp
    html = re.sub(r"window\.ASTRAL_CFG=\{.*?\};", "window.ASTRAL_CFG=" + json.dumps(cfg) + ";", html, count=1)
    open(os.path.join(saida, "index.html"), "w", encoding="utf-8").write(html)
    n = empacotar_motor(os.path.join(saida, "publico", "astral_pacote.zip"))
    npc = empacotar_pc(os.path.join(saida, "publico", "ASTRAL_para_PC.zip"))
    open(os.path.join(saida, ".nojekyll"), "w").write("")
    open(os.path.join(saida, MARCA), "w", encoding="utf-8").write("pasta gerada por ferramentas/construir_github.py (pode ser regerada)\n")
    open(os.path.join(saida, "LEIAME.md"), "w", encoding="utf-8").write(LEIAME)
    tam = os.path.getsize(os.path.join(saida, "publico", "astral_pacote.zip"))
    print(f"ok: {saida}\n  {n} arquivos do motor em publico/astral_pacote.zip ({tam // 1024} KB)\n  ASTRAL_para_PC.zip: {npc} arquivos ({os.path.getsize(os.path.join(saida, "publico", "ASTRAL_para_PC.zip")) // 1024} KB)\n  Pyodide: {a.pyodide}")


LEIAME = """# ASTRAL · versão para celular (GitHub Pages)

Mapa astral, cartão, Stories, WhatsApp, linha do tempo, Perguntar ao céu e aulas, **direto no navegador do celular**
(de preferência com o aparelho **deitado**). Não precisa instalar nada.

* Os dados de quem usa (mapas, histórico) ficam **só no navegador dela**. Nada vai para servidor.
* A primeira abertura baixa o motor de cálculo (uns 10 MB) e mostra uma rodinha de carregando; nas próximas é mais rápida.
* O grafo/aprendizado existe por baixo do sistema, mas **não aparece nem se baixa**.
* Botão **💻 Computador**: baixa o programa para rodar no PC (`publico/ASTRAL_para_PC.zip`) e liga o celular ao PC da pessoa
  (QR + PIN novo a cada abertura; os dados mexidos no celular ficam no programa do computador).

## Como publicar
1. Crie um repositório no GitHub e envie **o conteúdo desta pasta** (inclua `.nojekyll`).
2. Em *Settings → Pages*, escolha a branch `main`, pasta `/ (root)`.
3. O endereço sai como `https://SEU-USUARIO.github.io/NOME-DO-REPOSITORIO/`. Abra no celular.

## Como regerar depois de mudar o programa
No PC, na pasta do programa ASTRAL: `python ferramentas\\construir_github.py --saida <esta pasta>`.

Leitura de reflexão: astrologia não é ciência exata.
"""

if __name__ == "__main__":
    main()
