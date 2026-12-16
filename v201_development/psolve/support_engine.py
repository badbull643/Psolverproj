"""V201 complementary continuous proof-family attempt.
One common B construct/check/compose loop, shared V191 paid agenda;
approximate optimization is a proposal, never an accepted answer.
"""
import argparse,time,collections
from . import (base_engine as B,base_objects as O,partition_engine as P,
 strategy_engine as S,admission_engine as A,discovery_engine as D,
 support_program as G,mission as M,mission_engine as E,reasoning as R,residual_unified as U)
Invalid=B.Invalid
def build_task(a,t):return B.req(a,'construct-support',t)
def dual_task(a,t,p):return B.req(a,'dual-support',t,a.datum(p))
class Checker(P.Checker):
    def check(self,t,w):
        if w in self.cache:return super().check(t,w)
        a=self.a;t0,b=O.need(w,'proof',2)
        if t0 is not t:raise Invalid('foreign support proof')
        if b.op=='proof/dual-support':
            root,point=O.need(t,'task/dual-support',2);ids,mus=O.need(b,b.op,2)
            q=G.compile(B.mission(a,root),self.m)
            v=G.verify(q,a.value(point),a.value(ids),a.value(mus),self.m);out=a.datum(v)
        elif b.op=='proof/constructed-support':
            root,=O.need(t,'task/construct-support',1);child,=O.need(b,b.op,1)
            ct,_=O.need(child,'proof',2);r,_=O.need(ct,'task/dual-support',2)
            if r is not root:raise Invalid('foreign constructed support')
            out=self.check(ct,child)
        elif b.op=='proof/support-evaluate':
            child,=O.need(b,b.op,1);out=self.check(build_task(a,t),child)
        else:return super().check(t,w)
        self.cache[w]=(t,out);return out
class Agenda(D.Agenda):
    def __init__(self,en,t,d,cap,deadline):
        super().__init__(d,cap,deadline,en.catalogue,library=en.legacy_library);self.en=en;self.t=t
    def open(self,kind,data,key,priority,root=False):
        n=super().open(kind,data,key,priority,root)
        if root:self.job(n,'legacy','B/construct-support',self.priority(8),self.construct)
        return n
    def construct(self):
        en=self.en;a=en.a;t=build_task(a,self.t)
        en.record('support-missing-obligation',self.t,t)
        _,p=en.subtask(t)
        w=B.proof(a,self.t,'support-evaluate',p);en.checker.check(self.t,w)
        en.record('checked-support-program',t,p);return dict(status='certified_exact',verified=True,chosen='native-B',B_proof=w)
class Engine(P.Engine):
    def __init__(self,*args,**kw):
        super().__init__(*args,**kw);self.checker=Checker(self.a,self.m,self.already);self.support_stats=collections.Counter()
        for op,k in [('construct_support','construct-support'),('dual_support','dual-support')]:
            self.ops.append(self.a.call('capability',self.a.symbol(op),self.a.symbol('task/'+k),self.a.symbol(op)))
    def construct_support(self,t):
        a=self.a;root,=O.need(t,'task/construct-support',1);q=G.compile(B.mission(a,root),self.m)
        for p in G.candidates(q,self.m):
            self.support_stats['point_proposals']+=1
            child=dual_task(a,root,p);self.record('support-stationarity-obligation',t,child)
            try:_,w=self.subtask(child)
            except B.REJECT:
                self.support_stats['rejected_points']+=1;continue
            return B.proof(a,t,'constructed-support',w)
        raise U.Unsupported('no exactly checked rational supporting operation')
    def dual_support(self,t):
        a=self.a;root,point=O.need(t,'task/dual-support',2);q=G.compile(B.mission(a,root),self.m);p=a.value(point);w=G.rational_point(p)
        for ids,mus in G.multipliers(q,w,self.m):
            self.support_stats['multiplier_proposals']+=1
            proof=B.proof(a,t,'dual-support',a.datum(ids),a.datum(mus))
            try:self.checker.check(t,proof);self.support_stats['checked_dual']+=1;return proof
            except B.REJECT:continue
        raise U.Unsupported('no checked dual support')
    def eval_reduce(self,t):
        d=B.mission(self.a,t);term=R.decode(d['term'])
        if not G.eligible(term):return super().eval_reduce(t)
        try:return S.Engine.eval_reduce(self,t)
        except B.REJECT as ex:
            if self.refinement_depth:raise
            self.record('support-observed-rejection',t,self.a.atom(str(ex)[:160]))
            return self.use_support(t,d)
    def use_support(self,t,d):
        a=self.a;old=self.m;remaining=old.cap-old.paid
        ag=Agenda(self,t,d,remaining,old.deadline);m=ag.meter();self.m=a.m=self.checker.m=m;self.shared_attempted.add(t)
        try:r=ag.run(R.decode(d['term']),d['parameters'])
        finally:
            self.m=a.m=self.checker.m=old;old.paid+=ag.paid;old.count.update(ag.count)
        b=r.pop('B_proof',None);self.agendas.append(r['agenda']);self.history.append({k:r.get(k) for k in ('chosen','status','reason','total_paid')})
        if not r.get('verified'):raise U.Unsupported(r.get('reason','shared agenda unresolved'))
        if b is not None:return b
        w=B.proof(a,t,'inherited',a.atom(r['chosen']),a.datum(r['certificate']),a.datum(r.get('answer')));self.already[w]=r.get('answer');return w
def solve(d,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),strategies=(),learned=()):
    start=time.monotonic();d=M.normalize(d);en=None
    r=dict(status='unresolved',verified=False,chosen='support',task_digest=M.digest(d),mode='support')
    try:
        en=Engine(cap,seconds,catalogue,legacy_library,library,strategies,learned)
        t=B.mission_task(en.a,d);v,w=en.solve(t);cert=en.a.pack(w);answer=E.norm(en.a.value(v))
        r.update(status=en.history[-1]['status'] if d['kind']=='construct' else 'certified_exact',verified=True,answer=answer,certificate=cert)
    except (U.Stop,*B.REJECT) as ex:r['reason']=str(ex)
    if en is not None:
        try:r['evidence']=en.a.pack(en.a.seq(*en.evidence))
        except U.Stop:r['evidence_export_exhausted']=True
        r.update(total_paid=en.m.paid,elapsed=time.monotonic()-start,B_stats=dict(en.stats),B_trace=en.trace,B_nodes=len(en.a.rows),inherited=en.history,work=dict(en.m.count),portfolios=en.portfolios,admissions=en.admissions,shared_agendas=en.agendas,learned_hits=en.learned_hits,case_events=en.case_events,support_stats=dict(en.support_stats))
    return r
def verify(d,cert,cap,deadline):
    m=U.Meter(cap,deadline);a=O.Arena(m);t=B.mission_task(a,d);w=a.unpack(cert)
    v=Checker(a,m).check(t,w);return a.value(v),m.paid
def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--out',required=True);p.add_argument('--cap',type=int,default=300000);p.add_argument('--seconds',type=float,default=6);p.add_argument('--catalogue');p.add_argument('--legacy-library');p.add_argument('--library');p.add_argument('--strategies');p.add_argument('--learned');a=p.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    E.dump(a.out,solve(E.read(a.input),a.cap,a.seconds,E.read(a.catalogue) if a.catalogue else None,E.read(a.legacy_library) if a.legacy_library else (),E.read(a.library) if a.library else (),E.read(a.strategies) if a.strategies else (),E.read(a.learned) if a.learned else ()))
if __name__=='__main__':main()
