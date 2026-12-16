"""V198 integrated proposal on the existing B construction obligation.
The unchanged inherited V185 checker validates the constructed named term.
Evaluation remains the V197 learned engine exactly.
"""
import argparse,time
from . import learning_engine as L,base_engine as B,base_objects as O,capability_engine as C,mission as M,mission_engine as E,residual_unified as U,obligation_repair as P

class Slice:
    def __init__(self,m,cap):self.parent=m;self.cap=m.paid+cap;self.deadline=m.deadline
    @property
    def paid(self):return self.parent.paid
    def pay(self,k,n=1):
        if self.paid+n>self.cap:raise U.Stop('repair slice exhausted')
        self.parent.pay(k,n)

class Engine(L.Engine):
    def __init__(self,*args,repair_catalogue=None,repair=True,**kw):
        super().__init__(*args,**kw);self.repair_catalogue=repair_catalogue;self.repair_enabled=repair;self.repairs=[]
    def inherited(self,t):
        if t.op=='task/construct':
            a=self.a;d=B.mission(a,t);remaining=self.m.cap-self.m.paid
            # Retain a quarter of cap for ordinary inherited continuation
            # if construction is unsuccessful, no restarted uncharged meter.
            r=P.solve(d,Slice(self.m,remaining*3//4),self.repair_catalogue,self.repair_enabled)
            self.repairs.append(r)
            if r['certificate']:
                c=r['certificate'];status='certified_obstruction' if c['kind']=='construction_obstruction_v185' else 'certified_construction'
                self.history.append(dict(status=status,chosen='obligation-repair',total_paid=r['paid']))
                # Already verified exact same immutable cert by C.verify;
                # separate B replay always uses inherited checker.
                w=B.proof(a,t,'inherited',a.atom('obligation-repair'),a.datum(c),a.datum(None))
                self.already[w]=None;return w
        return super().inherited(t)
def solve(d,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),strategies=(),learned=(),repair_catalogue=None,repair=True):
    start=time.monotonic();d=M.normalize(d);en=None
    r=dict(status='unresolved',verified=False,chosen='repair',task_digest=M.digest(d),mode='repair' if repair else 'basis')
    try:
        en=Engine(cap,seconds,catalogue,legacy_library,library,strategies,learned,repair_catalogue=repair_catalogue,repair=repair)
        t=B.mission_task(en.a,d);v,w=en.solve(t);cert=en.a.pack(w);answer=E.norm(en.a.value(v))
        r.update(status=en.history[-1]['status'] if d['kind']=='construct' else 'certified_exact',verified=True,answer=answer,certificate=cert)
    except (U.Stop,*B.REJECT) as ex:r['reason']=str(ex)
    if en is not None:
        try:r['evidence']=en.a.pack(en.a.seq(*en.evidence))
        except U.Stop:r['evidence_export_exhausted']=True
        r.update(total_paid=en.m.paid,elapsed=time.monotonic()-start,B_stats=dict(en.stats),B_trace=en.trace,B_nodes=len(en.a.rows),inherited=en.history,work=dict(en.m.count),portfolios=en.portfolios,admissions=en.admissions,shared_agendas=en.agendas,learned_hits=en.learned_hits,repairs=en.repairs)
    return r
verify=C.verify
def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--out',required=True);p.add_argument('--cap',type=int,default=300000);p.add_argument('--seconds',type=float,default=6);p.add_argument('--catalogue');p.add_argument('--legacy-library');p.add_argument('--library');p.add_argument('--strategies');p.add_argument('--learned');p.add_argument('--repair-catalogue');p.add_argument('--basis',action='store_true')
    a=p.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    E.dump(a.out,solve(E.read(a.input),a.cap,a.seconds,E.read(a.catalogue) if a.catalogue else None,E.read(a.legacy_library) if a.legacy_library else (),E.read(a.library) if a.library else (),E.read(a.strategies) if a.strategies else (),E.read(a.learned) if a.learned else (),E.read(a.repair_catalogue) if a.repair_catalogue else None,not a.basis))
if __name__=='__main__':main()
