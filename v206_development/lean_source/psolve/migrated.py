"""Local task transformations, migrated from V192 proof semantics.
No child requests or complete evaluation method here.
"""
from . import base_engine as B, base_objects as O, base_ring as P, semantic as S, residual_unified as U

def frozen(a,t):
    x,p=O.need(t,'task/evaluate',2)
    return B.req(a,'reduce',B.freeze_params(a,x,a.value(p)),B.declare(a,()))
def sum_body(a,t,m):
    x,s=O.need(t,'task/reduce',2);vs=P.scope(a,s);v,l,h,body=B.total_parts(a,x,vs,m)
    if h<l:raise U.Unsupported('empty sum')
    return B.req(a,'reduce',body,B.declare(a,vs|{v}))
def sum_family(a,t,y,m):
    x,s=O.need(t,'task/reduce',2);vs=P.scope(a,s);v,l,h,body=B.total_parts(a,x,vs,m)
    ft,cs=B.family(a,P.polynomial(y,vs|{v},m),v,m)
    return ft
def sum_bound(a,t,y,q,m):
    x,s=O.need(t,'task/reduce',2);vs=P.scope(a,s);v,l,h,body=B.total_parts(a,x,vs,m)
    ft,cs=B.family(a,P.polynomial(y,vs|{v},m),v,m)
    return B.bound_result(a,B.value_of_name(a,q),cs,'_index',l,h,vs,m)
def ring_normal(a,t,m):
    x,s=O.need(t,'task/reduce',2);return P.render(a,P.polynomial(x,P.scope(a,s),m))
def candidate(a,t,m):
    f,x,s,vs=B.potential_parts(a,t);return P.potential(a,f,x,vs,m)
def named(a,t,g):
    f,x,s,vs=B.potential_parts(a,t);return B.name_task(a,f,g,x,s)
def claim(a,t):return O.need(O.need(t,'task/name',1)[0],'claim',2)[0]
def empty(a,t,m):
    x,s=O.need(t,'task/reduce',2);_,lo,hi,_=B.total_parts(a,x,P.scope(a,s),m)
    return a.atom(hi<lo)
