"""V204: data-directed B capability search with no V192 native dispatcher
or V203 native recursive proof constructors in the deleted-worker arm.
Old specialist algorithms remain proposal adapters, not new B primitives.
"""
import argparse,collections,time
from . import (base_engine as B,base_objects as O,partition_engine as Parent,
 strategy_engine as S,discovery_engine as D,recursive_polynomial as G,square_objects as X,
 recursive_checker as C,capability_learning as L,mission as M,mission_engine as E,
 reasoning as R,residual_unified as U,b_dispatch as V)
Invalid=B.Invalid

class Checker(C.Checker):
    def check(self,t,w):
        if w in self.cache:return super().check(t,w)
        a=self.a;t0,b=O.need(w,'proof',2)
        if t is not t0:raise Invalid('foreign dispatch proof')
        if b.op!='proof/dispatch-root':return super().check(t,w)
        root,=O.need(t,'task/dispatch-root',1);child,=O.need(b,b.op,1)
        self.m.pay('dispatch_root_check');out=self.check(root,child)
        self.cache[w]=(t,out);return out

class Agenda(D.Agenda):
    # Host scheduler is still V191. One generic B job receives a task,
    # not a native mathematical callback selected by problem subtype.
    def __init__(self,en,t,d,cap,deadline):
        super().__init__(d,cap,deadline,en.catalogue,library=en.legacy_library)
        self.en=en;self.root_task=t
    def open(self,kind,data,key,priority,root=False):
        n=super().open(kind,data,key,priority,root)
        if root:self.job(n,'legacy','B/declarative-root',self.priority(8),self.run_b)
        return n
    def run_b(self):
        en=self.en;a=en.a;t=B.req(a,'dispatch-root',self.root_task)
        _,w=en.subtask(t);child,=O.need(w.args[1],'proof/dispatch-root',1)
        return dict(status='certified_exact',verified=True,chosen='native-B',B_proof=child)

class Engine(Parent.Engine):
    def __init__(self,*args,capabilities=(),mode='declarative',square_library=(),**kw):
        super().__init__(*args,**kw)
        # Parent registration removed in cold workers; never used even
        # in development. No name-to-method lookup to execute a capability.
        self.ops=[];self.checker=Checker(self.a,self.m,self.already)
        self.mode204=mode;self.dispatch_stats=collections.Counter()
        self.recursive_stats=collections.Counter();self.plan_events=[];self.square_hits=[]
        self.square_schemes=[]
        for row in square_library:
            if row['name']!=L.name(row['scheme']):raise Invalid('foreign square scheme name')
            scheme=self.a.unpack(row['scheme']);O.need(scheme,'learned-scheme',2)
            self.square_schemes.append((row['name'],scheme))
        adapters={
          'old-evaluate':self.old_evaluate,'strategy-evaluate':self.strategy_evaluate,
          'shared-real-agenda':self.shared_real_agenda,'inherited':self.inherited,
          'ring_normal':self.ring_normal,'compose':self.compose,'telescope':self.telescope,
          'combine':self.combine,'synth':self.synth,'strategy_valid':self.strategy_valid,
          'rewrite':self.rewrite,'run_strategy':self.run_strategy,'finish_literal':self.finish_literal,
          'finish_ring':self.finish_ring,'finish_compose':self.finish_compose,
          'interval':self.interval,'restrict':self.restrict,'refine':self.refine}
        def adapt(fn):
            def run(*args):yield fn(*args)
            return run
        adapters={k:adapt(v) for k,v in adapters.items()}
        adapters.update({
          'real-carrier':self.real_carrier,'point-candidates':self.points,
          'ordered-context':self.ordered_context,'generator-combinations':self.generator_combinations,
          'coefficient-obligations':self.coefficient_obligations,
          'residual-obligation':self.residual_obligation,'linear-candidates':self.linear_candidates,
          'ring-zero':self.ring_zero,'square-candidates':self.square_candidates,
          'identity-obligation':self.identity_obligation,'mined-wrapper':self.mined_wrapper})
        blocked={'compose-mined-square'} if mode!='mined-only' else {'compose-square'}
        if mode=='no-composition':blocked.update(('compose-recursive-evaluation','compose-attainment','compose-cone','compose-square'))
        rules=[r for r in capabilities if r['name'] not in blocked]
        self.dispatch=V.Dispatch(self,rules,adapters,reverse=mode=='permuted')
    def solve(self,t):
        # Generic task lifecycle, independent of mathematical task type.
        # Library cache import retained as an optional inherited capability.
        a=self.a;self.m.pay('B_task')
        if t in self.memo:self.event('shared_task',t);return self.memo[t]
        if t in self.active:raise Invalid('cyclic task')
        self.active.add(t);self.event('opened',t)
        try:
            if t.op=='task/potential':self.load_library()
            if t in self.initial:
                try:
                    w=self.initial[t];out=self.checker.check(t,w)
                    self.event('learned_invocation',t);self.memo[t]=(out,w);return out,w
                except B.REJECT:self.event('rejected_learned',t)
            for rule,state in self.dispatch.candidates(t):
                name=rule.args[0].atom
                self.m.pay('B_proposal');self.event('proposed',t,operation=name)
                for w in self.dispatch.advance(state):
                    try:out=self.checker.check(t,w)
                    except B.REJECT:
                        self.dispatch_stats['proof_rejected']+=1;continue
                    self.memo[t]=(out,w);self.event('checked',t,operation=name)
                    self.dispatch_stats['accepted']+=1;self.dispatch_stats['accepted:'+name]+=1
                    if t.op=='task/potential':self.names[t]=w;self.event('named',t)
                    if w.args[1].op=='proof/square-step':self.recursive_stats['square_steps']+=1
                    if w.args[1].op=='proof/square-zero':self.recursive_stats['square_zero']+=1
                    return out,w
                self.event('rejected',t,operation=name,reason='no checked candidate')
            raise U.Unsupported('no checked declarative B capability')
        finally:self.active.remove(t)
    def real_carrier(self,t):
        yield self.a.atom(G.probe(R.decode(B.mission(self.a,t)['term'])))
    def old_evaluate(self,t):return Parent.Engine.eval_reduce(self,t)
    def strategy_evaluate(self,t):return S.Engine.eval_reduce(self,t)
    def shared_real_agenda(self,t):
        if self.refinement_depth:raise U.Unsupported('nested agenda disabled')
        a=self.a;d=B.mission(a,t);old=self.m
        self.record('root-dispatch-after-unsolved',t)
        ag=Agenda(self,t,d,old.cap-old.paid,old.deadline);m=ag.meter()
        self.m=a.m=self.checker.m=m;self.shared_attempted.add(t)
        try:r=ag.run(R.decode(d['term']),d['parameters'])
        finally:
            self.m=a.m=self.checker.m=old;old.paid+=ag.paid;old.count.update(ag.count)
        b=r.pop('B_proof',None);self.agendas.append(r['agenda'])
        self.history.append({k:r.get(k) for k in ('chosen','status','reason','total_paid')})
        if not r.get('verified'):raise U.Unsupported(r.get('reason','shared agenda unresolved'))
        if b is not None:return b
        w=B.proof(a,t,'inherited',a.atom(r['chosen']),a.datum(r['certificate']),a.datum(r.get('answer')))
        self.already[w]=r.get('answer');return w
    # Only local mathematical candidate generators below. None calls a
    # solver, sequences proof premises, or chooses a continuation.
    def points(self,root):
        for p in G.proposals(G.Context(B.mission(self.a,root),self.m),self.m):
            self.recursive_stats['point_proposals']+=1;yield self.a.datum(p)
    def ordered_context(self,root,point):
        yield X.context(self.a,root,point,self.m)
    def generator_combinations(self):
        for plan in G.plans(self.m):
            self.recursive_stats['plan_proposals']+=1;yield C.plan_obj(self.a,plan)
    def coefficient_obligations(self,ctx,po):
        a=self.a;m=self.m;plan=C.plan_value(a,po)
        _,_,_,_,cols,rhs=X.coefficient_data(a,ctx,plan,m)
        for ids in X.fit_subsets(cols,rhs,m):yield X.fit_task(a,cols,rhs,ids)
    def residual_obligation(self,ctx,po,coeff,weights):
        a=self.a;m=self.m;plan=C.plan_value(a,po);_,_,ids=X.fit_data(a,coeff)
        r,s,ass=X.residual(a,ctx,plan,ids,a.value(weights),m)
        if 'square' not in plan and X.ring(a,r,s,m):return
        yield X.square_task(a,r,s)
    def linear_candidates(self,t):
        yield self.a.datum(X.propose_fit(self.a,t,self.m))
    def ring_zero(self,p,s):yield self.a.atom(not X.ring(self.a,p,s,self.m))
    def square_candidates(self,p,s):yield from X.prefix_candidates(self.a,p,s,self.m)
    def identity_obligation(self,p,c,sq,rest,s):yield X.identity(self.a,p,c,sq,rest,s)
    def mined_wrapper(self,t,child,eq):
        for name,scheme in self.square_schemes:
            for w in L.apply(self.a,scheme,t,(child,eq),self.m):
                try:self.checker.check(t,w)
                except B.REJECT:continue
                self.square_hits.append(name);self.recursive_stats['mined_wrapper_hits']+=1
                yield w

def solve(d,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),strategies=(),learned=(),capabilities=(),square_library=(),mode='declarative'):
    start=time.monotonic();d=M.normalize(d);en=None
    r=dict(status='unresolved',verified=False,chosen='dispatch',task_digest=M.digest(d),mode=mode)
    try:
        en=Engine(cap,seconds,catalogue,legacy_library,library,strategies,learned,capabilities=capabilities,square_library=square_library,mode=mode)
        t=B.mission_task(en.a,d);v,w=en.solve(t);cert=en.a.pack(w);answer=E.norm(en.a.value(v))
        r.update(status=en.history[-1]['status'] if d['kind']=='construct' else 'certified_exact',verified=True,answer=answer,certificate=cert)
    except (U.Stop,*B.REJECT) as ex:r['reason']=str(ex)
    if en is not None:
        try:r['evidence']=en.a.pack(en.a.seq(*en.evidence))
        except U.Stop:r['evidence_export_exhausted']=True
        try:r['dispatch_objects']=en.a.pack(en.a.seq(*en.dispatch.samples))
        except U.Stop:r['dispatch_export_exhausted']=True
        r.update(total_paid=en.m.paid,elapsed=time.monotonic()-start,B_stats=dict(en.stats),B_trace=en.trace,B_nodes=len(en.a.rows),inherited=en.history,work=dict(en.m.count),portfolios=en.portfolios,admissions=en.admissions,shared_agendas=en.agendas,learned_hits=en.learned_hits,case_events=en.case_events,recursive_stats=dict(en.recursive_stats),plan_events=en.plan_events,square_hits=en.square_hits,dispatch_stats=dict(en.dispatch_stats))
    return r
def verify(d,cert,cap,deadline):
    m=U.Meter(cap,deadline);a=O.Arena(m);t=B.mission_task(a,d);w=a.unpack(cert)
    v=Checker(a,m).check(t,w);return a.value(v),m.paid
def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--out',required=True);p.add_argument('--cap',type=int,default=300000);p.add_argument('--seconds',type=float,default=6);p.add_argument('--catalogue');p.add_argument('--legacy-library');p.add_argument('--library');p.add_argument('--strategies');p.add_argument('--learned');p.add_argument('--capabilities',required=True);p.add_argument('--square-library');p.add_argument('--mode',choices=('declarative','no-composition','permuted','mined-only'),default='declarative');a=p.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    def read(p,default=()):return E.read(p) if p else default
    E.dump(a.out,solve(E.read(a.input),a.cap,a.seconds,read(a.catalogue,None),read(a.legacy_library),read(a.library),read(a.strategies),read(a.learned),read(a.capabilities),read(a.square_library),a.mode))
if __name__=='__main__':main()
