"""V117: proof-space search in response to an explicit information obligation.

A fact is usable only if it was an assumption or is a replayed rule's conclusion
whose premises link to earlier facts. No existential witness is invented. The
sole extra assumption is that an arbitrary fresh element belongs to the set.
A finite search failure is a failure of this grammar, not a mathematical no.
"""
from dataclasses import dataclass
from collections import defaultdict, deque
from fractions import Fraction
import json, time
from . import reasoning as R, terms as T, spaces as S
from . import boundproof as B

def key(value):
    return json.dumps(R.encode(value), separators=(',', ':'), sort_keys=True)

def exact_environment(env, names):
    # Record only actual dependencies, and admit exact integer/rational values.
    values = []
    for n in sorted(names):
        v = env[n]
        if type(v) not in (int, Fraction):
            raise ValueError('non-exact numeric bound dependency')
        values.append((n,v))
    return tuple(values)

@dataclass(frozen=True, eq=False)
class UpperBoundObligation:
    """Given a subset of integers, bound every member satisfying the body."""
    set_name: str
    domain: T.Node
    body: T.Node
    element: str

    @classmethod
    def create(cls, set_name, domain, body):
        # Evaluation uses a flat namespace; do not mix parameter and binder names.
        p = {u.args[0] for t in (domain,body) for u in T.walk(t) if u.op == 'param'}
        v = {u.args[0] for t in (domain,body) for u in T.walk(t) if u.op == 'var'} | {set_name}
        if p & v: raise ValueError('mixed variable/parameter name')
        used = T.names(domain) | T.names(body) | {set_name}
        result = cls(set_name, domain, body, T.fresh_name(used, '_ob'))
        result.validate()
        return result

    def validate(self):
        if type(self.set_name) is not str or type(self.element) is not str:
            raise ValueError('invalid names')
        d = self.domain
        if d.op != 'dom_subsets' or d.args[0].op != 'dom_integers':
            raise ValueError('requires integer subset domain')
        if self.set_name in T.names(d): raise ValueError('self-dependent domain')
        if self.element in T.names(d) | T.names(self.body) | {self.set_name}:
            raise ValueError('element must be fresh')
        p = {u.args[0] for t in (d,self.body) for u in T.walk(t) if u.op == 'param'}
        v = {u.args[0] for t in (d,self.body) for u in T.walk(t) if u.op == 'var'} | {self.set_name}
        if p & v: raise ValueError('mixed variable/parameter name')
        # Replay is only for portable source fragments. No opaque callbacks.
        R.encode(self.body); R.encode(d)
        if any(u.op in ('forall','exists') and not T._finite_static(u.args[1])
               for u in T.walk(self.body)):
            raise ValueError('unbounded inner quantification')

    @property
    def assumptions(self):
        return (self.body, T.member(T.var(self.element), T.var(self.set_name)))

    @property
    def numeric_symbols(self):
        # The obligation itself declares an arbitrary member of an integer subset.
        # No numeric sort is inferred for unrelated parameters.
        return (('var',self.element),)

    def to_data(self):
        return dict(kind='integer_member_upper_bound', set_name=self.set_name,
                    domain=R.encode(self.domain), body=R.encode(self.body), element=self.element)

    @classmethod
    def from_data(cls, d):
        if d['kind'] != 'integer_member_upper_bound': raise ValueError('unknown obligation')
        o = cls(d['set_name'],R.decode(d['domain']),R.decode(d['body']),d['element'])
        o.validate()
        return o

@dataclass(frozen=True, eq=False)
class FactContext:
    """Conditional sequent with explicitly supplied symbolic premises.

    No numeric evaluator decides these assumptions. A proof only establishes
    a consequence under them, even for unbounded universal domains. Optional
    numeric_symbols declares free var/param atoms to range over exact rationals;
    arithmetic replay requires these sort assumptions explicitly.
    """
    premises: tuple
    # Explicit sort assumptions: named free atoms range over exact rationals.
    numeric_symbols: tuple=()

    @property
    def assumptions(self): return self.premises

    def validate(self):
        if type(self.premises) is not tuple:
            raise ValueError('premise tuple required')
        for t in self.premises:
            if not isinstance(t,T.Node) or t.op not in ('and','or','not','eq','ne','lt','le','forall','exists','member','named','const'):
                raise ValueError('requires statement premises')
            if t.op=='const' and type(t.args[0]) is not bool: raise ValueError('non-Boolean premise')
            R.encode(t)
        params={u.args[0] for t in self.premises for u in T.walk(t) if u.op=='param'}
        vs={u.args[0] for t in self.premises for u in T.walk(t) if u.op=='var'}
        if params & vs: raise ValueError('mixed variable/parameter name')
        if type(self.numeric_symbols) is not tuple or any(type(x) is not tuple or len(x)!=2 or x[0] not in ('var','param') or type(x[1]) is not str or not x[1] for x in self.numeric_symbols):
            raise ValueError('invalid exact-rational symbol declaration')
        if len(set(self.numeric_symbols))!=len(self.numeric_symbols): raise ValueError('duplicate sort declaration')
        declared_vars={n for op,n in self.numeric_symbols if op=='var'}
        declared_params={n for op,n in self.numeric_symbols if op=='param'}
        if (vs|declared_vars)&(params|declared_params): raise ValueError('mixed variable/parameter sort declaration')

    def to_data(self):
        data=dict(kind='fact_context',premises=R.encode(self.premises))
        if self.numeric_symbols: data['numeric_symbols']=R.encode(self.numeric_symbols)
        return data

    @classmethod
    def from_data(cls,d):
        if d['kind']!='fact_context': raise ValueError('not a fact context')
        c=cls(R.decode(d['premises']),R.decode(d['numeric_symbols']) if 'numeric_symbols' in d else ()); c.validate(); return c

def context_from_data(d):
    if d['kind']=='fact_context': return FactContext.from_data(d)
    return UpperBoundObligation.from_data(d)

@dataclass(frozen=True, eq=False)
class Step:
    """A reified rule application; premise indices are part of its proof."""
    operation: str
    source: int | None
    arguments: tuple
    premises: tuple

    def to_data(self):
        return dict(operation=self.operation, source=self.source,
                    arguments=R.encode(self.arguments), premises=list(self.premises))

    @classmethod
    def from_data(cls, d):
        return cls(d['operation'],d['source'],R.decode(d['arguments']),tuple(d['premises']))

# Only truth-preserving elimination rules. V116 'substitute' alone is NOT one.
RULES = frozenset(('conjunct','unname','instantiate_one'))

def checked_step(obligation,facts,step):
    """The existing kernel check, factored for append-only proof stores."""
    if step.operation in ('equation','rewrite','algebra_typed'):
        from .equivalence import checked_step as exact_step
        return exact_step(obligation,facts,step)
    if step.operation=='algebra':
        from .lemmas import checked_step as exact_step
        if type(step.source) is not int: raise ValueError('invalid source')
        return exact_step(facts,step,getattr(obligation,'numeric_symbols',()))
    if step.operation not in RULES or type(step.source) is not int or not 0 <= step.source < len(facts):
        raise ValueError('invalid proof step')
    proof = R.apply(step.operation, facts[step.source], *step.arguments)
    if len(proof.premises) != len(step.premises) or not step.premises or step.premises[0] != step.source:
        raise ValueError('missing premise')
    for term, i in zip(proof.premises, step.premises):
        if type(i) is not int or not 0 <= i < len(facts) or not R.same(term, facts[i]):
            raise ValueError('unsupported premise')
    return proof.conclusion

def replay(obligation, steps):
    obligation.validate()
    facts=list(obligation.assumptions)
    for step in steps:facts.append(checked_step(obligation,facts,step))
    return facts

@dataclass(frozen=True, eq=False)
class Program:
    obligation: UpperBoundObligation | FactContext
    steps: tuple
    result: int

    def to_data(self):
        return dict(obligation=self.obligation.to_data(), steps=[s.to_data() for s in self.steps], result=self.result)

    @classmethod
    def from_data(cls,d):
        return cls(context_from_data(d['obligation']),tuple(Step.from_data(s) for s in d['steps']),d['result'])

    def run(self):
        facts = replay(self.obligation, self.steps)
        if type(self.result) is not int or not 0 <= self.result < len(facts):
            raise ValueError('bad result index')
        return facts[self.result]

@dataclass(frozen=True, eq=False)
class BoundCertificate:
    """Conditional integer bound, with symbolic premise proof and exact inputs.

    The arithmetic witness contains the exact coefficients and rule. Replay
    reconstructs the selected predicate and checks the arithmetic witness.
    """
    program: Program
    environment: tuple
    limit: int
    arithmetic: B.ArithmeticWitness

    def to_data(self):
        return dict(kind='upper_bound_certificate',program=self.program.to_data(),
                    environment=R.encode(self.environment),limit=self.limit,arithmetic=self.arithmetic.to_data())

    @classmethod
    def from_data(cls,d):
        if d['kind'] != 'upper_bound_certificate': raise ValueError('bad certificate kind')
        return cls(Program.from_data(d['program']),R.decode(d['environment']),d['limit'],B.ArithmeticWitness.from_data(d['arithmetic']))

    def verify(self, expected_obligation=None, expected_env=None):
        try:
            o = self.program.obligation
            if not isinstance(o,UpperBoundObligation): return False
            if expected_obligation is not None and o.to_data() != expected_obligation.to_data(): return False
            if type(self.limit) is not int: return False
            term = self.program.run()
            if not unary(term,o): return False
            names = dependencies(term,o)
            env = dict(self.environment)
            if exact_environment(env,names) != self.environment: return False
            if expected_env is not None and exact_environment(expected_env,names) != self.environment: return False
            return self.arithmetic.limit==self.limit and self.arithmetic.verify(term,o.element,env)
        except (ValueError, TypeError, IndexError, KeyError, AttributeError, ArithmeticError):
            return False

def dependencies(term,o):
    return (T.free_vars(term) - {o.element}) | {u.args[0] for u in T.walk(term) if u.op == 'param'}

def unary(t,o):
    return o.element in T.free_vars(t) and o.set_name not in T.free_vars(t) and t.op in ('eq','lt','le','and')

class ProofSpace:
    """Fair, bounded forward chaining over facts, not a set-pattern template.

    Old and newly derived membership facts join with universal facts by exact
    structural domain equality. A queue makes each eligible pair available
    regardless of which premise was found first. Limits are resource limits.
    """
    def __init__(self, obligation, max_facts=512, max_actions=4096, max_nodes=256, deadline=None, enabled=RULES, blocked=()):
        obligation.validate()
        self.obligation = obligation
        self.enabled = frozenset(enabled)
        if not self.enabled <= RULES: raise ValueError('unknown enabled rules')
        blocked_keys = {key(t) for t in blocked}
        self.facts = list(obligation.assumptions)
        if any(key(t) in blocked_keys for t in self.facts):
            raise ValueError('blocking a context assumption is not supported')
        self.steps = []
        self.actions = 0
        self.status = 'saturated_in_grammar'
        self.skipped = 0
        seen = {key(f):i for i,f in enumerate(self.facts)}
        members, universals = defaultdict(list), defaultdict(list)
        q = deque(range(len(self.facts)))

        def add(op, src, args, premises):
            if op not in self.enabled: return
            if self.actions >= max_actions or len(self.facts) >= max_facts:
                self.status = 'budget_exhausted'; return
            if deadline is not None and time.time() > deadline:
                self.status = 'budget_exhausted'; return
            self.actions += 1
            d = R.apply(op,self.facts[src],*args)
            if len(d.premises) != len(premises) or any(not R.same(p,self.facts[i]) for p,i in zip(d.premises,premises)):
                raise ValueError('invalid generated premise')
            if sum(1 for _ in T.walk(d.conclusion)) > max_nodes:
                self.skipped += 1
                return
            k = key(d.conclusion)
            if k in seen or k in blocked_keys: return
            i = len(self.facts); seen[k] = i
            self.facts.append(d.conclusion)
            self.steps.append(Step(op,src,args,premises))
            q.append(i)

        def instantiate(u,m):
            add('instantiate_one',u,(self.facts[m].args[0],),(u,m))

        while q and self.status != 'budget_exhausted':
            if deadline is not None and time.time() > deadline:
                self.status = 'budget_exhausted'; break
            i = q.popleft(); f = self.facts[i]
            if f.op == 'and':
                for j in (0,1): add('conjunct',i,(j,),(i,))
            elif f.op == 'named':
                add('unname',i,(),(i,))
            elif f.op == 'forall':
                k = key(f.args[1]); universals[k].append(i)
                for m in members[k]:
                    instantiate(i,m)
                    if self.status == 'budget_exhausted': break
            elif f.op == 'member':
                k = key(f.args[1]); members[k].append(i)
                for u in universals[k]:
                    instantiate(u,i)
                    if self.status == 'budget_exhausted': break
        self.blocked_universals = sum(len(us) for k,us in universals.items() if not members[k])
        if self.skipped and self.status == 'saturated_in_grammar':
            self.status = 'budget_exhausted'

    def program(self,i):
        """Extract just the dependency DAG of a fact; no irrelevant proof search."""
        n = len(self.obligation.assumptions)
        todo = [i]; needed = set()
        while todo:
            j = todo.pop()
            if j < n or j in needed: continue
            needed.add(j); todo.extend(self.steps[j-n].premises)
        mapping = {j:j for j in range(n)}; steps = []
        for j in sorted(needed):
            st = self.steps[j-n]
            mapping[j] = n+len(steps)
            steps.append(Step(st.operation,mapping[st.source],st.arguments,tuple(mapping[p] for p in st.premises)))
        return Program(self.obligation,tuple(steps),mapping[i])

    def solve(self, env, deadline=None):
        """Seek a finite bound for these parameters, or explicitly remain open.

        The candidates are now solver objects: the existing term evaluator
        chooses a minimum (bound, proof length, index) from the checked rows.
        """
        certificates, rows = [], []
        rejected = 0
        for i,t in enumerate(self.facts):
            if deadline is not None and time.time() > deadline:
                return SearchResult('budget_exhausted',None,len(self.facts),self.actions,rejected,len(rows),self.blocked_universals)
            if not unary(t,self.obligation): continue
            try:
                e = exact_environment(env,dependencies(t,self.obligation))
                arith = [w for w in B.witnesses(t,self.obligation.element,dict(e))
                         if w.verify(t,self.obligation.element,dict(e))]
                if not arith:
                    rejected += 1; continue
                w = min(arith,key=lambda a:a.limit)
                c = BoundCertificate(self.program(i),e,w.limit,w)
                if not c.verify(self.obligation,env):
                    rejected += 1; continue
                rows.append((w.limit,len(c.program.steps),len(certificates)))
                certificates.append(c)
            except (ValueError, TypeError, IndexError, KeyError, AttributeError, ArithmeticError):
                rejected += 1
        if not rows:
            return SearchResult('budget_exhausted' if self.status == 'budget_exhausted' else 'open_in_grammar',
                                None,len(self.facts),self.actions,rejected,0,self.blocked_universals)
        # This is an ordinary finite minimum problem over data produced by
        # the proof search; no named problem or preferred mapping is encoded.
        row = T.var('_candidate')
        problem = T.minimum(row,T.wrap(tuple(rows)),row)
        selected = T.fast(problem)({})
        return SearchResult('proved_bound',certificates[selected[2]],len(self.facts),self.actions,rejected,len(rows),self.blocked_universals)

@dataclass(frozen=True)
class SearchResult:
    status: str
    certificate: BoundCertificate | None
    facts: int
    actions: int
    rejected: int
    candidates: int
    blocked_universals: int

    def to_data(self):
        return dict(status=self.status, facts=self.facts, actions=self.actions,
                    rejected=self.rejected, candidates=self.candidates, blocked_universals=self.blocked_universals,
                    certificate=None if self.certificate is None else self.certificate.to_data())

@dataclass(frozen=True, eq=False)
class Countermodel:
    """Concrete refutation of a proposed bound, not of the original problem."""
    obligation: UpperBoundObligation
    environment: tuple
    proposed_limit: int
    set_value: frozenset
    member: int

    def to_data(self):
        return dict(obligation=self.obligation.to_data(),environment=R.encode(self.environment),
                    proposed_limit=self.proposed_limit,set_value=R.encode(self.set_value),member=self.member)

    @classmethod
    def from_data(cls,d):
        return cls(UpperBoundObligation.from_data(d['obligation']),R.decode(d['environment']),
                   d['proposed_limit'],R.decode(d['set_value']),d['member'])

    def verify(self, expected_obligation=None, expected_env=None):
        try:
            o = self.obligation
            o.validate()
            if expected_obligation is not None and o.to_data() != expected_obligation.to_data(): return False
            if type(self.member) is not int or type(self.proposed_limit) is not int: return False
            if type(self.set_value) is not frozenset or any(type(x) is not int for x in self.set_value): return False
            names = context_dependencies(o)
            env = dict(self.environment)
            if exact_environment(env,names) != self.environment: return False
            if expected_env is not None and exact_environment(expected_env,names) != self.environment: return False
            d = T.evaluate(o.domain,env)
            if not isinstance(d,(S.IntSubsets,S.Subsets)): return False
            if not domain_contains(d,self.set_value): return False
            return (self.member in self.set_value and self.member > self.proposed_limit and
                    bool(T.evaluate(o.body,dict(env,**{o.set_name:self.set_value}))))
        except (ValueError, TypeError, IndexError, KeyError, AttributeError, ArithmeticError):
            return False

def context_dependencies(o):
    terms = (o.domain,o.body)
    return (set().union(*(T.free_vars(t) for t in terms)) - {o.set_name}) | {
        u.args[0] for t in terms for u in T.walk(t) if u.op == 'param'}

def domain_contains(d,values):
    if d.k is not None and len(values) != d.k: return False
    if isinstance(d,S.IntSubsets):
        return all((d.ints.lo is None or d.ints.lo <= v) and
                   (d.ints.hi is None or v <= d.ints.hi) for v in values)
    return all(v in d.ground for v in values)

def countermodel(obligation,env,proposed_limit,horizon,max_sets=20000):
    """Ask the ordinary evaluator for a refuting set in a finite region.

    An absent countermodel has no force outside this searched region. Search
    budget and grammar saturation are not proofs of the original obligation.
    """
    import math
    o = obligation
    o.validate()
    if type(proposed_limit) is not int or type(horizon) is not int:
        raise ValueError('integer claim and horizon required')
    try:
        e = exact_environment(env,context_dependencies(o))
        d = T.evaluate(o.domain,dict(e))
        if not isinstance(d,S.IntSubsets) or type(d.ints.lo) is not int or type(d.k) is not int or d.k < 0:
            return 'unsupported_domain',None
        lo,k = d.ints.lo,d.k
        hi = min(horizon,d.ints.hi) if d.ints.hi is not None else horizon
        size = max(0,hi-lo+1)
        if k > size: return 'not_found_in_region',None
        if size > max_sets or math.comb(size,k) > max_sets:
            return 'budget_exhausted',None
        setvar = T.var(o.set_name); member = T.var(o.element)
        domain = T.subsets(T.integers(lo,hi),k)
        query = T.setof(setvar,domain,o.body & T.exists(member,setvar,member>proposed_limit))
        witnesses = T.fast(query)(dict(e))
        if not witnesses: return 'not_found_in_region',None
        value = min(witnesses,key=lambda s:tuple(sorted(s)))
        model = Countermodel(o,e,proposed_limit,value,max(value))
        if not model.verify(o,env): raise ValueError('countermodel did not replay')
        return 'countermodel_found',model
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,ArithmeticError):
        return 'unsupported_domain',None

def necessity_audit(obligation,env,target=None,**limits):
    """Ablate rules and discovered membership facts; ask the same obligation.

    A failure in a saturated restricted grammar is relative necessity only:
    the removed rule or fact is required *by this grammar for this target*.
    A resource-limited failure is unknown. A recovered certificate is a
    constructive counterexample to necessity of the removed ingredient.
    """
    space = ProofSpace(obligation,**limits)
    base = space.solve(env)
    if not base.certificate: return dict(status='no_baseline_proof',baseline=base.to_data(),ablations=[])
    target = base.certificate.limit if target is None else target
    if base.certificate.limit > target:
        return dict(status='no_baseline_proof_at_target',baseline=base.to_data(),ablations=[])
    rows=[]
    def compare(label,space):
        r=space.solve(env)
        if r.certificate and r.certificate.limit <= target:
            status='not_necessary_in_grammar'
        elif space.status=='saturated_in_grammar' and r.status!='budget_exhausted':
            status='necessary_in_grammar'
        else:
            status='unknown'
        rows.append(dict(ingredient=label,classification=status,result=r.to_data()))
    for rule in sorted(RULES):
        compare(dict(rule=rule),ProofSpace(obligation,enabled=RULES-{rule},**limits))
    # Only facts on the chosen proof are candidates for this ablation.
    # Do not use arbitrary input facts as if they were unproved discoveries.
    facts = replay(obligation,base.certificate.program.steps)
    for fact in facts[len(obligation.assumptions):]:
        if fact.op=='member':
            compare(dict(fact=R.encode(fact),display=T.show(fact)),ProofSpace(obligation,blocked=(fact,),**limits))
    return dict(status='audited',target=target,baseline=base.to_data(),ablations=rows)
