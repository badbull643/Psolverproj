"""V127: bounded search over symbolic procedure definitions and guarded bodies.

The abstract contract fragment supports exact numeric holes, conjunction,
named formulas, label holes and a single scoped universal binder. Certification checks a
symbolic derivation over these holes (not a sample proof); concrete invocation
still uses V126 expansion and the original kernel. No new primitive rules.
"""
from dataclasses import dataclass,asdict
from functools import lru_cache
from itertools import combinations,product
from collections import deque
import json,math
from . import procedures as V,terms as T,reasoning as R,obligations as O,lemmas as L,equivalence as E,spaces as S,proofopt as P

canonical=V.canonical
ERRORS=V.ERRORS
COMPARISONS=E.COMPARISONS
OPS=('unname','conjunct','instantiate_one','algebra','equation','rewrite','explicit_rewrite')
OBJECTIVES={'steps':1,'work':2,'information':3}
WEIGHTS={**{k:P.WEIGHTS[k] for k in OPS if k in P.WEIGHTS},'explicit_rewrite':P.WEIGHTS['rewrite']}

def hole(i):return T.Node('hole',i)
def label(i):return T.Node('label_hole',i)
def named(i,t):return T.Node('named',label(i),t)
def bound():return T.Node('bound_ref',0)
def domain_hole(i,integer=False):return T.Node('integer_domain_hole' if integer else 'domain_hole',i)
def forall(domain,body):return T.Node('forall',bound(),domain,body)
def _bound(t):return isinstance(t,T.Node) and t.op=='bound_ref' and t.args==(0,) and type(t.args[0]) is int
def _domain(t,pattern=True):
    if not isinstance(t,T.Node):raise ValueError('domain pattern required')
    if pattern and t.op in ('domain_hole','integer_domain_hole') and len(t.args)==1 and type(t.args[0]) is int and 0<=t.args[0]<8:return
    if not pattern and t.op in ('var','param') and len(t.args)==1 and type(t.args[0]) is str and t.args[0]:return
    if t.op=='dom_integers' and len(t.args)==2 and all(isinstance(a,T.Node) and a.op=='const' and len(a.args)==1 and (a.args[0] is None or type(a.args[0]) is int) for a in t.args):return
    raise ValueError('unsupported quantified domain')
def _integer_domain(t):
    return t.op in ('dom_integers','integer_domain_hole')
def _subst_bound(t,value):
    if _bound(t):return value
    return T.Node(t.op,*(_subst_bound(a,value) if isinstance(a,T.Node) else a for a in t.args))
def _numeric(t,scoped=False):
    if any(u.op in ('var','param') for u in T.walk(t)):raise ValueError('unabstracted numeric atom')
    if any(u.op=='bound_ref' for u in T.walk(t)):
        if not scoped or any(u.op=='bound_ref' and not _bound(u) for u in T.walk(t)):raise ValueError('free or malformed bound reference')
        t=_subst_bound(t,T.var('_abstract_bound'))
    L.poly(t,True)
def _typed_hole(t):
    if t.op=='member' and _integer_domain(t.args[1]) and t.args[0].op=='hole':return t.args[0].args[0]
    return None
def _typed_holes(inputs):return {h for t in inputs if (h:=_typed_hole(t)) is not None}


def _label(t):
    if not isinstance(t,T.Node) or len(t.args)!=1:raise ValueError('invalid contract label')
    if t.op=='label_hole' and type(t.args[0]) is int and 0<=t.args[0]<8:return
    if t.op=='const' and type(t.args[0]) is str:return
    raise ValueError('invalid contract label')

def _statement(t,scoped=False):
    if not isinstance(t,T.Node):raise ValueError('contract statement required')
    if sum(1 for _ in T.walk(t))>256:raise ValueError('contract statement size')
    if t.op in COMPARISONS and len(t.args)==2:
        for n in t.args:_numeric(n,scoped)
    elif t.op=='and' and len(t.args)==2:
        for n in t.args:_statement(n,scoped)
    elif t.op=='named' and len(t.args)==2:
        _label(t.args[0]);_statement(t.args[1],scoped)
    elif t.op=='forall' and len(t.args)==3 and not scoped and _bound(t.args[0]):
        _domain(t.args[1]);_statement(t.args[2],True)
    elif t.op=='member' and len(t.args)==2 and not scoped:
        _numeric(t.args[0]);_domain(t.args[1])
        if _integer_domain(t.args[1]) and t.args[0].op!='hole':raise ValueError('integer membership requires atom hole')
    elif t.op=='const' and len(t.args)==1 and type(t.args[0]) is bool:pass
    else:raise ValueError('outside abstract contract fragment')

def _ids(ts,kind):return {u.args[0] for t in ts for u in T.walk(t) if u.op==kind}

@dataclass(frozen=True,eq=False)
class Contract:
    inputs:tuple
    outputs:tuple
    def __post_init__(self):
        if type(self.inputs) is not tuple or not 0<=len(self.inputs)<=V.MAX_INPUTS or type(self.outputs) is not tuple or not 1<=len(self.outputs)<=V.MAX_RESULTS:raise ValueError('contract interface size')
        for t in (*self.inputs,*self.outputs):_statement(t)
        if any(u.op=='forall' for t in self.outputs for u in T.walk(t)):raise ValueError('quantified returns not yet supported')
        for k in ('hole','label_hole','domain_hole','integer_domain_hole'):
            if not _ids(self.outputs,k)<=_ids(self.inputs,k):raise ValueError('unbound contract result hole')
    def to_data(self):
        kind='exact_ring_scoped_contract' if any(u.op in ('forall','member') for t in (*self.inputs,*self.outputs) for u in T.walk(t)) else 'exact_ring_binder_free_contract'
        return dict(kind=kind,inputs=R.encode(self.inputs),outputs=R.encode(self.outputs))
    @classmethod
    def from_data(cls,d):
        obj=cls(R.decode(d['inputs']),R.decode(d['outputs']))
        if obj.to_data()!=d:raise ValueError('noncanonical contract')
        return obj
    def bind(self,context,indices):
        context.validate()
        if type(indices) is not tuple or len(indices)!=len(self.inputs) or any(not V.index(i,len(context.assumptions)) for i in indices):raise ValueError('invalid contract binding')
        n={};labels={};domains={}
        for p,i in zip(self.inputs,indices):
            if not _match_contract(p,context.assumptions[i],n,labels,domains):raise ValueError('contract input mismatch')
        typed=_typed_holes(self.inputs)
        for i,a in n.items():
            if i in typed:
                if a.op not in ('var','param'):raise ValueError('linked integer membership requires atomic operand')
                if not any(_typed_hole(p)==i and E.membership_symbol(context.assumptions[j])==(a.op,a.args[0]) for p,j in zip(self.inputs,indices)):
                    raise ValueError('missing concrete integer sort link')
            elif not set(L.symbols((a,)))<=set(context.numeric_symbols):raise ValueError('contract numeric sort not declared')
        return tuple(_fill_contract(t,n,labels,domains) for t in self.outputs)

def _match_contract(p,a,n,labels,domains,binder=None):
    if not isinstance(a,T.Node):return False
    if p.op=='forall':
        if binder is not None or a.op!='forall' or len(a.args)!=3 or a.args[0].op!='var' or len(a.args[0].args)!=1 or not isinstance(a.args[0].args[0],str):return False
        name=a.args[0].args[0]
        if name in T.free_vars(a.args[1]):return False
        return _match_contract(p.args[1],a.args[1],n,labels,domains) and _match_contract(p.args[2],a.args[2],n,labels,domains,name)
    if _bound(p):return binder is not None and a.op=='var' and a.args==(binder,)
    if p.op in ('domain_hole','integer_domain_hole'):
        try:_domain(a,False)
        except ValueError:return False
        if p.op=='integer_domain_hole' and not _integer_domain(a):return False
        k=(p.op,p.args[0])
        if k in domains:return R.same(domains[k],a)
        domains[k]=a;return True
    if p.op=='hole':
        if binder is not None and (binder in T.free_vars(a) or any(u.op=='param' and u.args[0]==binder for u in T.walk(a))):return False
        return _match(p,a,n,False,labels)
    if p.op=='label_hole':return _match(p,a,n,False,labels)
    if p.op!=a.op or len(p.args)!=len(a.args):return False
    return all(_match_contract(x,y,n,labels,domains,binder) if isinstance(x,T.Node) else R.same(x,y) for x,y in zip(p.args,a.args))

def _fill_contract(t,n,labels,domains):
    if t.op=='hole':return n[t.args[0]]
    if t.op=='label_hole':return labels[t.args[0]]
    if t.op in ('domain_hole','integer_domain_hole'):return domains[(t.op,t.args[0])]
    return T.Node(t.op,*(_fill_contract(a,n,labels,domains) if isinstance(a,T.Node) else a for a in t.args))

def _match(p,a,bindings,abstract,labels=None):
    if not isinstance(a,T.Node):return False
    if p.op=='hole':
        try:L.poly(a,abstract)
        except ValueError:return False
        k=p.args[0]
        if k in bindings:return R.same(bindings[k],a)
        bindings[k]=a;return True
    if p.op=='label_hole':
        if labels is None:return False
        try:_label(a)
        except ValueError:return False
        if not abstract and a.op!='const':return False
        k=p.args[0]
        if k in labels:return R.same(labels[k],a)
        labels[k]=a;return True
    if p.op!=a.op or len(p.args)!=len(a.args):return False
    return all(_match(x,y,bindings,abstract,labels) if isinstance(x,T.Node) else R.same(x,y) for x,y in zip(p.args,a.args))

def _fill(t,bindings,labels):
    if t.op=='hole':return bindings[t.args[0]]
    if t.op=='label_hole':return labels[t.args[0]]
    return T.Node(t.op,*(_fill(a,bindings,labels) if isinstance(a,T.Node) else a for a in t.args))

def _at(t,path):
    if t.op not in COMPARISONS or type(path) is not tuple or not path:raise ValueError('abstract numeric rewrite site')
    u=t
    for i in path:
        if not V.index(i,len(u.args)) or not isinstance(u.args[i],T.Node):raise ValueError('unavailable abstract rewrite position')
        u=u.args[i]
    L.poly(u,True);return u

def _replace_at(t,path,v):
    _at(t,path);L.poly(v,True)
    def rec(u,p):
        if not p:return v
        a=list(u.args);a[p[0]]=rec(a[p[0]],p[1:]);return T.Node(u.op,*a)
    out=rec(t,path);_statement(out);return out

def _instantiate(op,data,ps,before=None):
    patterns,result,cert=V._read_schema(op,data);m={}
    if len(ps)!=len(patterns) or not all(_match(p,a,m,True) for p,a in zip(patterns,ps)):raise ValueError('abstract numeric premise mismatch')
    if op=='rewrite' and not _match(result.args[0],before,m,True):raise ValueError('abstract rewrite mismatch')
    out=_fill(result,m,{})
    multipliers=tuple(_fill(t,m,{}) for t in cert.multipliers)
    c=L.Certificate(multipliers,cert.slack) if op=='algebra' else E.Certificate(multipliers)
    if not c.verify(ps,out,True):raise ValueError('uncertified abstract numeric inference')
    return out

def abstract_step(facts,inst,typed=frozenset()):
    op,rs,guards,arg=inst
    if op not in OPS or any(not V.index(i,len(facts)) for i in rs+guards):raise ValueError('unsupported abstract instruction or sort guard')
    if op in ('unname','conjunct','instantiate_one'):
        if guards:raise ValueError('unexpected logical sort guard')
    else:
        required=_ids(tuple(facts[i] for i in rs),'hole')&set(typed)
        links={_typed_hole(facts[i]) for i in guards}
        if None in links or not required<=links:raise ValueError('unlinked abstract integer sort evidence')
    ps=tuple(facts[i] for i in rs)
    if op in ('unname','conjunct'):
        out=R.apply(op,ps[0],*((arg,) if op=='conjunct' else ())).conclusion
    elif op=='instantiate_one':
        if len(ps)!=2 or ps[0].op!='forall' or ps[1].op!='member' or not R.same(ps[0].args[1],ps[1].args[1]):raise ValueError('abstract universal membership mismatch')
        out=_subst_bound(ps[0].args[2],ps[1].args[0])
    elif op in ('algebra','equation'):out=_instantiate(op,arg,ps)
    else:
        path,body=arg;before=_at(ps[0],path)
        if op=='explicit_rewrite':
            E.eqpoly(ps[1],True);eq=ps[1].args[body]==ps[1].args[1-body]
        else:eq=_instantiate('rewrite',body,ps[1:],before)
        if not R.same(before,eq.args[0]):raise ValueError('wrong abstract equality site')
        out=_replace_at(ps[0],path,eq.args[1])
    _statement(out);return out

def support(p):
    todo=list(p.results);nodes=set();roots=set()
    while todo:
        i=todo.pop()
        if i<p.arity:roots.add(i);continue
        if i in nodes:continue
        nodes.add(i);_,rs,gs,_=p.code[i-p.arity];todo.extend(rs+gs)
    return tuple(sorted(roots)),nodes

def costs(p):
    roots,_=support(p)
    return dict(steps=len(p.code),work=sum(WEIGHTS[op] for op,_,_,_ in p.code),information=len(roots))

def certify(contract,procedure):
    """Universal syntactic output contract on admissible substitutions.

    Abstract replay is independent of search. Concrete size and polynomial
    limits may still reject an instance; every invocation replays the kernel.
    """
    if procedure.arity!=len(contract.inputs) or len(procedure.results)!=len(contract.outputs):raise ValueError('contract arity')
    facts=list(contract.inputs)
    for st in procedure.code:facts.append(abstract_step(facts,st,_typed_holes(contract.inputs)))
    if not R.same(tuple(facts[i] for i in procedure.results),contract.outputs):raise ValueError('abstract return mismatch')
    deps,_=support(procedure)
    return dict(contract=contract.to_data(),procedure=procedure.to_data(),symbolic_trace=R.encode(tuple(facts)),dependencies=list(deps),costs=costs(procedure))

def verify_certificate(data):
    c=Contract.from_data(data['contract']);p=V.Procedure.from_data(data['procedure'])
    # Exact canonical JSON comparison also rejects bool/int aliases.
    if canonical(certify(c,p))!=canonical(data):raise ValueError('forged abstract certificate')
    return c,p

def equivalent_on(contract,a,b):
    """Both definitions have identical ordered returns on this contract.
    No assertion about behavior outside the contract."""
    return dict(left=certify(contract,a),right=certify(contract,b))

def project(contract,p):
    certify(contract,p);p=V.prune(p);roots,_=support(p)
    m={i:k for k,i in enumerate(roots)};code=[]
    for i,(op,rs,gs,arg) in enumerate(p.code,p.arity):
        m[i]=len(roots)+len(code);code.append((op,tuple(m[j] for j in rs),tuple(m[j] for j in gs),arg))
    q=V.Procedure(len(roots),tuple(code),tuple(m[i] for i in p.results))
    c=Contract(tuple(contract.inputs[i] for i in roots),contract.outputs)
    return roots,certify(c,q)

def invoke(certificate,context,indices):
    c,p=verify_certificate(certificate);expected=c.bind(context,indices)
    ss,rs,facts=p.expand(context,indices)
    verified=O.replay(context,ss)
    if not R.same(tuple(verified[i] for i in rs),expected):raise ValueError('contract instance return mismatch')
    return dict(context=context.to_data(),indices=list(indices),steps=[s.to_data() for s in ss],results=list(rs),outputs=R.encode(expected))

def verify_invocation(certificate,data):
    c,p=verify_certificate(certificate);ctx=O.context_from_data(data['context']);indices=tuple(data['indices'])
    expected=c.bind(ctx,indices);ss=tuple(O.Step.from_data(s) for s in data['steps']);facts=O.replay(ctx,ss);rs=tuple(data['results'])
    if any(not V.index(i,len(facts)) for i in rs) or not R.same(tuple(facts[i] for i in rs),expected) or not R.same(R.decode(data['outputs']),expected):raise ValueError('forged concrete contract output')
    if canonical(invoke(certificate,ctx,indices))!=canonical(data):raise ValueError('invocation differs from certified definition')
    return expected

@dataclass(frozen=True)
class Limits:
    max_steps:int=5
    max_states:int=4096
    max_trials:int=30000
    max_definitions:int=1024
    max_premises:int=2
    def __post_init__(self):
        if any(type(v) is not int or v<1 for v in asdict(self).values()) or self.max_steps>V.MAX_STEPS or self.max_premises>4:raise ValueError('bad definition search limits')

def _schema(ps,result,cert):
    return canonical(dict(premises=R.encode(ps),result=R.encode(result),certificate=cert.to_data()))

def _diff_sites(a,b,path=()):
    """Every proper known numeric subtree which alone accounts for a difference."""
    if R.same(a,b):return
    if path:
        try:L.poly(a,True);L.poly(b,True);yield path,a,b
        except ValueError:pass
    if a.op!=b.op or len(a.args)!=len(b.args):return
    different=[i for i,(x,y) in enumerate(zip(a.args,b.args)) if not R.same(x,y)]
    if len(different)==1:
        i=different[0];x,y=a.args[i],b.args[i]
        if isinstance(x,T.Node) and isinstance(y,T.Node):yield from _diff_sites(x,y,path+(i,))

class DefinitionSpace:
    """Enumerate definition bodies in an abstract grammar; no concrete proof search."""
    finite=True
    def __init__(self,contracts,intermediates=(),library=V.Library(()),limits=Limits(),operations=OPS):
        if type(contracts) is not tuple or not 1<=len(contracts)<=8 or any(not isinstance(c,Contract) for c in contracts):raise ValueError('contract cases')
        if len({(len(c.inputs),len(c.outputs)) for c in contracts})!=1:raise ValueError('portfolio interface mismatch')
        if type(intermediates) is not tuple or len(intermediates)>16:raise ValueError('intermediate pattern limit')
        if type(operations) is not tuple or len(set(operations))!=len(operations) or not set(operations)<=set(OPS):raise ValueError('abstract grammar operations')
        for x in intermediates:_statement(x)
        self.contracts=contracts;self.intermediates=intermediates;self.library=library;self.limits=limits;self.operations=set(operations)
        self.definitions={};self.reasons=set();self.states=0;self.trials=0
        # Imported certified instruction schemas, not concrete example results.
        self.pool=tuple(sorted({(op,arg) for p in library.procedures for op,rs,gs,arg in p.code if op in ('algebra','equation','rewrite') and not gs and op in self.operations}))
        self._generate()
        self.certificates={};rows=[]
        for data,p in sorted(self.definitions.items()):
            covered=[]
            for i,c in enumerate(contracts):
                try:self.certificates[(data,i)]=certify(c,p);covered.append(i)
                except ERRORS:pass
            if covered:
                cost=costs(p);deps,_=support(p)
                rows.append((data,cost['steps'],cost['work'],cost['information'],len(covered),tuple(covered),deps))
        self.rows=tuple(rows)
    def tick(self):
        if self.trials>=self.limits.max_trials:
            self.reasons.add('trial_budget');raise S.SearchIncomplete('definition instruction trial budget')
        self.trials+=1
    def offer(self,facts,inst,typed=frozenset()):
        self.tick()
        try:
            op,rs,gs,arg=inst
            if op not in ('unname','conjunct','instantiate_one'):
                need=_ids(tuple(facts[i] for i in rs),'hole')&set(typed)
                links={_typed_hole(t):i for i,t in enumerate(facts) if _typed_hole(t) is not None}
                inst=(op,rs,tuple(sorted(set(gs)|{links[h] for h in need})),arg)
            out=abstract_step(facts,inst,typed)
            if O.key(out) not in {O.key(t) for t in facts}:return inst,out
        except ERRORS:pass
        return None
    def _proposals(self,facts,requested):
        # Logical instructions are available for every known eligible register.
        for i,t in enumerate(facts):
            if t.op=='named' and 'unname' in self.operations:yield ('unname',(i,),(),0)
            if t.op=='and' and 'conjunct' in self.operations:
                for j in (0,1):yield ('conjunct',(i,),(),j)
        if 'instantiate_one' in self.operations:
            for i,t in enumerate(facts):
                if t.op=='forall':
                    for j,m in enumerate(facts):
                        if m.op=='member' and R.same(t.args[1],m.args[1]):yield ('instantiate_one',(i,j),(),0)
        le=[i for i,t in enumerate(facts) if t.op in ('le','lt')]
        eqs=[i for i,t in enumerate(facts) if t.op=='eq']
        def subsets(ix,lo):
            for n in range(lo,min(self.limits.max_premises,len(ix))+1):yield from combinations(ix,n)
        keys={O.key(t) for t in facts}
        for goal in requested:
            if O.key(goal) in keys:continue
            # Construct new certificate schemas from abstract contract terms,
            # not from a previously observed concrete program.
            for op,ix,lo,discovery in (('algebra',le,1,L.discover),('equation',eqs,0,E.discover)):
                if op not in self.operations or goal.op not in (('le','lt') if op=='algebra' else ('eq',)):continue
                for rs in subsets(ix,lo):
                    self.tick();ps=tuple(facts[i] for i in rs)
                    try:
                        cert=discovery(ps,goal,True)
                        if cert is not None:
                            data=_schema(ps,goal,cert);V._read_schema(op,data)
                            yield (op,rs,(),data)
                    except ERRORS:pass
            if goal.op not in COMPARISONS:continue
            for i,t in enumerate(facts):
                if t.op!=goal.op:continue
                for path,a,b in _diff_sites(t,goal):
                    equality=a==b
                    if 'explicit_rewrite' in self.operations:
                        for j in eqs:
                            for d in (0,1):
                                if R.same(facts[j].args[d],a) and R.same(facts[j].args[1-d],b):
                                    yield ('explicit_rewrite',(i,j),(),(path,d))
                    if 'rewrite' in self.operations:
                        for rs in subsets(eqs,0):
                            self.tick();ps=tuple(facts[k] for k in rs)
                            try:
                                cert=E.discover(ps,equality,True)
                                if cert is not None:
                                    data=_schema(ps,equality,cert);V._read_schema('rewrite',data)
                                    yield ('rewrite',(i,*rs),(),(path,data))
                            except ERRORS:pass
        for op,arg in self.pool:
            path,body=arg if op=='rewrite' else (None,arg)
            ps,_,_=V._read_schema(op,body)
            slots=tuple(tuple(i for i,t in enumerate(facts) if t.op==p.op) for p in ps)
            for rs in product(*slots):
                if op=='rewrite':
                    for i,t in enumerate(facts):
                        if t.op in COMPARISONS:yield (op,(i,*rs),(),arg)
                else:yield (op,rs,(),arg)
    def _generate(self):
        # Round-robin BFS over the contract cases; exact code states are kept.
        queue=deque((i,c.inputs,()) for i,c in enumerate(self.contracts))
        requested=[tuple({O.key(t):t for t in (*c.outputs,*self.intermediates)}.values()) for c in self.contracts]
        try:
            while queue:
                if self.states>=self.limits.max_states:self.reasons.add('state_budget');break
                ci,facts,code=queue.popleft();c=self.contracts[ci];self.states+=1
                slots=tuple(tuple(i for i,t in enumerate(facts) if R.same(t,g)) for g in c.outputs)
                if all(slots):
                    for rs in product(*slots):
                        self.tick()
                        p=V.prune(V.Procedure(len(c.inputs),code,rs));data=canonical(p.core())
                        if data not in self.definitions:
                            if len(self.definitions)>=self.limits.max_definitions:self.reasons.add('definition_budget');return
                            self.definitions[data]=p
                    # Grammar is first-contract-return; continuation after all
                    # outputs exist and duplicate abstract facts are excluded.
                    continue
                if len(code)>=self.limits.max_steps:continue
                seen=set()
                for inst in self._proposals(facts,requested[ci]):
                    if inst in seen:continue
                    seen.add(inst);r=self.offer(facts,inst,_typed_holes(c.inputs))
                    if r is not None:
                        if self.states+len(queue)>=self.limits.max_states:
                            self.reasons.add('state_budget');continue
                        queue.append((ci,facts+(r[1],),code+(r[0],)))
        except S.SearchIncomplete:pass
    def __iter__(self):return iter(self.rows)
    def size(self):return len(self.rows)
    def stats(self):return dict(states=self.states,trials=self.trials,definitions=len(self.rows),complete_within_grammar=not self.reasons,reasons=sorted(self.reasons))

def descriptor(contracts,intermediates=(),library=V.Library(()),limits=Limits(),operations=OPS):
    return canonical(dict(contracts=[c.to_data() for c in contracts],intermediates=R.encode(intermediates),library=library.to_data(),limits=asdict(limits),operations=list(operations)))

@lru_cache(maxsize=16)
def definition_space(data):
    d=json.loads(data)
    return DefinitionSpace(tuple(Contract.from_data(c) for c in d['contracts']),R.decode(d['intermediates']),V.Library.from_data(d['library']),Limits(**d['limits']),tuple(d['operations']))

def domain(data):return T.Node('dom_procedure_definitions',T.wrap(data))

def select(data,objective='steps',min_coverage=1,available=None):
    from .evaluate import witness_term
    if objective not in (*OBJECTIVES,'coverage') or type(min_coverage) is not int or min_coverage<1:raise ValueError('bad definition objective')
    sp=definition_space(data)
    if available is not None:
        available=tuple(available)
        if any(not V.index(i,len(sp.contracts[0].inputs)) for i in available):raise ValueError('invalid support bound')
    x=T.var('_definition');d=domain(data);pred=x[4]>=min_coverage
    if available is not None:
        slot=T.var('_support_slot');pred=pred&T.forall(slot,x[6],T.member(slot,T.wrap(frozenset(available))))
    scoreexpr=x[4] if objective=='coverage' else x[OBJECTIVES[objective]]
    query=(T.maximum if objective=='coverage' else T.minimum)(x,d,scoreexpr,pred)
    score=T.fast(query)({});out=dict(objective=objective,min_coverage=min_coverage,available=None if available is None else list(available),score=score,query=R.encode(query),stats=sp.stats(),certificates=[],selected=None)
    if score is None:
        return dict(out,status='unresolved_budget' if sp.reasons else 'no_definition_in_grammar')
    w=T.exists(x,d,pred&(scoreexpr==score));answer=witness_term(w,{})
    row=answer['witness'];p=V.from_json(row[0]);certs=[sp.certificates[(row[0],i)] for i in row[5]]
    return dict(out,status='best_recorded' if sp.reasons else 'optimal_within_grammar',selected=p.to_data(),certificates=certs,witness_query=R.encode(w),witness=R.encode(row))

def portfolio(data,max_bodies=3,max_trials=20000):
    """Minimum-cardinality cover of all given contract cases, not all mathematics."""
    from .evaluate import witness_term
    sp=definition_space(data)
    if type(max_bodies) is not int or not 1<=max_bodies<=8 or type(max_trials) is not int or max_trials<1:raise ValueError('portfolio bounds')
    # Only the cheapest representative of an identical case set is needed
    # for cardinality then total abstract work among covers.
    best={}
    for row in sp.rows:
        rank=(row[2],row[1],row[0])
        if row[5] not in best or rank<(best[row[5]][2],best[row[5]][1],best[row[5]][0]):best[row[5]]=row
    candidates=tuple(sorted(best.values()));full=set(range(len(sp.contracts)));rows=[];trials=0;limited=False
    for n in range(1,min(max_bodies,len(candidates))+1):
        for subset in combinations(candidates,n):
            if trials>=max_trials:limited=True;break
            trials+=1
            if set().union(*(set(r[5]) for r in subset))==full:
                rows.append(((n,sum(r[2] for r in subset),sum(r[1] for r in subset)),tuple(r[0] for r in subset)))
        if rows or limited:break
    x=T.var('_portfolio');d=T.wrap(tuple(sorted(rows)));q=T.minimum(x,d,x[0]);score=T.fast(q)({})
    report=dict(query=R.encode(q),score=R.encode(score),trials=trials,stats=sp.stats(),certificates=[],selected=[],status='unresolved_budget' if limited or sp.reasons else 'no_cover_within_bounds')
    if score is None:return report
    w=T.exists(x,d,x[0]==T.wrap(score));row=witness_term(w,{})['witness']
    selected=row[1];certs=[cert for (k,i),cert in sorted(sp.certificates.items()) if k in selected]
    return dict(report,status='best_recorded' if limited or sp.reasons else 'optimal_within_grammar',witness_query=R.encode(w),witness=R.encode(row),selected=[V.from_json(k).to_data() for k in selected],certificates=certs)

def dispatch(certificates,context,indices):
    """Runtime case guard, then cheapest matching body; no unmatched call accepted."""
    candidates=[];outputs=set()
    for data in certificates:
        c,p=verify_certificate(data)
        try:expected=c.bind(context,indices)
        except ERRORS:continue
        outputs.add(canonical(R.encode(expected)))
        candidates.append((costs(p)['work'],len(p.code),p.name,canonical(data)))
    if not candidates:return dict(status='no_applicable_contract')
    if len(outputs)>1:return dict(status='ambiguous_contract')
    # Resource failures can vary between otherwise matching bodies; try all.
    open_instance=False
    for _,_,_,raw in sorted(candidates):
        cert=json.loads(raw)
        try:return dict(status='proved',certificate=cert,invocation=invoke(cert,context,indices))
        except S.SearchIncomplete:continue
        except ERRORS:open_instance=True
    return dict(status='concrete_instance_open' if open_instance else 'unresolved_budget')

@dataclass(frozen=True,eq=False)
class GuardedDefinition:
    certificate:str
    def __post_init__(self):verify_certificate(json.loads(self.certificate))
    @classmethod
    def create(cls,data):return cls(canonical(data))
    @property
    def contract(self):
        from .incremental import metadata
        return metadata("contract",self.certificate,lambda:Contract.from_data(json.loads(self.certificate)["contract"]))
    @property
    def procedure(self):
        from .incremental import metadata
        return metadata("procedure",self.certificate,lambda:V.Procedure.from_data(json.loads(self.certificate)["procedure"]))
    @property
    def arity(self):return self.procedure.arity
    @property
    def results(self):return self.procedure.results
    @property
    def name(self):
        from hashlib import sha256
        return 'definition_'+sha256(self.certificate.encode()).hexdigest()[:20]
    def to_data(self):return dict(name=self.name,certificate=json.loads(self.certificate))
    @classmethod
    def from_data(cls,d):
        result=cls.create(d['certificate'])
        if canonical(result.to_data())!=canonical(d):raise ValueError('noncanonical guarded definition')
        return result
    def choices(self,context):
        c=self.contract;slots=tuple(tuple(i for i,t in enumerate(context.assumptions) if t.op==p.op) for p in c.inputs)
        if math.prod(map(len,slots))>V.MAX_BINDINGS:raise S.SearchIncomplete('guarded definition binding budget')
        out=[]
        for ix in product(*slots):
            try:c.bind(context,ix)
            except ERRORS:continue
            try:self.programs(context,ix)
            except ERRORS as e:raise S.SearchIncomplete('abstractly legal binding outside concrete checker fragment') from e
            out.append(ix)
        return tuple(out)
    def programs(self,context,indices,max_nodes=256):
        c,p=verify_certificate(json.loads(self.certificate));expected=c.bind(context,indices)
        ss,rs,facts=p.expand(context,indices,max_nodes)
        if not R.same(tuple(facts[i] for i in rs),expected):raise ValueError('definition return contract failed')
        from .egraph import slice_program
        return tuple(slice_program(context,ss,i) for i in rs)

@dataclass(frozen=True,eq=False)
class Library:
    definitions:tuple
    def __post_init__(self):
        if type(self.definitions) is not tuple or len(self.definitions)>32 or any(not isinstance(d,GuardedDefinition) for d in self.definitions) or len({d.name for d in self.definitions})!=len(self.definitions):raise ValueError('guarded library size or duplicate')
    @classmethod
    def from_certificates(cls,certificates):
        ds={canonical(c):GuardedDefinition.create(c) for c in certificates}
        return cls(tuple(ds[k] for k in sorted(ds)))
    def to_data(self):return dict(kind='contract_certified_definitions',definitions=[d.to_data() for d in self.definitions])
    @classmethod
    def from_data(cls,d):
        result=cls(tuple(GuardedDefinition.from_data(x) for x in d['definitions']))
        if canonical(result.to_data())!=canonical(d):raise ValueError('invalid guarded definition library')
        return result
