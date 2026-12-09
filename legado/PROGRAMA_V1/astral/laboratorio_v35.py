"""V3.5: exploratory metrics; no predictive claims."""
import itertools, math, statistics, datetime as dt
from collections import Counter
from . import dados as D, lugares, efemerides as E
from .laboratorio_v32 import pontos, dist, executar
from .laboratorio_v33 import data, temporal
from .laboratorio_v34 import rede

def executar35(A,d):
    ps={p['id']:p for p in A.pessoas()}; ids=d.get('ids',[])
    if not isinstance(ids,list) or not 1<=len(ids)<=12 or len(set(ids))!=len(ids) or any(i not in ps for i in ids): raise ValueError('Selecione 1–12 mapas distintos.')
    maps=[A.mapa(ps[i]) for i in ids]; p=pontos(maps[0]); tipo=d.get('tipo'); out={}
    if tipo=='padroes':
        counts=Counter()
        for m in maps:
            v=pontos(m)
            for a,b in itertools.combinations(sorted(v),2):
                x=dist(v[a],v[b]); z=min((0,60,90,120,180),key=lambda z:abs(z-x))
                if abs(x-z)<=3: counts[(a,b,z)]+=1
        out['M06']={'mapas':len(maps),'padroes':[{'pontos':[a,b],'aspecto':z,'frequencia':n,'proporcao':n/len(maps)} for (a,b,z),n in counts.most_common(100)],'limite':'Amostra selecionada, sem controle populacional.'}
    elif tipo=='geo':
        lat=float(d['lat']); lon=float(d['lon']); dia=data(d['inicio']);
        if not -89<=lat<=89 or not -180<=lon<=180: raise ValueError('Coordenadas inválidas.')
        geo=lugares.cidades_fortes(maps[0],[('Local','',lat,lon)],500)[0]; tr=temporal(maps[0],dia.isoformat(),1)['amostras'][0]['aspectos']; out['M10']={'local':geo,'cruzamentos':[dict(linha=l,aspectos=[x for x in tr if x['natal']==l['id']]) for l in geo['linhas']],'limite':'Distância leste-oeste aproximada; trânsitos às 12 UTC.'}
    elif tipo=='hora':
        person=ps[ids[0]]; span=int(d.get('minutos',30)); target=float(d['alvo'])
        if not person.get('hora') or not 1<=span<=120 or not 0<=target<360: raise ValueError('Hora, intervalo ou alvo inválido.')
        base=dt.datetime.fromisoformat(person['data']+'T'+person['hora']); rows=[]
        for delta in sorted(set(range(-span,span+1,5))|{0,span}):
            t=base+dt.timedelta(minutes=delta); data(t.date().isoformat()); q=dict(person,data=t.date().isoformat(),hora=t.strftime('%H:%M')); m=D.calcular_mapa(A._para_motor(q),A.cfg['casas'],A.cfg['fator_orbe']); asc=m['asc'];
            if isinstance(asc,(int,float)): rows.append({'minutos':delta,'hora':t.isoformat(),'asc':asc,'erro':dist(asc,target)})
        out['M11']={'candidatos':sorted(rows,key=lambda r:r['erro']),'limite':'Ajuste a ascendente informado, não comprova hora verdadeira.'}
    elif tipo=='rede':
        r=rede(maps[0]); out['M16']={'cadeias':r['cadeias'],'alcance':{k:len(v['cadeia']) for k,v in r['cadeias'].items()},'limite':'Dependência de regências, não causalidade.'}
    elif tipo=='relacao':
        if len(maps)!=2: raise ValueError('Selecione exatamente dois mapas.')
        dia=data(d['inicio']); days=int(d.get('dias',14)); a,b=[temporal(m,dia.isoformat(),days)['amostras'] for m in maps]; out['M24']={'serie':[{'data':x['data'],'mapa_a':x['total'],'mapa_b':y['total'],'ativos_em_ambos':min(x['total'],y['total'])} for x,y in zip(a,b)],'limite':'Contagens simultâneas, não qualidade da relação.'}
    elif tipo=='selecao':
        goal=d.get('objetivo','geometria'); rules={'geometria':['M03','M08','M14','M23'],'tempo':['M02','M07','M22'],'familia':['M04','M05','M19'],'local':['M10'],'relacao':['M05','M24']};
        if goal not in rules: raise ValueError('Objetivo inválido.')
        out['M27']={'objetivo':goal,'recomendados':rules[goal],'regra':'Seleção por objetivo, não eficácia comprovada.'}
    elif tipo=='feedback':
        key=d.get('tecnica'); rating=d.get('avaliacao'); scores=A.a.ler('feedback_v35.json',{})
        if not isinstance(key,str) or key not in {f'M{i:02}' for i in range(1,31)} or rating not in (-1,1): raise ValueError('Avaliação inválida.')
        row=scores.setdefault(key,{'n':0,'soma':0}); row['n']+=1;row['soma']+=rating;A.a.gravar('feedback_v35.json',scores);out['M28']={'preferencias':{k:{**v,'media':v['soma']/v['n']} for k,v in scores.items()},'limite':'Preferência pessoal, não evidência preditiva.'}
    elif tipo=='mestre': return executar(maps)
    else: raise ValueError('Análise inválida.')
    return {'status':'experimental','motores':out}

def despachar(A,d):
    return executar35(A,d)
