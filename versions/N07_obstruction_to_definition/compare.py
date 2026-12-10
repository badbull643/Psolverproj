"""Compare adaptive synthesis with the natural direct symbolic linear algebra baseline."""
import json,time,statistics
from discover import *
from run_tests import make_family
rows=[]
for r in json.load(open('results.json'))['family']:
    n,d,seed=r['n'],r['planted_degree'],r['seed']; rules,a,p=make_family(n,d,seed)
    ms=features(n,d); target=lift(ms,0)^lift(ms,1<<a)
    ts=time.perf_counter(); b=compiled_basis(n,d,rules); c,_=b.separate(target); elapsed=time.perf_counter()-ts
    assert c is not None and verify_separator(rules,0,1<<a,frozenset(ms[i] for i in bits(c)))
    ts=time.perf_counter(); adaptive=synth(n,d,rules,0,1<<a); adapt_elapsed=time.perf_counter()-ts
    assert adaptive['status']=='PROVED_UNREACHABLE'
    rows.append(dict(n=n,d=d,seed=seed,direct_rank=len(b.rows),adaptive_rank=adaptive['rank'],direct_seconds=elapsed,adaptive_seconds=adapt_elapsed))
with open('comparison.json','w') as f:json.dump(rows,f,indent=2)
for n,d in [(8,2),(12,2),(24,2),(16,3)]:
    q=[r for r in rows if r['n']==n and r['d']==d]
    print(n,d,'median adaptive rank',statistics.median(r['adaptive_rank'] for r in q),'direct rank',q[0]['direct_rank'],'seconds adaptive/direct',round(statistics.median(r['adaptive_seconds'] for r in q),5),round(statistics.median(r['direct_seconds'] for r in q),5))
print('PASS 30 direct baseline comparisons')
