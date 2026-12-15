"""Post-run certificate audit. Independent record read and literal binding.
Uses the same proof implementations; no reference values in verifier."""
import json,sys,time,hashlib,concurrent.futures
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from psolve import autonomous as N, general_integration as G,residual_count as F,additive_states as A,real_witness as W,projection as P,reasoning as R,bound_composition as B,incremental_conditional as I
from psolve.spec import Spec
def native(s,n):
 d=P.descriptor(s.term,s.params);route=n['route'];stored=n['verified']
 if route in ('residual','additive','real_witness'):
  c=n['certificate'];assert c['descriptor']==d
  v=(F.verify if route=='residual' else A.verify if route=='additive' else W.verify)(c)
  result=dict(lower=v,upper=v,exact=True)
 elif route in ('projection_checkpoint','projection_count'):
  p,c=n['projection'],n['certificate'];assert p['descriptor']==d
  if route=='projection_checkpoint':
   r=G.verify_checkpoint(p,c)
   for h in n.get('checkpoint_history',[]):G.verify_checkpoint(p,h)
  else:P.verify_result(p,c);r=c
  result=dict(lower=r['lower'],upper=r['upper'],exact=r['lower']==r['upper'])
 else:
  p,c=n['projection'],n['certificate'];assert p['descriptor']==d;P.check_projection(p)
  g=R.decode(p['ground']);es=B.normalized(len(g),[r['mask'] for r in p['conflicts']]);v=I.verify_any(len(g),es,c)
  for root in ([c['conditional'],c['fallback']] if c.get('kind')=='conditional_intersection_v1' else [c]):
   w=frozenset(g[i] for i in range(len(g)) if root['witness']['mask']>>i&1);assert s.holds(w,s.params)
  result=v
  if n.get('earlier_checkpoint'):
   cp=native(s,n['earlier_checkpoint']);assert v==n['controller_verified']
   lo=max(v['lower'],cp['lower']);hi=min(v['upper'],cp['upper']);assert lo<=hi
   result=dict(lower=lo,upper=hi,exact=lo==hi)
 assert all(result[k]==stored[k] for k in ('lower','upper','exact'))
 return {k:result[k] for k in ('lower','upper','exact')}
def path_for(co,case):
 if co.startswith(('formal_','long_')):return ROOT/'cases'/'archived'/co.split('_')[1]/(case+'.py')
 if co.startswith('original_'):return ROOT/'cases'/'archived'/co.split('_')[1]/(case+'.txt')
 return ROOT/'cases'/co/(case+'.txt')
def one(f):
 z=json.loads(f.read_text());co,case,mode=f.relative_to(ROOT/'results').parts[:3];p=path_for(co,case);checks=[]
 if z.get('interpretation')=='rejected':return None
 start=time.monotonic()
 try:
  s=Spec(p);assert z['literal']==R.encode(s.term) and z['source_sha256']==hashlib.sha256(p.read_bytes()).hexdigest()
  desc=P.descriptor(s.term,s.params)
  for key in ('search_route','native_route'):
   n=z.get(key,{})
   if n.get('status')!='checked':continue
   c=n.get('certificate',{})
   if c.get('kind') in ('synthesized_state_program_v1','finite_direct','proved_residue_quotient','searched_clique_cover','ordered_recursive'):
    assert c['descriptor']==desc
    val=N.verify(c,time.monotonic()+90);lo,hi=(val,val) if val is not None else (c['lower'],c['upper'])
    r=dict(lower=lo,upper=hi,exact=lo==hi)
    assert r==n['verified']
   else:r=native(s,n)
   if r not in checks:checks.append(r)
  if z['evidence_status']=='certified_exact':
   assert checks
   lo=max(c['lower'] for c in checks);hi=min(c['upper'] for c in checks)
   assert lo==hi==z['answer']
  if z['evidence_status']=='certified_interval':
   assert checks
   lo=max(c['lower'] for c in checks);hi=min(c['upper'] for c in checks)
   assert [lo,hi]==z['interval']
  return dict(cohort=co,case=case,mode=mode,passed=True,checked=len(checks),status=z['evidence_status'],seconds=time.monotonic()-start)
 except Exception as e:return dict(cohort=co,case=case,mode=mode,passed=False,checked=len(checks),status=z.get('evidence_status'),error=repr(e),seconds=time.monotonic()-start)
def main():
 fs=sorted((ROOT/'results').rglob('answer.json'));r=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
  for x in pool.map(one,fs):
   if x is not None:r.append(x);print(x,flush=True)
 (ROOT/'replay.json').write_text(json.dumps(r,indent=1)+'\n')
 print('passed',sum(x['passed'] for x in r),'of',len(r),'parsed/formal; checked',sum(x['checked']>0 for x in r),flush=True)
if __name__=='__main__':main()
