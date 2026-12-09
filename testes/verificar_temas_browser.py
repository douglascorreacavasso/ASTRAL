"""Chromium tests of real distributed HTML/CSS/JS and initial HTML from Python engine.
Uses set_content because the execution environment may block local HTTP navigation.
Storage is simulated; no native WebView or real Pyodide required.
Run with python testes/verificar_temas_browser.py (Playwright + Chromium required).
"""
import json, os, re, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'ASTRAL_PC'))
from astral import api_web
with tempfile.TemporaryDirectory() as data:
    api_web.criar(data)
    initial=json.loads(api_web.chamar('/api/astral/aba',json.dumps({'aba':'entrada','extra':{'modo':'simples'}})))['ok']

def markup(path, stored=None):
    text=path.read_text();base=path.parent
    def css(m):return '<style>'+ (base/m.group(1).split('?')[0]).read_text()+'</style>'
    text=re.sub(r'<link rel="stylesheet" href="([^"]+)">',css,text)
    text=re.sub(r'<script\b[^>]*>.*?</script>','',text,flags=re.S)
    text=text.replace('<p>Carregando…</p>',initial['html']).replace('id="quem">–','id="quem">'+initial['pessoa_nome'])
    text=text.replace('<div class="tools">','<div class="tools"><button class="mini">Ambientes • V4.0</button>')
    text=text.replace('<nav id="abas"></nav>','<nav id="abas"><button class="on">Entrada</button><button>Mapa</button><button>Aspectos</button></nav>')
    text=text.replace('</body>','<dialog open id="theme-test-dialog" style="position:static;margin:20px"><h2>Teste</h2><input value="Dados"><button class="mini">Fechar</button></dialog></body>')
    storage={'astral-tema-v32':stored} if stored else {}
    init='Object.defineProperty(window,"localStorage",{configurable:true,value:{data:'+json.dumps(storage)+',getItem(k){return this.data[k]??null},setItem(k,v){this.data[k]=String(v)}}});'
    theme=(base/('site/theme-v55.js' if path==ROOT/'index.html' else 'theme-v55.js')).read_text()
    return text.replace('</body>','<script>'+init+'\n'+theme+'</script></body>')

def lum(s):
    a=[int(x)/255 for x in re.findall(r'\d+',s)[:3]]
    return sum(w*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v,w in zip(a,[.2126,.7152,.0722]))
def contrast(a,b):
    x,y=sorted([lum(a),lum(b)]);return (y+.05)/(x+.05)

checks=0
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/lib/chromium/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    for path in [ROOT/'index.html',ROOT/'ASTRAL_PC/web/index.html',ROOT/'legado/PROGRAMA_V1/web/index.html']:
        for w,h in [(1664,915),(1200,820),(390,844),(320,640),(844,390)]:
            page=browser.new_page(viewport={'width':w,'height':h});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            page.set_content(markup(path))
            assert page.locator('.astral-theme-sphere').count()==10
            assert page.evaluate('document.querySelector(".astral-theme-spheres").nextElementSibling.matches(".tools")')
            names=page.evaluate('ASTRAL_THEMES.names')
            assert page.evaluate('ASTRAL_THEMES.active')=='Observatório'
            for name in names:
                button=page.get_by_role('button',name=name,exact=True)
                button.click()
                assert button.get_attribute('aria-pressed')=='true'
                assert page.locator('.astral-theme-sphere[aria-pressed="true"]').count()==1
                assert page.locator('.astral-theme-select').input_value()==name
                assert page.evaluate('localStorage.getItem("astral-tema-v32")')==name
                styles=page.evaluate('''()=>{const c=s=>getComputedStyle(document.querySelector(s));return [c('body').backgroundColor,c('header').backgroundColor,c('.entrada-cartao').backgroundColor,c('.entrada-cartao').color,c('.entrada-cartao b').color,c('input').backgroundColor,c('input').color,c('#theme-test-dialog').backgroundColor,c('#theme-test-dialog').color]}''')
                bg,panel,card,txt,accent,field,ftxt,dlg,dtxt=styles
                assert bg==field and panel==card and dlg==bg, (path,name,styles)
                assert contrast(card,txt)>=4.5 and contrast(card,accent)>=4.5 and contrast(field,ftxt)>=4.5 and contrast(dlg,dtxt)>=4.5,(path,name,styles)
                assert page.evaluate('document.querySelector(".astral-theme-spheres").getBoundingClientRect().right<=innerWidth+1'),(w,h,name)
                checks+=1
            page.locator('.astral-theme-select').select_option('Branco e ouro');assert page.evaluate('ASTRAL_THEMES.active')=='Branco e ouro'
            page.set_content(markup(path,'Neon'));assert page.evaluate('ASTRAL_THEMES.active')=='Neon'
            page.set_content(markup(path,'__proto__'));assert page.evaluate('ASTRAL_THEMES.active')=='Observatório'
            assert not errors,errors
            page.close()
    browser.close()
print(f'{checks} combinações tema × interface × resolução aprovadas; seletor, fallback e armazenamento simulado verificados.')
