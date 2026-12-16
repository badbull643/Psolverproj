"""V203 backend: literal polynomial context/witness proposal retained
from V202. The fixed squares, coefficient vertex loop, flat certificate
synthesizer and checker are removed. Proof construction is in B tasks."""
import itertools,math,hashlib,json
from fractions import Fraction
import sympy as sp
from . import quadratic_transform as Q,reasoning as R,residual_unified as U,program_kernel as K
Invalid=K.Invalid
# Minimal certificate generators; this is the grammar, not a composite plan.
GENERATORS=('square','assumption')
def probe(t):
    return t.op in ('minimum','maximum') and ((t.args[1].op=='dom_reals') or
        (t.args[1].op=='dom_tuples' and all(x.op=='dom_reals' for x in t.args[1].args)))
class Context(Q.RealProgram):
    """Reuse the existing literal polynomial-term translator, without its
    predetermined affine objective/degree and number-of-constraints gates."""
    def __init__(self,d,m):
        self.m=m;t=R.decode(d['term']);self.kind=t.op
        if not probe(t):raise U.Unsupported('not bounded real polynomial carrier')
        q,dom,s,c=t.args;env=dict(d['parameters'])
        domains=dom.args if dom.op=='dom_tuples' else (dom,)
        self.x=sp.symbols('v:'+str(len(domains)));self.sign=1 if self.kind=='maximum' else -1
        self.guards=[]
        for x,dd in zip(self.x,domains):
            a,b=[self.term(z,env) for z in dd.args]
            self.guards.extend([('le',a-x),('le',x-b)])
        env[q.args[0]]=self.x if dom.op=='dom_tuples' else self.x[0]
        self.f=sp.sympify(self.sign*self.term(s,env))
        def guards(t):
            if t.op=='and':
                for u in t.args:guards(u)
            elif t.op in ('le','lt','eq','ne'):
                a,b=[self.term(z,env) for z in t.args];self.guards.append((t.op,sp.sympify(a-b)))
            elif t.op=='const' and type(t.args[0]) is bool:
                if not t.args[0]:self.guards.append(('le',sp.Integer(1)))
            else:raise U.Unsupported('nonconjunctive polynomial predicate')
        guards(c)
        self.poly(self.f)
        for _,g in self.guards:self.poly(g)
def rat(z):
    if type(z) not in (int,Fraction):raise Invalid('nonrational certificate scalar')
    return sp.Rational(z.numerator,z.denominator) if type(z)is Fraction else sp.Integer(z)
def portable(z):
    z=sp.sympify(z)
    if z.is_Rational is not True:raise U.Unsupported('nonrational certificate scalar')
    return int(z) if z.q==1 else Fraction(int(z.p),int(z.q))
def point(q,vals,m):
    if type(vals) not in (list,tuple) or len(vals)!=len(q.x):raise Invalid('witness arity')
    w=tuple(map(rat,vals));sub=dict(zip(q.x,w))
    for o,g in q.guards:
        m.pay('ordered_point_guard');z=g.subs(sub)
        if {'le':z.is_nonpositive,'lt':z.is_negative,'eq':z.is_zero,'ne':z.is_nonzero}[o] is not True:
            raise U.Unsupported('candidate does not prove attainment')
    return w,q.f.subs(sub)
def generators(q,w,m):
    # Shift is a coordinate identity only. Every nonnegative summand
    # vanishes at an attained bound. This derives zero-value obligations
    # from the target instead of selecting active gradients.
    sub={x:x+v for x,v in zip(q.x,w)}
    target=q.poly(q.f.subs(dict(zip(q.x,w)))-q.f.subs(sub,simultaneous=True))
    assumptions={}
    for i,(op,g) in enumerate(q.guards):
        if op not in ('le','lt','eq'):continue
        p=q.poly(g.subs(sub,simultaneous=True))
        assumptions[(i,-1)]=-p
        if op=='eq':assumptions[(i,1)]=p
    return target,assumptions
def plans(m):
    # No composite family supplied. Compose available generator sorts from
    # the declared grammar, increasing number of required forms.
    for n in range(1,len(GENERATORS)+1):
        for g in itertools.combinations(GENERATORS,n):
            m.pay('ordered_plan_construct')
            yield tuple(sorted(g))
def validate_plan(plan):
    if type(plan) not in (list,tuple) or not plan or tuple(sorted(set(plan)))!=tuple(plan) or any(x not in GENERATORS for x in plan):
        raise Invalid('foreign primitive generator plan')
    return tuple(plan)
def plan_name(plan):
    return 'ordered-cone-'+hashlib.sha256(json.dumps(validate_plan(plan),separators=(',',':')).encode()).hexdigest()[:20]
def proposals(q,m):
    # General numerical polynomial witness proposal borrowed from V201;
    # no proof authority, special support scope, active-gradient solver,
    # or known solution. Numerical cost proxies remain coarse.
    from scipy.optimize import minimize
    import numpy as np
    n=len(q.x)
    if not 1<=n<=8 or len(q.guards)>32:raise U.Unsupported('bounded proposal resources')
    fun=sp.lambdify(q.x,q.f,'numpy');grad=sp.lambdify(q.x,[sp.diff(q.f,x) for x in q.x],'numpy')
    def obj(x):
        m.pay('ordered_numeric_objective',1+n);return -float(fun(*x))
    def jac(x):
        m.pay('ordered_numeric_gradient',1+n);return -np.asarray(grad(*x),dtype=float)
    cons=[]
    for op,g in q.guards:
        if op=='ne':continue
        f=sp.lambdify(q.x,g,'numpy');df=sp.lambdify(q.x,[sp.diff(g,x) for x in q.x],'numpy')
        def val(x,f=f):
            m.pay('ordered_numeric_guard',1+n);return -float(f(*x))
        def der(x,df=df):
            m.pay('ordered_numeric_jacobian',1+n);return -np.asarray(df(*x),dtype=float)
        cons.append(dict(type='eq' if op=='eq' else 'ineq',fun=val,jac=der))
    center=[]
    for i,x in enumerate(q.x):
        lo=q.guards[2*i][1].subs(x,0);hi=-q.guards[2*i+1][1].subs(x,0);center.append(float((lo+hi)/2))
    seen=set()
    for x0 in (np.array(center),np.zeros(n)):
        try:r=minimize(obj,x0,jac=jac,constraints=cons,method='SLSQP',options={'maxiter':64,'ftol':1e-10,'disp':False})
        except (ValueError,OverflowError,ZeroDivisionError):continue
        if any(not math.isfinite(float(x)) for x in r.x):continue
        for limit in (8,32,128,512):
            m.pay('ordered_rational_proposal',n)
            p=tuple(Fraction(float(x)).limit_denominator(limit) for x in r.x)
            if p not in seen:seen.add(p);yield tuple(int(x) if x.denominator==1 else x for x in p)
