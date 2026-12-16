"""Affine restriction composed with a quadratic support identity.

An active set is a proposed *program*, not a trusted classification:
restrict to its rational affine chart, solve the reduced support problem,
then check the complete original polynomial identity and nonnegative
dual weights. No numerical KKT assumptions or unchecked optima.
"""
import itertools
from fractions import Fraction
from . import quadratic_transform as Q,residual_unified as U,program_kernel as K
import sympy as sp

class Chart(Q.RealProgram):
    def construct(self,quadratic,linear):
        n=len(self.x);x=sp.Matrix(self.x);zero={v:0 for v in self.x}
        if type(quadratic)is not int or not 0<=quadratic<len(self.guards):raise K.Invalid('quadratic index')
        if len(set(linear))!=len(linear) or len(linear)>=n:raise K.Invalid('affine chart rank')
        op,g=self.guards[quadratic]
        if op not in ('le','eq') or self.poly(g).total_degree()!=2:raise U.Unsupported('quadratic upper guard')
        H=sp.hessian(g,self.x)/2;h=sp.Matrix([sp.diff(g,v).subs(zero) for v in self.x]);c=sp.Matrix([sp.diff(self.f,v) for v in self.x])
        self.m.pay('affine_chart_matrix',n**3+len(linear)**3)
        if any(H[:k,:k].det()<=0 for k in range(1,n+1)):raise U.Unsupported('nonpositive quadratic')
        Qinv=H.inv();center=-Qinv*h/2;direction=Qinv*c;gs=[]
        for i in linear:
            if type(i)is not int or not 0<=i<len(self.guards) or i==quadratic:raise K.Invalid('linear index')
            o,p=self.guards[i]
            if o not in ('le','eq') or self.poly(p).total_degree()!=1:raise U.Unsupported('not affine equality candidate')
            gs.append(p)
        if gs:
            A=sp.Matrix([[sp.diff(f,v) for v in self.x] for f in gs]);b=sp.Matrix([-f.subs(zero) for f in gs])
            B=A*Qinv*A.T
            if B.det()==0:raise U.Unsupported('dependent affine chart')
            J=Qinv*A.T*B.inv();center=center+J*(b-A*center);direction=direction-J*A*direction
        else:A=sp.zeros(0,n)
        radius=sp.simplify(-g.subs(dict(zip(x,center))));norm=sp.simplify((c.T*direction)[0])
        if radius<=0 or norm<=0:raise U.Unsupported('degenerate restricted support')
        rad=sp.factor(radius/norm);t=sp.sqrt(rad);w=center+t*direction;lam=1/(2*t)
        sub=dict(zip(x,w));grad=sp.Matrix([sp.diff(g,v).subs(sub) for v in x])
        mus=(A*A.T).inv()*A*(c-lam*grad) if gs else sp.zeros(0,1)
        # Exact certificate data contains rational chart coefficients;
        # algebraic dual multipliers rebuilt without parsing user strings.
        proof=dict(quadratic=quadratic,linear=list(linear),center=[str(sp.Rational(q)) for q in center],direction=[str(sp.Rational(q)) for q in direction],radicand=str(sp.Rational(rad)))
        return proof,w,lam,mus,H,g,gs
    def verify_chart(self,p):
        proof,w,lam,mus,H,g,gs=self.construct(p['quadratic'],p['linear'])
        if proof!=p:raise K.Invalid('affine chart mismatch')
        x=sp.Matrix(self.x);sub=dict(zip(x,w));fstar=sp.simplify(self.f.subs(sub))
        for i,mu in zip(proof['linear'],mus):
            if self.guards[i][0]=='le' and sp.simplify(mu).is_nonnegative is not True:raise U.Unsupported('negative affine dual')
        if sp.simplify(lam).is_nonnegative is not True:raise K.Invalid('negative quadratic dual')
        for o,p0 in self.guards:
            self.m.pay('chart_witness_guard');z=sp.simplify(p0.subs(sub))
            if {'le':z.is_nonpositive,'lt':z.is_negative,'eq':z.is_zero,'ne':z.is_nonzero}[o] is not True:raise U.Unsupported('unproved witness')
        identity=sp.Poly(sp.expand(fstar-self.f+lam*g+sum(mu*h for mu,h in zip(mus,gs))-lam*((x-w).T*H*(x-w))[0]),*self.x)
        self.m.pay('chart_identity',len(identity.terms()))
        if not all(sp.simplify(a)==0 for a in identity.coeffs()):raise K.Invalid('chart identity')
        v=sp.simplify(self.sign*fstar)
        if v.is_Rational:return int(v) if v.q==1 else Fraction(int(v.p),int(v.q))
        if v.is_real is True and v.is_algebraic is True:return str(v)
        raise U.Unsupported('nonalgebraic chart result')
    def search_chart(self):
        qs=[];ls=[]
        for i,(o,g) in enumerate(self.guards):
            if o not in ('le','eq'):continue
            d=self.poly(g).total_degree()
            if d==2:qs.append(i)
            elif d==1:ls.append(i)
        # Empty active-set candidate is included. Only exact validation
        # decides which candidate is accepted, never a numerical estimate.
        for k in range(min(len(self.x)-1,len(ls))+1):
            for active in itertools.combinations(ls,k):
                for q in qs:
                    self.m.pay('chart_candidate')
                    try:
                        p,*_=self.construct(q,active);return self.verify_chart(p),p
                    except U.Unsupported:continue
        raise U.Unsupported('no certified affine chart')
