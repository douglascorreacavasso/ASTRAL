# -*- coding: utf-8 -*-
"""ASTRAL para PC · o mesmo programa do celular, rodando NO SEU COMPUTADOR (só precisa do Python 3.9 ou mais novo; nada para instalar).

Uso:
    ABRIR_ASTRAL.bat             abre o programa no navegador deste computador
    ABRIR_ASTRAL_CELULAR.bat     igual, e também deixa o celular entrar pelo wi-fi de casa (QR + PIN novo a cada abertura)

Seus dados (mapas, histórico, aulas) ficam na pasta DADOS ao lado deste arquivo; o que você exporta vai para SAIDA. Nada sai do computador.
O grafo/aprendizado existe por baixo do sistema, mas não aparece. Escrito por Claude (infraestrutura), 06/12/2026."""
# Janela do Windows • infraestrutura Codex, 27/12/2026
def janela_desktop(win):
    """Windows. Reutiliza o cabeçalho do aplicativo, sem título duplicado."""
    import sys
    if sys.platform != 'win32' or not hasattr(win.events, 'before_show'):
        return win

    def comando_janela_v2(action):
        import ctypes as c
        from ctypes import wintypes as w
        u = c.WinDLL('user32')
        h = w.HWND(win.native.Handle.ToInt64())
        if action in ('min', 'max', 'close'):
            cmd = {'min':0xf020,'max':0xf120 if u.IsZoomed(h) else 0xf030,'close':0xf060}
            u.PostMessageW(h, 0x112, cmd[action], 0)
        elif action == 'move':
            u.PostMessageW(h, 0xA1, 2, 0)
        elif win.resizable and not u.IsZoomed(h):
            hit = {'w':10,'e':11,'n':12,'nw':13,'ne':14,'s':15,'sw':16,'se':17}
            if action in hit:
                u.PostMessageW(h, 0xA1, hit[action], 0)

    attached = False
    def attach():
        nonlocal attached
        if attached:
            return
        from System.Drawing import Region
        from System.Drawing.Drawing2D import GraphicsPath
        from System.Windows.Forms import FormWindowState, FormBorderStyle, Screen
        form = win.native
        def resize(*args):
            if form.IsDisposed or form.WindowState == FormWindowState.Minimized:
                return
            w, h = int(form.Width), int(form.Height)
            if min(w, h) < 64:
                return
            if form.WindowState == FormWindowState.Maximized:
                form.Region = None
                return
            r = min(30, round(14 * int(getattr(form, 'DeviceDpi', 96)) / 96))
            shape = GraphicsPath()
            try:
                shape.AddArc(0, 0, 2*r, 2*r, 180, 90)
                shape.AddArc(w-2*r, 0, 2*r, 2*r, 270, 90)
                shape.AddLine(w, r, w, h)
                shape.AddLine(w, h, 0, h)
                shape.CloseFigure()
                form.Region = Region(shape)
            finally:
                shape.Dispose()
        def monitor(*args):
            if form.WindowState == FormWindowState.Normal:
                form.MaximizedBounds = Screen.FromControl(form).WorkingArea
        form.FormBorderStyle = getattr(FormBorderStyle, 'None')
        attached = True
        form.Resize += resize
        form.LocationChanged += monitor
        monitor()
        resize()

    def loaded():
        if not win.evaluate_js(r"""
(() => {
 if (document.getElementById('desktop-controls-v2')) return true;
 const api = window.pywebview?.api;
 if (!api?.comando_janela_v2) return false;
 const send = action => api.comando_janela_v2(action);
 const box = document.createElement('div');
 box.id = 'desktop-controls-v2';
 box.setAttribute('role','group');
 box.setAttribute('aria-label','Janela');
 box.style.cssText='display:flex;align-items:center;gap:4px;position:fixed;right:10px;top:8px;z-index:2147483646;color:#fff;user-select:none';
 const grip=document.createElement('span');
 grip.textContent='⠿';
 grip.title='Arrastar janela';
 grip.style.cssText='cursor:move;font:20px/28px Segoe UI Symbol,sans-serif;padding:0 4px;color:inherit';
 box.append(grip);
 for (const [act,icon,label] of [['min','−','Minimizar'],['max','□','Maximizar ou restaurar'],['close','×','Fechar']]) {
   const b=document.createElement('button');
   b.type='button'; b.title=label; b.setAttribute('aria-label',label);
   b.textContent=icon;
   b.style.cssText='all:initial;box-sizing:border-box;display:grid;place-items:center;width:30px;height:30px;cursor:pointer;font:16px/1 Segoe UI,sans-serif;color:inherit;border:1px solid #8886;border-radius:8px;background:#8882';
   b.onmouseenter=()=>b.style.background=act==='close'?'#c03232':'#8885';
   b.onmouseleave=()=>b.style.background='#8882';
   b.onfocus=()=>b.style.outline='2px solid currentColor';
   b.onblur=()=>b.style.outline='';
   b.onclick=e=>{e.stopPropagation();send(act)};
   box.append(b);
 }
 document.body.append(box);
 let head;
 function sync(){
   const next=document.querySelector('header') || document.querySelector('header,.topbar,.topo,.top,.titulo');
   if(next && next!==head){
     head=next;
     head.style.setProperty('padding-right','148px','important');
     head.style.setProperty('box-sizing','border-box','important');
     if(getComputedStyle(head).display==='flex') head.style.flexWrap='wrap';
   }
   const bounds=head?.getBoundingClientRect();
   box.style.top=(bounds && bounds.top>=-1 && bounds.top<32 ? Math.max(5,bounds.top+(Math.min(62,bounds.height)-30)/2):7)+'px';
   box.style.color=head?getComputedStyle(head).color:'white';
   box.style.background=(!bounds || bounds.bottom<34 || bounds.top>32)?'#202329':'transparent';
   if(box.style.background==='#202329'||box.style.background==='rgb(32, 35, 41)') box.style.color='white';
   box.style.borderRadius='8px';
   box.hidden=!!document.fullscreenElement;
   box.style.display=box.hidden?'none':'flex';
 }
 sync();
 window.addEventListener('resize',sync);
 document.addEventListener('fullscreenchange',sync);
 window.addEventListener('scroll',sync,{passive:true});
 new MutationObserver(()=>{if(!head?.isConnected)sync();if(!box.isConnected)document.body.append(box)}).observe(document.body,{childList:true,subtree:true});
 document.addEventListener('mousedown',e=>{
   if(e.button!==0 || e.target.closest('button,input,textarea,a,select,[role=button],[onclick],[contenteditable],label,canvas,svg,.chip,[data-action]'))return;
   if(e.target===grip || e.target===head || (head?.contains(e.target)&&e.target.matches('h1,h2,.brand,.marca,strong,small'))){
     e.preventDefault();send(e.detail===2?'max':'move');
   }
 });
 for(const [edge,style] of Object.entries({n:'top:0;left:6px;right:6px;height:4px',s:'bottom:0;left:6px;right:6px;height:4px',w:'left:0;top:6px;bottom:6px;width:4px',e:'right:0;top:6px;bottom:6px;width:4px',sw:'left:0;bottom:0',se:'right:0;bottom:0',nw:'left:0;top:0',ne:'right:0;top:0'})){
   const el=document.createElement('div');
   el.style.cssText='position:fixed;z-index:2147483647;cursor:'+edge+'-resize;'+style+(edge.length===2?';width:9px;height:9px':'');
   el.onmousedown=e=>{if(!e.button){e.preventDefault();send(edge)}};
   document.body.append(el);
 }
 return true;
})()

"""):
            return
        from System import Action
        win.native.Invoke(Action(attach))

    win.expose(comando_janela_v2)
    win.events.loaded += loaded
    return win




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
