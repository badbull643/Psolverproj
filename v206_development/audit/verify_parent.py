import json,sys,time
from psolve import recursive_engine as Z,mission_engine as E
d=E.read(sys.argv[1]);r=E.read(sys.argv[2])
v,p=Z.verify(d,r['certificate'],2_000_000,time.monotonic()+30)
assert E.norm(v)==r['answer']
print(json.dumps(dict(answer=E.norm(v),paid=p)))
