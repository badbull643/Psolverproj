import sys,json,time
from fractions import Fraction
from psolve import base_engine as B,base_objects as O,residual_unified as U
inp,ans,cap=sys.argv[1:]
r=json.load(open(ans));d=json.load(open(inp));m=U.Meter(int(cap),time.monotonic()+30)
a=O.Arena(m);t=B.mission_task(a,d);w=a.unpack(r['certificate']);v=a.value(B.Checker(a,m).check(t,w))
if type(v)is Fraction:v=int(v) if v.denominator==1 else str(v)
assert v==r['answer'] and type(v)is type(r['answer'])
allowed={'proof/name','proof/subtask','proof/recursive-evaluate','proof/recursive-attained','proof/semantic-root','proof/semantic-leaf','proof/semantic-step'}
proofs={q.args[1].op for q in a.rows.values() if q.op=='proof'}
assert proofs<=allowed,proofs-allowed
print(json.dumps(dict(value=v,root=w.args[1].op,paid=m.paid,proofs=sorted(proofs))))
