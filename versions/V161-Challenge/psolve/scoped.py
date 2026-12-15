"""V124: an append-only scoped information store, carried across search actions.

Kernel fact IDs are stable within a branch. Visible facts refer to those IDs;
graph equalities may be internal but all have original-context proofs. Forks
copy mutable containers, share immutable terms/steps, and never adopt
speculative catalogue mutations. No proof or sort can cross a sibling scope.
"""
from collections import defaultdict
import json
from . import terms as T, reasoning as R, obligations as O, lemmas as L, equivalence as E, egraph as G, information as I, macros as M, spaces as S

canonical=L.canonical
LIMITS=G.Limits(rounds=4,nodes=128,matches=16000,proof_steps=1536)

def _map_step(step,refs):
    return O.Step(step.operation,None if step.source is None else refs[step.source],step.arguments,
                  tuple(refs[i] for i in step.premises))

def _ctx(graph,refs):
    return O.FactContext(tuple(graph.facts[i] for i in refs),graph.declared)

def _is_index(i,n):return type(i) is int and 0<=i<n

class ScopedIndex(I.InformationIndex):
    """V123 matcher operating against a fork of an already established store."""
    def __init__(self,scope,graph):
        self.context=_ctx(graph,scope.refs);self.lemmas=scope.lemmas
        self.requests=scope.active_requests;self.indices=scope.typed
        self.graph=graph;self.refs=scope.refs
        self.opaque=tuple(i for i in range(len(self.refs)) if i not in self.indices)
        self.refresh()
        self.transports={};self.exact_checks=0;self.proposals=0;self.raw_tuples=0;self.class_tuples=0;self.unsupported=0
    def fact_ref(self,i):return self.refs[i]
    def proof_program(self,j):
        # All graph steps were checked when appended. Avoid re-running the
        # ancestor DAG for every speculative cost candidate. Chosen steps are
        # verified on import, and returned proof programs replay independently.
        return G.slice_program(self.graph.context,self.graph.steps,j)

class Scope:
    def __init__(self,context,lemmas=(),rewrites=(),requests=(),mode='simplify',limits=LIMITS,retain_proofs=False):
        self.lemmas=lemmas;self.requests=requests;self.retain_proofs=retain_proofs;L.Library(lemmas);E.Library(rewrites)
        self.graph=G.Graph(context,(),rewrites,mode,limits)
        self.refs=tuple(range(len(context.assumptions)));self.typed=();self.pending=();self.active_requests=()
        self.dirty=True;self._ready=None;self._catalog=None
        self.counters=dict(transitions=0,graph_constructions=1,forks=0,saturation_runs=0,saturation_skips=0,
                           saturation_match_checks=0,reused_nodes=0,reused_steps=0,imported_steps=0,proof_step_reuses=0,
                           comparison_promotions=0,comparison_checks=0,prepared_forks=0,catalog_builds=0,catalog_match_checks=0,selected_equality_unions=0,alternative_proofs_retained=0,alternative_imports_limited=0)
        self._admit(tuple(range(len(self.refs))),True)
    def _admit(self,indices,check_requests):
        """Only new comparisons and newly type-enabled pending facts are seeded."""
        g=self.graph
        if not check_requests and not any(g.facts[self.refs[i]].op in E.COMPARISONS for i in indices):return
        local=_ctx(g,self.refs);old=(len(g.nodes),len(g.edges))
        typed=set(self.typed);pending=set(self.pending)
        for i in sorted(set(indices)):
            t=local.assumptions[i]
            if t.op not in E.COMPARISONS:continue
            self.counters['comparison_checks']+=1
            if not I.typed(local,t):pending.add(i);continue
            if i not in typed:self.counters['comparison_promotions']+=1
            typed.add(i);pending.discard(i)
            a,b=map(g.intern,t.args)
            if t.op=='eq':g.merge(a,b,self.refs[i],'established_fact')
        self.typed=tuple(sorted(typed));self.pending=tuple(sorted(pending))
        if check_requests:
            active=[]
            for t in self.requests:
                if I.typed(local,t):
                    active.append(t)
                    for a in t.args:g.intern(a)
            self.active_requests=tuple(active)
        if old!=(len(g.nodes),len(g.edges)):
            g.rebuild();self.dirty=True
    def ready(self):
        # Lazily saturate once per reached state; preparation is logically
        # branch-local and never exposes speculative lemma conclusions.
        if self._ready is not None:return self._ready
        g=self.graph
        if self.dirty and g.schemes and g.nodes:
            g=g.fork();g.match_checks=0;g.saturate()
            self.counters['prepared_forks']+=1
            if g.status!='saturated':raise S.SearchIncomplete(g.reason or g.status)
            self.counters['saturation_runs']+=1;self.counters['saturation_match_checks']+=g.match_checks
        else:self.counters['saturation_skips']+=1
        self._ready=g
        return g
    def index(self):
        g=self.ready().fork();g.match_checks=0
        return ScopedIndex(self,g)
    def catalog(self):
        if self._catalog is None:
            index=self.index();actions=index.actions(all_alternatives=True,include_established=self.retain_proofs)
            self.counters['catalog_builds']+=1;self.counters['catalog_match_checks']+=index.graph.match_checks
            self._catalog=tuple((a.row(i),canonical(a.program.to_data())) for i,a in enumerate(actions))
        return self._catalog
    def _child(self):
        # Never copy the catalogue's mutated graph. Only the saturated parent
        # and the explicitly selected proof can be inherited.
        parent=self.ready();g=parent.fork();g.match_checks=0
        child=object.__new__(Scope)
        child.lemmas=self.lemmas;child.requests=self.requests;child.retain_proofs=self.retain_proofs;child.graph=g;child.refs=self.refs
        child.typed=self.typed;child.pending=self.pending;child.active_requests=self.active_requests
        child.dirty=False;child._ready=None;child._catalog=None;child.counters=dict(self.counters);child._selected_equalities=[]
        child.counters['transitions']+=1;child.counters['forks']+=1
        child.counters['reused_nodes']+=len(g.nodes);child.counters['reused_steps']+=len(g.steps)
        return child
    def _import(self,steps,refs,result):
        """Import only selected proof steps with stable refs and exact step reuse."""
        g=self.graph;n=len(g.context.assumptions)
        ids={canonical(s.to_data()):n+i for i,s in enumerate(g.steps)}
        refs=list(refs)
        for st in steps:
            st=_map_step(st,refs);token=canonical(st.to_data())
            if token in ids:
                j=ids[token];self.counters['proof_step_reuses']+=1
            else:
                j=g.add_kernel_step(st);fact=g.facts[j];ids[token]=j
                self.counters['imported_steps']+=1
                if fact.op=='eq':
                    try:E.eqpoly(fact);E.sort_links(g.declared,g.facts,(fact,));g.eq_cache.setdefault(O.key(fact),j)
                    except ValueError:pass
            if g.facts[j].op=='eq':self._selected_equalities.append(j)
            refs.append(j)
        if not _is_index(result,len(refs)):raise ValueError('invalid imported proof result')
        return refs[result]
    def _finish(self,j,expected):
        g=self.graph
        if not R.same(g.facts[j],expected):raise ValueError('scope transition proof mismatch')
        duplicate=any(R.same(g.facts[i],expected) for i in self.refs)
        if duplicate and not self.retain_proofs:raise ValueError('duplicate visible fact')
        if not duplicate:
            self.refs=self.refs+(j,)
            new=len(self.refs)-1
            # Only a newly visible integer membership can unlock pending facts.
            sort=E.membership_symbol(expected)
            self._admit((new,*self.pending) if sort is not None else (new,),sort is not None)
        else:self.counters['alternative_proofs_retained']+=1
        # Carry the equality dependencies of the selected proof, not the
        # speculative ones generated for alternative actions. These facts
        # remain internal evidence rather than new visible conclusions.
        local=_ctx(g,self.refs);before=(len(g.nodes),len(g.edges))
        for r in sorted(set(self._selected_equalities)):
            t=g.facts[r]
            if not I.typed(local,t):continue
            a,b=map(g.intern,t.args)
            if g.merge(a,b,r,'selected_proof_dependency'):self.counters['selected_equality_unions']+=1
        if before!=(len(g.nodes),len(g.edges)):
            g.rebuild();self.dirty=True
        return self
    def accept_step(self,st,expected):
        c=self._child()
        if st.operation=='procedure':
            p=O.Program.from_data(json.loads(st.arguments[0]))
            if p.obligation.to_data()!=_ctx(c.graph,c.refs).to_data() or tuple(st.premises)!=tuple(range(len(c.refs))):raise ValueError('foreign procedure context')
            j=c._import(p.steps,c.refs,p.result)
        elif st.operation=='macro':
            macro=M.core_from_json(st.arguments[0]);inputs=tuple(c.graph.facts[c.refs[i]] for i in st.premises)
            _,steps,_=macro.expand(inputs);refs=tuple(c.refs[i] for i in st.premises)
            j=c._import(steps,refs,len(refs)+len(steps)-1)
        else:j=c._import((st,),c.refs,len(c.refs))
        if self.retain_proofs and any(R.same(c.graph.facts[i],expected) for i in c.refs) and c.counters['imported_steps']==self.counters['imported_steps']:return None
        return c._finish(j,expected)
    def accept_program(self,p,expected):
        if p.obligation.to_data()!=self.graph.context.to_data():
            raise ValueError('foreign or invalid scoped proof')
        if canonical(p.to_data()) not in {data for _,data in self.catalog()}:raise ValueError('proof not offered by this scope')
        c=self._child();roots=tuple(range(len(p.obligation.assumptions)));j=c._import(p.steps,roots,p.result)
        if self.retain_proofs:
            # Only alternative proofs of the *selected* exact conclusion are
            # admitted; never accept unrelated candidate conclusions.
            data=canonical(p.to_data());alts=[]
            for row,other in self.catalog():
                if row[3]==O.key(expected) and other!=data and other not in alts:alts.append(other)
            if len(alts)>8:c.counters['alternative_imports_limited']+=len(alts)-8
            for raw in alts[:8]:
                a=O.Program.from_data(json.loads(raw));old=c.counters['imported_steps']
                reg=c._import(a.steps,roots,a.result)
                if not R.same(c.graph.facts[reg],expected):raise ValueError('alternative proves wrong conclusion')
                if c.counters['imported_steps']>old:c.counters['alternative_proofs_retained']+=1
        if self.retain_proofs and any(R.same(c.graph.facts[i],expected) for i in c.refs) and c.counters['imported_steps']==self.counters['imported_steps']:return None
        return c._finish(j,expected)
    def operational_key(self):
        """Exact carried operational state; no semantic or cost quotient."""
        g=self.graph
        return (tuple(self.refs),tuple(self.typed),tuple(self.pending),tuple(O.key(t) for t in self.active_requests),self.dirty,
                tuple(O.key(n.term) for n in g.nodes),tuple(g.find(i) for i in range(len(g.nodes))),
                tuple(g.edges),tuple(sorted(g.eq_cache.items())),tuple(sorted(g.applied)),
                tuple(canonical(s.to_data()) for s in g.steps))
    def program(self,i):
        if not _is_index(i,len(self.refs)):raise ValueError('invalid visible fact index')
        return self.graph.program(self.refs[i])
    def metrics(self):
        g=self._ready if self._ready is not None else self.graph
        return dict(self.counters,visible_facts=len(self.refs),typed_facts=len(self.typed),pending_comparisons=len(self.pending),
                    retained_nodes=len(g.nodes),retained_unions=len(g.edges),stored_kernel_steps=len(g.steps))
    def snapshot(self):
        g=self.ready()
        return _materialize(g.snapshot(),self.refs,self.requests)

def _dependencies(steps,n,j):
    pending=[j];seen=set();deps=set()
    while pending:
        i=pending.pop()
        if i<n:deps.add(i);continue
        if i in seen:continue
        seen.add(i);pending.extend(steps[i-n].premises)
    return len(seen),tuple(sorted(deps))

def _partition(graph,refs,requests):
    """Reconstruct all state-visible claims from the checked graph evidence."""
    context=O.context_from_data(graph['context']);steps=tuple(O.Step.from_data(s) for s in graph['steps']);facts=O.replay(context,steps);n=len(context.assumptions)
    if tuple(refs[:n])!=tuple(range(n)) or any(not _is_index(i,len(facts)) for i in refs):
        raise ValueError('invalid scope-visible proof refs')
    visible=tuple(facts[i] for i in refs);local=O.FactContext(visible,context.numeric_symbols);local.validate()
    keys={O.key(t) for t in visible[:n]}
    for t in visible[n:]:
        if O.key(t) in keys:raise ValueError('duplicate derived visible fact')
        keys.add(O.key(t))
    root={i:r['id'] for r in graph['classes'] for i in r['members']}
    ids={O.key(R.decode(t['term'])):root[t['id']] for t in graph['nodes']}
    buckets=defaultdict(list);opaque=[];rows=[];facts_keys={O.key(t) for t in visible}
    for i,t in enumerate(visible):
        k=O.key(t);cost,deps=_dependencies(steps,n,refs[i]);class_id=''
        if I.typed(local,t):
            ck=(t.op,*(ids[O.key(a)] for a in t.args));buckets[ck].append(i);class_id=canonical(ck)
        else:opaque.append(i)
        rows.append((i,k,class_id,cost,deps,refs[i]))
    obligations=[]
    for t in requests:
        if O.key(t) in facts_keys:status='exact'
        elif not I.typed(local,t):status='untyped'
        else:
            a,b=(ids[O.key(v)] for v in t.args);ck=(t.op,a,b)
            status='class_available' if ck in buckets else 'equality_available' if t.op=='eq' and a==b else 'open'
        obligations.append(dict(target=R.encode(t),status=status))
    return dict(classes=[dict(key=list(k),facts=v) for k,v in sorted(buckets.items())],opaque=opaque,
                rows=R.encode(tuple(rows)),obligations=obligations)

def _materialize(graph,refs,requests):
    return dict(graph=graph,visible_refs=list(refs),requests=R.encode(requests),**_partition(graph,refs,requests))

def verify_snapshot(data):
    counts=G.verify_snapshot(data['graph'])
    expected=_materialize(data['graph'],data['visible_refs'],R.decode(data['requests']))
    if expected!=data:raise ValueError('forged scoped information evidence')
    return dict(counts,visible_facts=len(data['visible_refs']),fact_classes=len(data['classes']),opaque_facts=len(data['opaque']))

class FactSpace(S.Space):
    kind='verified scoped information facts'
    finite=True
    def __init__(self,data):
        d=json.loads(data);verify_snapshot(d);self.rows=R.decode(d['rows'])
    def __iter__(self):return iter(self.rows)
    def size(self):return len(self.rows)

def fact_space(data):return FactSpace(data)
def fact_domain(snapshot):return T.Node('dom_scoped_facts',T.wrap(canonical(snapshot)))
def fact_query(snapshot):
    x=T.var('_fact');return T.setof(x,fact_domain(snapshot),T.wrap(True))
def minimum_query(snapshot,class_id):
    x=T.var('_fact');return T.minimum(x,T.setof(x,fact_domain(snapshot),x[2]==class_id),x[3])

class ObligationSpace(S.Space):
    kind='verified scoped information obligations'
    finite=True
    def __init__(self,data):
        d=json.loads(data);verify_snapshot(d)
        self.rows=tuple((i,O.key(R.decode(r['target'])),r['status']) for i,r in enumerate(d['obligations']))
    def __iter__(self):return iter(self.rows)
    def size(self):return len(self.rows)

def obligation_space(data):return ObligationSpace(data)
def obligation_domain(snapshot):return T.Node('dom_scoped_obligations',T.wrap(canonical(snapshot)))
def open_query(snapshot):
    x=T.var('_obligation');return T.setof(x,obligation_domain(snapshot),x[2]!='exact')

def _path_state(data):
    from . import synthesis as Y
    d=json.loads(data);context=O.context_from_data(d['context']);grammar=Y.Grammar.from_data(d['grammar'])
    if not grammar.incremental:raise ValueError('scoped query requires incremental grammar')
    state=Y.replay_path(context,R.decode(d['path']),grammar)
    return d,state.scope

class ScopedActionSpace(S.Space):
    kind='available actions of a reached scoped state'
    finite=True
    def __init__(self,data):
        _,scope=_path_state(data);self.rows=tuple(row for row,_ in scope.catalog())
    def __iter__(self):return iter(self.rows)
    def size(self):return len(self.rows)

class ScopedRouteSpace(S.Space):
    kind='conditional premise routes of a reached scoped state'
    finite=True
    def __init__(self,data):
        d,scope=_path_state(data);target=R.decode(d['target'])
        if not any(R.same(t,target) for t in scope.requests):raise ValueError('target was not registered as a scope request')
        self.routes=scope.index().requirements(target)
        self.rows=tuple((i,r['rule'],sum(p['status']=='missing' for p in r['premises']),sum(p['status']=='unbound' for p in r['premises']),
             tuple((p['status'],canonical(p.get('premise',p.get('pattern')))) for p in r['premises'])) for i,r in enumerate(self.routes))
    def __iter__(self):return iter(self.rows)
    def size(self):return len(self.rows)

def scoped_action_space(data):return ScopedActionSpace(data)
def scoped_route_space(data):return ScopedRouteSpace(data)
def _path_data(context,grammar,path):
    return dict(context=context.to_data(),grammar=grammar.to_data(),path=R.encode(path))
def action_domain(context,grammar,path):
    return T.Node('dom_scoped_actions',T.wrap(canonical(_path_data(context,grammar,path))))
def action_query(context,grammar,path):
    x=T.var('_action');return T.setof(x,action_domain(context,grammar,path),T.wrap(True))
def route_domain(context,grammar,path,target):
    return T.Node('dom_scoped_routes',T.wrap(canonical(dict(_path_data(context,grammar,path),target=R.encode(target)))))
def route_query(context,grammar,path,target):
    x=T.var('_route');return T.setof(x,route_domain(context,grammar,path,target),T.wrap(True))
def minimum_missing_query(context,grammar,path,target):
    x=T.var('_route');return T.minimum(x,T.setof(x,route_domain(context,grammar,path,target),x[3]==0),x[2])
