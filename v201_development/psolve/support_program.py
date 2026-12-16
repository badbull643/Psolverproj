"""General rational multi-active quadratic support obligations.
Use SLSQP only to propose the missing primal point; rational reconstruction,
linear multiplier equations and V191 dual support are independently checked.
No numeric tolerance contributes to truth or final scoring.
"""
import itertools, math
from fractions import Fraction
import sympy as sp
from . import quadratic_transform as Q,dual_program as D,program_kernel as K,residual_unified as U,reasoning as R,terms as T
Invalid=K.Invalid
def eligible(t):
    if t.op not in ('minimum','maximum') or t.args[1].op!='dom_tuples':return False
    if len(t.args[1].args)<2 or not all(d.op=='dom_reals' for d in t.args[1].args):return False
    def flat(x):
        if x.op=='and':
            for y in x.args:yield from flat(y)
        else:yield x
    return sum(y.op in ('le','eq') and any(z.op in ('mul','pow') for z in T.walk(y)) for y in flat(t.args[-1]))>=2
def compile(d,m):
    if not eligible(R.decode(d['term'])):raise U.Unsupported('not multi-constraint real support demand')
    q=Q.RealProgram(d,m)
    if not 2<=len(q.x)<=8 or len(q.guards)>32:raise U.Unsupported('bounded real support scope')
    if any(q.poly(g).total_degree()>2 for _,g in q.guards):raise U.Unsupported('nonquadratic support guard')
    return q
def rational_point(xs):
    if not isinstance(xs,(list,tuple)) or any(type(x) not in (int,Fraction) for x in xs):raise Invalid('nonrational point')
    return tuple(sp.Rational(x.numerator,x.denominator) if type(x)is Fraction else sp.Integer(x) for x in xs)
def active(q,w,m):
    if len(w)!=len(q.x):raise Invalid('point arity')
    ids=[];sub=dict(zip(q.x,w))
    for i,(op,g) in enumerate(q.guards):
        m.pay('support_point_guard');v=sp.simplify(g.subs(sub))
        if {'le':v.is_nonpositive,'lt':v.is_negative,'eq':v.is_zero,'ne':v.is_nonzero}[op] is not True:raise U.Unsupported('point does not attain feasible lower bound')
        if op in ('le','eq') and v.is_zero is True:ids.append(i)
    return ids
def portable(z):
    if z.is_Rational is not True:raise U.Unsupported('nonrational support proposal')
    return int(z) if z.q==1 else Fraction(int(z.p),int(z.q))
def multipliers(q,w,m):
    ids=active(q,w,m);sub=dict(zip(q.x,w));b=sp.Matrix([sp.diff(q.f,x) for x in q.x])
    # The missing stationarity witness is a small exact linear system with
    # possibly fewer active equations than coordinates. Select arbitrary
    # independent active gradient columns, not a dimension-specific pattern.
    for k in range(1,min(len(q.x),len(ids))+1):
        for subset in itertools.combinations(ids,k):
            m.pay('support_linear_obligation',1+len(q.x)*k*k)
            A=sp.Matrix([[sp.diff(q.guards[i][1],x).subs(sub) for i in subset] for x in q.x])
            if A.rank()!=k:continue
            try:y,free=A.gauss_jordan_solve(b)
            except ValueError:continue
            if free.rows:continue
            if any(q.guards[i][0]=='le' and z.is_nonnegative is not True for i,z in zip(subset,y)):continue
            yield list(subset),[portable(z) for z in y]
def verify(q,point,ids,weights,m):
    w=rational_point(point);available=active(q,w,m)
    if type(ids)is not list or not ids or any(type(i)is not int or i not in available for i in ids) or len(ids)!=len(set(ids)) or len(ids)!=len(weights):raise Invalid('invalid active support')
    mu=rational_point(weights)
    # Reclaim the actual V191 support checker, including PSD and exact
    # stationarity. Unlike the old square intersection proposer this proof
    # permits an underdetermined primal intersection with fewer constraints.
    return D.support((q,tuple(ids),w,mu),m)
def candidates(q,m):
    from scipy.optimize import minimize
    import numpy as np
    n=len(q.x)
    fun=sp.lambdify(q.x,q.f,'numpy');grad=sp.lambdify(q.x,[sp.diff(q.f,x) for x in q.x],'numpy')
    def obj(x):
        m.pay('support_numeric_objective',1+n);return -float(fun(*x))
    def jac(x):
        m.pay('support_numeric_gradient',1+n);return -np.asarray(grad(*x),dtype=float)
    cons=[]
    for op,g in q.guards:
        if op=='ne':continue
        f=sp.lambdify(q.x,g,'numpy');df=sp.lambdify(q.x,[sp.diff(g,x) for x in q.x],'numpy')
        def value(x,f=f):
            m.pay('support_numeric_guard',1+n);return -float(f(*x))
        def derivative(x,df=df):
            m.pay('support_numeric_jacobian',1+n);return -np.asarray(df(*x),dtype=float)
        cons.append(dict(type='eq' if op=='eq' else 'ineq',fun=value,jac=derivative))
    # Coordinate box center is derived from the original two guards per
    # coordinate. Initial zero and center are general, no source answer.
    center=[]
    for i,x in enumerate(q.x):
        lo=q.guards[2*i][1].subs(x,0);hi=-q.guards[2*i+1][1].subs(x,0)
        center.append(float((lo+hi)/2))
    seen=set()
    for x0 in (np.array(center),np.zeros(n)):
        r=minimize(obj,x0,jac=jac,constraints=cons,method='SLSQP',options={'maxiter':64,'ftol':1e-10,'disp':False})
        if any(not math.isfinite(float(x)) for x in r.x):continue
        # Rational reconstruction is just a proposal; a wrong or nearby
        # point cannot pass the exact dual proof.
        for limit in (8,32,128,512):
            m.pay('support_rational_proposal',n)
            p=tuple(Fraction(float(x)).limit_denominator(limit) for x in r.x)
            if p not in seen:seen.add(p);yield tuple(int(x) if x.denominator==1 else x for x in p)
