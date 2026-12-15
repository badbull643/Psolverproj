import sys,json,time
from pathlib import Path
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from psolve import projection as P,bound_composition as B,recursive_bounds as D,costed_bounds as C,incremental_conditional as I,integration as V
from psolve.spec import Spec
s=Spec(root/'cases/archived/exposed/C6.py');d=P.descriptor(s.term,s.params);p=P.projection(d,600000);P.check_projection(p);g=P.inspect(d)[6];es=B.normalized(len(g),[e['mask'] for e in p['conflicts']]);cap=768000
b=D.Budget(table_entries=131072,search_nodes=cap//64,local_limit=1000,candidate_cap=4,quantum=256,max_local=128);c=I.Controller(V._runtime(),*V._policies(),b,C.Cost(cap))
start=time.monotonic();cert=D.drain(c.optimize(g,es,b.search_nodes));v=I.verify_any(len(g),es,cert)
z=dict(cap=cap,projection=p,certificate=cert,verified=v,paid=c.paid(),seconds=time.monotonic()-start)
(root/'replay_bug_result.json').write_text(json.dumps(z));print({k:x for k,x in z.items() if k not in ('certificate','projection')})
