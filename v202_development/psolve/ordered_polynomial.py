"""V202 ordered polynomial certificate calculus. No V201 support/dual
producer, active-gradient equations, PSD test, or specialized dual proof.
The core checks only literal feasibility and a polynomial identity formed
from nonnegative assumptions, positive multiples, squares, and addition.
All coefficient-solving and square extraction are untrusted proposals.
"""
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
def wire_poly(p):
    return [[list(e),portable(c)] for e,c in p.terms() if c]
def read_poly(q,rows,m):
    if type(rows)is not list:raise Invalid('sparse polynomial')
    terms={}
    for e,c in rows:
        if type(e)is not list or len(e)!=len(q.x) or any(type(i)is not int or i<0 for i in e):raise Invalid('monomial')
        key=tuple(e);m.pay('ordered_monomial',1+sum(e))
        if key in terms:raise Invalid('duplicate monomial')
        terms[key]=rat(c)
    return sp.Poly.from_dict(terms,q.x,domain='QQ')
def verify(q,vals,terms,m):
    w,val=point(q,vals,m);target,allowed=generators(q,w,m)
    # Replay uses no generator, linear solver, PSD or numerical proposer.
    if type(terms)is not list:raise Invalid('certificate sequence')
    acc=q.poly(0)
    for row in terms:
        m.pay('ordered_primitive')
        if type(row)is not dict:raise Invalid('certificate instruction')
        c=rat(row['weight'])
        if c<=0:raise Invalid('nonpositive weight')
        if row['kind']=='assumption':
            if set(row)!= {'kind','weight','guard','sign'} or type(row['guard'])is not int or type(row['sign'])is not int:raise Invalid('assumption instruction')
            key=row['guard'],row['sign']
            if key not in allowed:raise Invalid('foreign nonnegative assumption')
            p=allowed[key]
        elif row['kind']=='square':
            if set(row)!= {'kind','weight','poly'}:raise Invalid('square instruction')
            s=read_poly(q,row['poly'],m);m.pay('ordered_square_product',len(s.terms())**2)
            p=s*s
        else:raise Invalid('unknown ordered-ring instruction')
        acc+=c*p;m.pay('ordered_add',len(acc.terms())+1)
    m.pay('ordered_identity',len(acc.terms())+len(target.terms())+1)
    if acc!=target:raise Invalid('polynomial identity false')
    return portable(q.sign*val)
def square_row(s,c):
    return dict(kind='square',weight=portable(c),poly=wire_poly(s))
def squares(q,p,m):
    """Construct an explicit sum of positive scaled squares from an
    arbitrary polynomial where this elementary extraction succeeds.
    No PSD gate; the output is checked by the generic identity calculus."""
    z=q.poly(0);out=[]
    if p==z:return out
    # Even monomial positive terms are directly squareable for any degree.
    terms=p.terms()
    if all(c>0 and all(k%2==0 for k in e) for e,c in terms):
        for e,c in terms:
            m.pay('square_extract_monomial',1+sum(e))
            out.append(square_row(sp.Poly.from_dict({tuple(k//2 for k in e):1},q.x,domain='QQ'),c))
        return out
    # Exact rational completing squares uses polynomial coefficients rather
    # than a Hessian/PSD proof rule. Handles constant/linear remainder too.
    if p.total_degree()<=2:
        rest=p
        for i,x in enumerate(q.x):
            e=tuple(2 if j==i else 0 for j in range(len(q.x)));c=rest.coeff_monomial(e)
            m.pay('square_extract_coefficient',len(rest.terms())+1)
            if c<0:raise U.Unsupported('negative square coefficient')
            if not c:continue
            linear=sp.Poly.from_dict({tuple(k-(j==i) for j,k in enumerate(e0)):v for e0,v in rest.terms() if e0[i]==1},q.x,domain='QQ')
            l=q.poly(x+linear.as_expr()/(2*c));out.append(square_row(l,c));rest-=c*l*l
        if rest==z:return out
        if rest.total_degree()==0 and rest.as_expr()>0:return out+[square_row(q.poly(1),rest.as_expr())]
        raise U.Unsupported('unresolved signed residual polynomial')
    # Existing ring factorization as a proposal for a single exact square.
    m.pay('square_factor_proposal',1+len(p.terms())*p.total_degree())
    c,fs=sp.factor_list(p)
    if c>0 and all(n%2==0 for _,n in fs):
        s=q.poly(1)
        for f,n in fs:s*=f**(n//2)
        return [square_row(s,c)]
    raise U.Unsupported('no elementary square extraction')
def vertices(columns,b,m):
    """Generic linear-cone coefficient problem, independent of guard
    syntax, dimensions and objective; enumerate independent supports.
    Completeness here is only for finite rational conic representations."""
    if all(v==0 for v in b):yield ();return
    if not columns:return
    A=sp.Matrix.hstack(*(sp.Matrix(c) for c in columns));b=sp.Matrix(b)
    for n in range(1,min(A.rows,A.cols)+1):
        for indices in itertools.combinations(range(A.cols),n):
            m.pay('cone_linear_system',1+A.rows*n*n)
            C=A[:,list(indices)]
            try:y,free=C.gauss_jordan_solve(b)
            except ValueError:continue
            if free.rows or any(z.is_nonnegative is not True for z in y):continue
            yield tuple((i,z) for i,z in zip(indices,y) if z)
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
def synthesize(q,vals,plan,m):
    plan=validate_plan(plan);w,_=point(q,vals,m)
    target,all_guards=generators(q,w,m);rest=target
    if 'assumption' not in plan:
        return squares(q,rest,m)
    # Only nonnegative terms zero at the reference point can contribute
    # to a target that vanishes there. Drop others as a checked necessary
    # condition; no predefined constraint selection/derivative operator.
    zero=(0,)*len(q.x)
    sources=[(key,p) for key,p in all_guards.items() if p.coeff_monomial(zero)==0]
    mons=set(target.monoms())
    for _,p in sources:mons.update(p.monoms())
    # A square vanishing at the point cannot have a constant or linear
    # coefficient. Derive those missing coefficients from the generator
    # semantics; if square is absent all coefficients must be supplied.
    if 'square' in plan:mons={e for e in mons if sum(e)<2}
    mons=sorted(mons)
    b=[target.coeff_monomial(e) for e in mons]
    cols=[[p.coeff_monomial(e) for e in mons] for _,p in sources]
    for solution in vertices(cols,b,m):
        rest=target;out=[]
        for i,c in solution:
            (j,s),p=sources[i];rest-=c*p
            out.append(dict(kind='assumption',guard=j,sign=s,weight=portable(c)))
        try:
            if 'square' in plan:out.extend(squares(q,rest,m))
            elif rest!=q.poly(0):continue
        except U.Unsupported:continue
        return out
    raise U.Unsupported('coefficient obligation unsolved')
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
