"""The V190 agenda sees typed method synthesis as a competing worklet.
All legacy constructors stay available; the new replay is policy-free."""
from . import agenda_rules as A,inference_vm as F,proof_ir as I,terms as T,program_kernel as K,residual_unified as U
clone=A.clone
goal_key=A.goal_key
term_key=A.term_key
rough_size=A.rough_size
Builder=A.Builder
def real_candidate(t):
    if t.op not in ('minimum','maximum') or t.args[1].op!='dom_tuples' or len(t.args[1].args)!=2 or not all(x.op=='dom_reals' for x in t.args[1].args):return False
    def flatten(q):
        if q.op=='and':
            for z in q.args:yield from flatten(z)
        else:yield q
    return sum(x.op in ('le','eq') and any(z.op in ('mul','pow') for z in T.walk(x)) for x in flatten(t.args[-1]))>=2
def closed_rules(t,p,m,library=()):
    from . import hyper_program as H
    scale=1
    if H.eligible(t):
        c=t.args[-1];names=[]
        while c.op=='forall' and c.args[1].op=='var' and c.args[1].args[0]==t.args[0].args[0]:
            names.append(c.args[0].args[0]);c=c.args[-1]
        if len(names)>=3 and T.free_vars(c)<=set(names):
            try:
                clauses=H.dnf(H.nnf(c,True),m,p)
                if any(len(set().union(*(T.free_vars(z) for z in row)))<len(names) for row in clauses):
                    # A vacuous coordinate multiplies row visits by the
                    # carrier size. Reflect the proven opportunity in the
                    # cost prior; retain all other legal constructors.
                    ds=I.ground(t.args[1].args[0],p,m)
                    scale=max(2,len(ds))
                    yield ('infer_subset',4,None)
            except (U.Unsupported,ValueError,TypeError,KeyError):pass
    for rule,est,arg in A.closed_rules(t,p,m):
        yield rule,est*scale,arg
    if H.eligible(t):yield ('infer_ground',512*scale,None)
    if real_candidate(t):yield ('infer_real',32,None)
def finite_rules(g,m,library=()):
    yield from A.finite_rules(g,m)
    n=len(g.live)
    if g.kind=='count' and not g.weights and n>=3 and g.live==tuple(range(len(g.e.slots))) and all(len(x)==n for x in g.e.slots):
        fs=g.factors()
        if sum(len(g.e.deps[i])==2 for _,i in fs)>=n*(n-1)//2:
            # Cost prior for checking equal-carrier path relations; no
            # semantic acceptance unless each premise is proved.
            learned=any(x.get('input')=='finite_goal' for x in library)
            yield ('infer_finite',max(8,n*n//(8 if learned else 4)),None)
def run_closed(b,t,p,op,arg):
    if op=='infer_subset':
        v,pr=F.synthesize('subset_goal',(t,p),b.m,b.agenda.library);return v,{'op':'inference','proof':pr}
    if op=='infer_real':
        v,pr=F.synthesize('real_goal',(t,p),b.m,b.agenda.library);return v,{'op':'inference','proof':pr}
    if op=='infer_ground':
        key=('ground',term_key(t,p,b.m))
        value,grounding=b.agenda.need('ground',(t,p),key)
        v,pr=F.synthesize('ground',value,b.m,b.agenda.library);return v,{'op':'inference','grounding':grounding,'proof':pr}
    return A.run_closed(b,t,p,op,arg)
def run_finite(b,g,op,arg):
    if op=='infer_finite':
        h=clone(g,b.m);v,pr=F.synthesize('finite_goal',h,b.m,b.agenda.library)
        return v,{'op':'inference','proof':pr}
    return A.run_finite(b,g,op,arg)
class Checker(A.Checker):
    def closed(self,t,p,program=None):
        if program is not None and program.get('op')=='inference':
            pr=program['proof'];start=pr['input']
            def go():
                if start in ('real_goal','subset_goal'):x=(t,p)
                elif start=='ground':x=self.ground(t,p,program['grounding'])
                else:raise K.Invalid('closed inference input')
                return F.replay(start,x,pr,self.m),program
            return self.cached(term_key(t,p,self.m),program,go)
        return super().closed(t,p,program)
    def finite(self,g,program=None):
        if program is not None and program.get('op')=='inference':
            return self.cached(goal_key(g,self.m),program,lambda:(F.replay('finite_goal',clone(g,self.m),program['proof'],self.m),program))
        return super().finite(g,program)
