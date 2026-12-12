const fs=require('fs'),assert=require('assert'),doc={};
const document={getElementById:k=>doc[k]??={value:k==='rule'?'any':'score'}};
eval(fs.readFileSync('V68_Explorer.html','utf8').split('<script>')[1].split('</script>')[0]+
`
for(const policy of ['early','score']){
 e('policy').value=policy;e('rule').value='any';
 assert(render().w===(policy==='score'?'xyya':'xa'));
 e('rule').value='full';assert(render().w==='xyaY');
 e('rule').value='one';let wins=0;
 for(let i=0;i<60;i++){e('pick').value=i;wins+=Number(render().x)}
 assert(wins===55);
}
`);
console.log('PASS 120 individual symmetry choices and four baseline comparisons');
