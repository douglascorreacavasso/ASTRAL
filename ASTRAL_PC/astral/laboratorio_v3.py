"""Geometria experimental; não constitui previsão validada."""
import math, itertools, statistics

def dist(a,b): return abs((a-b+180)%360-180)
def calc(mapa,n=5):
    n=int(n)
    if not 1<=n<=360: raise ValueError('Harmônico deve estar entre 1 e 360.')
    p={str(x['id']):float(x['lon'])%360 for x in mapa['pontos'] if math.isfinite(float(x['lon']))}
    pares=list(itertools.combinations(p,2)); h={k:v*n%360 for k,v in p.items()}
    medios=[{'par':[a,b],'graus':(p[a]+((p[b]-p[a]+180)%360-180)/2)%360,'eixo':abs(dist(p[a],p[b])-180)<1e-8} for a,b in pares]
    aspectos=[{'par':[a,b],'distancia':round(dist(p[a],p[b]),5),'harmonico':round(dist(h[a],h[b]),5)} for a,b in pares]
    def sim(f): return sorted([{'par':[a,b],'erro':round(dist(f(p[a]),p[b]),5)} for a,b in pares],key=lambda x:x['erro'])[:12]
    harmonicos=[{'n':i,'concentracao':round(abs(sum(complex(math.cos(math.radians(v*i)),math.sin(math.radians(v*i))) for v in p.values())/len(p)),6) if p else 0} for i in range(1,33)]
    vals=sorted(p.values()); gaps=[b-a for a,b in zip(vals,vals[1:])]+[360+vals[0]-vals[-1]] if vals else []
    return {'status':'experimental','harmonico':h,'pontos_medios':medios,'aspectos':aspectos,'antiscios':sim(lambda v:180-v),'contra_antiscios':sim(lambda v:-v),'draconico':{k:(v-p['nod'])%360 for k,v in p.items()} if 'nod' in p else None,'ressonancia':harmonicos,'geometria':{'maior_intervalo':max(gaps,default=0),'dispersao_intervalos':statistics.pstdev(gaps) if gaps else 0},'nota':'Geometria calculada; associações astrológicas são hipóteses não validadas.'}
