const shape=require("./core"),{parseTask,examples}=require("./input");
for(let [i,row] of examples.entries()){
 let t=parseTask(...row);t.id="demo"+i;
 for(let m of ["lazy","degree","dp"]){
 let a=shape(t,m);console.error(i,m,a.initial,a.plan.cost,a.plan.i,a.count.states);
 console.log(JSON.stringify(a));}
}
