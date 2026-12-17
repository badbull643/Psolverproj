from tranche58_controls import CLOSURE
from tranche57_controls import *
from psolve import hypergraph_economics as EC
from collections import Counter
forms=[first,second,target,lambda x:((x+x)+(x+x))+8==x+x+94,
       lambda x:repeat(x,2)+196==repeat(x,6)+8,lambda x:(x+x)*2==(x+x)+84,lambda x:repeat(x,3)==171]
for feedback in (False,True):
 a,m=arena();config=dict(CLOSURE,hypergraph_economics=True,hypergraph_economic_feedback=feedback);cat=CL.empty(a)
 for i,f in enumerate(forms):
  before=m.paid;z=bounded(a,m,cat,0,100,f,config);finish(z)
  obs=Counter(a.unpack(e['observation']).op for e in events(z,'occurrence_step'))
  print(feedback,i,z.status,m.paid-before,len(events(z,'occurrence_step')),{k:obs[k] for k in ('ec/launch','ec/refused','ec/alias','ec/widen')},flush=True)
  if z.status=='certificate_candidate' and events(z,'occurrence_used'):
   r=used(z);p=program(a,r)
   print('phase',r.args[1].args[10].args[0].atom,'witness',a.to_term(r.args[3].args[1]),'program',p.args[0].op,'lineage',len(r.args[3].args[3].args),flush=True)
   if i<2:cat=train(z);resume(z)
