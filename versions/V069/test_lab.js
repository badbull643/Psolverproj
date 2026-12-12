const fs=require('fs'),assert=require('assert'),dom={};
function stub(){return {style:{},appendChild(x){dom[x.id]=x},setAttribute(k,v){this[k]=v}}}
const document={getElementById:id=>dom[id]??=stub(),createElement:stub};
document.getElementById('width').value=8;
const log=JSON.parse(fs.readFileSync('stress.json')),s=JSON.parse(fs.readFileSync('inputs.json')).find(t=>t.seed===69240);
eval(fs.readFileSync('V69_Failure_Lab.html','utf8').split('<script>')[1].split('</script>')[0]+
`
assert.deepStrictEqual(s.A,A);assert.deepStrictEqual(s.b,b);
for(let k=0;k<4;k++)assert.equal(show(k),k===3);
for(let v=2;v<=12;v++){e('width').value=v;const [a,c]=draw();if(v<=8)assert.deepStrictEqual(log.filter(t=>t.d===v).map(t=>t.queries),[c,a]);}
`);
console.log('PASS · four output choices and eleven dimensions');
