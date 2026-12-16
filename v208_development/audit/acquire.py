"""Offline B acquisition from independently replayed native V191 source programs.
Original proof program and checked boundaries determine source eligibility.
Alternative normalized proofs recover equivalent local denotations, not exact
transpilation of every opaque original method or primitive invention.
"""
import collections,hashlib,json,time
from pathlib import Path
from psolve import base_objects as O,base_engine as B,compact as Q,symbolic as Z,symbolic_fibre as F,cross_checker as C,residual_unified as U,lean_engine as L
from induce_core import Infer,shape,rehearse,walk,CannotInduce
ROOT=Path(__file__).resolve().parents[1]
def load(p):return json.loads(p.read_text())
def dump(p,v):p.write_text(json.dumps(v,indent=1,sort_keys=True)+'\n')
class Trace:
    def __init__(self,a,m):self.a=a;self.m=m;self.check=C.Checker(a,m);self.episodes=[];self.seen=set();self.memo={}
    def host(self,k,*args):
        fn=L.LOCAL[k];v=fn(self.a,*args,self.m) if k in L.METERED else fn(self.a,*args)
        return v,self.a.call('trace/host',self.a.symbol(k),self.a.seq(*args),v)
    def request(self,w):
        t=w.args[0];v=self.check.check(t,w);return v,self.a.call('trace/request',t,v,w)
    def vector(self,tasks,proofs):
        if len(tasks.args)!=len(proofs.args):raise B.Invalid('incomplete source proof vector')
        v=self.a.seq(*(self.check.check(t,p) for t,p in zip(tasks.args,proofs.args)))
        return v,self.a.call('trace/request-all',tasks,v,proofs)
    def record(self,t,events,w):
        v=self.check.check(t,w);episode=self.a.call('trace/episode',t,self.a.seq(*events),w)
        if episode not in self.seen:self.seen.add(episode);self.episodes.append(episode)
        return w
    def derive(self,t):
        if t in self.memo:return self.memo[t]
        a=self.a
        if t.op=='task/evaluate':
            try:
                ct,e1=self.host('symbolic-statistic-task',t);p=self.derive(ct);_,e2=self.request(p);w=self.record(t,[e1,e2],B.proof(a,t,'symbolic-root',p))
            except B.REJECT:
                ts,e1=self.host('compact-partition',t);ps=a.seq(*(self.derive(c) for c in ts.args));_,e2=self.vector(ts,ps)
                w=self.record(t,[e1,e2],B.proof(a,t,'compact-product',ps))
        elif t.op=='task/symbolic-statistic':
            order,e=self.host('symbolic-order',t);w=self.record(t,[e],B.proof(a,t,'symbolic-statistic',order))
        elif t.op=='task/compact-component':
            # Generic source translation: try one local polynomial fibre; if
            # unsupported, use actual finite factor table and contraction.
            try:w=self.record(t,[],B.proof(a,t,'compact-fibre'))
            except B.REJECT:
                try:
                    witness,e=self.host('symbolic-fibre-plan',t);w=self.record(t,[e],B.proof(a,t,'compact-symbolic-fibre',witness))
                except B.REJECT:
                    ts,e1=self.host('compact-tables',t);ps=a.seq(*(self.derive(c) for c in ts.args));vs,e2=self.vector(ts,ps)
                    ct,e3=self.host('compact-contract-task',t,vs);q=self.derive(ct);_,e4=self.request(q)
                    w=self.record(t,[e1,e2,e3,e4],B.proof(a,t,'compact-network',ps,q))
        elif t.op=='task/compact-table':w=self.record(t,[],B.proof(a,t,'compact-table'))
        elif t.op=='task/compact-contract':
            order,e=self.host('compact-order',t);w=self.record(t,[e],B.proof(a,t,'compact-contract',order))
        else:raise B.Invalid('unknown source boundary')
        self.memo[t]=w;return w
def main():
    out=ROOT/'diagnostics'/'acquisition';out.mkdir(exist_ok=False)
    rows=[];accepted=[]
    def eligible(x):
        p=x['original_program']
        # exact archival program structures: product/fibre/network
        def ops(y):
            if isinstance(y,dict):
                return ({y['op']} if 'op'in y else set()).union(*(ops(v) for v in y.values()))
            if isinstance(y,list):return set().union(*(ops(v) for v in y))
            return set()
        return bool(ops(p)&{'fibre','network','product','statistic','congruence_carrier','project'})
    for f in sorted((ROOT/'diagnostics'/'recovered').glob('*.json')):
        r=load(f);ori=r['provenance']['origin'];row=dict(origin=ori,original_replay_paid=r['provenance']['old_replay_paid'],instrumented_replay_paid=r['provenance']['trace_replay_paid'],archive_trace_sha=hashlib.sha256(f.read_bytes()).hexdigest())
        if not eligible(r):row.update(accepted=False,reason='original program outside symbolic slice');rows.append(row);continue
        m=U.Meter(2_000_000,time.monotonic()+30);a=O.Arena(m);tr=Trace(a,m)
        try:
            t=B.mission_task(a,r['source_task']);w=tr.derive(t);v=a.value(tr.check.check(t,w))
            if type(v)is not type(r['provenance']['answer']) or v!=r['provenance']['answer']:raise AssertionError('source answer mismatch')
            p=out/f.name;dump(p,dict(origin=ori,episodes=a.pack(a.seq(*tr.episodes)),certificate=a.pack(w)))
            accepted.append(p);row.update(accepted=True,episodes=len(tr.episodes),answer=v)
        except (U.Stop,*B.REJECT,AssertionError) as ex:row.update(accepted=False,reason=repr(ex))
        row.update(translation_paid=m.paid,work=dict(m.count));rows.append(row);print(ori,row['accepted'],row.get('episodes'),row.get('reason'),m.paid,flush=True)
    dump(ROOT/'diagnostics'/'sources.json',rows)
    m=U.Meter(100_000_000,time.monotonic()+180);a=O.Arena(m);groups=collections.defaultdict(list)
    for f in accepted:
        arr=load(f)
        for n in a.unpack(arr['episodes']).args:
            e=O.need(n,'trace/episode',3);groups[shape(e)].append((arr['origin'],e))
    new=[];audit=[]
    for key,rr in sorted(groups.items(),key=lambda q:str(q[0])):
        origins=sorted({o for o,e in rr});examples=[e for o,e in rr];rec=dict(shape=str(key),origins=origins,episodes=len(examples))
        try:
            if key[2] not in ('proof/symbolic-root','proof/symbolic-statistic','proof/compact-symbolic-fibre'):raise CannotInduce('existing V207 proof family')
            if len(origins)<2:raise CannotInduce('fewer than two distinct source missions')
            rule=Infer(a,examples).rule()
            for e in examples:rehearse(a,rule,e)
            assert all(q.op!='logic/literal' or (q.args[0].kind=='atom' and type(q.args[0].atom)is bool) for q in walk(rule))
            name=rule.args[0].atom;new.append(dict(name=name,wire=a.pack(rule),primitive_only=not any(g.op.startswith('goal/request') for g in rule.args[2].args)))
            rec.update(accepted=True,name=name,proof=key[2])
        except (CannotInduce,AssertionError,B.Invalid) as ex:rec.update(accepted=False,reason=repr(ex))
        audit.append(rec);print(key,rec['accepted'],rec.get('reason',''),flush=True)
    old=load(ROOT/'acquired_v207.json')
    new.sort(key=lambda r:(len(a.unpack(r['wire']).args[2].args),r['name']))
    # Preserve V207 order; put the new root just before compact-product and
    # the new conditional fibre before compact-network, after old fibre.
    combined=list(old)
    for r in new:
        w=a.unpack(r['wire']);body=O.show(w)
        target='proof/compact-product' if 'proof/symbolic-root' in body else 'proof/compact-network' if 'proof/compact-symbolic-fibre' in body else None
        i=next((i for i,q in enumerate(combined) if target and target in O.show(a.unpack(q['wire']))),len(combined))
        combined.insert(i,r)
    dump(ROOT/'acquired_v208.json',new);dump(ROOT/'combined_v208.json',combined)
    dump(ROOT/'diagnostics'/'induction.json',dict(groups=audit,induction_paid=m.paid,new=len(new),sources=len(accepted),trace_conversion_paid=sum(r.get('translation_paid',0) for r in rows),teacher_paid=sum(r['original_replay_paid']+r['instrumented_replay_paid'] for r in rows)))
if __name__=='__main__':main()
