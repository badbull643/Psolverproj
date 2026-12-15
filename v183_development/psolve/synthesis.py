"""V118: synthesize a proof program as an ordinary existential term.

The program domain contains prefixes of legal actions, not pre-generated
complete proofs. Rule applicability is itself a set-of term over typed data.
The standard witness evaluator searches the dependent path space, with a
separate return obligation. The final witness is independently replayed.
"""
from dataclasses import dataclass, replace
from functools import lru_cache
from fractions import Fraction
import json, time
from . import terms as T, reasoning as R, obligations as O, spaces as S, boundproof as B, macros as M, lemmas as L, equivalence as E, egraph as G, information as I, scoped as C, procedures as V, definitions as D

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
    macros:tuple=()
    lemmas:tuple=()
    rewrites:tuple=()
    equations:tuple=()
    congruence:bool=False
    rewrite_mode:str="simplify"
    shared:bool=False
    information:bool=False
    requests:tuple=()
    incremental:bool=False
    optimize_proofs:bool=False
    procedures:tuple=()
    definitions:tuple=()
    planning:bool=False
    plan_direct:bool=True
    plan_requests:tuple=()
    agenda:bool=False
    context_dispatch:bool=False
    adaptive_policy:str=""
    action_guidance:str=""
    def __post_init__(self):
        if len(set(self.rules))!=len(self.rules) or any(s not in SCHEMAS for s in self.rules):
            raise ValueError('unknown or duplicate rule')
        if type(self.macros) is not tuple or len(self.macros)>16 or any(not isinstance(m,M.Macro) for m in self.macros):
            raise ValueError('invalid learned actions')
        if len({m.name for m in self.macros})!=len(self.macros): raise ValueError('duplicate macro')
        V.Library(self.procedures)
        D.Library(self.definitions)
        L.Library(self.lemmas)
        E.Library(self.rewrites)
        if type(self.equations) is not tuple or len(self.equations)>16 or type(self.congruence) is not bool or type(self.shared) is not bool or self.rewrite_mode not in ("simplify","explore"):raise ValueError("invalid equality grammar")
        if type(self.information) is not bool or type(self.requests) is not tuple or len(self.requests)>16:raise ValueError("invalid information grammar")
        if type(self.incremental) is not bool or (self.incremental and not self.information):raise ValueError('incremental mode requires information mode')
        if type(self.optimize_proofs) is not bool or (self.optimize_proofs and not self.incremental):raise ValueError('proof optimization requires incremental mode')
        if type(self.planning) is not bool or type(self.plan_direct) is not bool or type(self.plan_requests) is not tuple or len(self.plan_requests)>16 or (self.plan_requests and not self.planning):raise ValueError("invalid planning grammar")
        if type(self.agenda) is not bool or (self.agenda and not self.planning):raise ValueError("agenda requires planning")
        if type(self.context_dispatch) is not bool or (self.context_dispatch and not self.agenda):raise ValueError('context dispatch requires agenda')
        if type(self.adaptive_policy) is not str:raise ValueError('invalid adaptive policy')
        if self.adaptive_policy:
            from .strategy import validate_policy
            validate_policy(self,self.adaptive_policy)
        if type(self.action_guidance) is not str:raise ValueError('invalid action guidance')
        if self.action_guidance:
            from .action_learning import validate_profile
            validate_profile(self,self.action_guidance)
        for t in self.plan_requests:
            if not isinstance(t,T.Node):raise ValueError("invalid planning request")
            R.encode(t)
        for t in self.requests:E.comparison(t)
        for eq in self.equations:E.eqpoly(eq)
    def to_data(self):
        data=dict(rules=[SCHEMAS[n].to_data() for n in self.rules],macros=[m.to_data() for m in self.macros],lemmas=[l.to_data() for l in self.lemmas],rewrites=[r.to_data() for r in self.rewrites],equations=R.encode(self.equations),congruence=self.congruence,rewrite_mode=self.rewrite_mode,shared=self.shared,information=self.information,requests=R.encode(self.requests),incremental=self.incremental,optimize_proofs=self.optimize_proofs)
        if self.procedures:data['procedures']=[p.to_data() for p in self.procedures]
        if self.definitions:data['definitions']=[d.to_data() for d in self.definitions]
        if self.planning:data.update(planning=True,plan_direct=self.plan_direct,plan_requests=R.encode(self.plan_requests))
        if self.agenda:data["agenda"]=True
        if self.context_dispatch:data["context_dispatch"]=True
        if self.adaptive_policy:data["adaptive_policy"]=self.adaptive_policy
        if self.action_guidance:data["action_guidance"]=self.action_guidance
        return data
    @classmethod
    def from_data(cls,d):
        result=cls(tuple(s['name'] for s in d['rules']),tuple(M.Macro.from_data(m) for m in d.get('macros',[])),tuple(L.Lemma.from_data(l) for l in d.get('lemmas',[])),tuple(E.Scheme.from_data(r) for r in d.get('rewrites',[])),R.decode(d.get('equations',R.encode(()))),d.get('congruence',False),d.get('rewrite_mode','simplify'),d.get('shared',False),d.get('information',False),R.decode(d.get('requests',R.encode(()))),d.get('incremental',False),d.get('optimize_proofs',False),tuple(V.Procedure.from_data(p) for p in d.get('procedures',[])),tuple(D.GuardedDefinition.from_data(q) for q in d.get('definitions',[])),d.get('planning',False),d.get('plan_direct',True),R.decode(d.get('plan_requests',R.encode(()))),d.get('agenda',False),d.get('context_dispatch',False),d.get('adaptive_policy',''),d.get('action_guidance',''))
        expected=dict(d)
        expected.setdefault('rewrites',[]);expected.setdefault('equations',R.encode(()));expected.setdefault('congruence',False);expected.setdefault('rewrite_mode','simplify');expected.setdefault('shared',False)
        expected.setdefault('optimize_proofs',False);expected.setdefault('incremental',False);expected.setdefault('information',False);expected.setdefault('requests',R.encode(()))
        expected.setdefault('lemmas',[])
        expected.setdefault('macros',[]) # backward-compatible primitive-only V118 query
        if result.to_data()!=expected: raise ValueError('unrecognized schema definitions')
        return result
    def without(self,rule):
        # Ablation of a primitive also removes composites relying on it.
        return Grammar(tuple(n for n in self.rules if n!=rule),
                       tuple(m for m in self.macros if m.name!=rule and all(x[0]!=rule for x in m.code)),
                       tuple(l for l in self.lemmas if l.name!=rule and rule!='algebra'),
                       tuple(r for r in self.rewrites if r.name!=rule and rule!='rewrite'),self.equations if rule!='equation' else (),self.congruence and rule not in ('congruence','rewrite'),self.rewrite_mode,self.shared and rule!='shared',self.information and rule!='information',self.requests,self.incremental and rule not in ('incremental','information'),self.optimize_proofs and rule not in ('incremental','information','optimize_proofs'),tuple(p for p in self.procedures if rule not in ('procedure',p.name) and all(i[0]!=rule and not (rule in ('rewrite','congruence') and i[0]=='explicit_rewrite') and not (rule=='algebra_typed' and i[0]=='algebra') for i in p.code)),tuple(d for d in self.definitions if rule not in ('definition',d.name,'procedure',d.procedure.name) and all(i[0]!=rule and not (rule in ('rewrite','congruence') and i[0]=='explicit_rewrite') and not (rule=='algebra_typed' and i[0]=='algebra') for i in d.procedure.code)),self.planning and rule!='planning',self.plan_direct and rule not in ('algebra','algebra_typed','equation','plan_direct'),self.plan_requests if rule!='planning' else (),self.agenda and rule not in ('planning','agenda'),self.context_dispatch and rule not in ('planning','agenda','context_dispatch'))
    def procedure(self,name):
        return next((p for p in (*self.procedures,*self.definitions) if p.name==name),None)
    def rewrite(self,name):
        return next((r for r in self.rewrites if r.name==name),None)
    def lemma(self,name):
        return next((l for l in self.lemmas if l.name==name),None)
    def macro(self,name):
        return next((m for m in self.macros if m.name==name),None)

@dataclass(frozen=True,eq=False)
class Goal:
    context:object
    kind:str='upper_bound'
    target:object=None
    def __post_init__(self):
        self.context.validate()
        if self.kind=='upper_bound':
            if not isinstance(self.context,O.UpperBoundObligation): raise ValueError('upper-bound context required')
            if self.target is not None and type(self.target) is not int: raise ValueError('integer bound target required')
        elif self.kind=='fact':
            if not isinstance(self.target,T.Node): raise ValueError('fact target required')
            R.encode(self.target)
        else: raise ValueError('unknown goal')
    def to_data(self):
        return dict(context=self.context.to_data(),kind=self.kind,target=R.encode(self.target))
    @classmethod
    def from_data(cls,d):
        return cls(O.context_from_data(d['context']),d['kind'],R.decode(d['target']))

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
    scope:object=None

def initial(context,grammar=None):
    facts=context.assumptions
    scope=C.Scope(context,grammar.lemmas,grammar.rewrites,grammar.requests,grammar.rewrite_mode,retain_proofs=grammar.optimize_proofs) if grammar is not None and grammar.incremental else None
    return State(facts,(),frozenset(O.key(t) for t in facts),tuple(map(descriptor,facts)),_canonical(context.to_data()),scope)

@lru_cache(maxsize=32)
def _information_config(grammar):
    return dict(lemmas=L.Library(grammar.lemmas).to_data(),rewrites=E.Library(grammar.rewrites).to_data(),
                requests=R.encode(grammar.requests),mode=grammar.rewrite_mode,limits=I.LIMITS.to_data())

def information_data(state,grammar):
    local=O.FactContext(state.facts,_context(state.context_key).numeric_symbols)
    return I.canonical(dict(_information_config(grammar),context=local.to_data()))

def operands(state,grammar):
    # Requests are exact symbolic statements, not assumptions. A plan action
    # exposes only its independently replayed requested result.
    planning_open=False
    if grammar.planning:
        if grammar.agenda:from . import agenda as P
        else:from . import planning as P
        local=O.FactContext(state.facts,_context(state.context_key).numeric_symbols)
        for j,t in enumerate(grammar.plan_requests):
            if O.key(t) in state.keys:continue
            try:
                if P.program(local,t,grammar) is not None:yield ('plan',j)
            except S.SearchIncomplete:planning_open=True
    if grammar.macros or grammar.lemmas or grammar.rewrites or grammar.equations or grammar.congruence or grammar.shared or grammar.information:
        keys=tuple(O.key(t) for t in state.facts)
        declared=getattr(_context(state.context_key),'numeric_symbols',())
        typed=tuple(sorted(set(declared)|{s for t in state.facts if (s:=E.membership_symbol(t)) is not None}))
        if grammar.equations:
            for ix in E.equation_choices(declared,state.facts,grammar.equations):yield ('equation',*ix)
        if grammar.information:
            seen=set()
            # Catalogue retains alternative verified constructions in cost order.
            # Use the cheapest recorded local certificate per exact conclusion.
            if grammar.requests or any(t.op in E.COMPARISONS for t in state.facts):
                rows=state.scope.catalog() if grammar.incremental else I.catalog(information_data(state,grammar))
                for row,_ in rows:
                    if row[3] not in seen:seen.add(row[3]);yield ('information',row[0])
        elif grammar.shared:
            local=O.FactContext(state.facts,declared)
            data=_canonical(local.to_data());library=_canonical(E.Library(grammar.rewrites).to_data())
            for i,fact in enumerate(state.facts):
                if fact.op in E.COMPARISONS and G.normal_program(data,i,library) is not None:yield ('shared',i)
        elif grammar.rewrites or grammar.congruence:
            sites=E.sites(state.facts)
            for rule in grammar.rewrites:
                for ix in E.choices(rule,state.descriptors,keys,declared,sites,grammar.rewrite_mode):yield (rule.name,*ix)
            if grammar.congruence:
                for ix in E.explicit_choices(declared,state.facts,sites,grammar.rewrite_mode):yield ('congruence',*ix)
        for lemma in (() if grammar.information else grammar.lemmas):
            for indices in L.choices(lemma,state.descriptors,keys,typed):
                yield (lemma.name,*indices)
        for macro in grammar.macros:
            for indices in M.choices(macro,state.descriptors,keys):
                yield (macro.name,*indices)
    if grammar.procedures or grammar.definitions:
        local=O.FactContext(state.facts,_context(state.context_key).numeric_symbols)
        for procedure in (*grammar.procedures,*grammar.definitions):
            for ix in procedure.choices(local):
                for output in range(len(procedure.results)):
                    yield (procedure.name,output,*ix)
    for rule in grammar.rules:
        for i,j in sorted(CHOICES[rule]({'descriptors':state.descriptors})):
            yield (rule,i,j)
    if planning_open:raise S.DeferredIncomplete('backward planning budget')

def apply_action(state,action,grammar,max_nodes=256):
    """Both primitive and learned actions are checked; no new axiom is added."""
    if type(action) is not tuple or not action: raise ValueError('invalid action')
    if grammar.incremental!=(state.scope is not None):raise ValueError('wrong scoped state mode')
    rule=action[0]
    procedure=grammar.procedure(rule)
    macro=grammar.macro(rule)
    lemma=grammar.lemma(rule)
    rewrite=grammar.rewrite(rule)
    declared=getattr(_context(state.context_key),'numeric_symbols',())
    if rule=='plan':
        if not grammar.planning or len(action)!=2 or not V.index(action[1],len(grammar.plan_requests)):raise ValueError('invalid plan request')
        if grammar.agenda:from . import agenda as P
        else:from . import planning as P
        local=O.FactContext(state.facts,declared)
        conclusion=grammar.plan_requests[action[1]]
        program=P.program(local,conclusion,grammar)
        if program is None or not R.same(program.run(),conclusion):raise ValueError('unproved plan request')
        step=O.Step('procedure',None,(_canonical(program.to_data()),),tuple(range(len(state.facts))))
    elif rule=='information':
        if not grammar.information or len(action)!=2 or type(action[1]) is not int:raise ValueError('invalid information action')
        rows=state.scope.catalog() if grammar.incremental else I.catalog(information_data(state,grammar));j=action[1]
        if not 0<=j<len(rows):raise ValueError('invalid information action index')
        row,data=rows[j];program=O.Program.from_data(json.loads(data));local=O.FactContext(state.facts,declared)
        expected=_context(state.context_key) if grammar.incremental else local
        if program.obligation.to_data()!=expected.to_data():raise ValueError('wrong information context')
        conclusion=R.decode(json.loads(row[3])) if grammar.incremental else program.run()
        step=O.Step('information',None,(data,),tuple(range(len(state.facts))))
    elif rule=='shared':
        if not grammar.shared or len(action)!=2 or type(action[1]) is not int or not 0<=action[1]<len(state.facts):raise ValueError('invalid shared representation action')
        i=action[1];local=O.FactContext(state.facts,declared)
        data=G.normal_program(_canonical(local.to_data()),i,_canonical(E.Library(grammar.rewrites).to_data()))
        if data is None:raise ValueError('no shared representation change')
        program=O.Program.from_data(json.loads(data))
        if program.obligation.to_data()!=local.to_data():raise ValueError('wrong local shared context')
        conclusion=program.run();step=O.Step('shared',i,(data,),tuple(range(len(state.facts))))
    elif rule=='equation':
        if len(action)<2 or type(action[1]) is not int or not 0<=action[1]<len(grammar.equations):raise ValueError('invalid equation candidate')
        conclusion,step=E.make_equation(declared,state.facts,grammar.equations[action[1]],action[2:])
    elif rewrite is not None:
        if len(action)<4 or type(action[1]) is not int or not 0<=action[1]<len(state.facts):raise ValueError('invalid rewrite candidate')
        conclusion,step=E.rewrite_action(rewrite,declared,state.facts,action[1],action[2],action[3],action[4:],grammar.rewrite_mode)
    elif rule=='congruence':
        if not grammar.congruence or len(action)!=5:raise ValueError('invalid congruence action')
        _,i,path,d,j=action
        if any(type(k) is not int or not 0<=k<len(state.facts) for k in (i,j)) or type(d) is not int or d not in (0,1):raise ValueError('invalid congruence link')
        fact=state.facts[j];E.eqpoly(fact)
        a,b=fact.args[d],fact.args[1-d]
        if grammar.rewrite_mode=='simplify' and E.cost(b)>=E.cost(a):raise ValueError('nondecreasing congruence')
        conclusion,step=E.make_rewrite(declared,state.facts,i,path,a==b,(j,),explicit=True)
    elif lemma is not None:
        indices=action[1:]
        if len(indices)!=lemma.arity or any(type(i) is not int or not 0<=i<len(state.facts) for i in indices):
            raise ValueError('invalid lemma operands')
        premises=tuple(state.facts[i] for i in indices)
        conclusion,cert=lemma.instantiate(premises)
        links=E.sort_links(declared,state.facts,(*premises,conclusion,*cert.multipliers))
        if links:
            step=O.Step('algebra_typed',indices[0],(conclusion,L.canonical(cert.to_data()),len(indices)),indices+links)
        else:
            step=O.Step('algebra',indices[0],(conclusion,L.canonical(cert.to_data())),indices)
    elif procedure is not None:
        if len(action)!=procedure.arity+2 or type(action[1]) is not int or not 0<=action[1]<len(procedure.results):raise ValueError('invalid procedure output')
        local=O.FactContext(state.facts,declared)
        program=procedure.programs(local,action[2:],max_nodes)[action[1]]
        conclusion=program.run()
        step=O.Step('procedure',None,(_canonical(program.to_data()),),tuple(range(len(state.facts))))
    elif macro is not None:
        indices=action[1:]
        if len(indices)!=macro.arity or any(type(i) is not int or not 0<=i<len(state.facts) for i in indices):
            raise ValueError('invalid macro operands')
        conclusion,_,_=macro.expand(tuple(state.facts[i] for i in indices),max_nodes)
        step=O.Step('macro',indices[0],(M.canonical(macro.core()),),indices)
    else:
        if len(action)!=3 or rule not in grammar.rules: raise ValueError('invalid action')
        _,i,j=action
        conclusion,step=M.primitive(state.facts,rule,i,j,max_nodes)
    if sum(1 for _ in T.walk(conclusion))>max_nodes: raise S.SearchIncomplete('derived term node budget')
    k=O.key(conclusion)
    duplicate=k in state.keys
    if duplicate and not grammar.optimize_proofs:return None
    scope=None
    if grammar.incremental:
        scope=state.scope.accept_program(program,conclusion) if rule=='information' else state.scope.accept_step(step,conclusion)
        if scope is None:return None
    if duplicate:return State(state.facts,state.steps+(step,),state.keys,state.descriptors,state.context_key,scope)
    return State(state.facts+(conclusion,),state.steps+(step,),state.keys|{k},
                 state.descriptors+(descriptor(conclusion),),state.context_key,scope)

def flatten(context,state):
    """Expand macro actions; preserve each exact arithmetic certificate.

    The final kernel independently replays logical and algebraic steps.
    Internal macro facts need not be visible as search-state facts.
    """
    if state.scope is not None:
        graph=state.scope.graph
        if graph.context.to_data()!=context.to_data():raise ValueError('wrong scoped context')
        facts=O.replay(context,tuple(graph.steps));mapping=dict(enumerate(state.scope.refs))
        if len(mapping)!=len(state.facts) or any(not R.same(t,facts[mapping[i]]) for i,t in enumerate(state.facts)):raise ValueError('scoped proof disagrees with visible facts')
        return tuple(graph.steps),mapping
    n=len(context.assumptions); mapping={i:i for i in range(n)}; out=[]
    for index,st in enumerate(state.steps,n):
        if st.operation in ('shared','information','procedure'):
            program=O.Program.from_data(json.loads(st.arguments[0]))
            local=O.FactContext(tuple(state.facts[i] for i in st.premises),context.numeric_symbols)
            if program.obligation.to_data()!=local.to_data() or not R.same(program.run(),state.facts[index]):raise ValueError('shared proof failed replay')
            refs=[mapping[i] for i in st.premises]
            for step in program.steps:
                out.append(O.Step(step.operation,refs[step.source] if step.source is not None else None,step.arguments,tuple(refs[i] for i in step.premises)))
                refs.append(n+len(out)-1)
            mapping[index]=refs[program.result];continue
        elif st.operation!='macro':
            out.append(O.Step(st.operation,mapping[st.source] if st.source is not None else None,st.arguments,tuple(mapping[i] for i in st.premises)))
        else:
            macro=M.core_from_json(st.arguments[0])
            refs=[mapping[i] for i in st.premises]
            _,local,_=macro.expand(tuple(state.facts[i] for i in st.premises))
            for step in local:
                out.append(O.Step(step.operation,refs[step.source],step.arguments,tuple(refs[i] for i in step.premises)))
                refs.append(n+len(out)-1)
        mapping[index]=n+len(out)-1
    facts=O.replay(context,out)
    if any(not R.same(t,facts[mapping[i]]) for i,t in enumerate(state.facts)):
        raise ValueError('expanded proof disagrees with search facts')
    return tuple(out),mapping

def replay_path(context,path,grammar,max_nodes=256):
    st=initial(context,grammar)
    for a in path:
        st=apply_action(st,a,grammar,max_nodes)
        if st is None: raise ValueError('redundant action in canonical program')
    flatten(context,st)
    return st

def _program(context,state,index):
    """Extract the relevant primitive dependency DAG of the selected fact."""
    raw,mapping=flatten(context,state)
    if state.scope is not None and state.scope.retain_proofs:
        from . import proofopt as P
        report=P.optimize(P.archive(context,raw),(state.facts[index],),'steps')
        if report['bundle'] is not None:
            candidate=P.programs(report['bundle'])[0]
            baseline=G.slice_program(context,raw,mapping[index])
            # A truncated archive frontier cannot worsen the existing proof.
            return candidate if len(candidate.steps)<=len(baseline.steps) else baseline
    index=mapping[index]
    todo=[index]; needed=set(); n=len(context.assumptions)
    while todo:
        i=todo.pop()
        if i<n or i in needed: continue
        needed.add(i); todo.extend(raw[i-n].premises)
    mapping={i:i for i in range(n)}; steps=[]
    for i in sorted(needed):
        st=raw[i-n]; mapping[i]=n+len(steps)
        steps.append(O.Step(st.operation,mapping[st.source] if st.source is not None else None,st.arguments,tuple(mapping[p] for p in st.premises)))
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
def _context(data): return O.context_from_data(json.loads(data))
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
    # Retained graph/provenance can differ across equal structural fact sets.
    # No quotient in incremental mode until equivalence of future actions is established.
    return S.DependentPaths(initial(context,grammar),successors,max_depth,max_states,state_key=(lambda s:s.scope.operational_key()) if grammar.optimize_proofs else None if grammar.incremental else lambda s:s.keys)

def proof_return(goal_data,environment_data,item):
    # This is a declared predicate on a typed path state, not a callback
    # supplied by a problem encoding. Final certificates are replayed again.
    goal=_goal(goal_data); env=_env(environment_data)
    return result_for(goal,item[1],env) is not None

def goal_grammar(goal,grammar):
    if grammar.planning:
        targets=list(grammar.plan_requests)
        if goal.kind=='fact':
            candidates=(goal.target,)
        else:
            ctx=goal.context;elem=T.var(ctx.element);candidates=[]
            if goal.target is not None:candidates.append(elem<=goal.target)
            # Bound-specific requests extracted from the original universal
            # syntax. No arbitrary constants or semantic implications guessed.
            for u in T.walk(ctx.body):
                if u.op=='forall' and R.same(u.args[1],T.var(ctx.set_name)):
                    body=T.substitute(u.args[2],u.args[0].args[0],elem)
                    for t in T.walk(body):
                        if O.unary(t,ctx):candidates.append(t)
        for t in candidates:
            if len(targets)<16 and all(not R.same(t,v) for v in targets):targets.append(t)
        grammar=replace(grammar,plan_requests=tuple(targets))
    if grammar.information and goal.kind=='fact':
        try:E.comparison(goal.target)
        except ValueError:return grammar
        if all(not R.same(t,goal.target) for t in grammar.requests):
            return replace(grammar,requests=grammar.requests+(goal.target,))
    return grammar

def query(goal,env,grammar=Grammar(),max_depth=8,max_states=4096):
    """Portable ordinary exists term: is there a legal program meeting Q?"""
    # A fact goal is purely symbolic. For a bound, only exact numeric
    # dependencies can be used. Non-numeric data remains unsupported.
    grammar=goal_grammar(goal,grammar)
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
    grammar=goal_grammar(goal,grammar)
    q=query(goal,env,grammar,max_depth,max_states)
    domain=None
    def configure(s):
        nonlocal domain
        domain=s
        if seconds is not None: s.deadline=time.monotonic()+max(0,seconds)
    try:
        answer=witness_term(q,{},configure)
    except S.SearchIncomplete as e:
        return SynthesisResult('budget_exhausted',q,dict(domain.stats) if domain is not None else {},None,None,None,str(e))
    if not answer['value']:
        return SynthesisResult('no_program_within_depth',q,dict(domain.stats),None,None,None)
    path,state=answer['witness']
    state=replay_path(goal.context,path,grammar)
    found=result_for(goal,state,env)
    stats=dict(domain.stats)
    if state.scope is not None:stats['scope']=state.scope.metrics()
    if found is None: raise ValueError('witness failed independent return test')
    if goal.kind=='fact':
        program=_program(goal.context,state,found)
        if not R.same(program.run(),goal.target): raise ValueError('fact program failed replay')
        return SynthesisResult('proved_fact',q,stats,path,program,None)
    limit,i,(e,w)=found
    program=_program(goal.context,state,i)
    cert=O.BoundCertificate(program,e,limit,w)
    if not cert.verify(goal.context,env): raise ValueError('bound certificate failed replay')
    return SynthesisResult('proved_bound',q,stats,path,program,cert)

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
            st=replay_path(goal.context,self.path,goal_grammar(goal,self.grammar))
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
    """Re-apply synthesis to membership and arithmetic premise obligations.

    Extract concrete derived prerequisites from the program's own operations,
    then pose each as an ordinary fact goal.
    """
    if result.program is None: return []
    program=result.program; context=program.obligation
    facts=O.replay(context,program.steps)
    n=len(context.assumptions); found=set(); rows=[]
    for step in program.steps:
        if step.operation=='instantiate_one': indices=(step.premises[1],)
        elif step.operation in ('algebra','algebra_typed','equation','rewrite'): indices=step.premises
        else: continue
        for premise in indices:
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
    if goal.kind=='fact' and grammar.information:
        local=O.FactContext(goal.context.assumptions,goal.context.numeric_symbols)
        try:
            i=I.InformationIndex(local,grammar.lemmas,grammar.rewrites,(goal.target,),grammar.rewrite_mode)
            report['information_requirements']=i.requirements(goal.target)
            report['information_stats']=i.stats()
        except S.SearchIncomplete as e:report['information_requirements_status']='budget_exhausted';report['information_reason']=str(e)
    if goal.kind=='upper_bound' and goal.target is not None:
        status,model=O.countermodel(goal.context,env,goal.target,horizon)
        report['countermodel_probe']=dict(status=status,model=model.to_data() if model else None)
        if model is not None and model.verify(goal.context,env): report['status']='refuted_target'
    return report

def configured_grammar():
    """Explicit optional process-local catalog, inherited by worker processes."""
    import os
    path=os.environ.get('PSOLVE_GUIDED_GRAMMAR')
    if path:
        with open(path,encoding='utf-8') as f:g=Grammar.from_data(json.load(f))
        if not g.action_guidance:raise ValueError('guided grammar file requires profile')
        return g
    path=os.environ.get('PSOLVE_ADAPTIVE_GRAMMAR')
    if path:
        with open(path,encoding='utf-8') as f:g=Grammar.from_data(json.load(f))
        if not g.adaptive_policy:raise ValueError('adaptive grammar file requires policy')
        return g
    path=os.environ.get('PSOLVE_SYMBOLIC_LIBRARY')
    macros=(); lemmas=()
    if path:
        with open(path,encoding='utf-8') as f: macros=M.MacroLibrary.from_data(json.load(f)).macros
    path=os.environ.get('PSOLVE_LEMMA_LIBRARY')
    if path:
        with open(path,encoding='utf-8') as f: lemmas=L.Library.from_data(json.load(f)).lemmas
    rewrites=()
    path=os.environ.get('PSOLVE_REWRITE_LIBRARY')
    if path:
        with open(path,encoding='utf-8') as f: rewrites=E.Library.from_data(json.load(f)).schemes
    procedures=()
    path=os.environ.get('PSOLVE_PROCEDURE_LIBRARY')
    if path:
        with open(path,encoding='utf-8') as f: procedures=V.Library.from_data(json.load(f)).procedures
    definitions=()
    path=os.environ.get('PSOLVE_DEFINITION_LIBRARY')
    if path:
        with open(path,encoding='utf-8') as f: definitions=D.Library.from_data(json.load(f)).definitions
    return Grammar(macros=macros,lemmas=lemmas,rewrites=rewrites,procedures=procedures,definitions=definitions,planning=os.environ.get('PSOLVE_BACKWARD_PLANNING')=='1' or os.environ.get('PSOLVE_AGENDA_PLANNING')=='1',agenda=os.environ.get('PSOLVE_AGENDA_PLANNING')=='1',context_dispatch=os.environ.get('PSOLVE_AGENDA_PLANNING')=='1' and os.environ.get('PSOLVE_CONTEXT_DISPATCH')=='1',shared=os.environ.get('PSOLVE_SHARED_REPRESENTATIONS')=='1',information=os.environ.get('PSOLVE_SHARED_INFORMATION')=='1' or os.environ.get('PSOLVE_INCREMENTAL_INFORMATION')=='1' or os.environ.get('PSOLVE_PROOF_OPTIMIZATION')=='1',incremental=os.environ.get('PSOLVE_INCREMENTAL_INFORMATION')=='1' or os.environ.get('PSOLVE_PROOF_OPTIMIZATION')=='1',optimize_proofs=os.environ.get('PSOLVE_PROOF_OPTIMIZATION')=='1')

class ProcedureSession:
    """Within one obligation, reuse with fresh verification on every call.

    An explicit LearningCatalog may collect successful expanded programs
    across sessions. Configured libraries are optional. Neither affects
    the trusted primitive checker.
    """
    def __init__(self,context,grammar=None,catalog=None):
        self.context=context
        self.catalog=catalog
        if grammar is None:
            grammar=Grammar(macros=catalog.active.macros) if catalog is not None else configured_grammar()
        self.grammar=grammar
        self.templates=[]
        self.attempted=set()
    def solve(self,env,deadline=None):
        goal=Goal(self.context)
        for template,identity in self.templates:
            cert=template.instantiate(goal,env)
            if cert is not None:
                return cert,dict(status='reused_program',certificate=cert.to_data(),template_id=identity,macro_actions=sum(a[0].startswith('learned_') for a in template.path),procedure_actions=sum(a[0].startswith('procedure_') for a in template.path),definition_actions=sum(a[0].startswith('definition_') for a in template.path),plan_actions=sum(a[0]=='plan' for a in template.path),lemma_actions=sum(a[0].startswith('lemma_') for a in template.path),rewrite_actions=sum(a[0].startswith('rewrite_') or a[0]=='congruence' for a in template.path),shared_actions=sum(a[0]=='shared' for a in template.path),information_actions=sum(a[0]=='information' for a in template.path),incremental=template.grammar.incremental,optimize_proofs=template.grammar.optimize_proofs)
        key=tuple(sorted((n,v) for n,v in env.items() if type(v) in (int,Fraction)))
        if key in self.attempted:
            return None,dict(status='previous_synthesis_open',certificate=None)
        if len(self.attempted)>=4:
            return None,dict(status='session_synthesis_budget',certificate=None)
        self.attempted.add(key)
        seconds=.25 if deadline is None else max(0,min(.25,deadline-time.time()))
        grammar=self.grammar
        # The opt-in alternative-proof mode retains more evidence and needs
        # more of the existing per-session allowance. Keep the same total
        # nominal budget, reserving 20% (instead of 50%) for primitive retry.
        fraction=.8 if grammar.optimize_proofs else .5 if grammar.macros or grammar.lemmas or grammar.rewrites or grammar.shared or grammar.information or grammar.procedures or grammar.definitions or grammar.planning else 1
        result=synthesize(goal,env,grammar,max_depth=8,max_states=4096,seconds=seconds*fraction)
        learned_attempt=None
        if result.certificate is None and (grammar.macros or grammar.lemmas or grammar.rewrites or grammar.shared or grammar.information or grammar.procedures or grammar.definitions or grammar.planning):
            # A library may increase branching. Retry the original primitive
            # V118 search before the enclosing reducer's V117 fallback.
            learned_attempt=result.to_data()
            grammar=Grammar()
            result=synthesize(goal,env,grammar,max_depth=8,max_states=4096,seconds=seconds*(1-fraction))
        data=result.to_data()
        data['plan_actions']=sum(a[0]=='plan' for a in (result.path or ()))
        data['definition_actions']=sum(a[0].startswith('definition_') for a in (result.path or ()))
        data['procedure_actions']=sum(a[0].startswith('procedure_') for a in (result.path or ()))
        data['macro_actions']=sum(a[0].startswith('learned_') for a in (result.path or ()))
        data['lemma_actions']=sum(a[0].startswith('lemma_') for a in (result.path or ()))
        data['rewrite_actions']=sum(a[0].startswith('rewrite_') or a[0]=='congruence' for a in (result.path or ()))
        data['shared_actions']=sum(a[0]=='shared' for a in (result.path or ()))
        data['information_actions']=sum(a[0]=='information' for a in (result.path or ()))
        data['incremental']=grammar.incremental
        data['optimize_proofs']=grammar.optimize_proofs
        if learned_attempt is not None: data['learned_attempt']=learned_attempt
        if result.certificate is not None and len(self.templates)<16:
            from hashlib import sha256
            template=ProgramTemplate(result.path,grammar)
            definition=template.to_data()
            identity=sha256(M.canonical(definition).encode()).hexdigest()[:16]
            self.templates.append((template,identity))
            data['template_id']=identity
            data['template']=definition
            if self.catalog is not None: self.catalog.observe(result.program)
        return result.certificate,data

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
