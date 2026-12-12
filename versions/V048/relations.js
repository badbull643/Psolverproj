const fs=require("fs"),shape=require("./core.js"),tasks=fs.readFileSync("parity.jsonl","utf8").trim().split("\n").map(x=>JSON.parse(x));
const modes=["lazy","degree","greedy-lazy","greedy-degree","dp"];
for(let m of modes)for(let t of tasks.filter((_,i)=>i%13===0))shape(t,m);
let log=[],out=fs.openSync("relations.jsonl","w");
for(let r=0;r<5;r++)for(let [i,t] of tasks.entries()){
 for(let j=0;j<5;j++){
 let m=modes[(j+i+r)%5],a=shape(t,m);
 let start=performance.now(),str=JSON.stringify(a),elapsed=performance.now()-start;
 if(!r)fs.writeSync(out,str+"\n");
 log.push([i,m,r,a.plan.cost,a.ok,a.initial,a.count.states,a.count.obligations,a.count.plans,a.count.degree,Object.keys(a.nodes).length,str.length,...a.ms,elapsed]);
 }}
fs.closeSync(out);fs.writeFileSync("rtimes.json",JSON.stringify(log));
