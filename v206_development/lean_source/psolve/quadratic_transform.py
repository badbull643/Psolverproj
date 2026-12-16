import sympy as sp
from . import residual_unified as U
class RealProgram:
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

