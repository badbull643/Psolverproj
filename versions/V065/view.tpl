<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>V65 · When did switching pay?</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#163037;background:#f8f8f4;font:16px/1.5 system-ui,sans-serif}main{max-width:1080px;margin:auto;padding:26px 4vw}header{border-top:5px solid #123d42;padding:15px 0}h1{font:normal clamp(30px,5vw,47px)/1.1 Georgia,serif;margin:10px 0}h2{font:normal 25px Georgia,serif;margin:6px 0}p{max-width:74ch;margin:10px 0}small,label{font-size:13px;color:#36565b}header small{font-weight:bold;letter-spacing:.12em}section,.cards{display:flex;gap:12px;flex-wrap:wrap}select{display:block;font:inherit;font-size:15px;padding:8px;border:1px solid #71868a;background:white;color:#173337;margin-top:4px;border-radius:4px}article,.card{background:white;border:1px solid #d0dcdc;padding:15px;border-radius:7px}.cards{margin:18px 0}.card{flex:1;min-width:140px}.card b{display:block;font:500 27px Georgia,serif}article{margin-bottom:16px}#detail{background:#103b42;color:#fff}#detail small{color:#c1e4dc}button{cursor:pointer;font:inherit}button:focus-visible,select:focus-visible{outline:3px solid #e78327}.r{font-size:13px;display:grid;grid-template-columns:minmax(96px,1fr) 3fr 72px;align-items:center;text-align:left;border:0;border-top:1px solid #e5ebe9;background:transparent;width:100%;padding:6px 2px;color:inherit;font-variant-numeric:tabular-nums}button.r:hover,.picked{background:#eef5f3}.r span:last-child{text-align:right}.axis{height:16px;position:relative;background:linear-gradient(90deg,transparent 49.8%,#7b9193 49.8%,#7b9193 50.2%,transparent 50.2%)}.axis i{position:absolute;top:2px;height:12px;border-radius:2px}.g{color:#007163}.o{color:#a64020}.scale{display:flex;justify-content:space-between;gap:8px;font-size:13px;font-weight:bold}.r strong{font-size:11px;font-weight:500;display:block}.r small{font-size:11px}.muted{color:#537176}#detail b{color:#f9d896}footer{font-size:14px;color:#46666b}
</style>
<main>
<header><small>THE SHAPE OF A PROBLEM · V65</small><h1>When did switching pay?</h1><p>The guided engine tied the 64-state delay on coverage. It cost more than plain search in both frozen trials. The two-loss stop rule applies.</p></header>
<section><label>Trial<select id="trial"><option>A</option><option>B</option></select></label>
<label>Compare guided with<select id="base"><option value="mrv">Plain search</option><option value="wait">64-state delay</option><option value="parts">Component checks</option><option value="both">Root modular tests</option><option value="each">Repeated modular tests</option><option value="cut">Conditional checks</option><option value="fixed">Fixed projection</option><option value="direct">Supplied product</option><option value="ungated">Ungated projection</option></select></label>
<label>Unresolved case penalty<select id="price"><option value="10000000">10 million · frozen</option><option value="1000000">1 million</option><option value="100000000">100 million</option></select></label></section>
<div class="cards" id="cards" aria-live="polite"></div>
<article id="detail" aria-live="polite"></article>
<article><h2>Cost by problem</h2><p class="muted">Select a row to inspect it above. Each bar shows the guided score divided by the comparison score. The centre is a tie. Equal distances mean equal factors on a logarithmic scale.</p><div class="scale"><span class="g">Guided cheaper</span><span>1×</span><span class="o">Guided dearer</span></div><div id="chart"></div></article>
<footer>Score is measured work for a completed proof. An unfinished search pays at least the selected penalty. The aggregate uses a geometric mean across 24 cases. Alternative penalties are sensitivity checks. They leave the frozen decision unchanged. The evidence comes from designed exact-cover problems. No new solver runs occur on this page.</footer>
</main>
<script>
const data=__DATA__, el=x=>document.getElementById(x), num=x=>Math.round(x).toLocaleString('en-GB');
let picked='640002';
const score=(a,p)=>a[1]=='cap'?Math.max(a[0],p):a[0];
function stats(t,m,p){
 const all=Object.entries(data).filter(([s,x])=>x.t==t);
 const avg=k=>Math.exp(all.reduce((a,[s,x])=>a+Math.log(score(x.arms[k],p)),0)/all.length);
 const solved=k=>all.filter(([s,x])=>x.arms[k][1]!='cap').length;
 return {all,ga:avg('guided'),gb:avg(m),sa:solved('guided'),sb:solved(m)}
}
function draw(){
 const t=el('trial').value,m=el('base').value,p=+el('price').value,{all,ga,gb,sa,sb}=stats(t,m,p);
 if(data[picked].t!==t)picked=t==='A'?'640002':'640102';
 const ratio=ga/gb;
 el('cards').innerHTML=[['Guided · '+sa+'/24 solved',num(ga)],['Comparison · '+sb+'/24 solved',num(gb)],['Guided / comparison',ratio.toFixed(3)+'×']].map(([a,b])=>'<div class="card"><small>'+a+'</small><b>'+b+'</b></div>').join('');
 const z=data[picked],a=z.arms.guided,b=z.arms[m];
 const tag=y=>({yes:'verified cover',no:'verified impossibility',cap:'unresolved'})[y];
 el('detail').innerHTML='<small>CASE '+picked+' · '+z.family.replace('_',' ')+' · '+z.route+'</small><h2>'+num(a[0])+' vs '+num(b[0])+' work units</h2><p>Guided returned '+tag(a)+'. The comparison returned '+tag(b)+'. These figures exclude penalties.</p>'+(z.root?'<p>The first signed witness cost <b>'+num(z.root)+'</b> units. Plain search finished in <b>'+num(z.arms.mrv[0])+'</b>. Building and reducing the pair equations cost another '+num(a[3])+' units.</p>':'')+(z.route==='growth'?'<p>Integer growth stopped the algebraic attempt. The method then returned to search.</p>':'')+(picked==='640117'?'<p>All ten arms reached the limit. A separate extended run proved impossibility and was excluded from scoring.</p>':'');
 el('chart').innerHTML=all.map(([s,x])=>{
 let r=score(x.arms.guided,p)/score(x.arms[m],p),w=Math.min(50,Math.abs(Math.log10(r))*12.5);
 return '<button class="r '+(s===picked?'picked':'')+'" onclick="picked=this.dataset.seed;draw()" data-seed="'+s+'"><span>'+s+'<strong>'+x.family.replace('_',' ')+'</strong></span><span class="axis"><i style="left:'+(r>=1?50:50-w)+'%;width:'+w+'%;background:'+(r<1?'#087666':'#bd502f')+'"></i></span><span>'+(r===1?'Tie':r.toPrecision(3)+'×')+'</span></button>'
 }).join('');
}
for(const k of ['trial','base','price'])el(k).onchange=draw;draw()
</script></html>
