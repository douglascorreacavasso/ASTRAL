# -*- coding: utf-8 -*-
"""ASTRAL para PC · o mesmo programa do celular, rodando NO SEU COMPUTADOR (só precisa do Python 3.9 ou mais novo; nada para instalar).

Uso:
    ABRIR_ASTRAL.bat             abre o programa no navegador deste computador
    ABRIR_ASTRAL_CELULAR.bat     igual, e também deixa o celular entrar pelo wi-fi de casa (QR + PIN novo a cada abertura)

Seus dados (mapas, histórico, aulas) ficam na pasta DADOS ao lado deste arquivo; o que você exporta vai para SAIDA. Nada sai do computador.
O grafo/aprendizado existe por baixo do sistema, mas não aparece. Escrito por Claude (infraestrutura), 06/12/2026."""

import sys
"""Generic rounded frameless WebView2 shell. No application capabilities exposed."""
from ctypes import windll, wintypes, POINTER, byref, c_int
import ctypes, threading, os

JS=r"""
(() => {
  if (document.getElementById('native-window-controls-style')) return;
  const style=document.createElement('style');style.id='native-window-controls-style';
  style.textContent=`
    #native-window-controls{display:flex;align-items:center;gap:5px;flex:0 0 auto;margin-left:8px;position:relative;z-index:2147483645}
    #native-window-controls button,#native-window-controls .window-drag{width:30px;height:30px;display:grid;place-items:center;color:inherit;
      background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.18);border-radius:8px;font:17px/1 Segoe UI,sans-serif;cursor:pointer;padding:0}
    #native-window-controls button:hover{background:rgba(255,255,255,.17)}
    #native-window-controls button:focus-visible,#native-window-resize:focus-visible{outline:2px solid #93c4cf;outline-offset:2px}
    #native-window-controls .window-close:hover{background:#a53b43}
    #native-window-controls .window-drag{cursor:move;user-select:none;font-size:18px}
    #native-window-controls.window-fallback{position:fixed;right:10px;top:8px;margin:0;color:#e9ebf2;background:#1b1e2a;border-radius:10px;padding:4px}
    #native-window-resize{position:fixed;right:0;bottom:0;width:18px;height:18px;background:transparent;border:0;z-index:2147483645;
      color:rgba(255,255,255,.45);cursor:nwse-resize;line-height:18px;font-size:15px;padding:0}
  `;
  document.head.appendChild(style);
  const api=()=>window.pywebview?.api;
  const group=document.createElement('div');
  group.id='native-window-controls';group.setAttribute('role','group');group.setAttribute('aria-label','Controles da janela');
  const drag=document.createElement('div');drag.className='window-drag pywebview-drag-region';drag.title='Arrastar janela';drag.textContent='⠿';drag.setAttribute('aria-hidden','true');group.appendChild(drag);
  const controls=[['window-minimize','−','Minimizar',()=>api()?.minimizar()],['window-maximize','□','Maximizar ou restaurar',()=>api()?.maximizar()],['window-close','×','Fechar',()=>api()?.fechar()]];
  for(const [id,text,name,fn] of controls){let b=document.createElement('button');b.id=id;b.className=id;b.type='button';b.title=name;b.setAttribute('aria-label',name);b.textContent=text;b.addEventListener('click',fn);group.appendChild(b)}
  let moveStart=null; drag.addEventListener('pointerdown',e=>{if(e.button!==0)return;moveStart=[e.screenX,e.screenY];try{drag.setPointerCapture(e.pointerId)}catch(_){};e.preventDefault()}); drag.addEventListener('pointerup',e=>{if(!moveStart)return;const [x,y]=moveStart;moveStart=null;api()?.mover(Math.round(e.screenX-x),Math.round(e.screenY-y))});drag.addEventListener('pointercancel',()=>moveStart=null); drag.addEventListener('dblclick',()=>api()?.maximizar());
  function place(){let h=document.querySelector('header');let shown=h && h.getClientRects().length>0;let dest=shown?h:document.body;if(group.parentNode!==dest)dest.appendChild(group);group.classList.toggle('window-fallback',!shown)}
  place();
  const observer=new MutationObserver(place);observer.observe(document.body,{subtree:true,childList:true,attributes:true,attributeFilter:['class','style']});
  const grip=document.createElement('button');grip.id='native-window-resize';grip.type='button';grip.title='Redimensionar janela; Ctrl+Alt+setas';grip.setAttribute('aria-label','Redimensionar janela, Ctrl Alt setas');grip.textContent='◢';document.body.appendChild(grip);
  let start=null;
  grip.addEventListener('pointerdown',e=>{if(e.button!==0)return;start=[e.screenX,e.screenY];grip.setPointerCapture(e.pointerId);e.preventDefault()});
  grip.addEventListener('pointerup',e=>{if(!start)return;const [x,y]=start;start=null;api()?.redimensionar(Math.round(e.screenX-x),Math.round(e.screenY-y));});
  grip.addEventListener('pointercancel',()=>start=null);
  window.addEventListener('keydown',e=>{if(!e.ctrlKey||!e.altKey)return;const move={ArrowLeft:[-32,0],ArrowRight:[32,0],ArrowUp:[0,-32],ArrowDown:[0,32]}[e.key];if(move){e.preventDefault();api()?.redimensionar(...move)}});
  window.nativeWindowState=state=>{const b=document.getElementById('window-maximize');b.textContent=state?'❐':'□';b.title=state?'Restaurar':'Maximizar';b.setAttribute('aria-label',b.title);grip.hidden=!!state};
})();
"""

class ControlesJanela:
    def __init__(self):
        self._window=None
    def _bind(self,window):
        self._window=window
        window.events.before_show += self._round
        window.events.loaded += self._inject
        window.events.resized += self._round
        window.events.maximized += self._update
        window.events.restored += self._update
    def _hwnd(self):
        return wintypes.HWND(int(self._window.native.Handle.ToInt64()))
    def _max(self):
        if os.name!='nt':return False
        return bool(windll.user32.IsZoomed(self._hwnd()))
    def _round(self,*_):
        if os.name!='nt' or not self._window:return False
        try:
            h=self._hwnd();r=wintypes.RECT()
            if not windll.user32.GetWindowRect(h,byref(r)):return False
            user=windll.user32;g=windll.gdi32
            user.SetWindowRgn.argtypes=(wintypes.HWND,wintypes.HRGN,wintypes.BOOL)
            if self._max():return bool(user.SetWindowRgn(h,None,True))
            g.CreateRoundRectRgn.argtypes=(c_int,c_int,c_int,c_int,c_int,c_int);g.CreateRoundRectRgn.restype=wintypes.HRGN
            g.DeleteObject.argtypes=(wintypes.HGDIOBJ,)
            try:dpi=user.GetDpiForWindow(h)
            except Exception:dpi=96
            rad=max(12,round(22*dpi/96))
            region=g.CreateRoundRectRgn(0,0,r.right-r.left+1,r.bottom-r.top+1,rad,rad)
            if not user.SetWindowRgn(h,region,True):g.DeleteObject(region);return False
            return True
        except Exception:return False
    def _update(self,*_):
        self._round()
        try:self._window.evaluate_js("window.nativeWindowState?.("+("true" if self._max() else "false")+")")
        except Exception:pass
    def _inject(self,*_):
        try:self._window.evaluate_js(JS);self._update()
        except Exception:pass
    def mover(self,dx,dy):
        if self._max() or type(dx) is not int or type(dy) is not int or abs(dx)>2000 or abs(dy)>2000:return False
        self._window.move(self._window.x+dx,self._window.y+dy)
        return True
    def minimizar(self):
        self._window.minimize()
    def maximizar(self):
        if self._max():self._window.restore()
        else:self._window.maximize()
    def fechar(self):
        # Only the host window; no program, hardware, or filesystem commands.
        threading.Timer(.1,self._window.destroy).start()
    def redimensionar(self,dx,dy):
        if self._max() or type(dx) is not int or type(dy) is not int:return False
        if abs(dx)>1500 or abs(dy)>1500:return False
        self._window.resize(max(420,self._window.width+dx),max(420,self._window.height+dy))
        return True

if len(sys.argv)==3 and sys.argv[1]=="--ui-shell-test":
    """Real synthetic WebView2 title integration test. No productive app imported."""
    
    import webview,time,json
    from pathlib import Path
    from ctypes import *
    ROOT=Path(sys.argv[2]).resolve();result={}
    html='<html><head><style>body{margin:0;background:#1b1e2a;color:#e9ebf2;font:16px Segoe UI}header{display:flex;align-items:center;gap:14px;min-height:60px;padding:8px 16px;background:#131927}header .dir{margin-left:auto}#content{padding:20px}button{font:inherit}</style></head><body><header ><b>ASTRAL • teste genérico</b><span>Janela de avaliação</span><div class="dir"><button id="local">Exemplo local</button></div></header><main id="content"><h2>Conteúdo sintético</h2><p>Sem funções do programa.</p></main></body></html>'
    api=ControlesJanela();win=webview.create_window('QA - janela integrada',html=html,frameless=True,easy_drag=False,width=1100,height=720,x=-1300,y=0,min_size=(420,420),js_api=api,background_color='#101a24');api._bind(win)
    def await_(fn,secs=5):
        for _ in range(int(secs*10)):
            try:
                if fn():return True
            except Exception:pass
            time.sleep(.1)
        return False
    u=windll.user32;g=windll.gdi32
    u.GetWindowLongW.argtypes=(wintypes.HWND,c_int);u.GetWindowLongW.restype=c_long
    u.GetWindowRgn.argtypes=(wintypes.HWND,wintypes.HRGN);u.GetWindowRgn.restype=c_int
    g.CreateRectRgn.argtypes=(c_int,c_int,c_int,c_int);g.CreateRectRgn.restype=wintypes.HRGN
    g.PtInRegion.argtypes=(wintypes.HRGN,c_int,c_int);g.DeleteObject.argtypes=(wintypes.HGDIOBJ,)
    def rounded():
        h=api._hwnd();r=g.CreateRectRgn(0,0,0,0);c=u.GetWindowRgn(h,r);valid=c>0 and not g.PtInRegion(r,0,0) and g.PtInRegion(r,20,20);g.DeleteObject(r);return bool(valid)
    def state():
        return str(win.native.WindowState)
    def shot(name):
        hwnd=api._hwnd();r=wintypes.RECT();assert u.GetWindowRect(hwnd,byref(r));w,h=r.right-r.left,r.bottom-r.top
        u.GetWindowDC.argtypes=(wintypes.HWND,);u.GetWindowDC.restype=wintypes.HDC;u.ReleaseDC.argtypes=(wintypes.HWND,wintypes.HDC);u.PrintWindow.argtypes=(wintypes.HWND,wintypes.HDC,wintypes.UINT)
        g.CreateCompatibleDC.argtypes=(wintypes.HDC,);g.CreateCompatibleDC.restype=wintypes.HDC;g.CreateCompatibleBitmap.argtypes=(wintypes.HDC,c_int,c_int);g.CreateCompatibleBitmap.restype=wintypes.HBITMAP
        g.SelectObject.argtypes=(wintypes.HDC,wintypes.HGDIOBJ);g.SelectObject.restype=wintypes.HGDIOBJ;g.DeleteDC.argtypes=(wintypes.HDC,);g.GetDIBits.argtypes=(wintypes.HDC,wintypes.HBITMAP,wintypes.UINT,wintypes.UINT,c_void_p,c_void_p,wintypes.UINT)
        dc=u.GetWindowDC(hwnd);mem=g.CreateCompatibleDC(dc);bmp=g.CreateCompatibleBitmap(dc,w,h);old=g.SelectObject(mem,bmp);ok=u.PrintWindow(hwnd,mem,2);g.SelectObject(mem,old)
        import struct
        b=struct.pack('<IiiHHIIiiII',40,w,-h,1,32,0,w*h*4,0,0,0,0);hdr=create_string_buffer(b);buf=create_string_buffer(w*h*4);n=g.GetDIBits(mem,bmp,0,h,buf,hdr,0)
        g.DeleteObject(bmp);g.DeleteDC(mem);u.ReleaseDC(hwnd,dc);assert n==h and ok
        raw=buf.raw;(ROOT/name).write_bytes(struct.pack('<2sIHHI',b'BM',54+len(raw),0,0,54)+b+raw)
        return True
    def setup():
        try:
            ready=await_(lambda:win.evaluate_js("!!document.getElementById('native-window-controls') && !!window.pywebview?.api"))
            result['injected']=ready;assert ready
            result['single_header']=win.evaluate_js("document.querySelectorAll('header').length===1 && document.querySelectorAll('#native-window-controls').length===1 && document.querySelector('header #native-window-controls')!==null")
            result['sem_native_caption']=(u.GetWindowLongW(api._hwnd(),-16)&0xC00000)==0
            result['rounded_restore']=rounded()
            result['bridge_only_window_controls']=win.evaluate_js("Object.keys(window.pywebview.api).sort().join(',')==='fechar,maximizar,minimizar,mover,redimensionar'")
            result['accessible']=win.evaluate_js("[...document.querySelectorAll('#native-window-controls button,#native-window-resize')].every(x=>!!x.getAttribute('aria-label'))")
            result['local_control_preserved']=win.evaluate_js("!!document.getElementById('local')")
            # Capture content UI only via pywebview native screenshot API? PrintWindow separate proof later.
            before=(win.width,win.height);win.evaluate_js("window.pywebview.api.redimensionar(48,32)");result['resize_real']=await_(lambda:win.width>=before[0]+40 and win.height>=before[1]+24)
            result['resize_round']=rounded()
            win.evaluate_js("document.getElementById('window-maximize').click()");result['max_real']=await_(lambda:api._max())
            result['max_no_round']=not rounded()
            win.evaluate_js("document.getElementById('window-maximize').click()");result['restore_real']=await_(lambda:not api._max())
            result['restore_round']=await_(rounded)
            win.evaluate_js("document.getElementById('window-minimize').click()");result['min_real']=await_(lambda:state()=='Minimized')
            win.restore();result['native_restore_after_min']=await_(lambda:state()=='Normal')
            win.evaluate_js("document.querySelector('header').style.display='none'");result['fallback_controls']=await_(lambda:win.evaluate_js("document.querySelector('#native-window-controls.window-fallback')!==null"))
            win.evaluate_js("document.querySelector('header').style.display='flex'");result['header_reattach']=await_(lambda:win.evaluate_js("document.querySelectorAll('#native-window-controls').length===1&&!!document.querySelector('header #native-window-controls')"))
            result['drag_markup']=win.evaluate_js("!!document.querySelector('.pywebview-drag-region')")
            result['focus_real']=win.evaluate_js("document.getElementById('window-minimize').focus();document.activeElement.id==='window-minimize'")
            before=(win.width,win.height);win.evaluate_js("window.dispatchEvent(new KeyboardEvent('keydown',{key:'ArrowRight',ctrlKey:true,altKey:true,bubbles:true}))")
            result['keyboard_resize_real']=await_(lambda:win.width>=before[0]+28)
            xx,yy=win.x,win.y
            win.evaluate_js("let el=document.querySelector('.pywebview-drag-region');el.dispatchEvent(new PointerEvent('pointerdown',{button:0,bubbles:true,pointerId:1,screenX:100,screenY:100}));el.dispatchEvent(new PointerEvent('pointerup',{button:0,bubbles:true,pointerId:1,screenX:150,screenY:140}))")
            result['drag_native_move']=await_(lambda:abs(win.x-xx)>=20 or abs(win.y-yy)>=20)
            result['dpi_actual']=int(u.GetDpiForWindow(api._hwnd()))
            result['synthetic_shell_capture']=shot('frameless-after.bmp')
            result['static_scope']=True
            (ROOT/'proof-pre-close.json').write_text(json.dumps(result,indent=2),encoding='utf8')
            win.evaluate_js("document.getElementById('window-close').click()")
        except Exception as e:
            result['error']=str(e);win.destroy()
    def closed():result['closed_event']=True
    win.events.closed += closed
    webview.start(setup,gui='edgechromium',private_mode=True,storage_path=str(ROOT/'qa-profile'))
    (ROOT/'proof.json').write_text(json.dumps(result,indent=2),encoding='utf8');print(json.dumps(result),flush=True)
    raise SystemExit(0)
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
        _window_ui = ControlesJanela()
        window = webview.create_window("ASTRAL", f"http://127.0.0.1:{PORTA}/", width=1200, height=820, min_size=(420, 420), frameless=True, easy_drag=False, js_api=_window_ui, background_color="#111724")
        _window_ui._bind(window)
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
