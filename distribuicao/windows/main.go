// Native Windows GUI bootstrapper. No PowerShell scripts or policy overrides.
package main

import (
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"fmt"
	"io"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"syscall"
	"time"
	"unsafe"
)

var (
	user32                   = syscall.NewLazyDLL("user32.dll")
	kernel32                 = syscall.NewLazyDLL("kernel32.dll")
	shell32                  = syscall.NewLazyDLL("shell32.dll")
	comctl32                 = syscall.NewLazyDLL("comctl32.dll")
	gdi32                    = syscall.NewLazyDLL("gdi32.dll")
	msgbox                   = user32.NewProc("MessageBoxW")
	createWindow             = user32.NewProc("CreateWindowExW")
	sendMessage              = user32.NewProc("SendMessageW")
	setText                  = user32.NewProc("SetWindowTextW")
	defWindow                = user32.NewProc("DefWindowProcW")
	window, progress, status uintptr
	updates                  = make(chan update, 64)
	busy                     bool
	result                   error
	finished                 bool
	logPath                  string
)

type update struct {
	percent int
	text    string
	done    bool
	err     error
}
type point struct{ X, Y int32 }
type message struct {
	Hwnd           uintptr
	Message        uint32
	WParam, LParam uintptr
	Time           uint32
	Pt             point
	Private        uint32
}
type wndclass struct {
	Size, Style                        uint32
	Proc                               uintptr
	ClassExtra, WindowExtra            int32
	Instance, Icon, Cursor, Background uintptr
	MenuName, ClassName                *uint16
	SmallIcon                          uintptr
}

func wide(s string) *uint16 {
	p, _ := syscall.UTF16PtrFromString(strings.ReplaceAll(s, "\x00", "�"))
	return p
}
func file(path string) bool { s, e := os.Stat(path); return e == nil && s.Mode().IsRegular() }
func dir(path string) bool  { s, e := os.Stat(path); return e == nil && s.IsDir() }
func dialog(s string, flags uintptr) uintptr {
	r, _, _ := msgbox.Call(window, uintptr(unsafe.Pointer(wide(s))), uintptr(unsafe.Pointer(wide("ASTRAL — Instalação"))), flags|0x10000)
	return r
}
func fail(s string) {
	if logPath == "" {
		if local := os.Getenv("LOCALAPPDATA"); local != "" {
			base := filepath.Join(local, "ASTRAL-build")
			if os.MkdirAll(base, 0755) == nil {
				logPath = filepath.Join(base, "startup.log")
			}
		}
	}
	if logPath != "" {
		if f, e := os.OpenFile(logPath, os.O_CREATE|os.O_APPEND|os.O_WRONLY, 0600); e == nil {
			fmt.Fprintln(f, time.Now().Format(time.RFC3339), s)
			f.Close()
		}
		s += "\n\nRelatório: " + logPath
	}
	dialog(s, 0x10)
}
func installed(target string) bool {
	return file(filepath.Join(target, "ASTRAL.exe")) && file(filepath.Join(target, "_internal", "web", "index.html"))
}
func current(target string) bool {
	version, err := os.ReadFile(filepath.Join(target, "_internal", "web", "release-version.txt"))
	return installed(target) && err == nil && strings.TrimSpace(string(version)) == "5.7.1" && file(filepath.Join(target, "_internal", "web", "celestial-glass.webp"))
}
func launch(path string, connect bool) error {
	arg := ""
	if connect {
		arg = "--celular"
	}
	r, _, _ := shell32.NewProc("ShellExecuteW").Call(0, uintptr(unsafe.Pointer(wide("open"))), uintptr(unsafe.Pointer(wide(path))), uintptr(unsafe.Pointer(wide(arg))), uintptr(unsafe.Pointer(wide(filepath.Dir(path)))), 1)
	if r <= 32 {
		return fmt.Errorf("Windows não abriu %s (código %d). Verifique o aviso de segurança ou o arquivo.", path, r)
	}
	return nil
}
func stage(p int, s string) { updates <- update{percent: p, text: s} }
func run(log *os.File, cwd, exe string, args ...string) error {
	fmt.Fprintf(log, "\nExecutando: %s %q\n", exe, args)
	c := exec.Command(exe, args...)
	c.Dir = cwd
	c.Stdout = log
	c.Stderr = log
	c.SysProcAttr = &syscall.SysProcAttr{HideWindow: true, CreationFlags: 0x08000000}
	if e := c.Run(); e != nil {
		return fmt.Errorf("%s: %w", filepath.Base(exe), e)
	}
	return nil
}
func download(url, path, expected string) error {
	c := http.Client{Timeout: 15 * time.Minute, CheckRedirect: func(r *http.Request, prior []*http.Request) error {
		if r.URL.Scheme != "https" || len(prior) > 10 {
			return errors.New("redirecionamento não autorizado")
		}
		return nil
	}}
	r, e := c.Get(url)
	if e != nil {
		return e
	}
	defer r.Body.Close()
	if r.StatusCode != 200 {
		return fmt.Errorf("download: HTTP %d", r.StatusCode)
	}
	f, e := os.Create(path)
	if e != nil {
		return e
	}
	h := sha256.New()
	n, e := io.Copy(io.MultiWriter(f, h), io.LimitReader(r.Body, 150*1024*1024+1))
	closeErr := f.Close()
	if e != nil {
		return e
	}
	if closeErr != nil {
		return closeErr
	}
	if n > 150*1024*1024 {
		return errors.New("download maior que o permitido")
	}
	if expected != "" && hex.EncodeToString(h.Sum(nil)) != expected {
		return errors.New("SHA-256 do download não corresponde ao publicado")
	}
	return nil
}

// Verify publisher using the system's Authenticode implementation, without changing execution policy.
func microsoftSignature(log *os.File, path string) error {
	ps := filepath.Join(os.Getenv("SystemRoot"), "System32", "WindowsPowerShell", "v1.0", "powershell.exe")
	c := exec.Command(ps, "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", `$s=Get-AuthenticodeSignature -LiteralPath $env:ASTRAL_VERIFY_FILE; if($s.Status -ne 'Valid' -or $s.SignerCertificate.Subject -notmatch 'Microsoft Corporation'){exit 1}`)
	c.Env = append(os.Environ(), "ASTRAL_VERIFY_FILE="+path)
	c.Stdout = log
	c.Stderr = log
	c.SysProcAttr = &syscall.SysProcAttr{HideWindow: true, CreationFlags: 0x08000000}
	if e := c.Run(); e != nil {
		return fmt.Errorf("assinatura do WebView2 não validada: %w", e)
	}
	return nil
}
func webviewPresent(log *os.File) bool {
	reg := filepath.Join(os.Getenv("SystemRoot"), "System32", "reg.exe")
	const id = `{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}`
	for _, key := range []string{`HKLM\SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\` + id, `HKLM\SOFTWARE\Microsoft\EdgeUpdate\Clients\` + id, `HKCU\SOFTWARE\Microsoft\EdgeUpdate\Clients\` + id} {
		c := exec.Command(reg, "query", key, "/v", "pv")
		c.SysProcAttr = &syscall.SysProcAttr{HideWindow: true, CreationFlags: 0x08000000}
		b, e := c.Output()
		if e == nil {
			s := strings.Fields(string(b))
			if len(s) > 0 && s[len(s)-1] != "0.0.0.0" {
				return true
			}
		}
	}
	return false
}
func copyTree(src, dst string) error {
	return filepath.Walk(src, func(p string, i os.FileInfo, e error) error {
		if e != nil {
			return e
		}
		rel, e := filepath.Rel(src, p)
		if e != nil {
			return e
		}
		out := filepath.Join(dst, rel)
		if i.IsDir() {
			return os.MkdirAll(out, 0755)
		}
		if !i.Mode().IsRegular() {
			return fmt.Errorf("arquivo inesperado: %s", p)
		}
		return copyFile(p, out)
	})
}
func copyFile(src, dst string) error {
	in, e := os.Open(src)
	if e != nil {
		return e
	}
	defer in.Close()
	out, e := os.OpenFile(dst, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0644)
	if e != nil {
		return e
	}
	_, e = io.Copy(out, in)
	ce := out.Close()
	if e != nil {
		return e
	}
	return ce
}
func shortcuts(root, target string, log *os.File) {
	// Standard Windows shell links. A failure does not invalidate a completed installation.
	ps := filepath.Join(os.Getenv("SystemRoot"), "System32", "WindowsPowerShell", "v1.0", "powershell.exe")
	script := `$ErrorActionPreference='Stop'; $s=New-Object -ComObject WScript.Shell; $app=$env:ASTRAL_APP; $dir=Split-Path $app; $menu=Join-Path ([Environment]::GetFolderPath('Programs')) 'ASTRAL'; New-Item -ItemType Directory -Force -Path $menu|Out-Null; foreach($item in @(@{p=(Join-Path $menu 'ASTRAL.lnk');a=''},@{p=(Join-Path $menu 'ASTRAL Connect.lnk');a='--celular'},@{p=(Join-Path ([Environment]::GetFolderPath('DesktopDirectory')) 'ASTRAL.lnk');a=''},@{p=(Join-Path $env:ASTRAL_ROOT 'ASTRAL.lnk');a=''})){try{$l=$s.CreateShortcut($item.p);$l.TargetPath=$app;$l.WorkingDirectory=$dir;$l.Arguments=$item.a;$l.IconLocation="$app,0";$l.Save()}catch{Write-Warning $_}}`
	c := exec.Command(ps, "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", script)
	c.Env = append(os.Environ(), "ASTRAL_APP="+filepath.Join(target, "ASTRAL.exe"), "ASTRAL_ROOT="+root)
	c.Stdout = log
	c.Stderr = log
	c.SysProcAttr = &syscall.SysProcAttr{HideWindow: true, CreationFlags: 0x08000000}
	if e := c.Run(); e != nil {
		fmt.Fprintln(log, "Atalhos:", e)
	}
	if self, e := os.Executable(); e == nil && !file(filepath.Join(root, "ASTRAL.exe")) {
		if e = copyFile(self, filepath.Join(root, "ASTRAL.exe")); e != nil {
			fmt.Fprintln(log, "Lançador na pasta:", e)
		}
	}
}
func install(root, target, local string) error {
	job, e := os.MkdirTemp(filepath.Join(local, "ASTRAL-build", "jobs"), "install-")
	if e != nil {
		return e
	}
	logPath = filepath.Join(job, "install.log")
	log, e := os.Create(logPath)
	if e != nil {
		return e
	}
	defer log.Close()
	stage(5, "Verificando os arquivos do ASTRAL...")
	pc := filepath.Join(root, "ASTRAL_PC")
	if !file(filepath.Join(pc, "ASTRAL_PC.py")) || !file(filepath.Join(pc, "web", "astral.ico")) {
		return errors.New("Extraia o ZIP completo antes de instalar.")
	}
	if dir(target) {
		fmt.Fprintln(log, "Instalação anterior detectada; será preservada antes da substituição.")
	}
	// Use a known per-user Python runtime; never modify global PATH or security settings.
	pyr := filepath.Join(local, "ASTRAL-build", "Python313")
	python := filepath.Join(pyr, "python.exe")
	if !file(python) {
		stage(12, "Baixando Python oficial (SHA-256 verificado)...")
		pkg := filepath.Join(job, "python-3.13.17-amd64.exe")
		if e = download("https://www.python.org/ftp/python/3.13.17/python-3.13.17-amd64.exe", pkg, "5da012101ba2e17113a9a1cd901e9ce1441086f2b7ecb5de06ec94163899a190"); e != nil {
			return e
		}
		stage(27, "Instalando Python para este usuário...")
		if e = run(log, job, pkg, "/quiet", "InstallAllUsers=0", "Include_launcher=0", "Include_test=0", "Include_pip=1", "PrependPath=0", "TargetDir="+pyr); e != nil {
			return e
		}
		if !file(python) {
			return errors.New("Python não foi instalado")
		}
	}
	stage(32, "Verificando Microsoft WebView2...")
	if !webviewPresent(log) {
		pkg := filepath.Join(job, "MicrosoftEdgeWebview2Setup.exe")
		if e = download("https://go.microsoft.com/fwlink/p/?LinkId=2124703", pkg, ""); e != nil {
			return e
		}
		if e = microsoftSignature(log, pkg); e != nil {
			return e
		}
		if e = run(log, job, pkg, "/silent", "/install"); e != nil {
			return e
		}
	}
	stage(38, "Preparando bibliotecas e ambiente de compilação...")
	venv := filepath.Join(job, "venv")
	if e = run(log, job, python, "-m", "venv", venv); e != nil {
		return e
	}
	py := filepath.Join(venv, "Scripts", "python.exe")
	if e = run(log, job, py, "-m", "pip", "--isolated", "install", "--index-url", "https://pypi.org/simple", "--disable-pip-version-check", "pywebview==5.4", "pyinstaller==6.11.1", "pillow"); e != nil {
		return e
	}
	stage(60, "Gerando aplicativo ASTRAL.exe e ícone...")
	dist := filepath.Join(job, "dist")
	work := filepath.Join(job, "build")
	args := []string{"-m", "PyInstaller", "--noconfirm", "--clean", "--onedir", "--windowed", "--name", "ASTRAL", "--paths", pc, "--paths", filepath.Join(pc, "celular"), "--distpath", dist, "--workpath", work, "--specpath", work, "--icon", filepath.Join(pc, "web", "astral.ico"), "--collect-data", "webview", "--collect-submodules", "astral", "--hidden-import", "painel", "--hidden-import", "rede_local", "--hidden-import", "qr_simples", "--hidden-import", "celular"}
	for _, d := range []string{"web", "astral", "celular"} {
		args = append(args, "--add-data", filepath.Join(pc, d)+";"+d)
	}
	args = append(args, filepath.Join(pc, "ASTRAL_PC.py"))
	if e = run(log, job, py, args...); e != nil {
		return e
	}
	built := filepath.Join(dist, "ASTRAL")
	if !current(built) {
		return errors.New("Compilação não gerou o aplicativo completo")
	}
	stage(85, "Instalando aplicativo e criando atalhos...")
	if e = os.MkdirAll(filepath.Dir(target), 0755); e != nil {
		return e
	}
	staged, e := os.MkdirTemp(filepath.Dir(target), "ASTRAL-new-")
	if e != nil {
		return e
	}
	defer os.RemoveAll(staged)
	if e = copyTree(built, staged); e != nil {
		return e
	}
	// Preserve a partial prior installation; only replace it after a complete build.
	backup := ""
	if dir(target) {
		backup = target + "-backup-" + time.Now().Format("20060102-150405.000")
		if e = os.Rename(target, backup); e != nil {
			return fmt.Errorf("não foi possível preservar a instalação anterior: %w", e)
		}
		fmt.Fprintln(log, "Instalação anterior preservada:", backup)
	}
	if e = os.Rename(staged, target); e != nil {
		if backup != "" {
			if r := os.Rename(backup, target); r != nil {
				fmt.Fprintln(log, "Falha na recuperação automática; backup mantido:", backup, r)
			}
		}
		return e
	}
	// Preserve legacy data if the user's current data directory does not exist.
	if home, e := os.UserHomeDir(); e == nil {
		old := filepath.Join(pc, "DADOS")
		newData := filepath.Join(home, ".astral", "DADOS")
		if dir(old) && !dir(newData) {
			if es, e := os.ReadDir(old); e == nil {
				hasData := false
				for _, en := range es {
					if !strings.EqualFold(en.Name(), "LEIA-ME.txt") {
						hasData = true
						break
					}
				}
				if hasData {
					if e = copyTree(old, newData); e != nil {
						fmt.Fprintln(log, "Dados antigos continuam no diretório de origem; migração:", e)
					}
				}
			}
		}
	}
	shortcuts(root, target, log)
	fmt.Fprintln(log, "Instalação concluída.")
	for _, d := range []string{"venv", "dist", "build", "python-3.13.17-amd64.exe", "MicrosoftEdgeWebview2Setup.exe"} {
		_ = os.RemoveAll(filepath.Join(job, d))
	}
	stage(100, "Instalação concluída.")
	return nil
}
func wndproc(hwnd uintptr, m uint32, wp, lp uintptr) uintptr {
	switch m {
	case 0x0010:
		if busy {
			return 0
		}
		user32.NewProc("DestroyWindow").Call(hwnd)
		return 0
	case 0x0002:
		user32.NewProc("PostQuitMessage").Call(0)
		return 0
	case 0x0113:
		for {
			select {
			case u := <-updates:
				if u.done {
					result = u.err
					finished = true
					busy = false
					user32.NewProc("KillTimer").Call(hwnd, 1)
					user32.NewProc("DestroyWindow").Call(hwnd)
					return 0
				}
				sendMessage.Call(progress, 0x0402, uintptr(u.percent), 0)
				setText.Call(status, uintptr(unsafe.Pointer(wide(fmt.Sprintf("%d%% — %s", u.percent, u.text)))))
			default:
				return 0
			}
		}
	}
	r, _, _ := defWindow.Call(hwnd, uintptr(m), wp, lp)
	return r
}
func guiInstall(work func() error) error {
	runtime.LockOSThread()
	defer runtime.UnlockOSThread()
	comctl32.NewProc("InitCommonControls").Call()
	inst, _, _ := kernel32.NewProc("GetModuleHandleW").Call(0)
	icon, _, _ := user32.NewProc("LoadIconW").Call(inst, 1)
	cursor, _, _ := user32.NewProc("LoadCursorW").Call(0, 32512)
	cls := "ASTRALInstaller54"
	wc := wndclass{Size: uint32(unsafe.Sizeof(wndclass{})), Proc: syscall.NewCallback(wndproc), Instance: inst, Icon: icon, SmallIcon: icon, Cursor: cursor, Background: 16, ClassName: wide(cls)}
	atom, _, e := user32.NewProc("RegisterClassExW").Call(uintptr(unsafe.Pointer(&wc)))
	if atom == 0 {
		return fmt.Errorf("registrar janela: %v", e)
	}
	sw, _, _ := user32.NewProc("GetSystemMetrics").Call(0)
	sh, _, _ := user32.NewProc("GetSystemMetrics").Call(1)
	window, _, e = createWindow.Call(0, uintptr(unsafe.Pointer(wide(cls))), uintptr(unsafe.Pointer(wide("ASTRAL — Instalação"))), 0x10CA0000, uintptr(int(sw)/2-300), uintptr(int(sh)/2-125), 600, 250, 0, 0, inst, 0)
	if window == 0 {
		return fmt.Errorf("criar janela: %v", e)
	}
	title, _, _ := createWindow.Call(0, uintptr(unsafe.Pointer(wide("STATIC"))), uintptr(unsafe.Pointer(wide("Instalação do ASTRAL"))), 0x50000000, 24, 22, 540, 32, window, 0, inst, 0)
	progress, _, _ = createWindow.Call(0, uintptr(unsafe.Pointer(wide("msctls_progress32"))), 0, 0x50000001, 24, 72, 540, 24, window, 0, inst, 0)
	status, _, _ = createWindow.Call(0, uintptr(unsafe.Pointer(wide("STATIC"))), uintptr(unsafe.Pointer(wide("0% — Preparando..."))), 0x50000000, 24, 112, 540, 62, window, 0, inst, 0)
	if progress == 0 || status == 0 {
		user32.NewProc("DestroyWindow").Call(window)
		window = 0
		return errors.New("Falha ao criar controles de progresso")
	}
	font, _, _ := gdi32.NewProc("GetStockObject").Call(17)
	for _, h := range []uintptr{title, status} {
		sendMessage.Call(h, 0x0030, font, 1)
	}
	sendMessage.Call(progress, 0x0406, 0, 100)
	busy = true
	finished = false
	timer, _, _ := user32.NewProc("SetTimer").Call(window, 1, 150, 0)
	if timer == 0 {
		return errors.New("Falha ao iniciar atualização de progresso")
	}
	go func() {
		defer func() {
			if x := recover(); x != nil {
				updates <- update{done: true, err: fmt.Errorf("erro interno: %v", x)}
			}
		}()
		err := work()
		updates <- update{done: true, err: err}
	}()
	var msg message
	for {
		r, _, _ := user32.NewProc("GetMessageW").Call(uintptr(unsafe.Pointer(&msg)), 0, 0, 0)
		if int32(r) <= 0 {
			break
		}
		user32.NewProc("TranslateMessage").Call(uintptr(unsafe.Pointer(&msg)))
		user32.NewProc("DispatchMessageW").Call(uintptr(unsafe.Pointer(&msg)))
	}
	window = 0
	if !finished {
		return errors.New("Janela encerrada inesperadamente")
	}
	return result
}
func main() {
	// Win32 mutex ownership is tied to the OS thread, as is the message loop.
	runtime.LockOSThread()
	code := 0
	defer func() {
		if x := recover(); x != nil {
			fail(fmt.Sprint(x))
			code = 1
		}
		os.Exit(code)
	}()
	self, e := os.Executable()
	if e != nil {
		fail(e.Error())
		code = 1
		return
	}
	root := filepath.Dir(self)
	local := os.Getenv("LOCALAPPDATA")
	if local == "" {
		fail("LOCALAPPDATA não encontrado.")
		code = 1
		return
	}
	target := filepath.Join(local, "Programs", "ASTRAL")
	app := filepath.Join(target, "ASTRAL.exe")
	connect := strings.EqualFold(filepath.Base(self), "ABRIR_ASTRAL_CELULAR.exe")
	for _, a := range os.Args[1:] {
		if a == "--self-test-gui" {
			e = guiInstall(func() error {
				stage(25, "Teste de interface, sem instalar")
				time.Sleep(300 * time.Millisecond)
				stage(100, "Teste concluído")
				time.Sleep(300 * time.Millisecond)
				return nil
			})
			if e != nil {
				code = 1
			}
			return
		}
		if a == "--celular" {
			connect = true
		}
	}
	if installed(target) && current(target) {
		if e = launch(app, connect); e != nil {
			fail(e.Error())
			code = 1
		}
		return
	}
	if !file(filepath.Join(root, "ASTRAL_PC", "ASTRAL_PC.py")) {
		fail("Extraia todos os arquivos do ZIP antes de executar.")
		code = 1
		return
	}
	if installed(target) {
		if dialog("Deseja atualizar o ASTRAL para 5.7.1?\n\nFeche a janela do ASTRAL antes de continuar. Seus mapas e dados serão preservados. A atualização requer internet.", 0x24) != 6 {
			return
		}
	} else if dialog("Deseja instalar o ASTRAL neste dispositivo?\n\nA primeira instalação baixa Python e bibliotecas oficiais e prepara o aplicativo desktop. Requer internet. Uma instalação anterior será preservada antes da substituição.", 0x24) != 6 {
		return
	}
	if e = os.MkdirAll(filepath.Join(local, "ASTRAL-build", "jobs"), 0755); e != nil {
		fail(e.Error())
		code = 1
		return
	}
	// Native mutex is released by Windows even if the installer crashes.
	lock, _, err := kernel32.NewProc("CreateMutexW").Call(0, 0, uintptr(unsafe.Pointer(wide(`Local\ASTRAL.Install.V54`))))
	if lock == 0 {
		fail(fmt.Sprintf("Não foi possível proteger a instalação: %v", err))
		code = 1
		return
	}
	defer kernel32.NewProc("CloseHandle").Call(lock)
	wait, _, _ := kernel32.NewProc("WaitForSingleObject").Call(lock, 0)
	if wait != 0 && wait != 0x80 {
		fail("Já existe uma instalação em andamento.")
		code = 1
		return
	}
	defer kernel32.NewProc("ReleaseMutex").Call(lock)
	// Another instance might have completed the installation while this user was confirming.
	if installed(target) && current(target) {
		if e = launch(app, connect); e != nil {
			fail(e.Error())
			code = 1
		}
		return
	}
	if e = guiInstall(func() error { return install(root, target, local) }); e != nil {
		fail("Instalação não concluída: " + e.Error())
		code = 1
		return
	}
	if e = launch(app, connect); e != nil {
		fail(e.Error())
		code = 1
	}
}
