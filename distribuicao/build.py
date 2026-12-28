"""Build on the target OS; never package personal data."""
import os, sys, subprocess, pathlib, shutil, platform, argparse
root=pathlib.Path(__file__).resolve().parents[1]; pc=root/'ASTRAL_PC'; dist=root/'dist'
def run(*args): subprocess.check_call(list(map(str,args)))
def main():
    p=argparse.ArgumentParser(); p.add_argument('--package-only',action='store_true'); args=p.parse_args()
    arch={'AMD64':'x86_64','aarch64':'arm64','ARM64':'arm64'}.get(platform.machine(),platform.machine())
    name=f'ASTRAL-{sys.platform}-{arch}'
    if not args.package_only:
        cmd=[sys.executable,'-m','PyInstaller','--noconfirm','--clean','--onedir','--windowed','--name','ASTRAL','--paths',str(pc),'--paths',str(pc/'celular'),'--distpath',str(dist),'--workpath',str(root/'build'),'--specpath',str(root/'build')]
        cmd += ['--icon',str(pc/'web'/('astral.icns' if sys.platform=='darwin' else 'astral.ico')),'--collect-data','webview']
        for d in ('web','astral','celular'): cmd += ['--add-data',str(pc/d)+os.pathsep+d]
        cmd += ['--collect-submodules','astral','--hidden-import','painel','--hidden-import','rede_local','--hidden-import','qr_simples','--hidden-import','celular',str(pc/'ASTRAL_PC.py')]
        run(*cmd)
    app=dist/'ASTRAL'; exe=app/('ASTRAL.exe' if sys.platform=='win32' else 'ASTRAL')
    if sys.platform=='darwin':
        if not (dist/'ASTRAL.app/Contents/MacOS/ASTRAL').is_file(): raise RuntimeError('macOS app bundle missing')
    elif not exe.is_file(): raise RuntimeError('Executable missing')
    if sys.platform=='win32':
        iscc=shutil.which('iscc') or next((str(q) for q in (pathlib.Path(os.environ.get('LOCALAPPDATA',''))/'Programs/Inno Setup 6/ISCC.exe',pathlib.Path(os.environ.get('ProgramFiles(x86)', r'C:\Program Files (x86)'))/'Inno Setup 6/ISCC.exe') if q.is_file()),'')
        if not pathlib.Path(iscc).is_file(): raise RuntimeError('Inno Setup 6 / ISCC.exe não localizado')
        run(iscc, '/DSourceDir='+str(app), '/DOutputDir='+str(dist), '/DOutputName='+name, root/'distribuicao'/'windows.iss')
    elif sys.platform=='darwin':
        stage=root/'build'/'dmg'; shutil.rmtree(stage,ignore_errors=True); bundle=stage/'ASTRAL.app'/'Contents'; (bundle/'MacOS').mkdir(parents=True)
        shutil.rmtree(bundle.parent)
        shutil.copytree(dist/'ASTRAL.app', stage/'ASTRAL.app', symlinks=True)
        (stage/'Applications').symlink_to('/Applications'); run('hdiutil','create','-ov','-format','UDZO','-volname','ASTRAL','-srcfolder',stage,dist/(name+'.dmg'))
    elif sys.platform=='linux':
        stage=root/'build'/'deb'; shutil.rmtree(stage,ignore_errors=True); (stage/'DEBIAN').mkdir(parents=True); shutil.copytree(app,stage/'opt'/'astral'); (stage/'usr'/'bin').mkdir(parents=True); (stage/'usr'/'bin'/'astral').symlink_to('/opt/astral/ASTRAL'); desktop=stage/'usr'/'share'/'applications'; desktop.mkdir(parents=True); (desktop/'astral.desktop').write_text('[Desktop Entry]\nType=Application\nName=ASTRAL\nExec=/opt/astral/ASTRAL\nTerminal=false\nIcon=/opt/astral/_internal/web/icon-512.png\nCategories=Education;\n'); debarch={'x86_64':'amd64','arm64':'arm64'}[arch]; (stage/'DEBIAN'/'control').write_text(f'Package: astral-desktop\nVersion: 5.7.2\nArchitecture: {debarch}\nMaintainer: ASTRAL Project\nDescription: ASTRAL local desktop application\n'); run('dpkg-deb','--root-owner-group','--build',stage,dist/(name+'.deb'))
    shutil.make_archive(str(dist/name),'zip',dist,'ASTRAL')
if __name__=='__main__': main()
