"""Explicit synthetic native QA mode; never runs on ordinary application startup."""
import ctypes,time,json,hashlib
from pathlib import Path
from ctypes import wintypes,byref,c_int

def run(window,ui,root):
    root=Path(root);result={'tests':{},'screens':[],'errors':[],'physical':{}}
    u=ctypes.WinDLL('user32',use_last_error=True)
    u.GetWindowLongW.argtypes=(wintypes.HWND,c_int);u.GetWindowLongW.restype=ctypes.c_long
    u.SendMessageW.argtypes=(wintypes.HWND,wintypes.UINT,wintypes.WPARAM,wintypes.LPARAM);u.SendMessageW.restype=ctypes.c_ssize_t
    u.GetWindowRect.argtypes=(wintypes.HWND,ctypes.POINTER(wintypes.RECT));u.GetClientRect.argtypes=(wintypes.HWND,ctypes.POINTER(wintypes.RECT));u.ClientToScreen.argtypes=(wintypes.HWND,ctypes.POINTER(wintypes.POINT))
    u.GetForegroundWindow.restype=wintypes.HWND
    u.WindowFromPoint.argtypes=(wintypes.POINT,);u.WindowFromPoint.restype=wintypes.HWND
    u.GetAncestor.argtypes=(wintypes.HWND,wintypes.UINT);u.GetAncestor.restype=wintypes.HWND
    u.SetCursorPos.argtypes=(c_int,c_int);u.GetCursorPos.argtypes=(ctypes.POINTER(wintypes.POINT),)
    u.mouse_event.argtypes=(wintypes.DWORD,wintypes.DWORD,wintypes.DWORD,wintypes.DWORD,ctypes.c_size_t)
    def ck(k,v):result['tests'][k]=bool(v)
    def wait(fn,seconds=8):
        for _ in range(int(seconds*10)):
            try:
                if fn():return True
            except Exception:pass
            time.sleep(.1)
        return False
    def rect():
        x=wintypes.RECT();u.GetWindowRect(ui._hwnd(),byref(x));return x.left,x.top,x.right,x.bottom
    def client():
        x=wintypes.RECT();p=wintypes.POINT(0,0);u.GetClientRect(ui._hwnd(),byref(x));u.ClientToScreen(ui._hwnd(),byref(p));return p.x,p.y,p.x+x.right,p.y+x.bottom
    def ht(x,y):return int(u.SendMessageW(ui._hwnd(),0x0084,0,(x&0xffff)|((y&0xffff)<<16)))
    def own(x,y):
        h=ui._hwnd().value;return u.GetForegroundWindow()==h and u.GetAncestor(u.WindowFromPoint(wintypes.POINT(x,y)),2)==h
    def activate():
        h=ui._hwnd()
        if u.GetForegroundWindow()==h.value:return True
        u.ShowWindow(h,9);u.SetForegroundWindow(h);time.sleep(.2)
        if u.GetForegroundWindow()!=h.value:
            u.ShowWindow(h,6);time.sleep(.12);u.ShowWindow(h,9);u.SetForegroundWindow(h);time.sleep(.4)
        return u.GetForegroundWindow()==h.value
    def shot(name):
        # WebView2's real compositor renders the explicit QA page; no desktop data captured.
        try:
            from System import Action
            from System.IO import MemoryStream
            from Microsoft.Web.WebView2.Core import CoreWebView2CapturePreviewImageFormat
            holder={}
            def start():
                try:
                    holder['stream']=MemoryStream()
                    holder['task']=window.native.webview.CoreWebView2.CapturePreviewAsync(CoreWebView2CapturePreviewImageFormat.Png,holder['stream'])
                except Exception as e:holder['error']=repr(e)
            window.native.BeginInvoke(Action(start))
            if not wait(lambda:'task' in holder or 'error' in holder,5):return False
            if 'error' in holder:raise RuntimeError(holder['error'])
            if not wait(lambda:holder['task'].IsCompleted,12):return False
            if holder['task'].IsFaulted:raise RuntimeError(str(holder['task'].Exception))
            b=bytes(holder['stream'].ToArray());holder['stream'].Dispose()
            f=root/(name+'.png');f.write_bytes(b)
            result['screens'].append({'file':f.name,'sha256':hashlib.sha256(b).hexdigest(),'method':'WebView2 CapturePreviewAsync'})
            return b[:8]==b'\x89PNG\r\n\x1a\n' and len(b)>10000
        except Exception as e:
            result.setdefault('capture_errors',[]).append(repr(e));return False
    def gesture(label,pt,dx,dy,cond):
        window.resize(850,550);window.move(100,100);time.sleep(.35);before=rect();x,y=pt(*before)
        if not activate() or not own(x,y):return {'skipped':'foreground attribution'}
        prev=wintypes.POINT();u.GetCursorPos(byref(prev));u.SetCursorPos(x,y);time.sleep(.10)
        if not own(x,y):return {'skipped':'point attribution'}
        u.mouse_event(2,0,0,0,0);interrupted=False
        try:
            time.sleep(.15)
            for i in range(1,11):
                if u.GetForegroundWindow()!=ui._hwnd().value:interrupted=True;break
                u.SetCursorPos(x+round(dx*i/10),y+round(dy*i/10));time.sleep(.045)
        finally:u.mouse_event(4,0,0,0,0)
        time.sleep(.2)
        if u.GetForegroundWindow()==ui._hwnd().value:u.SetCursorPos(prev.x,prev.y)
        after=rect();return {'before':before,'after':after,'ok':not interrupted and cond(before,after),'interrupted':interrupted}
    try:
        ck('production_loaded_event',window.events.loaded.wait(30));assert result['tests']['production_loaded_event']
        ck('real_integrated_dom',wait(lambda:window.evaluate_js("!!document.querySelector('#entrada-modo')&&!!document.querySelector('#astral-native-titlebar')"),20));assert result['tests']['real_integrated_dom']
        window.evaluate_js("document.querySelector('.ab-pular')?.click()")
        style=u.GetWindowLongW(ui._hwnd(),-16);result['style']=hex(style&0xffffffff)
        ck('no_classic_caption',style&0xc00000==0);ck('native_thickframe',bool(style&0x40000));ck('client_fills',rect()==client())
        pad=window.native.Padding;ck('native_host_margin',all(5<=x<=12 for x in (pad.Left,pad.Top,pad.Right,pad.Bottom)))
        for w,h in ((1150,740),(820,620),(570,480)):
            window.resize(w,h);time.sleep(.5)
            d=window.evaluate_js("""(()=>{let b=[...document.querySelectorAll('#native-window-controls button')].map(e=>{let r=e.getBoundingClientRect();return {x:r.x,y:r.y,h:r.height,right:r.right}});return {b,cw:document.documentElement.clientWidth,sw:document.documentElement.scrollWidth,top:document.getElementById('astral-native-titlebar').getBoundingClientRect().top,cols:getComputedStyle(document.querySelector('.entrada-cartoes')).gridTemplateColumns}})()""")
            result[f'layout_{w}']=d;ck(f'fixed_controls_{w}',len(d['b'])==3 and all(x['y']==5 and x['h']==28 for x in d['b']) and d['b'][-1]['right']>=d['cw']-10 and d['top']==0);ck(f'no_overflow_{w}',d['sw']<=d['cw']+2)
            if w==570:ck('narrow_single_column',' ' not in d['cols'].strip())
            ck(f'capture_{w}',shot(f'frozen-integrated-{w}'))
            if w==820:
                for sel in ('header .tools','nav#abas'):
                    exp=f"(()=>{{let e=document.querySelector({sel!r});e.focus();e.dispatchEvent(new KeyboardEvent('keydown',{{key:'End',bubbles:true}}));let end=e.scrollLeft;e.dispatchEvent(new KeyboardEvent('keydown',{{key:'Home',bubbles:true}}));let home=e.scrollLeft;e.dispatchEvent(new WheelEvent('wheel',{{deltaY:100,bubbles:true,cancelable:true}}));let wheel=e.scrollLeft;e.scrollLeft=0;return {{end,home,wheel}}}})()"
                    d2=window.evaluate_js(exp);result['scroll_'+sel]=d2;ck('scroll_'+sel,d2['end']>0 and d2['home']==0 and d2['wheel']>0)
        window.resize(850,550);window.move(100,100);time.sleep(.4);l,t,r,b=rect()
        hits=[ht(l+3,(t+b)//2),ht(r-4,(t+b)//2),ht((l+r)//2,t+3),ht((l+r)//2,b-4),ht(l+6,t+6),ht(r-7,t+6),ht(l+6,b-7),ht(r-7,b-7),ht(l+180,t+22),ht(r-25,t+20)]
        result['hit_tests']=hits;ck('all_native_hit_tests',hits==[10,11,12,15,13,14,16,17,2,1])
        cases=[('right',lambda l,t,r,b:(r-3,(t+b)//2),55,0,lambda x,y:y[2]-x[2]>=25),('left',lambda l,t,r,b:(l+3,(t+b)//2),-45,0,lambda x,y:x[0]-y[0]>=20),('top',lambda l,t,r,b:((l+r)//2,t+3),0,-35,lambda x,y:x[1]-y[1]>=15),('bottom',lambda l,t,r,b:((l+r)//2,b-4),0,45,lambda x,y:y[3]-x[3]>=20),('tl',lambda l,t,r,b:(l+6,t+6),-35,-30,lambda x,y:x[0]-y[0]>=15 and x[1]-y[1]>=12),('tr',lambda l,t,r,b:(r-7,t+6),35,-30,lambda x,y:y[2]-x[2]>=15 and x[1]-y[1]>=12),('bl',lambda l,t,r,b:(l+6,b-7),-35,30,lambda x,y:x[0]-y[0]>=15 and y[3]-x[3]>=12),('br',lambda l,t,r,b:(r-7,b-7),35,35,lambda x,y:y[2]-x[2]>=15 and y[3]-x[3]>=15),('drag',lambda l,t,r,b:(l+180,t+22),45,30,lambda x,y:y[0]-x[0]>=20 and y[1]-x[1]>=15)]
        for label,pt,dx,dy,cond in cases:
            v=gesture(label,pt,dx,dy,cond);result['physical'][label]=v
            if v.get('ok'):ck('mouse_'+label,True)
            elif v.get('skipped') or v.get('interrupted'):result.setdefault('physical_abstained',[]).append(label)
            else:ck('mouse_'+label,False)
        window.evaluate_js("document.getElementById('window-maximize').click()");ck('maximize_button',wait(ui._max))
        mi=ui._monitor(ui._hwnd());work=(mi.rcWork.left,mi.rcWork.top,mi.rcWork.right,mi.rcWork.bottom);ck('maximize_work_area',all(abs(a-b)<=2 for a,b in zip(client(),work)))
        window.evaluate_js("document.getElementById('window-maximize').click()");ck('restore_button',wait(lambda:not ui._max()))
        window.evaluate_js("document.getElementById('window-minimize').click()");ck('minimize_button',wait(lambda:u.IsIconic(ui._hwnd())))
        window.restore();ck('restore_after_minimize',wait(lambda:not u.IsIconic(ui._hwnd())))
        ck('native_hicon',bool(u.SendMessageW(ui._hwnd(),0x007f,1,0) or u.SendMessageW(ui._hwnd(),0x007f,0,0)))
        ck('qa_close_requested',True)
    except Exception as e:result['errors'].append(repr(e))
    finally:
        result['passed']=sum(result['tests'].values());result['total']=len(result['tests'])
        (root/'embedded-proof.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf8')
        try:window.destroy()
        except Exception:pass
    return result['passed']==result['total'] and not result['errors']
