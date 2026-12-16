"""Convex support through affine differences of active quadratics.
A proposed equality of two quadratic boundaries is only used to
construct the witness. Replay checks nonnegative multipliers of the
ORIGINAL inequalities, so the equality is never assumed on the full
feasible set.
"""
import itertools
import sympy as sp
from . import affine_chart as A,residual_unified as U,program_kernel as K

class Multi(A.Chart):
    def reduced(self,base,others):
        n=len(self.guards)
        if type(base)is not int or not 0<=base<n or not others or len(set(others))!=len(others):raise K.Invalid('multi-chart indices')
        op,g=self.guards[base]
        if op!='le' or self.poly(g).total_degree()!=2:raise U.Unsupported('nonconvex chart base')
        ds=[]
        for k in others:
            self.m.pay('quadratic_difference')
            if type(k)is not int or not 0<=k<n or k==base:raise K.Invalid('foreign quadratic index')
            o,h=self.guards[k]
            if o!='le' or self.poly(h).total_degree()!=2:raise U.Unsupported('not quadratic inequality')
            f=sp.expand(h-g)
            if self.poly(f).total_degree()!=1:raise U.Unsupported('difference not affine')
            ds.append(('eq',f))
        return ds
    def check(self,proof):
        base=proof['base'];others=proof['others'];p=proof['chart'];n=len(self.guards);ds=self.reduced(base,others)
        derived=list(range(n,n+len(ds)))
        if p['quadratic']!=base or not set(derived)<=set(p['linear']):raise K.Invalid('missing difference chart')
        old=self.guards;self.guards=old+ds
        try:
            q,w,lam,mus,*_=self.construct(base,p['linear'])
            if q!=p:raise K.Invalid('chart construction mismatch')
            weights=[mus[p['linear'].index(k)] for k in derived]
            if any(sp.simplify(z).is_nonnegative is not True for z in weights) or sp.simplify(lam-sum(weights)).is_nonnegative is not True:
                raise U.Unsupported('unproved original quadratic dual')
            return self.verify_chart(p)
        finally:self.guards=old
    def search(self):
        qs=[];ls=[]
        for i,(o,g) in enumerate(self.guards):
            if o=='le' and self.poly(g).total_degree()==2:qs.append(i)
            if o in ('le','eq') and self.poly(g).total_degree()==1:ls.append(i)
        n=len(self.guards)
        for base in qs:
            compatible=[]
            for k in qs:
                if k==base:continue
                try:self.reduced(base,[k]);compatible.append(k)
                except U.Unsupported:pass
            for z in range(1,min(len(self.x)-1,len(compatible))+1):
                for others in itertools.combinations(compatible,z):
                    ds=self.reduced(base,list(others))
                    for k in range(min(len(self.x)-1-z,len(ls))+1):
                        for linear in itertools.combinations(ls,k):
                            self.m.pay('multi_chart_candidate')
                            old=self.guards;self.guards=old+ds
                            try:p,*_=self.construct(base,[*linear,*range(n,n+z)])
                            except U.Unsupported:continue
                            finally:self.guards=old
                            proof={'base':base,'others':list(others),'chart':p}
                            try:return self.check(proof),proof
                            except U.Unsupported:continue
        raise U.Unsupported('no checked multiple-quadratic chart')
