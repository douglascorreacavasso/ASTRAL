"use strict";
const Grafo=require("./cain_r24/R17/motores/grafo_aprendizado.js");
let data="";
process.stdin.setEncoding("utf8");process.stdin.on("data",c=>{data+=c;if(data.length>2e6)process.exit(2)});
process.stdin.on("end",()=>{try{
const x=JSON.parse(data),g=new Grafo("astral-cain-"+x.owner,{tarefa:"study-routes",armazenamento:null});
for(const row of x.feedback){if(!Array.isArray(row.path)||row.path.length!==3||typeof row.useful!=="boolean")throw Error("ledger");
for(let i=0;i<3;i++)g.registrar("stage-"+i,row.path[i],"stage-"+(i+1),row.useful,1,{domain:"astral_study"},row.receipt+"-"+i)}
const scores={};for(const a of g.arestas())scores[a.acao.toUpperCase()]=(scores[a.acao.toUpperCase()]||0)+a.acertos-a.erros;
console.log(JSON.stringify({scores,graph:g.exportarJson(),stats:g.estatisticas()}))
}catch(e){console.error(e.message);process.exitCode=1}});
