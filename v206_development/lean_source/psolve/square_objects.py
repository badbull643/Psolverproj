"""Actual V192 B term/ring objects for recursive ordered algebra.
All residual identities use existing base_ring exact arithmetic; only
linear equation candidate generation uses a native rational backend.
"""
import itertools
from fractions import Fraction as F
import sympy as sp
from . import base_engine as B,base_objects as O,base_ring as P,program_kernel as K,residual_unified as U,recursive_polynomial as G
Invalid=K.Invalid
def scoped(a,n):return B.declare(a,tuple('_r'+str(i) for i in range(n)))
def variables(a,s):return tuple(sorted(P.scope(a,s)))
def from_sympy(a,p,s):
    vs=variables(a,s)
    if len(vs)!=len(p.gens):raise Invalid('polynomial scope mismatch')
    return P.render(a,{tuple(v for v,k in zip(vs,e) for _ in range(k)):F(int(c.p),int(c.q)) for e,c in p.terms() if c})
def ring(a,t,s,m):return P.polynomial(t,P.scope(a,s),m)
def key(v,vs):return (len(v),tuple(v.count(x) for x in vs))
def leading(p,vs,m):
    m.pay('B_leading_select',len(p)+1)
    return max(p,key=lambda v:key(v,vs)) if p else None
def half(v,vs):
    if any(v.count(x)%2 for x in vs):return None
    return tuple(x for x in vs for _ in range(v.count(x)//2))
def divide(v,h,vs):
    if any(v.count(x)<h.count(x) for x in vs):return None
    return tuple(x for x in vs for _ in range(v.count(x)-h.count(x)))
def leading_ok(p,vs,m):
    e=leading(p,vs,m)
    return e is None or (p[e]>0 and half(e,vs) is not None)
def square_task(a,p,s):return B.req(a,'square-decompose',p,s)
def leading_task(a,p,s):return B.req(a,'square-leading',p,s)
def fit_task(a,cols,b,subset):return B.req(a,'nonnegative-linear',a.datum(cols),a.datum(b),a.datum(subset))
def identity(a,p,c,sq,rest,scope):
    rhs=P.expr(a,'add',P.expr(a,'mul',c,P.expr(a,'pow',sq,P.const(a,2))),rest)
    return B.req(a,'equal',p,rhs,scope)
def prefix_candidates(a,t,s,m):
    """One coefficient-driven construction, no degree/factor/template case
    list. Leading monomial of a positive square is forced. A remaining
    leading cross-coefficient determines a possible lower term of the
    square. Every prefix is a candidate; recursively try residuals,
    largest cancellation prefix first. Finite descending monomial order."""
    p=ring(a,t,s,m);vs=variables(a,s);e=leading(p,vs,m)
    if e is None:return
    h=half(e,vs);c=p[e]
    if h is None or c<=0:return
    g={h:F(1)};seen=[]
    while True:
        rest=P.add(p,P.mul(g,g,m),m,-c)
        k=leading(rest,vs,m)
        if k is not None and key(k,vs)>=key(e,vs):raise Invalid('square did not remove leading coefficient')
        # Objects, not a lookup table: typed exact candidate, stored in
        # arena and later checked via equal and recursive B child.
        node=a.call('candidate/square',P.const(a,c),P.render(a,g),P.render(a,rest))
        seen.append(node);m.pay('B_square_prefix')
        if k is None:break
        d=divide(k,h,vs)
        if d is None or key(d,vs)>=key(h,vs) or d in g:break
        g=P.add(g,{d:rest[k]/(2*c)},m)
    yield from reversed(seen)
def fit_data(a,t):
    cols,b,subset=(a.value(v) for v in O.need(t,'task/nonnegative-linear',3))
    if type(cols)is not tuple or type(b)is not tuple or type(subset)is not tuple or any(type(i)is not int or not 0<=i<len(cols) for i in subset) or tuple(sorted(set(subset)))!=subset:raise Invalid('linear shape')
    if any(type(c)is not tuple or len(c)!=len(b) for c in cols):raise Invalid('column shape')
    if any(type(v) not in (int,F) for v in b) or any(type(v) not in (int,F) for c in cols for v in c):raise Invalid('linear scalar')
    return cols,b,subset
def propose_fit(a,t,m):
    cols,b,ids=fit_data(a,t);m.pay('B_linear_proposal',1+len(b)*max(1,len(ids))**2)
    if not ids:
        if any(b):raise U.Unsupported('empty coefficient span')
        return ()
    A=sp.Matrix([[sp.Rational(cols[i][j]) for i in ids] for j in range(len(b))])
    try:v,free=A.gauss_jordan_solve(sp.Matrix([sp.Rational(z) for z in b]))
    except ValueError as ex:raise U.Unsupported('inconsistent coefficient obligation') from ex
    if free.rows or any(z.is_nonnegative is not True for z in v):raise U.Unsupported('not an independent nonnegative solution')
    return tuple(F(int(z.p),int(z.q)) for z in v)
def verify_fit(a,t,weights,m):
    cols,b,ids=fit_data(a,t)
    if type(weights)is not tuple or len(weights)!=len(ids) or any(type(v) not in (int,F) or v<0 for v in weights):raise Invalid('linear witness')
    for j,target in enumerate(b):
        m.pay('B_linear_check',len(ids)+1)
        if sum((cols[i][j]*c for i,c in zip(ids,weights)),F(0))!=target:raise Invalid('linear coefficient equality')
    return a.datum(weights)
def fit_subsets(cols,b,m):
    if not any(b):yield ();return
    for n in range(1,min(len(b),len(cols))+1):
        for ids in itertools.combinations(range(len(cols)),n):
            m.pay('B_linear_subset')
            yield ids
def context(a,root,point,m):
    q=G.Context(B.mission(a,root),m);w,val=G.point(q,a.value(point),m)
    t,ass=G.generators(q,w,m);scope=scoped(a,len(q.x))
    target=from_sympy(a,t,scope)
    # Exact assumptions are returned as B objects, not mutable solver state.
    sources=tuple(a.call('assumption/nonnegative',a.datum(k),from_sympy(a,p,scope)) for k,p in sorted(ass.items()))
    return a.call('context/ordered',target,scope,a.seq(*sources),a.datum(G.portable(q.sign*val)))
def coefficient_data(a,ctx,plan,m):
    p,s,ass,_=O.need(ctx,'context/ordered',4);vs=variables(a,s)
    target=ring(a,p,s,m);sources=[]
    if 'assumption' in plan:
        for node in ass.args:
            _,term=O.need(node,'assumption/nonnegative',2);v=ring(a,term,s,m)
            if v.get((),0)==0:sources.append((node,v))
    # At attainment the square leaves have no constant/linear terms.
    mons=set(target)
    for _,v in sources:mons.update(v)
    if 'square' in plan:mons={e for e in mons if len(e)<2}
    mons=sorted(mons,key=lambda e:key(e,vs))
    b=tuple(target.get(e,F(0)) for e in mons)
    cols=tuple(tuple(v.get(e,F(0)) for e in mons) for _,v in sources)
    return p,s,target,sources,cols,b
def residual(a,ctx,plan,ids,weights,m):
    p,s,target,sources,cols,b=coefficient_data(a,ctx,plan,m)
    r=target;ass=[]
    for i,c in zip(ids,weights):
        if c:
            node,v=sources[i];r=P.add(r,v,m,-c)
            ass.append(a.call('coefficient/assumption',node,a.datum(c)))
    return P.render(a,r),s,a.seq(*ass)
