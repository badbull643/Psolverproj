"""V196: scoped B capability admission, B offers on the V191 agenda.
Legacy solver and all native B candidates share V191's single meter.
V132 rigid path index screens the *new* activation scope only.
"""
import argparse,collections,math,time
from . import (base_engine as B,base_objects as O,strategy_engine as S,
               obligation_engine as V,capability_engine as C,discovery_engine as D,
               discovery_rules as DR,dispatch as X,terms as T,reasoning as R,
               mission as M,mission_engine as E,residual_unified as U)
Invalid=B.Invalid

def admission(term,m):
    """Exact syntactic scope for extra B offers; not a theorem about whether
    V189 can lower any other carrier to integer coordinates.
    Inherited search is never suppressed by this index.
    """
    m.pay('admission_root')
    if term.op not in ('count','exists','forall','total','minimum','maximum') or len(term.args) not in (3,4):
        return False,'nonaggregate'
    dom=term.args[1]
    if not isinstance(dom,T.Node):return False,'foreign carrier'
    h=T.Node(X.META,'hole')
    integer=T.Node('dom_integers',h,h)
    if dom.op=='dom_tuples' and dom.args:
        pattern=T.Node('dom_tuples',*(integer for _ in dom.args))
    else:pattern=integer
    # Index only the shallow *carrier operator skeleton*. Bounds are
    # intentionally wildcards, avoiding traversal of their expression DAG.
    if dom.op=='dom_tuples':
        skeleton=T.Node(dom.op,*(T.Node(z.op,*(h for _ in z.args)) if isinstance(z,T.Node) else z for z in dom.args))
    else:skeleton=T.Node(dom.op,*(h for _ in dom.args))
    stats=X.counters();ix=X.Index(stats);ix.add(0,skeleton);match=ix.match(pattern)
    m.pay('admission_index',stats['indexed_features']+stats['index_lookups'])
    if not match:return False,'rigid carrier mismatch'
    # Scope is plain direct-carrier aggregates. Unknown and nested body
    # tasks retain the complete old native/inherited route.
    for body in term.args[2:]:
        for z in T.walk(body):
            m.pay('admission_body')
            if z.op in T.BINDERS:return False,'nested aggregate'
    return True,'direct integer carrier'

class UnifiedAgenda(D.Agenda):
    """Use the actual V191 open/wait/settle/check/scheduling implementation.
    B jobs occupy its existing checked-result (legacy) endpoint, distinguished
    by arg/trace metadata. No second agenda, no nested U.Meter patch.
    """
    def __init__(self,en,t,d,cap,deadline,mode):
        super().__init__(d,cap,deadline,en.catalogue,library=en.legacy_library)
        self.en=en;self.t=t;self.mode=mode;self.root_node=None;self.seen=set()
        self.bm=None
    def event(self,event,j=None,**kwargs):
        if j is not None and j.rule=='legacy' and isinstance(j.arg,str) and j.arg.startswith('B/'):
            kwargs['B_worklet']=j.arg
            self.stats['B_'+event+':'+j.arg]+=1
        super().event(event,j,**kwargs)
    def bjob(self,label,estimate,fn,checked_prefix=False):
        # Like V191's check-job priority, a candidate with a checked
        # equivalent-representation prefix is more advanced than a purely
        # speculative route. Less priority than a completed proof; the
        # ordinary rank/paid aging still lets other jobs compete.
        v=self.priority(estimate)-(self.cap//8 if checked_prefix else 0)
        return self.job(self.root_node,'legacy','B/'+label,v,fn)
    def open(self,kind,data,key,priority,root=False):
        n=super().open(kind,data,key,priority,root)
        if root:
            self.root_node=n
            self.bjob('expand-original',8,lambda:self.expand(self.t))
            self.bjob('refine',4,self.refine)
        return n
    def success(self,w):
        self.en.checker.check(self.t,w)
        return dict(status='certified_exact',verified=True,chosen='native-B',B_proof=w)
    def expand(self,q,rp=None):
        en=self.en;a=en.a;m=en.m
        # All lowering and instantiation happens inside a V191 worklet.
        for c in en.contracts:
            for o,cost in C.offers(a,q,m,c):
                need=o.args[2];key=(q,need)
                if key in self.seen:continue
                self.seen.add(key);en.record('partially-bound-offer',o)
                def fire(o=o,need=need,q=q,rp=rp):
                    w=B.proof(a,q,'fibre-evaluate',o,B.proof(a,need,'fibre'))
                    if rp is not None:w=B.proof(a,self.t,'refined-evaluate',rp,w)
                    return self.success(w)
                # V190/V191 finite_rules estimate 4*outer rows. V195
                # exported cost is 64*outer rows; recover archived prior.
                self.bjob('transported-fibre' if rp is not None else 'original-fibre',max(2,cost//16),fire,checked_prefix=rp is not None)
        return dict(verified=False,reason='offers expanded')
    def refine(self):
        en=self.en;a=en.a
        x,env=O.need(self.t,'task/evaluate',2);x=B.freeze_params(a,x,a.value(env))
        y,rp=en.subtask(V.refinement(a,x))
        en.record('checked-refinement',rp)
        q=V.evaluation(a,y)
        self.bjob('expand-restricted',8,lambda:self.expand(q,rp))
        def child():
            d=B.mission(a,q);term=R.decode(d['term']);p=d['parameters']
            value,program=self.need('closed',(term,p),('B-restricted',M.digest(d)))
            # V191's local_check settles the exact child and validates value.
            # Bind its checked internal program as an ordinary B inherited proof.
            cert=dict(kind='v191_discovery',task_digest=M.digest(d),program=program,value=R.encode(value))
            answer=E.norm(value)
            w=B.proof(a,q,'inherited',a.atom('discover'),a.datum(cert),a.datum(answer))
            en.already[w]=answer
            return self.success(B.proof(a,self.t,'refined-evaluate',rp,w))
        self.bjob('restricted-inherited',16,child)
        return dict(verified=False,reason='checked representation expanded')

class Engine(C.Engine):
    def __init__(self,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),strategies=(),mode='shared'):
        super().__init__(cap,seconds,catalogue,legacy_library,library,strategies,'retained')
        self.mode196=mode;self.admissions=[];self.shared_attempted=set();self.agendas=[]
    def use_agenda(self,t,d):
        a=self.a;old=self.m;remaining=old.cap-old.paid
        ag=UnifiedAgenda(self,t,d,remaining,old.deadline,self.mode196)
        # All B payments through one V191 meter. Its per-worklet suspension
        # uses ag.parent and the same agenda cap/count as every legacy job.
        m=ag.meter();self.m=a.m=self.checker.m=m
        self.shared_attempted.add(t)
        try:
            r=ag.run(R.decode(d['term']),d['parameters'])
        finally:
            self.m=a.m=self.checker.m=old
            # Reconcile exact shared work once, preserving external ledger.
            old.paid+=ag.paid;old.count.update(ag.count)
        bproof=r.pop('B_proof',None)
        self.agendas.append(r['agenda'])
        self.history.append({k:r.get(k) for k in ('chosen','status','reason','total_paid')})
        if not r.get('verified'):raise U.Unsupported(r.get('reason','shared agenda unresolved'))
        if bproof is not None:return bproof
        w=B.proof(a,t,'inherited',a.atom(r['chosen']),a.datum(r['certificate']),a.datum(r.get('answer')))
        self.already[w]=r.get('answer');return w
    def eval_reduce(self,t):
        try:return S.Engine.eval_reduce(self,t)
        except B.REJECT as ex:
            if self.refinement_depth:raise
            d=B.mission(self.a,t);term=R.decode(d['term'])
            allowed,reason=admission(term,self.m)
            self.admissions.append(dict(admitted=allowed,reason=reason,paid=self.m.paid))
            self.stats['admission_'+('yes' if allowed else 'no')]+=1
            if not allowed and self.mode196!='unfiltered':
                # Exact V194 route for non-admitted tasks, including its
                # ability to use inherited methods. Only optional extras off.
                return self.try_refinement(t,str(ex)[:250])
            if self.mode196=='admission-only':
                try:return C.Portfolio(self,t,'retained').run_b()
                except B.REJECT:return self.try_refinement(t,str(ex)[:250])
            return self.use_agenda(t,d)
    def inherited(self,t):
        if t in self.shared_attempted:raise U.Unsupported('inherited agenda already attempted in shared ledger')
        return super().inherited(t)

def solve(d,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),strategies=(),mode='shared'):
    start=time.monotonic();d=M.normalize(d);en=None
    r=dict(status='unresolved',verified=False,chosen='admission',task_digest=M.digest(d),mode=mode)
    try:
        en=Engine(cap,seconds,catalogue,legacy_library,library,strategies,mode);t=B.mission_task(en.a,d)
        v,w=en.solve(t);cert=en.a.pack(w);answer=E.norm(en.a.value(v))
        r.update(status=en.history[-1]['status'] if d['kind']=='construct' else 'certified_exact',verified=True,answer=answer,certificate=cert)
    except (U.Stop,*B.REJECT) as ex:r['reason']=str(ex)
    if en is not None:
        try:r['evidence']=en.a.pack(en.a.seq(*en.evidence))
        except U.Stop:r['evidence_export_exhausted']=True
        r.update(total_paid=en.m.paid,elapsed=time.monotonic()-start,B_stats=dict(en.stats),B_trace=en.trace,B_nodes=len(en.a.rows),inherited=en.history,work=dict(en.m.count),portfolios=en.portfolios,admissions=en.admissions,shared_agendas=en.agendas)
    return r

verify=C.verify

def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--out',required=True);p.add_argument('--cap',type=int,default=300000);p.add_argument('--seconds',type=float,default=6);p.add_argument('--catalogue');p.add_argument('--legacy-library');p.add_argument('--library');p.add_argument('--strategies');p.add_argument('--mode',choices=('shared','admission-only','unfiltered'),default='shared')
    a=p.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    E.dump(a.out,solve(E.read(a.input),a.cap,a.seconds,E.read(a.catalogue) if a.catalogue else None,E.read(a.legacy_library) if a.legacy_library else (),E.read(a.library) if a.library else (),E.read(a.strategies) if a.strategies else (),a.mode))
if __name__=='__main__':main()
