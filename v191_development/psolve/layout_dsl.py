"""Data-only coordinate-order programs. Typed feature expressions are
composed by enumeration, parameterized over current carrier rank/size
and a search-bound integer. A policy is never an asserted answer.
"""
import math,itertools
from . import transform_core as C,program_kernel as K,residual_unified as U

# Literal operators, not a list of task-specific order functions.
OPS={'add':lambda a,b:a+b,'mul':lambda a,b:a*b,'mod':lambda a,b:a%b,'div':lambda a,b:a//b}
LEAVES=('rank','size','parameter','degree')
def check_expr(p):
    if not isinstance(p,list) or not p:raise K.Invalid('layout expression')
    op=p[0]
    if op in LEAVES and len(p)==1:return 'int'
    if op=='tuple' and len(p)>1 and all(check_expr(x)=='int' for x in p[1:]):return 'tuple'
    if op in OPS and len(p)==3 and all(check_expr(x)=='int' for x in p[1:]):return 'int'
    raise K.Invalid('layout type')
def ev(p,r,n,k,d):
    op=p[0]
    if op in LEAVES:return {'rank':r,'size':n,'parameter':k,'degree':d}[op]
    if op=='tuple':return tuple(ev(x,r,n,k,d) for x in p[1:])
    return OPS[op](ev(p[1],r,n,k,d),ev(p[2],r,n,k,d))
def adjacency(vs,edges,m):
    a={v:0 for v in vs};full=sum(1<<v for v in vs)
    for h in edges:
        m.pay('layout_incidence')
        if not h or h&~full:raise K.Invalid('layout edge')
        for v in C.members(h):a[v]|=h^(1<<v)
    return a
def order(expr,k,vs,a,m):
    check_expr(expr)
    if type(k)is not int or not 1<=k<=max(1,len(vs)):raise K.Invalid('layout parameter')
    m.pay('layout_key',len(vs))
    return sorted(vs,key=lambda v:0) if not vs else [v for _,v in sorted((ev(expr,r,len(vs),k,a[v].bit_count()),v) for r,v in enumerate(vs))]
def cost(seq,a,m):
    placed=0;front=0;z=0;peak=0
    for v in seq:
        m.pay('layout_boundary');placed|=1<<v;front|=1<<v
        front=sum(1<<u for u in C.members(front) if a[u]&~placed);w=front.bit_count();peak=max(peak,w);z+=1<<w
    return peak,z
def expressions():
    # The grammar composes integer features, partial arithmetic and tuple
    # ordering. Symmetries of rank produce portable parameterized keys.
    r=['rank'];n=['size'];k=['parameter'];d=['degree']
    yield r
    yield d
    for op in ('mod','div','mul'):
        a=[op,r,k];yield a
        for outer in ('mod','div'):
            yield [outer,a,n]
    for x,y in (('mod','div'),('div','mod')):
        yield ['tuple',[x,r,k],[y,r,k]]
    for x in (r,d,['mod',r,k],['div',r,k]):
        for y in (d,r):
            if x!=y:yield ['tuple',x,y]
    yield ['mod',['mul',r,k],n]
def candidates(vs,a,m,learned=(),only=False):
    # The parameter is instantiated from the new graph, never stored as
    # a fitted vertex label or an answer. Limit proposals by structural
    # budget, with differences from edge incidence as a cheap basis.
    n=len(vs);p={v:i for i,v in enumerate(vs)}
    dif=sorted({abs(p[v]-p[u]) for v in vs for u in C.members(a[v]) if v!=u})
    ks=sorted(set([1,n]+[x for x in dif if x]+[n-x for x in dif if x<n]+list(range(2,min(n,12)+1))))
    exprs=[];seen=set()
    for e in [*learned,*(() if only else expressions())]:
        key=repr(e)
        if key in seen:continue
        seen.add(key);exprs.append(e)
    ranked=[];orders=set()
    for e in exprs:
        for k in ks if 'parameter' in repr(e) else [1]:
            m.pay('layout_proposal')
            seq=order(e,k,vs,a,m);tag=tuple(seq)
            if tag in orders:continue
            orders.add(tag);ranked.append((cost(seq,a,m),e,k,seq))
    ranked.sort(key=lambda x:(x[0],repr(x[1]),x[2]))
    return ranked
