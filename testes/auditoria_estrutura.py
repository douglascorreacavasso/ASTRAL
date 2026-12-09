"""Four deterministic adversarial test profiles, 250,000 cases each.
No autonomous agents, external requests or independent ephemeris validation.
"""
import json, math, random, re, sys, zipfile, posixpath, hashlib
from pathlib import Path
from urllib.parse import urljoin, urlsplit, unquote
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'ASTRAL_PC'))
from astral.laboratorio_v3 import dist
class Links(HTMLParser):
 def __init__(self): super().__init__(); self.links=[]
 def handle_starttag(self,tag,attrs):
  self.links.extend(v for k,v in attrs if k in ('src','href') and v and not v.startswith(('#','http:','https:')))
links=[]
for file in ('index.html','download.html'):
 p=Links();p.feed((ROOT/file).read_text());links+=p.links
manifest=json.loads((ROOT/'manifest.json').read_text());links += [x['src'] for x in manifest['icons']]
links += json.loads(re.search(r'const CORE=(\[.*?\]);',(ROOT/'sw.js').read_text()).group(1))
links += ['site/astral-worker.js?v=5.1','site/publico/astral_pacote.zip?v=5.1.0']
files={p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*') if p.is_file()}
assert all(urlsplit(x).path in files or x=='./' for x in links),links
with zipfile.ZipFile(ROOT/'site/publico/astral_pacote.zip') as z:
 assert z.testzip() is None
 entries=z.namelist(); assert all(n.startswith('astral/') and '..' not in n.split('/') for n in entries)
 for n in entries: assert z.read(n)==(ROOT/'ASTRAL_PC'/n).read_bytes(),n
with zipfile.ZipFile(ROOT/'site/publico/ASTRAL_para_PC.zip') as z:
 assert z.testzip() is None
 for n in z.namelist(): assert z.read(n)==(ROOT/n).read_bytes(),n
 assert 'ABRIR_ASTRAL.bat' in z.namelist()
# Profile A: actual public URLs under randomized GitHub project paths.
rng=random.Random(51); count={}
for i in range(250000):
 prefix=f'/repo-{rng.randrange(10000000):x}/' if i%2 else '/'; link=links[i%len(links)]
 base='https://example.github.io'+prefix; path=urlsplit(urljoin(base,link)).path
 assert path.startswith(prefix); local=path[len(prefix):] or 'index.html'; assert local in files,(link,path)
count['A_rotas_publicas']=250000
# Profile B: relative path normalization, including percent-encoded segments and queries.
# This is a model of the deployment path contract, not an HTTP penetration test.
public={'index.html','download.html','manifest.json','sw.js','.nojekyll'}|{x for x in files if x.startswith('site/')}
for i in range(250000):
 target=links[i%len(links)]; local=urlsplit(target).path; local='index.html' if local=='./' else local
 prefix=f'/p{i:x}/'; kind=i%5
 if kind==0: raw=prefix+'../ASTRAL_PC/DADOS/private.json'
 elif kind==1: raw=prefix+'%2e%2e/legado/private.json'
 elif kind==2: raw=prefix+'site/../../private.json'
 elif kind==3: raw=prefix+'./'+local+'?v='+str(i)
 else: raw=prefix+local
 path=posixpath.normpath(unquote(urlsplit(raw).path)); valid=path.startswith(prefix) and path[len(prefix):] in public
 assert valid==(kind>=3),(raw,path)
count['B_modelo_isolamento']=250000
# Profile C: angular invariants on actual engine after relocation.
for i in range(250000):
 a,b,r=(rng.uniform(-720,720) for _ in range(3)); d=dist(a,b)
 assert 0<=d<=180 and abs(d-dist(b,a))<1e-9 and abs(d-dist(a+r,b+r))<1e-9
count['C_motor_angular']=250000
# Profile D: root and worker package URL resolution, randomized query/branch names.
for i in range(250000):
 base=f'https://example.github.io/astral-{i:x}/'; worker=urljoin(base,'site/astral-worker.js?v=5.1'); asset=urljoin(worker,'publico/astral_pacote.zip?v='+str(i))
 assert urlsplit(asset).path==f'/astral-{i:x}/site/publico/astral_pacote.zip'; assert 'site/publico/astral_pacote.zip' in files
count['D_worker_pacote']=250000
print(json.dumps({'perfis':count,'total':sum(count.values()),'resultado':'aprovado','referencias':len(links)},ensure_ascii=False,indent=2))
