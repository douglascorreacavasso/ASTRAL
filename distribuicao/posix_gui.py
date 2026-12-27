"""Graphical installation on macOS/Linux. No terminal input; needs Python 3.11+ with Tk."""
import os, time, platform, shutil, subprocess, sys, tempfile, threading, queue, traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
HOME=Path.home(); SYSTEM=platform.system(); CONNECT='--celular' in sys.argv
ARGS=['--celular'] if CONNECT else []
TARGET=HOME/'Applications/ASTRAL.app' if SYSTEM=='Darwin' else HOME/'.local/opt/astral'
EXE=TARGET/'Contents/MacOS/ASTRAL' if SYSTEM=='Darwin' else TARGET/'ASTRAL'
NATIVE=[EXE,Path('/Applications/ASTRAL.app/Contents/MacOS/ASTRAL') if SYSTEM=='Darwin' else Path('/opt/astral/ASTRAL')]

def alert(message):
    if SYSTEM=='Darwin':
        subprocess.run(['osascript','-e','on run argv','-e','display alert "ASTRAL" message (item 1 of argv) as critical','-e','end run',message],check=False)
    elif shutil.which('zenity'): subprocess.run(['zenity','--error','--title=ASTRAL','--text='+message],check=False)
    elif shutil.which('kdialog'): subprocess.run(['kdialog','--error',message],check=False)

def launch(exe):
    if SYSTEM=='Darwin': subprocess.Popen(['open','-a',str(exe.parents[2]),'--args',*ARGS],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
    else: subprocess.Popen([str(exe),*ARGS],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)

def install(emit):
    if sys.version_info<(3,11): raise RuntimeError('Python 3.11 ou superior é necessário.')
    jobs=HOME/'.astral'/'instalacao';jobs.mkdir(parents=True,exist_ok=True)
    job=Path(tempfile.mkdtemp(prefix='job-',dir=jobs)); log=job/'instalacao.log'
    def run(argv):
        with log.open('ab') as f: subprocess.run([str(a) for a in argv],stdout=f,stderr=subprocess.STDOUT,check=True,stdin=subprocess.DEVNULL)
    emit(10,'Preparando ambiente de instalação...')
    venv=job/'venv';run([sys.executable,'-m','venv',venv]);py=venv/'bin/python'
    emit(30,'Baixando dependências oficiais...')
    dep='pywebview[qt]==5.4' if SYSTEM=='Linux' else 'pywebview==5.4'
    run([py,'-m','pip','install','--disable-pip-version-check',dep,'pyinstaller==6.11.1','pillow'])
    emit(55,'Gerando executável desktop...')
    pc=ROOT/'ASTRAL_PC';dist=job/'dist';work=job/'build'
    cmd=[py,'-m','PyInstaller','--noconfirm','--clean','--onedir','--windowed','--name','ASTRAL','--paths',pc,'--paths',pc/'celular','--distpath',dist,'--workpath',work,'--specpath',work,'--collect-data','webview','--collect-submodules','astral','--hidden-import','painel','--hidden-import','rede_local','--hidden-import','qr_simples','--hidden-import','celular']
    if SYSTEM=='Darwin':cmd+=['--icon',pc/'web/astral.icns','--osx-bundle-identifier','org.astral.desktop']
    for d in ('web','astral','celular'):cmd+=['--add-data',str(pc/d)+os.pathsep+d]
    run(cmd+[pc/'ASTRAL_PC.py'])
    source=dist/('ASTRAL.app' if SYSTEM=='Darwin' else 'ASTRAL')
    expected=source/('Contents/MacOS/ASTRAL' if SYSTEM=='Darwin' else 'ASTRAL')
    if not expected.is_file():raise RuntimeError('Executável não foi gerado. '+str(log))
    emit(85,'Instalando aplicativo e atalhos...')
    TARGET.parent.mkdir(parents=True,exist_ok=True)
    backup=None
    stage=Path(tempfile.mkdtemp(prefix='.astral-new-',dir=TARGET.parent));stage.rmdir()
    try:
        shutil.copytree(source,stage,symlinks=True)
        if TARGET.exists():
            backup=TARGET.with_name(TARGET.name+"-backup-"+str(time.time_ns()));TARGET.rename(backup)
        try:stage.rename(TARGET)
        except OSError:
            if backup is not None:backup.rename(TARGET)
            raise
    finally:
        if stage.exists():shutil.rmtree(stage)
    if SYSTEM=='Linux':
        apps=HOME/'.local/share/applications';apps.mkdir(parents=True,exist_ok=True)
        icon=TARGET/'_internal/web/icon-512.png'
        path=str(EXE).replace('\\','\\\\').replace('"','\\"')
        (apps/'astral.desktop').write_text(f'[Desktop Entry]\nType=Application\nName=ASTRAL\nExec="{path}"\nIcon={icon}\nTerminal=false\nCategories=Education;\n')
    try:
        if SYSTEM=='Darwin':
            link=ROOT/'ASTRAL-instalado.app'
            if not link.exists():link.symlink_to(TARGET,target_is_directory=True)
        else:
            link=ROOT/'ASTRAL-executar'
            if not link.exists():link.symlink_to(EXE)
    except OSError:pass
    emit(100,'Instalação concluída.')

def current(exe):
    bundle=exe.parents[2]/"Contents" if SYSTEM=="Darwin" else exe.parent
    for web in (bundle/"Resources/web",bundle/"Frameworks/web",bundle/"_internal/web"):
        try:
            if (web/"release-version.txt").read_text(encoding="utf-8").strip()=="5.7.1" and (web/"celestial-glass.webp").is_file(): return True
        except OSError: pass
    return False

def main():
    for exe in NATIVE:
        if exe.is_file() and current(exe):launch(exe);return
    try:
        import tkinter as tk
        from tkinter import ttk,messagebox
        w=tk.Tk()
    except Exception as e:alert('Não foi possível abrir o instalador gráfico. Instale Python 3.11+ com Tk (python3-tk em Linux), depois reabra. '+str(e));return
    w.title('Instalação do ASTRAL');w.geometry('550x270');w.resizable(False,False)
    try:icon=tk.PhotoImage(file=str(ROOT/'ASTRAL_PC/web/icon-192.png'));w.iconphoto(True,icon)
    except Exception:pass
    frame=ttk.Frame(w,padding=22);frame.pack(fill='both',expand=True)
    ttk.Label(frame,text='ASTRAL | Assistente de instalação',font=('TkDefaultFont',16,'bold')).pack(anchor='w')
    ttk.Label(frame,text='Deseja instalar ou atualizar o ASTRAL neste dispositivo?\nFeche versões abertas. A instalação requer internet.',wraplength=500).pack(anchor='w',pady=16)
    bar=ttk.Progressbar(frame,maximum=100);bar.pack(fill='x');status=tk.StringVar(value='0% — Aguardando confirmação');ttk.Label(frame,textvariable=status,wraplength=500).pack(anchor='w',pady=8)
    buttons=ttk.Frame(frame);buttons.pack(anchor='e',pady=8);q=queue.Queue();busy=False
    def poll():
        nonlocal busy
        try:
            while True:
                p,msg=q.get_nowait()
                if p<0:busy=False;yes.configure(state='normal');no.configure(state='normal');messagebox.showerror('ASTRAL',msg);status.set('Instalação não concluída.');return
                bar['value']=p;status.set(f'{p}% — {msg}')
                if p==100:busy=False;launch(EXE);w.destroy();return
        except queue.Empty:pass
        w.after(150,poll)
    def start():
        nonlocal busy
        if busy:return
        busy=True;yes.configure(state='disabled');no.configure(state='disabled')
        def work():
            try:install(lambda p,s:q.put((p,s)))
            except Exception as e:q.put((-1,str(e)+'\nLogs em ~/.astral/instalacao'))
        threading.Thread(target=work,daemon=True).start();poll()
    yes=ttk.Button(buttons,text='Sim, instalar',command=start);yes.pack(side='left',padx=5)
    no=ttk.Button(buttons,text='Não',command=w.destroy);no.pack(side='left')
    w.protocol('WM_DELETE_WINDOW',lambda:None if busy else w.destroy());w.mainloop()
if __name__=='__main__':main()
