const fs=require("fs"),assert=require("assert"),s=fs.readFileSync("V75_Choice_Lab.html","utf8").split("<script>")[1].split("</script>")[0];
const ui={},document={getElementById:id=>ui[id]??={setAttribute(){}}};
eval(s+`
for(let a=0;a<2;a++){
 let ok=X.slice(1).filter(q=>plan(a,q).works);
 assert.deepEqual(ok,a?[6]:[]);
 for(let q of ok){
 const {Y,sides}=plan(a,q);
 for(let x of X){let [v,i,j]=sides[dot(q,x)].fit;assert.equal(Y[x],dot(v,x)?j:i)}
 }
}
el('swap').onclick();el('all').onclick();assert.equal(el('sel').value,'6');
`);
console.log('Interactive logic passed.')
