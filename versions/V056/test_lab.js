const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync('V56_Example_Lab.html','utf8');
let nodes={};for(const match of html.matchAll(/ id="([^"]+)"/g))nodes[match[1]]={style:{}};
nodes.cap.value='6';
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0]+`
for(let b of ['4','5','6']){
 $('cap').value=b;$('cap').onchange();let max=0,total=0;
 for(let id=0;id<899;id++){
  start(id);$('finish').onclick();assert.equal(trail.at(-1),-id-1);
  max=Math.max(max,trail.length-1);total+=trail.length-1;
 }
 assert.equal(max,({4:44,5:13,6:10})[b]);console.log(b,max,total);
 $('hard').onclick();$('step').onclick();$('prev').onclick();assert.equal(trail.length,1);
 $('out').onclick();$('finish').onclick();let r=data.R[-1-trail.at(-1)];
 assert.ok(fits(r,path5.slice(0,4))&&!fits(goals,r));
}
`,{document:{getElementById:id=>nodes[id]},assert,console});
