"""Reconstruct each emitted checked result directly from archived literal and proof.
Same checked implementation, independent of recorded result/status; not a
second formal proof assistant. Also replay prior checkpoint history.
"""
import json,time,sys
from pathlib import Path
from psolve import general_integration as G, residual_count as F,additive_states as A,real_witness as W,projection as P,reasoning as R,bound_composition as B,incremental_conditional as I
from psolve.spec import Spec
ROOT=Path(__file__).resolve().parents[1]
def replay(s,n):
 d=P.descriptor(s.term,s.params);route=n.get('route','maximum')
 stored=n['verified']
 if route in ('residual','additive','real_witness'):
  c=n['certificate'];assert c['descriptor']==d
  val=(F.verify if route=='residual' else A.verify if route=='additive' else W.verify)(c)
  v=dict(lower=val,upper=val,exact=True);assert type(stored['lower']) is type(val);assert n['value']==val
 elif route in ('projection_checkpoint','projection_count'):
  p,c=n['projection'],n['certificate'];assert p['descriptor']==d
  if route=='projection_checkpoint':
   r=G.verify_checkpoint(p,c)
   for h in n.get('checkpoint_history',[]):G.verify_checkpoint(p,h)
  else:P.verify_result(p,c);r=c
  v=dict(lower=r['lower'],upper=r['upper'],exact=r['lower']==r['upper'])
 else:
  p,c=n['projection'],n['certificate'];assert p['descriptor']==d;P.check_projection(p)
  g=R.decode(p['ground']);es=B.normalized(len(g),[r['mask'] for r in p['conflicts']]);r=I.verify_any(len(g),es,c)
  for root in ([c['conditional'],c['fallback']] if c.get('kind')=='conditional_intersection_v1' else [c]):
   w=frozenset(g[i] for i in range(len(g)) if root['witness']['mask']>>i&1);assert s.holds(w,s.params)
  v=r
  if n.get('earlier_checkpoint'):
   cp=replay(s,n['earlier_checkpoint']);assert v==n['controller_verified']
   lo=max(v['lower'],cp['lower']);hi=min(v['upper'],cp['upper']);assert lo<=hi
   v=dict(lower=lo,upper=hi,exact=lo==hi)
 assert all(v[k]==stored[k] for k in ('lower','upper','exact')),(v,stored)
 return v
def main():
 out=[]
 roots=sys.argv[1:] or ['results','ladder_cold','ladder_pilot']
 for group in roots:
  for f in sorted((ROOT/group).rglob('answer.json')):
   z=json.loads(f.read_text());n=z.get('native_route',{})
   if n.get('status')!='checked':continue
   co,c,arm=f.relative_to(ROOT/group).parts[:3];s=Spec(ROOT/'cases'/co/(c+'.py'));t=time.monotonic()
   try:v=replay(s,n);r=dict(group=group,cohort=co,id=c,arm=arm,route=n.get('route','maximum'),result=v,passed=True)
   except Exception as e:r=dict(group=group,cohort=co,id=c,arm=arm,route=n.get('route','maximum'),error=repr(e),passed=False)
   r['seconds']=time.monotonic()-t;out.append(r);print(r,flush=True)
 (ROOT/('replay_'+('_'.join(roots))+'.json')).write_text(json.dumps(out,indent=1)+'\n');print('passed',sum(r['passed'] for r in out),'of',len(out),flush=True)
if __name__=='__main__':main()
