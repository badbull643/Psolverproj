const fs=require('fs'),assert=require('assert'),d={mode:{selectedIndex:0},x:{value:2},y:{value:3},cap:{value:4}};
const document={getElementById:id=>d[id]??={}};
eval(fs.readFileSync('V70_Question_Lab.html','utf8').split('<script>')[1].split('</script>')[0]+
`
for(let m=0;m<2;m++)for(let c=1;c<=4;c++)for(let x of [-1,0,2])for(let y of [0,3]){
 d.mode.selectedIndex=m;d.cap.value=c;d.x.value=x;d.y.value=y;
 const [e,n,f,k]=search();assert.strictEqual(e,f);assert.equal(!!e,c>=(m?4:2));assert(n<=k)
 if(x==2&&y==3&&c==4)console.log(e,n,k)
}`);
console.log('PASS · 48 configurations')
