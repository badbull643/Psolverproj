const shape=require('./core'),assert=require('assert');
let count=0;
for(let [N,k] of [[8,2],[4,3]])for(let j=0;j<k**N;j++){
 let arr=Array.from({length:N},(_,i)=>Math.floor(j/k**i)%k);
 let f=k===2?arr.join(""):arr.map(x=>x+1);
 for(let w of [Array(Math.log2(N)).fill(1),Array.from({length:Math.log2(N)},(_,i)=>i+1)]){
 let D=shape({f,w},"dp").plan.cost;
 for(let mode of ["lazy","degree","greedy-degree","greedy-lazy"]){
 let a=shape({f,w},mode);
 assert(a.ok?a.plan.cost===D:mode.startsWith("greedy")&&a.plan.cost>=D);
 }
 count++;
 }}
console.log(count,"comparisons passed");
