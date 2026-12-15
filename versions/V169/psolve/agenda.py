"""V130: cost-ordered agenda of partially instantiated proof obligations.

Meta-variable unification is a proposal mechanism, not a rule of inference.
Only concrete, typed, replayed calls enter the original-context archive.
First-order syntactic fragment (numeric and display-label holes), no new
universal introduction or arbitrary witness invention. Scoped definitions
retain a checked original-root application path.
"""
from dataclasses import dataclass,asdict
from collections import defaultdict
from itertools import product,count
from functools import lru_cache
import heapq,json
from types import MappingProxyType
from . import incremental as I
from . import planning as B,definitions as D,procedures as V,terms as T,reasoning as R,obligations as O,proofopt as P,lemmas as L,macros as M,spaces as S
canonical=B.canonical
ERRORS=B.ERRORS
META='agenda_meta'

@dataclass(frozen=True)
class Limits:
    depth:int=4
    trials:int=2048
    states:int=512
    nodes:int=512
    solutions:int=8
    leaf_trials:int=256
    leaf_depth:int=2
    max_premises:int=3
    def __post_init__(self):
        if any(type(v) is not int or v<1 for v in asdict(self).values()) or self.depth>12 or self.leaf_depth>4 or self.max_premises>4:raise ValueError('invalid agenda limits')

def meta(t):return isinstance(t,T.Node) and t.op==META
def metas(t):return {u.args for u in T.walk(t) if meta(u)}
def rename(t,namespace):
    if t.op in ('hole','label_hole'):
        return T.Node(META,t.op,namespace,t.args[0])
    return T.Node(t.op,*(rename(a,namespace) if isinstance(a,T.Node) else a for a in t.args))
def resolve(t,s):
    count=0
    scope=I.current();shared=scope is not None and scope.shared
    def go(u):
        nonlocal count
        count+=1
        if count>2048:raise S.SearchIncomplete('agenda substitution size bound')
        if meta(u) and u.args in s:return go(s[u.args])
        if meta(u):return u
        if not shared:return T.Node(u.op,*(go(a) if isinstance(a,T.Node) else a for a in u.args))
        args=tuple(go(a) if isinstance(a,T.Node) else a for a in u.args)
        if all(a is b for a,b in zip(args,u.args)):
            scope.stats["reused_terms"]+=1;return u
        return T.Node(u.op,*args)
    return go(t)
def admissible(kind,t):
    if meta(t):return t.args[0]==kind
    if kind=='label_hole':return t.op=='const' and type(t.args[0]) is str
    if kind!='hole':return False
    if t.op in ('var','param','const'):
        try:L.poly(t);return True
        except ERRORS:return False
    if t.op not in ('add','sub','mul','neg'):return False
    return len(t.args)==(1 if t.op=='neg' else 2) and all(isinstance(a,T.Node) and admissible(kind,a) for a in t.args)
def unify(a,b,bindings):
    """Sorted first-order unification with occurs check. Branch-local copy."""
    s=dict(bindings)
    def go(a,b):
        if not isinstance(a,T.Node) or not isinstance(b,T.Node):return R.same(a,b)
        a=resolve(a,s);b=resolve(b,s)
        if R.same(a,b):return True
        if meta(a) or meta(b):
            if not meta(a):a,b=b,a
            if a.args in metas(b) or not admissible(a.args[0],b):return False
            s[a.args]=b;return True
        if a.op!=b.op or len(a.args)!=len(b.args):return False
        return all(go(x,y) for x,y in zip(a.args,b.args))
    return s if go(a,b) else None

@dataclass(frozen=True,eq=False)
class Goal:
    term:object
    depth:int
    ancestors:tuple=()
@dataclass(frozen=True,eq=False)
class State:
    goals:tuple
    choices:tuple
    bindings:dict
    cost:int=0
    def __post_init__(self):
        scope=I.current()
        if scope is not None and scope.shared and not isinstance(self.bindings,MappingProxyType):
            object.__setattr__(self,"bindings",MappingProxyType(dict(self.bindings)))
            scope.stats["frozen_bindings"]+=1

class Agenda(B.Planner):
    kind='cost-ordered partial obligation frontier'
    def __init__(self,context,grammar,targets,limits=Limits(),available=None,priority='primitive',trace=False,decision_controller=None):
        context.validate()
        if priority not in ('primitive','actions'):raise ValueError('unknown agenda priority')
        self.priority=priority
        if type(trace) is not bool:raise ValueError('invalid action trace switch')
        self.trace_requested=trace;self.action_trace=None;self.action_stats=None;self.decision_controller=decision_controller
        if type(targets) is not tuple or not 1<=len(targets)<=8 or any(not isinstance(t,T.Node) or metas(t) for t in targets):raise ValueError('invalid agenda targets')
        self.context=context;self.grammar=grammar;self.targets=targets;self.limits=limits
        self.roots=tuple(context.assumptions);self.n=len(self.roots)
        if any(metas(t) for t in self.roots):raise ValueError('internal meta in original premise')
        self.available=tuple(range(self.n)) if available is None else tuple(available)
        if any(not V.index(i,self.n) for i in self.available) or len(set(self.available))!=len(self.available):raise ValueError('invalid availability')
        self.facts=list(self.roots);self.steps=[];self.intern={};self.call_records=[]
        self.trials=0;self.reasons=set();self.calls=0;self.leaves=0;self.cycles=0
        self.expanded=0;self.generated=0;self.completed=0;self.rejected=0;self.deduplicated=0;self.partial_matches=0;self.direct_hits=0;self.leaf_trials=0;self.peak_queue=0
        self.idx=defaultdict(list);self.foot={i:frozenset() for i in self.available}
        for i in self.available:self.idx[self.facts[i].op].append(i)
        self.direct_done=set();self.defs={q.name:q for q in grammar.definitions};self.by_output=defaultdict(list);self.scoped=[]
        for q in grammar.definitions:
            c=q.contract
            if c.to_data()['kind']=='exact_ring_scoped_contract':self.scoped.append(q);continue
            for j,t in enumerate(c.outputs):self.by_output[t.op].append((q,c,j,t))
        for tag in self.by_output:self.by_output[tag].sort(key=lambda p:(len(p[0].procedure.code),p[0].name,p[2]))
        self.dispatcher=None
        try:
            self.build_leaves()
            if grammar.context_dispatch:
                from .dispatch import Dispatcher
                self.dispatcher=Dispatcher(self,rename,unify,resolve)
            if trace or getattr(grammar,'action_guidance','') or decision_controller is not None:
                from .action_learning import search
                search(self)
            else:self.search()
        except S.SearchIncomplete:
            if not self.reasons:self.reasons.add('concrete_search_budget')
        self.archive=P.archive(context,self.steps)
        self.optimizer=P.Optimizer(self.archive,targets,self.available,limits=P.Limits(nodes=max(4096,limits.nodes*4)))
        self.rows=self.optimizer.rows
    def append(self,st):
        before=len(self.facts);i=super().append(st)
        if i==before:
            self.idx[self.facts[i].op].append(i)
            self.foot[i]=frozenset().union(*(self.foot[j] for j in st.premises))|{i}
            if self.dispatcher is not None:self.dispatcher.add_fact(i,self.facts[i])
        return i
    def leaf_tick(self):
        if self.leaf_trials>=self.limits.leaf_trials:self.reasons.add('leaf_trial_budget');raise S.DeferredIncomplete('leaf catalogue budget')
        self.leaf_trials+=1
    def call(self,q,out,refs):
        local=O.FactContext(tuple(self.facts[i] for i in refs),self.context.numeric_symbols)
        p=q.programs(local,tuple(range(len(refs))))[out]
        result=self.import_steps(p.steps,refs,(p.result,))[0]
        record=dict(definition=q.name,output=out,inputs=list(refs),result=result,program=p.to_data())
        self.call_records.append(record);self.calls+=1
        return result
    def build_leaves(self):
        """One shared, bounded proof-producing logical/legacy/scoped catalogue.
        A leaf limit does not preclude continuing the agenda with recorded leaves."""
        try:
            seen=set();known={O.key(self.facts[i]):i for i in self.available}
            for _ in range(self.limits.leaf_depth):
                before=len(known);ids=tuple(known.values())
                for i in ids:
                    a=self.facts[i]
                    for op in self.grammar.rules:
                        if a.op!=M._TAG[op]:continue
                        choices=(0,1) if op=='conjunct' else (0,) if op=='unname' else tuple(j for j in ids if self.facts[j].op=='member')
                        for j in choices:
                            if (op,i,j) in seen:continue
                            seen.add((op,i,j));self.leaf_tick()
                            try:
                                t,st=M.primitive(self.facts,op,i,j);r=self.append(st);self.leaves+=1
                                known.setdefault(O.key(t),r)
                            except ERRORS:continue
                if len(known)==before:break
            # Legacy procedures and scoped definitions are checked root calls,
            # once per binding, never re-enumerated for every open goal.
            local=O.FactContext(tuple(self.roots[i] for i in self.available),self.context.numeric_symbols)
            for p in self.grammar.procedures:
                pools=tuple(tuple(j for j,a in enumerate(local.assumptions) if not tags or a.op in tags) for tags in p.tags())
                for ix in product(*pools):
                    self.leaf_tick()
                    try:
                        ss,rs,fs=p.expand(local,ix)
                        from .egraph import slice_program
                        for j in rs:
                            q=slice_program(local,ss,j);self.import_steps(q.steps,self.available,(q.result,));self.leaves+=1
                    except S.SearchIncomplete:self.reasons.add('concrete_instance_budget')
                    except ERRORS:continue
            for q in self.scoped:
                c=q.contract;pools=tuple(tuple(i for i in self.available if self.roots[i].op==t.op) for t in c.inputs)
                for ix in product(*pools):
                    self.leaf_tick()
                    try:
                        c.bind(self.context,ix)
                        for j in range(len(c.outputs)):self.call(q,j,ix)
                    except S.SearchIncomplete:self.reasons.add('concrete_instance_budget')
                    except ERRORS:continue
        except S.DeferredIncomplete:pass
    def candidates(self,t,bindings,ranker=None,on_mismatch=None):
        # The direct algebra checker requires a concrete goal. It is invoked
        # at most once for each exact ground request, and never on open metas.
        if not metas(t) and O.key(t) not in self.direct_done:
            self.direct_done.add(O.key(t))
            if not any(R.same(t,self.facts[i]) for i in self.idx[t.op]):tuple(self.direct(t))
        elif not metas(t):self.direct_hits+=1
        ids=self.idx[t.op] if self.dispatcher is None else self.dispatcher.fact_ids(t)
        for i in sorted(ids,key=lambda j:(len(self.foot[j]),j) if ranker is None else (ranker(j),len(self.foot[j]),j)):
            self.tick();s=unify(t,self.facts[i],bindings)
            if s is not None:
                if metas(t):self.partial_matches+=1
                yield i,s
            elif on_mismatch is not None:on_mismatch(i)
    def state_key(self,st):
        return canonical(R.encode((tuple((resolve(g.term,st.bindings),g.depth,g.ancestors) for g in st.goals),st.choices)))
    def search(self):
        q=[];serial=count();seen=set()
        def offer(st):
            if self.generated>=self.limits.states:self.reasons.add('state_budget');return
            k=self.state_key(st)
            if k in seen:self.deduplicated+=1;return
            seen.add(k);self.generated+=1
            pending=sum(c is None for c in st.choices)
            # Work ordering is heuristic: shared subproofs can make this
            # additive estimate overcount. Exact joint costs come from proofopt.
            heapq.heappush(q,(st.cost+pending,st.cost,pending,next(serial),st));self.peak_queue=max(self.peak_queue,len(q))
        offer(State(tuple(Goal(t,self.limits.depth) for t in self.targets),(None,)*len(self.targets),{}))
        while q:
            _,_,_,_,st=heapq.heappop(q);self.expanded+=1
            pending=[i for i,c in enumerate(st.choices) if c is None]
            if not pending:
                if self.compile(st):
                    self.completed+=1
                    if self.completed>=self.limits.solutions:
                        if q:self.reasons.add('solution_budget')
                        break
                continue
            # Most constrained goal first: prefer grounded goals with exact
            # indexed matches, then few unresolved metas and fewer actions.
            def rank(i):
                t=resolve(st.goals[i].term,st.bindings)
                return (len(metas(t)),len(self.idx[t.op])+len(self.by_output[t.op]),i)
            i=min(pending,key=rank);g=st.goals[i];t=resolve(g.term,st.bindings)
            if any(R.same(t,resolve(st.goals[j].term,st.bindings)) for j in g.ancestors):
                self.cycles+=1;continue
            for j,s in self.candidates(t,st.bindings):
                ch=list(st.choices);ch[i]=('fact',j);offer(State(st.goals,tuple(ch),s,st.cost+(len(self.foot[j]) if self.priority=='primitive' else int(bool(self.foot[j])))))
            if g.depth<=0:continue
            options=self.by_output[t.op] if self.dispatcher is None else self.dispatcher.output_rows(t)
            for d,c,out,pat in options:
                self.tick();ns=len(st.goals)
                s=unify(t,rename(pat,ns),st.bindings)
                if s is None:continue
                # Namespace starts at next node index (unique along branch).
                # Zero-arity contracts do not introduce input holes by validity.
                children=tuple(Goal(rename(a,ns),g.depth-1,g.ancestors+(i,)) for a in c.inputs)
                if self.dispatcher is not None and not self.dispatcher.supported(children,s):continue
                refs=tuple(range(ns,ns+len(children)));ch=list(st.choices);ch[i]=('call',d.name,out,refs)
                offer(State(st.goals+children,tuple(ch)+(None,)*len(children),s,st.cost+(len(d.procedure.code) if self.priority=='primitive' else 1)))
    def compile(self,st):
        """Resolve the concrete tree bottom-up. No incomplete expression is
        passed to a checker; all proof roots are established references."""
        memo={}
        def go(i):
            if i in memo:return memo[i]
            target=resolve(st.goals[i].term,st.bindings)
            if metas(target):raise ValueError('unbound completed obligation')
            c=st.choices[i]
            if c[0]=='fact':j=c[1]
            else:
                q=self.defs[c[1]];refs=tuple(go(k) for k in c[3]);j=self.call(q,c[2],refs)
            if not R.same(self.facts[j],target):raise ValueError('agenda result mismatch')
            memo[i]=j;return j
        try:
            for i in range(len(self.targets)):go(i)
            return True
        except S.SearchIncomplete:self.reasons.add('concrete_instance_budget');return False
        except ERRORS:self.rejected+=1;return False
    def stats(self):
        r=dict(trials=self.trials,leaf_trials=self.leaf_trials,expanded=self.expanded,generated=self.generated,peak_queue=self.peak_queue,completed=self.completed,
                    rejected=self.rejected,deduplicated=self.deduplicated,cycle_rejections=self.cycles,partial_matches=self.partial_matches,direct_cache_hits=self.direct_hits,
                    definition_calls=self.calls,leaf_proofs=self.leaves,reasons=sorted(self.reasons),archive=self.optimizer.stats())
        if self.dispatcher is not None:r["dispatch"]=dict(self.dispatcher.stats)
        if self.action_stats is not None:r["action_guidance"]=self.action_stats
        return r

def descriptor(context,targets,grammar,limits=Limits(),available=None,priority="primitive",trace=False):
    if priority not in ("primitive","actions"):raise ValueError("unknown agenda priority")
    d=dict(context=context.to_data(),targets=R.encode(targets),grammar=grammar.to_data(),limits=asdict(limits),available=None if available is None else list(available))
    if priority!="primitive":d["priority"]=priority
    if type(trace) is not bool:raise ValueError("invalid action trace switch")
    if trace:d["trace"]=True
    return canonical(d)

@lru_cache(maxsize=16)
def agenda_space(data):
    from .synthesis import Grammar
    d=json.loads(data);return Agenda(O.context_from_data(d['context']),Grammar.from_data(d['grammar']),R.decode(d['targets']),Limits(**d['limits']),d['available'],d.get('priority','primitive'),d.get('trace',False))
def domain(data):return T.Node('dom_agenda_proofs',T.wrap(data))
def select(data,objective='steps'):
    from .evaluate import witness_term
    if objective not in P.OBJECTIVES:raise ValueError('unknown objective')
    sp=agenda_space(data);x=T.var('_agenda');d=domain(data);q=T.minimum(x,d,x[P.OBJECTIVES[objective]]);score=T.fast(q)({})
    stats=sp.stats();partial=bool(stats['reasons'] or stats['archive']['reasons'])
    r=dict(objective=objective,query=R.encode(q),score=score,stats=stats,archive=sp.archive,calls=sp.call_records,bundle=None)
    if sp.trace_requested:r['action_trace']=sp.action_trace
    if score is None:return dict(r,status='unresolved_budget' if partial else 'no_plan_in_grammar')
    w=T.exists(x,d,x[P.OBJECTIVES[objective]]==score);row=witness_term(w,{})['witness']
    return dict(r,status='proved_best_recorded' if partial else 'proved_minimum_in_archive',witness_query=R.encode(w),witness=R.encode(row),bundle=sp.optimizer.bundle(row[0]))
def program(context,target,grammar,limits=Limits(solutions=1,states=128,trials=512,leaf_trials=96)):
    if getattr(grammar,"adaptive_policy",""):
        from .strategy import program as adaptive_program
        return adaptive_program(context,target,grammar,limits)
    sp=agenda_space(descriptor(context,(target,),grammar,limits))
    if not sp.rows:
        if sp.reasons or sp.optimizer.reasons:raise S.SearchIncomplete('agenda budget without proof')
        return None
    row=min(sp.rows,key=lambda r:(r[1],r[2],r[3],r[0]))
    return P.programs(sp.optimizer.bundle(row[0]))[0]
verify_report=B.verify_report
