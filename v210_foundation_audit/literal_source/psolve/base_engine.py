"""Zero-mathematics structural B boundary: no supplied arithmetic or solver proof operations."""
from . import base_objects as B,mission as M,reasoning as R,residual_unified as U,program_kernel as K
Invalid=K.Invalid
REJECT=(Invalid,U.Unsupported,ValueError,TypeError,KeyError,IndexError,ArithmeticError,RecursionError)
def req(a,o,*xs):return a.call('task/'+o,*xs)
def proof(a,t,o,*xs):return a.call('proof',t,a.call('proof/'+o,*xs))
# Exact same problem-to-object encoding as V208. No denotational evaluation.
def declare(a,vs):return a.datum(tuple(sorted(vs)))


def freeze_params(a,t,ps):
    if t.op=='term/param':
        if len(t.args)!=1 or t.args[0].atom not in ps:raise Invalid('parameter binding')
        return a.call('term/const',a.datum(ps[t.args[0].atom]))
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


class Checker:
    """Only the inherited structural proof wrappers, not a mathematical axiom."""
    def __init__(self,a,m,already=None):
        self.a=a;self.m=m;self.cache={};self.active=set();self.denied={}
    def check(self,t,w):
        from . import semantic as S
        a=self.a;m=self.m;m.pay('B_verify')
        t0,b=B.need(w,'proof',2)
        if t is not t0:raise Invalid('foreign proof task')
        if w in self.cache:
            t0,v=self.cache[w]
            if t is not t0:raise Invalid('foreign memo proof')
            return v
        if w in self.active:raise Invalid('circular structural proof')
        self.active.add(w)
        try:
            # These are proof binding and delegation, not mathematical evaluation.
            if b.op=='proof/name':
                claim,=B.need(t,'task/name',1);p,=B.need(b,b.op,1)
                obligation,expected=B.need(claim,'claim',2)
                if self.check(obligation,p) is not expected:raise Invalid('name claim does not hold')
                out=a.call('definition/checked',claim)
            elif b.op=='proof/subtask':
                child,=B.need(t,'task/subtask',1);p,=B.need(b,b.op,1)
                out=self.check(child,p)
            elif b.op=='proof/recursive-evaluate':
                child,=B.need(b,b.op,1);out=self.check(req(a,'attained-extremum',t),child)
            elif b.op=='proof/recursive-attained':
                root,=B.need(t,'task/attained-extremum',1);child,=B.need(b,b.op,1)
                ct,_=B.need(child,'proof',2);r,_=B.need(ct,'task/nonnegative',2)
                if r is not root:raise Invalid('foreign attainment obligation')
                out=self.check(ct,child)
            elif b.op=='proof/semantic-root':
                child,=B.need(b,b.op,1)
                out=self.check(S.root(a,t),child)
                if type(a.value(out)) not in (bool,int,S.F):raise Invalid('not exact scalar root')
            elif b.op=='proof/semantic-leaf':
                if b.args:raise Invalid('leaf payload')
                x,e=B.need(t,'task/semantic',2)
                out=a.datum(S.scalar(a,x,a.value(e),m))
            elif b.op=='proof/semantic-step':
                p,q=B.need(b,b.op,2)
                def children(tasks,proofs):
                    if proofs.kind!='tuple' or len(tasks.args)!=len(proofs.args):raise Invalid('incomplete child cover')
                    return a.seq(*(self.check(k,v) for k,v in zip(tasks.args,proofs.args)))
                f=children(S.prepare(a,t),p)
                z=children(S.complete(a,t,f,m),q)
                out=a.datum(S.finish(a,t,f,z,m))
            else:
                self.denied[b.op]=self.denied.get(b.op,0)+1
                raise U.Unsupported('mathematical proof operation removed: '+str(b.op))
            self.cache[w]=(t,out);return out
        finally:self.active.remove(w)
