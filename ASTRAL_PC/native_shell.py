"""Integrated Windows non-client frame: native hit-testing, no classic caption."""
import ctypes, os, threading, logging, json
from ctypes import wintypes, byref, c_int
windll=getattr(ctypes,'windll',None)

CSS=r"""
html.astral-integrated-shell body{padding-top:38px}
html.astral-integrated-shell #abertura{z-index:2147483640!important;top:38px!important}
html.astral-integrated-shell header .marca{display:none!important}
#astral-native-titlebar{position:fixed;top:0;left:0;right:0;height:38px;z-index:2147483647;display:grid;grid-template-columns:minmax(0,1fr) 124px;align-items:center;box-sizing:border-box;background:var(--caixa,#111724);color:var(--texto,#ece8f6);border-bottom:1px solid var(--borda,#8e774d);user-select:none}
#astral-native-drag{height:100%;min-width:0;display:flex;align-items:center;gap:8px;padding:5px 12px;cursor:move;overflow:hidden}
#astral-native-drag img{width:25px;height:25px;border-radius:6px;flex:none;pointer-events:none}
#astral-native-drag span{font:600 17px Georgia,serif;letter-spacing:1.2px;color:var(--ouro,#fde68a);pointer-events:none}
#astral-native-drag small{font:12px "Segoe UI",sans-serif;color:var(--suave,#b9b2dc);white-space:nowrap;pointer-events:none}
#native-window-controls{position:absolute;top:5px;right:8px;display:grid;grid-template-columns:repeat(3,34px);gap:4px;align-items:center;width:110px;height:28px;z-index:2}
#native-window-controls button{box-sizing:border-box;display:grid;place-items:center;position:relative;width:34px;height:28px;min-height:28px!important;max-height:28px;min-width:34px;padding:0;border:1px solid var(--borda,#8e774d);border-radius:6px;background:transparent;color:var(--texto,#ece8f6);cursor:pointer}
#native-window-controls svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:1.35;stroke-linecap:round;stroke-linejoin:round;pointer-events:none}
#native-window-controls button:hover{background:var(--theme-hover,#ffffff19)}
#native-window-controls #window-close:hover{background:#9b3542;color:#fff;border-color:#9b3542}
#native-window-controls button:focus-visible{outline:2px solid var(--ouro,#fde68a);outline-offset:1px}
.astral-native-edge{position:fixed;z-index:2147483646;touch-action:none;background:transparent}
.astral-native-edge.edge-left{left:0;top:9px;bottom:9px;width:5px;cursor:ew-resize}
.astral-native-edge.edge-right{right:0;top:9px;bottom:9px;width:5px;cursor:ew-resize}
.astral-native-edge.edge-top{top:0;left:9px;right:9px;height:5px;cursor:ns-resize}
.astral-native-edge.edge-bottom{bottom:0;left:9px;right:9px;height:5px;cursor:ns-resize}
.astral-native-edge.edge-tl,.astral-native-edge.edge-tr,.astral-native-edge.edge-bl,.astral-native-edge.edge-br{width:9px;height:9px}
.astral-native-edge.edge-tl{left:0;top:0;cursor:nwse-resize}
.astral-native-edge.edge-tr{right:0;top:0;cursor:nesw-resize}
.astral-native-edge.edge-bl{left:0;bottom:0;cursor:nesw-resize}
.astral-native-edge.edge-br{right:0;bottom:0;cursor:nwse-resize}
html.astral-native-maximized .astral-native-edge{display:none}
@media(max-width:1250px){html.astral-integrated-shell header .tools{display:flex;flex:1 0 100%;flex-wrap:nowrap;overflow-x:auto;justify-content:flex-start;scrollbar-width:none}html.astral-integrated-shell header .tools>*{flex:none}html.astral-integrated-shell nav#abas{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}html.astral-integrated-shell nav#abas button{flex:none;white-space:nowrap}}
html.astral-integrated-shell header .tools::-webkit-scrollbar,html.astral-integrated-shell nav#abas::-webkit-scrollbar{display:none}
@media(max-width:760px){html.astral-integrated-shell #entrada-modo .entrada-cartoes{grid-template-columns:minmax(0,1fr)!important}}
@media(max-width:570px){#astral-native-drag small{display:none}}
@media print{#astral-native-titlebar,.astral-native-edge{display:none!important}html.astral-integrated-shell body{padding-top:0}}
"""

JS=r"""
(() => {
  if(document.getElementById('astral-native-titlebar')) return;
  document.documentElement.classList.add('astral-native-shell','astral-integrated-shell');
  const style=document.createElement('style');style.id='astral-native-shell-style';
  style.textContent=__ASTRAL_CSS__;
  document.head.appendChild(style);
  const api=()=>window.pywebview?.api;
  const bar=document.createElement('div');bar.id='astral-native-titlebar';bar.setAttribute('role','group');bar.setAttribute('aria-label','Barra de título do ASTRAL');
  const grip=document.createElement('div');grip.id='astral-native-drag';grip.title='Arrastar janela; duplo clique para maximizar ou restaurar';
  const img=document.createElement('img');img.src='icon-192.png';img.alt='';grip.appendChild(img);
  const name=document.createElement('span');name.textContent='ASTRAL';grip.appendChild(name);
  const sub=document.createElement('small');sub.textContent='Mapa astral';grip.appendChild(sub);bar.appendChild(grip);
  grip.addEventListener('pointerdown',e=>{if(e.button!==0)return;e.preventDefault();api()?.arrastar()});
  grip.addEventListener('dblclick',e=>{e.preventDefault();api()?.maximizar()});
  const controls=document.createElement('div');controls.id='native-window-controls';controls.setAttribute('role','group');controls.setAttribute('aria-label','Controles da janela');
  const icons={min:'<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 11h10"/></svg>',max:'<svg viewBox="0 0 16 16" aria-hidden="true"><rect x="3.5" y="3.5" width="9" height="9" rx=".7"/></svg>',restore:'<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M6 3h7v7M3 6h7v7H3z"/></svg>',close:'<svg viewBox="0 0 16 16" aria-hidden="true"><path d="m4 4 8 8m0-8-8 8"/></svg>'};
  for(const [id,label,icon,method] of [['window-minimize','Minimizar','min','minimizar'],['window-maximize','Maximizar','max','maximizar'],['window-close','Fechar','close','fechar']]){
    const btn=document.createElement('button');btn.id=id;btn.type='button';btn.title=label;btn.setAttribute('aria-label',label);btn.innerHTML=icons[icon];btn.addEventListener('click',()=>api()?.[method]());controls.appendChild(btn);
  }
  bar.appendChild(controls);document.body.prepend(bar);
  for(const strip of [document.querySelector('header .tools'),document.querySelector('nav#abas')]){
    if(!strip)continue;
    strip.tabIndex=0;
    if(!strip.getAttribute('aria-label'))strip.setAttribute('aria-label',strip.id==='abas'?'Abas do ASTRAL':'Ferramentas do ASTRAL');
    strip.addEventListener('keydown',e=>{
      if(e.target!==strip)return;
      const dx=e.key==='ArrowRight'?100:e.key==='ArrowLeft'?-100:0;
      if(dx){e.preventDefault();strip.scrollBy({left:dx,behavior:'auto'})}
      if(e.key==='Home'||e.key==='End'){e.preventDefault();strip.scrollLeft=e.key==='Home'?0:strip.scrollWidth}
    });
    strip.addEventListener('wheel',e=>{
      if(strip.scrollWidth<=strip.clientWidth||Math.abs(e.deltaX)>Math.abs(e.deltaY))return;
      const max=strip.scrollWidth-strip.clientWidth;
      if((e.deltaY<0&&strip.scrollLeft>0)||(e.deltaY>0&&strip.scrollLeft<max-1)){e.preventDefault();strip.scrollLeft+=e.deltaY;}
    },{passive:false});
  }

  for(const [edge,code] of [['left',10],['right',11],['top',12],['bottom',15],['tl',13],['tr',14],['bl',16],['br',17]]){
    const el=document.createElement('div');el.className='astral-native-edge edge-'+edge;el.dataset.edge=edge;el.setAttribute('aria-hidden','true');
    el.addEventListener('pointerdown',e=>{if(e.button!==0)return;e.preventDefault();api()?.borda(code)});document.body.appendChild(el);
  }
  window.nativeWindowState=(max)=>{
    document.documentElement.classList.toggle('astral-native-maximized',!!max);
    const b=document.getElementById('window-maximize');if(b){b.innerHTML=icons[max?'restore':'max'];b.title=max?'Restaurar':'Maximizar';b.setAttribute('aria-label',b.title)}
  };
})();
"""
JS=JS.replace("__ASTRAL_CSS__",json.dumps(CSS,ensure_ascii=False))


class _MONITORINFO(ctypes.Structure):
    _fields_=[('cbSize',wintypes.DWORD),('rcMonitor',wintypes.RECT),('rcWork',wintypes.RECT),('dwFlags',wintypes.DWORD)]
class _MINMAXINFO(ctypes.Structure):
    _fields_=[('ptReserved',wintypes.POINT),('ptMaxSize',wintypes.POINT),('ptMaxPosition',wintypes.POINT),('ptMinTrackSize',wintypes.POINT),('ptMaxTrackSize',wintypes.POINT)]

class ControlesJanela:
    """Only current host window operations are exposed to the local WebView."""
    def __init__(self):
        self._window=None;self._subproc=None;self._active=False;self._last_region=None
        self._u=ctypes.WinDLL('user32',use_last_error=True) if os.name=='nt' else None
        self._g=ctypes.WinDLL('gdi32',use_last_error=True) if os.name=='nt' else None
        self._log=logging.getLogger('astral.native')
    def _bind(self,w):
        self._window=w
        w.events.before_show += self._prepare
        w.events.loaded += self._inject
        w.events.resized += self._round
        w.events.maximized += self._update
        w.events.restored += self._update
    def _hwnd(self):return wintypes.HWND(int(self._window.native.Handle.ToInt64()))
    def _max(self):return bool(os.name=='nt' and self._u.IsZoomed(self._hwnd()))
    def _monitor(self,h):
        u=self._u
        u.MonitorFromWindow.argtypes=(wintypes.HWND,wintypes.DWORD);u.MonitorFromWindow.restype=wintypes.HMONITOR
        u.GetMonitorInfoW.argtypes=(wintypes.HMONITOR,ctypes.POINTER(_MONITORINFO));u.GetMonitorInfoW.restype=wintypes.BOOL
        m=_MONITORINFO();m.cbSize=ctypes.sizeof(m)
        return m if u.GetMonitorInfoW(u.MonitorFromWindow(h,2),byref(m)) else None
    def _dpi(self,h):
        try:return self._u.GetDpiForWindow(h) or 96
        except (AttributeError,OSError):return 96
    def _edge_px(self,h):
        return max(7,round(8*self._dpi(h)/96))
    def _layout_padding(self):
        # Actual native dark parent surface: WebView2's docked child must stop
        # before the resize edges, especially the scrollbar at the right.
        from System.Windows.Forms import Padding
        from System.Drawing import Color
        form=self._window.native
        form.BackColor=Color.FromArgb(19,25,44)
        form.Padding=Padding(0 if self._max() else self._edge_px(self._hwnd()))
    def _hit(self,h,lp):
        u=self._u;r=wintypes.RECT()
        if not u.GetWindowRect(h,byref(r)):return 1
        x=ctypes.c_short(lp&0xffff).value;y=ctypes.c_short((lp>>16)&0xffff).value
        dpi=self._dpi(h);edge=self._edge_px(h)
        if not u.IsZoomed(h):
            left=x<r.left+edge;right=x>=r.right-edge;top=y<r.top+edge;bottom=y>=r.bottom-edge
            if top and left:return 13
            if top and right:return 14
            if bottom and left:return 16
            if bottom and right:return 17
            if left:return 10
            if right:return 11
            if top:return 12
            if bottom:return 15
        # The whole first strip is a caption except the reserved 3-button area.
        inset=0 if u.IsZoomed(h) else edge
        if y<r.top+inset+round(38*dpi/96) and x<r.right-inset-round(130*dpi/96):return 2
        return 1
    def _prepare(self,*_):
        if os.name!='nt' or self._active:return
        u=self._u;h=self._hwnd()
        get=u.GetWindowLongPtrW;get.argtypes=(wintypes.HWND,c_int);get.restype=ctypes.c_ssize_t
        put=u.SetWindowLongPtrW;put.argtypes=(wintypes.HWND,c_int,ctypes.c_ssize_t);put.restype=ctypes.c_ssize_t
        u.SetWindowPos.argtypes=(wintypes.HWND,wintypes.HWND,c_int,c_int,c_int,c_int,wintypes.UINT);u.SetWindowPos.restype=wintypes.BOOL
        u.GetWindowRect.argtypes=(wintypes.HWND,ctypes.POINTER(wintypes.RECT));u.GetWindowRect.restype=wintypes.BOOL
        u.IsZoomed.argtypes=(wintypes.HWND,);u.IsZoomed.restype=wintypes.BOOL
        c=ctypes.WinDLL('comctl32',use_last_error=True);self._comctl=c
        PROC=ctypes.WINFUNCTYPE(ctypes.c_ssize_t,wintypes.HWND,wintypes.UINT,wintypes.WPARAM,wintypes.LPARAM,ctypes.c_size_t,ctypes.c_size_t)
        c.SetWindowSubclass.argtypes=(wintypes.HWND,PROC,ctypes.c_size_t,ctypes.c_size_t);c.SetWindowSubclass.restype=wintypes.BOOL
        c.RemoveWindowSubclass.argtypes=(wintypes.HWND,PROC,ctypes.c_size_t);c.RemoveWindowSubclass.restype=wintypes.BOOL
        c.DefSubclassProc.argtypes=(wintypes.HWND,wintypes.UINT,wintypes.WPARAM,wintypes.LPARAM);c.DefSubclassProc.restype=ctypes.c_ssize_t
        @PROC
        def proc(hwnd,msg,wp,lp,ident,ref):
            try:
                if msg==0x0083: # WM_NCCALCSIZE: client fills native frame, no classic caption.
                    if lp:
                        rr=ctypes.cast(lp,ctypes.POINTER(wintypes.RECT)).contents
                        if self._u.IsZoomed(hwnd):
                            mi=self._monitor(hwnd)
                            if mi:rr.left,rr.top,rr.right,rr.bottom=mi.rcWork.left,mi.rcWork.top,mi.rcWork.right,mi.rcWork.bottom
                    return 0
                if msg==0x0084: # WM_NCHITTEST, all edges and dedicated title strip.
                    return self._hit(hwnd,lp)
                if msg==0x0024 and lp: # WM_GETMINMAXINFO, maximize into actual monitor work area.
                    ret=c.DefSubclassProc(hwnd,msg,wp,lp)
                    mi=self._monitor(hwnd)
                    if mi:
                        m=ctypes.cast(lp,ctypes.POINTER(_MINMAXINFO)).contents
                        m.ptMaxPosition.x=mi.rcWork.left-mi.rcMonitor.left;m.ptMaxPosition.y=mi.rcWork.top-mi.rcMonitor.top
                        m.ptMaxSize.x=mi.rcWork.right-mi.rcWork.left;m.ptMaxSize.y=mi.rcWork.bottom-mi.rcWork.top
                    return ret
                if msg in (0x0085,0x0086): # no classic non-client paint.
                    return 1 if msg==0x0086 else 0
                if msg==0x0082: # WM_NCDESTROY, detach callback before HWND is destroyed.
                    c.RemoveWindowSubclass(hwnd,self._subproc,1);self._active=False
            except Exception:
                self._log.exception('Falha no tratamento não cliente')
            return c.DefSubclassProc(hwnd,msg,wp,lp)
        self._subproc=proc
        if not c.SetWindowSubclass(h,proc,1,0):raise RuntimeError('Não foi possível integrar moldura Win32')
        self._active=True
        # Keep genuine resizable-system frame flags, remove classic caption.
        style=get(h,-16)&0xffffffff;style=(style&~0x00c00000)|0x00040000|0x00080000|0x00020000|0x00010000
        put(h,-16,style)
        u.SetWindowPos(h,None,0,0,0,0,0x0020|0x0001|0x0002|0x0004|0x0010)
        self._layout_padding()
        self._round()
    def _round(self,*_):
        if os.name!='nt' or not self._window:return False
        try:
            h=self._hwnd();r=wintypes.RECT();u=self._u;g=self._g
            if not u.GetWindowRect(h,byref(r)):return False
            maximized=self._max();key=(r.right-r.left,r.bottom-r.top,maximized)
            if key==self._last_region:return True
            u.SetWindowRgn.argtypes=(wintypes.HWND,wintypes.HRGN,wintypes.BOOL)
            if maximized:ok=bool(u.SetWindowRgn(h,None,True))
            else:
                g.CreateRoundRectRgn.argtypes=(c_int,c_int,c_int,c_int,c_int,c_int);g.CreateRoundRectRgn.restype=wintypes.HRGN
                g.DeleteObject.argtypes=(wintypes.HGDIOBJ,)
                rad=max(12,round(18*self._dpi(h)/96));region=g.CreateRoundRectRgn(0,0,key[0]+1,key[1]+1,rad,rad)
                ok=bool(u.SetWindowRgn(h,region,True))
                if not ok:g.DeleteObject(region)
            if ok:self._last_region=key
            return ok
        except (AttributeError,OSError,ValueError):return False
    def _update(self,*_):
        self._round()
        if os.name=='nt':
            try:
                from System import Action
                self._window.native.BeginInvoke(Action(self._layout_padding))
            except Exception:self._log.exception('Falha ao ajustar borda do host')
        try:self._window.evaluate_js("window.nativeWindowState?.("+("true" if self._max() else "false")+")")
        except Exception:pass
    def _inject(self,*_):
        if os.name=='nt':
            try:self._window.evaluate_js(JS);self._update()
            except Exception:self._log.exception('Não foi possível integrar cabeçalho')
        else:
            try:self._window.evaluate_js("document.documentElement.classList.add('astral-native-shell')")
            except Exception:pass
    def _post_native(self,hit):
        if os.name!='nt' or not self._active:return False
        if hit!=2 and self._max():return False
        try:
            from System import Action
            def begin():
                u=self._u;pt=wintypes.POINT()
                u.ReleaseCapture();u.GetCursorPos(byref(pt));lp=(pt.x&0xffff)|((pt.y&0xffff)<<16)
                u.PostMessageW(self._hwnd(),0x00A1,hit,lp)
            self._window.native.BeginInvoke(Action(begin));return True
        except Exception:
            self._log.exception('Falha no gesto nativo');return False
    def arrastar(self):return self._post_native(2)
    def borda(self,hit):
        if type(hit) is not int or hit not in (10,11,12,13,14,15,16,17):return False
        return self._post_native(hit)
    def minimizar(self):self._window.minimize()
    def maximizar(self):
        if self._max():self._window.restore()
        else:self._window.maximize()
    def fechar(self):threading.Timer(.1,self._window.destroy).start()

def dimensoes_desktop():
    if os.name=='nt':
        try:
            r=wintypes.RECT()
            if windll.user32.SystemParametersInfoW(48,0,byref(r),0):
                return max(420,min(1360,r.right-r.left-40)),max(420,min(850,r.bottom-r.top-40))
        except (AttributeError,OSError):pass
    return 1200,820

def criar_janela(webview,url,title='ASTRAL'):
    width,height=dimensoes_desktop();ui=ControlesJanela();win=os.name=='nt'
    window=webview.create_window(title,url,width=width,height=height,min_size=(420,420),
                                 frameless=win,resizable=True,easy_drag=False,shadow=False if win else True,
                                 js_api=ui if win else None,background_color='#111724')
    ui._bind(window);return window,ui
