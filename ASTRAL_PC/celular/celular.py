# -*- coding: utf-8 -*-
"""ACESSO PELO CELULAR (06/12/2026, Claude: infraestrutura). Peça COMUM dos programas do doug que rodam no navegador local (ASTRAL, Tarô, ...).

O programa continua rodando NO COMPUTADOR (efemérides, grafo, banco, microfone do PC...). O celular só abre a tela, pelo wi-fi de casa:
  python main.py --celular      (ou INICIAR_CELULAR.bat)
  → além da porta de sempre (só deste computador), abre uma SEGUNDA porta na rede local, protegida por um PIN de 6 dígitos que o próprio programa
    mostra na tela do computador. O PIN é NOVO toda vez que o programa abre. Digitou o PIN, o celular fica lembrado (cookie) até o programa fechar.
Regras de segurança (nada vai para a internet; nada aberto sem PIN):
  • só aceita aparelhos da rede de casa (endereços privados 192.168.x.x, 10.x.x.x, 172.16-31.x.x); qualquer outro endereço é recusado;
  • sem o cookie, só existe a tela do PIN; 5 PINs errados bloqueiam aquele aparelho por 5 minutos;
  • não libera rotas que mexem no computador (abrir pastas);
  • a porta de rede só existe enquanto o programa roda com --celular; sem a opção, tudo continua como antes (só 127.0.0.1).
O módulo não depende do programa: recebe o servidor já criado (srv) e usa a mesma classe de pedidos."""
import hashlib
import hmac
import ipaddress
import json
import os
import secrets
import socket
import ssl
import threading
import time
from http.server import ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse
from http.cookies import SimpleCookie

BLOQUEADAS = ('/api/abrir_pasta',)
TENTATIVAS, BLOQUEIO_S, VALIDADE_S = 5, 300, 12 * 3600
PAGINA_PIN = """<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="theme-color" content="#0d0a16"><title>{nome}</title>
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#15101f;color:#f2edf7;font-family:system-ui,sans-serif}}
form{{width:min(22rem,90vw);padding:1.2rem;border-radius:1rem;border:1px solid rgba(232,207,150,.4);background:rgba(255,255,255,.05);text-align:center}}
h1{{font-size:1.3rem;color:#e8cf96;margin:.2rem 0 .6rem}}p{{color:#c3b9d1;margin:.3rem 0 .8rem}}
input{{width:100%;font-size:1.8rem;letter-spacing:.5rem;text-align:center;padding:.5rem;border-radius:.6rem;border:1px solid rgba(232,207,150,.4);background:#0d0a16;color:#fff}}
button{{margin-top:.8rem;width:100%;font-size:1.1rem;padding:.7rem;border:0;border-radius:.6rem;background:#cbb6e8;color:#241f2c}}.e{{color:#e8b0b0}}</style></head>
<body><form method="post" action="/entrar"><h1>{nome}</h1><p>Digite o PIN que aparece na tela do computador.</p>
<input name="pin" inputmode="numeric" pattern="[0-9]*" maxlength="6" autocomplete="one-time-code" autofocus><p class="e">{erro}</p><button>Entrar</button></form></body></html>"""


def ip_local():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('10.255.255.255', 1))                         # não envia nada: só descobre qual placa de rede o Windows usaria
        return s.getsockname()[0]
    except OSError:
        try:
            return socket.gethostbyname(socket.gethostname())
        except OSError:
            return '127.0.0.1'
    finally:
        s.close()


def privado(ip):
    try:
        a = ipaddress.ip_address(ip)
    except ValueError:
        return False
    return a.is_loopback or any(a.version == n.version and a in n for n in map(ipaddress.ip_network, ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16", "100.64.0.0/10", "fc00::/7")))


def _chaves(arq):
    """PIN e segredo NOVOS a cada vez que o programa abre (pedido do doug, 06/12): nunca um PIN fixo. O arquivo só serve para o painel do PC mostrar o
    PIN da vez; o segredo novo também invalida o cookie de celulares que entraram na abertura anterior (precisam digitar o PIN novo)."""
    d = {'pin': f'{secrets.randbelow(10 ** 6):06d}', 'segredo': secrets.token_hex(32)}
    try:
        os.makedirs(os.path.dirname(arq), exist_ok=True)
        with open(arq, 'w', encoding='utf-8') as f:
            json.dump({'pin': d['pin']}, f)
    except OSError:
        pass
    return d


def _token(segredo):
    return hmac.new(segredo.encode(), b'celular-v1', hashlib.sha256).hexdigest()


def criar_gate(base, nome, pin, segredo):
    """devolve uma classe de pedidos que só deixa passar quem tem o cookie certo, vindo de endereço privado"""
    sessoes = {}
    erros = {}
    trava = threading.Lock()
    pin_ate = time.monotonic() + 900
    globais = []
    tls = bool(os.environ.get('ASTRAL_TLS_CERT') and os.environ.get('ASTRAL_TLS_KEY'))

    class Gate(base):
        def end_headers(self):
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Referrer-Policy', 'no-referrer')
            self.send_header('X-Frame-Options', 'DENY')
            super().end_headers()

        def _enviar(self, codigo, corpo, tipo='text/html; charset=utf-8', extra=()):
            b = corpo.encode('utf-8') if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header('Content-Type', tipo)
            self.send_header('Content-Length', str(len(b)))
            self.send_header('Cache-Control', 'no-store')
            for k, v in extra:
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(b)

        def _cookie(self):
            try:
                c = SimpleCookie(self.headers.get('Cookie', ''))
                return c['cel'].value if 'cel' in c else ''
            except Exception:
                return ''

        def _cookie_ok(self):
            with trava:
                return sessoes.get(self._cookie(), 0) > time.monotonic()

        def _cookie_header(self, token, idade):
            return f'cel={token}; Path=/; Max-Age={idade}; HttpOnly; SameSite=Strict' + ('; Secure' if tls else '')

        def _porteiro(self, metodo):
            ip = self.client_address[0]
            if not privado(ip):
                self._enviar(403, 'Rede privada ou VPN autorizada apenas.')
                return False
            if metodo == 'POST':
                origem = self.headers.get('Origin')
                esperada = ('https://' if tls else 'http://') + (self.headers.get('Host') or '')
                if origem != esperada or self.headers.get('Sec-Fetch-Site') == 'cross-site':
                    self._enviar(403, 'Origem não autorizada.')
                    return False
            caminho = urlparse(self.path).path
            if caminho in BLOQUEADAS:
                self._enviar(403, 'Indisponível pelo celular.')
                return False
            if caminho == '/entrar':
                if metodo == 'POST':
                    return self._entrar(ip)
                self._enviar(200, PAGINA_PIN.format(nome=nome, erro=''))
                return False
            if caminho == '/sair' and metodo == 'POST':
                with trava:
                    sessoes.pop(self._cookie(), None)
                self._enviar(303, '', extra=(('Set-Cookie', self._cookie_header('', 0)), ('Location', '/entrar')))
                return False
            if self._cookie_ok():
                return True
            if metodo == 'GET' and not caminho.startswith('/api/'):
                self._enviar(302, '', extra=(('Location', '/entrar'),))
            else:
                self._enviar(401, '{"erro":"digite o PIN"}', 'application/json; charset=utf-8')
            return False

        def _entrar(self, ip):
            try:
                tam = int(self.headers.get('Content-Length') or 0)
                if not 0 < tam <= 200:
                    self._enviar(400, 'Pedido inválido.')
                    return False
                digitado = (parse_qs(self.rfile.read(tam).decode('utf-8')).get('pin') or [''])[0].strip()
            except (ValueError, OSError):
                digitado = ''
            agora = time.monotonic()
            with trava:
                globais[:] = [t for t in globais if agora-t < BLOQUEIO_S]
                for k in list(erros):
                    if agora-erros[k][1] >= BLOQUEIO_S:
                        erros.pop(k)
                for k in list(sessoes):
                    if sessoes[k] <= agora:
                        sessoes.pop(k)
                n = erros.get(ip, (0, 0))[0]
                if agora >= pin_ate:
                    codigo, msg = 403, 'PIN expirado. Reinicie o ASTRAL no PC.'
                elif n >= TENTATIVAS or len(globais) >= 30:
                    codigo, msg = 429, 'Muitas tentativas. Espere cinco minutos.'
                elif hmac.compare_digest(digitado.encode(), pin.encode()) and len(sessoes) < 32:
                    token = secrets.token_urlsafe(32)
                    sessoes.pop(self._cookie(), None)
                    sessoes[token] = agora + VALIDADE_S
                    erros.pop(ip, None)
                    codigo, msg = 303, token
                else:
                    erros[ip] = (n+1, agora)
                    globais.append(agora)
                    codigo, msg = 403, 'PIN errado ou limite de sessões atingido.'
            if codigo == 303:
                self._enviar(303, '', extra=(('Set-Cookie', self._cookie_header(msg, VALIDADE_S)), ('Location', '/')))
            else:
                self._enviar(codigo, PAGINA_PIN.format(nome=nome, erro=msg))
            return False

        def do_GET(self):
            if self._porteiro('GET'):
                super().do_GET()

        def do_POST(self):
            if self._porteiro('POST'):
                super().do_POST()

    Gate.revogar_todas = staticmethod(lambda: revogar())
    def revogar():
        with trava:
            sessoes.clear()
    Gate.acesso_remoto = True
    return Gate


def ligar(srv, nome, pasta_dados, porta, host='0.0.0.0'):
    """abre a porta da rede local (porta+1000 se não for dada outra) com o mesmo programa atrás do porteiro; devolve {'url','pin','servidor'}"""
    d = _chaves(os.path.join(pasta_dados, '_celular.json'))
    porta_cel = int(os.environ.get('CELULAR_PORTA') or (porta + 1000))
    gate = criar_gate(srv.RequestHandlerClass, nome, d['pin'], d['segredo'])
    ThreadingHTTPServer.daemon_threads = True
    host = os.environ.get('ASTRAL_CONNECT_HOST', host)
    cert, key = os.environ.get('ASTRAL_TLS_CERT'), os.environ.get('ASTRAL_TLS_KEY')
    if bool(cert) != bool(key):
        raise ValueError('Informe certificado e chave TLS juntos.')
    ctx = None
    if cert:
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        ctx.load_cert_chain(cert, key)
    s2 = ThreadingHTTPServer((host, porta_cel), gate)
    if ctx:
        s2.socket = ctx.wrap_socket(s2.socket, server_side=True)
    threading.Thread(target=s2.serve_forever, daemon=True).start()
    url = os.environ.get('ASTRAL_CONNECT_URL') or f'{"https" if cert else "http"}://{ip_local() if host == "0.0.0.0" else host}:{porta_cel}/'
    info = {'url': url, 'pin': d['pin'], 'servidor': s2}
    print(f'[{nome}] CELULAR: abra {url} no navegador do celular (mesmo wi-fi) e digite o PIN {d["pin"]}', flush=True)
    try:
        with open(os.path.join(pasta_dados, 'CELULAR_ENDERECO.txt'), 'w', encoding='utf-8') as f:
            f.write(f'{nome}\nEndereço no celular: {url}\nPIN: {d["pin"]}\n(Mesmo wi-fi do computador. O PIN muda toda vez que o programa abre; PIN válido por 15 minutos; sessão de até 12 horas.)\n')
    except OSError:
        pass
    return info
