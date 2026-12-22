"use strict";
const assert=require("node:assert/strict"),m=require("../ASTRAL_PC/web/estudo-ordem");
assert.deepEqual(m.rank([]),["L1","L2"]);
assert.deepEqual(m.rank([["L10",1],["L2",false]]),["L1","L2"]);
assert.throws(()=>m.add([],"L10",1));
assert.throws(()=>m.add([],"L2",0));
assert.equal(m.valid(Array(30).fill(["L2",1])).length,24);
// Hypothetical task scenarios. Correlated explicit votes; no human data or claims.
const tasks=[
 ["converter-hora","L1",[["L1",1],["L1",1],["L2",1]]],
 ["comparar-calendarios","L1",[["L1",1],["L1",1],["L2",-1]]],
 ["seguir-longitude-solar","L2",[["L2",1],["L2",1],["L1",1]]],
 ["equacao-do-centro","L2",[["L2",1],["L1",-1],["L2",1]]],
 ["dia-juliano","L1",[["L1",1],["L2",1]]],
 ["anomalia-solar","L2",[["L1",1],["L2",1]]]
];
const hit=(fn)=>tasks.filter(([,want,h])=>fn(h)===want).length;
const recent=h=>h.at(-1)[1]>0?h.at(-1)[0]:h.at(-1)[0]==="L1"?"L2":"L1";
const result={tarefas:tasks.length,ordemOriginal:hit(()=>"L1"),ultimoVoto:hit(recent),votosAcumulados:hit(h=>m.rank(JSON.parse(JSON.stringify(h)))[0])};
assert.deepEqual(result,{tarefas:6,ordemOriginal:3,ultimoVoto:3,votosAcumulados:5});
console.log(JSON.stringify(result,null,2));
