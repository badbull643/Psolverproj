from tranche57_controls import *
from psolve import hypergraph_composition as GC
from psolve import occurrence_interfaces as OI
def nested(x):return (x+x)+(x+x)+8==x+x+94
config=dict(PROGRAM,hypergraph_composition=True,hypergraph_subprogram_reuse=True)
a,m=arena();cat=CL.empty(a)
def show(n):return [n.op,*[show(x) for x in n.args]] if n.op else a.value(n) if n.kind=='tuple' else n.atom
forms=[first,second,target,lambda x:repeat(x,6)==x+205,lambda x:repeat(x,6)+11==repeat(x,3)+170,lambda x:repeat(x,3)==171,nested]
for i,f in enumerate(forms):
 before=m.paid;z=bounded(a,m,cat,0,100,f,config);finish(z)
 print(i,z.status,m.paid-before,len(events(z,'occurrence_step')),flush=True)
 if z.status=='certificate_candidate' and events(z,'occurrence_used'):
  r=used(z);p=program(a,r);print('program',show(p),'lineage',len(r.args[3].args[3].args),'witness',a.to_term(r.args[3].args[1]),flush=True)
  print('trace',[(x.args[0].atom,x.args[1].atom) for x in r.args[1].args[9].args[1].args],flush=True)
  if i<2:cat=train(z);resume(z)
 elif i==0:
  s=events(z,'occurrence_offered')
  if s:
   ff=a.unpack(s[0]['space']).args[1]
   print('offers',[(show(x.args[0]),a.to_term(x.args[3])) for x in ff.args[6].args],flush=True)
