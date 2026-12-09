/* Single owner of the Python runtime and local database. */
let py, queue=Promise.resolve();
const send=(id,kind,value)=>postMessage({id,kind,value});
onmessage=({data:m})=>{queue=queue.catch(()=>{}).then(async()=>{try{
if(m.kind==='init'){
const cfg=m.cfg||{},base=cfg.pyodide||'https://cdn.jsdelivr.net/pyodide/v0.27.7/full/';
send(m.id,'progress','Carregando motor Python');importScripts(base+'pyodide.js');py=await loadPyodide({indexURL:base});
send(m.id,'progress','Carregando efemérides e dados locais');const r=await fetch((cfg.pacote||'publico/astral_pacote.zip')+'?v='+encodeURIComponent(cfg.versao||'3.9.0'));if(!r.ok)throw Error('Pacote indisponível');py.unpackArchive(await r.arrayBuffer(),'zip',{extractDir:'/home/pyodide/app'});py.FS.mkdirTree('/dados');py.FS.mount(py.FS.filesystems.IDBFS,{},'/dados');await sync(true);await py.runPythonAsync('import sys\nsys.path.insert(0,"/home/pyodide/app")\nfrom astral import api_web\napi_web.criar("/dados")');send(m.id,'ok',true);
}else if(m.kind==='call'){if(!py)throw Error('Motor indisponível');send(m.id,'progress','Calculando');const r=JSON.parse(py.globals.get('api_web').chamar(m.rota,JSON.stringify(m.corpo||{})));if(r.erro)throw Error(r.erro);send(m.id,'progress','Salvando dados locais');await sync(false);send(m.id,'ok',r.ok);
}else if(m.kind==='clear'){if(!py)throw Error('Motor indisponível');await sync(false);py.FS.unmount('/dados');py=null;send(m.id,'ok',true);}
else throw Error('Operação desconhecida');
}catch(e){send(m.id,'error',String(e.message||e));}});};
function sync(read){return new Promise((ok,no)=>py.FS.syncfs(read,e=>e?no(e):ok()));}
