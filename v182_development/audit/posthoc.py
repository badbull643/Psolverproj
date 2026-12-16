"""Post-primary stress diagnostic, not fed to the frozen engine.
Independent evaluator checks the two implications (not a universe theorem)."""
import itertools,json
from pathlib import Path
from psolve import acquisition_search as J
from v180_replay import read,term,value
ROOT=Path(__file__).resolve().parents[1]
ext=[]
for mode in J.MODES:
    for job in read(ROOT/'cases/jobs.json'):
        t=read(ROOT/job['input']);p=ROOT/'results'/mode/job['id']/'answer.json'
        if not p.exists():continue
        r=read(p)
        if r['status']!='certified_cut':continue
        c=r['certificate'];bad=[];v=[-5,-2,0,1,5]
        domains=[v if x['type']=='int' else list(itertools.product(v,repeat=2)) if x['type']=='pair' else [False,True] for x in t['inputs']]
        rows=list(itertools.product(*domains))
        for row in rows:
            env={'x'+str(j):w for j,w in enumerate(row)}
            a,b,z=(term(t[k],env) for k in ('antecedent','alternative','conclusion'))
            l=value(c['expansion'],row)
            if (a and not l) or ((l or b) and not z):bad.append(row)
        ext.append(dict(mode=mode,id=job['id'],rows=len(rows),violations=len(bad),examples=bad[:3]))
(ROOT/'posthoc_extended_grid.json').write_text(json.dumps(ext,indent=1)+'\n')
for mode in J.MODES:
    r=[x for x in ext if x['mode']==mode]
    print(mode,'cuts_with_violations',sum(x['violations']>0 for x in r),'of',len(r),'row_violations',sum(x['violations'] for x in r),'rows',sum(x['rows'] for x in r))
