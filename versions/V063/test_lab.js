const fs=require('fs'),vm=require('vm'),assert=require('assert');
const html=fs.readFileSync('V63_Transfer_Lab.html','utf8'),nodes={};
for(const m of html.matchAll(/ id="([^"]+)"/g))nodes[m[1]]={style:{},value:0,setAttribute(){}};
nodes.t.value=2;nodes.prime.value=5;
const ctx=vm.createContext({document:{getElementById:k=>nodes[k]}}),run=s=>vm.runInContext(s,ctx);
run(html.split('<script>')[1].split('</script>')[0]);
assert.equal((nodes.stats.innerHTML.match(/0.5200/g)||[]).length,3);
for(let x=-35;x<=35;x+=5)for(let y=-35;y<=35;y+=5){
 nodes.x.value=x;nodes.y.value=y;nodes.x.oninput()
 assert(!nodes.pic.innerHTML.includes('NaN'))
 const vals=[...nodes.stats.innerHTML.matchAll(/<strong>(.*?)<\/strong>/g)].map(v=>v[1])
 assert.equal(new Set(vals).size===1,x===0&&y===0)
}
nodes.m1.onclick();for(let t=2;t<=12;t++){nodes.t.value=t;nodes.t.oninput();assert(!nodes.pic.innerHTML.includes('NaN'))}
nodes.m2.onclick();
for(const p of [5,13,17]){
 nodes.prime.value=p
 for(let i=0;i<81;i++)for(let j=0;j<81;j+=10){
 if(i===j)continue
 run('first='+i+';second='+j+';grid()')
 if(nodes.msg.textContent.includes('coincide'))assert(nodes.stats.innerHTML.endsWith('<strong>0</strong></div>'))
 }}
console.log('225 displacements, 11 equality examples and 3 grid settings passed')
