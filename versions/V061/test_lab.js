const fs=require('fs'),vm=require('vm'),assert=require('assert')
const html=fs.readFileSync('V61_Question_Lab.html','utf8'),nodes={}
for(const q of html.matchAll(/ id="([^"]+)"/g))nodes[q[1]]={value:'0'}
for(const [k,v] of Object.entries({p:80,r:65,a:10,b:10,k:8,d:3,group:'all',size:1024}))nodes[k].value=v
const ctx=vm.createContext({document:{getElementById:k=>nodes[k]}})
vm.runInContext(html.split('<script>')[1].split('</script>')[0],ctx)
assert.equal(nodes.big.textContent,'-1.000');nodes.worth.onclick();assert.equal(nodes.big.textContent,'+3.000')
nodes.delay.onclick();assert.equal(nodes.big.textContent,'2.625')
nodes.data.onclick();assert.equal(nodes.big.textContent,'16.790')
let n=0
for(const r of fs.readFileSync('summary.csv','utf8').trim().split(/\r?\n/).slice(1)){
 const [size,g,arm,cost]=r.split(',')
 if(arm==='guard'){nodes.size.value=size;nodes.group.value=g;nodes.group.oninput();assert.equal(nodes.big.textContent,Number(cost).toFixed(3));n++}
}
assert.equal(n,18);console.log('both example calculators and 18 benchmark views passed')
