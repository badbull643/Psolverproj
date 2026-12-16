"""Metered exact rational polynomial B semantics and untrusted potential synthesis.
All free variables must be explicitly declared. No sample fit is a proof.
"""
from fractions import Fraction as F
from . import program_kernel as K

def const(a,x):return a.call('term/const',a.atom(x))
def var(a,x):return a.call('term/var',a.atom(x))
def expr(a,o,*xs):return a.call('term/'+o,*xs)
def add(p,q,m,k=F(1)):
    z=dict(p)
    for a,b in q.items():
        m.pay('ring_add');z[a]=z.get(a,F(0))+k*b
        if not z[a]:del z[a]
    return z
def scale(p,k,m):
    m.pay('ring_scale',len(p));return {a:b*k for a,b in p.items() if b*k}
def mul(p,q,m):
    z={}
    for a,b in p.items():
        for c,d in q.items():
            m.pay('ring_product',1+len(a)+len(c));t=tuple(sorted(a+c));z[t]=z.get(t,F(0))+b*d
    return {a:b for a,b in z.items() if b}
def power(p,n,m):
    if type(n) is not int or n<0:raise K.Invalid('non-polynomial power')
    z={():F(1)}
    while n:
        m.pay('ring_pow')
        if n&1:z=mul(z,p,m)
        n//=2
        if n:p=mul(p,p,m)
    return z
def polynomial(t,scope,m):
    m.pay('ring_visit');o=t.op;xs=t.args
    if o=='term/const' and len(xs)==1 and xs[0].kind=='atom' and type(xs[0].atom) in (int,F):
        v=F(xs[0].atom);return {():v} if v else {}
    if o=='term/var' and len(xs)==1 and xs[0].kind=='atom' and type(xs[0].atom) is str and xs[0].atom in scope:return {(xs[0].atom,):F(1)}
    if o=='term/neg' and len(xs)==1:return scale(polynomial(xs[0],scope,m),-1,m)
    if o in ('term/add','term/sub','term/mul','term/div','term/pow') and len(xs)==2:
        p,q=(polynomial(v,scope,m) for v in xs)
        if o=='term/add':return add(p,q,m)
        if o=='term/sub':return add(p,q,m,-1)
        if o=='term/mul':return mul(p,q,m)
        if o=='term/div':
            if set(q)!={()}:raise K.Invalid('nonconstant denominator')
            return scale(p,1/q[()],m)
        if not q:n=0
        elif set(q)=={()} and q[()].denominator==1:n=int(q[()])
        else:raise K.Invalid('nonconstant exponent')
        return power(p,n,m)
    raise K.Invalid('outside ring expression')
def render(a,p):
    terms=[]
    for key,c in sorted(p.items()):
        factors=[]
        for v in sorted(set(key)):
            n=key.count(v);x=var(a,v);factors.append(x if n==1 else expr(a,'pow',x,const(a,n)))
        if c!=1 or not factors:factors.insert(0,const(a,int(c) if c.denominator==1 else c))
        z=factors[0]
        for q in factors[1:]:z=expr(a,'mul',z,q)
        terms.append(z)
    if not terms:return const(a,0)
    z=terms[0]
    for q in terms[1:]:z=expr(a,'add',z,q)
    return z
def substitute(a,t,bindings):
    """Capture-free only on ring expressions (no binder traversal)."""
    if t.op=='term/var' and len(t.args)==1 and t.args[0].atom in bindings:return bindings[t.args[0].atom]
    if t.op=='term/const' or t.op=='term/var':return t
    if t.op not in ('term/add','term/sub','term/mul','term/div','term/pow','term/neg'):raise K.Invalid('non-ring substitution')
    return a.call(t.op,*(substitute(a,c,bindings) for c in t.args))
def diff(a,t,x):return expr(a,'sub',substitute(a,t,{x:expr(a,'add',var(a,x),const(a,1))}),t)
def coefficients(p,x):
    out={}
    for mons,c in p.items():
        d=mons.count(x);q=tuple(v for v in mons if v!=x);out.setdefault(d,{})[q]=c
    return out
def scope(a,b):
    vs=a.value(b)
    if type(vs) is not tuple or any(type(x) is not str or not x for x in vs) or len(set(vs))!=len(vs):raise K.Invalid('variable scope')
    return frozenset(vs)
def numeric(p):
    if any(k for k in p):raise K.Invalid('nonclosed result')
    v=p.get((),F(0));return int(v) if v.denominator==1 else v

def lift(p,x,k,m):
    m.pay('ring_lift',len(p)*(1+k));return {tuple(sorted(v+(x,)*k)):c for v,c in p.items()}
def potential(a,f,x,scope,m):
    """Proposal only: triangular coefficient elimination in the difference
    operator, discovers coefficients; no stored sums or Faulhaber formula."""
    rem=polynomial(f,scope,m);out={}
    while rem:
        m.pay('potential_synthesis');cs=coefficients(rem,x);d=max(cs)
        t=lift(scale(cs[d],F(1,d+1),m),x,d+1,m)
        out=add(out,t,m)
        delta=polynomial(diff(a,render(a,t),x),scope,m)
        new=add(rem,delta,m,-1)
        if new and max(coefficients(new,x))>=d:raise K.Invalid('potential did not descend')
        rem=new
    return render(a,out)
