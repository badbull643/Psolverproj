"""V197 ablated online route: only mined B schemes may construct native
fibre wrappers/composite proof programs. Primitive fibre checker remains."""
import argparse,time
from . import (base_engine as B,base_objects as O,obligation_engine as V,
 capability_engine as C,admission_engine as A,capability_learning as L,
 mission as M,mission_engine as E,reasoning as R,residual_unified as U)
Invalid=B.Invalid

class LearnedAgenda(A.UnifiedAgenda):
    def expand(self,q,rp=None):
        en=self.en;a=en.a;m=en.m
        for c in en.contracts:
            for o,cost in C.offers(a,q,m,c):
                need=o.args[2];key=(q,need)
                if key in self.seen:continue
                self.seen.add(key);en.record('partially-bound-offer',o)
                def fire(need=need,rp=rp):
                    # The existing primitive is intentionally not ablated.
                    # Neither wrapper nor transfer proof is hard-coded here.
                    if need.op!='task/fibre':raise Invalid('unregistered primitive premise')
                    p=B.proof(a,need,'fibre')
                    facts=(p,) if rp is None else (rp,p)
                    # The primitive premise must first be independently checked
                    # before a learned program may use it.
                    en.checker.check(need,p)
                    for label,s in en.schemes:
                        for w in L.apply(a,s,self.t,facts,m):
                            try:r=self.success(w)
                            except B.REJECT:continue
                            en.record('learned-invocation',a.atom(label),w)
                            en.learned_hits.append(label)
                            return r
                    raise U.Unsupported('no checked learned proof composition')
                self.bjob('transported-fibre' if rp is not None else 'original-fibre',max(2,cost//16),fire,checked_prefix=rp is not None)
        return dict(verified=False,reason='learned offers expanded')

class Engine(A.Engine):
    def __init__(self,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),strategies=(),learned=()):
        # Deliberately bypass C.Engine.__init__ (which calls supplied contract).
        V.Engine.__init__(self,cap,seconds,catalogue,legacy_library,library,strategies,'guided')
        old=self.m;self.m=C.Meter(old.cap,old.deadline);self.m.paid=old.paid;self.m.count.update(old.count)
        self.a.m=self.m;self.checker=C.Checker(self.a,self.m,self.already)
        self.portfolios=[];self.mode195='retained';self.mode196='shared'
        self.admissions=[];self.shared_attempted=set();self.agendas=[]
        self.learned_hits=[];self.schemes=[];self.contracts=[]
        for row in learned:
            if row['name']!=L.name(row['scheme']):raise Invalid('foreign learned scheme name')
            s=self.a.unpack(row['scheme'])
            O.need(s,'learned-scheme',2)
            self.schemes.append((row['name'],s))
            for c in L.contracts(s,self.m):
                if c not in self.contracts:self.contracts.append(c)
    def use_agenda(self,t,d):
        a=self.a;old=self.m;remaining=old.cap-old.paid
        ag=LearnedAgenda(self,t,d,remaining,old.deadline,self.mode196)
        m=ag.meter();self.m=a.m=self.checker.m=m;self.shared_attempted.add(t)
        try:r=ag.run(R.decode(d['term']),d['parameters'])
        finally:
            self.m=a.m=self.checker.m=old
            old.paid+=ag.paid;old.count.update(ag.count)
        bproof=r.pop('B_proof',None)
        self.agendas.append(r['agenda'])
        self.history.append({k:r.get(k) for k in ('chosen','status','reason','total_paid')})
        if not r.get('verified'):raise U.Unsupported(r.get('reason','shared agenda unresolved'))
        if bproof is not None:return bproof
        w=B.proof(a,t,'inherited',a.atom(r['chosen']),a.datum(r['certificate']),a.datum(r.get('answer')))
        self.already[w]=r.get('answer');return w

def solve(d,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),strategies=(),learned=()):
    start=time.monotonic();d=M.normalize(d);en=None
    r=dict(status='unresolved',verified=False,chosen='learning',task_digest=M.digest(d),mode='learned' if learned else 'empty')
    try:
        en=Engine(cap,seconds,catalogue,legacy_library,library,strategies,learned);t=B.mission_task(en.a,d)
        v,w=en.solve(t);cert=en.a.pack(w);answer=E.norm(en.a.value(v))
        r.update(status=en.history[-1]['status'] if d['kind']=='construct' else 'certified_exact',verified=True,answer=answer,certificate=cert)
    except (U.Stop,*B.REJECT) as ex:r['reason']=str(ex)
    if en is not None:
        try:r['evidence']=en.a.pack(en.a.seq(*en.evidence))
        except U.Stop:r['evidence_export_exhausted']=True
        r.update(total_paid=en.m.paid,elapsed=time.monotonic()-start,B_stats=dict(en.stats),B_trace=en.trace,B_nodes=len(en.a.rows),inherited=en.history,work=dict(en.m.count),portfolios=en.portfolios,admissions=en.admissions,shared_agendas=en.agendas,learned_hits=en.learned_hits,library_size=len(en.schemes))
    return r
verify=C.verify

def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--out',required=True);p.add_argument('--cap',type=int,default=300000);p.add_argument('--seconds',type=float,default=6);p.add_argument('--catalogue');p.add_argument('--legacy-library');p.add_argument('--library');p.add_argument('--strategies');p.add_argument('--learned')
    a=p.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    E.dump(a.out,solve(E.read(a.input),a.cap,a.seconds,E.read(a.catalogue) if a.catalogue else None,E.read(a.legacy_library) if a.legacy_library else (),E.read(a.library) if a.library else (),E.read(a.strategies) if a.strategies else (),E.read(a.learned) if a.learned else ()))
if __name__=='__main__':main()
