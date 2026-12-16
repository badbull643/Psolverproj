"""Exact used-value recurrence for injective finite carriers.

The compiler proves all coordinates share a value carrier and *every*
pair enforces inequality. Additional pair relations must form a linear
chain under a supplied coordinate permutation. The continuation stores
only a used-value set and the most recent value. This is a typed
representation reduction, not a task-name or input-pattern match.
"""
from . import statistic_program as S,program_kernel as K,residual_unified as U,lazy_symbolic as Z,transform_core as C

def compile(g,m,order=None):
    if g.kind!='count' or g.weights or g.live!=tuple(range(len(g.e.slots))) or not g.live:raise U.Unsupported('unweighted full count needed')
    ds=g.e.slots;n=len(ds);d=ds[0];q=len(d)
    if n>q or not q:raise U.Unsupported('injective carrier dimensions')
    def identity(d):return ('range',d.start,d.stop,d.step) if isinstance(d,range) else ('literal',Z.Expr.literal_key(tuple(d)))
    if any(identity(x)!=identity(d) for x in ds):raise U.Unsupported('unequal value carriers')
    # A carrier with equal values at different indices is not injective.
    if not isinstance(d,range) and len(set(d))!=q:raise U.Unsupported('duplicate value carrier')
    p=S.Compile(g.e).build(g.c,g.s,g.kind)
    if p['counters']:raise U.Unsupported('global statistic')
    allmask=(1<<q)-1;neq=[allmask^(1<<i) for i in range(q)];adj=[set() for _ in ds]
    for i in range(n):
        for j in range(i+1,n):
            m.pay('injective_pair')
            r=p['adj'][i].get(j)
            if r is None or any(a&1<<k for k,a in enumerate(r)):raise U.Unsupported('unproved all-different')
            if r!=neq:adj[i].add(j);adj[j].add(i)
    if order is None:
        # Connected path components can be concatenated. The all-different
        # law already connects components through the value set.
        if any(len(a)>2 for a in adj):raise U.Unsupported('extra relations not paths')
        order=[];seen=set()
        for v in sorted(range(n),key=lambda v:(len(adj[v]),v)):
            if v in seen:continue
            prev=-1;cur=v
            while cur not in seen:
                seen.add(cur);order.append(cur);nxt=[x for x in adj[cur] if x!=prev and x not in seen]
                if not nxt:break
                if len(nxt)>1:raise U.Unsupported('cycle')
                prev,cur=cur,nxt[0]
    if any(type(v)is not int for v in order) or sorted(order)!=list(range(n)):raise K.Invalid('injective order')
    rank={v:k for k,v in enumerate(order)}
    if any(abs(rank[i]-rank[j])!=1 for i in range(n) for j in adj[i]):raise U.Unsupported('nonlocal extra relation')
    return p,order

def run(g,m,order=None):
    p,order=compile(g,m,order);q=p['sizes'][order[0]]
    first=order[0];table={(1<<v,v):1 for v in C.members(p['masks'][first])}
    m.pay('injective_initial',len(table))
    for i,j in zip(order,order[1:]):
        out={};rel=p['adj'][i][j];allowed=p['masks'][j]
        for (mask,last),value in table.items():
            m.pay('injective_state')
            for v in C.members(allowed&rel[last]&~mask):
                m.pay('injective_transition');k=mask|1<<v,v
                out[k]=out.get(k,0)+value
        table=out
    return sum(table.values()),order
