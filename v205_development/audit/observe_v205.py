"""Acquisition teacher only: instrument V204's actual successful advances.
Learner sees concrete event/value/proof B objects, never the rule encoding,
name, pattern, variable names or templates.
"""
import time,collections
from pathlib import Path
from psolve import dispatch_engine as D,b_dispatch as V,base_engine as B,base_objects as O,mission_engine as E,mission as M,residual_unified as U,lean_engine as Lean
ROOT=Path(__file__).resolve().parents[1]
SOURCES=[('v202_fresh','01'),('v202_fresh','02'),('v202_fresh','05'),('v203_fresh','01'),('v203_fresh','02'),('v203_fresh','04'),('v203_fresh','05'),('v203_fresh','06'),('v203_fresh','07'),('v203_fresh','12')]
class Observe(V.Dispatch):
    def advance(self,state,trail=()):
        a=self.a;en=self.en;t,r,goals,env=O.need(state,'search/continuation',4)
        self.stats['continuations']+=1;a.pay('dispatch_continuation')
        if not goals.args:
            try:w=V.evaluate(a,r.args[3],env)
            except V.Unbound:raise B.Invalid('unbound proof template')
            self.stats['completed']+=1
            # Only concrete traces composed from the retained local proposal
            # primitives and checked child requests qualify for acquisition.
            if all(x.op!='trace/host' or x.args[0].atom in Lean.PRIMITIVES for x in trail):
                try:en.checker.check(t,w)
                except B.REJECT:pass
                else:
                    q=a.call('trace/episode',t,a.seq(*trail),w)
                    if q not in en.observations:en.observations.add(q);en.episodes.append(q)
            yield w;return
        index=next((i for i,g in enumerate(goals.args) if self.ready(g,env)),None)
        if index is None:self.stats['deadlocked']+=1;return
        g=goals.args[index];remain=a.seq(*(goals.args[:index]+goals.args[index+1:]))
        try:
            if g.op=='goal/host':
                op,args,pattern=g.args
                if op.atom not in self.primitives:raise B.Invalid('undeclared host primitive')
                self.stats['host:'+op.atom]+=1;a.pay('dispatch_host')
                values=[V.evaluate(a,x,env) for x in args.args]
                for value in self.primitives[op.atom](*values):
                    a.pay('dispatch_candidate')
                    try:new=V.match(a,pattern,value,env)
                    except V.Mismatch:self.stats['pattern_rejected']+=1;continue
                    e=a.call('trace/host',op,a.seq(*values),value)
                    yield from self.advance(a.call('search/continuation',t,r,remain,new),trail+(e,))
            else:
                arg,pv,pw=g.args;child=V.evaluate(a,arg,env)
                self.stats['request']+=1;v,w=en.subtask(child)
                try:new=V.match(a,pw,w,V.match(a,pv,v,env))
                except V.Mismatch:self.stats['pattern_rejected']+=1;return
                e=a.call('trace/request',child,v,w)
                yield from self.advance(a.call('search/continuation',t,r,remain,new),trail+(e,))
        except B.REJECT:
            self.stats['premise_rejected']+=1
            return
def main():
    out=ROOT/'diagnostics_v205'/'teacher';out.mkdir()
    jobs={ (j['cohort'],j['id']):j for ver in (202,203) for j in E.read(ROOT/f'cases/v{ver}_jobs.json')}
    rows=E.read(ROOT/'capabilities_v204.json')
    for cohort,key in SOURCES:
        j=jobs[cohort,key];d=E.read(ROOT/j['input']);start=time.monotonic()
        en=D.Engine(300000,20,E.read(ROOT/'control/v187_templates.json'),E.read(ROOT/'control/v191_library.json'),E.read(ROOT/'control/v192_library.json'),E.read(ROOT/'v193_library.json'),E.read(ROOT/'learned_library.json'),capabilities=rows)
        en.dispatch.__class__=Observe;en.observations=set();en.episodes=[]
        t=B.mission_task(en.a,d);record=dict(origin=cohort+'/'+key,task_digest=M.digest(d))
        try:
            v,w=en.solve(t);record.update(answer=E.norm(en.a.value(v)),certificate=en.a.pack(w),verified=True)
        except (U.Stop,*B.REJECT) as ex:record.update(verified=False,reason=str(ex))
        record.update(episodes=en.a.pack(en.a.seq(*en.episodes)),observations=len(en.episodes),paid=en.m.paid,elapsed=time.monotonic()-start,work=dict(en.m.count))
        E.dump(out/(cohort+'_'+key+'.json'),record)
        print(record['origin'],record['verified'],record.get('answer'),record['observations'],record['paid'],flush=True)
if __name__=='__main__':main()
