const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('V59_Question_Lab.html','utf8'),nodes={};
for(const s of html.matchAll(/ id="([^"]+)"/g))nodes[s[1]]={style:{}};
nodes.size.value='16';
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0]+`
let total=0;
for(let n of [4,8,16,32,64,128,256])for(let i=0;i<n;i++){
 $('size').value=String(n);start(i);let v=path(n,i);assert.equal(v.length,Math.log2(n)+2);
 for(let z of v){assert.ok(z.l<=i&&i<z.r);$('next').onclick()}
 assert.equal(v.at(-2).x,3*i);assert.ok(v.at(-2).a&&!v.at(-1).a);
 assert.ok($('next').disabled);$('back').onclick();assert.ok(!$('next').disabled);
 $('end').onclick();assert.equal(steps,v.length);$('reset').onclick();assert.equal(steps,0);total++
}
console.log(total,'paths passed')
`,{document:{getElementById:id=>nodes[id]},console,assert});
