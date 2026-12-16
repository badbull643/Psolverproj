import sys,json,time
from psolve import mission as M,mission_engine as E,reasoning as R,literal_eval as L,residual_unified as U
d=M.normalize(E.read(sys.argv[1]));r=L.derive(d,1000000,time.monotonic()+10)
out=dict(verified=r.get('status')=='certified_exact',paid=r['paid'])
if out['verified']:out['answer']=E.norm(R.decode(r['certificate']['value']))
else:out['reason']=r.get('reason')
print(json.dumps(out))
