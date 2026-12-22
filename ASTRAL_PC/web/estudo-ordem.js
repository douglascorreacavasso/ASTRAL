"use strict";
// Non-profile browser-only votes. Never read lesson progress, people or the graph.
const AstralStudy = (() => {
 const labels=Object.freeze({L1:"Tempo universal e dia juliano",L2:"Posição aparente do Sol"});
 const ids=Object.keys(labels), cap=24;
 const valid=h=>Array.isArray(h)?h.slice(-cap).filter(v=>Array.isArray(v)&&v.length===2&&ids.includes(v[0])&&[1,-1].includes(v[1])):[];
 function add(h,id,v){if(!ids.includes(id)||![1,-1].includes(v))throw new TypeError("preferência inválida");return valid([...valid(h),[id,v]]);}
 function rank(h){
   h=valid(h);
   const score=id=>{const a=h.filter(r=>r[0]===id);return a.reduce((s,r)=>s+r[1],0)/(a.length+2);};
   return ids.slice().sort((a,b)=>score(b)-score(a));
 }
 return Object.freeze({labels,valid,add,rank});
})();
if(typeof module!=="undefined")module.exports=AstralStudy;
if(typeof window!=="undefined"){
 const key="astral_ordem_material_v1";
 const content=document.querySelector("#conteudo");
 const read=()=>{try{return AstralStudy.valid(JSON.parse(localStorage.getItem(key)));}catch{return[];}};
 function render(){
  if(content.querySelector("#estudo-ordem"))return;
  const cards=[...content.querySelectorAll('form[data-aba=aulas]')];
  if(!Object.keys(AstralStudy.labels).every(id=>cards.some(f=>f.elements.licao?.value===id)))return;
  const box=document.createElement("section");box.id="estudo-ordem";box.className="caixa";
  function draw(){
   box.replaceChildren();
   const order=AstralStudy.rank(read());
   const el=(tag,t)=>{const n=document.createElement(tag);n.textContent=t;return n;};
   const button=(text,cb)=>{const b=el("button",text);b.type="button";b.className="mini";b.onclick=cb;return b;};
   const status=el("p",order.map(id=>AstralStudy.labels[id]).join(" → "));status.setAttribute("role","status");
   box.append(el("h2","Minha lista de estudo (cálculos)"),el("p","Ordem experimental por votos explícitos locais. Não usa mapas, perfil ou histórico de leitura."),status);
   for(const id of order){
    const title=AstralStudy.labels[id], row=el("p",title+" ");
    const open=button("Abrir",()=>aba("aulas",{licao:id}));open.setAttribute("aria-label","Abrir "+title);row.append(open);
    for(const [vote,name]of [[1,"Priorizar"],[-1,"Rebaixar"]]){
     const b=button(name,()=>{try{localStorage.setItem(key,JSON.stringify(AstralStudy.add(read(),id,vote)));}catch{status.textContent="Armazenamento indisponível.";return;}draw();});
     b.setAttribute("aria-label",name+" "+title);row.append(b);
    }
    box.append(row);
   }
   box.append(button("Limpar preferências",()=>{try{localStorage.removeItem(key);}catch{status.textContent="Armazenamento indisponível.";return;}draw();}));
  }
  draw();content.prepend(box);
 }
 if(content)new MutationObserver(render).observe(content,{childList:true});
}
