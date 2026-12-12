from pathlib import Path
import json
def read(name):return json.loads(Path(name+'.json').read_text())
data=read('partial')
bank=read('a5_full')
s=read('screen')
witness=[[r['u'],r['size'],r['allowed']] for r in data['rows']]
bank=[[r['word'],r['gain'],r['exact'],a['allowed'],r['sizes']] for r,a in zip(bank,s)]
html="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>A name for a class · V68</title>
<style>
body{margin:0 auto;padding:4vw;max-width:930px;font:16px/1.52 system-ui,sans-serif;background:#f5f3ec;color:#1a383d}header{border-top:5px solid #19605b;padding-top:16px}h1,h2{font-family:Georgia,serif;font-weight:400;line-height:1.12}h1{font-size:clamp(32px,5vw,54px);margin:12px 0 18px}h2{font-size:25px;margin:8px 0}small{letter-spacing:2px;font-weight:650;color:#15635c}p{max-width:80ch}section{background:white;border-radius:12px;padding:20px;margin-top:20px}select{padding:8px;font:inherit;border:1px solid #afc2bf;border-radius:6px;background:white;color:inherit;max-width:100%}nav{display:flex;gap:12px;flex-wrap:wrap}label{font-weight:600;font-size:14px;display:grid;gap:6px}.bar{display:flex;gap:2px;height:22px;margin:8px 0 12px}.bar span{min-width:3px;background:#237970}.bar span:nth-child(even){background:#89bbac}.list{overflow-x:auto}table{border-collapse:collapse;font-size:14px;width:100%;text-align:left;white-space:nowrap}td,th{border-bottom:1px solid #d8e3e0;padding:6px}td:first-child{font-family:monospace}#answer{background:#e7f4ee;border-left:4px solid #19605b;padding:13px}footer{font-size:14px}
</style><header><small>SHAPE OF A PROBLEM &nbsp; / &nbsp; V68</small><h1>Is the name picking out a class?</h1>
<p>Start with 60 objects grouped into four sets of sizes 1, 15, 20 and 24. The last set contains two classes of 12. A good test separates those two without splitting any genuine class. What happens when a test gets credit for every pair it separates?</p></header>
<section><nav><label>Selection rule<select id=policy><option value=score>Most pairs separated</option><option value=early>First positive gain</option></select></label><label>Which pairs must stay together?<select id=rule><option value=any>No protection</option><option value=one>Check one symmetry</option><option value=full>Use all constructed classes</option></select></label><label>One symmetry<select id=pick></select></label></nav>
<p id=reason></p><div id=answer aria-live=polite></div><h2>Sizes of the resulting groups</h2><div id=bar class=bar></div><p id=sizes></p>
<p id=count></p><details><summary>How to read the words</summary><p>x is the test object, a is the supplied name and y ranges over all 60 objects. Uppercase letters reverse the corresponding element. Each test counts the choices of y that make the word equal the identity. A word such as xa can pick out a single object. Different words can describe the same class.</p></details></section>
<section><h2>First ten surviving positive tests</h2><div class=list><table><thead><tr><th>Word</th><th>Position</th><th>Gain</th><th>Class sizes</th><th>Correct</th></tr></thead><tbody id=list></tbody></table></div></section>
<footer><p>All 624 candidates and all 60 single-symmetry screens are embedded. Correctness labels come from an independent group calculation after ranking. A5 is an exposed example. One symmetry is sufficient here when it generates the whole group together with the stabilizer of the name. In 5 cases a partial check still picks a correct winner while admitting other wrong tests.</p></footer>
<script>
const B=BANK,W=MAPS,e=id=>document.getElementById(id);
e('pick').innerHTML=W.map(([u,k])=>'<option value="'+u+'">Map '+u+' · subgroup '+k+'</option>').join('');
function render(){
 const mode=e('rule').value,u=Number(e('pick').value),[_,sz,A]=W[u],ok=new Set(A);
 e('pick').disabled=mode!=='one';
 let pool=B.map(([w,g,x,passed,s],i)=>({w,g,x,passed,s,i})).filter(r=>r.g>0&&(mode==='any'||(mode==='one'?ok.has(r.i):r.passed)));
 if(e('policy').value==='score')pool.sort((a,b)=>b.g-a.g||a.i-b.i);
 const r=pool[0];
 e('reason').textContent=mode==='full'?'Reject any test that disagrees inside a constructed class.':mode==='any'?'Any split can earn credit, even inside an existing class.':sz===60?'The checked symmetry and the stabilizer generate all 60 elements.':'The generated subgroup has '+sz+' elements. Some incorrect tests survive.';
 e('answer').textContent=r.w+' at position '+(r.i+1)+' separates '+r.g+' pairs. '+(r.x?'Correct split.':'It breaks a genuine class.');
 e('bar').innerHTML=r.s.map(n=>'<span style="flex:'+n+'"></span>').join('');
 e('sizes').textContent=r.s.join(' + ')+' = 60';
 e('count').textContent=pool.length+' surviving positive tests, including '+pool.filter(v=>!v.x).length+' wrong splits.';
 e('list').innerHTML=pool.slice(0,10).map(v=>'<tr><td>'+v.w+'</td><td>'+(v.i+1)+'</td><td>'+v.g+'</td><td>'+v.s.join(', ')+'</td><td>'+(v.x?'Yes':'No')+'</td></tr>').join('');
 return r;
}
for(let k of ['pick','rule','policy'])e(k).onchange=render;
e('pick').value=W.find(w=>w[1]===60)[0];render();
</script></html>"""
Path('V68_Explorer.html').write_text(html.replace('BANK',json.dumps(bank,separators=(',',':'))).replace('MAPS',json.dumps(witness,separators=(',',':'))))
