const fs=require('fs'),assert=require('assert'),data={},document={getElementById:i=>data[i]??={value:'3'}};
const s=fs.readFileSync('V74_Question_Lab.html','utf8').split('<script>')[1].split('</script>')[0];
eval(s+`
for(const f of ['hole','graph']){
 let cases=JSON.parse(fs.readFileSync(f+'_results.json','utf8'));
 for(let [id,v] of Object.entries(cases)){
  let [k,x]=id.split('_').map(Number),H=BigInt(f==='hole'?x:v[0]),r=solve(k,H);
  assert.equal(r.d,v[f==='hole'?0:2]);assert(!(r.S&H));
  for(let i=0;i<1<<k;i++)if(r.S){
   assert.equal(Boolean(r.S>>BigInt(i)&1n),r.qs.every(q=>bits(i&q)%2===bits(q)%2))
  }
 }
}
for(let j=2;j<=5;j++){el('size').value=j;boot();assert.equal(el('depth').textContent,2);el('other').onclick();assert.equal(el('depth').textContent,3);el('one').onclick();assert.equal(el('depth').textContent,j+2);el('clique').onclick();assert.equal(el('depth').textContent,2+Math.ceil(Math.log2(j)))}
`);
console.log('Interactive solver passed.')
