"""Compile Windows bootstrap with the existing Go source and apply the native multi-size ICO.
Usage: py -3.14 scripts/build_bootstrap_celestial.py PATH_TO_GO_EXE PATH_TO_STAGING
Build staging is private; only the generated executables are copied to repository root.
"""
import os, sys, pathlib, subprocess, struct, ctypes, hashlib, shutil
from ctypes import wintypes
root=pathlib.Path(__file__).resolve().parents[1]
go=pathlib.Path(sys.argv[1]).resolve();stage=pathlib.Path(sys.argv[2]).resolve();stage.mkdir(exist_ok=False)
icon=root/'ASTRAL_PC/web/astral.ico'
env=dict(os.environ,GOOS='windows',GOARCH='amd64',CGO_ENABLED='0',GO111MODULE='off',GOPROXY='off',GOSUMDB='off',GOTOOLCHAIN='local',GOCACHE=os.environ.get('ASTRAL_GO_CACHE',str(stage/'gocache')),GOPATH=str(stage/'gopath'),GOMAXPROCS='1')
exe=stage/'ASTRAL-bootstrap.exe'
subprocess.run([str(go),'build','-trimpath','-ldflags=-H=windowsgui -s -w','-o',str(exe),str(root/'distribuicao/windows/main.go')],env=env,cwd=stage,check=True)
dll=ctypes.WinDLL('kernel32',use_last_error=True)
dll.BeginUpdateResourceW.argtypes=[wintypes.LPCWSTR,wintypes.BOOL];dll.BeginUpdateResourceW.restype=wintypes.HANDLE
dll.UpdateResourceW.argtypes=[wintypes.HANDLE,ctypes.c_void_p,ctypes.c_void_p,wintypes.WORD,ctypes.c_void_p,wintypes.DWORD];dll.UpdateResourceW.restype=wintypes.BOOL
dll.EndUpdateResourceW.argtypes=[wintypes.HANDLE,wintypes.BOOL];dll.EndUpdateResourceW.restype=wintypes.BOOL
data=icon.read_bytes();n=struct.unpack_from('<H',data,4)[0];group=struct.pack('<HHH',0,1,n)
handle=dll.BeginUpdateResourceW(str(exe),True)
if not handle:raise ctypes.WinError(ctypes.get_last_error())
try:
 def add(typ,rid,payload):
  buf=ctypes.create_string_buffer(payload)
  if not dll.UpdateResourceW(handle,typ,rid,1033,buf,len(payload)):raise ctypes.WinError(ctypes.get_last_error())
 for i in range(n):
  w,h,c,r,p,b,l,o=struct.unpack_from('<BBBBHHII',data,6+16*i)
  add(3,i+1,data[o:o+l]);group+=struct.pack('<BBBBHHIH',w,h,c,r,p,b,l,i+1)
 add(14,1,group)
except BaseException:
 dll.EndUpdateResourceW(handle,True);raise
if not dll.EndUpdateResourceW(handle,False):raise ctypes.WinError(ctypes.get_last_error())
subprocess.run([sys.executable,str(root/'distribuicao/windows/verify_icon.py'),str(exe),str(icon)],check=True)
for name in ['ASTRAL.exe','ABRIR_ASTRAL.exe','ABRIR_ASTRAL_CELULAR.exe','INSTALAR_ASTRAL.exe']:shutil.copy2(exe,root/name)
print('launcher SHA256:',hashlib.sha256(exe.read_bytes()).hexdigest(), 'icons:',n)
