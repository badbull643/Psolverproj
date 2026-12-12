"""Create the single-file, offline V66 figure."""
import json,csv
from pathlib import Path
def read(name):
    with open(name+'.csv',newline='') as f:return list(csv.DictReader(f))
data=[[r['kind'],r['family'],int(r['j']),r['arm'],*[int(r[x]) for x in ('calls','local','check')]] for r in read('totals') if r['family']!='all']
extra=[[r['kind'],r['family'],int(r['h']),r['arm'],*[int(r[x]) for x in ('calls','local','check')]] for r in read('stress')]
html="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width, initial-scale=1">
<title>When does reuse pay? · V66</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f4f4ef;color:#183638;font:16px/1.5 system-ui,sans-serif}main{max-width:1020px;margin:auto;padding:4vw 3vw}h1{font:normal clamp(33px,5vw,56px)/1.08 Georgia;margin:10px 0 20px}h2{font:normal 26px Georgia}header{border-top:4px solid #00675d;padding-top:18px}b,small{font-weight:650}small{letter-spacing:2px;color:#00675d}p{max-width:82ch}section{background:white;border:1px solid #dae1dc;border-radius:12px;padding:20px;margin-top:18px}label{display:flex;flex-direction:column;font-weight:600;font-size:13px;gap:5px;flex:auto}nav,.metrics{display:flex;flex-wrap:wrap;gap:14px}select{font:inherit;color:inherit;padding:10px;background:white;border:1px solid #c7d4d0;border-radius:6px}input{accent-color:#00675d}strong{display:block;font:normal 28px Georgia;color:#00675d}.metrics div{flex:auto}svg{width:100%;display:block}table{width:100%;border-collapse:collapse;text-align:right;font-size:14px;font-variant-numeric:tabular-nums}td,th{white-space:nowrap;padding:9px 6px;border-bottom:1px solid #e1e7e4}td:first-child,th:first-child{text-align:left}tr.focus{background:#e0f3ed}aside{overflow:auto}#status{background:#e0f3ed;padding:12px;border-radius:6px}footer{font-size:14px;color:#4a6264}#legend{color:#913f21;font-weight:600}#legend b{color:#00675d}
</style>
<main><header><small>SHAPE OF A PROBLEM &nbsp; / &nbsp; V66</small>
<h1>When does reuse pay?</h1>
<p>Learn a rule for a whole span of inputs or solve one request at a time? Compare cumulative work across 12 requests to the same linear map. Every method pays for eight earlier steps and independent checking.</p></header>
<nav>
<label>Follow-up inputs<select id=kind><option value=mixture>Related combinations</option><option value=independent>Fresh random vectors</option></select></label>
<label>Maps<select id=family><option value=all>All 30 maps</option><option value=apps>24 applications only</option><option value=walk>Walks</option><option value=domino>Dominoes</option><option value=divisor>Divisor sums</option><option value=ring>XOR ring</option><option value=dense>Dense control</option></select></label>
<label>Price per call<select id=price><option>1</option><option selected>100</option><option>10000</option></select></label>
<label>Requests <output id=count>12</output><input id=jobs type=range min=1 max=12 value=12></label>
</nav>
<section><small>FROZEN COMPARISON &nbsp; / &nbsp; 1,009 STEPS</small>
<div class=metrics id=metrics aria-live=polite></div>
<p id=legend><b>● Compiled span</b> &nbsp; ◆ Cheapest other frozen method at each prefix</p>
<svg id=chart role=img aria-label="Cumulative cost against number of requests" viewBox="0 0 780 298"></svg>
<p id=status></p><aside><table><thead><tr><th>Method</th><th>Calls</th><th>Local work</th><th>Checking</th><th>Total cost</th></tr></thead><tbody id=scores></tbody></table></aside>
<p>The line for alternatives can switch methods between prefixes. At each prefix a single method serves all selected maps. Total cost adds priced calls, local work and checking. The first request is identical across workloads.</p></section>
<section><small>EXPLORATORY CONTROL &nbsp; / &nbsp; ALWAYS 12 REQUESTS</small>
<h2>Does the horizon change the result?</h2>
<p>This comparison adds cached matrix squares after the main run. The data were already exposed. The price and map filters still apply.</p>
<aside><table><thead><tr><th>Steps</th><th>Compiled span</th><th>Best alternative</th><th>Its cost</th><th>Saving</th></tr></thead><tbody id=stress></tbody></table></aside></section>
<footer><p>Negative savings mean compilation costs more. Values are aggregate model units, not milliseconds. Related follow-ups are deliberately generated inside the original span. The four applications use a supplied binary linear encoding. Dense maps are random controls.</p></footer></main>
<script>
const primary=PRIMARY,extra=EXTRA;
const names={literal:'Literal cache',span:'Span simulation',krylov:'Krylov',answers:'Cached answers',matrix:'Powered matrix',orbit:'Compiled span',squares:'Cached squares'};
const el=id=>document.getElementById(id),fmt=n=>n.toLocaleString('en-GB'),saving=(a,b)=>(100*(b-a)/b).toFixed(2)+'%';
function render(){
 const j=+el('jobs').value,f=el('family').value,p=+el('price').value,k=el('kind').value;
 el('count').textContent=j;
 function group(rows,t){
 let totals={};
 for(let [kind,fam,h,arm,c,l,v] of rows){
 if(kind!==k||h!==t||!(f==='all'||f===fam||(f==='apps'&&fam!=='dense')))continue;
 const a=totals[arm]??={arm,c:0,l:0,v:0,cost:0};a.c+=c;a.l+=l;a.v+=v;a.cost+=p*c+l+v;
 }
 let all=Object.values(totals).sort((a,b)=>a.cost-b.cost);
 return {all,a:totals.orbit.cost,b:all.find(r=>r.arm!=='orbit')};
 }
 let series=Array.from({length:12},(_,i)=>group(primary,i+1)),{all,a,b}=series[j-1];
 let start=series.findIndex((r,i)=>series.slice(i).every(x=>x.a<x.b.cost));
 el('metrics').innerHTML=[['Compiled span',fmt(a)],[names[b.arm],fmt(b.cost)],['Saving',saving(a,b.cost)]].map(([l,v])=>'<div>'+l+'<strong>'+v+'</strong></div>').join('');
 el('status').textContent=start<0?'No sustained lead through request 12.':'Compilation first stays ahead of every frozen alternative from request '+(start+1)+' through request 12.';
 el('scores').innerHTML=all.map(r=>'<tr class="'+(r.arm==='orbit'?'focus':'')+'"><td>'+names[r.arm]+'</td>'+[r.c,r.l,r.v,r.cost].map(x=>'<td>'+fmt(x)+'</td>').join('')+'</tr>').join('');
 let top=Math.max(...series.flatMap(r=>[r.a,r.b.cost]))*1.08,x=i=>110+58*i,y=v=>252-226*v/top,svg='';
 for(let i=0;i<=4;i++){let v=top*i/4;svg+='<path stroke="#dce4df" d="M105 '+y(v)+'H760"/><text x="98" text-anchor="end" y="'+(y(v)+5)+'">'+fmt(Math.round(v))+'</text>'}
 svg+='<path stroke="#607575" stroke-dasharray="4 3" d="M'+x(j-1)+' 12V252"/>';
 for(let i=0;i<12;i++)svg+='<text x="'+x(i)+'" y="279" text-anchor="middle">'+(i+1)+'</text>';
 for(let u of [0,1]){let colour=u?'#a04722':'#00675d',values=series.map(r=>u?r.b.cost:r.a);
 svg+='<polyline fill="none" stroke="'+colour+'" stroke-width="3" points="'+values.map((v,i)=>x(i)+','+y(v)).join(' ')+'"/>';
 values.forEach((v,i)=>{let z=i===j-1?6:4;svg+='<g transform="translate('+x(i)+' '+y(v)+')" fill="'+colour+'"><title>Request '+(i+1)+' · '+fmt(v)+'</title>'+(u?'<rect x="-'+z+'" y="-'+z+'" width="'+(2*z)+'" height="'+(2*z)+'" transform="rotate(45)"/>':'<circle r="'+z+'"/>')+'</g>'})}
 el('chart').innerHTML=svg;
 el('stress').innerHTML=[997,1009,1024].map(h=>{let {a,b}=group(extra,h);return '<tr><td>'+h+'</td><td>'+fmt(a)+'</td><td>'+names[b.arm]+'</td><td>'+fmt(b.cost)+'</td><td>'+saving(a,b.cost)+'</td></tr>'}).join('');
}
for(let id of ['kind','family','price','jobs'])el(id).addEventListener('input',render);render();
</script></html>"""
Path('V66_Reuse_Explorer.html').write_text(html.replace('PRIMARY',json.dumps(data,separators=(',',':'))).replace('EXTRA',json.dumps(extra,separators=(',',':'))))
