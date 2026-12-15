"""Exact rational witnesses for bounded real existential/universal problems.
Only one-sided certificates; no claim that finite grids exhaust reals.
Uses ordinary exact arithmetic and the original literal predicate.
"""
from fractions import Fraction as F
from itertools import product
import time
from . import terms as T, reasoning as R, projection as P
from .residual_count import Unsupported,check
def context(d):
    t=R.decode(d['term']);p=d['parameters']
    if P.descriptor(t,p)!=d or t.op not in ('forall','exists'):raise Unsupported('not real decision')
    q,dom,cond=t.args;name=q.args[0]
    if name in p:raise Unsupported('binder collision')
    ds=dom.args if dom.op=='dom_tuples' else (dom,)
    if not 1<=len(ds)<=4 or any(a.op!='dom_reals' for a in ds):raise Unsupported('bounded real coordinates only')
    bounds=[]
    for a in ds:
        lo,hi=(P._static(b,p) for b in a.args)
        if lo>hi:raise Unsupported('empty real interval')
        bounds.append((lo,hi))
    # No opaque predicates or operations that could coerce to floating.
    P.check_body(cond,p)
    if any(u.op=='const' and type(u.args[0]) not in (int,bool) for u in T.walk(cond)):raise Unsupported('nonexact scalar')
    if T.free_vars(cond)-{name}:raise Unsupported('foreign variable')
    return t,p,name,cond,bounds,dom.op=='dom_tuples'
def verify(cert):
    t,p,name,cond,bs,tup=context(cert['descriptor']);w=R.decode(cert['witness'])
    coords=w if tup else (w,)
    if type(coords) is not tuple or len(coords)!=len(bs) or any(type(x) not in (F,int) or not lo<=x<=hi for x,(lo,hi) in zip(coords,bs)):raise ValueError('outside real domain')
    v=T.fast(cond)(dict(p,**{name:w}))
    if type(v) is not bool or v!=(t.op=='exists') or cert!=dict(kind='real_rational_witness_v1',descriptor=cert['descriptor'],witness=R.encode(w),value=v):raise ValueError('not a decisive literal witness')
    return v
def find(d,deadline):
    t,p,name,cond,bs,tup=context(d);fn=T.fast(cond);count=0
    for k in (1,2,3,4,8):
        axes=[]
        for lo,hi in bs:
            if (hi-lo)*k>256:raise Unsupported('grid scope')
            axes.append(tuple(F(i,k) for i in range(lo*k,hi*k+1)))
        for row in product(*axes):
            count+=1
            if count>100000:raise Unsupported('grid witness cap')
            if count%128==0:check(deadline)
            w=row if tup else row[0];r=fn(dict(p,**{name:w}))
            if type(r) is bool and r==(t.op=='exists'):
                cert=dict(kind='real_rational_witness_v1',descriptor=d,witness=R.encode(w),value=r);verify(cert);return cert
    raise Unsupported('no rational witness')
