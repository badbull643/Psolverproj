"""V143: hierarchical typed names and symbolic allocation of retained agendas.

No new primitive term or proof rule. A control query is an ordinary finite
minimum over available actions, including optional pause. Its result is
checked by an ordinary existential witness. Independent primitive and
named agendas retain their own observational quotients and frontiers.
"""
from collections import defaultdict
from itertools import product
from hashlib import sha256
import time,json
from . import budget_naming as B,compose_agenda as A,terms as T,reasoning as R
from .evaluate import witness_term

def identity(body):
    return 'hier_'+sha256(A.canonical(body).encode()).hexdigest()[:20]

def nodes(e):
    if type(e) is str or e[0]=='arg':return set()
    return {e}.union(*(nodes(x) for x in e[1:]))

def replace_args(e,xs):
    if e[0]=='arg':return xs[e[1]]
    return (e[0],*(replace_args(x,xs) for x in e[1:]))

class Hierarchy(B.Registry):
    """Prior definitions only; retain symbolic dependency graph but compile
    each checked typed template to ordinary primitive actions for evaluation."""
    def __init__(self,base=(),definitions=()):
        super().__init__(base)
        self.definitions=[]
        for v in definitions:
            v=json.loads(A.canonical(v));b=v['body'];name=v['name']
            if name!=identity(b) or name in self.names:raise ValueError('hierarchical identity')
            if set(b)!=set(('inputs','output','template','actions','primitive_actions')):raise ValueError('hierarchical schema')
            ins=tuple(b['inputs']);surface=R.decode(b['template']);used=set()
            def compile(e):
                if type(e) is not tuple or not e:raise ValueError('template')
                op,*xs=e
                if op=='arg':
                    if len(xs)!=1 or type(xs[0]) is not int or not 0<=xs[0]<len(ins):raise ValueError('arg')
                    used.add(xs[0]);return ins[xs[0]],e
                args=[compile(x) for x in xs]
                if op in self.names:
                    i,o,template=self.names[op]
                    z=replace_args(template,tuple(x[1] for x in args))
                elif op in A.RULES:
                    i,o,_=A.RULES[op];z=(op,*(x[1] for x in args))
                else:raise ValueError('forward or unknown name')
                if tuple(x[0] for x in args)!=i:raise ValueError('hierarchical type')
                return o,z
            out,expanded=compile(surface)
            if out!=b['output'] or used!=set(range(len(ins))) or not 2<=len(nodes(surface))==b['actions']<=32 or not 2<=len(nodes(expanded))==b['primitive_actions']<=32:
                raise ValueError('hierarchical shape')
            if not any(z[0] in self.names for z in nodes(surface)):raise ValueError('no lower-name call')
            self.names[name]=(ins,out,expanded);self.definitions.append(v)

def match(template,e,bindings):
    if template[0]=='arg':
        i=template[1]
        if i in bindings:return bindings[i]==e
        bindings[i]=e;return True
    if type(e) is not tuple or e[0]!=template[0] or len(e)!=len(template):return False
    return all(match(t,x,bindings) for t,x in zip(template[1:],e[1:]))

def compress(e,registry):
    if type(e) is str:return e
    # Largest checked primitive template first. Repeated holes must match
    # the same expression; no source literals are introduced.
    for n,(ins,out,t) in sorted(registry.names.items(),key=lambda item:(-len(nodes(item[1][2])),item[0])):
        args={}
        if match(t,e,args) and len(args)==len(ins):
            return (n,*(compress(args[i],registry) for i in range(len(ins))))
    return (e[0],*(compress(x,registry) for x in e[1:]))

def mine_hierarchy(programs,base,minimum=3,maximum=5,arity_cap=3,support_min=2,cap=1):
    reg=Hierarchy(base);votes=defaultdict(set);catalog={}
    def ty(e,roots):
        if type(e) is str:return roots[e]
        i,o=(reg.names[e[0]][:2] if e[0] in reg.names else A.RULES[e[0]][:2])
        if tuple(ty(x,roots) for x in e[1:])!=i:raise ValueError('surface type')
        return o
    for pid,e,roots in programs:
        surface=compress(e,reg)
        if reg.expand(surface)!=e:raise ValueError('compression mismatch')
        for anchor in sorted(A.op_cost(surface),key=A.canonical):
            states={frozenset((anchor,))}
            for size in range(1,maximum+1):
                if size>=minimum:
                    for kept in states:
                        if not any(x[0] in reg.names for x in kept):continue
                        if any(A.op_cost(x)&kept for n in kept for x in n[1:] if x not in kept):continue
                        holes=[]
                        def visit(x):
                            if x not in kept:
                                if x not in holes:holes.append(x)
                                return ('arg',holes.index(x))
                            return (x[0],*(visit(y) for y in x[1:]))
                        t=visit(anchor)
                        if not 0<len(holes)<=arity_cap:continue
                        # Expand prior name references in the template.
                        def ex(x):
                            if x[0]=='arg':return x
                            xs=tuple(ex(y) for y in x[1:])
                            return replace_args(reg.names[x[0]][2],xs) if x[0] in reg.names else (x[0],*xs)
                        b=dict(inputs=[ty(h,roots) for h in holes],output=ty(anchor,roots),template=R.encode(t),actions=len(nodes(t)),primitive_actions=len(nodes(ex(t))))
                        if b['primitive_actions']>32:continue
                        name=identity(b);v=dict(name=name,body=b)
                        Hierarchy(base,[v]);catalog[name]=v;votes[name].add(pid)
                states={k|{x} for k in states for n in k for x in n[1:] if type(x) is tuple and x not in k}
    ranking=sorted((n for n in votes if len(votes[n])>=support_min),
       key=lambda n:(-(catalog[n]['body']['actions']-1)*len(votes[n]),len(catalog[n]['body']['inputs']),n))
    return [dict(fragment=catalog[n],support=sorted(votes[n])) for n in ranking[:cap]]

def score(v):
    return None if v is None else (v['rows'],v['elements'],v['primitive_cost'])

def better(x,y):
    return x is not None and (y is None or tuple(x)<tuple(y))

def symbolic_choice(rows,policy,have_best,stale,spent,force=False):
    """rows are (arm id, available, spent, lag, local recent gain, queue pressure).
    Score and feasibility built as ordinary terms, not pre-ranked Python rows.
    The stop action is -1 and is eligible only after a checked incumbent."""
    if not rows or any(len(r)!=6 for r in rows):raise ValueError('bad options')
    if len({r[0] for r in rows})!=len(rows) or any(r[0]<0 for r in rows):raise ValueError('bad ids')
    rowdata=tuple(tuple(r) for r in rows)+((-1,True,0,0,0,0),)
    x=T.var('_allocation');d=T.wrap(rowdata)
    stop=(x[0]==-1)
    # Fixed disclosed policy grammar, tuned constants on prior contexts.
    a=T.var('_arm')
    explored=T.forall(a,T.wrap(tuple(tuple(r) for r in rows)),(a[2]>0)|~a[1])
    can_stop=T.wrap(have_best)&(T.wrap(stale)>=policy['patience'])&(T.wrap(spent)>=policy['min_trials'])&T.wrap(not force)&explored
    allowed=T.if_(stop,can_stop,x[1])
    urgency=T.if_(stop,-1,T.if_((x[2]==0)|(x[3]>=policy['fairness']),0,T.if_(x[4]>0,1,2)))
    metric=T.wrap((urgency,-x[4],x[5],x[2],x[0]))
    q=T.minimum(x,d,metric,allowed);best=T.fast(q)({})
    w=T.exists(x,d,allowed&(metric==T.wrap(best)))
    witness=witness_term(w,{})
    if best is None:
        assert not witness['value'];selected=None
    else:
        assert witness['value'];selected=witness['witness'][0]
    return dict(rows=R.encode(rowdata),policy=policy,have_best=have_best,stale=stale,spent=spent,force=force,
                query=R.encode(q),value=R.encode(best),witness_query=R.encode(w),witness=R.encode(witness.get('witness')),selected=selected)

def verify_decision(rec):
    rows=R.decode(rec['rows'])[:-1]
    if symbolic_choice(rows,rec['policy'],rec['have_best'],rec['stale'],rec['spent'],rec['force'])!=rec:raise ValueError('decision replay')
    return True

def select_policy(records):
    # Maximise number of checked cases, then quality per fixed prior
    # case order, then consumed work; compare only these finite policies.
    x=T.var('_policy');d=T.wrap(tuple((i,r['missing'],tuple(tuple(s) for s in r['quality']),r['trials']) for i,r in enumerate(records)))
    metric=T.wrap((x[1],x[2],x[3],x[0]));q=T.minimum(x,d,metric);best=T.fast(q)({})
    w=T.exists(x,d,metric==T.wrap(best));ans=witness_term(w,{})
    assert ans['value']
    return dict(query=R.encode(q),value=R.encode(best),witness_query=R.encode(w),witness=R.encode(ans['witness']),selected=ans['witness'][0])

class Lane:
    def __init__(self,cs,registry,limits,checked):
        self.a=B.Agenda(cs,registry,limits['max_cost'],limits['register_cap'],limits['agenda_cap'])
        self.cs=cs;self.reg=registry;self.checked=checked;self.best=None;self.last_gain=0;self.lag=0
        self.avail=True;self.checked_probes=0
    def slice(self,n,deadline=None):
        a=self.a;prev=a.trials
        s=a.advance(a.max_cost,prev+n,deadline)
        # Attempt best reached candidates; a failed transport must not
        # prevent trying a distinct candidate. Reuse exact per-task checks.
        for v in sorted((v for v in a.valid if v['transportable']),key=lambda v:(score(v),v['trial'])):
            if not better(score(v),score(self.best)):break
            z=R.decode(v['expanded']);p=self.reg.program(self.cs[0],R.decode(v['surface']));key=p['name']
            if p!=A.distill(self.cs[0],z):raise ValueError('surface expansion mismatch')
            if key not in self.checked:
                self.checked_probes+=1;checks=[]
                for c in self.cs:
                    try:
                        cert=A.certificate(c,p);A.verify(cert);checks.append(dict(certificate=cert))
                    except (A.Unsupported,ValueError,TypeError) as e:checks.append(dict(rejection=str(e)))
                self.checked[key]=dict(program=p,checks=checks)
            if self.checked[key]['program']!=p:raise ValueError('program identity collision')
            if all('certificate' in x for x in self.checked[key]['checks']):
                old=self.best;self.best=v;self.last_gain=int(better(score(v),score(old)));break
        else:pass
        # reset gain if no score improvement this quantum (even when best exists)
        self.avail=s['reason'] not in ('retained_agenda_exhausted','register_cutoff')
        return dict(consumed=a.trials-prev,spent=a.trials,available=self.avail,queue=s['queue'],
                    generated=s['generated'],reason=s['reason'],reasons=s['reasons'],best=self.best,
                    checked_probes=self.checked_probes,expanded=s['accepted'],errors=s['errors'])
    def step(self,n,deadline=None):
        old=score(self.best);s=self.slice(n,deadline);self.last_gain=int(better(score(self.best),old));s['gain']=self.last_gain
        return s

class Allocation:
    def __init__(self,policy,arms,quantum):
        self.policy=policy;self.quantum=quantum
        self.state=[dict(spent=0,available=True,queue=0,gain=0,lag=0,best=None) for _ in arms]
        self.spent=0;self.stale=0;self.best=None;self.decisions=[]
    def choose(self,force=False):
        rows=[(i,s['available'],s['spent'],s['lag'],s['gain'],s['queue']//1024) for i,s in enumerate(self.state)]
        d=symbolic_choice(rows,self.policy,self.best is not None,self.stale,self.spent,force)
        self.decisions.append(d);return d['selected']
    def update(self,i,s):
        before=score(self.best);self.spent+=s['consumed']
        for n,k in enumerate(self.state):
            k['lag']=0 if n==i else k['lag']+1
        self.state[i].update(s)
        if better(score(s['best']),before):self.best=s['best'];self.stale=0
        else:self.stale+=1

def simulate(trace,policy,arms,quantum,cap):
    a=Allocation(policy,arms,quantum);positions=[0]*len(arms)
    while a.spent<cap:
        i=a.choose()
        if i is None or i==-1:break
        steps=trace[arms[i]]
        if positions[i]>=len(steps):
            a.state[i]['available']=False;continue
        s=steps[positions[i]];positions[i]+=1
        if a.spent+s['consumed']>cap:break
        a.update(i,s)
    return dict(spent=a.spent,best=a.best,decisions=a.decisions,positions=positions)

class LivePortfolio:
    """Retain actual lanes, proof ledger and controller state across calls.
    A policy pause or wall cutoff can be resumed with a larger cumulative
    allowance. Primitive lane remains independent; no name alters its heap."""
    def __init__(self,cs,arm_factories,limits,policy):
        if not arm_factories:raise ValueError('empty portfolio')
        self.cs=cs;self.arms=tuple(arm_factories);self.factories=arm_factories;self.limits=limits
        self.checked={};self.lanes={};self.alloc=Allocation(policy,self.arms,limits['quantum'])
        self.steps=[]
    def advance(self,cap,deadline=None,force=False,replay=None):
        if cap<self.alloc.spent:raise ValueError('cumulative allowance must not shrink')
        a=self.alloc;stop='trial_cutoff'
        while a.spent<cap:
            if deadline is not None and time.monotonic_ns()>=deadline:stop='wall_cutoff';break
            i=a.choose(force)
            if i is None:stop='retained_agendas_exhausted';break
            if i==-1:stop='policy_pause';break
            if i not in self.lanes:self.lanes[i]=Lane(self.cs,self.factories[self.arms[i]](),self.limits,self.checked)
            n=min(self.limits['quantum'],cap-a.spent)
            if replay is not None:
                old=replay['steps'][len(self.steps)];assert old['arm']==self.arms[i]
                if old['state']['reason']=='wall_cutoff':n=old['state']['consumed']
            s=self.lanes[i].step(n,deadline)
            if replay is not None and old['state']['reason']=='wall_cutoff':
                assert s['consumed']==old['state']['consumed'];s['reason']='wall_cutoff';s['available']=old['state']['available']
            a.update(i,s);self.steps.append(dict(arm=self.arms[i],state=s,total=a.spent))
            if s['reason']=='wall_cutoff':stop='wall_cutoff';break
            if replay is not None and len(self.steps)==len(replay['steps']) and replay['stop']=='wall_cutoff':
                stop='wall_cutoff';break
        return stop

class RoundRobinAllocation(Allocation):
    """Exploratory control: same pause rule, ignore gain and pressure.
    Fairness=1 and least-spent tie break approximate round-robin slices."""
    def choose(self,force=False):
        rows=[(i,s['available'],s['spent'],s['lag'],0,0) for i,s in enumerate(self.state)]
        d=symbolic_choice(rows,self.policy,self.best is not None,self.stale,self.spent,force)
        self.decisions.append(d);return d['selected']
