from tranche61_controls import *
from psolve import parameterized_interfaces as PI
PARAM=dict(COMPOSE,parameterized_interfaces=True)
a,m,cat=sources(PARAM)
rows=PI.acquire(a,m,cat)
print('acquired',len(rows),flush=True)
for d,ex,paid in (r.args for r in rows):
    print('pattern',a.pack(d.args[1]),'kind',d.args[3].atom,'facts',a.value(d.args[4]),'owners',len(ex.args),flush=True)
def target(x):return repeat(x,7)-repeat(x,2)==215
v=bounded(a,m,cat,0,100,target,PARAM)
sp=EC.stage_space(a,m,v.root_task,cat,1,False,True,True,True)
print('stage?',sp is not None,flush=True)
if sp:
    f=sp.args[1]; print('phase ports',[(r.args[0].args[0].op,a.pack(r.args[3])) for r in f.args[6].args],flush=True)
    print('trials',len(f.args[10].args[4].args[1].args),flush=True)
finish(v,4000)
print('status',v.status,'paid',m.count,flush=True)
if v.status=='certificate_candidate':
    r=used(v);print('phase',r.args[1].args[10].args[0].atom,'program',a.pack(program(a,r)),flush=True)
