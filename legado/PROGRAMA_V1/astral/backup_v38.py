"""Restore local, por substituição dos arquivos presentes, com prévia e cópia de segurança."""
import datetime as dt, json, math, os, tempfile, hashlib
from .laboratorio_v34 import backup
NAMES={'pessoas.json':list,'config.json':dict,'diario_v33.json':list,'aulas.json':dict,'exercicios.json':dict,'pesos.json':dict,'pesos_frases.json':dict,'sugestoes.json':list,'feedback_v35.json':dict}
DEFAULT={'casas':'placidus','particulas':True,'aspectos_menores':True,'nomes':False,'fator_orbe':1.0}
def require(x,msg):
    if not x: raise ValueError(msg)
def number(x): return type(x) in (int,float) and math.isfinite(x)
def validate(b):
    require(isinstance(b,dict) and b.get('formato') in ('astral-backup-v34','astral-backup-v38'),'Formato de backup inválido.')
    fs=b.get('arquivos'); require(isinstance(fs,dict) and 'pessoas.json' in fs and set(fs)<=set(NAMES),'Arquivos desconhecidos ou cadastro ausente.')
    raw=json.dumps(fs,ensure_ascii=False,allow_nan=False,sort_keys=True); require(len(raw.encode())<=3_000_000,'Backup excede 3 MB.')
    for n,v in fs.items(): require(type(v) is NAMES[n],f'Tipo inválido: {n}')
    ids=set()
    for p in fs['pessoas.json']:
        require(isinstance(p,dict) and all(isinstance(p.get(k),str) and p[k] for k in ('id','nome','data')),'Cadastro inválido.')
        require(p['id'] not in ids and len(p['id'])<=128 and len(p['nome'])<=120,'ID duplicado ou texto longo.'); ids.add(p['id'])
        dt.date.fromisoformat(p['data']); require(not p.get('hora') or isinstance(p['hora'],str) and len(p['hora'])==5,'Hora inválida.')
        if p.get('hora'): dt.datetime.strptime(p['hora'],'%H:%M')
        require(number(p.get('lat')) and -90<=p['lat']<=90 and number(p.get('lon')) and -180<=p['lon']<=180,'Coordenadas inválidas.')
        require(p.get('relacao')!='terceira' or p.get('consentiu') is True,'Consentimento ausente.')
    c=fs.get('config.json',{}); require(set(c)<=set(DEFAULT),'Configuração desconhecida.'); require(c.get('casas','placidus') in ('placidus','igual','signo') and number(c.get('fator_orbe',1)) and .5<=c.get('fator_orbe',1)<=1.5,'Configuração inválida.')
    for k in ('particulas','aspectos_menores','nomes'): require(type(c.get(k,True)) is bool,'Preferência inválida.')
    for r in fs.get('diario_v33.json',[]):
        require(isinstance(r,dict) and r.get('pessoa') in ids and all(isinstance(r.get(k),str) for k in ('id','data','texto')),'Diário inválido.'); dt.date.fromisoformat(r['data'])
    for n in ('aulas.json','exercicios.json'):
        if n in fs: require(isinstance(fs[n].get('alunos'),dict) and all(isinstance(v,dict) for v in fs[n]['alunos'].values()),'Progresso inválido.')
    require(all(number(v) for v in fs.get('pesos_frases.json',{}).values()),'Peso de frase inválido.')
    for k,v in fs.get('pesos.json',{}).items():
        require((type(v) is int and v>=0) if k.endswith('|n') else isinstance(v,dict) and all(isinstance(x,dict) and number(x.get('peso')) for x in v.values()),'Peso inválido.')
    for k,v in fs.get('feedback_v35.json',{}).items():
        require(k in {f'M{i:02}' for i in range(1,31)} and isinstance(v,dict) and type(v.get('n')) is int and v['n']>0 and type(v.get('soma')) is int and abs(v['soma'])<=v['n'],'Feedback inválido.')
    for r in fs.get('sugestoes.json',[]): require(isinstance(r,dict) and all(k in r for k in ('id','pessoa','dia','hora','retorno','frases','gravada_em')),'Sugestão inválida.')
    return fs,hashlib.sha256(raw.encode()).hexdigest()
def dispatch(A,d):
    op=d.get('op');
    if op=='exportar': return dict(backup(A),formato='astral-backup-v38')
    fs,digest=validate(d.get('backup'))
    preview={'arquivos':sorted(fs),'pessoas':len(fs['pessoas.json']),'digest':digest,'ausentes':sorted(set(NAMES)-set(fs))}
    if op=='validar': return preview
    require(op=='restaurar' and d.get('confirmacao')==digest,'Confirme a prévia antes de restaurar.')
    old=backup(A); folder=A.a.pasta
    name='pre_restore_'+dt.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.json'
    A.a.gravar(name,old)
    snapshots={}
    for n in fs:
        for suffix in ('','.bak','.estragado'):
            path=os.path.join(folder,n+suffix)
            snapshots[path]=None
            if os.path.isfile(path):
                with open(path,'rb') as f: snapshots[path]=f.read()
    try:
        for n,v in fs.items(): A.a.gravar(n,v)
    except Exception:
        for path,value in snapshots.items():
            if value is None:
                if os.path.exists(path): os.remove(path)
            else:
                with open(path+'.rollback','wb') as f: f.write(value)
                os.replace(path+'.rollback',path)
        raise
    A.cfg=dict(DEFAULT,**A.a.ler('config.json',{})); A._cache={}
    return dict(preview,copia_anterior=name,restaurado=True)
