"""V203: actual B recursive square and linear coefficient obligations.
V202 fixed extraction and flat ordered proof construction are absent.
V192 B ring equality is the exact algebra authority; V191 shared agenda
retained. Numeric witness/literal lowering are still native backends.
"""
import argparse,collections,time
from . import (base_engine as B,base_objects as O,base_ring as P,partition_engine as Parent,
 strategy_engine as S,discovery_engine as D,recursive_polynomial as G,square_objects as X,
 capability_learning as L,mission as M,mission_engine as E,reasoning as R,residual_unified as U)
Invalid=B.Invalid
def attainment(a,t):return B.req(a,'attained-extremum',t)
def inequality(a,t,p):return B.req(a,'nonnegative',t,a.datum(p))
def plan_obj(a,plan):return a.call('definition/cone-plan',a.datum(plan),a.atom(G.plan_name(plan)))
def plan_value(a,node):
    p,n=O.need(node,'definition/cone-plan',2);p=G.validate_plan(a.value(p))
    if n.atom!=G.plan_name(p):raise Invalid('plan name')
    return p
class Checker(Parent.Checker):
    def check(self,t,w):
        if w in self.cache:return super().check(t,w)
        a=self.a;m=self.m;t0,b=O.need(w,'proof',2)
        if t0 is not t:raise Invalid('foreign recursive proof')
        op=b.op
        if op=='proof/nonnegative-linear':
            weights,=O.need(b,op,1);out=X.verify_fit(a,t,a.value(weights),m)
        elif op=='proof/square-leading':
            p,s=O.need(t,'task/square-leading',2)
            if b.args:raise Invalid('leading proof payload')
            out=a.atom(X.leading_ok(X.ring(a,p,s,m),X.variables(a,s),m))
        elif op=='proof/square-zero':
            p,s=O.need(t,'task/square-decompose',2)
            if b.args or X.ring(a,p,s,m):raise Invalid('nonzero square leaf')
            out=a.atom(True)
        elif op=='proof/square-step':
            p,s=O.need(t,'task/square-decompose',2)
            child,eq=O.need(b,op,2)
            ct,_=O.need(child,'proof',2);rest,cs=O.need(ct,'task/square-decompose',2)
            et,_=O.need(eq,'proof',2);lhs,rhs,es=O.need(et,'task/equal',3)
            if lhs is not p or cs is not s or es is not s:raise Invalid('foreign square premise')
            term,rr=O.need(rhs,'term/add',2);c,power=O.need(term,'term/mul',2);sq,ex=O.need(power,'term/pow',2)
            if rr is not rest or ex is not P.const(a,2):raise Invalid('square identity shape')
            c0=P.numeric(P.polynomial(c,frozenset(),m))
            if type(c0) not in (int,X.F) or c0<=0:raise Invalid('square weight')
            pp=X.ring(a,p,s,m);rp=X.ring(a,rest,s,m);vs=X.variables(a,s)
            if not pp or (rp and X.key(X.leading(rp,vs,m),vs)>=X.key(X.leading(pp,vs,m),vs)):
                raise Invalid('non-descending residual')
            if self.check(et,eq) is not a.atom(True) or self.check(ct,child) is not a.atom(True):raise Invalid('unproved square premise')
            out=a.atom(True)
        elif op=='proof/recursive-cone':
            root,point=O.need(t,'task/nonnegative',2);po,fit,child=O.need(b,op,3)
            plan=plan_value(a,po);ctx=X.context(a,root,point,m)
            _,scope,_,_,cols,rhs=X.coefficient_data(a,ctx,plan,m)
            ft,_=O.need(fit,'proof',2);_,_,ids= X.fit_data(a,ft)
            if ft is not X.fit_task(a,cols,rhs,ids):raise Invalid('foreign coefficient obligation')
            weights=a.value(self.check(ft,fit))
            residual,s,_=X.residual(a,ctx,plan,ids,weights,m)
            if s is not scope:raise Invalid('foreign scope')
            if 'square' not in plan and X.ring(a,residual,s,m):raise Invalid('unexpected square residual')
            if self.check(X.square_task(a,residual,s),child) is not a.atom(True):raise Invalid('unproved residual')
            out=ctx.args[-1]
        elif op=='proof/recursive-attained':
            root,=O.need(t,'task/attained-extremum',1);child,=O.need(b,op,1)
            ct,_=O.need(child,'proof',2);r,_=O.need(ct,'task/nonnegative',2)
            if r is not root:raise Invalid('foreign attainment obligation')
            out=self.check(ct,child)
        elif op=='proof/recursive-evaluate':
            child,=O.need(b,op,1);out=self.check(attainment(a,t),child)
        else:return super().check(t,w)
        m.pay('B_recursive_check');self.cache[w]=(t,out);return out
class Agenda(D.Agenda):
    def __init__(self,en,t,d,cap,deadline):
        super().__init__(d,cap,deadline,en.catalogue,library=en.legacy_library);self.en=en;self.t=t
    def open(self,kind,data,key,priority,root=False):
        n=super().open(kind,data,key,priority,root)
        if root:self.job(n,'legacy','B/recursive-attainment',self.priority(8),self.construct)
        return n
    def construct(self):
        en=self.en;a=en.a;t=attainment(a,self.t);en.record('missing-attainment-and-bound',t)
        _,p=en.subtask(t);w=B.proof(a,self.t,'recursive-evaluate',p);en.checker.check(self.t,w)
        return dict(status='certified_exact',verified=True,chosen='native-B',B_proof=w)
class Engine(Parent.Engine):
    def __init__(self,*args,mode='construct',square_library=(),**kw):
        super().__init__(*args,**kw);self.checker=Checker(self.a,self.m,self.already);self.mode203=mode
        self.recursive_stats=collections.Counter();self.plan_events=[];self.square_hits=[];self.square_schemes=[]
        for row in square_library:
            if row['name']!=L.name(row['scheme']):raise Invalid('foreign square scheme name')
            scheme=self.a.unpack(row['scheme']);O.need(scheme,'learned-scheme',2)
            self.square_schemes.append((row['name'],scheme))
        for n,k in [('attain','attained-extremum'),('nonnegative','nonnegative'),
                    ('square','square-decompose'),('square_leading','square-leading'),('coefficients','nonnegative-linear')]:
            self.ops.append(self.a.call('capability',self.a.symbol(n),self.a.symbol('task/'+k),self.a.symbol(n)))
    def coefficients(self,t):
        self.recursive_stats['coefficient_tasks']+=1
        weights=X.propose_fit(self.a,t,self.m);return B.proof(self.a,t,'nonnegative-linear',self.a.datum(weights))
    def square_leading(self,t):return B.proof(self.a,t,'square-leading')
    def square(self,t):
        a=self.a;m=self.m;p,s=O.need(t,'task/square-decompose',2)
        self.recursive_stats['square_tasks']+=1
        if not X.ring(a,p,s,m):
            self.recursive_stats['square_zero']+=1;return B.proof(a,t,'square-zero')
        v,ob=self.subtask(X.leading_task(a,p,s))
        if v is not a.atom(True):
            # Checked necessary condition for this *restricted* sum-of-squares
            # grammar, never a claim polynomial is globally negative.
            self.recursive_stats['leading_obstructions']+=1;self.record('checked-square-grammar-obstruction',ob)
            raise U.Unsupported('leading monomial cannot be positive square sum')
        if self.mode203=='no-recursion':raise U.Unsupported('square constructor removed')
        for candidate in X.prefix_candidates(a,p,s,m):
            c,sq,rest=O.need(candidate,'candidate/square',3);self.recursive_stats['square_candidates']+=1
            child=X.square_task(a,rest,s);eq=X.identity(a,p,c,sq,rest,s)
            self.record('coefficient-derived-square-candidate',candidate,child)
            try:
                _,ep=self.subtask(eq);_,cp=self.subtask(child)
                if self.mode203=='mined-only':
                    w=None
                    for name,scheme in self.square_schemes:
                        for proposal in L.apply(a,scheme,t,(cp,ep),m):
                            try:self.checker.check(t,proposal)
                            except B.REJECT:continue
                            w=proposal;self.square_hits.append(name);self.recursive_stats['mined_wrapper_hits']+=1;break
                        if w is not None:break
                    if w is None:raise U.Unsupported('no mined square wrapper')
                else:
                    w=B.proof(a,t,'square-step',cp,ep);self.checker.check(t,w)
                self.recursive_stats['square_steps']+=1;return w
            except B.REJECT:
                self.recursive_stats['square_rejected_candidates']+=1
        raise U.Unsupported('recursive square coefficient obligations unsolved')
    def attain(self,t):
        a=self.a;root,=O.need(t,'task/attained-extremum',1);q=G.Context(B.mission(a,root),self.m)
        for p in G.proposals(q,self.m):
            self.recursive_stats['point_proposals']+=1
            child=inequality(a,root,p);self.record('missing-ordered-identity',t,child)
            try:_,w=self.subtask(child)
            except B.REJECT:
                self.recursive_stats['rejected_points']+=1;continue
            return B.proof(a,t,'recursive-attained',w)
        raise U.Unsupported('no checked attaining recursive identity')
    def nonnegative(self,t):
        a=self.a;m=self.m;root,p=O.need(t,'task/nonnegative',2);ctx=X.context(a,root,p,m)
        self.record('literal-ordered-context',ctx)
        for plan in G.plans(m):
            self.recursive_stats['plan_proposals']+=1;po=plan_obj(a,plan)
            _,s,_,_,cols,rhs=X.coefficient_data(a,ctx,plan,m)
            for ids in X.fit_subsets(cols,rhs,m):
                coeff=X.fit_task(a,cols,rhs,ids);self.record('missing-coefficient-vector',coeff)
                try:
                    weights,fit=self.subtask(coeff);r,_,ass=X.residual(a,ctx,plan,ids,a.value(weights),m)
                    if 'square' not in plan and X.ring(a,r,s,m):continue
                    child=X.square_task(a,r,s);self.record('missing-square-residual',child,ass)
                    _,cp=self.subtask(child)
                    w=B.proof(a,t,'recursive-cone',po,fit,cp);self.checker.check(t,w)
                except B.REJECT as ex:
                    self.plan_events.append(dict(event='rejected',plan=plan,reason=str(ex)[:120]));continue
                self.record('checked-recursive-cone',po,w)
                self.recursive_stats['checked_cones']+=1
                self.plan_events.append(dict(event='checked',plan=plan,name=G.plan_name(plan),assumptions=len(ass.args)))
                return w
        raise U.Unsupported('no checked recursive cone')
    def eval_reduce(self,t):
        d=B.mission(self.a,t);term=R.decode(d['term'])
        if not G.probe(term):return super().eval_reduce(t)
        try:return S.Engine.eval_reduce(self,t)
        except B.REJECT as ex:
            if self.refinement_depth:raise
            self.record('observed-root-rejection',t,self.a.atom(str(ex)[:160]))
            return self.use_recursive(t,d)
    def use_recursive(self,t,d):
        a=self.a;old=self.m;ag=Agenda(self,t,d,old.cap-old.paid,old.deadline)
        m=ag.meter();self.m=a.m=self.checker.m=m;self.shared_attempted.add(t)
        try:r=ag.run(R.decode(d['term']),d['parameters'])
        finally:
            self.m=a.m=self.checker.m=old;old.paid+=ag.paid;old.count.update(ag.count)
        b=r.pop('B_proof',None);self.agendas.append(r['agenda']);self.history.append({k:r.get(k) for k in ('chosen','status','reason','total_paid')})
        if not r.get('verified'):raise U.Unsupported(r.get('reason','shared agenda unresolved'))
        if b is not None:return b
        w=B.proof(a,t,'inherited',a.atom(r['chosen']),a.datum(r['certificate']),a.datum(r.get('answer')));self.already[w]=r.get('answer');return w
def solve(d,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),strategies=(),learned=(),square_library=(),mode='construct'):
    start=time.monotonic();d=M.normalize(d);en=None
    r=dict(status='unresolved',verified=False,chosen='recursive',task_digest=M.digest(d),mode=mode)
    try:
        en=Engine(cap,seconds,catalogue,legacy_library,library,strategies,learned,square_library=square_library,mode=mode)
        t=B.mission_task(en.a,d);v,w=en.solve(t);cert=en.a.pack(w);answer=E.norm(en.a.value(v))
        r.update(status=en.history[-1]['status'] if d['kind']=='construct' else 'certified_exact',verified=True,answer=answer,certificate=cert)
    except (U.Stop,*B.REJECT) as ex:r['reason']=str(ex)
    if en is not None:
        try:r['evidence']=en.a.pack(en.a.seq(*en.evidence))
        except U.Stop:r['evidence_export_exhausted']=True
        r.update(total_paid=en.m.paid,elapsed=time.monotonic()-start,B_stats=dict(en.stats),B_trace=en.trace,B_nodes=len(en.a.rows),inherited=en.history,work=dict(en.m.count),portfolios=en.portfolios,admissions=en.admissions,shared_agendas=en.agendas,learned_hits=en.learned_hits,case_events=en.case_events,recursive_stats=dict(en.recursive_stats),plan_events=en.plan_events,square_hits=en.square_hits)
    return r
def verify(d,cert,cap,deadline):
    m=U.Meter(cap,deadline);a=O.Arena(m);t=B.mission_task(a,d);w=a.unpack(cert)
    v=Checker(a,m).check(t,w);return a.value(v),m.paid
def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--out',required=True);p.add_argument('--cap',type=int,default=300000);p.add_argument('--seconds',type=float,default=6);p.add_argument('--catalogue');p.add_argument('--legacy-library');p.add_argument('--library');p.add_argument('--strategies');p.add_argument('--learned');p.add_argument('--square-library');p.add_argument('--mode',choices=('construct','no-recursion','mined-only'),default='construct');a=p.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    def read(p,default=()):return E.read(p) if p else default
    E.dump(a.out,solve(E.read(a.input),a.cap,a.seconds,read(a.catalogue,None),read(a.legacy_library),read(a.library),read(a.strategies),read(a.learned),read(a.square_library),a.mode))
if __name__=='__main__':main()
