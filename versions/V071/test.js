const fs=require('fs'),assert=require('assert'),D={size:{value:3}};
const document={getElementById:id=>D[id]??={}};
eval(fs.readFileSync('V71_Conflict_Lab.html','utf8').split('<script>')[1].split('</script>')[0]+
`
for(let i=0;i<8;i++){selected=i;assert.equal(topPanel().split(' ').filter(Boolean).length,3-[...ABC].filter((_,j)=>i>>j&1).length)}
for(let k=2;k<=6;k++){
 el('size').value=k;reset();
 for(let i=0;i<k;i++){assert(draw().includes('?'));next()}
 assert.equal(asked,k);assert(!draw().includes('?'));
 for(const p of possible)assert.notEqual(draw()[Math.floor(p/3)],ABC[p%3])
 reset();for(let j=0;j<3*k;j++)ask(j);assert.equal(possible.length,1);assert.equal(last,'Yes. ')
}
`)
console.log('PASS. Eight selections and five group sizes.')
