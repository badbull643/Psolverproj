"""V129: goal-directed construction of a checked archive, then joint optimization.

No speculative subgoal is an assumption. Backward matching is an untrusted
proposal generator; every application expands into checked primitive steps
under the original context. The proof frontier is exact only in the recorded
archive (which may omit mathematically possible plans).
"""
from dataclasses import dataclass, asdict
from itertools import combinations, product
from functools import lru_cache
from collections import defaultdict
import json
from . import definitions as D, procedures as V, terms as T, reasoning as R, obligations as O, lemmas as L, equivalence as E, proofopt as P, macros as M, spaces as S
canonical=D.canonical
ERRORS=D.ERRORS

@dataclass(frozen=True)
class Limits:
    depth:int=4
    trials:int=2048
    goals:int=256
    alternatives:int=16
    nodes:int=512
    max_premises:int=3
    def __post_init__(self):
        if any(type(v) is not int or v<1 for v in asdict(self).values()) or self.depth>12 or self.max_premises>4:raise ValueError('invalid planning limit')

def _keys(t):
    return {(u.op,u.args[0]) for u in T.walk(t) if u.op in ('hole','label_hole','domain_hole','integer_domain_hole')}

def _match(p,t,bindings):
    n,l,d=(dict(x) for x in bindings)
    return (n,l,d) if D._match_contract(p,t,n,l,d) else None

def _bound_keys(b):
    n,l,d=b
    return {('hole',i) for i in n}|{('label_hole',i) for i in l}|set(d)

def _binding_key(b):
    return canonical(R.encode(tuple(tuple(sorted(x.items())) for x in b)))

class Planner(S.Space):
    finite=True
    kind="checked backward proof frontier"
    def __iter__(self):return iter(self.rows)
    def size(self):return len(self.rows)
    def __init__(self,context,grammar,targets,limits=Limits(),available=None):
        context.validate()
        if type(targets) is not tuple or not 1<=len(targets)<=8 or any(not isinstance(t,T.Node) for t in targets):raise ValueError('invalid planning goals')
        self.context=context;self.grammar=grammar;self.targets=targets;self.limits=limits
        self.roots=tuple(context.assumptions);self.n=len(self.roots)
        self.available=tuple(range(self.n)) if available is None else tuple(available)
        if any(not V.index(i,self.n) for i in self.available) or len(set(self.available))!=len(self.available):raise ValueError('invalid root availability')
        self.root_ids=defaultdict(list)
        for i in self.available:self.root_ids[O.key(self.roots[i])].append(i)
        self.facts=list(self.roots);self.steps=[];self.intern={};self.memo={};self.leaf_cache={};self.call_records=[]
        self.trials=0;self.goals=0;self.memo_hits=0;self.leaf_cache_hits=0;self.cycles=0;self.depth_cutoffs=0;self.calls=0;self.leaves=0;self.reasons=set()
        self.defs=tuple((d,d.contract) for d in grammar.definitions)
        self.by_output=defaultdict(list)
        for d,c in self.defs:
            for j,p in enumerate(c.outputs):self.by_output[p.op].append((d,c,j,p))
        try:
            for t in targets:self.solve(t,limits.depth,frozenset())
        except S.SearchIncomplete:
            if not self.reasons:self.reasons.add('concrete_search_budget')
        self.archive=P.archive(context,self.steps)
        self.optimizer=P.Optimizer(self.archive,targets,self.available,limits=P.Limits(nodes=max(4096,limits.nodes*4)))
        self.rows=self.optimizer.rows
    def tick(self):
        if self.trials>=self.limits.trials:self.reasons.add('trial_budget');raise S.SearchIncomplete('planning trial budget')
        self.trials+=1
    def append(self,st):
        token=canonical(st.to_data())
        if token in self.intern:return self.intern[token]
        if len(self.steps)>=self.limits.nodes:self.reasons.add('archive_node_budget');raise S.SearchIncomplete('planning archive budget')
        fact=O.checked_step(self.context,self.facts,st)
        if sum(1 for _ in T.walk(fact))>256:self.reasons.add('term_node_budget');raise S.SearchIncomplete('planning term budget')
        i=len(self.facts);self.facts.append(fact);self.steps.append(st);self.intern[token]=i
        return i
    def import_steps(self,steps,root_refs,results):
        refs=list(root_refs)
        for st in steps:
            refs.append(self.append(O.Step(st.operation,None if st.source is None else refs[st.source],st.arguments,tuple(refs[i] for i in st.premises))))
        return tuple(refs[i] for i in results)
    def bindings(self,c,start):
        """Complete only with matches to available original premises. Unbound
        variables are never guessed. Explore which input supplies a binding."""
        seen=set();needed=set().union(*(_keys(p) for p in c.inputs))
        def rec(b):
            k=_binding_key(b)
            if k in seen:return
            seen.add(k);missing=needed-_bound_keys(b)
            if not missing:yield b;return
            for p in c.inputs:
                if not (_keys(p)&missing):continue
                for i in self.available:
                    a=self.roots[i]
                    if a.op!=p.op:continue
                    self.tick();q=_match(p,a,b)
                    if q is not None and _bound_keys(q)>_bound_keys(b):yield from rec(q)
        yield from rec(start)
    def slots(self,c,b,depth,blocked):
        pools=[]
        for p in c.inputs:
            if any(u.op=='forall' for u in T.walk(p)):
                # A scoped premise must match an already established original
                # root, alpha-renaming allowed; never manufacture a universal.
                options=[]
                for i in self.available:
                    if self.roots[i].op!=p.op:continue
                    self.tick()
                    if _match(p,self.roots[i],b) is not None:options.append(i)
                pool=tuple(options)
            else:
                t=D._fill_contract(p,*b)
                pool=self.solve(t,depth,blocked)
            if not pool:return
            pools.append(pool)
        yield from product(*pools)
    def direct(self,t):
        """Checked target-directed exact arithmetic, only on original roots."""
        if not self.grammar.plan_direct or t.op not in D.COMPARISONS:return
        eq=t.op=='eq';ops=('eq',) if eq else ('le','lt')
        ix=[i for i in self.available if self.roots[i].op in ops]
        # Use a local context with only available roots, so a type link cannot
        # accidentally access an unavailable assumption.
        local=O.FactContext(tuple(self.roots[i] for i in self.available),self.context.numeric_symbols)
        ids={j:i for i,j in enumerate(self.available)}
        for n in range(0 if eq else 1,min(self.limits.max_premises,len(ix))+1):
            for rs in combinations(ix,n):
                self.tick();ps=tuple(self.roots[i] for i in rs)
                try:
                    cert=(E.discover if eq else L.discover)(ps,t)
                    if cert is None:continue
                    refs=tuple(ids[i] for i in rs)
                    links=E.sort_links(local.numeric_symbols,local.assumptions,(*ps,t,*cert.multipliers))
                    allrefs=refs+links;src=allrefs[0] if allrefs else None
                    op='equation' if eq else 'algebra_typed' if links else 'algebra'
                    args=(t,canonical(cert.to_data()),len(refs)) if eq or links else (t,canonical(cert.to_data()))
                    st=O.Step(op,src,args,allrefs)
                    actual=O.checked_step(local,local.assumptions,st)
                    if not R.same(actual,t):continue
                    j=self.import_steps((st,),self.available,(len(self.available),))[0];self.leaves+=1;yield j
                except ERRORS:continue
    def primitive(self,t):
        """Single checked primitive or legacy procedure on available roots."""
        for i in self.available:
            a=self.roots[i]
            for op in self.grammar.rules:
                if a.op!=M._TAG[op]:continue
                js=(0,1) if op=='conjunct' else (0,) if op=='unname' else tuple(j for j in self.available if self.roots[j].op=='member')
                for j in js:
                    self.tick()
                    try:
                        out,st=M.primitive(self.roots,op,i,j)
                        if R.same(out,t):self.leaves+=1;yield self.append(st)
                    except ERRORS:continue
        # Legacy V126 procedures have no output contract to invert. Enumerate
        # their root bindings within the same global trial budget.
        local=O.FactContext(tuple(self.roots[i] for i in self.available),self.context.numeric_symbols)
        for p in self.grammar.procedures:
            pools=tuple(tuple(j for j,a in enumerate(local.assumptions) if not tags or a.op in tags) for tags in p.tags())
            for ix in product(*pools):
                self.tick()
                try:ss,rs,fs=p.expand(local,ix)
                except S.SearchIncomplete:self.reasons.add('concrete_instance_budget');continue
                except ERRORS:continue
                js=tuple(i for i in rs if R.same(fs[i],t))
                if js:
                    from .egraph import slice_program
                    for j in js:
                        q=slice_program(local,ss,j);self.leaves+=1
                        yield self.import_steps(q.steps,self.available,(q.result,))[0]
    def leaf_options(self,t):
        k=O.key(t)
        if k in self.leaf_cache:self.leaf_cache_hits+=1;return self.leaf_cache[k]
        # These constructions depend only on the original roots and are
        # valid across distinct ancestor sets. Do not cache an interrupted
        # search as an exhaustive negative.
        out=tuple(dict.fromkeys((*self.direct(t),*self.primitive(t))))
        self.leaf_cache[k]=out;return out
    def solve(self,t,depth,blocked):
        k=O.key(t)
        if k in blocked:self.cycles+=1;return ()
        key=(k,depth,blocked)
        if key in self.memo:self.memo_hits+=1;return self.memo[key]
        if self.goals>=self.limits.goals:self.reasons.add('goal_budget');raise S.SearchIncomplete('planning goal budget')
        self.goals+=1;out=list(self.root_ids[k]);seen=set(out)
        if depth==0:
            if not out:self.depth_cutoffs+=1
            self.memo[key]=tuple(out);return self.memo[key]
        def add(j):
            if j in seen:return True
            if len(out)>=self.limits.alternatives:self.reasons.add('goal_alternative_budget');return False
            seen.add(j);out.append(j);return True
        # All roots and target-specific leaves are alternatives, not a greedy
        # commitment. Backward calls may provide lower information or share.
        for j in self.leaf_options(t):
            if not add(j):break
        for d,c,output,pattern in self.by_output[t.op]:
            self.tick();b=_match(pattern,t,({},{},{}))
            if b is None:continue
            for complete in self.bindings(c,b):
                for refs in self.slots(c,complete,depth-1,blocked|{k}):
                    self.tick()
                    try:
                        local=O.FactContext(tuple(self.facts[i] for i in refs),self.context.numeric_symbols)
                        expected=c.bind(local,tuple(range(len(refs))))
                        if not R.same(expected[output],t):continue
                        p=d.programs(local,tuple(range(len(refs))))[output]
                        if not R.same(p.run(),t):continue
                        j=self.import_steps(p.steps,refs,(p.result,))[0];self.calls+=1
                        self.call_records.append(dict(definition=d.name,output=output,inputs=list(refs),result=j,program=p.to_data()))
                        if not add(j):break
                    except S.SearchIncomplete:self.reasons.add('concrete_instance_budget')
                    except ERRORS:continue
        self.memo[key]=tuple(out);return self.memo[key]
    def stats(self):
        return dict(trials=self.trials,goals=self.goals,memo_hits=self.memo_hits,leaf_cache_hits=self.leaf_cache_hits,cycle_rejections=self.cycles,depth_cutoffs=self.depth_cutoffs,
                    definition_calls=self.calls,leaf_proofs=self.leaves,reasons=sorted(self.reasons),archive=self.optimizer.stats())

def descriptor(context,targets,grammar,limits=Limits(),available=None):
    return canonical(dict(context=context.to_data(),targets=R.encode(targets),grammar=grammar.to_data(),limits=asdict(limits),available=None if available is None else list(available)))

@lru_cache(maxsize=16)
def plan_space(data):
    from .synthesis import Grammar
    d=json.loads(data)
    return Planner(O.context_from_data(d['context']),Grammar.from_data(d['grammar']),R.decode(d['targets']),Limits(**d['limits']),d['available'])

def domain(data):return T.Node('dom_planned_proofs',T.wrap(data))

def select(data,objective='steps'):
    from .evaluate import witness_term
    if objective not in P.OBJECTIVES:raise ValueError('unknown planning objective')
    sp=plan_space(data);x=T.var('_plan');d=domain(data);q=T.minimum(x,d,x[P.OBJECTIVES[objective]]);score=T.fast(q)({})
    stats=sp.stats();partial=bool(stats['reasons'] or stats['archive']['reasons'])
    report=dict(objective=objective,query=R.encode(q),score=score,stats=stats,archive=sp.archive,calls=sp.call_records,bundle=None)
    if score is None:return dict(report,status='unresolved_budget' if partial else 'no_plan_in_grammar')
    w=T.exists(x,d,x[P.OBJECTIVES[objective]]==score);row=witness_term(w,{})['witness']
    return dict(report,status='proved_best_recorded' if partial else 'proved_minimum_in_archive',witness_query=R.encode(w),witness=R.encode(row),bundle=sp.optimizer.bundle(row[0]))

def program(context,target,grammar,limits=Limits()):
    # Lightweight action interface; same deterministic frontier as portable
    # minimum query. No recursive call to ordinary synthesis.
    sp=plan_space(descriptor(context,(target,),grammar,limits))
    if not sp.rows:
        if sp.reasons or sp.optimizer.reasons:raise S.SearchIncomplete('planning budget without proof')
        return None
    row=min(sp.rows,key=lambda r:(r[1],r[2],r[3],r[0]))
    return P.programs(sp.optimizer.bundle(row[0]))[0]


def verify_report(data,report):
    """Check the stored archive, call linkage and selected result independently
    of the planner or its search strategy. The ordinary minimum query is a
    separate reproducibility check, not part of the kernel."""
    from .synthesis import Grammar
    d=json.loads(data);ctx,steps,facts=P.decode_archive(report['archive'])
    if ctx.to_data()!=d['context']:raise ValueError('foreign plan archive')
    targets=R.decode(d['targets']);g=Grammar.from_data(d['grammar'])
    allowed=set(range(len(ctx.assumptions)) if d['available'] is None else d['available'])
    deps={}
    n=len(ctx.assumptions)
    for i in range(n):deps[i]={i}
    step_ids={}
    for i,st in enumerate(steps,n):
        deps[i]=set().union(*(deps[j] for j in st.premises))
        if not deps[i]<=allowed:raise ValueError('archive uses unavailable root')
        step_ids[canonical(st.to_data())]=i
    definitions={q.name:q for q in g.definitions}
    for call in report['calls']:
        q=definitions[call['definition']];ix=tuple(call['inputs']);out=call['output'];j=call['result']
        if not V.index(j,len(facts)) or any(not V.index(i,len(facts)) or not deps[i]<=allowed for i in ix) or not V.index(out,len(q.results)):raise ValueError('invalid plan call linkage')
        local=O.FactContext(tuple(facts[i] for i in ix),ctx.numeric_symbols)
        expected=q.programs(local,tuple(range(len(ix))))[out]
        if canonical(expected.to_data())!=canonical(call['program']):raise ValueError('forged call body')
        refs=list(ix)
        for st in expected.steps:
            mapped=O.Step(st.operation,None if st.source is None else refs[st.source],st.arguments,tuple(refs[i] for i in st.premises))
            k=step_ids[canonical(mapped.to_data())]
            if any(i>=k for i in mapped.premises):raise ValueError('cyclic call evidence')
            refs.append(k)
        if refs[expected.result]!=j or not R.same(expected.run(),facts[j]):raise ValueError('incorrect call result')
    if report['bundle'] is not None:
        bundle=report['bundle'];outputs=P.verify_bundle(bundle)
        # Proofopt may recombine equal-premise inferences with different
        # parent identities. Check every selected inference against the
        # archive's exact syntax-level edge set, not just its conclusion.
        def tokens(ss,fs):
            keys=tuple(O.key(t) for t in fs)
            return {(keys[i],st.operation,canonical(R.encode(st.arguments)),None if st.source is None else st.premises.index(st.source),tuple(keys[j] for j in st.premises)) for i,st in enumerate(ss,n)}
        selected=tuple(O.Step.from_data(st) for st in bundle['steps'])
        if not tokens(selected,O.replay(ctx,selected))<=tokens(steps,facts):raise ValueError('selected inference absent from plan archive')
        if bundle['context']!=d['context'] or not R.same(outputs,targets) or not set(bundle['dependencies'])<=allowed or bundle['costs'][report['objective']]!=report['score']:raise ValueError('foreign selected proof')
    elif report['score'] is not None:raise ValueError('missing selected proof')
    return True
