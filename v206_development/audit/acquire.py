"""Offline acquisition only. Old archived root certificates replayed in the parent process.
Native V192 proofs are traversed, not recomputed. For finite proofs the old IR
is not a B task graph, so an explicit alternative elementary trace is built
from the original verified mission, checked, and compared against the archived answer.
The inducer consumes only concrete task/host/dependency episodes.
"""
import sys,time,json,hashlib,collections,subprocess,os
from pathlib import Path
from psolve import base_objects as O,base_engine as B,base_ring as P,semantic as S,migrated as X,cross_checker as C,residual_unified as U,lean_engine as L
from induce_core import Infer,shape,rehearse,walk,CannotInduce
ROOT=Path(__file__).resolve().parents[1]; PARENT=ROOT.parent/'v205_development'
NATIVE=[('v192_fresh',x) for x in ('01','02','05','06','07')]
FINITE=[('regression_exposed',x) for x in ('A1','A2','N1','L2')]+[('new_evaluate',x) for x in ('04','13','14')]+[('v189_breadth','15')]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,v):p.write_text(json.dumps(v,indent=1,sort_keys=True,default=str)+'\n')
def load(p):return json.loads(p.read_text())
class Trace:
    def __init__(self,a,m):
        self.a=a;self.m=m;self.check=C.Checker(a,m);self.episodes=[];self.seen=set();self.memo={}
    def host(self,k,*args):
        fn=L.LOCAL[k];v=fn(self.a,*args,self.m) if k in L.METERED else fn(self.a,*args)
        return v,self.a.call('trace/host',self.a.symbol(k),self.a.seq(*args),v)
    def request(self,w):
        t=w.args[0];v=self.check.check(t,w)
        return v,self.a.call('trace/request',t,v,w)
    def vector(self,tasks,proofs):
        if len(tasks.args)!=len(proofs.args):raise B.Invalid('incomplete concrete proof vector')
        v=self.a.seq(*(self.check.check(t,p) for t,p in zip(tasks.args,proofs.args)))
        return v,self.a.call('trace/request-all',tasks,v,proofs)
    def record(self,t,events,w):
        e=self.a.call('trace/episode',t,self.a.seq(*events),w)
        self.check.check(t,w)
        if e not in self.seen:self.seen.add(e);self.episodes.append(e)
    def native(self,w):
        a=self.a;t,b=O.need(w,'proof',2)
        if w in self.memo:return
        self.memo[w]=True;events=[];op=b.op
        def h(k,*args):
            value,e=self.host(k,*args);events.append(e);return value
        def rq(p,expected=None):
            self.native(p);v,e=self.request(p)
            if expected is not None and p.args[0] is not expected:raise B.Invalid('obligation provenance')
            events.append(e);return v
        if op=='proof/evaluate':
            rq(b.args[0],h('freeze-obligation',t))
        elif op=='proof/telescope':
            y,p,q=b.args;v=rq(p,h('sum-body',t));z=rq(q,h('sum-family',t,v))
            if h('sum-bound',t,v,z) is not y:raise B.Invalid('bound identity')
        elif op=='proof/ring-normal':
            if h('ring-normal',t) is not b.args[0]:raise B.Invalid('normal form')
        elif op=='proof/equal-ring':pass
        elif op=='proof/name':rq(b.args[0],h('claim-obligation',t))
        elif op=='proof/potential':
            g,n,deps=b.args
            if deps.args:
                # Mine interior leaves, not a predefined composition or teacher template.
                for p in deps.args:self.native(p)
                self.native(n)
                return
            if h('potential-candidate',t) is not g:raise B.Invalid('potential witness differs')
            rq(n,h('name-obligation',t,g))
        elif op=='proof/compose':
            for p in b.args[1].args:self.native(p)
            return
        elif op=='proof/empty-total':
            if h('empty-sum',t) is not a.atom(True):raise B.Invalid('nonempty')
        else:raise B.Invalid('unsupported native trace '+op)
        self.record(t,events,w)
    def semantic(self,t):
        if t in self.memo:return self.memo[t]
        a=self.a;x,e=O.need(t,'task/semantic',2)
        if not S.has_binder(x):
            w=B.proof(a,t,'semantic-leaf');self.record(t,[],w)
        else:
            ts,e1=self.host('semantic-prepare',t);ps=a.seq(*(self.semantic(c) for c in ts.args))
            first,e2=self.vector(ts,ps);us,e3=self.host('semantic-complete',t,first)
            qs=a.seq(*(self.semantic(c) for c in us.args));_,e4=self.vector(us,qs)
            w=B.proof(a,t,'semantic-step',ps,qs);self.record(t,[e1,e2,e3,e4],w)
        self.memo[t]=w;return w
    def finite(self,t):
        child,e=self.host('semantic-root',t);p=self.semantic(child);_,ev=self.request(p)
        w=B.proof(self.a,t,'semantic-root',p);self.record(t,[e,ev],w);return w

def main():
    traces=[];rows=[];source_dir=ROOT/'diagnostics'/'sources';source_dir.mkdir(exist_ok=False)
    jobs=NATIVE+FINITE
    env=dict(os.environ,PYTHONPATH=str(PARENT),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
    # Original verifier independently replays the actual archived certificate.
    for co,k in jobs:
        inp=PARENT/'cases'/co/(k+'.json');raw=PARENT/'results_v205'/co/'v204'/k/'answer.json'
        old=load(raw);assert old['verified']
        verification=subprocess.run([sys.executable,str(ROOT/'audit'/'verify_parent.py'),str(inp),str(raw)],env=env,cwd=PARENT,capture_output=True,text=True,timeout=60)
        assert verification.returncode==0,(verification.stdout,verification.stderr)
        orig=json.loads(verification.stdout);assert orig['answer']==old['answer']
        m=U.Meter(2_000_000,time.monotonic()+30);a=O.Arena(m);tr=Trace(a,m)
        origin=co+'/'+k;row=dict(origin=origin,input_sha=digest(inp),certificate_file_sha=digest(raw),historical_replay=orig,kind='native' if (co,k) in NATIVE else 'finite-reconstruction')
        try:
            t=B.mission_task(a,load(inp))
            if (co,k) in NATIVE:
                w=a.unpack(old['certificate']);assert w.args[0] is t;tr.native(w)
            else:w=tr.finite(t)
            value=a.value(tr.check.check(t,w));value=int(value) if type(value)is S.F and value.denominator==1 else str(value) if type(value)is S.F else value
            assert value==old['answer'] and type(value)is type(old['answer']),(value,old['answer'])
            packed=a.pack(a.seq(*tr.episodes))
            f=source_dir/(co+'_'+k+'.json');dump(f,dict(origin=origin,episodes=packed,certificate=a.pack(w)))
            traces.append(f);row.update(accepted=True,answer=value,episodes=len(tr.episodes))
        except (U.Stop,*B.REJECT,AssertionError) as ex:row.update(accepted=False,reason=repr(ex))
        row.update(source_paid=m.paid,work=dict(m.count));rows.append(row);print(origin,row['accepted'],row.get('episodes'),row.get('reason'),m.paid,flush=True)
    dump(ROOT/'diagnostics'/'sources.json',rows)
    # Separate arena, only concrete event DAGs cross the acquisition boundary.
    m=U.Meter(100_000_000,time.monotonic()+150);a=O.Arena(m);groups=collections.defaultdict(list)
    for f in traces:
        r=load(f)
        for n in a.unpack(r['episodes']).args:
            e=O.need(n,'trace/episode',3);groups[shape(e)].append((r['origin'],e))
    acquired=[];audit=[]
    for key,rr in sorted(groups.items(),key=lambda q:str(q[0])):
        origins=sorted({o for o,e in rr});ex=[e for o,e in rr];rec=dict(shape=str(key),origins=origins,episodes=len(ex))
        try:
            if len(origins)<2:raise CannotInduce('fewer than two source missions')
            rule=Infer(a,ex).rule()
            for e in ex:rehearse(a,rule,e)
            assert all(q.op!='logic/literal' or (q.args[0].kind=='atom' and type(q.args[0].atom)is bool) for q in walk(rule))
            name=rule.args[0].atom;acquired.append(dict(name=name,wire=a.pack(rule),primitive_only=not any(g.op.startswith('goal/request') for g in rule.args[2].args)))
            rec.update(accepted=True,name=name)
        except (CannotInduce,AssertionError,B.Invalid) as ex:rec.update(accepted=False,reason=repr(ex))
        audit.append(rec);print(rec['shape'],rec['accepted'],rec.get('reason',''),flush=True)
    # V205 ordered capability inventory retained unchanged; new rules sorted by
    # number of dependency goals, with algebraic construction before finite enumeration.
    def rank(q):
        r=a.unpack(q['wire']);head=r.args[1].args[0].atom
        return ('semantic' in str(O.show(r)),len(r.args[2].args),q['name'])
    acquired.sort(key=rank);old=load(ROOT/'acquired_capabilities_v205.json');seen={q['name'] for q in old}
    new=[q for q in acquired if q['name'] not in seen]
    dump(ROOT/'acquired_v206.json',new)
    dump(ROOT/'combined_v206.json',old+new)
    dump(ROOT/'diagnostics'/'induction.json',dict(groups=audit,paid=m.paid,work=dict(m.count),new=len(new),sources=len(traces),source_paid=sum(r['source_paid']+r['historical_replay']['paid'] for r in rows)))
if __name__=='__main__':main()
