# -*- coding: utf-8 -*-
"""ASTRAL para PC · o mesmo programa do celular, rodando NO SEU COMPUTADOR (só precisa do Python 3.9 ou mais novo; nada para instalar).

Uso:
    ABRIR_ASTRAL.bat             abre o programa no navegador deste computador
    ABRIR_ASTRAL_CELULAR.bat     igual, e também deixa o celular entrar pelo wi-fi de casa (QR + PIN novo a cada abertura)

Seus dados (mapas, histórico, aulas) ficam na pasta DADOS ao lado deste arquivo; o que você exporta vai para SAIDA. Nada sai do computador.
O grafo/aprendizado existe por baixo do sistema, mas não aparece. Escrito por Claude (infraestrutura), 06/12/2026."""
# Janela do Windows • infraestrutura Codex, 27/12/2026
"""Moldura Windows para a janela principal. Mantém cliente, eventos e menu do sistema."""
def janela_desktop(app):
    import sys
    if sys.platform != "win32":
        return app
    if hasattr(app, "winfo_id"):
        def attach():
            import ctypes as c
            root = c.windll.user32.GetAncestor(app.winfo_id(), 2)
            if root:
                _moldura_windows(root, app)
        app.bind("<Map>", lambda e: attach() if e.widget is app else None, add="+")
        app.after(60, attach)
    elif hasattr(app.events, "before_show"):
        def attach():
            if hasattr(app.native, "Handle"):
                _moldura_windows(int(app.native.Handle.ToInt64()), app)
        app.events.before_show += attach
    return app


def _moldura_windows(hwnd, owner):
    import ctypes as c
    from ctypes import wintypes as w
    import logging
    if getattr(owner, "_desktop_frame_hwnd", None) == hwnd:
        return
    u, g, cc = (c.WinDLL(x) for x in ("user32", "gdi32", "comctl32"))
    ptr, num, uint, rect = c.c_void_p, c.c_ssize_t, c.c_size_t, w.RECT
    callback = c.WINFUNCTYPE(num, ptr, w.UINT, uint, num, uint, uint)
    def api(lib, name, out, *types):
        fn = getattr(lib, name)
        fn.restype, fn.argtypes = out, types
        return fn
    forward = api(cc, "DefSubclassProc", num, ptr, w.UINT, uint, num)
    install = api(cc, "SetWindowSubclass", w.BOOL, ptr, callback, uint, uint)
    remove = api(cc, "RemoveWindowSubclass", w.BOOL, ptr, callback, uint)
    region = api(u, "SetWindowRgn", c.c_int, ptr, ptr, w.BOOL)
    rounded = api(g, "CreateRoundRectRgn", ptr, *([c.c_int] * 6))
    box = api(g, "CreateRectRgn", ptr, *([c.c_int] * 4))
    union = api(g, "CombineRgn", c.c_int, ptr, ptr, ptr, c.c_int)
    delete = api(g, "DeleteObject", w.BOOL, ptr)
    zoom = api(u, "IsZoomed", w.BOOL, ptr)
    iconic = api(u, "IsIconic", w.BOOL, ptr)
    bounds = api(u, "GetWindowRect", w.BOOL, ptr, c.POINTER(rect))
    dc_for = api(u, "GetWindowDC", ptr, ptr)
    release = api(u, "ReleaseDC", c.c_int, ptr, ptr)
    paint = api(u, "FillRect", c.c_int, ptr, c.POINTER(rect), ptr)
    brush = api(g, "CreateSolidBrush", ptr, w.DWORD)
    font = api(g, "GetStockObject", ptr, c.c_int)
    select = api(g, "SelectObject", ptr, ptr, ptr)
    text = api(u, "DrawTextW", c.c_int, ptr, w.LPCWSTR, c.c_int, c.POINTER(rect), w.UINT)
    color = api(g, "SetTextColor", w.DWORD, ptr, w.DWORD)
    mode = api(g, "SetBkMode", c.c_int, ptr, c.c_int)
    title = api(u, "GetWindowTextW", c.c_int, ptr, w.LPWSTR, c.c_int)
    post = api(u, "PostMessageW", w.BOOL, ptr, w.UINT, uint, num)
    style = api(u, "GetWindowLongW", w.LONG, ptr, c.c_int)
    position = api(u, "SetWindowPos", w.BOOL, ptr, ptr, *([c.c_int] * 5))
    dpi = api(u, "GetDpiForWindow", w.UINT, ptr) if hasattr(u, "GetDpiForWindow") else lambda h: 96
    adjust = api(u, "AdjustWindowRectExForDpi", w.BOOL, c.POINTER(rect), w.DWORD, w.BOOL, w.DWORD, w.UINT) if hasattr(u, "AdjustWindowRectExForDpi") else None
    classic = api(u, "AdjustWindowRectEx", w.BOOL, c.POINTER(rect), w.DWORD, w.BOOL, w.DWORD)
    last = None

    def frame(h, msg, wp, lp, ident, data):
        nonlocal last
        try:
            if msg == 0x82:  # WM_NCDESTROY
                remove(h, proc, ident)
            elif msg in (0x83, 5, 0x85, 0x86, 0x84, 0xa1, 0xae, 0xaf):
                flags = style(h, -16)
                if flags & 0xc00000 != 0xc00000 or iconic(h) or u.GetMenu(w.HWND(h)):
                    return forward(h, msg, wp, lp)
                scale = (dpi(h) or 96) / 96
                full = bool(zoom(h))
                edge = round((8 if full else 3) * scale)
                bar, button, radius = round(27*scale), round(42*scale), round(14*scale)
                # Preserve native client margins. WinForms uses these to recover RestoreBounds.
                if not full:
                    margins = rect()
                    args = (c.byref(margins), flags, False, style(h, -20))
                    valid = adjust(*args, dpi(h) or 96) if adjust else classic(*args)
                    if valid and margins.right > 0 and -margins.top > margins.right:
                        edge = margins.right
                        bar = -margins.top - edge
                if msg == 0x83 and lp:  # WM_NCCALCSIZE
                    r = c.cast(lp, c.POINTER(rect)).contents
                    r.left += edge
                    r.right -= edge
                    r.top += edge + bar
                    r.bottom -= edge
                    return 0
                r = rect()
                bounds(h, c.byref(r))
                width, height = r.right-r.left, r.bottom-r.top
                if msg == 5 and width > 60 and height > 60:
                    key = (width, height, full, radius)
                    if last != key:
                        last = key
                        if full:
                            region(h, None, True)
                        else:
                            top = rounded(0, 0, width+1, height+1, radius*2, radius*2)
                            bottom = box(0, radius, width, height)
                            if top and bottom and union(top, top, bottom, 2) and region(h, top, True):
                                top = None  # Windows owns the region after success.
                            if top:
                                delete(top)
                            if bottom:
                                delete(bottom)
                elif msg in (0x85, 0x86, 0xae, 0xaf):
                    dc = dc_for(h)
                    if dc:
                        bg = brush(0x261a10)
                        old = select(dc, font(17))
                        try:
                            for band in ((0,0,width,edge+bar),(0,edge+bar,edge,height),
                                         (width-edge,edge+bar,width,height),(edge,height-edge,width-edge,height)):
                                paint(dc, c.byref(rect(*band)), bg)
                            mode(dc, 1)
                            color(dc, 0xefe5da)
                            caption = c.create_unicode_buffer(300)
                            title(h, caption, len(caption))
                            right = width-edge
                            text(dc, caption.value, -1, c.byref(rect(radius,edge,right-3*button,edge+bar)), 0x8824)
                            for i, label in enumerate(("×", "❐" if full else "□", "–")):
                                x = right-(i+1)*button
                                text(dc, label, -1, c.byref(rect(x,edge,x+button,edge+bar)), 0x25)
                        finally:
                            select(dc, old)
                            delete(bg)
                            release(h, dc)
                    return 1 if msg == 0x86 else 0
                elif msg == 0x84:  # WM_NCHITTEST
                    x, y = c.c_short(lp).value-r.left, c.c_short(lp >> 16).value-r.top
                    if not full and flags & 0x40000:
                        side = -1 if x < edge else 1 if x >= width-edge else 0
                        if y < edge:
                            return 13 if side < 0 else 14 if side > 0 else 12
                        if y >= height-edge:
                            return 16 if side < 0 else 17 if side > 0 else 15
                        if side:
                            return 10 if side < 0 else 11
                    if y < edge + bar:
                        slot = (width-edge-1-x) // button
                        if slot == 0:
                            return 20
                        if slot == 1 and flags & 0x10000:
                            return 9
                        if slot == 2 and flags & 0x20000:
                            return 8
                        return 2
                    return 1
                elif msg == 0xa1 and wp in (8,9,20):
                    post(h, 0x112, {8:0xf020, 9:0xf120 if full else 0xf030, 20:0xf060}[wp], 0)
                    return 0
        except Exception:
            logging.exception("Falha na moldura da janela")
        return forward(h, msg, wp, lp)

    proc = callback(frame)
    if install(hwnd, proc, 311, 0):
        owner._desktop_frame_ref = proc
        owner._desktop_frame_hwnd = hwnd
        position(hwnd, None, 0, 0, 0, 0, 0x37)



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
BASE_DADOS = os.path.join(os.path.expanduser("~"), ".astral")
DADOS = os.environ.get("ASTRAL_DADOS", os.path.join(BASE_DADOS, "DADOS"))
SAIDA = os.environ.get("ASTRAL_SAIDA", os.path.join(BASE_DADOS, "SAIDA"))
CEL = os.path.join(AQUI, "celular")
PORTA = int(os.environ.get("ASTRAL_PORTA", "47873"))
sys.path.insert(0, AQUI)
mimetypes.add_type("application/manifest+json", ".json")

from astral import api_web  # noqa: E402

api_web.criar(DADOS, SAIDA)
TRAVA = threading.Lock()          # o motor faz uma conta por vez (os dados são arquivos)
SO_NO_PC = {"celular_info", "celular_revogar"}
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
    try:
        import webview
        if sys.platform == "win32":
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("ASTRAL.Desktop")
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        window = janela_desktop(webview.create_window("ASTRAL", f"http://127.0.0.1:{PORTA}/", width=1200, height=820, min_size=(420, 420)))
        perfil = os.path.join(BASE_DADOS, "webview")
        Path(perfil).mkdir(parents=True, exist_ok=True)
        webview.start(icon=os.path.join(WEB, "icon-512.png"), private_mode=False, storage_path=perfil)
    finally:
        if CONNECT:
            CONNECT["servidor"].shutdown()
            CONNECT["servidor"].server_close()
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
