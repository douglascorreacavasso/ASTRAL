# -*- coding: utf-8 -*-
"""ASTRAL para PC · o mesmo programa do celular, rodando NO SEU COMPUTADOR (só precisa do Python 3.9 ou mais novo; nada para instalar).

Uso:
    ABRIR_ASTRAL.bat             abre o programa no navegador deste computador
    ABRIR_ASTRAL_CELULAR.bat     igual, e também deixa o celular entrar pelo wi-fi de casa (QR + PIN novo a cada abertura)

Seus dados (mapas, histórico, aulas) ficam na pasta DADOS ao lado deste arquivo; o que você exporta vai para SAIDA. Nada sai do computador.
O grafo/aprendizado existe por baixo do sistema, mas não aparece. Escrito por Claude (infraestrutura), 06/12/2026."""
import json
import mimetypes
import os
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

AQUI = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(AQUI, "web")
DADOS = os.path.join(AQUI, "DADOS")
SAIDA = os.path.join(AQUI, "SAIDA")
CEL = os.path.join(AQUI, "celular")
PORTA = int(os.environ.get("ASTRAL_PORTA", "47873"))
sys.path.insert(0, AQUI)
mimetypes.add_type("application/manifest+json", ".json")

from astral import api_web  # noqa: E402

api_web.criar(DADOS, SAIDA)
TRAVA = threading.Lock()          # o motor faz uma conta por vez (os dados são arquivos)
SO_NO_PC = {"celular_info"}


class Pedido(BaseHTTPRequestHandler):
    server_version = "ASTRAL-PC"

    def log_message(self, *a):
        pass

    def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
        b = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        caminho = self.path.split("?")[0].split("#")[0]
        if caminho in ("", "/"):
            caminho = "/index.html"
        arq = os.path.normpath(os.path.join(WEB, caminho.lstrip("/").replace("/", os.sep)))
        if not arq.startswith(WEB + os.sep) or not os.path.isfile(arq):
            return self._enviar(404, json.dumps({"erro": "não achei"}))
        tipo = mimetypes.guess_type(arq)[0] or "application/octet-stream"
        if tipo.startswith("text/") or tipo in ("application/javascript", "application/json"):
            tipo += "; charset=utf-8"
        with open(arq, "rb") as f:
            self._enviar(200, f.read(), tipo)

    def do_POST(self):
        if not self.path.startswith("/api/astral/"):
            return self._enviar(404, json.dumps({"erro": "rota desconhecida"}))
        try:
            n = min(int(self.headers.get("Content-Length") or 0), 4 * 1024 * 1024)
        except ValueError:
            n = 0
        corpo = self.rfile.read(n).decode("utf-8", "replace") if n else "{}"
        try:
            ac = json.loads(corpo).get("acao")
        except Exception:
            ac = None
        if ac in SO_NO_PC:
            if self.client_address[0] not in ("127.0.0.1", "::1"):
                return self._enviar(403, json.dumps({"erro": "Esta ação fica no PC."}))
            try:
                sys.path.insert(0, CEL)
                import painel
                return self._enviar(200, json.dumps(painel.info(DADOS, PORTA), ensure_ascii=False))
            except Exception as e:
                return self._enviar(500, json.dumps({"erro": "painel do celular indisponível: " + str(e)}))
        with TRAVA:
            r = json.loads(api_web.chamar(self.path.split("?")[0], corpo))
        if "erro" in r:
            return self._enviar(400, json.dumps(r, ensure_ascii=False))
        self._enviar(200, json.dumps(r["ok"], ensure_ascii=False))


def main():
    ThreadingHTTPServer.daemon_threads = True
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", PORTA), Pedido)
    except OSError:
        print(f"A porta {PORTA} já está em uso: o ASTRAL provavelmente já está aberto. Abrindo a janela dele.")
        webbrowser.open(f"http://127.0.0.1:{PORTA}/")
        return 0
    if "--celular" in sys.argv:
        sys.path.insert(0, CEL)
        import celular as CE
        CE.ligar(srv, "ASTRAL", DADOS, PORTA)
        print("Abra a Ajuda do ASTRAL (ou olhe o endereço e o PIN acima) e aponte a câmera do celular para o QR. O PIN muda toda vez que o programa abre.")
    print(f"ASTRAL aberto em http://127.0.0.1:{PORTA}/  (deixe esta janela aberta; feche para sair)", flush=True)
    if "--sem-navegador" not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(f"http://127.0.0.1:{PORTA}/")).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
