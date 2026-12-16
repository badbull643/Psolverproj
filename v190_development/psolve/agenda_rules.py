"""Typed proof-program constructors. Rule order has no semantic significance.
Every candidate declares a goal, estimated work, and a resumable constructor.
The estimates rank *work*, not predicted answers. All accepted programs replay.
"""
import copy,math,collections,json
from . import proof_ir as I,denotation as N,relation_program as G,residual_unified as U,program_kernel as K,reasoning as R,terms as T,mission as M
from . import lazy_symbolic as Z,statistic_program as S,state_transform as D

def clone(g,m):
    # A branch must never mutate a sibling's carrier or expression arena.
    e=copy.copy(g.e)
    m.pay('arena_snapshot',1+len(e.nodes)//64+len(e.slots)//16)
    for k,v in vars(e).items():
        if isinstance(v,(dict,list,set)):setattr(e,k,v.copy())
    e.m=m
    return N.Goal(e,g.c,g.s,g.kind,g.live,g.weights)

def goal_key(g,m):
    e=g.e;m.pay('obligation_identity',1+len(e.nodes)//32+len(e.slots))
    ds=tuple(('range',d.start,d.stop,d.step) if isinstance(d,range) else ('literal',Z.Expr.literal_key(tuple(d))) for d in e.slots)
    # Exact, type-preserving identity of the entire arena and carrier.
    return ('finite',g.kind,g.live,g.c,g.s,g.weights,tuple(e.nodes),ds)

def term_key(t,p,m):
    m.pay('obligation_identity')
    return ('closed',json.dumps(R.encode(t),sort_keys=True,separators=(',',':')),json.dumps([(k,R.encode(v)) for k,v in sorted(p.items())],sort_keys=True,separators=(',',':')))

def split(g,v,m):
    if type(v)is not int or v not in g.live or len(g.e.slots[v])<2:raise K.Invalid('invalid partition coordinate')
    if g.kind not in ('count','total','exists','forall'):raise K.Invalid('partition aggregate type')
    d=g.e.slots[v];k=len(d)//2
    for part in (d[:k],d[k:]):
        h=clone(g,m);e=h.e;e.slots[v]=part
        if len(part)==1:
            # Singleton conditioning removes a coordinate, not just its domain.
            lit=e.lit(part[0]);c=e.replace(h.c,v,lit);s=e.replace(h.s,v,lit) if h.s is not None else None
            w=[e.replace(i,v,lit) for i in h.weights]
            h=N.Goal(e,c,s,h.kind,[x for x in h.live if x!=v],w)
        yield h
def split_combine(kind,vs):
    if kind in ('count','total'):return sum(vs)
    if kind=='exists':return any(vs)
    if kind=='forall':return all(vs)
    raise K.Invalid('partition combine')

class Checker(I.Interpreter):
    """Independent policy-free replay; shared semantic kernels are trusted.
    Exact repeated obligations are replayed once, not inferred by sampling."""
    def __init__(self,m,memo=None):
        super().__init__(m);self.memo={} if memo is None else memo;self.hits=0
    def ground(self,t,p,grounding):
        k=('checked_ground',term_key(t,p,self.m),json.dumps(grounding,sort_keys=True,separators=(',',':')))
        self.m.pay('proof_memo')
        if k in self.memo:self.hits+=1;return self.memo[k]
        from . import hyper_program as H
        h=H.Ground(t,p,self.m);mask,edges,_=h.generate(grounding)
        result=(mask,edges,tuple(h.w));self.memo[k]=result;return result
    def cached(self,key,program,run):
        k=(key,json.dumps(program,sort_keys=True,separators=(',',':')))
        self.m.pay('proof_memo')
        if k in self.memo:self.hits+=1;return self.memo[k],program
        v,p=run();self.memo[k]=v;return v,p
    def closed(self,t,p,program=None):
        if program is None:raise K.Invalid('open replay obligation')
        def execute():
            if program['op']=='multi_chart':
                from . import multi_chart as F
                return F.Multi(I.task(t,p),self.m).check(program['proof']),program
            if program['op'] in ('hyper','hyper_frontier'):
                from . import hyper_program as H,hyper_frontier as F
                mask,edges,weights=self.ground(t,p,program['grounding'])
                if program['op']=='hyper_frontier':v,_=F.run(mask,edges,weights,program['order'],self.m)
                else:v=H.verify(mask,edges,weights,program['proof'],self.m)
                return v,program
            return super(Checker,self).closed(t,p,program)
        return self.cached(term_key(t,p,self.m),program,execute)
    def finite(self,g,program=None):
        if program is None:raise K.Invalid('open replay obligation')
        key=goal_key(g,self.m)
        def execute():
            h=clone(g,self.m)
            if program['op']=='injective':
                from . import injective_program as F
                v,_=F.run(h,self.m,program['order']);return v,program
            if program['op']=='split':
                ps=program['children']
                if len(ps)!=2:raise K.Invalid('incomplete partition')
                vs=[self.finite(z,p)[0] for z,p in zip(split(h,program['slot'],self.m),ps)]
                return split_combine(h.kind,vs),program
            return super(Checker,self).finite(h,program)
        return self.cached(key,program,execute)

class Builder(I.Interpreter):
    def __init__(self,m,agenda):
        super().__init__(m);self.agenda=agenda
    def closed(self,t,p,program=None):
        if program is not None:raise K.Invalid('builder cannot replay')
        return self.agenda.need('closed',(t,p),term_key(t,p,self.m))
    def finite(self,g,program=None):
        if program is not None:raise K.Invalid('builder cannot replay')
        return self.agenda.need('finite',g,goal_key(g,self.m))

def closed_rules(t,p,m):
    o=t.op;bind=o in I.KINDS
    if not bind:
        if not any(z.op in T.BINDERS for z in T.walk(t)):yield ('scalar',1,None)
        else:yield ('logic',8,None)
        return
    from . import hyper_program as H
    real=any(x.op=='dom_reals' for x in T.walk(t.args[1]))
    if real:
        yield ('chart',24,None)
        yield ('multi_chart',40,None)
        return
    if H.eligible(t):
        yield ('hyper_frontier',32,None)
        yield ('hyper',64,None)
    if I.dependent(t):yield ('aggregate',12,None)
    # Both grounded and lowered forms are legal alternatives.
    yield ('lower',8 if not H.eligible(t) and not I.dependent(t) else 96,None)
    if not I.dependent(t) and t.args[1].op in ('dom_integers','dom_tuples'):
        yield ('aggregate',max(512,rough_size(t,p,m)*8),None)

def rough_size(t,p,m):
    if t.op not in I.KINDS:return 1
    def size(d):
        o,a=d.op,d.args
        if o=='dom_integers':
            try:return max(0,int(I.scalar(a[1],p,m))-int(I.scalar(a[0],p,m))+1)
            except (U.Unsupported,TypeError,ValueError,KeyError):return 1000
        if o=='dom_tuples':return math.prod(size(z) for z in a)
        if o=='dom_subsets':return 2**min(size(a[0]),60)
        if o=='dom_permutations':return math.factorial(min(size(a[0]),60))
        if o=='dom_sequences':
            try:return size(a[0])**min(int(I.scalar(a[1],p,m)),60)
            except (U.Unsupported,TypeError,ValueError,KeyError):return 1000
        return 1000
    return size(t.args[1])

def finite_rules(g,m):
    e=g.e;fs=g.factors();sizes={v:len(e.slots[v]) for v in g.live};source=g.size()
    scopes=[e.deps[i] for r,i in fs]
    local=sum(math.prod(sizes[v] for v in s) for s in scopes)
    weights=bool(g.weights)
    if len(g.live)>1:
        # Union-find computation in the rule determines the actual partition.
        # Scopes with zero/one overlap get a low estimated construction cost.
        yield ('product',6+len(scopes),None)
    if not weights and any(isinstance(e.slots[v],range) and sizes[v]>1 for v in g.live):
        yield ('project',12+len(scopes),None)
    if not weights and source:
        for v in g.live:
            d=e.slots[v]
            if isinstance(d,range) and d.step==1 and sizes[v]>1:
                yield ('fibre',max(2,source//sizes[v])*4,v)
    yield ('network',max(8,local),None)
    if g.kind=='count' and not weights and len(sizes)>1 and len(set(sizes.values()))==1 and len(scopes)>=len(sizes)*(len(sizes)-1)//2:
        yield ('injective',max(8,sum(sizes.values())),None)
    if not weights and g.live==tuple(range(len(e.slots))):
        yield ('statistic',max(12,sum(sizes.values())*max(2,min(20,len(scopes)))),None)
        if g.kind in ('minimum','maximum') and sizes and all(n==2 for n in sizes.values()):
            yield ('cover',max(8,len(sizes)*2),None)
    yield ('lazy',max(12,min(source,local*16+12)),None)
    if g.kind in ('count','total','exists','forall'):
        for v,n in sizes.items():
            if n>1:yield ('split',max(4096,min(source,local*16+12))*16,v)

def run_closed(b,t,p,op,arg):
    m=b.m;m.pay('proof_instruction')
    if op=='scalar':
        v=I.scalar(t,p,m)
        if not I.exact(v):raise U.Unsupported('nonexact scalar')
        return v,{'op':'scalar'}
    if op=='logic':return b.logic(t,p)
    if op=='aggregate':return b.aggregate(t,p)
    if op=='lower':
        g=N.Goal.lower(I.task(t,p),m);v,q=b.finite(g);return v,{'op':'lower','body':q}
    if op in ('hyper','hyper_frontier'):
        from . import hyper_program as H,hyper_frontier as F,transform_core as C
        key=('ground',term_key(t,p,m))
        (mask,edges,weights),grounding=b.agenda.need('ground',(t,p),key)
        if op=='hyper_frontier':
            order=list(C.members(mask));v,_=F.run(mask,edges,weights,order,m)
            return v,{'op':'hyper_frontier','grounding':grounding,'order':order}
        s=H.Search(len(weights),weights,m);pr=s.proof(mask,edges)
        return H.weight(pr['witness'],weights),{'op':'hyper','grounding':grounding,'proof':pr}
    if op=='multi_chart':
        from . import multi_chart as F
        v,pr=F.Multi(I.task(t,p),m).search();return v,{'op':'multi_chart','proof':pr}
    if op=='chart':
        from . import affine_chart as A
        v,pr=A.Chart(I.task(t,p),m).search_chart();return v,{'op':'chart','proof':pr}
    raise K.Invalid('closed rule')

def run_finite(b,g,op,arg):
    m=b.m;g=clone(g,m);e=g.e;m.pay('finite_instruction')
    if op=='product':
        groups=I.component_goals(g)
        if len(groups)<2:raise U.Unsupported('no independent scopes')
        return b.product(g,groups=groups)
    if op=='project':
        h,trace=g.project()
        if not trace:raise U.Unsupported('no smaller congruence carrier')
        v,p=b.finite(h);return v,{'op':'project','trace':trace,'body':p}
    if op=='fibre':
        f=N.Fibre(e,arg,N.conjuncts(e,g.c),g.s);v,_=f.reduce([x for x in g.live if x!=arg],g.kind)
        return v,{'op':'fibre','slot':arg}
    if op=='network':
        n=G.Network(g);v,p,_=n.execute();return v,{'op':'network','proof':p}
    if op=='injective':
        from . import injective_program as F
        v,order=F.run(g,m);return v,{'op':'injective','order':order}
    if op=='statistic':return b.statistic(g)
    if op=='cover':
        from . import cover_transform as A
        p=A.construct(e,g.c,g.s,g.kind);s=A.Search(p,m,None);pr=s.proof()
        v=p['sign']*(p['offset']+A.weight(pr['witness'],p['gain']));return v,{'op':'cover','proof':pr}
    if op=='lazy':
        v,_=I.L.VM(e,g.kind).init(g.c,g.s,list(g.weights),set(g.live));return v,{'op':'lazy'}
    if op=='split':
        vs=[];ps=[]
        for h in split(g,arg,m):
            v,p=b.finite(h);vs.append(v);ps.append(p)
        return split_combine(g.kind,vs),{'op':'split','slot':arg,'children':ps}
    raise K.Invalid('finite rule')
