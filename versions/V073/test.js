const assert=require('assert'),fs=require('fs'),ui={};
const document={getElementById:id=>ui[id]??={value:'0'}};
const src=fs.readFileSync('V73_Operation_Lab.html','utf8').split('<script>')[1].split('</script>')[0];
eval(src+`
for(let t=0;t<2;t++){
 el('which').value=t;init();assert(!check(...get()).odd);assert(!find(false));
 if(t)assert.deepEqual(Y.map(y=>y<0?3:1<<y),JSON.parse(fs.readFileSync('inputs.json','utf8')).mixed_toll_4_1[2]);
 assert(find(true));assert(find(false));assert.equal(check(...get()).bad,0);
 let win=new Set();
 for(let u=0;u<N;u++)for(let v=0;v<N;v++)for(let g=0;g<16;g++)for(let c=0;c<2*N;c++){
 let r=check(u,v,g,c);if(!r.bad){assert(r.odd);win.add(g)}}
 assert.deepEqual([...win].sort((a,b)=>a-b),[1,2,4,7,8,11,13,14]);
}
`);
console.log("Lab logic checked on both tasks.")
