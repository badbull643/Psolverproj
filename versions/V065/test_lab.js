const fs=require('fs'),vm=require('vm'),assert=require('assert');
const script=fs.readFileSync('V65_Trial_Explorer.html','utf8').split('<script>')[1].split('</script>')[0];
const elements={};for(const id of ['trial','base','price','cards','detail','chart'])elements[id]={value:({trial:'A',base:'mrv',price:'10000000'})[id]||''};
const context={document:{getElementById:k=>elements[k]}};
vm.runInNewContext(script,context);
let n=0;
for(const line of fs.readFileSync('penalties.csv','utf8').trim().split(/\r?\n/).slice(1)){
 const [t,f,m,p,c]=line.split(',');
 if(f!='all'||m=='guided')continue;
 elements.trial.value=t;elements.base.value=m;elements.price.value=p;context.draw();
 assert(Math.abs(context.stats(t,m,+p).gb-(+c))<0.00001);
 assert.equal(elements.chart.innerHTML.split('<button').length,25);n++;
}
assert(n===54);console.log(n+' trial, arm and penalty settings matched the published aggregates.');
