"""V205 lean execution: acquired B rules only; no inherited adapters."""
import argparse,collections,time,json
from pathlib import Path
from fractions import Fraction
from . import base_engine as B,base_objects as O,base_ring as P,cross_checker as C,recursive_polynomial as G,square_objects as X,learned_dispatch as V,mission as M,residual_unified as U
from . import migrated as Migrate, semantic as Semantic, compact as Compact, symbolic as Symbolic, symbolic_fibre as Fibre
Invalid=B.Invalid
# Only local proposal operations; none invokes a child solver or supplies proof.
PRIMITIVES=('point-candidates','ordered-context','generator-combinations','coefficient-obligations','residual-obligation','linear-candidates','ring-zero','square-candidates','identity-obligation')
LOCAL={
 'freeze-obligation':Migrate.frozen,'sum-body':Migrate.sum_body,'sum-family':Migrate.sum_family,
 'sum-bound':Migrate.sum_bound,'ring-normal':Migrate.ring_normal,'potential-candidate':Migrate.candidate,
 'name-obligation':Migrate.named,'claim-obligation':Migrate.claim,'empty-sum':Migrate.empty,
 'semantic-root':Semantic.root,'semantic-prepare':Semantic.prepare,'semantic-complete':Semantic.complete,
 'compact-partition':Compact.partition,'compact-tables':Compact.table_tasks,'compact-contract-task':Compact.contract_task,'compact-order':Compact.order,'symbolic-statistic-task':Symbolic.statistic_task,'symbolic-order':Symbolic.order,'symbolic-fibre-plan':Fibre.plan}
METERED={'sum-body','sum-family','sum-bound','ring-normal','potential-candidate','empty-sum','semantic-complete','compact-partition','compact-tables','compact-contract-task','compact-order','symbolic-statistic-task','symbolic-order','symbolic-fibre-plan'}
class Engine:
    def __init__(self,cap,seconds,rows,mode='learned'):
        self.m=U.Meter(cap,time.monotonic()+seconds);self.a=O.Arena(self.m)
        self.checker=C.Checker(self.a,self.m);self.memo={};self.active=set();self.dispatch_stats=collections.Counter()
        if mode=='primitive-only':rows=[r for r in rows if r['primitive_only']]
        if mode=='empty':rows=[]
        primitives=dict(zip(PRIMITIVES,(self.points,self.ordered_context,self.generator_combinations,self.coefficient_obligations,self.residual_obligation,self.linear_candidates,self.ring_zero,self.square_candidates,self.identity_obligation)))
        def adapt(k,fn):
            def run(*args):yield fn(self.a,*args,self.m) if k in METERED else fn(self.a,*args)
            return run
        primitives.update({k:adapt(k,fn) for k,fn in LOCAL.items()})
        self.dispatch=V.Dispatch(self,rows,primitives)
        self.used=collections.Counter();self.events=[]
    def subtask(self,t):return self.solve(t)
    def solve(self,t):
        self.m.pay('B_task')
        if t in self.memo:self.dispatch_stats['memo']+=1;return self.memo[t]
        if t in self.active:raise Invalid('cyclic task')
        self.active.add(t)
        try:
            for rule,state in self.dispatch.candidates(t):
                n=rule.args[0].atom;self.m.pay('B_proposal')
                for w in self.dispatch.advance(state):
                    try:v=self.checker.check(t,w)
                    except B.REJECT:self.dispatch_stats['proof_rejected']+=1;continue
                    self.memo[t]=(v,w);self.dispatch_stats['accepted']+=1;self.used[n]+=1
                    if len(self.events)<200:self.events.append(dict(name=n,task=t.op,proof=w.args[1].op))
                    return v,w
            raise U.Unsupported('no acquired checked capability')
        finally:self.active.remove(t)
    def points(self,root):
        for p in G.proposals(G.Context(B.mission(self.a,root),self.m),self.m):yield self.a.datum(p)
    def ordered_context(self,root,point):yield X.context(self.a,root,point,self.m)
    def generator_combinations(self):
        for plan in G.plans(self.m):yield C.C.plan_obj(self.a,plan)
    def coefficient_obligations(self,ctx,po):
        a=self.a;m=self.m;plan=C.C.plan_value(a,po)
        _,_,_,_,cols,rhs=X.coefficient_data(a,ctx,plan,m)
        for ids in X.fit_subsets(cols,rhs,m):yield X.fit_task(a,cols,rhs,ids)
    def residual_obligation(self,ctx,po,coeff,weights):
        a=self.a;m=self.m;plan=C.C.plan_value(a,po);_,_,ids=X.fit_data(a,coeff)
        r,s,_=X.residual(a,ctx,plan,ids,a.value(weights),m)
        if 'square' not in plan and X.ring(a,r,s,m):return
        yield X.square_task(a,r,s)
    def linear_candidates(self,t):yield self.a.datum(X.propose_fit(self.a,t,self.m))
    def ring_zero(self,p,s):yield self.a.atom(not X.ring(self.a,p,s,self.m))
    def square_candidates(self,p,s):yield from X.prefix_candidates(self.a,p,s,self.m)
    def identity_obligation(self,p,c,sq,rest,s):yield X.identity(self.a,p,c,sq,rest,s)

def solve(d,rows,cap=300000,seconds=6,mode='learned'):
    begin=time.monotonic();d=M.normalize(d);en=None
    r=dict(status='unresolved',verified=False,chosen='lean',task_digest=M.digest(d),mode=mode)
    try:
        en=Engine(cap,seconds,rows,mode);t=B.mission_task(en.a,d);v,w=en.solve(t);cert=en.a.pack(w);value=en.a.value(v)
        if type(value)is Fraction:value=int(value) if value.denominator==1 else str(value)
        r.update(status='certified_exact',verified=True,answer=value,certificate=cert)
    except (U.Stop,*B.REJECT) as ex:r['reason']=str(ex)
    if en is not None:
        try:r['dispatch_objects']=en.a.pack(en.a.seq(*en.dispatch.samples))
        except U.Stop:r['dispatch_export_exhausted']=True
        r.update(total_paid=en.m.paid,elapsed=time.monotonic()-begin,work=dict(en.m.count),dispatch_stats=dict(en.dispatch_stats),learned_hits=dict(en.used),learned_events=en.events,B_nodes=len(en.a.rows))
    return r
def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--out',required=True);p.add_argument('--library',required=True);p.add_argument('--mode',choices=('learned','primitive-only','empty'),default='learned');p.add_argument('--cap',type=int,default=300000);p.add_argument('--seconds',type=float,default=6);a=p.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    rows=json.loads(Path(a.library).read_text());d=json.loads(Path(a.input).read_text())
    Path(a.out).write_text(json.dumps(solve(d,rows,a.cap,a.seconds,a.mode),indent=1,sort_keys=True)+'\n')
if __name__=='__main__':main()
