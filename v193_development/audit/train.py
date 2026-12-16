from pathlib import Path
from psolve import strategy_engine as S,base_engine as B,base_objects as O,mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
library=[];seen=set();manifest=[]
for i,st in enumerate(E.read(ROOT/'control/training_terms.json')):
 d=M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=st));en=S.Engine();v,w=en.solve(B.mission_task(en.a,d))
 new=0
 for wire in en.export_strategies():
  a=O.Arena();q=a.unpack(wire);t,_=O.need(q,'proof',2);key=str(a.pack(t))
  if key not in seen:
   seen.add(key);library.append(wire);new+=1
 manifest.append(dict(id=i+1,term=st,new=new,stats=dict(en.stats),paid=en.m.paid))
E.dump(ROOT/'library.json',library);E.dump(ROOT/'training_manifest.json',manifest)
print('named strategies:',len(library))
