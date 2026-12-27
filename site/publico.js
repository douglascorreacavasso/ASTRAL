window.ASTRAL_PUBLICO=true;
(()=>{const cfg=window.ASTRAL_CFG||{},pending=new Map();let seq=0,worker,failed=null,clearing=false;
const aviso=t=>{const e=document.querySelector('#carregando');if(e){e.classList.add('on');e.querySelector('span').textContent=t;}};
const fim=()=>document.querySelector('#carregando')?.classList.remove('on');
function fail(e){failed=e;for(const p of pending.values())p.reject(e);pending.clear();aviso('Falha no motor: '+e.message+'. Recarregue a página.');}
function ask(kind,fields={}){if(failed)return Promise.reject(failed);return new Promise((resolve,reject)=>{const id=++seq;pending.set(id,{resolve,reject});try{worker.postMessage({id,kind,...fields});}catch(e){pending.delete(id);reject(e);}});}
let ready;try{worker=new Worker('site/astral-worker.js?v=5.7.1');worker.onmessage=({data:m})=>{const p=pending.get(m.id);if(!p)return;if(m.kind==='progress'){aviso(m.value);return;}pending.delete(m.id);if(m.kind==='ok')p.resolve(m.value);else p.reject(Error(m.value));};worker.onerror=e=>fail(Error(e.message||'Worker indisponível'));worker.onmessageerror=()=>fail(Error('Resposta inválida do motor'));aviso('Preparando motor em segundo plano…');ready=ask('init',{cfg}).then(fim);}catch(e){ready=Promise.reject(e);}ready.catch(fail);
window.ASTRAL_API=async(rota,corpo)=>{if(clearing)throw Error('Limpeza em andamento');await ready;try{return await ask('call',{rota,corpo});}finally{if(!pending.size&&!failed)fim();}};
window.astralApagarTudo=async()=>{if(clearing||!confirm('Apagar TODOS os mapas e histórico deste navegador?'))return;clearing=true;try{await ready;await ask('clear');worker.terminate();await new Promise((ok,no)=>{const r=indexedDB.deleteDatabase('/dados');r.onsuccess=ok;r.onerror=()=>no(r.error);r.onblocked=()=>no(Error('Feche outras abas do ASTRAL antes de apagar.'));});localStorage.removeItem('astral_modo');location.reload();}catch(e){alert(e.message);location.reload();}};
})();
