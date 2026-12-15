"""V194: finite integer carrier support obligations.

V117 conditional bound witnesses, V120 exact polynomial identities and V189
finite-difference sign partition adapted to B. No problem-specific bounds.
A certificate is an interval containing every satisfying coordinate value.
The verifier checks excluded pieces (not the proposing search).
"""
from fractions import Fraction
from . import base_objects as O, base_ring as P, strategy_rules as R, denotation as D
Invalid=O.Invalid

def integer(t):
    v=O.need(t,'term/const',1)[0]
    if v.kind!='atom' or type(v.atom) is not int: raise Invalid('integer literal required')
    return v.atom

def coord(i): return '_carrier_'+str(i)

def arithmetic(a,t,binder,n,tupled,m):
    """Translate total-defined integer arithmetic into a scalar coordinate AST."""
    m.pay('obligation_type')
    o=t.op
    if o=='term/const': integer(t); return t
    if o=='term/var':
        if tupled or n!=1 or t is not binder: raise Invalid('foreign scalar variable')
        return P.var(a,coord(0))
    if o=='term/index':
        x,i=O.need(t,o,2);i=integer(i)
        if not tupled or x is not binder or not 0<=i<n: raise Invalid('unproved coordinate index')
        return P.var(a,coord(i))
    if o in ('term/neg','term/abs'):
        x,=O.need(t,o,1)
        return a.call(o,arithmetic(a,x,binder,n,tupled,m))
    if o in ('term/add','term/sub','term/mul','term/pow','term/mod','term/floordiv'):
        x,y=O.need(t,o,2)
        if o in ('term/pow','term/mod','term/floordiv'):
            k=integer(y)
            if (o=='term/pow' and k<0) or (o!='term/pow' and k==0):raise Invalid('partial integer operation')
        return a.call(o,arithmetic(a,x,binder,n,tupled,m),arithmetic(a,y,binder,n,tupled,m))
    raise Invalid('unsupported integer arithmetic')

def boolean(a,t,binder,n,tupled,m):
    m.pay('obligation_type')
    o=t.op
    if o=='term/const':
        v,=O.need(t,o,1)
        if v.kind!='atom' or type(v.atom) is not bool:raise Invalid('nonboolean guard')
        return t
    if o in ('term/and','term/or','term/not'):
        return a.call(o,*(boolean(a,x,binder,n,tupled,m) for x in O.need(t,o,1 if o=='term/not' else 2)))
    if o in ('term/eq','term/ne','term/le','term/lt'):
        return a.call(o,*(arithmetic(a,x,binder,n,tupled,m) for x in O.need(t,o,2)))
    raise Invalid('unsupported guard')

def parts(a,t,m):
    if t.op not in ('term/count','term/exists','term/total','term/minimum','term/maximum'):
        raise Invalid('not a supported guarded scalar aggregate')
    xs=O.need(t,t.op,3 if t.op in ('term/count','term/exists') else 4)
    b,d=xs[:2];name,=O.need(b,'term/var',1)
    if name.kind!='atom' or type(name.atom) is not str:raise Invalid('invalid binder')
    tupled=d.op=='term/dom_tuples'
    ds=d.args if tupled else (d,)
    if not ds:raise Invalid('empty tuple arity')
    bounds=[]
    for x in ds:
        l,h=O.need(x,'term/dom_integers',2)
        vals=[]
        for z in (l,h):
            w=arithmetic(a,z,None,0,False,m)
            v=P.numeric(P.polynomial(w,frozenset(),m))
            if type(v) is not int:raise Invalid('noninteger carrier')
            vals.append(v)
        bounds.append(tuple(vals))
    if any(l>h for l,h in bounds):raise Invalid('already empty carrier')
    g=boolean(a,xs[-1],b,len(ds),tupled,m)
    return tupled,tuple(bounds),R.flatten(g,m)

def indices(a,t,m):
    _,bounds,gs=parts(a,t,m)
    for i in range(len(bounds)):
        for j,g in enumerate(gs):
            if g.op in ('term/eq','term/le','term/lt'):
                yield i,j

def interval_product(x,y):
    p=[a*b for a in x for b in y]
    return min(p),max(p)

def power_range(l,h,n,m):
    # Exact range of x**n on an integer interval. Integer bit cost is
    # a proxy, not a full RAM/bit complexity model.
    m.pay('envelope_power',1+n)
    if n==0:return 1,1
    if n%2:return l**n,h**n
    return (0 if l<=0<=h else min(l**n,h**n)),max(l**n,h**n)

def split(a,t,i,j,m):
    _,ds,gs=parts(a,t,m)
    if type(i) is not int or type(j) is not int or not 0<=i<len(ds) or not 0<=j<len(gs):raise Invalid('foreign obligation slot')
    g=gs[j]
    if g.op not in ('term/eq','term/le','term/lt'):raise Invalid('no polynomial order condition')
    l,r=g.args;scope={coord(k) for k in range(len(ds))}
    poly=P.add(P.polynomial(l,scope,m),P.polynomial(r,scope,m),m,-1)
    if any(c.denominator!=1 for c in poly.values()):raise Invalid('noninteger polynomial')
    # Isolate all pure-coordinate monomials. Every remaining monomial
    # has a sound interval (group equal powers before multiplying).
    pure={};low=high=0
    for vs,c in poly.items():
        m.pay('envelope_monomial',1+len(vs));c=int(c)
        if vs and set(vs)=={coord(i)}:
            pure[len(vs)]=c;continue
        v=(1,1)
        for k,(lo,hi) in enumerate(ds):
            p=vs.count(coord(k))
            if p:v=interval_product(v,power_range(lo,hi,p,m))
        lo,hi=interval_product(v,(c,c));low+=lo;high+=hi
    if not pure:raise Invalid('no isolated coordinate term')
    coeff=[pure.get(k,0) for k in range(max(pure)+1)]
    # equality: -high <= pure <= -low; <=: pure <= -low;
    # strict integer <: pure <= -low-1.
    return ds[i],coeff,(-high if g.op=='term/eq' else None),-low-(g.op=='term/lt')

def allowed(coeff,lower,upper,l,h,m):
    if l>h:return []
    # V189 exact integer sign partitions. No grid-sized enumeration.
    p=coeff.copy();p[0]-=upper
    spans=D.merge([(a,b) for a,b,s in D.signs(p,l,h,m) if s<=0])
    if lower is not None:
        p=coeff.copy();p[0]-=lower
        spans=D.intersect(spans,D.merge([(a,b) for a,b,s in D.signs(p,l,h,m) if s>=0]))
    return spans

def propose(a,t,i,j,m):
    (l,h),p,lo,hi=split(a,t,i,j,m)
    spans=allowed(p,lo,hi,l,h,m)
    return (spans[0][0],spans[-1][1]) if spans else (l,l-1)

def verify(a,t,i,j,new,m):
    """Verify coverage of all excluded pieces, independent of hull proposal."""
    (l,h),p,lo,hi=split(a,t,i,j,m)
    if type(new) is not tuple or len(new)!=2 or any(type(v) is not int for v in new):raise Invalid('malformed interval')
    u,v=new
    if (u,v)==(l,l-1):
        excluded=[(l,h)]
    else:
        if not l<=u<=v<=h:raise Invalid('not a subinterval')
        excluded=[(l,u-1),(v+1,h)]
    if any(allowed(p,lo,hi,x,y,m) for x,y in excluded):
        raise Invalid('removed coordinate may satisfy necessary condition')
    return new

def restrict(a,t,i,new,m):
    tupled,ds,_=parts(a,t,m);l,h=ds[i];u,v=new
    if (l,h)==new:raise Invalid('nonimproving restriction')
    xs=list(t.args);d=xs[1]
    nd=a.call('term/dom_integers',P.const(a,u),P.const(a,v))
    if tupled:
        cs=list(d.args);cs[i]=nd;nd=a.call('term/dom_tuples',*cs)
    xs[1]=nd
    return a.call(t.op,*xs)
