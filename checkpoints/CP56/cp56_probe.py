from tranche54_controls import WIDE,arena,bounded,finish,train,events
from psolve import occurrence_interfaces as OI,construction_learning as CL,scoped_proof as C
from tranche50_controls import resume
for bat in (False,True):
 a,m=arena();config=dict(WIDE,occurrence_interfaces=True,occurrence_counts=False,hypergraph_interfaces=True,hypergraph_batch=bat)
 cat=CL.empty(a)
 for i,formula in enumerate((lambda x:x+x==74,lambda x:(x+5)+(x+9)==108,lambda x:165==(x+x)+x,lambda x:(x+7)+(x+7)==112,lambda x:(x+x)+(x+x)==148,lambda x:((x+4)+(x+11))+x==159)):
  before=m.paid
  z=bounded(a,m,cat,0,100,formula,config)
  finish(z)
  print('batch',bat,'claim',i,z.status,m.paid-before,len(events(z,'occurrence_step')),flush=True)
  if z.status=='certificate_candidate':
   r=a.unpack(events(z,'occurrence_used')[0]['receipt']);print('witness',a.to_term(r.args[3].args[1]),'leaves',[(p.op,[q.atom for q in p.args]) for p in OI.leaves(a,r.args[3].args[0])], 'transfer',r.args[3].args[2].op, flush=True)
   if i<2:cat=train(z);resume(z)
