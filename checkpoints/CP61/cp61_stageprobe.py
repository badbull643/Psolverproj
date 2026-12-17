from tranche60_controls import *
from psolve import capability_composition as CC
from psolve import hypergraph_composition as GC
from fractions import Fraction
CAP61=dict(CAP,capability_composition=True)
a,m=arena();z=bounded(a,m,CL.empty(a),0,100,first,CAP61);cat=train(z);y=bounded(a,m,cat,0,100,second,CAP61);cat=train(y)
for name,fn in [('mixed',lambda x:repeat(x,5)+20==500-repeat(x,3)),('mixedsimple',lambda x:repeat(x,5)==480-repeat(x,3)),('mixedsimple2',lambda x:repeat(x,6)==420-repeat(x,4)),('mixedsmall',lambda x:repeat(x,3)==210-repeat(x,4))]:
 v=bounded(a,m,cat,0,100,fn,CAP61);t=v.root_task
 sp=EC.stage_space(a,m,t,cat,1,False,True,True)
 print(name,'space',bool(sp),flush=True)
 if sp:
  f=sp.args[1]
  print('offers',[(r.args[3].args[0].atom, r.args[0].args[0].args[0].args[1].op) for r in f.args[6].args],flush=True)
  print('recipes',len(sp.args[2].args),flush=True)
  wins=[]
  for i,r in enumerate(sp.args[2].args):
   try:n=EC.normalize(a,m,r.args[1]).args[1].args[0].atom
   except Exception:continue
   if n in (60,42,30):wins.append((i,n))
  print('witness candidates',wins,flush=True)
  s=OI.initial(a,sp)
  for i in range(4096):
   k,s,obs=OI.advance(a,m,s)
   if k in ('checked','exhausted'):break
  print('isolated',k,i,flush=True)
  if k=='checked':
   print('winner',s.args[3].args[0].op,len(CC.calls(program(a,s).args[0])),flush=True)
 finish(v)
 print('live',v.status,'occsteps',len(events(v,'occurrence_step')),'widens',[a.unpack(e['observation']).args[1].atom for e in events(v,'occurrence_step') if a.unpack(e['observation']).op=='ec/widen'],flush=True)
 if v.status=='certificate_candidate':
  try:r=used(v);print('live winner',r.args[1].args[10].args[0].atom,len(CC.calls(program(a,r).args[0])),flush=True)
  except Exception as e:print(e)
