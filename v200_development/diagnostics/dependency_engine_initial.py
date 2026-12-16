"""V200: solve dependent interface subtasks through actual B subtask().
Only the exact table join is a new semantic kernel. V191's shared agenda
owns the entire speculative worklet; V199 remains a competing capability.
"""
import argparse,collections,json,time
from . import (base_engine as B,base_objects as O,partition_engine as P,
   strategy_engine as S,admission_engine as A,discovery_engine as D,discovery_rules as DR,
   interface_program as G,hyper_program as H,mission as M,mission_engine as E,
   reasoning as R,residual_unified as U)
Invalid=B.Invalid
def subtask(a,model,mask):return B.req(a,'interface',model,a.atom(mask))
def parts(t):
    model,s=O.need(t,'task/interface',2)
    if model.kind!='atom' or type(model.atom) is not str or s.kind!='atom' or type(s.atom) is not int:raise Invalid('foreign interface task')
    return model,s.atom
class Checker(P.Checker):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.models={};self.tables={};self.interface_stats=collections.Counter()
    def model(self,b):
        if b not in self.models:self.models[b]=G.Model(json.loads(b.atom),self.m)
        return self.models[b]
    def check(self,t,w):
        if w in self.cache:return super().check(t,w)
        a=self.a;m=self.m;t0,b=O.need(w,'proof',2)
        if t0 is not t:raise Invalid('foreign dependent proof')
        if b.op in ('proof/interface-leaf','proof/interface-join'):
            model,s=parts(t);g=self.model(model);g.boundary(s,m)
            if b.op=='proof/interface-leaf':
                O.need(b,b.op,0);table=g.leaf(s,m)
                self.interface_stats['leaves']+=1
            else:
                lp,rp=O.need(b,b.op,2);lt,_=O.need(lp,'proof',2);rt,_=O.need(rp,'proof',2)
                lm,l=parts(lt);rm,r=parts(rt)
                if lm is not model or rm is not model or l&r or l|r!=s or not l or not r:raise Invalid('foreign dependent partition')
                self.check(lt,lp);self.check(rt,rp)
                table=g.join(s,l,r,self.tables[lp],self.tables[rp],m,self.interface_stats)
            self.tables[w]=table
            # A named table denotes the exact, verified interface task.
            # Its rows are replayed from finite algebra, not stored as answers.
            out=a.call('definition/interface',model,a.atom(s))
            self.interface_stats['checked_subtasks']+=1
        elif b.op=='proof/dependent-evaluate':
            model,ground,child=O.need(b,b.op,3)
            if model.kind!='atom' or type(model.atom) is not str:raise Invalid('bad model')
            d=B.mission(a,t);term=R.decode(d['term']);p=d['parameters']
            gm,checked_grounding=G.compile(term,p,m,a.value(ground))
            if model.atom!=G.wire(gm) or checked_grounding!=a.value(ground):raise Invalid('model not reconstructed from input')
            g=self.model(model);ct=subtask(a,model,g.full)
            self.check(ct,child)
            out=a.datum(g.answer(self.tables[child]))
            self.interface_stats['accepted_root']+=1
        else:return super().check(t,w)
        self.cache[w]=(t,out);return out

class InterfaceMixin:
    def open(self,kind,data,key,priority,root=False):
        n=super().open(kind,data,key,priority,root)
        if root:self.job(n,'legacy','B/dependent-interface',self.priority(8),self.construct_interface)
        return n
    def construct_interface(self):
        en=self.en;a=en.a;m=en.m;d=B.mission(a,self.t);term=R.decode(d['term']);p=d['parameters']
        if H.eligible(term):
            # Real V191 checked grounding obligation, not a separate run.
            (mask,edges,w),grounding=self.need('ground',(term,p),('ground',DR.term_key(term,p,m)))
            model=G.from_ground(mask,edges,w,m)
        else:model,grounding=G.compile(term,p,m)
        raw=a.atom(G.wire(model));g=en.checker.model(raw);t=subtask(a,raw,g.full)
        en.record('dependent-root-premise',self.t,t)
        _,w=en.subtask(t)
        root=B.proof(a,self.t,'dependent-evaluate',raw,a.datum(grounding),w)
        en.checker.check(self.t,root)
        en.record('dependent-discharged',t,w)
        return dict(status='certified_exact',verified=True,chosen='native-B',B_proof=root)

class BareAgenda(InterfaceMixin,D.Agenda):
    def __init__(self,en,t,d,cap,deadline,mode):
        super().__init__(d,cap,deadline,en.catalogue,library=en.legacy_library);self.en=en;self.t=t

class CombinedAgenda(InterfaceMixin,P.CaseAgenda):pass

class Engine(P.Engine):
    def __init__(self,*args,recursive=True,**kwargs):
        super().__init__(*args,**kwargs);self.checker=Checker(self.a,self.m,self.already);self.recursive=recursive
        a=self.a;self.ops.append(a.call('capability',a.symbol('derive-interface'),a.symbol('task/interface'),a.symbol('derive_interface')))
        self.interface_events=[]
    def derive_interface(self,t):
        a=self.a;m=self.m;model,s=parts(t);g=self.checker.model(model);g.boundary(s,m)
        if s.bit_count()==1:return B.proof(a,t,'interface-leaf')
        l,r=g.split(s,m,self.recursive);lt,rt=subtask(a,model,l),subtask(a,model,r)
        # Actual V192 subtask() invokes this same B task dispatcher, which
        # checks, names and memoizes each table before its parent can use it.
        en=self
        self.interface_events.append(dict(event='split',size=s.bit_count(),left=l.bit_count(),right=r.bit_count(),boundary=len(g.boundary(s,m)),resource=bool(g.q)))
        en.record('dependent-missing-premises',t,lt,rt)
        _,lp=self.subtask(lt);_,rp=self.subtask(rt)
        en.record('dependent-discharged-premises',t,lp,rp)
        return B.proof(a,t,'interface-join',lp,rp)
    def eval_reduce(self,t):
        d=B.mission(self.a,t);term=R.decode(d['term'])
        if not G.scope(term):return super().eval_reduce(t)
        # Preserve the exact V193 native proposals. The nonadmitted integer
        # refinement has no theorem on these relational carriers; old V191
        # candidates instead compete with the new route on its one agenda.
        try:return S.Engine.eval_reduce(self,t)
        except B.REJECT as ex:
            if self.refinement_depth:raise
            allowed,reason=A.admission(term,self.m)
            self.admissions.append(dict(admitted=allowed,reason=reason,paid=self.m.paid))
            self.record('dependent-observed-rejection',t,self.a.atom(str(ex)[:160]))
            return self.use_agenda(t,d,allowed)
    def use_agenda(self,t,d,admitted=True):
        if not G.scope(R.decode(d['term'])):return super().use_agenda(t,d)
        a=self.a;old=self.m;remaining=old.cap-old.paid
        ag=(CombinedAgenda if admitted else BareAgenda)(self,t,d,remaining,old.deadline,self.mode196)
        m=ag.meter();self.m=a.m=self.checker.m=m;self.shared_attempted.add(t)
        try:r=ag.run(R.decode(d['term']),d['parameters'])
        finally:
            self.m=a.m=self.checker.m=old
            old.paid+=ag.paid;old.count.update(ag.count)
        bproof=r.pop('B_proof',None);self.agendas.append(r['agenda'])
        self.history.append({k:r.get(k) for k in ('chosen','status','reason','total_paid')})
        if not r.get('verified'):raise U.Unsupported(r.get('reason','shared agenda unresolved'))
        if bproof is not None:return bproof
        w=B.proof(a,t,'inherited',a.atom(r['chosen']),a.datum(r['certificate']),a.datum(r.get('answer')))
        self.already[w]=r.get('answer');return w

def solve(d,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),strategies=(),learned=(),recursive=True):
    start=time.monotonic();d=M.normalize(d);en=None
    r=dict(status='unresolved',verified=False,chosen='dependency',task_digest=M.digest(d),mode='recursive' if recursive else 'chain')
    try:
        en=Engine(cap,seconds,catalogue,legacy_library,library,strategies,learned,recursive=recursive)
        t=B.mission_task(en.a,d);v,w=en.solve(t);cert=en.a.pack(w);answer=E.norm(en.a.value(v))
        r.update(status=en.history[-1]['status'] if d['kind']=='construct' else 'certified_exact',verified=True,answer=answer,certificate=cert)
    except (U.Stop,*B.REJECT) as ex:r['reason']=str(ex)
    if en is not None:
        try:r['evidence']=en.a.pack(en.a.seq(*en.evidence))
        except U.Stop:r['evidence_export_exhausted']=True
        r.update(total_paid=en.m.paid,elapsed=time.monotonic()-start,B_stats=dict(en.stats),B_trace=en.trace,B_nodes=len(en.a.rows),inherited=en.history,work=dict(en.m.count),portfolios=en.portfolios,admissions=en.admissions,shared_agendas=en.agendas,learned_hits=en.learned_hits,case_events=en.case_events,interface_events=en.interface_events,interface_stats=dict(en.checker.interface_stats))
    return r
def verify(d,cert,cap,deadline):
    m=U.Meter(cap,deadline);a=O.Arena(m);t=B.mission_task(a,d);w=a.unpack(cert);v=Checker(a,m).check(t,w);return a.value(v),m.paid
def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--out',required=True);p.add_argument('--cap',type=int,default=300000);p.add_argument('--seconds',type=float,default=6);p.add_argument('--catalogue');p.add_argument('--legacy-library');p.add_argument('--library');p.add_argument('--strategies');p.add_argument('--learned');p.add_argument('--chain',action='store_true');a=p.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    E.dump(a.out,solve(E.read(a.input),a.cap,a.seconds,E.read(a.catalogue) if a.catalogue else None,E.read(a.legacy_library) if a.legacy_library else (),E.read(a.library) if a.library else (),E.read(a.strategies) if a.strategies else (),E.read(a.learned) if a.learned else (),not a.chain))
if __name__=='__main__':main()
