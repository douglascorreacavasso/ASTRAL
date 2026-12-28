"""Local optional CAIN study planner. No change to host profile, maps, or models."""
from pathlib import Path
from contextlib import closing
import hashlib,json,sqlite3,subprocess,os,uuid
from . import aulas, exercicios
import random,datetime
P=Path(__file__).parent/"cain_r24"
LABEL={l["id"]:l["titulo"] for l in aulas.LICOES}
GROUPS={"tempo":("L1","L2","L8"),"mapa":("L3","L4","L5"),"revisao":("L6","L9","L10")}
def digest(x): return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def verify(q,a):
    if not isinstance(a,dict) or len(a.get("path",[]))!=3:return False
    state=0;roles=[]
    for aid in a["path"]:
        item=next((x for x in q["context"]["actions"] if x["id"]==aid),None)
        if not item or item["requires"]!=[[0,state,state]]:return False
        state+=1;roles.append(item["role"])
    return a.get("state")==[3] and a.get("roles")==roles and a.get("cost")==3 and len(set(a["path"]))==3
def node_bin():
    node=Path(os.environ.get("ProgramFiles",r"C:\\Program Files"))/"nodejs/node.exe"
    if not node.is_file():raise ValueError("Node.js local indisponível. Aulas normais continuam disponíveis.")
    return node

def check_pins():
    for rel,sha in json.loads((P/"MANIFEST.json").read_text(encoding="utf-8")).items():
        f=(P/rel).resolve()
        if not f.is_relative_to(P.resolve()) or hashlib.sha256(f.read_bytes()).hexdigest()!=sha:raise ValueError("CAIN integridade inválida")

def graph(owner,rows):
    node=node_bin();check_pins()
    proc=subprocess.run([str(node),str(Path(__file__).with_name("cain_study_graph.cjs"))],input=json.dumps({"owner":owner,"feedback":rows}),text=True,encoding="utf-8",capture_output=True,timeout=8,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    if proc.returncode:raise ValueError("Grafo CAIN indisponível")
    return json.loads(proc.stdout)

def engine(q):
    node=node_bin();check_pins()
    proc=subprocess.run([str(node),str(P/"bridge-r24.cjs")],input=json.dumps({"action":"request","request":q,"memory":{}}),text=True,encoding="utf-8",capture_output=True,timeout=8,creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
    if proc.returncode:raise ValueError("CAIN não produziu rota válida")
    r=json.loads(proc.stdout)
    if r.get("ok") is not True:raise ValueError("CAIN recusou proposta")
    o=r["result"]
    if o.get("version")!=3 or not 0<=o.get("used",-1)<=120 or not all(verify(q,a) for a in o.get("alternatives",[])):raise ValueError("Recibo CAIN inválido")
    return o
# Compose new practice problems from CAIN-selected lesson roles.
TYPES={"L2":"signo","L3":"grau","L4":"casa","L5":"aspecto","L6":"aspecto","L8":"regente","L9":"elemento","L10":"aspecto"}
def question(lid,seed):
    if lid=="L1":
        rng=random.Random(seed);hour=rng.randrange(24);zone=rng.choice([-4,-3,-2,1,2,3])
        # UTC clock arithmetic is independently checked with datetime timezone.
        utc=(hour-zone)%24
        dt=datetime.datetime(2026,1,1,hour,tzinfo=datetime.timezone(datetime.timedelta(hours=zone)))
        assert dt.astimezone(datetime.timezone.utc).hour==utc
        opts=[utc,(utc+1)%24,(utc+3)%24,(utc+5)%24];rng.shuffle(opts)
        return {"enunciado":f"Hora local {hour:02d}:00, fuso UTC{zone:+d}. Qual é a hora UTC (relógio de 24 horas)?","opcoes":[f"{x:02d}:00" for x in opts],"correta":opts.index(utc),"explicacao":f"({hour} - ({zone})) módulo 24 = {utc}."}
    q=exercicios.montar({"t":TYPES[lid],"s":seed})
    if len(q["opcoes"])!=4 or len(set(q["opcoes"]))!=4 or not 0<=q["correta"]<4:raise ValueError("Exercício não validado")
    return {k:q[k] for k in ("enunciado","opcoes","correta","explicacao")}

def make_challenge(a,seed):
    return [dict(question(lid.upper(),seed+i),lesson=lid.upper()) for i,lid in enumerate(a["path"])]

def dispatch(base,pid,d):
    if not isinstance(pid,str) or not pid:raise ValueError("Perfil inválido")
    owner=digest(["astral",pid]);op=d.get("op")
    if op not in ("propose","feedback","challenge","answer"):raise ValueError("Operação inválida")
    directory=Path(base)/"cain-r24";directory.mkdir(parents=True,exist_ok=True)
    with closing(sqlite3.connect(directory/"astral-studies.sqlite",timeout=5)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS proposals (id TEXT PRIMARY KEY, owner TEXT, request TEXT, output TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS feedback (proposal TEXT, choice TEXT, owner TEXT, useful INTEGER, receipt TEXT UNIQUE, PRIMARY KEY(proposal,choice))")
        db.execute("CREATE TABLE IF NOT EXISTS challenges (id TEXT PRIMARY KEY, proposal TEXT, choice TEXT, owner TEXT, seed INTEGER, answers TEXT)")
        if op=="answer":
            cid=d.get("challenge");answers=d.get("answers")
            if not isinstance(cid,str) or not isinstance(answers,list) or len(answers)!=3 or any(type(x) is not int or not 0<=x<4 for x in answers):raise ValueError("Respostas inválidas")
            row=db.execute("SELECT proposal,choice,seed,answers FROM challenges WHERE id=? AND owner=?",(cid,owner)).fetchone()
            if not row:raise ValueError("Desafio inexistente neste perfil")
            rid,choice,seed,previous=row
            if previous is not None:raise ValueError("Desafio já conferido")
            qtxt,otxt=db.execute("SELECT request,output FROM proposals WHERE id=? AND owner=?",(rid,owner)).fetchone()
            q,o=map(json.loads,(qtxt,otxt));a=next((x for x in o["alternatives"] if x["id"]==choice),None)
            if not verify(q,a):raise ValueError("Rota inválida")
            questions=make_challenge(a,seed)
            grades=[{"ok":v==item["correta"],"correct":item["opcoes"][item["correta"]],"explanation":item["explicacao"]} for v,item in zip(answers,questions)]
            db.execute("UPDATE challenges SET answers=? WHERE id=?",(json.dumps(answers),cid))
            return {"score":sum(x["ok"] for x in grades),"grades":grades}
        if op=="propose":
            focus=d.get("focus")
            if focus not in GROUPS:raise ValueError("Tema inválido")
            rows=[]
            for qtxt,otxt,choice,useful,receipt in db.execute("SELECT p.request,p.output,f.choice,f.useful,f.receipt FROM proposals p JOIN feedback f ON p.id=f.proposal WHERE f.owner=? ORDER BY f.rowid DESC LIMIT 1000",(owner,)):
                q=json.loads(qtxt);out=json.loads(otxt);a=next((x for x in out["alternatives"] if x["id"]==choice),None)
                if verify(q,a):
                    rows.append({"path":a["path"],"useful":bool(useful),"receipt":receipt})
            graph_result=graph(owner,rows);prior=graph_result["scores"]
            actions=[]
            for stage,g in enumerate([focus]+[k for k in GROUPS if k!=focus]):
                for lid in sorted(GROUPS[g],key=lambda x:(-prior.get(x,0),x)):
                    assert lid in LABEL
                    actions.append({"id":lid.lower(),"role":"study_"+lid.lower(),"requires":[[0,stage,stage]],"delta":[[0,1]],"assign":[]})
            q={"version":3,"goal":"plan","id":"astral-"+owner[:16],"context":{"domain":"astral_study","initial":[0],"limits":[3],"target":[[0,3,3]],"actions":actions,"horizon":3},"constraints":{"budget":120,"alternatives":3}}
            o=engine(q);o["alternatives"]=[dict(a,lessons=[{"id":lid.upper(),"title":LABEL[lid.upper()]} for lid in a["path"]]) for a in o["alternatives"]]
            rid=uuid.uuid4().hex;db.execute("INSERT INTO proposals VALUES (?,?,?,?)",(rid,owner,json.dumps(q),json.dumps(o)))
            return {"id":rid,"alternatives":o["alternatives"],"route":o.get("route"),"used":o["used"],"status":o["status"],"prior":len(prior),"graph_stats":graph_result["stats"]}
        rid,choice,useful=d.get("id"),d.get("choice"),d.get("useful")
        if not isinstance(rid,str) or not isinstance(choice,str) or (op=="feedback" and type(useful) is not bool):raise ValueError("Feedback inválido")
        row=db.execute("SELECT request,output FROM proposals WHERE id=? AND owner=?",(rid,owner)).fetchone()
        if not row:raise ValueError("Recibo desconhecido neste perfil")
        q,o=map(json.loads,row);a=next((x for x in o["alternatives"] if x["id"]==choice),None)
        if not verify(q,a):raise ValueError("Escolha inválida")
        if op=="challenge":
            seed=random.SystemRandom().randrange(10**9);cid=uuid.uuid4().hex
            questions=make_challenge(a,seed)
            db.execute("INSERT INTO challenges VALUES (?,?,?,?,?,NULL)",(cid,rid,choice,owner,seed))
            return {"id":cid,"questions":[{k:x[k] for k in ("lesson","enunciado","opcoes")} for x in questions]}
        receipt=digest([rid,choice,useful,a["state"]])
        try:db.execute("INSERT INTO feedback VALUES (?,?,?,?,?)",(rid,choice,owner,int(useful),receipt))
        except sqlite3.IntegrityError:raise ValueError("Feedback já registrado")
        return {"ok":True,"receipt":receipt}


def fallback_exercise(base,pid,rng):
    """Only called by native mixed generator after all 40 known attempts failed."""
    if not pid:raise ValueError("Sem perfil para explorar alternativas")
    proposal=dispatch(base,pid,{"op":"propose","focus":"mapa"})
    for a in proposal["alternatives"]:
        for lid in a["path"]:
            t=TYPES.get(lid.upper())
            if not t:continue
            tk={"t":t,"s":rng.randrange(10**9)}
            try:
                q=exercicios.montar(tk)
                if len(q["opcoes"])!=4 or len(set(q["opcoes"]))!=4 or not 0<=q["correta"]<4:continue
            except ValueError:continue
            # This is an independently valid ASTRAL exercise, not a CAIN factual claim.
            return tk,q
    raise ValueError("Sem exercício válido após tentativa CAIN")
