"""V194 B failure/obligation integration. Search is not proof authority.

Existing V193 strategy search and V191 fibre solver remain unchanged.
A failed proposal is a B observation, not a theorem. Carrier elimination is
a generic sufficient condition for equivalent guarded scalar aggregates.
All bounds and the final child result are independently replayed.
"""
import argparse,time
from . import base_engine as B,base_objects as O,strategy_engine as S,obligation_rules as R,mission as M,mission_engine as E,residual_unified as U
Invalid=B.Invalid

def support(a,t,i,j):return B.req(a,'necessary-interval',t,a.atom(i),a.atom(j))
def restriction(a,t,i,j):return B.req(a,'restrict-carrier',t,a.atom(i),a.atom(j))
def refinement(a,t):return B.req(a,'refine-carriers',t)
def evaluation(a,t):return B.req(a,'evaluate',t,a.datum({}))

def idx(x):
    if x.kind!='atom' or type(x.atom) is not int or x.atom<0:raise Invalid('foreign index')
    return x.atom

class Checker(S.Checker):
    def check(self,t,w):
        a=self.a;m=self.m
        if w in self.cache:return super().check(t,w)
        t0,b=O.need(w,'proof',2)
        if t0 is not t:raise Invalid('foreign obligation proof')
        r=b.op
        if r not in ('proof/necessary-interval','proof/restrict-carrier','proof/refine-carriers','proof/refined-evaluate'):
            return super().check(t,w)
        m.pay('obligation_check')
        if r=='proof/necessary-interval':
            x,i,j=O.need(t,'task/necessary-interval',3);q,=O.need(b,r,1)
            R.verify(a,x,idx(i),idx(j),a.value(q),m);out=q
        elif r=='proof/restrict-carrier':
            x,i,j=O.need(t,'task/restrict-carrier',3);q,=O.need(b,r,1)
            i,j=idx(i),idx(j)
            new=self.check(support(a,x,i,j),q)
            out=R.restrict(a,x,i,a.value(new),m)
        elif r=='proof/refine-carriers':
            x,=O.need(t,'task/refine-carriers',1);qs,=O.need(b,r,1)
            if qs.kind!='tuple' or not qs.args:raise Invalid('empty refinement')
            for q in qs.args:
                qt,_=O.need(q,'proof',2)
                x0,i,j=O.need(qt,'task/restrict-carrier',3)
                if x0 is not x:raise Invalid('foreign refinement constituent')
                x=self.check(restriction(a,x,idx(i),idx(j)),q)
            out=x
        else:
            x,env=O.need(t,'task/evaluate',2);rp,ep=O.need(b,r,2)
            x=B.freeze_params(a,x,a.value(env))
            y=self.check(refinement(a,x),rp)
            if y is x:raise Invalid('identity refinement')
            out=self.check(evaluation(a,y),ep)
        self.cache[w]=(t,out)
        return out

class Engine(S.Engine):
    def __init__(self,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),strategies=(),mode='guided'):
        super().__init__(cap,seconds,catalogue,legacy_library,library,strategies,search=mode!='no-strategy')
        self.mode=mode;self.checker=Checker(self.a,self.m,self.already)
        self.evidence=[];self.active_refinement=set();self.refinement_depth=0
        self.ops.extend(self.a.call('capability',self.a.symbol(n),self.a.symbol('task/'+k),self.a.symbol(fn)) for n,k,fn in (
            ('necessary-interval','necessary-interval','interval'),
            ('restrict-carrier','restrict-carrier','restrict'),
            ('refine-carriers','refine-carriers','refine')))
    def record(self,kind,*args):
        # Evidence is ordinary B data but never a trusted theorem.
        q=self.a.call('evidence/'+kind,*args,self.a.atom(self.m.paid))
        self.evidence.append(q);self.stats['evidence_'+kind]+=1
        return q
    def interval(self,t):
        a=self.a;x,i,j=O.need(t,'task/necessary-interval',3)
        v=R.propose(a,x,idx(i),idx(j),self.m)
        return B.proof(a,t,'necessary-interval',a.datum(v))
    def restrict(self,t):
        a=self.a;x,i,j=O.need(t,'task/restrict-carrier',3)
        # The operation is incomplete until the missing premise is proved.
        need=support(a,x,idx(i),idx(j))
        ev=self.record('missing-premise',t,need)
        _,p=self.subtask(need)
        self.record('discharged-premise',ev,p)
        return B.proof(a,t,'restrict-carrier',p)
    def refine(self,t):
        a=self.a;m=self.m;x,=O.need(t,'task/refine-carriers',1)
        proofs=[]
        while True:
            try:
                _,ds,_=R.parts(a,x,m)
                choices=list(R.indices(a,x,m))
            except B.REJECT:break
            best=None
            # All polynomial conjunct/coordinate pairs are considered. No
            # failure-label-to-strategy table. Size reduction is only a
            # greedy priority heuristic; replay checks every used edge.
            for i,j in choices:
                candidate=restriction(a,x,i,j)
                try:
                    y,p=self.subtask(candidate)
                    try:
                        _,new,_=R.parts(a,y,m)
                        old_n=ds[i][1]-ds[i][0]+1
                        new_n=new[i][1]-new[i][0]+1
                    except B.REJECT:
                        old_n=ds[i][1]-ds[i][0]+1;new_n=0
                    # Compare ratios exactly; prefer greatest relative
                    # shrinkage, with deterministic enumeration tie-break.
                    if best is None or new_n*best[0]<best[1]*old_n:
                        best=(old_n,new_n,y,p)
                except B.REJECT as ex:
                    self.record('rejected-proposal',candidate,a.atom(str(ex)[:160]))
            if best is None:break
            _,n,x,p=best;proofs.append(p);self.stats['chosen_restrictions']+=1
            if n==0:break
        if not proofs:raise Invalid('no checked strict carrier restriction')
        return B.proof(a,t,'refine-carriers',a.seq(*proofs))
    def try_refinement(self,t,trigger):
        a=self.a;m=self.m;x,env=O.need(t,'task/evaluate',2);x=B.freeze_params(a,x,a.value(env))
        if x in self.active_refinement or self.refinement_depth:raise Invalid('recursive refinement already active')
        cap=m.cap
        self.active_refinement.add(x);self.refinement_depth+=1
        try:
            ev=self.record('observed-rejection' if trigger is not None else 'unconditional-proposal',t,a.atom(trigger))
            job=refinement(a,x)
            self.record('opened-obligation',ev,job)
            # Protect competing original evaluation and legacy fallback.
            # This is a disclosed fixed host allocation, not learned.
            m.cap=m.paid+max(1,(cap-m.paid)//3)
            try:y,rp=self.subtask(job)
            finally:m.cap=cap
            self.record('checked-refinement',rp)
            m.cap=m.paid+max(1,2*(cap-m.paid)//3)
            try:_,ep=self.subtask(evaluation(a,y))
            finally:m.cap=cap
            return B.proof(a,t,'refined-evaluate',rp,ep)
        except U.Stop as ex:
            self.stats['refinement_budget_exhausted']+=1
            if time.monotonic()>=m.deadline:raise
            raise U.Unsupported('refinement allocation: '+str(ex))
        finally:
            m.cap=cap;self.active_refinement.remove(x);self.refinement_depth-=1
    def eval_reduce(self,t):
        if self.mode=='unguided' and not self.refinement_depth:
            try:return self.try_refinement(t,None)
            except B.REJECT:pass
        try:return super().eval_reduce(t)
        except B.REJECT as ex:
            if self.mode=='unguided' or self.refinement_depth:raise
            # Exact task + observed rejection: not an assertion of
            # impossibility. The restriction contract generates its own
            # needed premise independent of the diagnostic label.
            return self.try_refinement(t,str(ex)[:250])

def solve(d,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),strategies=(),mode='guided'):
    start=time.monotonic();d=M.normalize(d);en=None
    r=dict(status='unresolved',verified=False,chosen='obligation',task_digest=M.digest(d),mode=mode)
    try:
        en=Engine(cap,seconds,catalogue,legacy_library,library,strategies,mode);t=B.mission_task(en.a,d)
        v,w=en.solve(t);cert=en.a.pack(w);answer=E.norm(en.a.value(v))
        r.update(status=en.history[-1]['status'] if d['kind']=='construct' else 'certified_exact',verified=True,answer=answer,certificate=cert)
    except (U.Stop,*B.REJECT) as ex:r['reason']=str(ex)
    if en is not None:
        try:r['evidence']=en.a.pack(en.a.seq(*en.evidence))
        except U.Stop:r['evidence_export_exhausted']=True
        r.update(total_paid=en.m.paid,elapsed=time.monotonic()-start,B_stats=dict(en.stats),B_trace=en.trace,B_nodes=len(en.a.rows),inherited=en.history,work=dict(en.m.count))
    return r

def verify(d,cert,cap,deadline):
    m=U.Meter(cap,deadline);a=O.Arena(m);t=B.mission_task(a,d);w=a.unpack(cert)
    v=Checker(a,m).check(t,w);return a.value(v),m.paid

def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--out',required=True);p.add_argument('--cap',type=int,default=300000);p.add_argument('--seconds',type=float,default=6);p.add_argument('--catalogue');p.add_argument('--legacy-library');p.add_argument('--library');p.add_argument('--strategies');p.add_argument('--mode',choices=('guided','unguided','no-strategy'),default='guided')
    a=p.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    E.dump(a.out,solve(E.read(a.input),a.cap,a.seconds,E.read(a.catalogue) if a.catalogue else None,E.read(a.legacy_library) if a.legacy_library else (),E.read(a.library) if a.library else (),E.read(a.strategies) if a.strategies else (),a.mode))
if __name__=='__main__':main()
