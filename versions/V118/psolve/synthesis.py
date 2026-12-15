"""V118: synthesize a proof program as an ordinary existential term.

The program domain contains prefixes of legal actions, not pre-generated
complete proofs. Rule applicability is itself a set-of term over typed data.
The standard witness evaluator searches the dependent path space, with a
separate return obligation. The final witness is independently replayed.
"""
from dataclasses import dataclass
from functools import lru_cache
from fractions import Fraction
import json, time
from . import terms as T, reasoning as R, obligations as O, spaces as S, boundproof as B

def _canonical(d): return json.dumps(d,sort_keys=True,separators=(',',':'))

@dataclass(frozen=True,eq=False)
class ActionSchema:
    name:str
    domain_kind:str
    applicability:T.Node
    def to_data(self):
        return dict(name=self.name,domain_kind=self.domain_kind,
                    input_types=list(R.OPERATIONS[self.name].input_types),
                    output_type=R.OPERATIONS[self.name].output_type,
                    applicability=R.encode(self.applicability))

def _schemas():
    """A rule's legal operands are a term query over the descriptors of facts."""
    p=T.var('pair'); d=T.param('descriptors'); n=T.card(d)
    source=d[p[0]]; arg=d[p[1]]
    indices=T.integers(0,n-1)
    def choices(kind,operands,pred):
        return ActionSchema(kind,kind,T.setof(p,T.tuples(indices,operands),pred))
    return (
        choices('conjunct',T.integers(0,1),source[0]=='and'),
        choices('unname',T.integers(0,0),source[0]=='named'),
        choices('instantiate_one',indices,(source[0]=='forall') & (arg[0]=='member') & (source[1]==arg[1])),
    )

SCHEMAS={s.name:s for s in _schemas()}
CHOICES={s.name:T.fast(s.applicability) for s in SCHEMAS.values()}

@dataclass(frozen=True,eq=False)
class Grammar:
    rules:tuple=tuple(SCHEMAS)
    def __post_init__(self):
        if len(set(self.rules))!=len(self.rules) or any(s not in SCHEMAS for s in self.rules):
            raise ValueError('unknown or duplicate rule')
    def to_data(self):
        return dict(rules=[SCHEMAS[n].to_data() for n in self.rules])
    @classmethod
    def from_data(cls,d):
        result=cls(tuple(s['name'] for s in d['rules']))
        if result.to_data()!=d: raise ValueError('unrecognized schema definitions')
        return result
    def without(self,rule):
        return Grammar(tuple(n for n in self.rules if n!=rule))

@dataclass(frozen=True,eq=False)
class Goal:
    context:O.UpperBoundObligation
    kind:str='upper_bound'
    target:object=None
    def __post_init__(self):
        self.context.validate()
        if self.kind=='upper_bound':
            if self.target is not None and type(self.target) is not int: raise ValueError('integer bound target required')
        elif self.kind=='fact':
            if not isinstance(self.target,T.Node): raise ValueError('fact target required')
            R.encode(self.target)
        else: raise ValueError('unknown goal')
    def to_data(self):
        return dict(context=self.context.to_data(),kind=self.kind,target=R.encode(self.target))
    @classmethod
    def from_data(cls,d):
        return cls(O.UpperBoundObligation.from_data(d['context']),d['kind'],R.decode(d['target']))

def descriptor(t):
    """Only the operation tag and exact domain syntax are used as type facts."""
    if t.op=='forall': return (t.op,O.key(t.args[1]))
    if t.op=='member': return (t.op,O.key(t.args[1]))
    return (t.op,'')

@dataclass(frozen=True,eq=False)
class State:
    facts:tuple
    steps:tuple
    keys:frozenset
    descriptors:tuple
    context_key:str

def initial(context):
    facts=context.assumptions
    return State(facts,(),frozenset(O.key(t) for t in facts),tuple(map(descriptor,facts)),_canonical(context.to_data()))

def operands(state,grammar):
    for rule in grammar.rules:
        for i,j in sorted(CHOICES[rule]({'descriptors':state.descriptors})):
            yield (rule,i,j)

def apply_action(state,action,grammar,max_nodes=256):
    """Executing a legal action is still checked against the proof kernel."""
    rule,i,j=action
    if rule not in grammar.rules or type(i) is not int or not 0<=i<len(state.facts) or type(j) is not int:
        raise ValueError('invalid action')
    # The operation schema is declarative. The kernel independently checks
    # the actual premises. A schema bug can omit candidates, but cannot make
    # an unsupported derivation pass replay.
    source=state.facts[i]
    if rule=='instantiate_one':
        if not 0<=j<len(state.facts) or state.facts[j].op!='member':
            raise ValueError('missing member fact')
        args=(state.facts[j].args[0],); premises=(i,j)
    elif rule=='conjunct':
        args=(j,); premises=(i,)
    elif rule=='unname':
        if j!=0: raise ValueError('unused operand')
        args=(); premises=(i,)
    else: raise ValueError('bad rule')
    proof=R.apply(rule,source,*args)
    if len(proof.premises)!=len(premises) or any(not R.same(p,state.facts[k]) for p,k in zip(proof.premises,premises)):
        raise ValueError('unjustified action premise')
    if sum(1 for _ in T.walk(proof.conclusion))>max_nodes:
        raise S.SearchIncomplete('derived term node budget')
    k=O.key(proof.conclusion)
    if k in state.keys: return None # repeated facts cannot help this grammar
    return State(state.facts+(proof.conclusion,),state.steps+(O.Step(rule,i,args,premises),),
                 state.keys|{k},state.descriptors+(descriptor(proof.conclusion),),state.context_key)

def replay_path(context,path,grammar,max_nodes=256):
    st=initial(context)
    for a in path:
        st=apply_action(st,a,grammar,max_nodes)
        if st is None: raise ValueError('redundant action in canonical program')
    # Independent linked-premise replay, not just regenerated descriptors.
    if any(not R.same(a,b) for a,b in zip(O.replay(context,st.steps),st.facts)):
        raise ValueError('path replay disagreement')
    return st

def _program(context,state,index):
    """Extract the exact relevant subprogram; action search used full prefixes."""
    todo=[index]; needed=set(); n=len(context.assumptions)
    while todo:
        i=todo.pop()
        if i<n or i in needed: continue
        needed.add(i); todo.extend(state.steps[i-n].premises)
    mapping={i:i for i in range(n)}; steps=[]
    for i in sorted(needed):
        st=state.steps[i-n]; mapping[i]=n+len(steps)
        steps.append(O.Step(st.operation,mapping[st.source],st.arguments,tuple(mapping[j] for j in st.premises)))
    return O.Program(context,tuple(steps),mapping[index])

def _arithmetic(context,t,env,target):
    if not O.unary(t,context): return None
    try:
        e=O.exact_environment(env,O.dependencies(t,context))
        ws=[w for w in B.witnesses(t,context.element,dict(e))
            if (target is None or w.limit<=target) and w.verify(t,context.element,dict(e))]
        return (e,min(ws,key=lambda w:w.limit)) if ws else None
    except (ValueError,TypeError,IndexError,KeyError,AttributeError,ArithmeticError):
        return None

def result_for(goal,state,env):
    """Return obligation interpreted on a reached state, independent of its order."""
    context=goal.context
    if state.context_key!=_canonical(context.to_data()): return None
    if goal.kind=='fact':
        return next((i for i,t in enumerate(state.facts) if R.same(t,goal.target)),None)
    choices=[]
    for i,t in enumerate(state.facts):
        w=_arithmetic(context,t,env,goal.target)
        if w is not None: choices.append((w[1].limit,i,w))
    if not choices: return None
    return min(choices,key=lambda r:(r[0],r[1]))

@lru_cache(maxsize=128)
def _context(data): return O.UpperBoundObligation.from_data(json.loads(data))
@lru_cache(maxsize=128)
def _grammar(data): return Grammar.from_data(json.loads(data))
@lru_cache(maxsize=128)
def _goal(data): return Goal.from_data(json.loads(data))
@lru_cache(maxsize=512)
def _env(data): return dict(R.decode(json.loads(data)))

def program_space(context_data,grammar_data,max_depth,max_states):
    context=_context(context_data); grammar=_grammar(grammar_data)
    def successors(st):
        for a in operands(st,grammar):
            child=apply_action(st,a,grammar)
            if child is not None: yield a,child
    return S.DependentPaths(initial(context),successors,max_depth,max_states,state_key=lambda s:s.keys)

def proof_return(goal_data,environment_data,item):
    # This is a declared predicate on a typed path state, not a callback
    # supplied by a problem encoding. Final certificates are replayed again.
    goal=_goal(goal_data); env=_env(environment_data)
    return result_for(goal,item[1],env) is not None

def query(goal,env,grammar=Grammar(),max_depth=8,max_states=4096):
    """Portable ordinary exists term: is there a legal program meeting Q?"""
    # A fact goal is purely symbolic. For a bound, only exact numeric
    # dependencies can be used. Non-numeric data remains unsupported.
    numeric=tuple(sorted((n,v) for n,v in env.items() if type(v) in (int,Fraction)))
    p=T.var('_program')
    domain=T.Node('dom_proof_programs',T.wrap(_canonical(goal.context.to_data())),
                  T.wrap(_canonical(grammar.to_data())),T.wrap(max_depth),T.wrap(max_states))
    predicate=T.Node('proof_return',T.wrap(_canonical(goal.to_data())),
                     T.wrap(_canonical(R.encode(numeric))),p)
    return T.exists(p,domain,predicate)

@dataclass(frozen=True,eq=False)
class SynthesisResult:
    status:str
    query:T.Node
    stats:dict
    path:tuple|None
    program:O.Program|None
    certificate:O.BoundCertificate|None
    reason:str=''
    def to_data(self):
        return dict(status=self.status,query=R.encode(self.query),stats=self.stats,
                    path=R.encode(self.path),program=None if self.program is None else self.program.to_data(),
                    certificate=None if self.certificate is None else self.certificate.to_data(),reason=self.reason)

def synthesize(goal,env,grammar=Grammar(),max_depth=8,max_states=4096,seconds=None):
    from .evaluate import witness_term
    q=query(goal,env,grammar,max_depth,max_states)
    domain=None
    def configure(s):
        nonlocal domain
        domain=s
        if seconds is not None: s.deadline=time.monotonic()+max(0,seconds)
    try:
        answer=witness_term(q,{},configure)
    except S.SearchIncomplete as e:
        return SynthesisResult('budget_exhausted',q,dict(domain.stats),None,None,None,str(e))
    if not answer['value']:
        return SynthesisResult('no_program_within_depth',q,dict(domain.stats),None,None,None)
    path,state=answer['witness']
    state=replay_path(goal.context,path,grammar)
    found=result_for(goal,state,env)
    if found is None: raise ValueError('witness failed independent return test')
    if goal.kind=='fact':
        program=_program(goal.context,state,found)
        if not R.same(program.run(),goal.target): raise ValueError('fact program failed replay')
        return SynthesisResult('proved_fact',q,dict(domain.stats),path,program,None)
    limit,i,(e,w)=found
    program=_program(goal.context,state,i)
    cert=O.BoundCertificate(program,e,limit,w)
    if not cert.verify(goal.context,env): raise ValueError('bound certificate failed replay')
    return SynthesisResult('proved_bound',q,dict(domain.stats),path,program,cert)

def reuse(program,env,target=None):
    """Parameterised program replay: never reuse a numeric conclusion blindly."""
    context=program.obligation
    t=program.run()
    result=_arithmetic(context,t,env,target)
    if result is None: return None
    e,w=result
    cert=O.BoundCertificate(program,e,w.limit,w)
    return cert if cert.verify(context,env) else None

@dataclass(frozen=True,eq=False)
class ProgramTemplate:
    """An action-index program, transportable but never pre-certified."""
    path:tuple
    grammar:Grammar
    def to_data(self):
        return dict(path=R.encode(self.path),grammar=self.grammar.to_data())
    @classmethod
    def from_data(cls,d):
        return cls(R.decode(d['path']),Grammar.from_data(d['grammar']))
    def instantiate(self,goal,env):
        try:
            st=replay_path(goal.context,self.path,self.grammar)
            found=result_for(goal,st,env)
            if found is None: return None
            if goal.kind=='fact':
                p=_program(goal.context,st,found)
                return p if R.same(p.run(),goal.target) else None
            limit,i,(e,w)=found
            c=O.BoundCertificate(_program(goal.context,st,i),e,limit,w)
            return c if c.verify(goal.context,env) else None
        except (ValueError,TypeError,IndexError,KeyError,AttributeError,ArithmeticError,S.SearchIncomplete):
            return None

def requirements(result,env,grammar=Grammar(),max_depth=8,max_states=4096):
    """Re-apply synthesis to membership obligations of the generated program.

    Extract concrete, previously unproved membership prerequisites from the
    program's own operations, then pose each as an ordinary fact goal.
    """
    if result.program is None: return []
    program=result.program; context=program.obligation
    facts=O.replay(context,program.steps)
    n=len(context.assumptions); found=set(); rows=[]
    for step in program.steps:
        if step.operation!='instantiate_one': continue
        premise=step.premises[1]
        if premise<n: continue
        fact=facts[premise]; key=O.key(fact)
        if key in found: continue
        found.add(key)
        sub=synthesize(Goal(context,'fact',fact),env,grammar,max_depth,max_states)
        rows.append(dict(premise=R.encode(fact),display=T.show(fact),construction=sub.to_data()))
    return rows

def diagnose(goal,env,horizon,max_depth=8,max_states=4096,grammar=Grammar()):
    """A failed construction is not a false proposition.

    For a concrete proposed bound, ask the ordinary finite evaluator for a
    countermodel. Only a replayed witness refutes the proposed return goal.
    """
    r=synthesize(goal,env,grammar,max_depth,max_states)
    if r.program is not None: return dict(status='constructed',synthesis=r.to_data())
    report=dict(status='unresolved',synthesis=r.to_data())
    if goal.kind=='upper_bound' and goal.target is not None:
        status,model=O.countermodel(goal.context,env,goal.target,horizon)
        report['countermodel_probe']=dict(status=status,model=model.to_data() if model else None)
        if model is not None and model.verify(goal.context,env): report['status']='refuted_target'
    return report

class ProcedureSession:
    """Within one obligation, reuse programs with fresh verification on each call."""
    def __init__(self,context):
        self.context=context
        self.templates=[]
        self.attempted=set()
    def solve(self,env,deadline=None):
        goal=Goal(self.context)
        for template in self.templates:
            cert=template.instantiate(goal,env)
            if cert is not None:
                return cert,dict(status='reused_program',certificate=cert.to_data(),template=template.to_data())
        key=tuple(sorted((n,v) for n,v in env.items() if type(v) in (int,Fraction)))
        if key in self.attempted:
            return None,dict(status='previous_synthesis_open',certificate=None)
        if len(self.attempted)>=4:
            return None,dict(status='session_synthesis_budget',certificate=None)
        self.attempted.add(key)
        seconds=.25 if deadline is None else max(0,min(.25,deadline-time.time()))
        result=synthesize(goal,env,max_depth=8,max_states=4096,seconds=seconds)
        if result.certificate is not None and len(self.templates)<16:
            self.templates.append(ProgramTemplate(result.path,Grammar()))
        return result.certificate,result.to_data()

@dataclass(frozen=True,eq=False)
class TightBound:
    """A proved upper bound attained by a concrete feasible set/member."""
    upper:O.BoundCertificate
    witness:O.Countermodel
    def to_data(self):
        return dict(upper=self.upper.to_data(),witness=self.witness.to_data())
    @classmethod
    def from_data(cls,d):
        return cls(O.BoundCertificate.from_data(d['upper']),O.Countermodel.from_data(d['witness']))
    def verify(self):
        env=dict(self.witness.environment)
        context=self.upper.program.obligation
        return (self.upper.verify(context,env) and self.witness.verify(context,env) and
                self.witness.member==self.upper.limit and self.witness.proposed_limit==self.upper.limit-1)

def refine_bound(context,env,max_rounds=4,max_depth=8,max_states=4096,grammar=Grammar()):
    """Ask for successively stronger return conditions; keep only checked results.

    A checked attaining countermodel to L-1 establishes minimality of L.
    No negative bounded probe is treated as a proof. If no smaller program
    can be found, report an unresolved tightness goal, with the proved L.
    """
    base=synthesize(Goal(context),env,grammar,max_depth,max_states)
    trace=[dict(synthesis=base.to_data())]
    if base.certificate is None: return dict(status='no_bound_constructed',trace=trace,tight=None,best=None)
    best=base.certificate
    for _ in range(max_rounds):
        L=best.limit
        status,m=O.countermodel(context,env,L-1,L)
        trace.append(dict(target=L-1,probe=status,countermodel=m.to_data() if m else None))
        if m is not None:
            tight=TightBound(best,m)
            if not tight.verify(): raise ValueError('tight-bound witness mismatch')
            return dict(status='tight_bound',trace=trace,tight=tight.to_data(),best=best.to_data())
        nxt=synthesize(Goal(context,'upper_bound',L-1),env,grammar,max_depth,max_states)
        trace.append(dict(synthesis=nxt.to_data()))
        if nxt.certificate is None: break
        best=nxt.certificate
    return dict(status='proved_bound_tightness_open',trace=trace,tight=None,best=best.to_data())
