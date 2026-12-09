"""Análises exploratórias V3.4; sem inferência causal ou preditiva."""
import datetime as dt, itertools, statistics, math, os, json
from . import dados as D, efemerides as E, oriente as O, tradicoes as T
from .laboratorio_v32 import pontos, dist
from .laboratorio_v33 import data
REG=('mar','ven','mer','lua','sol','mer','ven','mar','jup','sat','sat','jup')

def rede(m):
    p=pontos(m); edges={k:REG[int(v//30)] for k,v in p.items()}; paths={}
    for k in edges:
        seq=[]; v=k
        while v in edges and v not in seq:
            seq.append(v); v=edges[v]
        paths[k]={'cadeia':seq,'ciclo':seq[seq.index(v):] if v in seq else [],'ausente':v if v not in edges else None}
    return {'regencia':'domicílios tradicionais','arestas':edges,'cadeias':paths}

def tradicoes(m, dia, particulas=True):
    p=m['pessoa']; ved=O.vedico(m); tropical=pontos(m); sid={x['id']:x['lon'] for x in ved['pontos']}; comuns=sorted(tropical.keys()&sid.keys())
    rows=[{'ponto':k,'tropical':int(tropical[k]//30),'sideral':int(sid[k]//30),'mesmo_signo':int(tropical[k]//30)==int(sid[k]//30)} for k in comuns]
    num=T.numerologia(p.get('nome_registro') or p['nome'],p['data'],dia,particulas)
    ba=T.bazi(p['data'],p.get('hora'),p.get('lon'),m['fuso_usado'])
    return {'M01':{'comparacao':rows,'ayanamsa':ved['ayanamsa'],'bazi':ba,'nota':'Signos numerados 0–11. BaZi não tem equivalência angular direta.'},'M09':{'divergencias':[r for r in rows if not r['mesmo_signo']],'nota':'Divergência de sistema de coordenadas, não contradição preditiva.'},'M17':{k:num[k] for k in ('caminho_de_vida','ano_pessoal','mes_pessoal','dia_pessoal')},'M18':{'nos':[{'id':k,'tipo':'ponto'} for k in comuns]+[{'id':f'{s}:{i}','tipo':'signo'} for s in ('tropical','sideral') for i in range(12)],'arestas':[{'origem':r['ponto'],'destino':f'{s}:{r[s]}'} for r in rows for s in ('tropical','sideral')],'nota':'Grafo de correspondência geométrica, não semântica comprovada.'}}

def ciclos(m,inicio,dias,passo):
    start=data(inicio); dias=int(dias); passo=int(passo)
    if not 2<=dias<=730 or not 1<=passo<=30: raise ValueError('2–730 dias, passo de 1–30 dias.')
    data((start+dt.timedelta(days=dias-1)).isoformat()); natal=pontos(m); rows=[]
    for i in range(0,dias,passo):
        d=start+dt.timedelta(days=i); pos=E.posicoes(E.jd_de(d.year,d.month,d.day,12)); keys=sorted(natal.keys()&pos.keys()); errs=[dist(natal[k],pos[k][0]) for k in keys]
        rows.append({'data':d.isoformat(),'distancia_media':round(statistics.mean(errs),6),'pontos':len(keys)})
    best=sorted(rows,key=lambda r:r['distancia_media'])[:10]; vals=[r['distancia_media'] for r in rows]; mean=statistics.mean(vals); den=sum((x-mean)**2 for x in vals)
    corr=[{'defasagem_dias':lag*passo,'autocorrelacao':sum((vals[i]-mean)*(vals[i-lag]-mean) for i in range(lag,len(vals)))/den} for lag in range(1,min(90,len(vals)//2)+1)] if den else []
    return {'M07':{'amostras':rows,'mais_proximas':best},'M22':{'autocorrelacoes':corr,'nota':'Amostras às 12 UTC; autocorrelação exploratória, não comprova periodicidade.'}}

def alternativo(A,p,d):
    q=dict(p); q['data']=data(d['inicio']).isoformat(); hora=d.get('hora')
    if hora: dt.time.fromisoformat(hora); q['hora']=hora
    base=pontos(A.mapa(p)); alt=pontos(D.calcular_mapa(A._para_motor(q),A.cfg['casas'],A.cfg['fator_orbe']))
    return {'M13':{'data':q['data'],'hora':q.get('hora'),'deslocamentos':{k:round(dist(base[k],alt[k]),5) for k in sorted(base.keys()&alt.keys())},'nota':'Mapa hipotético na mesma localidade; não altera cadastro.'}}

def backup(A):
    # Exportação somente dos JSON locais conhecidos; nunca arquivos externos ou grafo privado.
    names=('pessoas.json','config.json','diario_v33.json','aulas.json','exercicios.json','pesos.json','pesos_frases.json','sugestoes.json','feedback_v35.json')
    files={}
    for n in names:
        if os.path.isfile(os.path.join(A.a.pasta,n)) or os.path.isfile(os.path.join(A.a.pasta,n+'.bak')):
            v=A.a.ler(n,None)
            if v is None: raise ValueError('Arquivo ilegível: '+n)
            files[n]=v
    return {'formato':'astral-backup-v34','arquivos':files,'nota':'Contém dados pessoais; guarde em local seguro. Não inclui grafo externo.'}

def despachar(A,d):
    tipo=d.get('tipo')
    if tipo=='backup': return backup(A)
    ps={p['id']:p for p in A.pessoas()}; pid=d.get('pessoa')
    if pid not in ps: raise ValueError('Selecione um mapa válido.')
    p=ps[pid]; m=A.mapa(p)
    if tipo=='tradicoes': return tradicoes(m,data(d['inicio']),A.cfg['particulas'])
    if tipo=='ciclos': return ciclos(m,d['inicio'],d.get('dias',90),d.get('passo',3))
    if tipo=='alternativo': return alternativo(A,p,d)
    if tipo=='rede': return {'M15':rede(m)}
    raise ValueError('Análise inválida.')
