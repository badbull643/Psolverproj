"""Exploratory, post-primary diagnostics; never fed back into measured engine."""
import itertools,json,time
from pathlib import Path
from psolve import interface_search as I,growth as G,goal_search as S
from replay import term,value
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text())
def expanded_rows(task):
    v=[-5,-2,0,1,5]
    return list(itertools.product(*(v if x['type']=='int' else list(itertools.product(v,repeat=2)) if x['type']=='pair' else [False,True] for x in task['inputs'])))
ext=[]
for mode in ('v179-reference','raw-subsets','enumeration','witness'):
    for job in read(ROOT/'cases/jobs.json'):
        t=read(ROOT/job['input']);r=read(ROOT/'results'/mode/job['id']/'answer.json')
        if r['status']!='certified_cut':continue
        c=r['certificate'];bad=[];rr=expanded_rows(t)
        for row in rr:
            env={'x'+str(j):v for j,v in enumerate(row)}
            a,b,z=(term(t[k],env) for k in ('antecedent','alternative','conclusion'))
            l=value(c['expansion'],row)
            if (a and not l) or ((l or b) and not z):bad.append(row)
        ext.append(dict(mode=mode,id=job['id'],rows=len(rr),violations=len(bad),examples=bad[:3]))
(ROOT/'posthoc_extended_grid.json').write_text(json.dumps(ext,indent=1))
for mode in ('v179-reference','raw-subsets','enumeration','witness'):
    r=[x for x in ext if x['mode']==mode]
    print('extended',mode,'cuts_with_violations',sum(x['violations']>0 for x in r),'of',len(r),'row_violations',sum(x['violations'] for x in r),'rows',sum(x['rows'] for x in r))
# Same first selected interface from witness failed cases. No new features,
# no interface re-ranking, no planner charge; only larger separator budget.
seps=[]
for i in ('05','14','15','17'):
    task=read(ROOT/'cases'/f'{i}.json');r=read(ROOT/'results/witness'/i/'answer.json')
    assert r['status']=='unresolved' and r['selected']
    _,types,rows,obs=I.problem(task)
    ids=r['selected'][0];f=tuple(G.decode_data(r['feature_pool'][j]['expression']) for j in ids)
    ft=tuple(G.infer(e,types,{}) for e in f)
    facts,groups=I.partition(I.columns_of(f,rows),obs);assert facts['status']=='feasible'
    flags=tuple(groups.values())
    def point(j,v):
        g=flags[j];return (not g['a'] or v) and (not g['bad'] or not v)
    def strict(v):return any(x and g['mid'] for x,g in zip(v,flags)) and any(not x and g['mid'] for x,g in zip(v,flags))
    start=time.monotonic()
    q,s=S.search_expression(None,{},start+6,150000,5,'ordered',row_context=(ft,tuple(groups),point,strict))
    c=I.make_cert(task,types,rows,obs,f,q) if q else None
    seps.append(dict(id=i,indices=ids,features=f,interface=facts,stats=s,certificate=c,
                     elapsed=time.monotonic()-start,status='certified_cut' if c else 'unresolved'))
    print('separator_only',i,seps[-1]['status'],s['paid_trials'],s['reason'],flush=True)
(ROOT/'posthoc_separator.json').write_text(json.dumps(seps,indent=1))
