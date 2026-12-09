"""V3.2: métricas geométricas experimentais, sem validade preditiva presumida."""
import math, itertools, random, statistics
from .laboratorio_v3 import calc, dist

def pontos(m):
    return {str(p['id']):float(p['lon'])%360 for p in m['pontos'] if math.isfinite(float(p['lon']))}

def conc(v,n):
    return abs(sum(complex(math.cos(math.radians(a*n)),math.sin(math.radians(a*n))) for a in v)/len(v)) if v else 0

def executar(mapas,n=5,eixo=0,seed=42,amostras=199):
    if not 1<=len(mapas)<=12: raise ValueError('Selecione de 1 a 12 mapas.')
    if not math.isfinite(eixo): raise ValueError('Eixo inválido.')
    if not 19<=amostras<=999: raise ValueError('Amostras: 19 a 999.')
    ps=[pontos(m) for m in mapas]; p=ps[0]; base=calc(mapas[0],n); vals=list(p.values())
    hs=base['ressonancia']; pares=list(itertools.combinations(p,2)); rng=random.Random(seed)
    motores={}
    def add(i,nome,dados,dependencias=(),estado='calculado'):
        motores[i]={'nome':nome,'estado':estado,'dados':dados,'dependencias':list(dependencias)}
    add('M03','Geometria fractal: recorrência entre harmônicos',[{'n':h['n'],'concentracao':h['concentracao'],'dobro':next((j['concentracao'] for j in hs if j['n']==2*h['n']),None)} for h in hs if h['n']<=16])
    add('M08','Espelhamento por eixo',{'eixo':eixo%360,'pares':sorted([{'par':[a,b],'erro':dist(2*eixo-p[a],p[b])} for a,b in pares],key=lambda x:x['erro'])})
    sig={f'{a}|{b}':dist(p[a],p[b]) for a,b in itertools.combinations(sorted(p),2)}
    add('M14','Assinatura angular invariante à rotação',sig)
    add('M23','Complexidade geométrica',dict(base['geometria'],concentracao=conc(vals,1)))
    compar=[]
    for i,j in itertools.combinations(range(len(ps)),2):
        a,b=ps[i],ps[j]; common=sorted(a.keys()&b.keys()); errors=[dist(a[k],b[k]) for k in common]; shapes=[abs(dist(a[k],a[l])-dist(b[k],b[l])) for k,l in itertools.combinations(common,2)]
        compar.append({'mapas':[i+1,j+1],'pontos_comuns':len(common),'distancia_media':statistics.mean(errors) if errors else None,'diferenca_forma':statistics.mean(shapes) if shapes else None})
    add('M19','Similaridade entre mapas',compar,('M14',), 'calculado' if compar else 'requer_mais_mapas')
    add('M05','Relacionamentos coletivos: matriz geométrica',{'quantidade':len(ps),'pares':compar},('M19',),'calculado' if compar else 'requer_mais_mapas')
    add('M20','Ciclos coletivos: concentração por ponto', {k:{'n':len(v),'concentracao':conc(v,1)} for k in sorted(set().union(*(a.keys() for a in ps))) if len(v:=[a[k] for a in ps if k in a])>=2},(), 'calculado' if compar else 'requer_mais_mapas')
    obs=conc(vals,int(n)); controles=[conc([rng.uniform(0,360) for _ in vals],int(n)) for _ in range(amostras)]
    add('M25','Controle geométrico exploratório',{'harmonico':int(n),'observado':obs,'media_controle':statistics.mean(controles),'p_empirico':(1+sum(x>=obs for x in controles))/(amostras+1),'amostras':amostras,'seed':seed,'limite':'Nulo uniforme simplificado; não representa distribuição astronômica nem valida predição.'})
    add('M26','Hipóteses candidatas',[{'hipotese':f'Concentração no harmônico {h["n"]}','observado':h['concentracao'],'estado':'exploratoria; requer amostra independente'} for h in sorted(hs,key=lambda x:-x['concentracao'])[:3]],('M03',))
    add('M30','Orquestrador',{'executados':[k for k,v in motores.items() if v['estado']=='calculado'],'pendentes_contexto':[k for k,v in motores.items() if v['estado']!='calculado'],'regra':'Não agregar dependências como evidências independentes.'})
    return {'status':'experimental','motores':motores,'mapas':len(ps),'nota':'Métricas descritivas; não demonstram previsão, compatibilidade ou causalidade.'}

def despachar(A,d):
    ids=d.get('ids') or [d.get('pessoa')]
    if not isinstance(ids,list) or len(ids)>12: raise ValueError('Selecione até 12 mapas.')
    existentes={p['id']:p for p in A.pessoas()}
    if any(i not in existentes for i in ids): raise ValueError('Mapa inválido ou não selecionado.')
    return executar([A.mapa(existentes[i]) for i in dict.fromkeys(ids)],int(d.get('n',5)),float(d.get('eixo',0)))
