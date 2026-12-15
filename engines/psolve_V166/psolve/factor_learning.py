"""V155 checked dependency projections inside the V154 evidence loop.

Exact source region identity is retained. Factored and full keys have
distinct tags. Certificates authorize only a smaller key for the same
compiled original expression, never an eager rewritten execution or
reuse across different region syntax. No training values transfer.
"""
from collections import Counter
import time
from . import dependency_factorization as D,region_learning as L,shared_evaluator as E,terms as T,reasoning as R,spaces as SP,task_population as Q

class FactorKeys:
    def _init_factors(self,factor_cap=512,path_cap=64,node_cap=2048):
        if any(type(c) is not int or c<0 for c in (factor_cap,path_cap,node_cap)):raise ValueError('invalid factor limits')
        self.factor_cap=factor_cap;self.path_cap=path_cap;self.node_cap=node_cap
        self.factor_plans={};self.factor_records={};self.factor_evidence={}
        self.factor_counts=Counter()
    def _factor_plan(self,ref,discover=False):
        if ref in self.factor_plans:return self.factor_plans[ref]
        if len(self.factor_plans)>=self.factor_cap:
            self.factor_counts['factor_cutoffs']+=1;return None
        wire=self.syntax.resolve(ref)
        cert=self.factor_records.get(wire)
        if cert is None and discover:
            self.factor_counts['attempts']+=1
            cert,evidence=D.discover(R.decode(wire),self.path_cap,self.node_cap)
            if cert is not None:
                self.factor_counts['discovered']+=1
                self.factor_records[wire]=cert;self.factor_evidence[wire]=evidence
        spec=None if cert is None else D.plan(cert)
        self.factor_plans[ref]=spec
        return spec
    def _parts(self,ref,args,factor=False,discover=False):
        spec=self._factor_plan(ref,discover) if factor else None
        if spec is not None:
            vals=D.project(spec,args)
            if vals is not None:
                parts=tuple(self._ref(self.values,x) for x in vals)
                if all(x is not None for x in parts):
                    self.factor_counts['projected_requests']+=1
                    return ('projected',*parts)
            # Exact tuple/index guard failure cannot raise or change lazy
            # evaluation. Fall back to the full dependency key; if that
            # is unsupported, execute unkeyed under the original guard.
            self.factor_counts['guard_fallback']+=1
        return ('full',*(self._ref(self.values,x) for x in args))
    def _factor_report(self):
        return dict(factor_cap=self.factor_cap,path_cap=self.path_cap,node_cap=self.node_cap,
                    factor_counts=dict(self.factor_counts),certificates=R.encode(tuple(sorted(self.factor_records.values()))),
                    discovery_evidence=R.encode(tuple(sorted((self.factor_records[w][0],x) for w,x in self.factor_evidence.items()))),
                    factor_plans=len(self.factor_plans))

class Profile(FactorKeys,L.Profile):
    def __init__(self,evidence_cap=512,key_cap=16384,factor_cap=512,path_cap=64,node_cap=2048,**kw):
        super().__init__(evidence_cap,key_cap,**kw)
        self._init_factors(factor_cap,path_cap,node_cap)
    def _call(self,ref,fn,args,op,root):
        self.counts['requests']+=1
        obs=self.observations.get(ref)
        if obs is None and (root or op in T.BINDERS):
            if len(self.observations)<self.evidence_cap:
                obs=Counter();self.observations[ref]=obs
            else:self.entries['region_cutoffs']+=1
        epoch=self.counts['evaluations']
        if obs is not None:
            obs['calls']+=1
            if self.stamps.get(ref)!=epoch:
                self.stamps[ref]=epoch;obs['invocations']+=1
        start=time.process_time_ns()
        refs=self._parts(ref,args,factor=obs is not None,discover=True)
        if any(x is None for x in refs):
            self.counts['unkeyed']+=1;self.counts['computations']+=1;self.regions[(op,'computations')]+=1
            if obs is not None:obs['unkeyed']+=1;obs['key_ns']+=time.process_time_ns()-start
            return fn(*args)
        key=(ref,refs);prior=self.seen.get(key) if obs is not None else None
        if key in self.local:
            self.counts['local_hits']+=1;self.regions[(op,'local_hits')]+=1
            if obs is not None:obs['key_ns']+=time.process_time_ns()-start
            return self.local[key]
        if obs is not None:obs['key_ns']+=time.process_time_ns()-start
        self.counts['computations']+=1;self.regions[(op,'computations')]+=1
        start=time.process_time_ns();val=fn(*args);work=time.process_time_ns()-start
        start=time.process_time_ns();vr=self._ref(self.values,val)
        if vr is not None:
            if len(self.local)<self.memo_cap:self.local[key]=val
            else:self.counts['unretained']+=1
            if obs is not None:
                obs['computed']+=1;obs['work_ns']+=work
                # A hit candidate was actually computed successfully in a
                # distinct earlier invocation. Count only once per epoch
                # (even when the local memo reaches capacity).
                if prior is not None:
                    if prior!=epoch:
                        obs['repeats']+=1;obs['repeat_ns']+=work
                        if refs[0]=='projected':self.factor_counts['projected_repeats']+=1
                    self.seen[key]=epoch
                elif len(self.seen)<self.key_cap:
                    self.seen[key]=epoch;obs['keys']+=1
                else:self.entries['key_cutoffs']+=1
        elif not root and (op in E.DOMAINS or op=='byscore') and ((isinstance(val,SP.Space) and val.finite) or type(val) is list) and len(self.local)<self.memo_cap:
            self.local[key]=val
        else:self.counts['unretained']+=1
        if obs is not None:obs['key_ns']+=time.process_time_ns()-start
        return val

    def report(self):return {**super().report(),**self._factor_report()}

class Selected(FactorKeys,L.Selected):
    def __init__(self,names=(),certificates=(),factor_cap=512,path_cap=64,node_cap=2048,**kw):
        super().__init__(names,**kw);self._init_factors(factor_cap,path_cap,node_cap)
        if len(certificates)>factor_cap:raise ValueError('factor capacity')
        for cert in certificates:
            D.check(cert)
            if cert[1] not in self.wires or cert[1] in self.factor_records:raise ValueError('unselected or duplicate factor')
            self.factor_records[cert[1]]=cert
    def _call(self,ref,fn,args,op,root):
        self.counts['requests']+=1
        cross=self.cross_enabled(ref,root)
        refs=self._parts(ref,args,factor=cross and bool(self.factor_records))
        if any(x is None for x in refs):
            self.counts['unkeyed']+=1;self.counts['computations']+=1;self.regions[(op,'computations')]+=1
            return fn(*args)
        key=(ref,refs)
        if cross and key in self.memo:
            self.counts['cross_hits']+=1;self.regions[(op,'cross_hits')]+=1
            if refs[0]=='projected':self.factor_counts['projected_cross_hits']+=1
            return self.memo[key]
        if self.mode!='recompute' and key in self.local:
            self.counts['local_hits']+=1;self.regions[(op,'local_hits')]+=1;return self.local[key]
        self.counts['computations']+=1;self.regions[(op,'computations')]+=1
        val=fn(*args)
        # Only exact immutable portable results cross invocation boundaries.
        vr=self._ref(self.values,val)
        if vr is not None:
            if cross and len(self.memo)<self.memo_cap:self.memo[key]=val
            elif self.mode!='recompute' and len(self.local)<self.memo_cap:self.local[key]=val
            else:self.counts['unretained']+=1
        # Generated finite domain/order objects are private to a single
        # pure evaluation; do not persist mutable Space/list objects.
        elif not root and (op in E.DOMAINS or op=='byscore') and ((isinstance(val,SP.Space) and val.finite) or type(val) is list) and len(self.local)<self.memo_cap:
            self.local[key]=val
        else:self.counts['unretained']+=1
        return val

    def report(self):return {**super().report(),**self._factor_report(),'mode':'factor_selected'}

class Adaptive:
    """Same finite prefix and ordinary two-task V154 economic decision.
    Validated factor objects accompany selected exact names. Structural
    analysis/ordinary cover queries are included in measured profile CPU.
    """
    def __init__(self,warmup=24,capacity=4,evidence_cap=512,key_cap=16384,factor_cap=512,path_cap=64,node_cap=2048,**kw):
        if type(warmup) is not int or warmup<1:raise ValueError('invalid warmup')
        self.warmup=warmup;self.capacity=capacity
        self.kw=dict(factor_cap=factor_cap,path_cap=path_cap,node_cap=node_cap,**kw)
        self.active=Profile(evidence_cap,key_cap,**self.kw)
        self.calls=0;self.decision=None;self.profile_report=None
    def _run(self,method,*args):
        val=getattr(self.active,method)(*args);self.calls+=1
        if self.calls==self.warmup:
            rows,names=self.active.evidence();self.profile_report=self.active.report()
            chosen,self.decision=L.select(rows,names,self.capacity)
            wires={n[1] for n in chosen}
            certs=tuple(sorted(c for w,c in self.active.factor_records.items() if w in wires))
            self.decision['factor_certificates']=R.encode(certs)
            self.active=Selected(chosen,certs,**self.kw)
        return val
    def evaluate_wire(self,wire,env):return self._run('evaluate_wire',wire,env)
    def evaluate(self,t,env):return self._run('evaluate',t,env)
    def report(self):
        return dict(mode='factor_adaptive',calls=self.calls,warmup=self.warmup,capacity=self.capacity,
                    profile=self.profile_report,selection=self.decision,active=self.active.report())

def replay(report):
    """Replay every discovered symbolic cover and expansion, the fixed
    V154 symbolic selection and exact factor/name correspondence.
    """
    p=report['profile'];decision=report['selection']
    if p is None or decision is None:raise ValueError('incomplete learning phase')
    evidence=dict(R.decode(p['discovery_evidence']))
    certs=R.decode(p['certificates'])
    if set(evidence)!={c[0] for c in certs}:raise ValueError('certificate evidence mismatch')
    for c in certs:D.replay(c,evidence[c[0]])
    rows=R.decode(decision['rows']);catalog={n[0]:n for n in R.decode(decision['catalog'])}
    chosen,actual=L.select(rows,catalog,decision['capacity'])
    for k in ('rows','conflicts','query','selected','names','catalog','events','work','capacity'):
        if Q.A.canonical(actual[k])!=Q.A.canonical(decision[k]):raise ValueError('selection replay mismatch: '+k)
    selected=R.decode(decision['factor_certificates'])
    if selected!=tuple(sorted(c for c in certs if c[1] in {n[1] for n in chosen})):raise ValueError('factor selection mismatch')
    return chosen,selected
