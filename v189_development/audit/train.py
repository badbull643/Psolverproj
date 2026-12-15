from run import ROOT,run,E
import collections,concurrent.futures
jobs=[j for j in E.read(ROOT/'cases/jobs.json') if j['cohort']=='regression_exposed']
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:records=list(pool.map(lambda j:run(j,'empty','training'),jobs))
origins=collections.defaultdict(set);freq=collections.Counter();rows=[]
for j,r in zip(jobs,records):
 a=r if r.get('chosen')=='composed' else r.get('composition_attempt',{})
 for x in a.get('observations',[]):
  if x['rows']>=x['dense']:continue
  k=x['root'],x['arity'],x['relative_slot'];origins[k].add(j['id']);freq[k]+=1
 rows.append(dict(id=j['id'],verified=r.get('verified',False),chosen=r.get('chosen'),observations=len(a.get('observations',[])),status=r.get('status')))
keys=sorted((k for k,v in origins.items() if len(v)>=2),key=lambda k:(-len(origins[k]),-freq[k],k))
patterns=[dict(root=o,arity=a,relative_slot=v) for o,a,v in keys]
E.dump(ROOT/'library.json',patterns);E.dump(ROOT/'training_summary.json',dict(records=rows,patterns=[dict(pattern=p,origins=sorted(origins[k]),observations=freq[k]) for p,k in zip(patterns,keys)]))
print('patterns',len(patterns),'verified',sum(r['verified'] for r in rows),flush=True)
