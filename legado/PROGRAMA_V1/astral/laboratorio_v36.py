"""V3.6: coordinated descriptive analyses, no composite predictive score."""
from . import laboratorio_v32 as g, laboratorio_v33 as t, laboratorio_v34 as c, laboratorio_v35 as l

def despachar(A,d):
    ids=d.get('ids'); people={p['id']:p for p in A.pessoas()}
    if not isinstance(ids,list) or not 1<=len(ids)<=12 or len(set(ids))!=len(ids) or any(i not in people for i in ids): raise ValueError('Selecione 1–12 mapas distintos.')
    day=t.data(d['inicio']); maps=[A.mapa(people[i]) for i in ids]; p=people[ids[0]]; m=maps[0]
    out=g.executar(maps,int(d.get('n',5)),float(d.get('eixo',0)))['motores']; out.pop('M30',None)
    def add(key,value): out[key]={'estado':'calculado','dados':value}
    def run(keys,fn):
        try:
            values=fn()
            for k in keys: add(k,values[k])
        except (ValueError,KeyError,TypeError,ArithmeticError) as e:
            for k in keys: out[k]={'estado':'indisponivel','motivo':str(e)}
    run(['M01','M09','M17','M18'],lambda:c.tradicoes(m,day,A.cfg['particulas']))
    run(['M02'],lambda:{'M02':t.temporal(m,day.isoformat(),7)})
    run(['M07','M22'],lambda:c.ciclos(m,day.isoformat(),30,3))
    run(['M15'],lambda:{'M15':c.rede(m)})
    run(['M12','M29'],lambda:(lambda r:{'M12':r,'M29':r})(t.sensibilidade(A,p,30)))
    if len(maps)>1: run(['M04'],lambda:{'M04':t.familia(maps)})
    for kind,key in [('padroes','M06'),('rede','M16'),('selecao','M27')]:
        run([key],lambda kind=kind:l.executar35(A,dict(d,tipo=kind))['motores'])
    if len(maps)==2: run(['M24'],lambda:l.executar35(A,dict(d,tipo='relacao',dias=7))['motores'])
    for i in range(1,30): out.setdefault(f'M{i:02}',{'estado':'requer_contexto','motivo':'Use o painel específico para fornecer parâmetros; não executado automaticamente.'})
    out['M30']={'estado':'calculado','dados':{'calculados':[k for k,v in sorted(out.items()) if v['estado']=='calculado'],'nao_calculados':[k for k,v in sorted(out.items()) if v['estado']!='calculado'],'regra':'Sem soma de evidências dependentes; M12/M29 compartilham cálculo.'}}
    return {'status':'experimental','motores':dict(sorted(out.items())),'mapas':len(ids),'nota':'Resultados descritivos; sem validação preditiva.'}
