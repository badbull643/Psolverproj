const fs=require('fs'),assert=require('assert'),elements={};
const document={getElementById:id=>elements[id]??={style:{},querySelectorAll(){return this.buttons=Array.from(this.innerHTML.matchAll(/<button/g),()=>({}))}}};
elements.case={value:'integer_fee_2_7_0'};elements.scale={value:'p1'};
eval(fs.readFileSync('Question_Lab.html','utf8').split('<script>')[1].split('</script>')[0]+
`
for (let scale of ['p1','p1_x10']) {
let total=0;
for(let k of keys){
 el('case').value=k;el('scale').value=scale;show();
 el('answers').buttons[2].onclick();
 total+=el('out').textContent.split('Settled points include ')[1].split(' = ').length-1;
 for(let j=0;j<data[k].rows.length;j++){
 el('grid').buttons[j].onclick();
 for(let v of [0,1]){
 el('answers').buttons[v].onclick();
 assert(el('out').textContent.includes((v===0?j+1:data[k].rows.length-j)+' of '+data[k].labels.length+' patterns'));
 }
 }
}
assert.equal(total,scale==='p1'?17:16);
console.log(scale,total,'all question controls passed');
}
`)
