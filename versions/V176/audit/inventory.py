"""Static module reachability audit (not executed-route coverage)."""
import ast,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def graph(P):
 mods={p.stem:p for p in P.glob('*.py')};g={}
 for name,p in mods.items():
  refs=set()
  for n in ast.walk(ast.parse(p.read_text())):
   if isinstance(n,ast.ImportFrom) and n.level:
    if n.module and n.module.split('.')[0] in mods:refs.add(n.module.split('.')[0])
    elif not n.module:refs|={a.name for a in n.names if a.name in mods}
   if isinstance(n,ast.Import):refs|={a.name.split('.')[1] for a in n.names if a.name.startswith('psolve.') and a.name.split('.')[1] in mods}
  g[name]=sorted(refs)
 return g
def closure(g,start):
 seen=set();stack=list(start)
 while stack:
  x=stack.pop()
  if x in seen:continue
  seen.add(x);stack+=g.get(x,[])
 return seen
g=graph(ROOT/'psolve');oldg=graph(ROOT/'baseline'/'psolve')
entry=closure(g,['run']);old=closure(oldg,['run'])
out=dict(modules=len(g),static_potential_entry_reachability=len(entry),not_static_entry_reachable=sorted(set(g)-entry),new_relative_to_v175=sorted(entry-old),graph=g,baseline_modules=len(oldg),baseline_static_entry_reachability=len(old),baseline_not_static_entry_reachable=sorted(set(oldg)-old),warning='AST import reachability, not proof of invocation, correctness, or runtime coverage; training and experimental policy modules intentionally not all activated.')
(ROOT/'integration_inventory.json').write_text(json.dumps(out,indent=1,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='graph'},indent=1))
