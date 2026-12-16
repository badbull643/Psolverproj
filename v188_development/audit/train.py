"""Train solely on exposed inputs; local checked cover fragments are
eligible even when the overall solve search fails."""
import collections,concurrent.futures
from run import ROOT,run,E
jobs=[j for j in E.read(ROOT/'cases/jobs.json') if j['cohort']=='regression_exposed']
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
 records=list(pool.map(lambda j:run(j,'empty','training'),jobs))
origins=collections.defaultdict(set);freq=collections.Counter();rows=[]
for j,r in zip(jobs,records):
 a=r if r.get('chosen')=='synthesized' else r.get('synthesis_attempt',{})
 p=a.get('patterns',[])
 for k,n in p:origins[tuple(k)].add(j['id']);freq[tuple(k)]+=n
 rows.append(dict(id=j['id'],verified=r.get('verified',False),chosen=r.get('chosen'),status=r.get('status'),patterns=len(p),paid=r.get('total_paid',0)))
library=sorted((k for k,v in origins.items() if len(v)>=2),key=lambda k:(-len(origins[k]),-freq[k],k))
E.dump(ROOT/'library.json',[list(k) for k in library]);E.dump(ROOT/'training_summary.json',dict(rows=rows,library=[dict(pattern=list(k),origins=sorted(origins[k]),observations=freq[k]) for k in library]))
print('patterns',len(library), 'verified_training',sum(x['verified'] for x in rows),flush=True)
