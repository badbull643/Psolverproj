from pathlib import Path
import json
C=json.loads(Path('certificates.json').read_text())
cases={sum(2**(j-1) for j in r['J']):[r['g'],r['H'],r['D']] for r in C}
page=r"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Which jumps force a progression? · V67</title>
<style>
*{box-sizing:border-box}body{background:#f6f4ed;color:#16383d;margin:auto;font:16px/1.5 system-ui,sans-serif;max-width:940px;padding:4vw}h1,h2{font-family:Georgia,serif;font-weight:400;line-height:1.1}h1{font-size:clamp(32px,5vw,54px);max-width:17em;margin:20px 0}h2{font-size:26px;margin:10px 0}small{letter-spacing:2px;font-weight:bold;color:#116659}header{border-top:4px solid #127464;padding-top:18px}section{background:white;border:1px solid #d2dfda;border-radius:14px;margin:20px 0;padding:20px}button{font:inherit;border:1px solid #8ca9a0;background:white;color:#155753;padding:8px 12px;border-radius:7px;cursor:pointer}button[aria-pressed=true]{background:#136657;color:white}button:disabled{opacity:.55;cursor:default}nav{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0}#jumps button{min-width:44px}#chart{overflow-x:auto}svg{min-width:640px;width:100%;display:block}.formula{background:#f1f6f3;padding:12px;overflow-wrap:anywhere;border-left:4px solid #16816d;font:16px/1.6 ui-monospace,monospace}p{max-width:75ch}footer{font-size:14px}#proof{color:#135f53;font-weight:bold}
</style><header><small>SHAPE OF A PROBLEM &nbsp; / &nbsp; V67</small><h1>Which jumps force a progression?</h1>
<p>Pick at least two jumps. At every position n, multiply the terms that far ahead. The product must equal the same monic polynomial P evaluated at the current term. Its degree is the number of jumps, and its other coefficients are nonnegative integers. Every term is a positive integer.</p></header>
<section><small>CHOOSE THE JUMPS</small><nav id="jumps"></nav><nav><button id="link">Try 2 and 3</button><button id="split">Try 2 and 4</button><button id="long">Try 9 and 10</button></nav>
<h2 id="headline" aria-live="polite"></h2><p id="reason"></p>
<div id="chart"></div><p id="text"></p>
<div id="example" class="formula"></div></section>
<section><small>CHECK THE CALCULATION</small>
<h2>Can we control one step?</h2><p id="divide"></p><p>F counts how many jumps cross each step. The search found integer weights H and a scale D. Multiply the two polynomials and subtract from D. A remainder whose absolute coefficients sum to less than D proves the estimate used in the progression theorem.</p>
<div class="formula" id="math"></div><p id="proof"></p>
<p>The polynomial calculation certifies one part of the proof. To get an arithmetic progression we also use the positive integer assumption, a logarithm estimate, and the recurrence at every index. The finite diagram illustrates one example.</p></section>
<footer>Offline results for all 1,013 subsets of jumps 1 to 10 with at least two members. The plots show position horizontally and value vertically. The proof in V67_THEOREMS.md covers unbounded jump sizes.</footer>
<script>
const db=DATA,el=id=>document.getElementById(id),nums=n=>Array.from({length:n},(_,i)=>i);
const colours=['#116557','#bf572a','#645bb1','#986318','#245f9e'];
function poly(arr){return arr.map((a,i)=>a?((a>0?' + ':' − ')+(Math.abs(a)===1&&i?'':Math.abs(a))+(i?'z'+(i===1?'':'^'+i):'')):'').join('').replace(/^ \+ /,'')}
function draw(mask){
const [g,H,D]=db[mask],J=nums(10).filter(i=>mask&(1<<i)).map(i=>i+1),L=J.map(j=>j/g);
nums(10).forEach(i=>{let b=el('j'+i),on=J.includes(i+1);b.setAttribute('aria-pressed',on);b.disabled=on&&J.length===2});
el('headline').textContent=g===1?'One arithmetic progression':g+' interleaved progressions';
el('reason').textContent='The greatest common divisor of '+J.join(', ')+' is '+g+'. '+(g===1?'Even skipped neighbours are tied together by the full recurrence.':'Each jump stays in one residue class. The starting values are independent, while the increase within each colour must agree.');
let a=nums(16).map(i=>i+1+(g>1&&i%g===1?g:0)),Y=v=>216-9*v,X=i=>30+48*i;
let svg='<svg viewBox="0 0 786 260" role="img" aria-label="Example sequence '+a.join(', ')+'">';
for(let i=0;i<a.length;i++){
 let c=colours[i%g],x=X(i),y=Y(a[i]);
 if(i>=g)svg+='<line x1="'+X(i-g)+'" y1="'+Y(a[i-g])+'" x2="'+x+'" y2="'+y+'" stroke="'+c+'" stroke-width="2.5"/>';
 svg+='<circle cx="'+x+'" cy="'+y+'" r="6" fill="'+c+'"/><text x="'+x+'" y="'+(y-12)+'" text-anchor="middle" font-weight="bold" fill="'+c+'">'+a[i]+'</text><text x="'+x+'" y="239" fill="#517076" text-anchor="middle">'+(i+1)+'</text>';
}
el('chart').innerHTML=svg+'</svg>';el('text').textContent='The lines connect successive terms within each progression. This example increases by '+g+' per strand step. The numbers below are positions.';
el('example').textContent='P(x) = '+J.map(j=>'(x + '+j+')').join(' ')+'  •  P(1) = '+J.map(j=>a[j]).join(' × ')+' = '+J.reduce((r,j)=>r*a[j],1);
el('divide').textContent=g===1?'Use the selected jumps directly.':'A one-step bound fails across colours. Within each colour, divide the jumps by '+g+' to obtain '+L.join(', ')+'.';
const F=nums(Math.max(...L)).map(i=>L.filter(j=>j>i).length),R=nums(F.length+H.length-1).map(()=>0);R[0]=D;
F.forEach((x,i)=>H.forEach((y,j)=>R[i+j]-=x*y));let total=R.reduce((s,x)=>s+Math.abs(x),0);
el('math').innerHTML='F = '+poly(F)+'<br>H = '+poly(H)+'<br>D = '+D+'<br>D − FH = '+(poly(R)||'0');
if(!Number.isSafeInteger(total)||total>=D)throw Error('check failed');
el('proof').textContent='Verified here · '+total+' < '+D+'.';
}
for(let i=0;i<10;i++){let b=document.createElement('button');b.id='j'+i;b.textContent=i+1;b.onclick=()=>choose(state^(1<<i));el('jumps').appendChild(b)}
let state;function choose(m){state=m;draw(m)}
el('link').onclick=()=>choose(6);el('split').onclick=()=>choose(10);el('long').onclick=()=>choose(768);choose(10);
</script></html>"""
Path('V67_Jump_Explorer.html').write_text(page.replace('DATA',json.dumps(cases,separators=(',',':'))))
