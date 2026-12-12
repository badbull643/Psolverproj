const fs=require('fs'),assert=require('assert'),dom={};
const document={getElementById:id=>dom[id]??={style:{}}};
eval(fs.readFileSync('V72_Question_Lab.html','utf8').split('<script>')[1].split('</script>')[0]+
`
const spec=JSON.parse(fs.readFileSync('inputs.json')).pick_three_6;
assert.deepEqual(X,spec[3]);assert.deepEqual(rules,spec[5]);
const rec=JSON.parse(fs.readFileSync('records.json'))['pick_three_6:point'];
for(let i=0;i<5;i++){
 step(i);let [P,w,j,h]=rec.trace[i+3];assert.equal(P[0][0],mask);assert.equal(h,bad[i]);
 if(i<4)assert(check(mask,1,0).includes(h));else assert.equal(check(mask,1,0).length,0);
}
let least=7;
for(let m=0;m<64;m++)for(let i=0;i<3;i++)for(let j=0;j<3;j++){
 $('even').selectedIndex=i;$('odd').selectedIndex=j;set(m);
 if(!check(m,i,j).length)least=Math.min(least,count(m));
}
assert.equal(least,4);
`);
console.log('PASS · five recorded attempts and 576 settings')
