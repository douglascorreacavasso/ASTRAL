"""Structural and source contract tests; Win32 smoke test is separate, runs on Windows CI."""
import hashlib, sys, unittest, struct, plistlib, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'distribuicao/windows'))
from verify_icon import check
ALIASES=('INSTALAR_ASTRAL.exe','ASTRAL.exe','ABRIR_ASTRAL.exe','ABRIR_ASTRAL_CELULAR.exe')
class SetupContract(unittest.TestCase):
    def test_windows_gui_icons_and_aliases(self):
        primary=(ROOT/ALIASES[0]).read_bytes()
        for name in ALIASES:
            exe=ROOT/name;self.assertEqual(exe.read_bytes(),primary)
            self.assertEqual(check(exe,ROOT/'ASTRAL_PC/web/astral.ico'),9)
            b=exe.read_bytes();pe=struct.unpack_from('<I',b,60)[0]
            self.assertEqual(struct.unpack_from('<H',b,pe+4)[0],0x8664)
    def test_root_windows_bats(self):
        for name in ('ASTRAL.bat','ABRIR_ASTRAL.bat','ABRIR_ASTRAL_CELULAR.bat'):
            s=(ROOT/name).read_text().lower()
            for key in ('%~dp0instalar_astral.exe','if not exist','start "" /d "%~dp0."','if errorlevel 1','startup.log','messagebox'):
                self.assertIn(key,s)
            self.assertNotRegex(s,r'\b(set /p|pause|executionpolicy)\b')
            if 'CELULAR' in name:self.assertIn('--celular',s)
    def test_generator_contract(self):
        s=(ROOT/'GERAR_INSTALADOR.bat').read_text().lower()
        self.assertIn('distribuicao\\build.py',s)
        self.assertNotRegex(s,r'\b(pause|executionpolicy)\b')
    def test_native_gui_consent_and_progress_contract(self):
        s=(ROOT/'distribuicao/windows/main.go').read_text()
        for key in ('MessageBoxW','CreateWindowExW','msctls_progress32','Deseja instalar','guiInstall','SetTimer','GetMessageW','DispatchMessageW','stage(100','Get-AuthenticodeSignature','sha256.New','--self-test-gui'):
            self.assertIn(key,s)
        self.assertNotIn('Setup.ps1',s);self.assertNotIn('ExecutionPolicy',s)
        self.assertLess(s.index('if installed(target)',s.index('func main()')),s.index('if dialog("Deseja instalar'))
        self.assertLess(s.index('if dialog("Deseja instalar'),s.index('guiInstall(func() error { return install'))
    def test_native_connect_and_existing_install(self):
        s=(ROOT/'distribuicao/windows/main.go').read_text()
        for key in ('ABRIR_ASTRAL_CELULAR.exe','--celular','ShellExecuteW','LOCALAPPDATA','_internal','CreateMutexW','ReleaseMutex','LockOSThread','startup.log'):
            self.assertIn(key,s)
    def test_safe_partial_install(self):
        s=(ROOT/'distribuicao/windows/main.go').read_text()
        self.assertIn('os.Rename(target, backup)',s);self.assertIn('os.Rename(backup, target)',s)
        self.assertNotIn('os.RemoveAll(target)',s);self.assertIn('SHA-256',s)
        self.assertIn('https://pypi.org/simple',s);self.assertIn('Microsoft Corporation',s)
    def test_mac_bundle(self):
        d=ROOT/'INSTALAR_ASTRAL.app/Contents';p=plistlib.loads((d/'Info.plist').read_bytes())
        self.assertTrue((d/'MacOS'/p['CFBundleExecutable']).is_file());self.assertEqual((d/'Resources/astral.icns').read_bytes(),(ROOT/'ASTRAL_PC/web/astral.icns').read_bytes())
    def test_linux_elf(self):
        b=(ROOT/'INSTALAR_ASTRAL_LINUX').read_bytes();self.assertEqual(b[:5],b'\x7fELF\x02');self.assertEqual(struct.unpack_from('<H',b,18)[0],62)
    def test_public_download_package(self):
        with zipfile.ZipFile(ROOT/'site/publico/ASTRAL_para_PC.zip') as z:
            self.assertIsNone(z.testzip());names=set(z.namelist())
            for n in (*ALIASES,'ASTRAL.bat','distribuicao/windows/main.go','INSTALAR_ASTRAL.app/Contents/Info.plist','INSTALAR_ASTRAL_LINUX','distribuicao/posix_gui.py','ASTRAL_PC/web/astral.ico','docs/PUBLICACAO_WINDOWS_SEGURA.md','SHA256SUMS_WINDOWS.txt'):
                self.assertIn(n,names);self.assertEqual(z.read(n),(ROOT/n).read_bytes())
            self.assertNotIn('distribuicao/windows/Setup.ps1',names)
            self.assertFalse(any('/__pycache__/' in n or ('/DADOS/' in n and not n.endswith('/LEIA-ME.txt')) for n in names))
    def test_release_workflow_and_checksums(self):
        workflow=(ROOT/'.github/workflows/build-astral.yml').read_text();self.assertIn('--self-test-gui',workflow);self.assertIn('WaitForExit(30000)',workflow)
        self.assertIn('Get-FileHash -Algorithm SHA256',workflow)
        for line in (ROOT/'SHA256SUMS_WINDOWS.txt').read_text().splitlines():
            digest,name=line.split('  ',1);self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest)
if __name__=='__main__':unittest.main()
