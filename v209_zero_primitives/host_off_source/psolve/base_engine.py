from fractions import Fraction as F
from . import base_objects as B,base_ring as P,mission as M,reasoning as R,residual_unified as U,program_kernel as K
Invalid=K.Invalid
REJECT=(Invalid,U.Unsupported,ValueError,TypeError,KeyError,IndexError,ArithmeticError,RecursionError)
def req(a,o,*xs):return a.call('task/'+o,*xs)


def proof(a,t,o,*xs):return a.call('proof',t,a.call('proof/'+o,*xs))


def declare(a,vs):return a.datum(tuple(sorted(vs)))


def freeze_params(a,t,ps):
    if t.op=='term/param':
        if len(t.args)!=1 or t.args[0].atom not in ps:raise Invalid('parameter binding')
        return P.const(a,ps[t.args[0].atom]) if type(ps[t.args[0].atom]) in (int,F) else a.call('term/const',a.datum(ps[t.args[0].atom]))
    if t.op=='term/const' or t.op=='term/var':return t
    if t.kind!='apply' or not t.op.startswith('term/'):raise Invalid('term representation')
    return a.call(t.op,*(freeze_params(a,x,ps) for x in t.args))


def mission_task(a,d):
    d=M.normalize(d)
    if d['kind']=='construct':return req(a,'construct',a.datum(d))
    return req(a,'evaluate',a.term(R.decode(d['term'])),a.datum(d['parameters']))


def mission(a,t):
    if t.op=='task/construct':return M.normalize(a.value(B.need(t,t.op,1)[0]))
    x,p=B.need(t,'task/evaluate',2)
    return M.normalize(dict(schema=M.SCHEMA,kind='evaluate',parameters=a.value(p),term=R.encode(a.to_term(x))))


def total_parts(a,t,scope,m):
    x,dom,body,guard=B.need(t,'term/total',4)
    s=B.need(x,'term/var',1)[0]
    if s.kind!='atom' or type(s.atom) is not str or s.atom in scope:raise Invalid('binder scope')
    l,h=B.need(dom,'term/dom_integers',2)
    if B.need(guard,'term/const',1)[0].atom is not True:raise Invalid('nontrivial sum guard')
    l,h=(P.numeric(P.polynomial(z,scope,m)) for z in (l,h))
    if type(l) is not int or type(h) is not int:raise Invalid('noninteger or open bounds')
    return s.atom,l,h,body


def family(a,p,x,m):
    coefficients=P.coefficients(p,x)
    # Canonical variables are local to the defining relation. The
    # coefficient holes abstract *all* numeric bindings and outer variables.
    v='_index';cs={};terms={}
    for k,c in sorted(coefficients.items()):
        name='_coef'+str(k);cs[name]=P.render(a,c)
        terms[tuple(sorted((name,)+(v,)*k))]=F(1)
    f=P.render(a,terms);s=declare(a,(*cs,v))
    return req(a,'potential',f,a.atom(v),s),cs


def potential_parts(a,t):
    f,x,s=B.need(t,'task/potential',3);vs=P.scope(a,s)
    if x.kind!='atom' or type(x.atom) is not str or x.atom not in vs:raise Invalid('potential variable')
    return f,x.atom,s,vs


def name_task(a,f,g,x,s):return req(a,'name',a.call('claim',req(a,'equal',P.diff(a,g,x),f,s),a.atom(True)))


def value_of_name(a,q):
    f,g,x,s=B.need(q,'definition/potential',4);return g


def bound_result(a,g,coeffs,x,lo,hi,scope,m):
    u=P.substitute(a,g,{**coeffs,x:P.const(a,hi+1)})
    v=P.substitute(a,g,{**coeffs,x:P.const(a,lo)})
    return P.render(a,P.polynomial(P.expr(a,'sub',u,v),scope,m))

class Checker:
    def __init__(self,a,m,already=None):
        self.a=a;self.m=m;self.cache={};self.already=already if already is not None else {}
    def check(self,t,w):
        a=self.a;m=self.m;m.pay('B_verify')
        if w in self.cache:
            t0,v=self.cache[w]
            if t is not t0:raise Invalid('foreign memo proof')
            return v
        t0,b=B.need(w,'proof',2)
        if t is not t0:raise Invalid('foreign proof task')
        r=b.op;z=b.args
        if r=='proof/equal-ring':
            if z:raise Invalid('ring proof payload')
            l,h,s=B.need(t,'task/equal',3);vs=P.scope(a,s)
            if P.polynomial(l,vs,m)!=P.polynomial(h,vs,m):raise Invalid('polynomial equality false')
            out=a.atom(True)
        elif r=='proof/name':
            claim,=B.need(t,'task/name',1);p,=B.need(b,r,1)
            obligation,expected=B.need(claim,'claim',2)
            if self.check(obligation,p) is not expected:raise Invalid('name claim does not hold')
            out=a.call('definition/checked',claim)
        elif r=='proof/subtask':
            child,=B.need(t,'task/subtask',1);p,=B.need(b,r,1)
            out=self.check(child,p)
        elif r=='proof/potential':
            f,x,s,vs=potential_parts(a,t);g,p,deps=B.need(b,r,3)
            if deps.kind!='tuple':raise Invalid('potential dependencies')
            if deps.args:
                cs=P.coefficients(P.polynomial(f,vs,m),x);combined={}
                if len(cs)!=len(deps.args):raise Invalid('wrong constituent count')
                for (d,c),subproof in zip(sorted(cs.items()),deps.args):
                    mono=P.render(a,{(x,)*d:F(1)})
                    subt=req(a,'potential',mono,a.atom(x),declare(a,{x}))
                    subg=value_of_name(a,self.check(subt,subproof))
                    combined=P.add(combined,P.mul(c,P.polynomial(subg,{x},m),m),m)
                if combined!=P.polynomial(g,vs,m):raise Invalid('foreign combination')
            self.check(name_task(a,f,g,x,s),p)
            out=a.call('definition/potential',f,g,a.atom(x),s)
        elif r=='proof/ring-normal':
            x,s=B.need(t,'task/reduce',2);y,=B.need(b,r,1);vs=P.scope(a,s)
            if P.polynomial(x,vs,m)!=P.polynomial(y,vs,m):raise Invalid('ring normalization')
            out=y
        elif r=='proof/compose':
            x,s=B.need(t,'task/reduce',2);y,ps=B.need(b,r,2);vs=P.scope(a,s)
            if x.op not in ('term/add','term/sub','term/mul','term/div','term/pow','term/neg') or ps.kind!='tuple' or len(ps.args)!=len(x.args):raise Invalid('composition shape')
            xs=[self.check(req(a,'reduce',v,s),p) for v,p in zip(x.args,ps.args)]
            if P.polynomial(a.call(x.op,*xs),vs,m)!=P.polynomial(y,vs,m):raise Invalid('composition result')
            out=y
        elif r=='proof/empty-total':
            x,s=B.need(t,'task/reduce',2);vs=P.scope(a,s);_,lo,hi,_=total_parts(a,x,vs,m)
            if z or hi>=lo:raise Invalid('not empty')
            out=P.const(a,0)
        elif r=='proof/telescope':
            x,s=B.need(t,'task/reduce',2);vs=P.scope(a,s);v,lo,hi,body=total_parts(a,x,vs,m)
            if hi<lo:raise Invalid('empty telescope')
            y,p,q=B.need(b,r,3)
            b0=self.check(req(a,'reduce',body,declare(a,vs|{v})),p)
            family_task,cs=family(a,P.polynomial(b0,vs|{v},m),v,m)
            g=value_of_name(a,self.check(family_task,q))
            expected=bound_result(a,g,cs,'_index',lo,hi,vs,m)
            if P.polynomial(y,vs,m)!=P.polynomial(expected,vs,m):raise Invalid('telescoping answer')
            out=y
        elif r=='proof/evaluate':
            x,env=B.need(t,'task/evaluate',2);p,=B.need(b,r,1)
            y=self.check(req(a,'reduce',freeze_params(a,x,a.value(env)),declare(a,())),p)
            out=a.atom(P.numeric(P.polynomial(y,frozenset(),m)))
        else:raise Invalid('unknown B proof rule')
        self.cache[w]=(t,out);return out

