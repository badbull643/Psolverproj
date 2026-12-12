const assert=require('assert'),fs=require('fs'),vm=require('vm');
class Item{
 constructor(){this.children=[]}
 append(b){this.children.push(b)}
 setAttribute(k,v){this[k]=v}
 click(){this.onclick?.()}
 replaceChildren(...x){this.children=x}
 insertRow(){let b=new Item;this.append(b);return b}
 insertCell(){return this.insertRow()}
}
const html=fs.readFileSync('Shape_Decision_Lab_V48.html','utf8');
const els=Object.fromEntries(Array.from(html.matchAll(/ id=(\w+)/g),m=>[m[1],new Item]));
els.mode.value='lazy';
let blob;
const context={performance,Blob,URL:{createObjectURL(x){blob=x},revokeObjectURL(){}},setTimeout:()=>{},document:{getElementById:k=>els[k],createElement:()=>new Item}};
vm.runInNewContext(html.split('<script>')[1].split('</script>')[0],context);
assert.equal(els.cost.textContent,4);
for(let mode of ['degree','dp','lazy']){
 els.mode.value=mode;
 for(let [j,c] of [5,4,4,16].entries()){
  els.ex.children[j].click();assert.equal(els.cost.textContent,c);
  els.compare.click();assert.equal(els.comp.children[0].children.length,3);
  for(let x=0;x<256;x++){
   els.reset.click();
   for(let i=0;i<8&&!els.answers.hidden;i++)els[x>>i&1?'one':'zero'].click();
   assert(els.answers.hidden);
  }
  els.save.click();
 }
}
els.text.value='111';els.run.click();assert(els.err.textContent);
els.kind.value='xor';els.w.value='1';els.text.value='a=0';els.run.click();assert(els.err.textContent);
els.kind.value='expr';els.text.value='a & !a';els.run.click();assert.equal(els.cost.textContent,0);
blob.text().then(x=>fs.writeFileSync('export.json',x));
