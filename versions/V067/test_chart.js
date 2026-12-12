const fs=require('fs'),assert=require('assert');
let doc={};
function stub(){return {appendChild(b){doc[b.id]=b},setAttribute(k,v){this[k]=v}}}
let document={getElementById:id=>doc[id]??=stub(),createElement:stub};
eval(fs.readFileSync('V67_Jump_Explorer.html','utf8').split('<script>')[1].split('</script>')[0]+
`
assert(Object.keys(db).length===1013);
for(let key of Object.keys(db)){
 choose(+key);
 assert(!/undefined|NaN/.test(el('chart').innerHTML+el('math').innerHTML));
 assert(el('proof').textContent.includes('Verified'));
}
el('split').onclick();assert(el('headline').textContent.startsWith('2 '));assert(el('example').textContent.endsWith('= 15'));
el('link').onclick();assert(el('headline').textContent.startsWith('One'));assert(el('proof').textContent.includes('2 < 8'));
`);
console.log('PASS · 1013 interactive certificates');
