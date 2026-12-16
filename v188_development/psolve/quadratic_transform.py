"""Synthesize exact quadratic bound certificates, including algebraic values.
The proposed active inequality yields a completed-square identity. The
checker proves positive definiteness, coefficient identity and feasibility
of the attaining witness. No numerical optimiser or sampled bound.
"""
from fractions import Fraction
from . import reasoning as R,residual_unified as U,program_kernel as K
import sympy as sp

class RealProgram:
    def __init__(self,d,m):
        self.m=m;t=R.decode(d['term']);self.kind=t.op
        if self.kind not in ('minimum','maximum'):raise U.Unsupported('not real optimization')
        q,dom,s,c=t.args;env=dict(d['parameters'])
        domains=dom.args if dom.op=='dom_tuples' else (dom,)
        if not all(z.op=='dom_reals' for z in domains):raise U.Unsupported('not rational real box')
        self.x=sp.symbols('v:'+str(len(domains)));self.sign=1 if self.kind=='maximum' else -1
        self.guards=[]
        for x,dd in zip(self.x,domains):
            a,b=[self.term(z,env) for z in dd.args]
            self.guards.extend([('le',a-x),('le',x-b)])
        env[q.args[0]]=self.x if dom.op=='dom_tuples' else self.x[0]
        self.f=self.sign*self.term(s,env)
        if self.poly(self.f).total_degree()>1:raise U.Unsupported('nonaffine objective')
        def guards(t):
            if t.op=='and':
                for a in t.args:guards(a)
            elif t.op in ('le','lt','eq','ne'):
                a,b=[self.term(z,env) for z in t.args];self.guards.append((t.op,a-b))
            elif t.op=='const' and type(t.args[0]) is bool:
                if not t.args[0]:self.guards.append(('le',sp.Integer(1)))
            else:raise U.Unsupported('nonconjunctive real predicate')
        guards(c)
    def term(self,t,env):
        self.m.pay('real_polynomial_node');o,a=t.op,t.args
        if o in ('var','param'):return env[a[0]]
        if o=='const' and type(a[0]) in (int,bool):return sp.Integer(a[0])
        if o=='index':
            u,j=[self.term(z,env) for z in a]
            if not isinstance(u,tuple) or not sp.sympify(j).is_Integer:raise U.Unsupported('dynamic real coordinate')
            return u[int(j)]
        vs=[self.term(z,env) for z in a]
        if o=='neg':return -vs[0]
        if o=='add':return vs[0]+vs[1]
        if o=='sub':return vs[0]-vs[1]
        if o=='mul':return vs[0]*vs[1]
        if o=='div' and sp.sympify(vs[1]).is_Rational and vs[1]!=0:return vs[0]/sp.Rational(vs[1])
        if o=='pow' and sp.sympify(vs[1]).is_Integer and vs[1]>=0:
            self.m.pay('real_polynomial_power',int(vs[1])+1);return vs[0]**vs[1]
        raise U.Unsupported('nonpolynomial real expression')
    def poly(self,f):
        try:p=sp.Poly(f,*self.x,domain='QQ')
        except sp.PolynomialError as ex:raise U.Unsupported('nonrational polynomial') from ex
        self.m.pay('real_coefficient',len(p.terms())+1);return p
    def certificate(self,i):
        if type(i)is not int or not 0<=i<len(self.guards):raise K.Invalid('invalid active constraint')
        op,g=self.guards[i];x=sp.Matrix(self.x);n=len(x);p=self.poly(g)
        if op not in ('le','eq') or p.total_degree()!=2:raise U.Unsupported('not quadratic upper constraint')
        Q=sp.hessian(g,self.x)/2;zero={v:0 for v in self.x}
        h=sp.Matrix([sp.diff(g,v).subs(zero) for v in self.x]);c=sp.Matrix([sp.diff(self.f,v) for v in self.x])
        self.m.pay('quadratic_matrix',n**3)
        # Sylvester's criterion is exact for this rational symmetric Q.
        if any(Q[:k,:k].det()<=0 for k in range(1,n+1)):raise U.Unsupported('nonpositive quadratic form')
        center=-Q.inv()*h/2;radius=-g.subs(dict(zip(x,center)))
        direction=Q.inv()*c;norm=(c.T*direction)[0]
        if radius<=0 or norm<=0:raise U.Unsupported('degenerate support')
        rad=sp.factor(radius/norm);t=sp.sqrt(rad);w=center+t*direction
        def enc(q):return str(sp.Rational(q))
        return dict(active=i,center=[enc(z) for z in center],direction=[enc(z) for z in direction],radicand=enc(rad)),w,Q,g,t
    def verify(self,proof):
        # No untrusted parsing: rebuild all rational values from source.
        ident,w,Q,g,t=self.certificate(proof['active'])
        if proof!=ident:raise K.Invalid('quadratic program mismatch')
        sub=dict(zip(self.x,w));fstar=sp.simplify(self.f.subs(sub));x=sp.Matrix(self.x);lam=1/(2*t)
        for op,p in self.guards:
            self.m.pay('algebraic_guard');v=sp.simplify(p.subs(sub))
            ok={'le':v.is_nonpositive,'lt':v.is_negative,'eq':v.is_zero,'ne':v.is_nonzero}[op]
            if ok is not True:raise U.Unsupported('unproved attaining point')
        identity=sp.Poly(sp.expand(fstar-self.f+lam*g-lam*((x-w).T*Q*(x-w))[0]),*self.x)
        self.m.pay('identity_coefficient',len(identity.terms()))
        if not all(sp.simplify(a)==0 for a in identity.coeffs()):raise K.Invalid('invalid completed-square identity')
        v=sp.simplify(self.sign*fstar)
        if v.is_Rational:return int(v) if v.q==1 else Fraction(int(v.p),int(v.q))
        if v.is_real is True and v.is_algebraic is True:return str(v)
        raise U.Unsupported('nonalgebraic optimum')
    def search(self):
        for i in range(len(self.guards)):
            try:
                proof,*_=self.certificate(i);v=self.verify(proof);return v,proof
            except U.Unsupported:continue
        raise U.Unsupported('no verified quadratic bound program')
