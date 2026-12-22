"""Smoke desktop real; material de calendário, perfil fictício e dados descartados."""
import json
import os
from pathlib import Path
from shutil import which
import socket
import subprocess
import sys
import tempfile
import time
from urllib.request import urlopen
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as tmp:
    data = Path(tmp) / "data"
    data.mkdir()
    (data / "pessoas.json").write_text(json.dumps([{
        "id":"fixture","nome":"Exemplo ficticio","data":"2000-01-01","hora":"12:00",
        "lat":0.0,"lon":0.0,"cidade":"","fuso":0
    }]))
    with socket.socket() as s:
        s.bind(("127.0.0.1",0))
        port = s.getsockname()[1]
    env = dict(os.environ, ASTRAL_PORTA=str(port), ASTRAL_DADOS=str(data), ASTRAL_SAIDA=str(Path(tmp)/"out"))
    with subprocess.Popen([sys.executable,str(root/"ASTRAL_PC/ASTRAL_PC.py"),"--sem-navegador"],env=env) as proc:
        try:
            uri = f"http://127.0.0.1:{port}/"
            for i in range(60):
                try:
                    with urlopen(uri,timeout=1): break
                except OSError: time.sleep(.1)
            with sync_playwright() as pw:
                browser=pw.chromium.launch(executable_path=which("chromium"),args=["--no-sandbox"])
                p=browser.new_page()
                p.goto(uri)
                p.evaluate("localStorage.setItem('astral_modo','profissional')")
                p.reload()
                p.evaluate("aba('aulas')")
                box=p.locator("#estudo-ordem")
                box.wait_for()
                status=box.get_by_role("status")
                assert status.inner_text().startswith("Tempo")
                box.get_by_role("button",name="Priorizar Posição aparente do Sol").click()
                assert status.inner_text().startswith("Posição")
                p.reload()
                p.evaluate("aba('aulas')")
                box.wait_for()
                assert status.inner_text().startswith("Posição")
                box.get_by_role("button",name="Limpar preferências").click()
                assert status.inner_text().startswith("Tempo")
                box.get_by_role("button",name="Abrir Tempo universal e dia juliano").click()
                p.get_by_text("1. Da hora do relógio para o Tempo Universal (UT)",exact=True).wait_for()
                assert not (data/"aulas.json").exists()
                browser.close()
        finally:
            proc.terminate()
print("Chromium/HTTP: ordem original, voto, retenção após reload, limpar e abrir aula nativa confirmados. Sem gravação em aulas.json.")
