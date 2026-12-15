"""V128: infer sufficient contracts from obligation families and repair guards.

Search is untrusted and bounded. Every candidate is abstractly certified by
V127 and concretely replayed on its aligned examples. A proposed guard never
becomes an established premise outside an explicitly conditional example.
"""
from dataclasses import dataclass,asdict
from functools import lru_cache
from itertools import combinations,product
import json
from . import definitions as D,procedures as V,terms as T,reasoning as R,obligations as O,lemmas as L,equivalence as E,spaces as S
canonical=D.canonical
ERRORS=D.ERRORS

@dataclass(frozen=True,eq=False)
class Example:
    context:object
    outputs:tuple
    def __post_init__(self):
        self.context.validate()
        if type(self.outputs) is not tuple or not 1<=len(self.outputs)<=V.MAX_RESULTS or any(not isinstance(t,T.Node) for t in self.outputs):raise ValueError('invalid example returns')
        R.encode(self.outputs)
    def to_data(self):return dict(context=self.context.to_data(),outputs=R.encode(self.outputs))
    @classmethod
    def from_data(cls,d):
        e=cls(O.context_from_data(d['context']),R.decode(d['outputs']))
        if canonical(e.to_data())!=canonical(d):raise ValueError('noncanonical example')
        return e
    @classmethod
    def from_program(cls,p):return cls(p.obligation,(p.run(),))

class Generalizer:
    """Joint structural anti-unification, with shared vector-keyed holes.

    Numeric differences abstract to holes; any difference involving a bound
    occurrence must instead preserve its known structural position. Labels
    and domains use separate namespaces. No hole can capture a binder.
    """
    def __init__(self):self.numeric={};self.labels={};self.domains={}
    def _id(self,table,key,values):
        if key not in table:
            if len(table)>=8:raise ValueError('generalization hole limit')
            table[key]=(len(table),values)
        return table[key][0]
    def _key(self,ts):return tuple(O.key(t) for t in ts)
    def num(self,ts,binders):
        bound=tuple(b is not None and b in T.free_vars(t) for t,b in zip(ts,binders))
        if all(b is not None and t.op=='var' and t.args==(b,) for t,b in zip(ts,binders)):return D.bound()
        # Numeric trees only, and all structural common operators preserved.
        for t in ts:L.poly(t)
        t=ts[0]
        if t.op in ('add','sub','mul','neg') and all(u.op==t.op and len(u.args)==len(t.args) for u in ts):
            return T.Node(t.op,*(self.num(tuple(u.args[i] for u in ts),binders) for i in range(len(t.args))))
        if any(bound) or any(b is not None and any(u.op=='param' and u.args[0]==b for u in T.walk(t)) for t,b in zip(ts,binders)):raise ValueError('generalization would capture bound variable')
        if t.op=='const' and all(R.same(t,u) for u in ts):return t
        return D.hole(self._id(self.numeric,self._key(ts),ts))
    def dom(self,ts):
        for t in ts:D._domain(t,False)
        integer=all(D._integer_domain(t) for t in ts)
        key=(integer,self._key(ts));i=self._id(self.domains,key,ts)
        return D.domain_hole(i,integer)
    def statement(self,ts,binders=None):
        if binders is None:binders=(None,)*len(ts)
        t=ts[0]
        if not all(u.op==t.op and len(u.args)==len(t.args) for u in ts):raise ValueError('unaligned statement shape')
        if t.op in D.COMPARISONS:
            return T.Node(t.op,*(self.num(tuple(u.args[i] for u in ts),binders) for i in range(2)))
        if t.op=='and':return T.Node('and',*(self.statement(tuple(u.args[i] for u in ts),binders) for i in range(2)))
        if t.op=='named':
            labels=tuple(u.args[0] for u in ts)
            for q in labels:
                D._label(q)
                if q.op!='const':raise ValueError('concrete label expected')
            lab=D.label(self._id(self.labels,self._key(labels),labels))
            return T.Node('named',lab,self.statement(tuple(u.args[1] for u in ts),binders))
        if t.op=='forall':
            if any(b is not None for b in binders) or any(u.args[0].op!='var' for u in ts):raise ValueError('nested or invalid universal')
            names=tuple(u.args[0].args[0] for u in ts)
            if any(n in T.free_vars(u.args[1]) for n,u in zip(names,ts)):raise ValueError('self-named universal domain')
            return D.forall(self.dom(tuple(u.args[1] for u in ts)),self.statement(tuple(u.args[2] for u in ts),names))
        if t.op=='member' and all(b is None for b in binders):
            return T.member(self.num(tuple(u.args[0] for u in ts),binders),self.dom(tuple(u.args[1] for u in ts)))
        if t.op=='const' and type(t.args[0]) is bool and all(R.same(t,u) for u in ts):return t
        raise ValueError('unsupported generalization statement')
    def fill(self,t,row):
        n={i:ts[row] for i,ts in self.numeric.values()}
        labels={i:ts[row] for i,ts in self.labels.values()}
        domains={('integer_domain_hole' if k[0] else 'domain_hole',i):ts[row] for k,(i,ts) in self.domains.items()}
        return D._fill_contract(t,n,labels,domains)

def generalize(examples,alignments):
    if len(examples)!=len(alignments) or not examples or len({len(x) for x in alignments})!=1:raise ValueError('unaligned examples')
    g=Generalizer()
    inputs=tuple(g.statement(tuple(e.context.assumptions[ix[i]] for e,ix in zip(examples,alignments))) for i in range(len(alignments[0])))
    outputs=tuple(g.statement(tuple(e.outputs[i] for e in examples)) for i in range(len(examples[0].outputs)))
    return g,inputs,outputs

def repair_guards(inputs,outputs):
    """Candidate sufficient sign/strictness conditions, NOT necessary guards.

    A nonconstant residual quotient proposes its sign. For a strict target
    also try strengthening one weak comparison. All proposals must pass
    abstract certificate search with the new premise explicitly linked.
    """
    if len(outputs)!=1 or outputs[0].op not in ('le','lt'):return ()
    target=outputs[0];found={}
    for t in inputs:
        if t.op not in ('le','lt'):continue
        if target.op=='lt' and t.op=='le':
            q=t.args[0]<t.args[1];found[O.key(q)]=q
        try:
            factor=L.quotient(L.residual(target,True),L.residual(t,True))
            if factor is not None and any(m for m in factor):
                q=L.from_poly(factor);guard=(T.wrap(0)<q if target.op=='lt' else T.wrap(0)<=q)
                found[O.key(guard)]=guard
        except ERRORS:pass
    existing={O.key(t) for t in inputs}
    return tuple(found[k] for k in sorted(found) if k not in existing)

@dataclass(frozen=True)
class Limits:
    max_inputs:int=4
    max_trials:int=4096
    max_contracts:int=512
    max_records:int=512
    definition_steps:int=3
    definition_states:int=512
    definition_trials:int=8000
    max_premises:int=2
    def __post_init__(self):
        if any(type(v) is not int or v<1 for v in asdict(self).values()) or self.max_inputs>8 or self.max_premises>4 or self.definition_steps>V.MAX_STEPS:raise ValueError('invalid contract search budget')

def _ranges(examples):
    first=examples[0].context.assumptions
    for n in range(len(first)+1):
        for ix in combinations(range(len(first)),n):
            yield ix

def alignments(examples,max_inputs):
    """Enumerate subsets on first example, align other examples by root tag."""
    for first in _ranges(examples):
        if len(first)>max_inputs:break
        tags=tuple(examples[0].context.assumptions[i].op for i in first)
        def expand(j,prev):
            if j==len(examples):yield tuple(prev);return
            facts=examples[j].context.assumptions
            slots=tuple(tuple(i for i,t in enumerate(facts) if t.op==tag) for tag in tags)
            if len(set().union(*(set(v) for v in slots)))<len(slots):return
            def distinct(k,chosen):
                if k==len(slots):yield tuple(chosen);return
                for i in slots[k]:
                    if i not in chosen:yield from distinct(k+1,chosen+[i])
            for ix in distinct(0,[]):yield from expand(j+1,prev+[ix])
        yield from expand(1,[first])

def _example_invocation(cert,g,examples,alignment,guard,roots):
    out=[]
    for i,(e,ix) in enumerate(zip(examples,alignment)):
        original=e.context;facts=list(original.assumptions);used=[];missing=[]
        for slot in roots:
            if slot<len(ix):used.append(ix[slot]);continue
            actual=g.fill(guard,i)
            j=next((j for j,t in enumerate(facts) if R.same(t,actual)),None)
            if j is None:
                j=len(facts);facts.append(actual);missing.append(actual)
            used.append(j)
        ctx=O.FactContext(tuple(facts),original.numeric_symbols) if missing else original
        instance=D.invoke(cert,ctx,tuple(used))
        if not R.same(R.decode(instance['outputs']),e.outputs):raise ValueError('candidate differs from example target')
        out.append(dict(example=e.to_data(),indices=used,missing=R.encode(tuple(missing)),invocation=instance))
    return out

class ContractSpace:
    finite=True
    def __init__(self,examples,library=V.Library(()),limits=Limits(),repairs=False):
        if type(examples) is not tuple or not 1<=len(examples)<=4 or len({len(e.outputs) for e in examples})!=1 or any(len(e.context.assumptions)>16 for e in examples):raise ValueError('example family bounds')
        if type(repairs) is not bool:raise ValueError('repair flag')
        self.examples=examples;self.library=library;self.limits=limits;self.repairs=repairs
        self.trials=0;self.contracts=0;self.reasons=set();self.records={}
        self._search()
        self.records=tuple(self.records[k] for k in sorted(self.records))
        self.rows=tuple((i,r['missing_count'],r['costs']['information'],r['costs']['steps'],r['costs']['work'],len(r['examples'])) for i,r in enumerate(self.records))
    def _search(self):
        # Cache by exact abstract contract, not by concrete examples.
        spaces={}
        limits=D.Limits(max_steps=self.limits.definition_steps,max_states=self.limits.definition_states,max_trials=self.limits.definition_trials,max_premises=self.limits.max_premises,max_definitions=128)
        for alignment in alignments(self.examples,self.limits.max_inputs):
            if self.trials>=self.limits.max_trials:self.reasons.add('alignment_budget');break
            self.trials+=1
            try:g,inputs,outputs=generalize(self.examples,alignment)
            except ERRORS:continue
            guards=(None,*repair_guards(inputs,outputs)) if self.repairs else (None,)
            for guard in guards:
                try:
                    c=D.Contract(inputs+(() if guard is None else (guard,)),outputs)
                except ERRORS:continue
                key=canonical(c.to_data())
                if key not in spaces:
                    if self.contracts>=self.limits.max_contracts:self.reasons.add('contract_budget');return
                    self.contracts+=1
                    sp=D.definition_space(D.descriptor((c,),library=self.library,limits=limits));spaces[key]=sp
                    if sp.reasons:self.reasons.add('definition_search_partial')
                sp=spaces[key]
                for row in sp.rows:
                    try:
                        p=V.from_json(row[0]);roots,cert=D.project(c,p)
                        witnesses=_example_invocation(cert,g,self.examples,alignment,guard,roots)
                    except S.SearchIncomplete:
                        self.reasons.add('concrete_instance_budget');continue
                    except ERRORS:continue
                    missing=max(len(R.decode(w['missing'])) for w in witnesses)
                    # A projected-away proposal is not a required guard.
                    ident=(canonical(cert),missing)
                    if ident in self.records:continue
                    if len(self.records)>=self.limits.max_records:self.reasons.add('record_budget');return
                    self.records[ident]=dict(certificate=cert,examples=witnesses,alignment=[list(x) for x in alignment],roots=list(roots),
                                             guard=None if guard is None or len(inputs) not in roots else R.encode(guard),missing_count=missing,costs=cert['costs'])
    def __iter__(self):return iter(self.rows)
    def size(self):return len(self.rows)
    def stats(self):return dict(alignments=self.trials,contracts=self.contracts,records=len(self.rows),complete_within_grammar=not self.reasons,reasons=sorted(self.reasons))

def descriptor(examples,library=V.Library(()),limits=Limits(),repairs=False):
    return canonical(dict(examples=[e.to_data() for e in examples],library=library.to_data(),limits=asdict(limits),repairs=repairs))

@lru_cache(maxsize=8)
def contract_space(data):
    d=json.loads(data)
    return ContractSpace(tuple(Example.from_data(e) for e in d['examples']),V.Library.from_data(d['library']),Limits(**d['limits']),d['repairs'])

def domain(data):return T.Node('dom_inferred_contracts',T.wrap(data))

OBJECTIVES={'guards':1,'information':2,'steps':3,'work':4}
def select(data,objective='information',max_missing=0):
    from .evaluate import witness_term
    if objective not in OBJECTIVES or type(max_missing) is not int or not 0<=max_missing<=1:raise ValueError('contract objective or missing guard limit')
    sp=contract_space(data);x=T.var('_contract');d=domain(data);pred=x[1]<=max_missing
    q=T.minimum(x,d,x[OBJECTIVES[objective]],pred);score=T.fast(q)({})
    report=dict(objective=objective,max_missing=max_missing,score=score,query=R.encode(q),stats=sp.stats(),selected=None)
    if score is None:return dict(report,status='unresolved_budget' if sp.reasons else 'no_contract_in_grammar')
    w=T.exists(x,d,pred&(x[OBJECTIVES[objective]]==score));row=witness_term(w,{})['witness'];r=sp.records[row[0]]
    return dict(report,status=('conditional_' if row[1] else '')+('best_recorded' if sp.reasons else 'optimal_within_grammar'),selected=r,witness_query=R.encode(w),witness=R.encode(row))

def verify_record(record):
    """Independent contract replay and proof under only explicitly listed premises."""
    c,p=D.verify_certificate(record['certificate'])
    if canonical(record['costs'])!=canonical(D.costs(p)):raise ValueError('forged contract cost')
    examples=tuple(Example.from_data(row['example']) for row in record['examples'])
    alignment=tuple(tuple(x) for x in record['alignment']);roots=tuple(record['roots'])
    if len(examples)!=len(alignment) or any(any(not V.index(i,len(e.context.assumptions)) for i in ix) or len(set(ix))!=len(ix) for e,ix in zip(examples,alignment)):raise ValueError('invalid example alignment')
    g,inputs,outputs=generalize(examples,alignment)
    guard=None if record['guard'] is None else R.decode(record['guard'])
    if guard is not None and not any(R.same(guard,q) for q in repair_guards(inputs,outputs)):raise ValueError('unsupported proposed guard')
    full=inputs+(() if guard is None else (guard,))
    if any(not V.index(i,len(full)) for i in roots) or tuple(sorted(set(roots)))!=roots or not R.same(tuple(full[i] for i in roots),c.inputs) or not R.same(outputs,c.outputs):raise ValueError('forged projected contract')
    expected=_example_invocation(record['certificate'],g,examples,alignment,guard,roots)
    if canonical(expected)!=canonical(record['examples']):raise ValueError('forged example invocation')
    if type(record['missing_count']) is not int or record['missing_count']!=max(len(R.decode(w['missing'])) for w in expected):raise ValueError('forged missing guard count')
    return c,p

def requirements(certificate,context,outputs,known):
    """Known input slot indices, with None for an unresolved slot.
    Match the goal and known inputs jointly; propose only fully bound
    binder-free comparison guards. No premise is made true by this query."""
    c,p=D.verify_certificate(certificate);context.validate()
    if type(known) is not tuple or len(known)!=len(c.inputs) or type(outputs) is not tuple or len(outputs)!=len(c.outputs):raise ValueError('bad requirement interface')
    n={};labels={};domains={}
    for pattern,actual in zip(c.outputs,outputs):
        if not D._match_contract(pattern,actual,n,labels,domains):raise ValueError('goal does not match contract output')
    for pattern,i in zip(c.inputs,known):
        if i is None:continue
        if not V.index(i,len(context.assumptions)) or not D._match_contract(pattern,context.assumptions[i],n,labels,domains):raise ValueError('known premise mismatch')
    missing=[]
    for slot,i in enumerate(known):
        if i is not None:continue
        pattern=c.inputs[slot]
        if pattern.op not in D.COMPARISONS:raise ValueError('only comparison subobligation synthesis supported')
        try:term=D._fill_contract(pattern,n,labels,domains)
        except KeyError as exc:raise ValueError('unbound subobligation') from exc
        missing.append((slot,term))
    return tuple(missing)

def discharge(certificate,context,outputs,known,max_trials=256):
    """Try to prove comparison requirements from original facts; never assume them.
    Direct existing exact algebra/equality checker; append only verified steps,
    then invoke definition and replay the union from the original context."""
    if type(max_trials) is not int or max_trials<1:raise ValueError('bad discharge budget')
    missing=requirements(certificate,context,outputs,known);facts=list(context.assumptions);steps=[];binding=list(known);trials=0
    for slot,target in missing:
        j=next((i for i,t in enumerate(facts) if R.same(t,target)),None)
        if j is None:
            eq=target.op=='eq'
            types=('eq',) if eq else ('le','lt')
            candidates=[i for i,t in enumerate(facts) if t.op in types]
            for n in range(0 if eq else 1,min(4,len(candidates))+1):
                for ix in combinations(candidates,n):
                    if trials>=max_trials:return dict(status='unresolved_budget',requirements=R.encode(missing),trials=trials)
                    trials+=1;ps=tuple(facts[i] for i in ix)
                    try:
                        cert=(E.discover if eq else L.discover)(ps,target)
                        if cert is None:continue
                        links=E.sort_links(context.numeric_symbols,facts,(*ps,target,*cert.multipliers))
                        if eq:st=O.Step('equation',(*ix,*links)[0] if ix or links else None,(target,canonical(cert.to_data()),len(ix)),ix+links)
                        elif links:st=O.Step('algebra_typed',ix[0],(target,canonical(cert.to_data()),len(ix)),ix+links)
                        else:st=O.Step('algebra',ix[0],(target,canonical(cert.to_data())),ix)
                        actual=O.checked_step(context,facts,st)
                        if not R.same(actual,target):raise ValueError('discharge result differs')
                        j=len(facts);facts.append(actual);steps.append(st);break
                    except ERRORS:continue
                if j is not None:break
        if j is None:return dict(status='unresolved_requirement',requirements=R.encode(missing),trials=trials)
        binding[slot]=j
    local=O.FactContext(tuple(facts),context.numeric_symbols)
    try:inv=D.invoke(certificate,local,tuple(binding))
    except S.SearchIncomplete:return dict(status='unresolved_budget',requirements=R.encode(missing),trials=trials)
    except ERRORS:return dict(status='concrete_instance_open',requirements=R.encode(missing),trials=trials)
    steps.extend(O.Step.from_data(s) for s in inv['steps']);replayed=O.replay(context,steps)
    if not R.same(tuple(replayed[i] for i in inv['results']),outputs):raise ValueError('discharged contract result mismatch')
    return dict(status='proved',context=context.to_data(),requirements=R.encode(missing),trials=trials,steps=[s.to_data() for s in steps],
                results=inv['results'],outputs=R.encode(outputs),binding=binding)
