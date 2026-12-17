from tranche56_controls import BATCH
from tranche54_controls import arena,bounded,finish,train,events
from tranche50_controls import resume
from psolve import construction_learning as CL,occurrence_interfaces as OI
def repeat(x,n):
 y=x
 for _ in range(n-1):y=y+x
 return y
forms=[lambda x:repeat(x,5)==repeat(x,2)+123,
       lambda x:repeat(x,6)+8==repeat(x,2)+196,
       lambda x:repeat(x,7)==repeat(x,3)+212,
       lambda x:repeat(x,6)==x+205,
       lambda x:repeat(x,6)+11==repeat(x,3)+170,
       lambda x:repeat(x,3)==171]
for reuse in (False,True):
 a,m=arena();config=dict(BATCH,hypergraph_programs=True,hypergraph_proof_reuse=reuse)
 cat=CL.empty(a)
 for i,f in enumerate(forms):
  before=m.paid
  z=bounded(a,m,cat,0,100,f,config);finish(z)
  print('reuse',reuse,'claim',i,z.status,m.paid-before,len(events(z,'occurrence_step')),flush=True)
  if z.status=='certificate_candidate' and events(z,'occurrence_used'):
   r=a.unpack(events(z,'occurrence_used')[0]['receipt']);rp=r.args[3]
   ls=OI.leaves(a,rp.args[0]);print('witness',a.to_term(rp.args[1]),'port',[(p.op,p.args[0].op if p.op=='choice/hyper-program' else None) for p in ls],'origin',rp.args[2].op,'lineage',len(rp.args[3].args),flush=True)
   hit=sum(len(a.unpack(v['observation']).args)==6 and a.unpack(v['observation']).op=='hyper/admitted' for v in events(z,'occurrence_step'));print('interface hits',hit, flush=True)
   if i<2:cat=train(z);resume(z)
