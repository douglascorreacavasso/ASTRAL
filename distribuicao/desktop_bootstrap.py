"""Interactive per-user source installation; prefer native installed executable."""
import os, sys, shutil, subprocess, venv, platform, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
HOME = Path.home()
def candidates(system):
    if system == 'Windows':
        return [Path(os.environ.get('LOCALAPPDATA', HOME/'AppData/Local'))/'Programs/ASTRAL/ASTRAL.exe']
    if system == 'Darwin':
        return [HOME/'Applications/ASTRAL.app/Contents/MacOS/ASTRAL', Path('/Applications/ASTRAL.app/Contents/MacOS/ASTRAL')]
    return [Path('/opt/astral/ASTRAL')]
def installed_root(system):
    return (Path(os.environ.get('LOCALAPPDATA', HOME/'AppData/Local')) if system=='Windows' else HOME/'.local/share')/'ASTRAL-source'
def python_path(target, system):
    return target/'venv'/('Scripts/python.exe' if system=='Windows' else 'bin/python')
def ready(target, system):
    try:
        return json.loads((target/'ready.json').read_text()) == {'version':'5.7.1','system':system} and python_path(target,system).is_file() and (target/'ASTRAL_PC/ASTRAL_PC.py').is_file()
    except (OSError, ValueError):
        return False
def shortcut(system, exe, arguments=(), icon=None):
    # A shortcut in the extracted folder is convenience only, not an executable copy.
    try:
        if system == 'Windows':
            env=dict(os.environ, ASTRAL_SHORTCUT=str(ROOT/'ASTRAL.lnk'), ASTRAL_TARGET=str(exe), ASTRAL_ARGS=subprocess.list2cmdline(list(map(str,arguments))), ASTRAL_ICON=str(icon or exe))
            script="$s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:ASTRAL_SHORTCUT); $s.TargetPath=$env:ASTRAL_TARGET; $s.Arguments=$env:ASTRAL_ARGS; $s.IconLocation=$env:ASTRAL_ICON; $s.Save()"
            subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',script],env=env,check=True)
        else:
            import shlex
            launcher=ROOT/'ASTRAL-executar.command' if system=='Darwin' else ROOT/'ASTRAL-executar.sh'
            launcher.write_text('#!/bin/sh\nexec '+shlex.join([str(exe),*map(str,arguments)])+' "$@"\n')
            launcher.chmod(0o755)
    except (OSError,subprocess.SubprocessError) as exc:
        print('Não foi possível criar atalho na pasta:',exc)
def main():
    system=platform.system()
    args=['--celular'] if '--celular' in sys.argv else []
    if system=='Windows':
        subprocess.Popen([str(ROOT/'INSTALAR_ASTRAL.exe'),*args],cwd=str(ROOT));return
    if system in ('Darwin','Linux'):
        subprocess.Popen(['sh',str(ROOT/'distribuicao/launch-posix.sh'),*args]);return
    raise RuntimeError('Sistema não suportado')
if __name__=='__main__': main()
