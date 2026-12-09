"""V3.3: pesquisas descritivas com data/hora; não valida previsões."""
import datetime as dt, itertools, statistics, uuid
from . import dados as D, efemerides as E
from .laboratorio_v32 import pontos, dist, conc

def data(s):
    x=dt.date.fromisoformat(s)
    if not 1900<=x.year<=2050: raise ValueError('Data entre 1900 e 2050.')
    return x

def temporal(mapa,inicio,dias=14):
    inicio=data(inicio); dias=int(dias)
    if not 1<=dias<=31: raise ValueError('Intervalo de 1 a 31 dias.')
    natal=pontos(mapa); rows=[]
    for i in range(dias):
        d=data((inicio+dt.timedelta(days=i)).isoformat()); pos=E.posicoes(E.jd_de(d.year,d.month,d.day,12))
        hits=[]
        for a,(lon,_) in pos.items():
            for b,v in natal.items():
                ang=dist(lon,v); alvo=min((0,60,90,120,180),key=lambda z:abs(z-ang)); erro=abs(ang-alvo)
                if erro<=2: hits.append({'transito':a,'natal':b,'aspecto':alvo,'orbe':round(erro,3)})
        rows.append({'data':d.isoformat(),'utc':'12:00','total':len(hits),'aspectos':sorted(hits,key=lambda x:x['orbe'])})
    return {'amostras':rows,'picos':sorted(rows,key=lambda r:-r['total'])[:3],'limite':'Amostras diárias às 12 UTC, não horários exatos; contagem não é probabilidade.'}

def sensibilidade(A,p,minutos=30):
    minutos=int(minutos)
    if not 1<=minutos<=120: raise ValueError('Variação de 1 a 120 minutos.')
    if not p.get('hora'): raise ValueError('Informe hora de nascimento para testar variações.')
    base=dt.datetime.fromisoformat(p['data']+'T'+p['hora']); mapas=[]
    for delta in (-minutos,0,minutos):
        t=base+dt.timedelta(minutes=delta); data(t.date().isoformat()); q=dict(p,data=t.date().isoformat(),hora=t.strftime('%H:%M'))
        m=D.calcular_mapa(A._para_motor(q),A.cfg['casas'],A.cfg['fator_orbe']); mapas.append((delta,m))
    ref=pontos(mapas[1][1]); out=[]
    for delta,m in mapas:
        v=pontos(m); out.append({'minutos':delta,'data':m['pessoa']['data'],'hora':m['pessoa']['hora'],'deslocamentos':{k:round(dist(ref[k],v[k]),4) for k in ref.keys()&v.keys()},'ascendente':m['asc']})
    return {'cenarios':out,'limite':'Três horários candidatos; não determina a hora verdadeira.'}

def familia(mapas):
    ps=[pontos(m) for m in mapas]; out=[]
    for i,j in itertools.combinations(range(len(ps)),2):
        a,b=ps[i],ps[j]; comuns=sorted(a.keys()&b.keys()); out.append({'mapas':[i+1,j+1],'pontos_comuns':len(comuns),'conjuncoes_mesmo_ponto':[{'ponto':k,'orbe':round(dist(a[k],b[k]),3)} for k in comuns if dist(a[k],b[k])<=5]})
    return {'pares':out,'limite':'Grupo indicado pelo usuário; não infere parentesco ou herança.'}

def despachar(A,d):
    ac=d.get('acao'); ids=d.get('ids') or []; existentes={p['id']:p for p in A.pessoas()}
    if ac=='diario_v33':
        registros=A.a.ler('diario_v33.json',[]); op=d.get('op','listar')
        if op=='adicionar':
            pid=d.get('pessoa'); dia=data(d.get('data','')).isoformat(); texto=d.get('texto','')
            if pid not in existentes or not isinstance(texto,str) or not 1<=len(texto.strip())<=500 or len(registros)>=1000: raise ValueError('Evento inválido ou limite atingido.')
            registros.append({'id':uuid.uuid4().hex,'pessoa':pid,'data':dia,'texto':texto.strip()}); A.a.gravar('diario_v33.json',registros)
        elif op=='excluir':
            registros=[r for r in registros if r['id']!=d.get('id')]; A.a.gravar('diario_v33.json',registros)
        elif op!='listar': raise ValueError('Operação inválida.')
        return {'eventos':registros}
    if not isinstance(ids,list) or not 1<=len(ids)<=12 or len(set(ids))!=len(ids) or any(i not in existentes for i in ids): raise ValueError('Selecione de 1 a 12 mapas distintos.')
    p=existentes[ids[0]]; m=A.mapa(p); tipo=d.get('tipo')
    if tipo=='tempo': return {'M02':temporal(m,d['inicio'],d.get('dias',14))}
    if tipo=='hora': return {'M12_M29':sensibilidade(A,p,d.get('minutos',30))}
    if tipo=='familia':
        if len(ids)<2: raise ValueError('Selecione pelo menos dois mapas.')
        return {'M04':familia([A.mapa(existentes[i]) for i in ids])}
    if tipo=='eventos':
        eventos=[r for r in A.a.ler('diario_v33.json',[]) if r['pessoa']==p['id']][:30]
        return {'M21':[dict(evento=r,amostra=temporal(m,r['data'],1)['amostras'][0]) for r in eventos],'limite':'Até 30 primeiros eventos; análise retrospectiva sem controle.'}
    raise ValueError('Análise inválida.')
