"""Post-run independent replay of persisted native certificates and literal bindings."""
from pathlib import Path
import json,time
from psolve import incremental_conditional as I, projection as P, reasoning as R,bound_composition as B
from psolve.spec import Spec
ROOT=Path(__file__).resolve().parents[1];out=[]
for f in sorted((ROOT/'results').glob('*/native/native.json')):
 z=json.loads(f.read_text());case=f.parent.parent.name
 if not z.get('admitted'):continue
 s=Spec(str(ROOT/'cases'/(case+'.py')));p=z['projection']
 assert p['descriptor']==P.descriptor(s.term,s.params)
 P.check_projection(p);g=R.decode(p['ground']);es=B.normalized(len(g),[e['mask'] for e in p['conflicts']])
 for arm,a in z['arms'].items():
  t=time.monotonic();c=a['certificate'];v=I.verify_any(len(g),es,c);assert v==a['verified']
  for root in [c['conditional'],c['fallback']] if c.get('kind')=='conditional_intersection_v1' else [c]:
   mask=root['witness']['mask'];w=frozenset(g[j] for j in range(len(g)) if mask>>j&1)
   assert s.holds(w,s.params)
  out.append(dict(id=case,arm=arm,lower=v['lower'],upper=v['upper'],exact=v['exact'],seconds=time.monotonic()-t,literal_witness=True))
  print(case,arm,v['lower'],v['upper'],flush=True)
(ROOT/'replay_summary.json').write_text(json.dumps(out,indent=1)+'\n')
assert len(out)==30
