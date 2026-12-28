"use strict";
(()=>{
const el=(tag,text,cls)=>{const x=document.createElement(tag);if(text)x.textContent=text;if(cls)x.className=cls;return x};
function show(){
if(window.ASTRAL_PUBLICO||window.ASTRAL_API||typeof abaAtual==="undefined"||!["aulas","exercicios"].includes(abaAtual)||!pessoa)return;
const main=document.querySelector("#conteudo");if(!main||main.querySelector("#cain-study"))return;
const panel=el("section","","caixa");panel.id="cain-study";
panel.append(el("h2","CAIN R24 · Rotas criativas de estudo"),el("p","Sequências alternativas de aulas existentes. Não altera cálculos, previsões ou progresso.","aviso"));
const sel=el("select");sel.setAttribute("aria-label","Tema inicial");
for(const [v,t] of Object.entries({tempo:"Tempo e astronomia",mapa:"Mapa e cálculos",revisao:"Revisão"})){const o=el("option",t);o.value=v;sel.append(o)}
const b=el("button","Explorar variações","bt"),status=el("p","","aviso"),results=el("div");status.setAttribute("role","status");
panel.append(sel,b,status,results);main.prepend(panel);
b.onclick=async()=>{b.disabled=true;results.replaceChildren();status.textContent="Explorando...";
try{const r=await acao("cain_study",{op:"propose",focus:sel.value});status.textContent="CAIN "+r.route+" · "+r.used+" operações · "+r.alternatives.length+" rotas verificadas";
for(const alt of r.alternatives){const card=el("div","","caixa");card.append(el("h3","Rota "+alt.id));
for(const step of alt.lessons){const bt=el("button",step.id+" · "+step.title,"mini");bt.onclick=()=>aba("aulas",{licao:step.id});card.append(bt)}
const yes=el("button","Útil","mini"),no=el("button","Não útil","mini");for(const [btn,useful] of [[yes,true],[no,false]])btn.onclick=async()=>{yes.disabled=no.disabled=true;try{await acao("cain_study",{op:"feedback",id:r.id,choice:alt.id,useful});status.textContent="Avaliação salva na memória CAIN deste perfil."}catch(e){status.textContent=e.message;yes.disabled=no.disabled=false}};const challenge=el("button","Criar desafio desta rota","bt");challenge.onclick=async()=>{challenge.disabled=true;try{
const c=await acao("cain_study",{op:"challenge",id:r.id,choice:alt.id}),box=el("div","","caixa");box.append(el("h3","Desafio composto novo · 3 questões"));const picks=[];
for(const q of c.questions){box.append(el("p",q.lesson+" · "+q.enunciado));const select=el("select");select.setAttribute("aria-label","Resposta "+q.lesson);const empty=el("option","Escolha");empty.value="";select.append(empty);q.opcoes.forEach((o,i)=>{const option=el("option",o);option.value=String(i);select.append(option)});picks.push(select);box.append(select)}
const submit=el("button","Conferir desafio","bt");submit.onclick=async()=>{if(picks.some(x=>x.value==="")){status.textContent="Responda todas as questões.";return}submit.disabled=true;try{const ans=await acao("cain_study",{op:"answer",challenge:c.id,answers:picks.map(x=>Number(x.value))});box.append(el("p","Resultado: "+ans.score+"/3"));for(const item of ans.grades){box.append(el("p",(item.ok?"Certo: ":"Resposta: ")+item.correct+" · "+item.explanation))}}catch(e){status.textContent=e.message;submit.disabled=false}};box.append(submit);card.append(box)
}catch(e){status.textContent=e.message;challenge.disabled=false}};card.append(yes,no,challenge);results.append(card)}
}catch(e){status.textContent=e.message}finally{b.disabled=false}}
}
new MutationObserver(show).observe(document.querySelector("#conteudo"),{childList:true});show()
})();
