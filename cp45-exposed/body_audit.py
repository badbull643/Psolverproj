import json,sys,collections,time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'stage/source'))
from psolve import base_objects as O, proof_rules as Q, residual_unified as U
root=Path(__file__).resolve().parent
a=O.Arena();m=U.Meter(100000000,time.monotonic()+180);last=None
counts=collections.Counter();edges=collections.defaultdict(list);blocks=[]
def report():
 for i,body,o in blocks:
  seen=set();stack=[body];end=[];n=0
  while stack:
   g=stack.pop()
   if g in seen:continue
   seen.add(g)
   if not edges[g]:end.append(g)
   for child in edges[g]:n+=1;stack.append(child)
  def repr(t):
   if t.op=='term/const':return str(a.value(t.args[0]))
   return t.op.removeprefix('term/')+'('+','.join(repr(x) for x in t.args)+')' if t.kind=='apply' else str(t.atom)
  print(last,i,repr(o),repr(body),n,[repr(g) for g in end[:4]],flush=True)
  counts['blocks']+=1;counts['with_reductions']+=bool(n);counts['false_endpoint']+=any(g is Q.const(a,False) for g in end)
for line in (root/'out/events.jsonl').open('rb'):
 if b'"status":"admitted"' not in line and b'"status":"goal_construction_blocked"' not in line:continue
 z=json.loads(line);e=z['event']
 if e['status']!='curriculum_engine_event':continue
 b=e['branch'];v=e['event']
 if b!=last:
  report();last=b;a=O.Arena();edges=collections.defaultdict(list);blocks=[]
 if v['status']=='admitted' and v['rule']=='elementary-replace' and 'task' not in v:
  g=a.unpack(v['goal']);p=a.unpack(v['payload'])
  ns=Q.checked_premises(a,m,g,v['rule'],p.args)
  edges[g].extend(x for x in ns if x not in edges[g])
 elif v['status']=='goal_construction_blocked':
  o,k,reason=a.unpack(v['evidence']).args
  if o.args[1].op=='goal/revision-demand' and k.atom==1:
   blocks.append((z['index'],o.args[4].args[2].args[1].args[0],o.args[2].args[1]))
report();print(counts)
