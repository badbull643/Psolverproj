"""V203 exact verifier retained separately from deleted native constructors.
V202 fixed extraction and flat ordered proof construction are absent.
V192 B ring equality is the exact algebra authority; V191 shared agenda
retained. Numeric witness/literal lowering are still native backends.
"""
import argparse,collections,time
from . import (base_engine as B,base_objects as O,base_ring as P,partition_engine as Parent,
 strategy_engine as S,discovery_engine as D,recursive_polynomial as G,square_objects as X,
 capability_learning as L,mission as M,mission_engine as E,reasoning as R,residual_unified as U)
Invalid=B.Invalid
def attainment(a,t):return B.req(a,'attained-extremum',t)
def inequality(a,t,p):return B.req(a,'nonnegative',t,a.datum(p))
def plan_obj(a,plan):return a.call('definition/cone-plan',a.datum(plan),a.atom(G.plan_name(plan)))
def plan_value(a,node):
    p,n=O.need(node,'definition/cone-plan',2);p=G.validate_plan(a.value(p))
    if n.atom!=G.plan_name(p):raise Invalid('plan name')
    return p
class Checker(Parent.Checker):
    def check(self,t,w):
        if w in self.cache:return super().check(t,w)
        a=self.a;m=self.m;t0,b=O.need(w,'proof',2)
        if t0 is not t:raise Invalid('foreign recursive proof')
        op=b.op
        if op=='proof/nonnegative-linear':
            weights,=O.need(b,op,1);out=X.verify_fit(a,t,a.value(weights),m)
        elif op=='proof/square-leading':
            p,s=O.need(t,'task/square-leading',2)
            if b.args:raise Invalid('leading proof payload')
            out=a.atom(X.leading_ok(X.ring(a,p,s,m),X.variables(a,s),m))
        elif op=='proof/square-zero':
            p,s=O.need(t,'task/square-decompose',2)
            if b.args or X.ring(a,p,s,m):raise Invalid('nonzero square leaf')
            out=a.atom(True)
        elif op=='proof/square-step':
            p,s=O.need(t,'task/square-decompose',2)
            child,eq=O.need(b,op,2)
            ct,_=O.need(child,'proof',2);rest,cs=O.need(ct,'task/square-decompose',2)
            et,_=O.need(eq,'proof',2);lhs,rhs,es=O.need(et,'task/equal',3)
            if lhs is not p or cs is not s or es is not s:raise Invalid('foreign square premise')
            term,rr=O.need(rhs,'term/add',2);c,power=O.need(term,'term/mul',2);sq,ex=O.need(power,'term/pow',2)
            if rr is not rest or ex is not P.const(a,2):raise Invalid('square identity shape')
            c0=P.numeric(P.polynomial(c,frozenset(),m))
            if type(c0) not in (int,X.F) or c0<=0:raise Invalid('square weight')
            pp=X.ring(a,p,s,m);rp=X.ring(a,rest,s,m);vs=X.variables(a,s)
            if not pp or (rp and X.key(X.leading(rp,vs,m),vs)>=X.key(X.leading(pp,vs,m),vs)):
                raise Invalid('non-descending residual')
            if self.check(et,eq) is not a.atom(True) or self.check(ct,child) is not a.atom(True):raise Invalid('unproved square premise')
            out=a.atom(True)
        elif op=='proof/recursive-cone':
            root,point=O.need(t,'task/nonnegative',2);po,fit,child=O.need(b,op,3)
            plan=plan_value(a,po);ctx=X.context(a,root,point,m)
            _,scope,_,_,cols,rhs=X.coefficient_data(a,ctx,plan,m)
            ft,_=O.need(fit,'proof',2);_,_,ids= X.fit_data(a,ft)
            if ft is not X.fit_task(a,cols,rhs,ids):raise Invalid('foreign coefficient obligation')
            weights=a.value(self.check(ft,fit))
            residual,s,_=X.residual(a,ctx,plan,ids,weights,m)
            if s is not scope:raise Invalid('foreign scope')
            if 'square' not in plan and X.ring(a,residual,s,m):raise Invalid('unexpected square residual')
            if self.check(X.square_task(a,residual,s),child) is not a.atom(True):raise Invalid('unproved residual')
            out=ctx.args[-1]
        elif op=='proof/recursive-attained':
            root,=O.need(t,'task/attained-extremum',1);child,=O.need(b,op,1)
            ct,_=O.need(child,'proof',2);r,_=O.need(ct,'task/nonnegative',2)
            if r is not root:raise Invalid('foreign attainment obligation')
            out=self.check(ct,child)
        elif op=='proof/recursive-evaluate':
            child,=O.need(b,op,1);out=self.check(attainment(a,t),child)
        else:return super().check(t,w)
        m.pay('B_recursive_check');self.cache[w]=(t,out);return out
