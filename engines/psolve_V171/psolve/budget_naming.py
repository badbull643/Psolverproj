"""V142: resumable bounded composition, typed names for verified fragments.

Names only change the search alphabet and accounting. Promotion always
expands to ordinary V141 programs and uses the unmodified verifier.
A cutoff is a search outcome, never an impossibility proof.
"""
from collections import defaultdict
from itertools import product
from hashlib import sha256
import heapq,json,time
from . import compose_agenda as A, reasoning as R

def _hash(body):
    return 'fragment_'+sha256(A.canonical(body).encode()).hexdigest()[:20]

def _type(e,roots):
    if type(e) is str:return roots[e]
    ins,out,_=A.RULES[e[0]]
    if tuple(_type(x,roots) for x in e[1:])!=ins:raise ValueError('type mismatch')
    return out

def _make_fragment(e,kept,roots):
    holes=[]
    def visit(x):
        if x not in kept:
            if x not in holes:holes.append(x)
            return ('arg',holes.index(x))
        return (x[0],*(visit(y) for y in x[1:]))
    template=visit(e)
    body=dict(inputs=[_type(h,roots) for h in holes],output=_type(e,roots),
              template=R.encode(template),actions=len(kept))
    return dict(name=_hash(body),body=body)

def fragments(e,roots,minimum=3,maximum=5,arity_cap=3):
    """Connected backwards slices, with shared boundary expressions
    represented by the SAME argument. No literal data or root names."""
    found={}
    for anchor in sorted(A.op_cost(e),key=A.canonical):
        states={frozenset((anchor,))}
        for size in range(1,maximum+1):
            if size>=minimum:
                for kept in states:
                    # If boundary expression contains an included action,
                    # cost accounting is ambiguous; reject nonconvex slices.
                    if any(A.op_cost(x)&kept for node in kept for x in node[1:] if x not in kept):continue
                    f=_make_fragment(anchor,kept,roots)
                    if 0<len(f['body']['inputs'])<=arity_cap:found[f['name']]=f
            states={k|{x} for k in states for node in k for x in node[1:]
                    if type(x) is tuple and x not in k}
    return found

def mine(programs,minimum=3,maximum=5,support_min=2,library_cap=2,arity_cap=3):
    """programs: distinct checked (identity, expression, root types).
    Support counts distinct identities, not parameter replicas."""
    votes=defaultdict(set);catalog={}
    for identity,e,roots in programs:
        for name,f in fragments(e,roots,minimum,maximum,arity_cap).items():
            votes[name].add(identity);catalog[name]=f
    ranking=sorted((n for n,v in votes.items() if len(v)>=support_min),
       key=lambda n:(-(catalog[n]['body']['actions']-1)*len(votes[n]),len(catalog[n]['body']['inputs']),n))
    # Prefer one nonterminal name when possible: library must permit
    # intermediate reuse, not only shortcuts to terminal answers.
    intermediate=next((n for n in ranking if catalog[n]['body']['output']!='goal'),None)
    chosen=([intermediate] if intermediate is not None and library_cap else [])
    chosen+=( [n for n in ranking if n not in chosen][:max(0,library_cap-len(chosen))] )
    return [dict(fragment=catalog[n],support=sorted(votes[n])) for n in chosen]

class Registry:
    def __init__(self,fragments=()):
        self.names={}
        for f in fragments:
            # Immutable encoded definitions; validate canonical identity,
            # primitive rules and typed holes (no recursive name calls).
            f=json.loads(A.canonical(f));b=f['body'];name=f['name']
            if name!=_hash(b) or name in self.names:raise ValueError('fragment identity')
            types=b['inputs'];template=R.decode(b['template']);used=set();nodes=set()
            def check(e):
                if type(e) is not tuple or not e:raise ValueError('fragment expression')
                if e[0]=='arg':
                    if len(e)!=2 or type(e[1]) is not int or not 0<=e[1]<len(types):raise ValueError('argument index')
                    used.add(e[1]);return types[e[1]]
                if e[0] not in A.RULES:raise ValueError('unknown fragment primitive')
                ins,out,_=A.RULES[e[0]]
                if tuple(check(x) for x in e[1:])!=ins:raise ValueError('fragment type mismatch')
                nodes.add(e);return out
            if check(template)!=b['output'] or used!=set(range(len(types))) or len(nodes)!=b['actions'] or not 2<=len(nodes)<=32:raise ValueError('fragment shape')
            self.names[name]=(tuple(types),b['output'],template)
    def expand(self,e):
        if type(e) is str:return e
        op,*xs=e;xs=tuple(self.expand(x) for x in xs)
        if op not in self.names:
            if op not in A.RULES:raise ValueError('unknown action')
            return (op,*xs)
        ins,out,template=self.names[op]
        if len(xs)!=len(ins):raise ValueError('fragment arity')
        def sub(z):
            if z[0]=='arg':return xs[z[1]]
            return (z[0],*(sub(x) for x in z[1:]))
        return sub(template)
    def rules(self):
        rules=dict(A.RULES)
        for name,(ins,out,template) in self.names.items():
            def apply(c,*terms,template=template):
                memo={}
                def ev(z):
                    if z[0]=='arg':return terms[z[1]]
                    if z not in memo:memo[z]=A.RULES[z[0]][2](c,*(ev(x) for x in z[1:]))
                    return memo[z]
                return ev(template)
            rules[name]=(ins,out,apply)
        return rules
    def program(self,c,e):
        # Check declared surface types, then independently check expansion.
        def ty(x):
            if type(x) is str:return c.root_types[x]
            ins,out=(self.names[x[0]][:2] if x[0] in self.names else A.RULES[x[0]][:2])
            if tuple(ty(y) for y in x[1:])!=ins:raise ValueError('surface type mismatch')
            return out
        if ty(e)!='goal':raise ValueError('not goal')
        z=self.expand(e);A.build(c,z);return A.distill(c,z)

class Agenda:
    def __init__(self,contexts,registry=None,max_cost=12,register_cap=2500,agenda_cap=40000):
        if not contexts or any(c.root_types!=contexts[0].root_types for c in contexts):raise ValueError('heterogeneous root interface')
        self.cs=tuple(contexts);self.registry=registry or Registry();self.rules=self.registry.rules()
        self.max_cost=max_cost;self.register_cap=register_cap;self.agenda_cap=agenda_cap
        self.started=time.monotonic_ns()
        self.tables=[A.literal_table(c,4096) for c in contexts];self.targets=[tuple(y for _,y in t) for t in self.tables]
        self.accepted=defaultdict(list);self.terms={};self.values={};self.family_cache={};self.seen=set()
        self.observed=defaultdict(set);self.heap=[];self.trials=self.generated=self.dedup=self.goals=self.expanded=self.peak=self.errors=0
        self.reasons=set();self.valid=[]
        for name in A.root_names(contexts[0]):self.add(name)
    def add(self,e):
        if e in self.seen:return
        cost=len(A.op_cost(e))
        if cost>self.max_cost:return
        if len(self.heap)>=self.agenda_cap:self.reasons.add('agenda_cap');return
        self.seen.add(e);self.generated+=1
        heapq.heappush(self.heap,(cost,self.generated,e));self.peak=max(self.peak,len(self.heap))
    def schedule(self,e,ty):
        for op,(ins,out,fn) in self.rules.items():
            for k,b in enumerate(ins):
                if b!=ty:continue
                domains=[(e,) if j==k else tuple(self.accepted[v]) for j,v in enumerate(ins)]
                for xs in product(*domains):
                    if op.startswith('not_') and type(xs[0]) is tuple and xs[0][0]==op:continue
                    if op in ('and_goal','or_goal') and (xs[0]==xs[1] or A.canonical(xs[0])>A.canonical(xs[1])):continue
                    self.add((op,*xs))
    def step(self):
        cost,_,e=heapq.heappop(self.heap);self.trials+=1
        try:
            if type(e) is str:ty=self.cs[0].root_types[e];ts=tuple(c.roots[e] for c in self.cs)
            else:
                ins,ty,fn=self.rules[e[0]]
                ts=tuple(fn(c,*(self.terms[x][j] for x in e[1:])) for j,c in enumerate(self.cs))
            if ty in ('family','rows'):
                vals=tuple(A.eval_family(c,t) for c,t in zip(self.cs,ts))
                key=A.canonical(R.encode(vals));self.values[e]=vals
                self.family_cache[self.registry.expand(e)]=vals
            elif ty=='goal':
                self.goals+=1;vals=tuple(A.evaluate_goal(c,t,tab) for c,t,tab in zip(self.cs,ts,self.tables));key=A.canonical(vals)
                if all(x==y for x,y in zip(vals,self.targets)):
                    z=self.registry.expand(e);counts=[];elems=[]
                    for fam in A.family_registers(z):
                        if fam not in self.family_cache:
                            self.family_cache[fam]=tuple(A.eval_family(c,A.build(c,fam)[1]) for c in self.cs)
                        v=self.family_cache[fam];counts.append(sum(len(w) for w in v));elems.append(sum(len(row) for w in v for row in w))
                    try:A.goal_signature(z);eligible=True
                    except (A.Unsupported,TypeError,ValueError):eligible=False
                    self.valid.append(dict(surface=R.encode(e),expanded=R.encode(z),rows=sum(counts),elements=sum(elems),
                        surface_cost=cost,primitive_cost=len(A.op_cost(z)),transportable=eligible,trial=self.trials))
            else:key=A.canonical(R.encode(ts))
        except (ValueError,TypeError,KeyError,ArithmeticError):
            self.errors+=1;return
        if key in self.observed[ty]:self.dedup+=1;return
        self.observed[ty].add(key);self.terms[e]=ts;self.accepted[ty].append(e);self.expanded+=1;self.schedule(e,ty)
    def snapshot(self,depth,reason):
        pool=[v for v in self.valid if v['transportable']]
        selected=min(pool,key=lambda v:(v['rows'],v['elements'],v['primitive_cost'],v['trial']),default=None)
        return dict(depth=depth,reason=reason,trials=self.trials,accepted=self.expanded,generated=self.generated,
                    goals=self.goals,matches=len(self.valid),eligible=len(pool),errors=self.errors,queue=len(self.heap),
                    next_cost=self.heap[0][0] if self.heap else None,dedup=self.dedup,
                    reasons=sorted(self.reasons),selected=selected,
                    elapsed_ns=time.monotonic_ns()-self.started)
    def advance(self,depth,trial_cap,deadline_ns=None,milestones=(),on_milestone=None):
        if depth>self.max_cost:raise ValueError('depth exceeds retained ceiling')
        while True:
            if not self.heap:reason='retained_agenda_exhausted';break
            if self.heap[0][0]>depth:reason='depth_cutoff';break
            if self.trials>=trial_cap:reason='trial_cutoff';break
            if self.expanded>=self.register_cap:reason='register_cutoff';break
            if deadline_ns is not None and time.monotonic_ns()>=deadline_ns:reason='wall_cutoff';break
            self.step()
            if self.trials in milestones and on_milestone:on_milestone(self.snapshot(depth,'trial_milestone'))
        return self.snapshot(depth,reason)

class CheckedStore:
    """Exact per-process reuse. No unverified import, no context generalization.
    Store a canonical immutable copy, never the caller's mutable dictionary.
    A.validate/verify is unchanged; all cache misses pay full verification."""
    def __init__(self):
        self._certificates={};self.hits=0;self.misses=0;self.verifications=0;self.source_visits=0
    def _key(self,c,program):
        return A.canonical(dict(source=R.encode(c.source),parameters=c.parameters,program=program,verifier='finite_quantifier_transport_v1'))
    def prepare(self,c,program):
        # Reconstruct context from exact source and parameters, not mutable
        # caller-provided roots.
        key=self._key(c,program)
        if key in self._certificates:self.hits+=1
        else:
            self.misses+=1;clean=A.context(c.source,dict(c.parameters))
            cert=A.certificate(clean,program);A.verify(cert)
            self.verifications+=1;self.source_visits+=2*cert['visits']
            self._certificates[key]=A.canonical(cert)
        return json.loads(self._certificates[key])
    def optimize(self,c,program,**limits):
        cert=self.prepare(c,program)
        clean=A.context(c.source,dict(c.parameters))
        return A.optimize(clean,cert,**limits)
