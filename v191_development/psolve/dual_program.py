"""Algebraic support: generate a finite set of active equality
intersections, solve for multipliers and verify the original inequality
identity. A candidate intersection is not a proof of optimality."""
import itertools
from fractions import Fraction
import sympy as sp
from . import quadratic_transform as Q,residual_unified as U,program_kernel as K
def compile(t,p,m):
    from . import proof_ir as I
    q=Q.RealProgram(I.task(t,p),m)
    if len(q.x)!=2:raise U.Unsupported('intersection kernel currently two coordinates')
    return q
def select(q,ids,m):
    if not isinstance(ids,list) or len(ids)!=len(q.x) or len(set(ids))!=len(ids):raise K.Invalid('active index set')
    for i in ids:
        m.pay('active_guard')
        if type(i)is not int or not 0<=i<len(q.guards):raise K.Invalid('active index')
        o,g=q.guards[i]
        if o not in ('le','eq') or q.poly(g).total_degree() not in (1,2):raise U.Unsupported('active polynomial type')
    return q,tuple(ids)
def options(q,m):
    ids=[i for i,(o,g) in enumerate(q.guards) if o in ('le','eq') and q.poly(g).total_degree() in (1,2)]
    # Every candidate is legal syntax; proof validation decides feasibility.
    return sorted((list(x) for x in itertools.combinations(ids,len(q.x))),key=lambda s:(-sum(q.poly(q.guards[i][1]).total_degree() for i in s),s))
def roots(active,m):
    q,ids=active;gs=[q.guards[i][1] for i in ids]
    m.pay('algebraic_intersection',1+sum(q.poly(g).total_degree()**2 for g in gs))
    try:s=sp.solve_poly_system(gs,*q.x)
    except (NotImplementedError,sp.PolynomialError):raise U.Unsupported('nonfinite intersection')
    if s is None:raise U.Unsupported('no finite roots')
    return sorted([tuple(sp.simplify(z) for z in w) for w in s if all(z.is_real is True and z.is_algebraic is True for z in w)],key=lambda w:tuple(map(str,w)))
def encode(z):
    if z.is_Rational:return ['q',int(z.p),int(z.q)]
    if z.func in (sp.Add,sp.Mul):return ['add' if z.func==sp.Add else 'mul',*[encode(a) for a in z.args]]
    if z.func==sp.Pow and z.args[1].is_Rational:return ['pow',encode(z.args[0]),encode(z.args[1])]
    raise U.Unsupported('unsupported algebraic witness expression')
def decode(p,m):
    m.pay('algebraic_witness_node')
    if not isinstance(p,list) or not p:raise K.Invalid('witness expression')
    o,*a=p
    if o=='q' and len(a)==2 and all(type(x)is int for x in a) and a[1]>0:return sp.Rational(*a)
    if o in ('add','mul') and a:
        xs=[decode(z,m) for z in a];return (sp.Add if o=='add' else sp.Mul)(*xs)
    if o=='pow' and len(a)==2:
        b,e=[decode(z,m) for z in a]
        if not e.is_Rational or abs(e.p)>64 or e.q>64 or (e.q!=1 and b.is_nonnegative is not True):raise K.Invalid('algebraic power')
        if b==0 and e<0:raise K.Invalid('zero inverse')
        return b**e
    raise K.Invalid('foreign algebraic witness syntax')
def witness(active,arg,m):
    q,ids=active
    if not isinstance(arg,list) or len(arg)!=len(q.x):raise K.Invalid('witness arity')
    w=tuple(decode(z,m) for z in arg)
    if any(z.is_real is not True or z.is_algebraic is not True for z in w):raise K.Invalid('nonalgebraic witness')
    return q,ids,w
def multipliers(witness,m):
    q,ids,w=witness;sub=dict(zip(q.x,w));p=[q.guards[i][1] for i in ids]
    a=sp.Matrix([[sp.diff(g,x).subs(sub) for g in p] for x in q.x]);b=sp.Matrix([sp.diff(q.f,x) for x in q.x])
    m.pay('dual_matrix',len(q.x)**3)
    if sp.simplify(a.det()).is_zero is not False:raise U.Unsupported('singular active gradients')
    mu=tuple(sp.simplify(z) for z in a.inv()*b)
    return q,ids,w,mu
def support(data,m):
    q,ids,w,mu=data;sub=dict(zip(q.x,w));fstar=sp.simplify(q.f.subs(sub))
    for i,z in zip(ids,mu):
        m.pay('dual_multiplier')
        if q.guards[i][0]=='le' and z.is_nonnegative is not True:raise U.Unsupported('negative/unproved dual multiplier')
        if sp.simplify(q.guards[i][1].subs(sub)).is_zero is not True:raise U.Unsupported('unproved active equality')
    for o,g in q.guards:
        m.pay('dual_feasibility');z=sp.simplify(g.subs(sub))
        if {'le':z.is_nonpositive,'lt':z.is_negative,'eq':z.is_zero,'ne':z.is_nonzero}[o] is not True:raise U.Unsupported('unproved witness')
    # Exact quadratic Taylor identity is a polynomial law. Its hypotheses
    # are zero active values, affine objective, stationarity, and PSD
    # of the weighted Hessian. Check them without expanding algebraic
    # coefficients into enormous radicals.
    for x in q.x:
        m.pay('dual_stationarity')
        if sp.simplify(sum(z*sp.diff(q.guards[i][1],x).subs(sub) for i,z in zip(ids,mu))-sp.diff(q.f,x)).is_zero is not True:raise K.Invalid('stationarity identity')
    def psd(H):
        for k in range(1,len(q.x)+1):
            for ii in itertools.combinations(range(len(q.x)),k):
                m.pay('dual_psd_minor')
                if sp.simplify(H.extract(ii,ii).det()).is_nonnegative is not True:return False
        return True
    hs=[sp.hessian(q.guards[i][1],q.x)/2 for i in ids]
    if not all(z.is_nonnegative is True and psd(H) for z,H in zip(mu,hs)):
        H=sum((z*h for z,h in zip(mu,hs)),sp.zeros(len(q.x)))
        if not psd(H):raise U.Unsupported('unproved PSD combination')
    m.pay('quadratic_taylor_law')
    v=sp.simplify(q.sign*fstar)
    if v.is_Rational:return int(v) if v.q==1 else Fraction(int(v.p),int(v.q))
    if v.is_real is True and v.is_algebraic is True:return str(v)
    raise U.Unsupported('unproved exact optimum')
