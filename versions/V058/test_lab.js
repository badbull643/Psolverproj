const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('V58_Contradiction_Lab.html','utf8');
let nodes={};for(const s of html.matchAll(/ id="([^"]+)"/g))nodes[s[1]]={};
nodes.size.value='10';nodes.domain.value='sets';
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0]+`
let leaves=0;
function visit(t){
 let n=parseInt($('left').textContent);
 if(t.witness){assert.equal(n,3);leaves++;return}
 let lengths=[];
 for(let b of ['yes','no']){
   $(b).onclick();lengths.push(parseInt($('left').textContent));visit(t[b]);$('undo').onclick();
   assert.equal(parseInt($('left').textContent),n)
 }
 assert.equal(lengths[0]+lengths[1],n+2);assert.ok(Math.abs(lengths[0]-lengths[1])<=1)
}
for(let d of ['sets','arithmetic'])for(let b=4;b<=10;b++){
 $('domain').value=d;$('size').value=''+b;reset();assert.equal(parseInt($('left').textContent),b);visit(current.tree)
}
console.log(leaves,'terminal states checked');
`,{document:{getElementById:id=>nodes[id]},console,assert});
