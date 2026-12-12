const fs=require('fs'),vm=require('vm'),assert=require('assert')
const html=fs.readFileSync('V60_Question_Lab.html','utf8')
const nodes={}
for(const a of html.matchAll(/ id="(.*?)"/g))nodes[a[1]]={value:'0',setAttribute(){}}
const ctx=vm.createContext({document:{getElementById:i=>nodes[i]}})
function run(s){return vm.runInContext(s,ctx)}
run(html.split('<script>')[1].split('</script>')[0])
for(const mode of ['exact','prob']){
 nodes[mode].onclick()
 for(let i=0;i<4;i++){
  nodes.example.value=i;nodes.example.onchange()
  for(let j=0;j<(mode==='exact'?15:4);j++){
   const rates=[...nodes.bars.innerHTML.matchAll(/<strong>([\d.]+)%/g)].map(m=>+m[1]).sort((a,b)=>a-b)
   assert.deepStrictEqual(rates,mode==='exact'?(j<4?[25,25,25,25]:j<6?[0,0,50,50]:[0,0,0,100]):j<3?[50,50]:[43.75,56.25])
   if(!nodes.next.disabled)nodes.next.onclick()
  }
  if(mode==='exact')assert.match(nodes.explain.textContent,/has [1357] ones/)
  nodes.back.onclick();nodes.reset.onclick();assert(nodes.back.disabled)
 }
}
console.log('all eight walkthroughs verified')
