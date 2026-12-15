"""Generate named proof objects from exposed training tasks, never answers."""
from pathlib import Path
import json
from psolve import base_engine as B,base_objects as O,mission as M,mission_engine as E
ROOT=Path(__file__).resolve().parents[1]
library=[];seen=set();manifest=[]
for i,st in enumerate(E.read(ROOT/'control/training_terms.json')):
    d=M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters={},term=st))
    en=B.Engine();t=B.mission_task(en.a,d);v,p=en.solve(t)
    names=en.export_names();new=0
    for w in names:
        a=O.Arena();q=a.unpack(w);t,_=O.need(q,'proof',2);key=json.dumps(a.pack(t),sort_keys=True)
        if key not in seen:seen.add(key);library.append(w);new+=1
    manifest.append(dict(id=i+1,term=st,new=new,paid=en.m.paid,verified=True,stats=dict(en.stats)))
E.dump(ROOT/'library.json',library);E.dump(ROOT/'training_manifest.json',manifest)
print('Universal named definitions',len(library))
