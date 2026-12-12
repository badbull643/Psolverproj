const fs=require('fs'),assert=require('assert'),data={},document={getElementById:id=>data[id]??={style:{},setAttribute(){}}};
const code=fs.readFileSync('V76_Discovery_Lab.html','utf8').split('<script>')[1].split('</script>')[0];
eval(code+`
const read=f=>JSON.parse(fs.readFileSync(f+'.json','utf8')),k='integer_fee_2_7_0',D=read('inputs')[k];
D[0].forEach(([x,y],i)=>{for(let a=0;a<=1;a++)assert.equal(1<<rule(x,y,a),D[2][i])});
for(let m of [0,1]){
 let errs=[];
 for(let x=1;x<=14;x++)for(let y=1;y<=14;y++)if(rule(x,y,m)!==truth(x,y))errs.push([x,y]);
 assert.deepEqual(errs,read('extension')[k][m?'small_errors':'tree_errors'])
}
el('example').onclick();assert(el('score').textContent.startsWith('21 '));el('simple').onclick();assert(el('score').textContent.startsWith('0 '));
`);
console.log('Lab logic passed.')
