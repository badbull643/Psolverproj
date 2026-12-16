"""Exact support projection of universal violation clauses.
A forbidden selected set needs only the members actually referenced in
a clause. An unused quantified variable can be filled by any referenced
member. If the clause is closed, keep one dummy member so the empty
selected set retains vacuous truth. No change to selected-set semantics.
"""
from . import hyper_program as H,proof_ir as I,terms as T,denotation as N,residual_unified as U,program_kernel as K
class Projected(H.Ground):
    def __init__(self,t,p,m):
        super().__init__(t,p,m)
        q,dom,s,c=t.args;name=q.args[0];d,_=dom.args;names=[]
        while c.op=='forall' and c.args[1].op=='var' and c.args[1].args[0]==name:
            names.append(c.args[0].args[0]);c=c.args[2]
        v=T.var(T.fresh_name(T.names(t),'_ground'));goals=[];reduced=0
        for row in H.dnf(H.nnf(c,True),m,p):
            violation=T.And(*row) if len(row)>1 else row[0]
            free=T.free_vars(violation);used=[x for x in names if x in free]
            if not used:used=names[:1]
            m.pay('scope_projection',len(names));reduced+=len(names)-len(used)
            query=T.count(v,T.tuples(*(d for _ in used)),T.substitute_many(violation,{x:v[i] for i,x in enumerate(used)}))
            goals.append(N.Goal.lower(I.task(query,p),m))
        if not reduced:raise U.Unsupported('no vacuous violation coordinate')
        self.goals=goals

def minimize(x,m):
    mask,edges,w=x;minimal=set()
    for h in sorted(edges,key=lambda e:(e.bit_count(),e)):
        m.pay('edge_absorption')
        # Absorption by subset. Enumerate small edge submasks, not
        # every pair of relation rows.
        if h.bit_count()<=12:
            j=(h-1)&h;redundant=False
            while j:
                m.pay('edge_subset')
                if j in minimal:redundant=True;break
                j=(j-1)&h
        else:
            redundant=False
            for j in minimal:
                m.pay('edge_subset')
                if j&h==j:redundant=True;break
        if not redundant:minimal.add(h)
    return mask,tuple(sorted(minimal)),w
