import json,sys,time
from pathlib import Path
sys.path.insert(0,'cp57-interface/stage/source')
from psolve import base_objects as O,structural_runtime as R,residual_unified as U,construction_learning as CL,curriculum as CU,occurrence_interfaces as OI,hypergraph_programs as GP
for typ in (O.Arena,R.RuntimeArena):
 a=typ();m=U.Meter(300000000,time.monotonic()+100)
 state=a.unpack(json.load(open('cp57-interface/out/checkpoint.json'))['state']);cat=CU.choice_catalogue(a,state.args[4])
 for e in cat.args[1].args:
  if e.op!='definition/choice-origin-occurrence':continue
  inherited,rec=e.args[3].args;t,f,pr,r=rec.args
  sp=OI.space(a,m,t,inherited,*OI.mode(f),*OI.program_mode(f))
  print(typ.__name__,'frontier',f is sp.args[1],'recipe',r in sp.args[2].args)
  for i,(x,y) in enumerate(zip(f.args,sp.args[1].args)):
   if x is not y:
    print(i,len(x.args),len(y.args))
    if i==8:
     print('original',[(z.args[0].args[0].atom,z.args[3].atom,len(z.args[2].args)) for z in x.args])
     print('computed',[(z.args[0].args[0].atom,z.args[3].atom,len(z.args[2].args)) for z in y.args])
