"""Strict zero-primitive worker: plain B object engine and immutable acquired catalogue."""
import argparse,collections,time,json
from pathlib import Path
from fractions import Fraction
from . import base_engine as B,base_objects as O,learned_dispatch as V,mission as M,residual_unified as U,semantic as S,structural_tasks as T
Invalid=B.Invalid
class Engine:
    def __init__(self,cap,seconds,rows,mode='learned'):
        self.m=U.Meter(cap,time.monotonic()+seconds);self.a=O.Arena(self.m)
        self.checker=B.Checker(self.a,self.m);self.memo={};self.active=set();self.dispatch_stats=collections.Counter()
        if mode=='primitive-only':rows=[r for r in rows if r['primitive_only']]
        if mode=='empty':rows=[]
        # Recovered lexical/task routing only; no specialised host mathematics.
        primitives={'freeze-obligation':lambda t:(T.frozen(self.a,t),),
                    'claim-obligation':lambda t:(T.claim(self.a,t),),
                    'semantic-root':lambda t:(S.root(self.a,t),)}
        primitives.update({'semantic-prepare':lambda t:(S.prepare(self.a,t),),
                           'semantic-complete':lambda t,v:(S.complete(self.a,t,v,self.m),)})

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
        r.update(host_registry_size=len(en.dispatch.primitives),host_registry=sorted(en.dispatch.primitives),denied_checker_ops=dict(en.checker.denied),total_paid=en.m.paid,elapsed=time.monotonic()-begin,work=dict(en.m.count),dispatch_stats=dict(en.dispatch_stats),learned_hits=dict(en.used),learned_events=en.events,B_nodes=len(en.a.rows))
    return r
def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--out',required=True);p.add_argument('--library',required=True);p.add_argument('--mode',choices=('learned','primitive-only','empty'),default='learned');p.add_argument('--cap',type=int,default=300000);p.add_argument('--seconds',type=float,default=6);a=p.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    rows=json.loads(Path(a.library).read_text());d=json.loads(Path(a.input).read_text())
    Path(a.out).write_text(json.dumps(solve(d,rows,a.cap,a.seconds,a.mode),indent=1,sort_keys=True)+'\n')
if __name__=='__main__':main()
