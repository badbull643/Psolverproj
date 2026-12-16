"""V202 ablation: remove V201 construct-support, dual-support, active set
and native dual proof from the new path. Use typed B obligations and
a generated cone plan drawn from elementary ordered polynomial operations.
The unchanged V199 legacy routes remain as controls and competitors.
"""
import argparse,collections,time
from . import (base_engine as B,base_objects as O,partition_engine as P,
 strategy_engine as S,discovery_engine as D,ordered_polynomial as G,
 mission as M,mission_engine as E,reasoning as R,residual_unified as U)
Invalid=B.Invalid
def attainment(a,t):return B.req(a,'attained-extremum',t)
def inequality(a,t,p):return B.req(a,'nonnegative',t,a.datum(p))
def provenance(a,plan):return a.call('definition/cone-plan',a.datum(plan),a.atom(G.plan_name(plan)))
class Checker(P.Checker):
    def check(self,t,w):
        if w in self.cache:return super().check(t,w)
        a=self.a;t0,b=O.need(w,'proof',2)
        if t0 is not t:raise Invalid('foreign ordered proof')
        if b.op=='proof/ordered-identity':
            root,p=O.need(t,'task/nonnegative',2);terms,=O.need(b,b.op,1)
            out=a.datum(G.verify(G.Context(B.mission(a,root),self.m),a.value(p),a.value(terms),self.m))
        elif b.op=='proof/attained-and-bounded':
            root,=O.need(t,'task/attained-extremum',1);child,=O.need(b,b.op,1)
            ct,_=O.need(child,'proof',2);r,_=O.need(ct,'task/nonnegative',2)
            if r is not root:raise Invalid('foreign extremum obligation')
            out=self.check(ct,child)
        elif b.op=='proof/ordered-evaluate':
            child,=O.need(b,b.op,1);out=self.check(attainment(a,t),child)
        else:return super().check(t,w)
        self.cache[w]=(t,out);return out
class Agenda(D.Agenda):
    def __init__(self,en,t,d,cap,deadline):
        super().__init__(d,cap,deadline,en.catalogue,library=en.legacy_library);self.en=en;self.t=t
    def open(self,kind,data,key,priority,root=False):
        n=super().open(kind,data,key,priority,root)
        if root:self.job(n,'legacy','B/attainment',self.priority(8),self.construct)
        return n
    def construct(self):
        en=self.en;a=en.a;t=attainment(a,self.t);en.record('missing-attainment-and-bound',t)
        _,p=en.subtask(t);w=B.proof(a,self.t,'ordered-evaluate',p);en.checker.check(self.t,w)
        return dict(status='certified_exact',verified=True,chosen='native-B',B_proof=w)
class Engine(P.Engine):
    def __init__(self,*args,plan_library=(),mode='construct',**kw):
        super().__init__(*args,**kw)
        self.checker=Checker(self.a,self.m,self.already);self.mode202=mode
        self.ordered_stats=collections.Counter();self.plan_events=[];self.discovered={}
        self.plans=[]
        for row in plan_library:
            p=G.validate_plan(row['plan'])
            if row['name']!=G.plan_name(p):raise Invalid('foreign cone plan name')
            self.plans.append(p)
        if mode!='removed':
            for n,k in [('attain','attained-extremum'),('nonnegative','nonnegative')]:
                self.ops.append(self.a.call('capability',self.a.symbol(n),self.a.symbol('task/'+k),self.a.symbol(n)))
    def attain(self,t):
        a=self.a;root,=O.need(t,'task/attained-extremum',1)
        q=G.Context(B.mission(a,root),self.m)
        for p in G.proposals(q,self.m):
            self.ordered_stats['point_proposals']+=1
            child=inequality(a,root,p);self.record('missing-ordered-identity',t,child)
            try:_,w=self.subtask(child)
            except B.REJECT:
                self.ordered_stats['rejected_points']+=1;continue
            return B.proof(a,t,'attained-and-bounded',w)
        raise U.Unsupported('no checked attaining ordered identity')
    def nonnegative(self,t):
        a=self.a;root,p=O.need(t,'task/nonnegative',2)
        q=G.Context(B.mission(a,root),self.m);p=a.value(p);G.point(q,p,self.m)
        seen=set()
        def choices():
            for plan in self.plans:yield plan,'library'
            if self.mode202!='reuse-only':
                for plan in G.plans(self.m):yield plan,'constructed'
        for plan,origin in choices():
            if plan in seen:continue
            seen.add(plan);self.ordered_stats['plan_proposals']+=1
            try:
                terms=G.synthesize(q,p,plan,self.m)
                w=B.proof(a,t,'ordered-identity',a.datum(terms))
                self.checker.check(t,w)
            except B.REJECT as ex:
                self.plan_events.append(dict(event='rejected',plan=plan,origin=origin,reason=str(ex)[:120]));continue
            # Generalize actual primitive footprint, not a concrete answer or
            # point. The generator plan is an untrusted reusable recipe, not
            # a universal theorem. All future uses synthesize/recheck.
            footprint=tuple(sorted({r['kind'] for r in terms})) or ('square',)
            name=G.plan_name(footprint);definition=provenance(a,footprint)
            self.record('named-checked-cone-plan',definition,w)
            self.discovered[name]=dict(name=name,plan=list(footprint),origin_task=M.digest(B.mission(a,root)),proof=a.pack(w))
            self.ordered_stats['checked_identity']+=1;self.ordered_stats['library_hit' if origin=='library' else 'constructed_plan']+=1
            self.plan_events.append(dict(event='checked',plan=footprint,name=name,origin=origin,primitive_count=len(terms)))
            return w
        raise U.Unsupported('no constructed cone program')
    def eval_reduce(self,t):
        d=B.mission(self.a,t);term=R.decode(d['term'])
        if self.mode202=='removed' or not G.probe(term):return super().eval_reduce(t)
        try:return S.Engine.eval_reduce(self,t)
        except B.REJECT as ex:
            if self.refinement_depth:raise
            self.record('observed-root-rejection',t,self.a.atom(str(ex)[:160]))
            return self.use_ordered(t,d)
    def use_ordered(self,t,d):
        a=self.a;old=self.m;ag=Agenda(self,t,d,old.cap-old.paid,old.deadline)
        m=ag.meter();self.m=a.m=self.checker.m=m;self.shared_attempted.add(t)
        try:r=ag.run(R.decode(d['term']),d['parameters'])
        finally:
            self.m=a.m=self.checker.m=old;old.paid+=ag.paid;old.count.update(ag.count)
        b=r.pop('B_proof',None);self.agendas.append(r['agenda']);self.history.append({k:r.get(k) for k in ('chosen','status','reason','total_paid')})
        if not r.get('verified'):raise U.Unsupported(r.get('reason','shared agenda unresolved'))
        if b is not None:return b
        w=B.proof(a,t,'inherited',a.atom(r['chosen']),a.datum(r['certificate']),a.datum(r.get('answer')));self.already[w]=r.get('answer');return w
def solve(d,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),strategies=(),learned=(),plan_library=(),mode='construct'):
    start=time.monotonic();d=M.normalize(d);en=None
    r=dict(status='unresolved',verified=False,chosen='ordered',task_digest=M.digest(d),mode=mode)
    try:
        en=Engine(cap,seconds,catalogue,legacy_library,library,strategies,learned,plan_library=plan_library,mode=mode)
        t=B.mission_task(en.a,d);v,w=en.solve(t);cert=en.a.pack(w);answer=E.norm(en.a.value(v))
        r.update(status=en.history[-1]['status'] if d['kind']=='construct' else 'certified_exact',verified=True,answer=answer,certificate=cert)
    except (U.Stop,*B.REJECT) as ex:r['reason']=str(ex)
    if en is not None:
        try:r['evidence']=en.a.pack(en.a.seq(*en.evidence))
        except U.Stop:r['evidence_export_exhausted']=True
        r.update(total_paid=en.m.paid,elapsed=time.monotonic()-start,B_stats=dict(en.stats),B_trace=en.trace,B_nodes=len(en.a.rows),inherited=en.history,work=dict(en.m.count),portfolios=en.portfolios,admissions=en.admissions,shared_agendas=en.agendas,learned_hits=en.learned_hits,case_events=en.case_events,ordered_stats=dict(en.ordered_stats),plan_events=en.plan_events,discovered=list(en.discovered.values()))
    return r
def verify(d,cert,cap,deadline):
    m=U.Meter(cap,deadline);a=O.Arena(m);t=B.mission_task(a,d);w=a.unpack(cert)
    v=Checker(a,m).check(t,w);return a.value(v),m.paid
def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--out',required=True);p.add_argument('--cap',type=int,default=300000);p.add_argument('--seconds',type=float,default=6);p.add_argument('--catalogue');p.add_argument('--legacy-library');p.add_argument('--library');p.add_argument('--strategies');p.add_argument('--learned');p.add_argument('--plan-library');p.add_argument('--mode',choices=('construct','removed','reuse-only'),default='construct');a=p.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    def read(p,default=()):return E.read(p) if p else default
    E.dump(a.out,solve(E.read(a.input),a.cap,a.seconds,read(a.catalogue,None),read(a.legacy_library),read(a.library),read(a.strategies),read(a.learned),read(a.plan_library),a.mode))
if __name__=='__main__':main()
