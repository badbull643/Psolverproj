import json,sys,subprocess,zipfile,tempfile
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(dir=root) as td:
 with zipfile.ZipFile(root/'V7_original.zip') as z:
  import hashlib
  for line in z.read('SHA256SUMS.txt').decode().splitlines():
   h,p=line.split(maxsplit=1);assert hashlib.sha256(z.read(p)).hexdigest()==h
  z.extractall(td)
 subprocess.run([sys.executable,'analyse.py'],cwd=td,check=True)
 sys.path.insert(0,td)
 import rank,engine
 pr=rank.load()
 rows=list(map(json.loads,open(Path(td)/'v7_local_rankings.jsonl')))
 s=rank.summarize(rows,pr)
 results=[]
 for d,m in zip(pr['records'],s['decisions']):
  assert d['id']==m['id']
  def solve(i):
   used=0;calls=[];ans=None
   assert i in d['orders'][0]
   for include in [1,0]:
    ids=list(engine.bits(d['available']^(1<<i)))
    t=dict(columns=[d['columns'][j] for j in ids],rows=d['rows'],target=d['residual']^(d['columns'][i] if include else 0),bound=d['remaining']-include)
    z=engine.search(t,cap=300000-used);used+=z['work_total']
    calls.append([z['status'],z['work_total'],z['wall_ns']])
    if z['status']=='unknown':break
    if z['support']!=None:
     ans=(include<<i)|sum(1<<ids[q] for q in engine.bits(z['support']))
     assert ans&~d['available']==0 and ans.bit_count()<=d['remaining'] and engine.syndrome(d['columns'],ans)==d['residual']
     break
    if used>=300000:break
   return dict(work=used,calls=calls,support=ans)
  for name,i in [('index',min(d['orders'][0])),('gain',d['gain']),('qwen',m['aggregated'])]+[(k,v['best']) for k,v in d['lookahead'].items()]:
   a=solve(i)
   if a['calls'][0][0]!='unknown':assert (a['calls'][0][0]=='solved')==(i in d['viable'])
   cost=sum(r['wall_ns'] for r in rows if r['id']==d['id']) if name=='qwen' else sum(b['wall_ns'] for b in d['lookahead'][name]['branches'].values()) if name in d['lookahead'] else None
   results.append(dict(id=d['id'],method=name,first=i,prior_ns=cost,**a))
 for name in dict.fromkeys(x['method'] for x in results):
  a=[x for x in results if x['method']==name]
  print(name,sum(x['calls'][0][0]=='solved' for x in a),sum(x['support']!=None for x in a),sum(x['work'] for x in a),sum(c[2] for x in a for c in x['calls'])/1e6,sum(x['prior_ns'] or 0 for x in a)/1e6)
 json.dump(results,open('replay_results.json','w'),indent=1)
