"""Post-run replay of every delivered V175 certificate and exact literal binding."""
from pathlib import Path
import json,time
from psolve import incremental_conditional as I, projection as P, reasoning as R,bound_composition as B
from psolve.spec import Spec
ROOT=Path(__file__).resolve().parents[1];out=[]
for f in sorted((ROOT/'results').glob('*/*/V175/answer.json')):
 z=json.loads(f.read_text());cohort,case=f.parents[2].name,f.parents[1].name;n=z.get('native_route',{})
 if n.get('status')!='checked':
    assert z.get('evidence_status') not in ('certified_exact','certified_interval')
    continue
 s=Spec(str(ROOT/'cases'/cohort/(case+'.py')));p=n['projection']
 t=time.monotonic();assert p['descriptor']==P.descriptor(s.term,s.params)
 P.check_projection(p);g=R.decode(p['ground']);es=B.normalized(len(g),[e['mask'] for e in p['conflicts']])
 c=n['certificate'];v=I.verify_any(len(g),es,c);assert v==n['verified']
 for root in [c['conditional'],c['fallback']] if c.get('kind')=='conditional_intersection_v1' else [c]:
    mask=root['witness']['mask'];w=frozenset(g[j] for j in range(len(g)) if mask>>j&1)
    assert s.holds(w,s.params)
 assert z['interval']==[v['lower'],v['upper']] and z['candidate']==v['lower']
 assert (z['answer']==v['lower'] and z['evidence_status']=='certified_exact') if v['exact'] else (z['answer'] is None and z['evidence_status']=='certified_interval')
 out.append(dict(cohort=cohort,id=case,lower=v['lower'],upper=v['upper'],exact=v['exact'],seconds=time.monotonic()-t,literal_witness=True))
 print(cohort,case,v['lower'],v['upper'],flush=True)
(ROOT/'replay_summary.json').write_text(json.dumps(out,indent=1)+'\n')
print('Replayed',len(out),'checked certificates',flush=True)
