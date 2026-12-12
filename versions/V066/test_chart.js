const fs=require('fs'),assert=require('assert');
const html=fs.readFileSync('V66_Reuse_Explorer.html','utf8');
const e={};for(let id of ['kind','family','price','jobs','chart','count','metrics','stress','status','scores']) e[id]={addEventListener:()=>{}};
const document={getElementById:k=>e[k]};
e.kind.value='mixture';e.family.value='all';e.price.value='100';e.jobs.value=12;
eval(html.split('<script>')[1].split('</script>')[0]+
`
assert(e.metrics.innerHTML.includes('1,502,656'));assert(e.status.textContent.includes('request 3 '));
e.kind.value='independent';render();assert(e.stress.innerHTML.includes('2,737,037'));assert(e.status.textContent.includes('request 7 '));
e.family.value='apps';render();assert(e.stress.innerHTML.includes('1,715,628'));
for(let k of ['independent','mixture'])for(let f of ['all','apps','walk','domino','divisor','ring','dense'])for(let p of [1,100,10000])for(let j=1;j<=12;j++){
 e.kind.value=k;e.family.value=f;e.price.value=p;e.jobs.value=j;render();
 for(let id of ['chart','metrics','scores','stress'])assert(!/undefined|NaN|Infinity/.test(e[id].innerHTML));
 assert(e.scores.innerHTML.split('<tr').length===7);
}
`);
console.log('PASS 504 filter states and selected totals');
