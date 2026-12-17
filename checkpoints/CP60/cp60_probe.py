from tranche59_controls import *
from psolve import hypergraph_capabilities as HC
from tranche54_controls import arena,bounded,finish,train,events
CAP=dict(WIDEN,hypergraph_capabilities=True)
GLOBAL=dict(CAP,global_purchases=True)
for cfg in (CAP,GLOBAL):
 a,m=arena()
 z=bounded(a,m,CL.empty(a),0,100,first,cfg);cat=train(z);print('first',z.status,len(HC.acquire(a,m,cat)),flush=True)
 y=bounded(a,m,cat,0,100,second,cfg);cat=train(y);print('second',y.status,[(r.args[0].args[2].atom,len(r.args[1].args),r.args[0].args[1].op) for r in HC.acquire(a,m,cat)],flush=True)
 for fn in (lambda x:repeat(x,3)==171,target):
  v=bounded(a,m,cat,0,100,fn,cfg);finish(v);print('target',v.status,len(v.events),flush=True)
  if v.status=='certificate_candidate':
   r=used(v);p=program(a,r);print('winning',r.args[1].args[10].args[0].atom,p.args[0].op,[(q.op) for q in GC.nodes(p.args[0])],flush=True)
   print('replay',C.replay(a,m,v.root_task,v.certificate),flush=True)
   resume(v)
