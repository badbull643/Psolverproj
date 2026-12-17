from tranche61_controls import sources
from tranche62_controls import PARAM
from psolve import occurrence_interfaces as OI, parameterized_interfaces as PI
from psolve import hypergraph_composition as GC, hypergraph_capabilities as HC
a,m,cat=sources(PARAM)
def pp(p):
    return p.atom if p.kind in ('atom','symbol') else (p.op or p.kind,*(pp(q) for q in p.args))
for e in cat.args[1].args:
    if e.op!='definition/choice-origin-occurrence':continue
    t,f,p,r=e.args[3].args[1].args
    print('recipe',pp(r.args[0]));print('witness',pp(r.args[1]));print('roles',[(pp(x),pp(role)) for x,_,role in (p.args for p in f.args[2].args) if x in OI.leaves(a,r.args[0])])
