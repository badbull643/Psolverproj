import json,time
from replay_v176 import replay,ROOT
from psolve.spec import Spec
out=[]
for group in ('scale_results','scale_long'):
 for f in sorted((ROOT/group).rglob('answer.json')):
  z=json.loads(f.read_text());n=z.get('native_route',{})
  if n.get('status')!='checked':continue
  c,arm=f.relative_to(ROOT/group).parts[:2];t=time.monotonic()
  try:v=replay(Spec(ROOT/'scale_cases'/(c+'.py')),n);r=dict(group=group,id=c,arm=arm,passed=True,result=v)
  except Exception as e:r=dict(group=group,id=c,arm=arm,passed=False,error=repr(e))
  r['seconds']=time.monotonic()-t;out.append(r);print(r,flush=True)
(ROOT/'replay_scale.json').write_text(json.dumps(out,indent=1)+'\n')
