"""V199 bridge: one B evaluation proof plus actual shared V191 agenda.
No cold child solver, no independent budget; V194 support proof and older
V191 local proof producers are reused for the generated obligations.
"""
import argparse,time
from . import (base_engine as B,base_objects as O,capability_engine as C,learning_engine as L,
   admission_engine as A,obligation_engine as V,discovery_rules as DR,guard_partition as G,
   mission as M,mission_engine as E,reasoning as R,residual_unified as U)
Invalid=B.Invalid

class Checker(C.Checker):
    def check(self,t,w):
        if w in self.cache:return super().check(t,w)
        a=self.a;m=self.m;t0,b=O.need(w,'proof',2)
        if t0 is not t:raise Invalid('foreign partition proof')
        if b.op!='proof/guard-partition':return super().check(t,w)
        m.pay('case_root_check')
        plan,name,ps=O.need(b,b.op,3);x=G.scope(a,t,m)
        if name.kind!='atom' or name.atom!=G.plan_name(a,plan,m):raise Invalid('foreign case name')
        leaves=G.reconstruct(a,x,plan,m)
        if ps.kind!='tuple' or len(ps.args)!=len(leaves):raise Invalid('missing case proof')
        vals=[]
        for q,p in zip(leaves,ps.args):
            m.pay('case_child_check')
            if x.op in ('term/minimum','term/maximum'):
                pt,_=O.need(p,'proof',2)
                if pt is V.evaluation(a,G.existence(a,q)):
                    if self.check(pt,p) is not a.atom(False):raise Invalid('nonempty skipped optimum')
                    continue
            vals.append(a.value(self.check(V.evaluation(a,q),p)))
        out=a.datum(G.combine(x.op,vals));self.cache[w]=(t,out);return out

class CaseAgenda(L.LearnedAgenda):
    def open(self,kind,data,key,priority,root=False):
        n=super().open(kind,data,key,priority,root)
        if root:
            self.bjob('construct-cases',8,self.construct_cases)
        return n
    def construct_cases(self):
        en=self.en;a=en.a;m=en.m;x=G.scope(a,self.t,m)
        # Actual root native evaluation proposal rejected before entering
        # this agenda (recorded by Engine.eval_reduce). Construct only if
        # old guard representation has a nonconjunctive obligation.
        plan=G.propose(a,x,m);leaves=G.reconstruct(a,x,plan,m)
        name=G.plan_name(a,plan,m)
        en.record('constructed-case-program',a.atom(name),plan)
        en.case_events.append(dict(event='constructed',name=name,leaves=len(leaves),paid=self.paid))
        self.bjob('discharge-cases',16,lambda:self.discharge(x,plan,name,leaves),checked_prefix=True)
        return dict(verified=False,reason='checked disjoint case program constructed')
    def child(self,q):
        en=self.en;a=en.a;m=en.m
        # Reuse exact V194 support obligations on actual generated task.
        # No separate cap or solver; failure retains the unreduced branch.
        rp=None;target=q
        if en.refine_cases:
            try:
                y,rp=en.subtask(V.refinement(a,q))
                target=y;en.case_events.append(dict(event='restricted-child',paid=self.paid))
            except B.REJECT as ex:
                en.case_events.append(dict(event='child-refinement-rejected',reason=str(ex)[:120],paid=self.paid))
        t=V.evaluation(a,target);d=B.mission(a,t)
        term=R.decode(d['term']);p=d['parameters']
        en.record('case-missing-premise',V.evaluation(a,q))
        value,program=self.need('closed',(term,p),DR.term_key(term,p,m))
        cert=dict(kind='v191_discovery',task_digest=M.digest(d),program=program,value=R.encode(value))
        answer=E.norm(value);w=B.proof(a,t,'inherited',a.atom('discover'),a.datum(cert),a.datum(answer))
        en.already[w]=answer
        if rp is not None:w=B.proof(a,V.evaluation(a,q),'refined-evaluate',rp,w)
        en.record('case-discharged-premise',w)
        en.case_events.append(dict(event='checked-child',paid=self.paid,value=answer))
        return w,value
    def discharge(self,x,plan,name,leaves):
        en=self.en;a=en.a;ps=[]
        for q in leaves:
            if x.op in ('term/minimum','term/maximum'):
                p,v=self.child(G.existence(a,q))
                if type(v) is not bool:raise Invalid('nonboolean existence')
                if not v:ps.append(p);continue
            p,v=self.child(q);ps.append(p)
        w=B.proof(a,self.t,'guard-partition',plan,a.atom(name),a.seq(*ps))
        r=self.success(w);en.case_events.append(dict(event='accepted-case-program',name=name,children=len(ps),paid=self.paid))
        return r

class Engine(L.Engine):
    def __init__(self,*args,refine_cases=True,**kw):
        super().__init__(*args,**kw);self.checker=Checker(self.a,self.m,self.already);self.case_events=[];self.refine_cases=refine_cases
    def eval_reduce(self,t):
        # Precisely the original V196/V197 admission path; only additional
        # case construction on its shared agenda. No root special case
        # beyond disjunctive finite typed support.
        return super().eval_reduce(t)
    def use_agenda(self,t,d):
        a=self.a;old=self.m;remaining=old.cap-old.paid
        ag=CaseAgenda(self,t,d,remaining,old.deadline,self.mode196)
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

def solve(d,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),strategies=(),learned=(),refine_cases=True):
    start=time.monotonic();d=M.normalize(d);en=None
    r=dict(status='unresolved',verified=False,chosen='partition',task_digest=M.digest(d),mode='partition' if refine_cases else 'cases-only')
    try:
        en=Engine(cap,seconds,catalogue,legacy_library,library,strategies,learned,refine_cases=refine_cases)
        t=B.mission_task(en.a,d);v,w=en.solve(t);cert=en.a.pack(w);answer=E.norm(en.a.value(v))
        r.update(status=en.history[-1]['status'] if d['kind']=='construct' else 'certified_exact',verified=True,answer=answer,certificate=cert)
    except (U.Stop,*B.REJECT) as ex:r['reason']=str(ex)
    if en is not None:
        try:r['evidence']=en.a.pack(en.a.seq(*en.evidence))
        except U.Stop:r['evidence_export_exhausted']=True
        r.update(total_paid=en.m.paid,elapsed=time.monotonic()-start,B_stats=dict(en.stats),B_trace=en.trace,B_nodes=len(en.a.rows),inherited=en.history,work=dict(en.m.count),portfolios=en.portfolios,admissions=en.admissions,shared_agendas=en.agendas,learned_hits=en.learned_hits,case_events=en.case_events)
    return r
def verify(d,cert,cap,deadline):
    m=U.Meter(cap,deadline);a=O.Arena(m);t=B.mission_task(a,d);w=a.unpack(cert)
    v=Checker(a,m).check(t,w);return a.value(v),m.paid
def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--out',required=True);p.add_argument('--cap',type=int,default=300000);p.add_argument('--seconds',type=float,default=6);p.add_argument('--catalogue');p.add_argument('--legacy-library');p.add_argument('--library');p.add_argument('--strategies');p.add_argument('--learned');p.add_argument('--cases-only',action='store_true')
    a=p.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    E.dump(a.out,solve(E.read(a.input),a.cap,a.seconds,E.read(a.catalogue) if a.catalogue else None,E.read(a.legacy_library) if a.legacy_library else (),E.read(a.library) if a.library else (),E.read(a.strategies) if a.strategies else (),E.read(a.learned) if a.learned else (),not a.cases_only))
if __name__=='__main__':main()
