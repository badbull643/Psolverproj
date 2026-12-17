from tranche57_controls import *
from psolve import hypergraph_composition as GC
a,m=arena();conf=dict(PROGRAM,hypergraph_composition=True);cat=CL.empty(a)
z=bounded(a,m,cat,0,100,first,conf);finish(z);r=used(z);f=r.args[1]
sp=OI.space(a,m,z.root_task,cat,False,True,True,True,False,True)
print(f is sp.args[1],r.args[3] in sp.args[2].args)
for i,(x,y) in enumerate(zip(f.args,sp.args[1].args)):
 if x is not y:
  print(i,x.op,y.op,len(x.args),len(y.args))
  if i==9:
   print([(q.args[0].atom,q.args[1].atom) for q in x.args[1].args]);print([(q.args[0].atom,q.args[1].atom) for q in y.args[1].args])
