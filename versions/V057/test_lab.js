const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('V57_Operation_Lab.html','utf8');
let nodes={};for(const match of html.matchAll(/ id="([^"]+)"/g))nodes[match[1]]={};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0]+`
for(let i=0;i<5;i++){
 el('target').value=i;el('target').onchange();el('next').onclick();el('back').onclick();
 assert.equal(place,0);el('finish').onclick();
 console.log(i,history.length,el('check').textContent);
 assert.equal(el('check').textContent.startsWith('Verified'),i<4);
}
q.expr.forEach((e,i)=>{place=0;history=[];oracle=x=>fits(e,x);while(place!==null&&place>=0)ask();assert.equal(place,-1-i)});
console.log(q.expr.length,'simulation paths passed');
`,{document:{getElementById:id=>nodes[id]},console,assert});
