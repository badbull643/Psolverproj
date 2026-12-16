"""V201: construct and discharge exact B demands on the actual V191 agenda.
The new compiled proof-program constructor is itself a B subtask.
"""
import argparse,collections,hashlib,json,time
from . import (base_engine as B,base_objects as O,partition_engine as P,
 dependency_engine as V,interface_program as I,demand_program as F,
 strategy_engine as S,admission_engine as A,discovery_engine as D,discovery_rules as DR,
 hyper_program as H,mission as M,mission_engine as E,reasoning as R,residual_unified as U)
Invalid=B.Invalid
def make_task(a,model,state,kind='residual-demand'):
    raw=json.dumps(state,separators=(',',':'))
    return B.req(a,kind,model,a.atom(raw))
def parse_task(t,kind):
    model,s=O.need(t,'task/'+kind,2)
    if model.kind!='atom' or type(model.atom)is not str or s.kind!='atom' or type(s.atom)is not str:raise Invalid('invalid residual demand')
    x=json.loads(s.atom)
    if type(x)is not list or len(x)!=3 or type(x[2])is not list:raise Invalid('invalid demand descriptor')
    state=(x[0],x[1],tuple(tuple(z) for z in x[2]))
    return model,state

class Checker(P.Checker):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.models={};self.results={};self.demand_stats=collections.Counter()
    def model(self,b):
        if b not in self.models:self.models[b]=I.Model(json.loads(b.atom),self.m)
        return self.models[b]
    def check(self,t,w):
        if w in self.cache:return super().check(t,w)
        a=self.a;m=self.m;t0,b=O.need(w,'proof',2)
        if t0 is not t:raise Invalid('foreign demand proof')
        if b.op=='proof/constructed-demand-program':
            model,st=parse_task(t,'construct-demand-program');f=F.Residual(self.model(model),m);f.validate(st)
            p,name=O.need(b,b.op,2)
            if p.kind!='atom' or type(p.atom)is not str or name.kind!='atom' or name.atom!=hashlib.sha256(p.atom.encode()).hexdigest():raise Invalid('invalid program name')
            m.pay('demand_program_read',1+len(p.atom)//64)
            rows=json.loads(p.atom)
            z=f.replay(st,rows);out=a.call('definition/demand-program',model,t.args[1],name,p)
            self.results[w]=z;self.demand_stats['constructed_checked']+=1;self.demand_stats['program_nodes']+=len(rows)
        elif b.op=='proof/residual-program':
            model,st=parse_task(t,'residual-demand');f=F.Residual(self.model(model),m);f.validate(st)
            child,=O.need(b,b.op,1);ct=make_task(a,model,st,'construct-demand-program')
            self.check(ct,child);z=self.results[child];out=a.datum(z);self.results[w]=z
        elif b.op=='proof/residual-product':
            model,st=parse_task(t,'residual-demand');f=F.Residual(self.model(model),m);f.validate(st)
            proofs,=O.need(b,b.op,1);parts=f.components(st)
            if not parts or proofs.kind!='tuple' or len(parts)!=len(proofs.args):raise Invalid('invalid B demand product')
            z=f.alg.one
            for p,part in zip(proofs.args,parts):
                self.check(make_task(a,model,part),p);z=f.times(z,self.results[p])
            out=a.datum(z);self.results[w]=z;self.demand_stats['B_product']+=1
        elif b.op=='proof/demand-evaluate':
            model,ground,child=O.need(b,b.op,3)
            if model.kind!='atom' or type(model.atom)is not str:raise Invalid('bad model')
            d=B.mission(a,t);g,gs=I.compile(R.decode(d['term']),d['parameters'],m,a.value(ground))
            if model.atom!=I.wire(g) or gs!=a.value(ground):raise Invalid('demand model not derived from original input')
            f=F.Residual(self.model(model),m);ct=make_task(a,model,f.initial)
            self.check(ct,child);out=a.datum(f.answer(self.results[child]));self.demand_stats['accepted_root']+=1
        else:return super().check(t,w)
        self.cache[w]=(t,out);return out

class DemandMixin:
    def open(self,kind,data,key,priority,root=False):
        n=super().open(kind,data,key,priority,root)
        if root:self.job(n,'legacy','B/demand-program',self.priority(8),self.construct_demand)
        return n
    def construct_demand(self):
        en=self.en;a=en.a;m=en.m;d=B.mission(a,self.t);term=R.decode(d['term']);p=d['parameters']
        if H.eligible(term):
            (mask,edges,w),gs=self.need('ground',(term,p),('ground',DR.term_key(term,p,m)))
            model=I.from_ground(mask,edges,w,m)
        else:model,gs=I.compile(term,p,m)
        raw=a.atom(I.wire(model));f=F.Residual(en.checker.model(raw),m)
        child=make_task(a,raw,f.initial)
        en.record('demand-missing-premise',self.t,child)
        _,proof=en.subtask(child)
        w=B.proof(a,self.t,'demand-evaluate',raw,a.datum(gs),proof)
        en.checker.check(self.t,w);en.record('demand-discharged',child,proof)
        return dict(status='certified_exact',verified=True,chosen='native-B',B_proof=w)

class BareAgenda(DemandMixin,D.Agenda):
    def __init__(self,en,t,d,cap,deadline,mode):
        super().__init__(d,cap,deadline,en.catalogue,library=en.legacy_library);self.en=en;self.t=t
class CombinedAgenda(DemandMixin,P.CaseAgenda):pass

class Engine(P.Engine):
    def __init__(self,*args,bounds=True,**kw):
        super().__init__(*args,**kw);self.checker=Checker(self.a,self.m,self.already);self.bounds=bounds;self.demand_stats=collections.Counter()
        a=self.a
        for op,k in [('derive_demand','residual-demand'),('construct_program','construct-demand-program')]:
            self.ops.append(a.call('capability',a.symbol(op),a.symbol('task/'+k),a.symbol(op)))
    def derive_demand(self,t):
        a=self.a;model,st=parse_task(t,'residual-demand');f=F.Residual(self.checker.model(model),self.m);f.validate(st)
        parts=f.components(st)
        if parts:
            ps=[]
            for part in parts:
                child=make_task(a,model,part)
                self.record('demand-product-premise',t,child)
                ps.append(self.subtask(child)[1])
            return B.proof(a,t,'residual-product',a.seq(*ps))
        # Demand for an operation, not a preselected output or table.
        q=make_task(a,model,st,'construct-demand-program')
        self.record('demand-construction-required',t,q)
        _,p=self.subtask(q)
        return B.proof(a,t,'residual-program',p)
    def construct_program(self,t):
        a=self.a;model,st=parse_task(t,'construct-demand-program');f=F.Residual(self.checker.model(model),self.m);f.validate(st)
        try:rows,_=f.make(st,self.bounds)
        finally:self.demand_stats.update(f.stats)
        raw=F.wire(rows)
        self.m.pay('demand_program_export',1+len(raw)//64)
        name=hashlib.sha256(raw.encode()).hexdigest()
        p=B.proof(a,t,'constructed-demand-program',a.atom(raw),a.atom(name))
        self.record('constructed-demand-operation',a.atom(name),t)
        return p
    def eval_reduce(self,t):
        d=B.mission(self.a,t);term=R.decode(d['term'])
        if not I.scope(term):return super().eval_reduce(t)
        try:return S.Engine.eval_reduce(self,t)
        except B.REJECT as ex:
            if self.refinement_depth:raise
            allowed,reason=A.admission(term,self.m)
            self.admissions.append(dict(admitted=allowed,reason=reason,paid=self.m.paid))
            self.record('demand-observed-rejection',t,self.a.atom(str(ex)[:160]))
            return self.use_agenda(t,d,allowed)
    def use_agenda(self,t,d,admitted=True):
        if not I.scope(R.decode(d['term'])):return super().use_agenda(t,d)
        a=self.a;old=self.m;remaining=old.cap-old.paid
        ag=(CombinedAgenda if admitted else BareAgenda)(self,t,d,remaining,old.deadline,self.mode196)
        m=ag.meter();self.m=a.m=self.checker.m=m;self.shared_attempted.add(t)
        try:r=ag.run(R.decode(d['term']),d['parameters'])
        finally:
            self.m=a.m=self.checker.m=old;old.paid+=ag.paid;old.count.update(ag.count)
        b=r.pop('B_proof',None);self.agendas.append(r['agenda']);self.history.append({k:r.get(k) for k in ('chosen','status','reason','total_paid')})
        if not r.get('verified'):raise U.Unsupported(r.get('reason','shared agenda unresolved'))
        if b is not None:return b
        w=B.proof(a,t,'inherited',a.atom(r['chosen']),a.datum(r['certificate']),a.datum(r.get('answer')));self.already[w]=r.get('answer');return w

def solve(d,cap=300000,seconds=6,catalogue=None,legacy_library=(),library=(),strategies=(),learned=(),bounds=True):
    start=time.monotonic();d=M.normalize(d);en=None
    r=dict(status='unresolved',verified=False,chosen='demand',task_digest=M.digest(d),mode='demand' if bounds else 'exact-only')
    try:
        en=Engine(cap,seconds,catalogue,legacy_library,library,strategies,learned,bounds=bounds)
        t=B.mission_task(en.a,d);v,w=en.solve(t);cert=en.a.pack(w);answer=E.norm(en.a.value(v))
        r.update(status=en.history[-1]['status'] if d['kind']=='construct' else 'certified_exact',verified=True,answer=answer,certificate=cert)
    except (U.Stop,*B.REJECT) as ex:r['reason']=str(ex)
    if en is not None:
        try:r['evidence']=en.a.pack(en.a.seq(*en.evidence))
        except U.Stop:r['evidence_export_exhausted']=True
        r.update(total_paid=en.m.paid,elapsed=time.monotonic()-start,B_stats=dict(en.stats),B_trace=en.trace,B_nodes=len(en.a.rows),inherited=en.history,work=dict(en.m.count),portfolios=en.portfolios,admissions=en.admissions,shared_agendas=en.agendas,learned_hits=en.learned_hits,case_events=en.case_events,demand_stats=dict(en.demand_stats),demand_checked=dict(en.checker.demand_stats))
    return r
def verify(d,cert,cap,deadline):
    m=U.Meter(cap,deadline);a=O.Arena(m);t=B.mission_task(a,d);w=a.unpack(cert)
    v=Checker(a,m).check(t,w);return a.value(v),m.paid
def main():
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--out',required=True);p.add_argument('--cap',type=int,default=300000);p.add_argument('--seconds',type=float,default=6);p.add_argument('--catalogue');p.add_argument('--legacy-library');p.add_argument('--library');p.add_argument('--strategies');p.add_argument('--learned');p.add_argument('--exact-only',action='store_true');a=p.parse_args()
    import resource
    resource.setrlimit(resource.RLIMIT_AS,(2*1024**3,2*1024**3))
    E.dump(a.out,solve(E.read(a.input),a.cap,a.seconds,E.read(a.catalogue) if a.catalogue else None,E.read(a.legacy_library) if a.legacy_library else (),E.read(a.library) if a.library else (),E.read(a.strategies) if a.strategies else (),E.read(a.learned) if a.learned else (),not a.exact_only))
if __name__=='__main__':main()
