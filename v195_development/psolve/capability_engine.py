"""V195: partially bound B capability contracts and retained fibre offers.
The mathematical instruction is V189's existing proof interpreter.
The scheduler and contracts are proposal data, not proof authority.
"""
import argparse,collections,heapq,itertools,math,time
from greenlet import greenlet,getcurrent
from . import (base_objects as O,base_engine as B,strategy_engine as S,
               obligation_engine as V,agenda_engine as A,denotation as N,
               proof_ir as I,mission as M,mission_engine as E,residual_unified as U,
               reasoning as R)
Invalid=B.Invalid

def hole(a,name,sort):return a.call('contract/hole',a.atom(name),a.symbol(sort))
def contract(a):
    t=hole(a,'goal','evaluation');s=hole(a,'slot','coordinate')
    return a.call('contract',a.symbol('fibre'),t,B.req(a,'fibre',t,s))
def is_hole(x):return x.op=='contract/hole'
def accepts(x,sort):
    if is_hole(x):return x.args[1].atom==sort
    if sort=='evaluation':return x.op=='task/evaluate' and len(x.args)==2
    if sort=='coordinate':return x.kind=='atom' and type(x.atom)is int and x.atom>=0
    return False

def unify(p,q,bindings,m):
    """V130 branch-local sorted unification, adapted to interned B objects.
    Whole task sort replaces old arithmetic-only meta sort; no proof effect."""
    b=dict(bindings)
    def resolve(z):
        while is_hole(z) and z in b:z=b[z]
        return z
    def occurs(x,z):
        m.pay('contract_occurs')
        z=resolve(z)
        return x is z or any(occurs(x,c) for c in z.children)
    def match(x,y):
        m.pay('contract_match');x,y=resolve(x),resolve(y)
        if x is y:return True
        if is_hole(x) or is_hole(y):
            if not is_hole(x):x,y=y,x
            if not accepts(y,x.args[1].atom) or occurs(x,y):return False
            b[x]=y;return True
        return x.kind==y.kind and type(x.atom)is type(y.atom) and x.atom==y.atom and len(x.children)==len(y.children) and all(match(c,d) for c,d in zip(x.children,y.children))
    return b if match(p,q) else None

def instantiate(a,p,b):
    a.pay('contract_instantiate')
    if is_hole(p):return instantiate(a,b[p],b) if p in b else p
    if not p.children:return p
    return a.make(p.kind,tuple(instantiate(a,c,b) for c in p.children),p.atom)

def offers(a,t,m,c):
    name,out,premise=O.need(c,'contract',3)
    subst=unify(out,t,{},m)
    if subst is None:return
    partial=instantiate(a,premise,subst)
    # V189's actual lowering determines possible coordinate bindings.
    g=N.Goal.lower(B.mission(a,t),m)
    for v in g.live:
        d=g.e.slots[v]
        if g.weights or not isinstance(d,range) or d.step!=1 or len(d)<=1:continue
        need=B.req(a,'fibre',t,a.atom(v))
        b=unify(partial,need,subst,m)
        if b is None:continue
        if instantiate(a,premise,b) is not need:raise Invalid('inconsistent instantiation')
        # Prior, not a gate/answer: estimated outer rows; V190 used the
        # same carrier statistic. Constant scales retained scheduling.
        outer=math.prod(len(g.e.slots[u]) for u in g.live if u!=v)
        yield a.call('offer',c,t,need),max(1,outer)*64

class Checker(V.Checker):
    def check(self,t,w):
        a=self.a;m=self.m
        if w in self.cache:return super().check(t,w)
        t0,b=O.need(w,'proof',2)
        if t0 is not t:raise Invalid('foreign capability proof')
        if b.op=='proof/fibre':
            q,s=O.need(t,'task/fibre',2)
            if b.args or not accepts(s,'coordinate'):raise Invalid('fibre parameter')
            d=B.mission(a,q)
            value,_=I.Interpreter(m).closed(R.decode(d['term']),d['parameters'],
                         {'op':'lower','body':{'op':'fibre','slot':s.atom}})
            out=a.datum(value)
        elif b.op=='proof/fibre-evaluate':
            offer,p=O.need(b,b.op,2);c,q,need=O.need(offer,'offer',3)
            if c is not contract(a) or q is not t:raise Invalid('foreign contract or output')
            _,out_pattern,prem_pattern=c.args
            sub=unify(out_pattern,t,{},m)
            sub=unify(prem_pattern,need,sub,m) if sub is not None else None
            if sub is None or instantiate(a,prem_pattern,sub) is not need:raise Invalid('foreign premise')
            out=self.check(need,p)
        else:return super().check(t,w)
        self.cache[w]=(t,out);return out

class Meter(A.PlainMeter):
    """Same ledger as B, with V190 cooperative metered suspension."""
    portfolio=None
    def pay(self,k,n=1):
        p=self.portfolio
        if p is not None and getcurrent() is not p.parent:
            if self.paid>=p.end:p.parent.switch(('yield',))
        super().pay(k,n)

class Portfolio(A.Agenda):
    """Uses V190 Job/Node, queue, priority/events and greenlet continuations.
    One arena and one B meter. Only one refinement worklet may enter the
    synchronous old B subtask dispatcher; fibre worklets check exact premises
    directly, with no nested legacy meter/monkeypatch and no cold solver.
    """
    def __init__(self,en,t,mode):
        self.en=en;self.t=t;self.mode=mode
        m=en.m
        super().__init__(None,m.cap,m.deadline,quantum=1024)
        self.node=A.Node(0,'B',t,t,True);self.seen=set();self.errors=collections.Counter()
    def add(self,o,estimate,rp=None):
        a=self.en.a;q=o.args[1];need=o.args[2]
        key=(q,need)
        if key in self.seen:return
        self.seen.add(key)
        def fire():
            w=B.proof(a,q,'fibre-evaluate',o,B.proof(a,need,'fibre'))
            if rp is not None:w=B.proof(a,self.t,'refined-evaluate',rp,w)
            self.en.checker.check(self.t,w)
            return w
        self.job(self.node,'transported-fibre' if rp is not None else 'original-fibre',None,self.priority(estimate),fire)
    def expand(self,q,rp=None):
        a=self.en.a;m=self.en.m
        for c in self.en.contracts:
            for o,cost in offers(a,q,m,c):
                self.en.record('partially-bound-offer',o)
                self.add(o,cost,rp)
    def refine(self):
        en=self.en;a=en.a;x,env=O.need(self.t,'task/evaluate',2);x=B.freeze_params(a,x,a.value(env))
        y,rp=en.subtask(V.refinement(a,x))
        en.record('checked-refinement',rp)
        self.expand(V.evaluation(a,y),rp)
    def work(self,j):
        try:return ('done',j.fn())
        except (U.Stop,*B.REJECT) as e:return ('error',str(e)[:200])
    def run_b(self):
        en=self.en;m=en.m;cap=m.cap;result=None
        # Explicit protective reservation for old inherited capabilities.
        # Within this allocation there is no original/refined sub-budget.
        m.cap=m.paid+max(1,2*(cap-m.paid)//3)
        self.cap=m.cap;self.paid=m.paid
        m.portfolio=self
        try:
            try:self.expand(self.t)
            except (U.Stop,*B.REJECT) as ex:self.errors['original expansion: '+str(ex)]+=1
            if self.mode!='original-only':
                self.job(self.node,'refinement',None,0,self.refine)
            while self.queue and m.paid<m.cap and time.monotonic()<m.deadline:
                _,_,j=heapq.heappop(self.queue);self.current=j;before=m.paid
                self.end=m.cap if self.mode=='serial' else before+self.quantum
                if j.gr is None:
                    j.gr=greenlet(lambda _:self.work(j),parent=self.parent);self.event('started',j)
                else:self.event('resumed',j)
                msg=j.gr.switch(None);self.paid=m.paid;j.spent+=m.paid-before
                j.v+=max(1,m.paid-before)/8
                if msg[0]=='yield':
                    self.event('suspended',j);self.push(j);continue
                j.status='done';self.node.jobs.discard(j)
                if msg[0]=='error':
                    self.errors[j.rule+': '+msg[1]]+=1;self.event('failed_candidate',j,reason=msg[1]);continue
                self.event('completed_candidate',j)
                if msg[1] is not None:
                    result=msg[1];self.event('accepted_program',j);break
        finally:
            m.portfolio=None;m.cap=cap
            for j in list(self.node.jobs):self.cancel(j)
            en.portfolios.append(dict(stats=dict(self.stats),errors=dict(self.errors),trace=self.trace,mode=self.mode))
        if result is None:raise U.Unsupported('B capability agenda exhausted')
        return result

class Engine(V.Engine):
    def __init__(self,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),strategies=(),mode='retained'):
        super().__init__(cap,seconds,catalogue,legacy_library,library,strategies,'guided')
        # Replace meter before any task is created, keeping charged setup.
        old=self.m;self.m=Meter(old.cap,old.deadline);self.m.paid=old.paid;self.m.count.update(old.count)
        self.a.m=self.m;self.checker=Checker(self.a,self.m,self.already)
        self.portfolios=[];self.mode195=mode;self.contracts=[contract(self.a)]
    def eval_reduce(self,t):
        try:return S.Engine.eval_reduce(self,t)
        except B.REJECT as ex:
            if self.refinement_depth:raise
            try:return Portfolio(self,t,self.mode195).run_b()
            except B.REJECT:
                # Existing V194 fallback retains non-fibre child methods;
                # it is not yet part of the retained agenda.
                if self.mode195=='original-only':raise
                return self.try_refinement(t,str(ex)[:250])

def solve(d,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),strategies=(),mode='retained'):
    start=time.monotonic();d=M.normalize(d);en=None
    r=dict(status='unresolved',verified=False,chosen='capability',task_digest=M.digest(d),mode=mode)
    try:
        en=Engine(cap,seconds,catalogue,legacy_library,library,strategies,mode);t=B.mission_task(en.a,d)
        v,w=en.solve(t);cert=en.a.pack(w);answer=E.norm(en.a.value(v))
        r.update(status=en.history[-1]['status'] if d['kind']=='construct' else 'certified_exact',verified=True,answer=answer,certificate=cert)
    except (U.Stop,*B.REJECT) as ex:r['reason']=str(ex)
    if en is not None:
        try:r['evidence']=en.a.pack(en.a.seq(*en.evidence))
        except U.Stop:r['evidence_export_exhausted']=True
        r.update(total_paid=en.m.paid,elapsed=time.monotonic()-start,B_stats=dict(en.stats),B_trace=en.trace,B_nodes=len(en.a.rows),inherited=en.history,work=dict(en.m.count),portfolios=en.portfolios)
    return r

def verify(d,cert,cap,deadline):
    m=U.Meter(cap,deadline);a=O.Arena(m);t=B.mission_task(a,d);w=a.unpack(cert)
    v=Checker(a,m).check(t,w);return a.value(v),m.paid

def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--out',required=True);p.add_argument('--cap',type=int,default=300000);p.add_argument('--seconds',type=float,default=6);p.add_argument('--catalogue');p.add_argument('--legacy-library');p.add_argument('--library');p.add_argument('--strategies');p.add_argument('--mode',choices=('retained','serial','original-only'),default='retained')
    a=p.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    E.dump(a.out,solve(E.read(a.input),a.cap,a.seconds,E.read(a.catalogue) if a.catalogue else None,E.read(a.legacy_library) if a.legacy_library else (),E.read(a.library) if a.library else (),E.read(a.strategies) if a.strategies else (),a.mode))
if __name__=='__main__':main()
