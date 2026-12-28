# -*- coding: utf-8 -*-
"""ASTRAL para PC · o mesmo programa do celular, rodando NO SEU COMPUTADOR (só precisa do Python 3.9 ou mais novo; nada para instalar).

Uso:
    ABRIR_ASTRAL.bat             abre o programa no navegador deste computador
    ABRIR_ASTRAL_CELULAR.bat     igual, e também deixa o celular entrar pelo wi-fi de casa (QR + PIN novo a cada abertura)

Seus dados (mapas, histórico, aulas) ficam na pasta DADOS ao lado deste arquivo; o que você exporta vai para SAIDA. Nada sai do computador.
O grafo/aprendizado existe por baixo do sistema, mas não aparece. Escrito por Claude (infraestrutura), 06/12/2026."""

import sys
from native_shell import criar_janela, ControlesJanela

import json
import mimetypes
import os
import sys
import threading
import logging
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

AQUI = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(AQUI, "web")
BASE_DADOS = os.environ.get("ASTRAL_BASE_DADOS", os.path.join(os.path.expanduser("~"), ".astral"))
DADOS = os.environ.get("ASTRAL_DADOS", os.path.join(BASE_DADOS, "DADOS"))
SAIDA = os.environ.get("ASTRAL_SAIDA", os.path.join(BASE_DADOS, "SAIDA"))
CEL = os.path.join(AQUI, "celular")
PORTA = int(os.environ.get("ASTRAL_PORTA", "47873"))
sys.path.insert(0, AQUI)
mimetypes.add_type("application/manifest+json", ".json")

from astral import api_web  # noqa: E402

QA_ROOT = None
if "--native-qa" in sys.argv:
    i=sys.argv.index("--native-qa")
    if i+1>=len(sys.argv):raise SystemExit("Missing isolated QA directory")
    QA_ROOT=Path(sys.argv[i+1]).resolve()
    marker=QA_ROOT/"synthetic-only.txt"
    if (not marker.is_file() or marker.read_text(encoding="utf-8").strip()!="SYNTHETIC_ONLY" or
        not all(Path(x).resolve().is_relative_to(QA_ROOT) for x in (BASE_DADOS,DADOS,SAIDA))):
        raise SystemExit("QA requires an explicitly isolated synthetic profile")
api_web.criar(DADOS, SAIDA)
api_web._A.cain_base = BASE_DADOS
TRAVA = threading.Lock()          # o motor faz uma conta por vez (os dados são arquivos)
SO_NO_PC = {"celular_info", "celular_revogar", "cain_study"}
CONNECT = None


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
        if not getattr(self, "acesso_remoto", False):
            host = self.headers.get("Host", "")
            if host not in (f"127.0.0.1:{PORTA}", f"localhost:{PORTA}") or self.headers.get("Origin") != "http://" + host:
                return self._enviar(403, json.dumps({"erro": "Origem local não autorizada."}))
        if not self.path.startswith("/api/astral/"):
            return self._enviar(404, json.dumps({"erro": "rota desconhecida"}))
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            return self._enviar(400, json.dumps({"erro": "Tamanho inválido."}))
        if n < 0 or n > 4 * 1024 * 1024:
            return self._enviar(413, json.dumps({"erro": "Tamanho de requisição não permitido."}))
        corpo = self.rfile.read(n).decode("utf-8", "replace") if n else "{}"
        try:
            ac = json.loads(corpo).get("acao")
        except Exception:
            ac = None
        if ac in SO_NO_PC:
            if getattr(self, "acesso_remoto", False) or self.client_address[0] not in ("127.0.0.1", "::1"):
                return self._enviar(403, json.dumps({"erro": "Esta ação fica no PC."}))
            if ac == "cain_study":
                try:
                    from astral.cain_study import dispatch
                    d=json.loads(corpo);pid=d.get("pessoa")
                    if not isinstance(pid,str) or not any(p.get("id")==pid for p in api_web._A.pessoas()):
                        raise ValueError("Abra um perfil antes de criar a rota.")
                    with TRAVA: result=dispatch(BASE_DADOS,pid,d)
                    return self._enviar(200,json.dumps(result,ensure_ascii=False))
                except Exception as e:
                    return self._enviar(400,json.dumps({"erro":str(e)[:200]},ensure_ascii=False))
            if ac == "celular_revogar":
                if CONNECT:
                    CONNECT["servidor"].RequestHandlerClass.revogar_todas()
                return self._enviar(200, json.dumps({"ok": True}))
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
    global CONNECT
    ThreadingHTTPServer.daemon_threads = True
    try:
        srv = ThreadingHTTPServer(("127.0.0.1", PORTA), Pedido)
    except OSError:
        raise RuntimeError(f"Porta {PORTA} ocupada. Se o ASTRAL estiver aberto, use a janela existente; caso contrário feche o processo conflitante.")
    if "--celular" in sys.argv:
        sys.path.insert(0, CEL)
        import celular as CE
        CONNECT = CE.ligar(srv, "ASTRAL", DADOS, PORTA)
        print("Abra a Ajuda do ASTRAL (ou olhe o endereço e o PIN acima) e aponte a câmera do celular para o QR. O PIN muda toda vez que o programa abre.")
    if "--sem-navegador" in sys.argv:
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            srv.server_close()
        return 0
    serve_thread=None
    try:
        import webview
        if sys.platform == "win32":
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("ASTRAL.Desktop")
        serve_thread=threading.Thread(target=srv.serve_forever, daemon=True);serve_thread.start()
        window,_window_ui=criar_janela(webview,f"http://127.0.0.1:{PORTA}/")
        perfil = os.path.join(BASE_DADOS, "webview")
        Path(perfil).mkdir(parents=True, exist_ok=True)
        qa_result={};qa_done=threading.Event()
        def qa_run():
            from native_shell_qa import run
            try:qa_result['ok']=run(window,_window_ui,QA_ROOT)
            finally:qa_done.set()
        webview.start(qa_run if QA_ROOT else None, gui='edgechromium' if sys.platform=='win32' else None, icon=os.path.join(WEB, "astral.ico" if sys.platform == "win32" else "icon-512.png"), private_mode=False, storage_path=perfil)
        if QA_ROOT and (not qa_done.wait(5) or not qa_result.get('ok')):return 1
    finally:
        if CONNECT:
            CONNECT["servidor"].shutdown()
            CONNECT["servidor"].server_close()
        if serve_thread is not None and serve_thread.is_alive():
            srv.shutdown();serve_thread.join(timeout=3)
        srv.server_close()
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        Path(BASE_DADOS).mkdir(parents=True, exist_ok=True)
        logging.basicConfig(filename=os.path.join(BASE_DADOS, "desktop-error.log"), level=logging.ERROR)
        logging.exception("Falha ao abrir ASTRAL")
        if sys.platform == "win32":
            import ctypes
            ctypes.windll.user32.MessageBoxW(0, str(exc), "ASTRAL — erro", 0x10)
        else:
            print(str(exc), file=sys.stderr)
        sys.exit(1)
