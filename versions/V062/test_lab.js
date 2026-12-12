const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync('V62_Invariant_Lab.html','utf8'),nodes={}
for (const m of html.matchAll(/ id="([^"]+)"/g))nodes[m[1]]={value:0,style:{},setAttribute(){},children:Array.from({length:81},()=>({}))};
const ctx=vm.createContext({document:{getElementById:k=>nodes[k]}})
const run=s=>vm.runInContext(s,ctx);run(html.split('<script>')[1].split('</script>')[0])
for (let t=0;t<3;t++){
 run('change('+t+')');let n=run('D[index].n');
 for(let i=0;i<n;i++)for(let j=0;j<n;j++){
 run('pick('+i+','+j+')')
 assert(nodes.eq.textContent.includes('≡ 0 '))
 assert(nodes.conclusion.textContent.includes('All '+n*n+' squares'))
 }
 for(let k=0;k<run('D[index].w.length');k++){
 nodes.line.value=k;nodes.line.onchange();assert(nodes.pattern.textContent.includes('degree '+[1,2,4][t]+'.'))
 }
 nodes.witness.onclick();assert(nodes.conclusion.textContent.includes('makes a solution possible'));
}
console.log('all 170 squares, 13 sequences and 3 reduced covers passed')
