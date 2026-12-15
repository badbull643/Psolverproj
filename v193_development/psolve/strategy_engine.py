"""V193: B strategies as composable, executable, checked proof plans.
An agenda searches the reachable graph of equal-value B terms, not a
catalogue of problem-to-planner mappings. Steps and learned macros are
ordinary B objects. All execution/replay child goals use the B task interface.
"""
import argparse,collections,heapq,itertools,time
from fractions import Fraction as F
from . import base_engine as B,base_objects as O,base_ring as P,strategy_rules as R,mission as M,mission_engine as E,residual_unified as U
Invalid=B.Invalid
def step(a,name,path,i):return a.call('strategy/step',a.symbol(name),a.datum(path),a.atom(i))
def compose(a,p,q):return q if p is None else a.call('strategy/compose',p,q)
def context(a,path,p):return a.call('strategy/context',a.datum(path),p) if path else p
def path_value(a,p):
    if p.kind!='tuple' or any(z.kind!='atom' or type(z.atom) is not int or z.atom<0 for z in p.args):raise Invalid('invalid strategy path')
    return a.value(p)
def inspect(a,p,m):
    m.pay('strategy_static')
    if p.op=='strategy/step':
        name,path,i=O.need(p,p.op,3)
        if name.kind!='symbol' or name.atom not in R.RULES or path.kind!='tuple' or any(z.kind!='atom' or type(z.atom) is not int or z.atom<0 for z in path.args) or i.kind!='atom' or type(i.atom) is not int or i.atom<0:raise Invalid('invalid strategy step')
        return ((name.atom,a.value(path),i.atom),)
    if p.op=='strategy/compose':
        x,y=O.need(p,p.op,2);return inspect(a,x,m)+inspect(a,y,m)
    if p.op=='strategy/context':
        path,q=O.need(p,p.op,2);path=path_value(a,path);return tuple((name,path+sub,i) for name,sub,i in inspect(a,q,m))
    raise Invalid('foreign strategy object')
def valid_task(a,p):return B.req(a,'strategy-valid',p)
def name_task(a,p):return B.req(a,'name',a.call('claim',valid_task(a,p),a.atom(True)))
def run_task(a,t,p):return B.req(a,'strategy-run',t,p)
def rewrite_task(a,t,p):return B.req(a,'rewrite',t,p)
def finish_task(a,t):return B.req(a,'finish',t)
def scalar(a,o,xs,m):
    m.pay('strategy_scalar')
    vs=[a.value(x) for x in xs]
    if o in ('term/and','term/or','term/not'):
        if any(type(v) is not bool for v in vs):raise Invalid('Boolean primitive type')
        return a.atom(not vs[0] if o=='term/not' else (vs[0] and vs[1]) if o=='term/and' else (vs[0] or vs[1]))
    if any(type(v) not in (int,F) for v in vs):raise Invalid('numeric primitive type')
    if o in ('term/eq','term/ne','term/le','term/lt'):
        l,r=vs
        return a.atom({'term/eq':l==r,'term/ne':l!=r,'term/le':l<=r,'term/lt':l<r}[o])
    if o in ('term/mod','term/floordiv'):
        if any(type(v) is not int for v in vs) or vs[1]==0:raise Invalid('integer division')
        return a.atom(vs[0]%vs[1] if o=='term/mod' else vs[0]//vs[1])
    if o=='term/abs':return a.atom(abs(vs[0]))
    return a.atom(P.numeric(P.polynomial(a.call(o,*(P.const(a,v) for v in vs)),frozenset(),m)))
SCALAR_ARITY={**{('term/'+n):2 for n in ('add','sub','mul','div','pow','mod','floordiv','eq','ne','lt','le','and','or')},**{('term/'+n):1 for n in ('neg','abs','not')}}

class Checker(B.Checker):
    def check(self,t,w):
        a=self.a;m=self.m
        if w in self.cache:return super().check(t,w)
        t0,b=O.need(w,'proof',2)
        if t0 is not t:raise Invalid('foreign strategy proof')
        r=b.op
        if r not in ('proof/strategy-valid','proof/rewrite','proof/run-step','proof/run-compose','proof/run-context','proof/strategy-evaluate','proof/finish-ring','proof/finish-literal','proof/finish-compose'):return super().check(t,w)
        m.pay('strategy_check')
        if r=='proof/strategy-valid':
            p,=O.need(t,'task/strategy-valid',1)
            if b.args:raise Invalid('foreign strategy declaration payload')
            inspect(a,p,m);out=a.atom(True)
        elif r=='proof/rewrite':
            x,p=O.need(t,'task/rewrite',2)
            if b.args:raise Invalid('foreign rewrite payload')
            ops=inspect(a,p,m)
            if p.op!='strategy/step' or len(ops)!=1:raise Invalid('rewrite must be elementary')
            name,path,i=ops[0];out=R.apply(a,x,name,path,i,m)
            if out is x:raise Invalid('identity step')
        elif r=='proof/run-step':
            x,p=O.need(t,'task/strategy-run',2);q,=O.need(b,r,1)
            if p.op!='strategy/step':raise Invalid('run step mismatch')
            out=self.check(rewrite_task(a,x,p),q)
        elif r=='proof/run-compose':
            x,p=O.need(t,'task/strategy-run',2);u,v=O.need(p,'strategy/compose',2);q,s=O.need(b,r,2)
            y=self.check(run_task(a,x,u),q);out=self.check(run_task(a,y,v),s)
        elif r=='proof/run-context':
            x,p=O.need(t,'task/strategy-run',2);path,q=O.need(p,'strategy/context',2);w0,=O.need(b,r,1)
            path=path_value(a,path);z=R.at(x,path,m);y=self.check(run_task(a,z,q),w0)
            out=R.replace(a,x,path,lambda _:y,m)
        elif r=='proof/finish-ring':
            x,=O.need(t,'task/finish',1);q,=O.need(b,r,1)
            y=self.check(B.req(a,'reduce',x,B.declare(a,())),q)
            out=a.atom(P.numeric(P.polynomial(y,frozenset(),m)))
        elif r=='proof/finish-literal':
            x,=O.need(t,'task/finish',1);v,=O.need(x,'term/const',1)
            if b.args or v.kind!='atom' or type(v.atom) not in (bool,int,F):raise Invalid('literal finish')
            out=v
        elif r=='proof/finish-compose':
            x,=O.need(t,'task/finish',1);qs,=O.need(b,r,1)
            if x.op not in SCALAR_ARITY or len(x.args)!=SCALAR_ARITY[x.op] or qs.kind!='tuple' or len(qs.args)!=len(x.args):raise Invalid('scalar composition')
            args=[self.check(finish_task(a,z),q) for z,q in zip(x.args,qs.args)]
            out=scalar(a,x.op,args,m)
        else:
            x,env=O.need(t,'task/evaluate',2);p,np,rp,ep=O.need(b,r,4)
            x=B.freeze_params(a,x,a.value(env));self.check(name_task(a,p),np)
            y=self.check(run_task(a,x,p),rp)
            out=self.check(finish_task(a,y),ep)
        self.cache[w]=(t,out);return out

class Engine(B.Engine):
    def __init__(self,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),strategies=(),search=True):
        super().__init__(cap,seconds,catalogue,legacy_library,library)
        self.checker=Checker(self.a,self.m,self.already)
        self.strategy_rows=strategies;self.strategy_library=None;self.strategy_names={};self.search=search
        self.ops.extend(self.a.call('capability',self.a.symbol(n),self.a.symbol('task/'+k),self.a.symbol(fn)) for n,k,fn in (
            ('strategy-valid','strategy-valid','strategy_valid'),('elementary-rewrite','rewrite','rewrite'),('execute-strategy','strategy-run','run_strategy'),('finish-literal','finish','finish_literal'),('finish-ring','finish','finish_ring'),('finish-compose','finish','finish_compose')))
    def strategy_valid(self,t):
        return B.proof(self.a,t,'strategy-valid')
    def rewrite(self,t):
        return B.proof(self.a,t,'rewrite')
    def run_strategy(self,t):
        a=self.a;x,p=O.need(t,'task/strategy-run',2)
        if p.op=='strategy/step':
            _,q=self.subtask(rewrite_task(a,x,p));return B.proof(a,t,'run-step',q)
        if p.op=='strategy/context':
            path,q=O.need(p,p.op,2);z=R.at(x,path_value(a,path),self.m)
            _,w=self.subtask(run_task(a,z,q));return B.proof(a,t,'run-context',w)
        u,v=O.need(p,'strategy/compose',2);y,q=self.subtask(run_task(a,x,u));_,r=self.subtask(run_task(a,y,v))
        return B.proof(a,t,'run-compose',q,r)
    def finish_literal(self,t):
        return B.proof(self.a,t,'finish-literal')
    def finish_ring(self,t):
        a=self.a;x,=O.need(t,'task/finish',1)
        _,q=self.subtask(B.req(a,'reduce',x,B.declare(a,())))
        return B.proof(a,t,'finish-ring',q)
    def finish_compose(self,t):
        a=self.a;x,=O.need(t,'task/finish',1)
        if x.op not in SCALAR_ARITY or len(x.args)!=SCALAR_ARITY[x.op]:raise Invalid('unsupported scalar primitive')
        qs=[self.subtask(finish_task(a,z))[1] for z in x.args]
        return B.proof(a,t,'finish-compose',a.seq(*qs))
    def load_strategies(self):
        if self.strategy_library is not None:return self.strategy_library
        a=self.a;self.strategy_library=[]
        for wire in self.strategy_rows:
            try:
                w=a.unpack(wire);t,_=O.need(w,'proof',2);c,=O.need(t,'task/name',1);q,v=O.need(c,'claim',2);p,=O.need(q,'task/strategy-valid',1)
                if t is not name_task(a,p):raise Invalid('not a guarded strategy definition')
                self.checker.check(t,w)
                self.strategy_library.append(p);self.memo[t]=(self.checker.check(t,w),w)
            except B.REJECT:self.stats['rejected_strategy_library']+=1
        return self.strategy_library
    def evaluate_plan(self,t,x,p,y):
        a=self.a;m=self.m
        z,ep=self.subtask(finish_task(a,y))
        # Search prediction is not trusted. Replay the composed plan as a
        # recursive child task, then bind the exact resulting B into proof.
        y0,rp=self.subtask(run_task(a,x,p))
        if y0 is not y:raise Invalid('strategy prediction differed')
        _,np=self.subtask(name_task(a,p))
        w=B.proof(a,t,'strategy-evaluate',p,np,rp,ep)
        self.checker.check(t,w)
        self.strategy_names[p]=np
        self.stats['strategy_named']+=1
        lib=set(self.strategy_library or ())
        def used(q):
            if q in lib:return 1
            return sum(used(z) for z in q.args) if q.op in ('strategy/compose','strategy/context') else 0
        n=used(p);self.stats['strategy_learned_uses']+=n
        self.stats['strategy_steps']+=len(inspect(a,p,m))
        return w
    def open_count(self,t):
        """Priority only: remaining nontrivial binders. No state is excluded."""
        k=0
        for _,z in R.nodes(t,self.m):
            if z.op in ('term/count','term/exists','term/forall'):k+=1
            elif z.op=='term/total':
                try:
                    g=z.args[3]
                    if not (g.op=='term/const' and R.lit(g) is True):k+=len(R.flatten(g,self.m))
                except B.REJECT:k+=1
        return k
    def eval_reduce(self,t):
        try:return super().eval_reduce(t)
        except B.REJECT as original:
            if not self.search:raise
            a=self.a;m=self.m;x,env=O.need(t,'task/evaluate',2);x=B.freeze_params(a,x,a.value(env))
            # Protect the retained capabilities from starvation. One
            # ledger, temporary allocation; unused work returns to fallback.
            cap=m.cap;m.cap=m.paid+max(1,(cap-m.paid)//3)
            try:return self.plan(t,x)
            except U.Stop as e:
                self.stats['strategy_allocation_exhausted']+=1
                if time.monotonic()>=m.deadline:raise
                raise U.Unsupported('strategy allocation: '+str(e))
            except B.REJECT as e:raise U.Unsupported('B planning: '+str(e)+'; native: '+str(original))
            finally:m.cap=cap
    def plan(self,t,x):
        a=self.a;m=self.m;seq=itertools.count();agenda=[];seen={x};lib=None
        # Each agenda state carries the object denoting its path. Every
        # elementary matching law contributes possible outgoing edges.
        heapq.heappush(agenda,(self.open_count(x),0,next(seq),x,None))
        while agenda:
            m.pay('strategy_agenda');_,depth,_,term,program=heapq.heappop(agenda)
            self.stats['strategy_expanded']+=1
            # The native endpoint accepts only unguarded ring expressions.
            # Still expand after a failed endpoint; no fixed chain.
            if program is not None:
                try:
                    if self.open_count(term)==0:return self.evaluate_plan(t,x,program,term)
                except B.REJECT:self.stats['strategy_endpoint_rejected']+=1
            primitive=iter(R.candidates(a,term,m))
            first=next(primitive,None)
            if lib is None and first is not None:lib=self.load_strategies()
            # Imported programs are macro edges; if their guards do not
            # match the current term, reject them. They can also be extended
            # by newly generated primitive operations at subsequent states.
            for macro in lib or ():
                ops=inspect(a,macro,m);name,sub,i=ops[0]
                for path,node in R.nodes(term,m):
                    try:
                        # Cheap first-guard screen; the actual execution is
                        # independently checked and may still reject.
                        target=R.at(node,sub,m)
                        if target.op not in R.RULE_INPUTS[name]:continue
                        R.RULES[name](a,target,i,m)
                        m.pay('strategy_macro_attempt')
                        lifted=context(a,path,macro)
                        y,_=self.subtask(run_task(a,term,lifted))
                        if y is term or y in seen:continue
                        seen.add(y);q=compose(a,program,lifted)
                        self.stats['strategy_macro_edges']+=1
                        if path:self.stats['strategy_context_macros']+=1
                        heapq.heappush(agenda,(self.open_count(y),depth+len(ops),next(seq),y,q))
                    except B.REJECT:self.stats['strategy_macro_rejected']+=1
            if first is not None:
                for name,path,i,y in itertools.chain((first,),primitive):
                    if y in seen:self.stats['strategy_merged']+=1;continue
                    seen.add(y);q=compose(a,program,step(a,name,path,i))
                    self.stats['strategy_edges']+=1
                    heapq.heappush(agenda,(self.open_count(y),depth+1,next(seq),y,q))
        raise U.Unsupported('strategy graph exhausted')
    def export_strategies(self):
        return [self.a.pack(w) for w in self.strategy_names.values()]

def solve(d,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),strategies=(),search=True):
    start=time.monotonic();d=M.normalize(d);en=None
    r=dict(status='unresolved',verified=False,chosen='strategy',task_digest=M.digest(d))
    try:
        en=Engine(cap,seconds,catalogue,legacy_library,library,strategies,search);t=B.mission_task(en.a,d);v,w=en.solve(t)
        cert=en.a.pack(w);answer=E.norm(en.a.value(v))
        r.update(status=en.history[-1]['status'] if d['kind']=='construct' else 'certified_exact',verified=True,answer=answer,certificate=cert)
    except (U.Stop,*B.REJECT) as ex:r['reason']=str(ex)
    if en is not None:r.update(total_paid=en.m.paid,elapsed=time.monotonic()-start,B_stats=dict(en.stats),B_trace=en.trace,B_nodes=len(en.a.rows),inherited=en.history,work=dict(en.m.count))
    return r
def verify(d,cert,cap,deadline):
    m=U.Meter(cap,deadline);a=O.Arena(m);t=B.mission_task(a,d);w=a.unpack(cert);v=Checker(a,m).check(t,w);return a.value(v),m.paid

def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--out',required=True);p.add_argument('--cap',type=int,default=300000);p.add_argument('--seconds',type=float,default=6);p.add_argument('--catalogue');p.add_argument('--legacy-library');p.add_argument('--library');p.add_argument('--strategies');p.add_argument('--no-search',action='store_true');a=p.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    E.dump(a.out,solve(E.read(a.input),a.cap,a.seconds,E.read(a.catalogue) if a.catalogue else None,E.read(a.legacy_library) if a.legacy_library else (),E.read(a.library) if a.library else (),E.read(a.strategies) if a.strategies else (),not a.no_search))
if __name__=='__main__':main()
