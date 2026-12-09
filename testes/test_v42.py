import unittest, sys, threading, http.client
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ASTRAL_PC'/'celular'))
import celular
class Base(BaseHTTPRequestHandler):
 def log_message(self,*a): pass
 def do_GET(self): self._enviar(200,'ok')
 def do_POST(self): self._enviar(200,'ok')
class Connect(unittest.TestCase):
 def setUp(self):
  self.gate=celular.criar_gate(Base,'ASTRAL','123456','x'); self.srv=ThreadingHTTPServer(('127.0.0.1',0),self.gate); self.port=self.srv.server_port; self.t=threading.Thread(target=self.srv.serve_forever,daemon=True); self.t.start()
 def tearDown(self): self.srv.shutdown();self.srv.server_close();self.t.join()
 def req(self,method,path,body=None,cookie=None,origin=None):
  c=http.client.HTTPConnection('127.0.0.1',self.port,timeout=3); h={};
  if method=='POST': h['Origin']=origin or f'http://127.0.0.1:{self.port}'
  if cookie: h['Cookie']=cookie
  c.request(method,path,body,h);r=c.getresponse(); result=(r.status,r.getheader('Set-Cookie'));r.read();c.close();return result
 def login(self):
  code,cookie=self.req('POST','/entrar','pin=123456');self.assertEqual(code,303);self.assertIn('HttpOnly',cookie);return cookie.split(';')[0]
 def test_sessions(self):
  a,b=self.login(),self.login();self.assertNotEqual(a,b);self.assertEqual(self.req('GET','/',cookie=a)[0],200);self.req('POST','/sair',cookie=a);self.assertEqual(self.req('GET','/',cookie=a)[0],302);self.assertEqual(self.req('GET','/',cookie=b)[0],200);self.gate.revogar_todas();self.assertEqual(self.req('GET','/',cookie=b)[0],302)
 def test_rate(self):
  for _ in range(5): self.assertEqual(self.req('POST','/entrar','pin=000000')[0],403)
  self.assertEqual(self.req('POST','/entrar','pin=123456')[0],429)
 def test_origin(self): self.assertEqual(self.req('POST','/entrar','pin=123456',origin='https://evil.example')[0],403)
 def test_private(self):
  for ip in ('127.0.0.1','192.168.1.4','100.64.1.5'): self.assertTrue(celular.privado(ip))
  for ip in ('8.8.8.8','192.0.2.1','169.254.1.1'): self.assertFalse(celular.privado(ip))
 def test_unauth(self): self.assertEqual(self.req('POST','/api/astral/acao','{}')[0],401)
