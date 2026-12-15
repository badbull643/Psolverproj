"""V125: proof programs as optimizable finite DAG objects.

An archive is a checked root-context primitive DAG. Recombine only inference
instances already replayed for the *exact same* premise syntax. Parent proof
identity is retained, so joint cost counts shared nodes once. No new kernel
rule and no heuristic semantic equality. Bounds apply to discovery and
recombination separately.
"""
from dataclasses import dataclass,asdict
from collections import defaultdict
from itertools import product
from functools import lru_cache
import json
from . import terms as T, reasoning as R, obligations as O, egraph as G, lemmas as L, scoped as C, spaces as S

canonical=L.canonical
WEIGHTS={'conjunct':1,'unname':1,'instantiate_one':2,'algebra':4,'algebra_typed':4,'equation':3,'rewrite':2}
OBJECTIVES={'steps':1,'work':2,'information':3}

@dataclass(frozen=True)
class Limits:
    rounds:int=24
    options_per_fact:int=64
    candidate_checks:int=20000
    nodes:int=4096
    joint_checks:int=4096
    def __post_init__(self):
        if any(type(v) is not int or v<1 for v in asdict(self).values()):raise ValueError('invalid proof optimization limits')

def _weights(weights):
    w=dict(WEIGHTS if weights is None else weights)
    if set(w)!=set(WEIGHTS) or any(type(v) is not int or v<1 for v in w.values()):raise ValueError('invalid proof work weights')
    return w

def archive(context,steps):
    return dict(context=context.to_data(),steps=[s.to_data() for s in steps])

def from_snapshot(snapshot):
    C.verify_snapshot(snapshot)
    return dict(context=snapshot['graph']['context'],steps=snapshot['graph']['steps'])

def decode_archive(data):
    if set(data)!= {'context','steps'} or type(data['steps']) is not list:raise ValueError('invalid proof archive')
    c=O.context_from_data(data['context']);ss=tuple(O.Step.from_data(s) for s in data['steps'])
    return c,ss,O.replay(c,ss)

@dataclass(frozen=True,eq=False)
class Node:
    key:str
    step:O.Step|None
    deps:frozenset
    nodes:frozenset
    ancestors:frozenset
    work:int

@dataclass(frozen=True,eq=False)
class Choice:
    roots:tuple
    deps:frozenset
    nodes:frozenset
    work:int
    def row(self,i):return (i,len(self.nodes),self.work,len(self.deps),tuple(sorted(self.deps)),self.roots)
    def rank(self):return (len(self.nodes),self.work,len(self.deps),tuple(sorted(self.deps)),self.roots)

def dominates(a,b):
    return a.deps<=b.deps and len(a.nodes)<=len(b.nodes) and a.work<=b.work and (
        a.deps!=b.deps or len(a.nodes)<len(b.nodes) or a.work<b.work)

class Optimizer:
    def __init__(self,data,targets,available=None,weights=None,limits=Limits()):
        self.context,steps,facts=decode_archive(data)
        if type(targets) is not tuple or not targets or len(targets)>8 or any(not isinstance(t,T.Node) for t in targets):raise ValueError('invalid proof targets')
        self.targets=targets;self.weights=_weights(weights);self.limits=limits
        self.n=len(self.context.assumptions);self.nodes=[];self.pools=defaultdict(list);self.edges=[];self.interned={}
        self.available=frozenset(range(self.n) if available is None else available)
        if any(type(i) is not int or not 0<=i<self.n for i in self.available):raise ValueError('invalid available assumption indices')
        self.reasons=set();self.checks=0;self.joint_checks=0;self.rounds=0
        keys=tuple(O.key(t) for t in facts)
        for i,k in enumerate(keys[:self.n]):
            self.nodes.append(Node(k,None,frozenset((i,)),frozenset(),frozenset((k,)),0))
            if i in self.available:self.pools[k].append(i)
        # Edge identity depends on exact conclusion, premise statements,
        # operation and its source position, not the historical register IDs.
        seen=set()
        for i,s in enumerate(steps,self.n):
            src=None if s.source is None else s.premises.index(s.source)
            ps=tuple(keys[j] for j in s.premises);k=keys[i]
            token=(k,s.operation,canonical(R.encode(s.arguments)),src,ps)
            if token not in seen:seen.add(token);self.edges.append((k,s.operation,s.arguments,src,ps))
        self.edge_count=len(self.edges)
        # Exact backwards dependency closure; irrelevant archive instances
        # cannot participate in a proof of the requested statements.
        needed={O.key(t) for t in targets};by_conclusion=defaultdict(list)
        for e in self.edges:by_conclusion[e[0]].append(e)
        agenda=list(needed)
        while agenda:
            k=agenda.pop()
            for e in by_conclusion[k]:
                for q in e[4]:
                    if q not in needed:needed.add(q);agenda.append(q)
        self.edges=[e for e in self.edges if e[0] in needed]
        self._relax()
        self.choices=self._joint()
        self.frontier=tuple(c for c in self.choices if not any(dominates(o,c) for o in self.choices))
        self.rows=tuple(c.row(i) for i,c in enumerate(self.frontier))
    def _relax(self):
        checked=set()
        for r in range(self.limits.rounds):
            self.rounds=r+1;changed=False
            for e,(k,op,args,src,ps) in enumerate(self.edges):
                pools=[tuple(self.pools[p]) for p in ps]
                if any(not p for p in pools):continue
                for refs in product(*pools):
                    token=(e,refs)
                    if token in checked:continue
                    checked.add(token);self.checks+=1
                    if self.checks>self.limits.candidate_checks:
                        self.reasons.add('candidate_budget');return
                    parent=[self.nodes[i] for i in refs]
                    ancestors=frozenset().union(*(p.ancestors for p in parent))
                    if k in ancestors:continue # a cyclic reproving path
                    if len(self.pools[k])>=self.limits.options_per_fact:
                        self.reasons.add('fact_option_budget');continue
                    if len(self.nodes)>=self.limits.nodes:
                        self.reasons.add('proof_node_budget');return
                    st=O.Step(op,None if src is None else refs[src],args,refs)
                    # A canonical concrete inference with the identical parent
                    # proof identities is shared, including across joint goals.
                    ident=(k,canonical(st.to_data()))
                    if ident in self.interned:continue
                    j=len(self.nodes);self.interned[ident]=j
                    ns=frozenset().union(*(p.nodes for p in parent))|{j}
                    ds=frozenset().union(*(p.deps for p in parent))
                    work=self.weights[op]+sum(self.weights[self.nodes[v].step.operation] for v in ns if v!=j)
                    self.nodes.append(Node(k,st,ds,ns,ancestors|{k},work))
                    self.pools[k].append(j);changed=True
            if not changed:return
        self.reasons.add('round_budget')
    def _joint(self):
        pools=[tuple(self.pools[O.key(t)]) for t in self.targets];choices=[]
        if any(not p for p in pools):return ()
        for roots in product(*pools):
            self.joint_checks+=1
            if self.joint_checks>self.limits.joint_checks:self.reasons.add('joint_budget');break
            ns=frozenset().union(*(self.nodes[i].nodes for i in roots));ds=frozenset().union(*(self.nodes[i].deps for i in roots))
            work=sum(self.weights[self.nodes[i].step.operation] for i in ns)
            choices.append(Choice(roots,ds,ns,work))
        return tuple(sorted(choices,key=lambda c:c.rank()))
    def stats(self):
        return dict(archive_edges=self.edge_count,relevant_edges=len(self.edges),candidate_checks=self.checks,proof_nodes=len(self.nodes)-self.n,
                    joint_checks=self.joint_checks,complete_within_archive=not self.reasons,reasons=sorted(self.reasons),
                    joint_candidates=len(self.choices),frontier_size=len(self.frontier),rounds=self.rounds)
    def bundle(self,i):
        if type(i) is not int or not 0<=i<len(self.frontier):raise ValueError('invalid frontier choice')
        c=self.frontier[i];mapping={i:i for i in range(self.n)};steps=[]
        for j in sorted(c.nodes):
            st=self.nodes[j].step;mapping[j]=self.n+len(steps);steps.append(C._map_step(st,mapping))
        result=dict(context=self.context.to_data(),steps=[s.to_data() for s in steps],targets=R.encode(self.targets),
                    results=[mapping[i] for i in c.roots],dependencies=sorted(c.deps),
                    costs=dict(steps=len(c.nodes),work=c.work,information=len(c.deps)),weights=self.weights)
        verify_bundle(result)
        return result

def verify_bundle(bundle):
    c=O.context_from_data(bundle['context']);ss=tuple(O.Step.from_data(s) for s in bundle['steps']);facts=O.replay(c,ss);n=len(c.assumptions)
    targets=R.decode(bundle['targets']);rs=bundle['results']
    if type(targets) is not tuple or type(rs) is not list:raise ValueError('malformed optimized proof results')
    if len(targets)!=len(rs) or not rs or any(type(i) is not int or not 0<=i<len(facts) for i in rs):raise ValueError('invalid optimized proof results')
    if any(not R.same(t,facts[i]) for t,i in zip(targets,rs)):raise ValueError('wrong optimized proof conclusion')
    used=set();deps=set();todo=list(rs)
    while todo:
        i=todo.pop()
        if i<n:deps.add(i);continue
        if i in used:continue
        used.add(i);todo.extend(ss[i-n].premises)
    if len(used)!=len(ss):raise ValueError('extraneous proof step')
    weights=_weights(bundle['weights']);cost=dict(steps=len(ss),work=sum(weights[s.operation] for s in ss),information=len(deps))
    declared_deps=bundle['dependencies'];declared_cost=bundle['costs']
    if type(declared_deps) is not list or any(type(i) is not int for i in declared_deps) or type(declared_cost) is not dict or any(type(v) is not int for v in declared_cost.values()) or sorted(deps)!=declared_deps or cost!=declared_cost:raise ValueError('forged proof costs/dependencies')
    return tuple(facts[i] for i in rs)

def programs(bundle):
    verify_bundle(bundle);c=O.context_from_data(bundle['context']);steps=tuple(O.Step.from_data(s) for s in bundle['steps'])
    return tuple(G.slice_program(c,steps,i) for i in bundle['results'])

def project_context(bundle,index=0):
    """Prove a target under only the used assumptions (FactContext only).
    Numeric sort declarations are unchanged; this is not semantic necessity.
    """
    p=programs(bundle)[index]
    if not isinstance(p.obligation,O.FactContext):raise ValueError('projection requires a fact context')
    n=len(p.obligation.assumptions);deps=set()
    for j in [p.result,*[i for st in p.steps for i in st.premises]]:
        if j<n:deps.add(j)
    keep=tuple(sorted(deps));mapping={i:k for k,i in enumerate(keep)}
    c=O.FactContext(tuple(p.obligation.assumptions[i] for i in keep),p.obligation.numeric_symbols)
    ss=[]
    for j,st in enumerate(p.steps,n):
        mapping[j]=len(keep)+len(ss);ss.append(C._map_step(st,mapping))
    out=O.Program(c,tuple(ss),mapping[p.result]);assert R.same(out.run(),p.run())
    return keep,out

def _pack(data,targets,available,weights,limits):
    return dict(archive=data,targets=R.encode(targets),available=None if available is None else list(available),weights=_weights(weights),limits=asdict(limits))

class FrontierSpace(S.Space):
    kind='verified proof DAG cost frontier'
    finite=True
    def __init__(self,d):
        self.optimizer=Optimizer(d['archive'],R.decode(d['targets']),d['available'],d['weights'],Limits(**d['limits']))
        self.rows=self.optimizer.rows
    def __iter__(self):return iter(self.rows)
    def size(self):return len(self.rows)

@lru_cache(maxsize=16)
def frontier_space(data):return FrontierSpace(json.loads(data))

def domain(data,targets,available=None,weights=None,limits=Limits()):
    return T.Node('dom_proof_frontier',T.wrap(canonical(_pack(data,targets,available,weights,limits))))

def frontier_query(data,targets,available=None,weights=None,limits=Limits()):
    x=T.var('_proof');return T.setof(x,domain(data,targets,available,weights,limits),T.wrap(True))

def optimize(data,targets,objective='steps',available=None,weights=None,limits=Limits()):
    from .evaluate import witness_term
    if objective not in OBJECTIVES:raise ValueError('unknown proof objective')
    d=domain(data,targets,available,weights,limits);x=T.var('_proof')
    q=T.minimum(x,d,x[OBJECTIVES[objective]]);score=T.fast(q)({})
    sp=frontier_space(d.args[0].args[0]);stats=sp.optimizer.stats()
    out=dict(objective=objective,minimum_query=R.encode(q),score=score,frontier=R.encode(sp.rows),stats=stats)
    if score is None:return dict(out,status='unresolved_budget' if stats['reasons'] else 'no_proof_in_archive',bundle=None)
    w=T.exists(x,d,x[OBJECTIVES[objective]]==score);answer=witness_term(w,{})
    if not answer['value']:raise ValueError('proof frontier witness missing')
    return dict(out,status='proved_best_recorded' if stats['reasons'] else 'proved_minimum_in_archive',
                witness_query=R.encode(w),witness=R.encode(answer['witness']),bundle=sp.optimizer.bundle(answer['witness'][0]))

def collect(context,grammar,targets,max_depth=4,max_states=256,max_archive_steps=2048):
    """Collect checked evidence from a bounded ordinary dependent path search.

    All archived proofs share the same root context. Joining their *verified
    primitive instances* is sound, but does not publish facts in any sibling
    search state or establish a shorter legal outer procedure.
    """
    from . import synthesis as Y
    if not grammar.incremental:raise ValueError('collection requires scoped grammar')
    if type(max_archive_steps) is not int or max_archive_steps<1:raise ValueError('invalid archive cap')
    # Register exact numeric requests in the ordinary grammar.
    for t in targets:grammar=Y.goal_grammar(Y.Goal(context,'fact',t),grammar)
    space=Y.program_space(canonical(context.to_data()),canonical(grammar.to_data()),max_depth,max_states)
    n=len(context.assumptions);out=[];ids={};facts=list(context.assumptions);paths=[];reason=''
    keys={O.key(t) for t in targets}
    try:
        for path,state in space:
            if not keys.intersection(state.keys):continue
            # Only reached, target-bearing states contribute. Verify the
            # original accepted store before importing any primitive record.
            raw,_=Y.flatten(context,state);refs={i:i for i in range(n)}
            for j,s in enumerate(raw,n):
                st=C._map_step(s,refs);token=canonical(st.to_data())
                if token not in ids:
                    if len(out)>=max_archive_steps:raise S.SearchIncomplete('archive step budget')
                    fact=O.checked_step(context,facts,st)
                    ids[token]=len(facts);facts.append(fact);out.append(st)
                refs[j]=ids[token]
            paths.append(R.encode(path))
    except S.SearchIncomplete as e:reason=str(e)
    return dict(archive=archive(context,tuple(out)),grammar=grammar.to_data(),paths=paths,
                status='partial' if reason else 'complete_within_path_bounds',reason=reason,search_stats=dict(space.stats))

def optimize_goal(context,grammar,targets,objective='steps',available=None,weights=None,limits=Limits(),max_depth=4,max_states=256,max_archive_steps=2048):
    collected=collect(context,grammar,targets,max_depth,max_states,max_archive_steps)
    result=optimize(collected['archive'],targets,objective,available,weights,limits)
    if collected['status']=='partial':
        result['status']='proved_best_recorded' if result['bundle'] else 'unresolved_budget'
    return dict(collection=collected,result=result)
