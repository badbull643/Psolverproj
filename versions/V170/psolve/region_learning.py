"""V154: observe exact elementary evaluation objects; decide reuse by T.

Profile is the V153 coarse-plan control, with bounded observational data.
Selection is a normal term task, not another mathematical primitive.
A name authorizes *attempted* memoization only, never a result or proof.
No future observations enter a selection. Timing is noisy evidence.
"""
from collections import Counter
import time
from . import shared_evaluator as E, terms as T, task_population as Q, reasoning as R, reference_population as P, spaces as SP

# Evidence rows: stable exact structural identity and economic observations.
ID,CALLS,COMPUTED,REPEATS,REPEAT_NS,KEY_NS,WORK_NS,INVOCATIONS,KEYS=range(9)

def name_record(wire):
    t=R.decode(wire)
    if not E.pure(t) or Q.term_data(t)!=wire:raise ValueError('noncanonical or unsupported region')
    fv,ps=E.inputs(t)
    body=(wire,fv,ps)
    return ('evaluation_region_'+Q.digest(body),wire,fv,ps)

def check_name(record):
    if type(record) is not tuple or len(record)!=4 or name_record(record[1])!=record:
        raise ValueError('region name identity or dependencies')
    return record

class Profile(E.Evaluator):
    """No cross-invocation cache during observations. Actual repeated
    successful immutable computations, not equal outputs as recurrence.
    Inclusive computation time is not additive across nested regions.
    """
    def __init__(self,evidence_cap=512,key_cap=16384,**kw):
        super().__init__('coarse_plan',**kw)
        if any(type(c) is not int or c<0 for c in (evidence_cap,key_cap)):raise ValueError('invalid evidence cap')
        self.evidence_cap=evidence_cap;self.key_cap=key_cap
        self.observations={};self.seen={};self.stamps={};self.entries=Counter()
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
        refs=tuple(self._ref(self.values,x) for x in args)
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
                    self.seen[key]=epoch
                elif len(self.seen)<self.key_cap:
                    self.seen[key]=epoch;obs['keys']+=1
                else:self.entries['key_cutoffs']+=1
        elif not root and (op in E.DOMAINS or op=='byscore') and ((isinstance(val,SP.Space) and val.finite) or type(val) is list) and len(self.local)<self.memo_cap:
            self.local[key]=val
        else:self.counts['unretained']+=1
        if obs is not None:obs['key_ns']+=time.process_time_ns()-start
        return val

    def evidence(self):
        rows=[];names={}
        for ref,o in self.observations.items():
            name=name_record(self.syntax.resolve(ref));i=name[0];names[i]=name
            rows.append((i,o['calls'],o['computed'],o['repeats'],o['repeat_ns'],o['key_ns'],o['work_ns'],o['invocations'],o['keys']))
        return tuple(sorted(rows)),names
    def report(self):
        return {**super().report(),'evidence_cap':self.evidence_cap,'key_cap':self.key_cap,
                'evidence_regions':len(self.observations),'evidence_keys':len(self.seen),'evidence_counts':dict(self.entries)}

def selection_query():
    """Bounded rank of positive estimated net savings; ordinary T only.
    Measured repeated computation CPU minus observed key CPU, not a
    guaranteed saving, proof, or universally optimal name portfolio.
    Exclude candidates dominated by a higher-ranked overlapping region.
    """
    r,s,u,a=map(T.var,('_region','_other','_eligible','_rank'));rows=T.param('evidence')
    net=lambda x:x[REPEAT_NS]-x[KEY_NS]
    eligible=lambda x:(x[REPEATS]>0)&(x[INVOCATIONS]>=2)&(net(x)>0)
    better=lambda a,b:(net(a)>net(b))|((net(a)==net(b))&(a[ID]<b[ID]))
    conflicts=T.param('conflicts')
    candidates=T.setof(u,rows,eligible(u))
    survivors=T.setof(r,candidates,~T.exists(s,candidates,better(s,r)&T.member(T.wrap((s[ID],r[ID])),conflicts)))
    chosen=T.setof(r,survivors,T.count(a,survivors,better(a,r))<T.param('capacity'))
    return T.image(r,chosen,r[ID])

def conflicts_for(names):
    # Exact syntactic containment (not semantic overlap or independence).
    by_wire={n[1]:i for i,n in names.items()}
    pairs=set()
    for i,n in names.items():
        for t in T.walk(R.decode(n[1])):
            j=by_wire.get(Q.term_data(t))
            if j is not None and i!=j:pairs.update(((i,j),(j,i)))
    return frozenset(pairs)

def literal_selection(rows,conflicts,capacity):
    ordered=sorted((r for r in rows if r[REPEATS]>0 and r[INVOCATIONS]>=2 and r[REPEAT_NS]>r[KEY_NS]),
                   key=lambda r:(r[KEY_NS]-r[REPEAT_NS],r[ID]))
    survivors=[r[ID] for i,r in enumerate(ordered) if not any((s[ID],r[ID]) in conflicts for s in ordered[:i])]
    return frozenset(survivors[:capacity])

def select(rows,names,capacity=4):
    """An actual ordinary engine task over reified evaluator evidence.
    Run separately from the workload graph, with explicit transition cost.
    Emit a second dependent term task returning exact name records.
    """
    if type(capacity) is not int or capacity<0:raise ValueError('invalid name cap')
    if len(rows)!=len(names) or {r[ID] for r in rows}!=set(names):raise ValueError('evidence/name mismatch')
    for r in rows:
        if len(r)!=9 or any(type(v) is not int or v<0 for v in r[1:]) or r[REPEATS]>r[COMPUTED] or r[COMPUTED]>r[CALLS] or r[INVOCATIONS]>r[CALLS] or r[KEYS]>r[COMPUTED] or r[REPEAT_NS]>r[WORK_NS]:raise ValueError('invalid region evidence')
        if check_name(names[r[ID]])[0]!=r[ID]:raise ValueError('region identity mismatch')
    start=time.process_time_ns();conflicts=conflicts_for(names)
    p=P.runtime({'max_objects':4,'max_depth':2,'max_steps':2},{})
    i=p.submit(Q.descriptor('term',selection_query(),env={'evidence':rows,'capacity':capacity,'conflicts':conflicts}));p.step(i)
    chosen=p.records[i].public
    if chosen!=literal_selection(rows,conflicts,capacity):raise ValueError('symbolic selection differs from literal check')
    r=T.var('_name');q=T.setof(r,T.param('names'),T.member(r[0],T.param('selected')))
    j=p.submit(Q.descriptor('term',q,env={'names':tuple(sorted(names.values()))},deps=(i,),options={'input_names':('selected',)},depth=1));p.step(j)
    result=tuple(sorted(p.records[j].public))
    if result!=tuple(sorted(names[k] for k in chosen)):raise ValueError('name projection mismatch')
    return result,dict(rows=R.encode(rows),conflicts=R.encode(conflicts),query=R.encode(selection_query()),selected=sorted(chosen),
                       names=R.encode(result),catalog=R.encode(tuple(sorted(names.values()))),events=p.events,work=p.work,cpu_ns=time.process_time_ns()-start,capacity=capacity)

def contains_named(wire,wires):
    if wire in wires:return True
    if type(wire) is tuple and len(wire)==3 and wire[0]=='term':
        return any(contains_named(x,wires) for x in wire[2])
    return False

class Selected(E.Evaluator):
    """Exact named region permission; no frozen value or proof is loaded.
    Unmatched wire terms use the unaltered reference evaluator.
    Matching plans use V153 local guards on existing cached boundaries,
    but cross-invocation memo only for the selected exact names.
    """
    def __init__(self,names=(),**kw):
        super().__init__('coarse_plan',**kw)
        self.names=tuple(check_name(n) for n in names)
        self.wires=frozenset(n[1] for n in self.names)
        if len(self.names)!=len(self.wires):raise ValueError('duplicate names')
        self.matches={};self.permissions={}
    def cross_enabled(self,ref,root):
        allowed=self.permissions.get(ref)
        if allowed is None:
            allowed=self.syntax.resolve(ref) in self.wires
            self.permissions[ref]=allowed
        return allowed
    def _region_ids(self,t):
        if not self.wires:return set()
        return {id(u) for u in T.walk(t) if u.op not in ('const','var','param') and Q.term_data(u) in self.wires}
    def _call(self,ref,fn,args,op,root):
        self.counts['requests']+=1
        refs=tuple(self._ref(self.values,x) for x in args)
        if any(x is None for x in refs):
            self.counts['unkeyed']+=1;self.counts['computations']+=1;self.regions[(op,'computations')]+=1
            return fn(*args)
        key=(ref,refs)
        cross=self.cross_enabled(ref,root)
        if cross and key in self.memo:
            self.counts['cross_hits']+=1;self.regions[(op,'cross_hits')]+=1;return self.memo[key]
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

    def evaluate_wire(self,wire,env):
        start=time.process_time_ns()
        try:match=self.matches.get(wire) if self.wires else False
        except TypeError:match=False
        if match is None:
            match=contains_named(wire,self.wires)
            if len(self.matches)<self.plan_cap:self.matches[wire]=match
        if not match:
            self.counts['evaluations']+=1;self.counts['unmatched']+=1
            try:return T.fast(R.decode(wire))(env)
            finally:self.cpu_ns+=time.process_time_ns()-start
        self.cpu_ns+=time.process_time_ns()-start
        return super().evaluate_wire(wire,env)
    def evaluate(self,t,env):
        if not self.wires:
            start=time.process_time_ns();self.counts['evaluations']+=1;self.counts['unmatched']+=1
            try:return T.fast(t)(env)
            finally:self.cpu_ns+=time.process_time_ns()-start
        return super().evaluate(t,env)
    def report(self):
        return {**super().report(),'mode':'selected','names':R.encode(self.names),'matched_plans':sum(self.matches.values())}

class Adaptive:
    """One finite discovery phase followed by a fresh selective evaluator.
    Separate meta-task events are retained and paid, not inserted into the
    existing workload trace. No truth or cached values cross the phase.
    """
    def __init__(self,warmup=24,capacity=4,evidence_cap=512,key_cap=16384,**kw):
        if type(warmup) is not int or warmup<1:raise ValueError('invalid warmup')
        self.warmup=warmup;self.capacity=capacity;self.kw=kw;self.active=Profile(evidence_cap,key_cap,**kw)
        self.calls=0;self.decision=None;self.profile_report=None
    def _run(self,method,*args):
        val=getattr(self.active,method)(*args);self.calls+=1
        if self.calls==self.warmup:
            rows,names=self.active.evidence();self.profile_report=self.active.report()
            chosen,self.decision=select(rows,names,self.capacity)
            self.active=Selected(chosen,**self.kw)
        return val
    def evaluate_wire(self,wire,env):return self._run('evaluate_wire',wire,env)
    def evaluate(self,t,env):return self._run('evaluate',t,env)
    def report(self):
        return dict(mode='adaptive',calls=self.calls,warmup=self.warmup,capacity=self.capacity,
                    profile=self.profile_report,selection=self.decision,active=self.active.report())
