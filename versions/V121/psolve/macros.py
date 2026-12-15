"""V119: mine, name, certify and promote composite proof actions.

A learned action is a primitive register program, not a new logical axiom.
The external fact registers are its inferred inputs; the last conclusion is
its return. Static operand requirements and a residual exact legality check
produce its own ordinary applicability query. Every use expands to primitives.
"""
from dataclasses import dataclass
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
import json
from . import terms as T, reasoning as R, obligations as O, spaces as S

def canonical(x): return json.dumps(x,sort_keys=True,separators=(',',':'))

_TAG={'conjunct':'and','unname':'named','instantiate_one':'forall'}
_TYPE={'and':'Conjunction','named':'NamedStatement','forall':'UniversalStatement','member':'MembershipStatement'}

def primitive(facts,rule,i,j,max_nodes=256):
    """Shared exact primitive execution, with explicit earlier fact premises."""
    if rule not in O.RULES or type(i) is not int or type(j) is not int or not 0<=i<len(facts):
        raise ValueError('invalid primitive instruction')
    source=facts[i]
    if rule=='instantiate_one':
        if not 0<=j<len(facts) or facts[j].op!='member': raise ValueError('missing member fact')
        args=(facts[j].args[0],); premises=(i,j)
    elif rule=='conjunct':
        args=(j,); premises=(i,)
    elif rule=='unname':
        if j!=0: raise ValueError('unused operand')
        args=(); premises=(i,)
    proof=R.apply(rule,source,*args)
    if len(proof.premises)!=len(premises) or any(not R.same(p,facts[k]) for p,k in zip(proof.premises,premises)):
        raise ValueError('unsupported primitive premise')
    if sum(1 for _ in T.walk(proof.conclusion))>max_nodes:
        raise S.SearchIncomplete('derived term node budget')
    return proof.conclusion,O.Step(rule,i,args,premises)

@dataclass(frozen=True,eq=False)
class Macro:
    arity:int
    code:tuple
    def __post_init__(self):
        if type(self.arity) is not int or not 1<=self.arity<=4 or type(self.code) is not tuple or not 2<=len(self.code)<=8:
            raise ValueError('unsupported macro size')
        used=set(); parents=[]
        for k,inst in enumerate(self.code):
            if type(inst) is not tuple or len(inst)!=3: raise ValueError('malformed macro instruction')
            op,i,j=inst
            if op not in O.RULES or type(i) is not int or type(j) is not int or not 0<=i<self.arity+k:
                raise ValueError('unsafe macro instruction')
            refs=(i,j) if op=='instantiate_one' else (i,)
            if op=='instantiate_one' and not 0<=j<self.arity+k: raise ValueError('macro forward premise')
            if op=='conjunct' and j not in (0,1): raise ValueError('bad projection')
            if op=='unname' and j!=0: raise ValueError('bad name operand')
            used.update(v for v in refs if v<self.arity); parents.append(refs)
        if used!=set(range(self.arity)): raise ValueError('unused macro input')
        todo=[self.arity+len(self.code)-1]; seen=set()
        while todo:
            i=todo.pop()
            if i in seen or i<self.arity: continue
            seen.add(i); todo.extend(parents[i-self.arity])
        if len(seen)!=len(self.code): raise ValueError('disconnected macro code')
        self.guards() # reject inconsistent static types

    def core(self):
        return dict(arity=self.arity,code=R.encode(self.code))
    @property
    def name(self):
        return 'learned_'+sha256(canonical(self.core()).encode()).hexdigest()[:16]

    def guards(self):
        tags={}; pairs=set()
        def require(i,tag):
            if i>=self.arity:return
            if i in tags and tags[i]!=tag: raise ValueError('incompatible input types')
            tags[i]=tag
        for op,i,j in self.code:
            require(i,_TAG[op])
            if op=='instantiate_one':
                require(j,'member')
                if i<self.arity and j<self.arity: pairs.add((i,j))
        return tuple(sorted(tags.items())),tuple(sorted(pairs))

    @property
    def input_types(self):
        tags,_=self.guards()
        return tuple(_TYPE[dict(tags)[i]] for i in range(self.arity))

    def applicability(self,exact=True):
        p=T.var('operands'); d=T.param('descriptors'); raw=T.param('fact_keys')
        inds=T.integers(0,T.card(d)-1)
        tags,pairs=self.guards()
        # Inferred type requirements constrain each input domain before taking
        # their product. Expose the static-only approximation for ablation.
        slot=T.var('_slot')
        domains=tuple(T.setof(slot,inds,d[slot][0]==dict(tags)[i]) for i in range(self.arity))
        conditions=[d[p[i]][1]==d[p[j]][1] for i,j in pairs]
        # Internal intermediate shapes and substituted domains must be checked
        # too. This exact residual contract is generated from the code.
        residual=T.Node('macro_legal',T.wrap(canonical(self.core())),raw,p)
        return T.setof(p,T.tuples(*domains),T.And(*(conditions+[residual] if exact else conditions+[T.wrap(True)])))

    def to_data(self):
        tags,pairs=self.guards()
        return dict(name=self.name,core=self.core(),input_types=list(self.input_types),
                    output_type='Statement',tag_requirements=[list(x) for x in tags],
                    domain_equalities=[list(x) for x in pairs],
                    return_condition='last primitive conclusion, with all premises linked',
                    applicability=R.encode(self.applicability()))

    @classmethod
    def from_core(cls,d):
        return cls(d['arity'],R.decode(d['code']))
    @classmethod
    def from_data(cls,d):
        m=cls.from_core(d['core'])
        if m.to_data()!=d: raise ValueError('macro declaration differs from its generated contract')
        return m

    def expand(self,inputs,max_nodes=256):
        """Return the concrete conclusion and local primitive proof trace."""
        if len(inputs)!=self.arity or any(not isinstance(t,T.Node) for t in inputs): raise ValueError('bad macro operands')
        facts=list(inputs); steps=[]
        for op,i,j in self.code:
            term,step=primitive(facts,op,i,j,max_nodes)
            facts.append(term); steps.append(step)
        return facts[-1],tuple(steps),tuple(facts)

@lru_cache(maxsize=512)
def core_from_json(data): return Macro.from_core(json.loads(data))
@lru_cache(maxsize=8192)
def fact_from_key(key): return R.decode(json.loads(key))
@lru_cache(maxsize=256)
def compiled_applicability(core):
    return T.fast(core_from_json(core).applicability())

def macro_legal(core,fact_keys,indices):
    """Residual exact legality, not a sample-based classifier."""
    try:
        m=core_from_json(core)
        if type(indices) is not tuple or len(indices)!=m.arity or any(type(i) is not int or not 0<=i<len(fact_keys) for i in indices):
            return False
        m.expand(tuple(fact_from_key(fact_keys[i]) for i in indices))
        return True
    except (ValueError,TypeError,IndexError,KeyError,AttributeError,ArithmeticError):
        return False

def choices(m,descriptors,fact_keys):
    # The product is only over the inferred typed slots. A resource miss
    # cannot be reported as no legal operation.
    from collections import Counter
    import math
    counts=Counter(d[0] for d in descriptors)
    tags,_=m.guards()
    if math.prod(counts[tag] for _,tag in tags)>16384:
        raise S.SearchIncomplete('macro input tuple budget')
    f=compiled_applicability(canonical(m.core()))
    return sorted(f({'descriptors':descriptors,'fact_keys':fact_keys}))

def mine(program,max_steps=5,max_candidates=128):
    """Enumerate connected dependency slices with one sink, then abstract inputs.

    This does not match a particular theorem pattern. Each boundary fact is
    replaced by an operand register; internal references and projection sides
    are retained exactly. Every training occurrence is replayed.
    """
    facts=O.replay(program.obligation,program.steps)
    n=len(program.obligation.assumptions)
    found={}
    for sink in range(n,n+len(program.steps)):
        todo=[frozenset((sink,))]; seen=set()
        while todo and len(found)<max_candidates:
            part=todo.pop()
            if part in seen:continue
            seen.add(part)
            if len(part)<max_steps:
                parents={i for j in part for i in program.steps[j-n].premises if i>=n and i not in part}
                todo.extend(part|{i} for i in sorted(parents))
            if len(part)<2 or any(program.steps[j-n].operation not in O.RULES for j in part):continue
            outside=[]
            for j in sorted(part):
                for i in program.steps[j-n].premises:
                    if i not in part and i not in outside: outside.append(i)
            if not 1<=len(outside)<=4:continue
            mapping={i:k for k,i in enumerate(outside)};code=[]
            for j in sorted(part):
                st=program.steps[j-n]
                operand=(mapping[st.premises[1]] if st.operation=='instantiate_one' else
                         st.arguments[0] if st.operation=='conjunct' else 0)
                code.append((st.operation,mapping[st.source],operand))
                mapping[j]=len(outside)+len(code)-1
            try:
                m=Macro(len(outside),tuple(code))
                result,_,_=m.expand(tuple(facts[i] for i in outside))
                if not R.same(result,facts[sink]): raise ValueError('abstraction did not replay')
                found.setdefault(m.name,(m,tuple(outside),tuple(sorted(part))))
            except ValueError:
                continue
    return tuple(found.values())

class Learner:
    """Accumulate distinct checked proof contexts, then select positive-cost macros."""
    def __init__(self):
        self.contexts=set()
        self.observations=defaultdict(dict)
        self.macros={}
    def observe(self,program):
        program.run() # never learn from failed proof objects
        context=canonical(program.obligation.to_data())
        if context in self.contexts:return 0
        self.contexts.add(context)
        occurrences=mine(program)
        for m,inputs,part in occurrences:
            self.macros[m.name]=m
            self.observations[m.name][context]=(inputs,part)
        return len(occurrences)
    def promote(self,limit=4):
        """Unit-call accounting, not wall-clock or universal complexity."""
        rows=[]
        for name,m in sorted(self.macros.items()):
            count=len(self.observations[name]); length=len(m.code)
            gain=count*(length-1)-length
            rows.append(dict(name=name,arity=m.arity,primitive_calls=length,contexts=count,net_call_saving=gain,
                             eligible=count>=2 and gain>0,
                             occurrences=[dict(context_sha256=sha256(context.encode()).hexdigest(),
                                               input_fact_indices=list(inputs),slice_fact_indices=list(part))
                                          for context,(inputs,part) in sorted(self.observations[name].items())]))
        remaining=[(r['net_call_saving'],r['primitive_calls'],-r['arity'],i) for i,r in enumerate(rows) if r['eligible']]
        selected=[]
        # The engine's own finite maximum selects candidate definitions.
        p=T.var('_definition')
        for _ in range(min(limit,len(remaining))):
            best=T.fast(T.maximum(p,T.wrap(tuple(remaining)),p))({})
            selected.append(self.macros[rows[best[3]]['name']])
            remaining.remove(best)
        return tuple(selected),dict(contexts=len(self.contexts),candidates=rows,selected=[m.to_data() for m in selected])

@dataclass(frozen=True,eq=False)
class MacroLibrary:
    macros:tuple
    def to_data(self):
        return dict(kind='verified_expansion_library',macros=[m.to_data() for m in self.macros])
    @classmethod
    def from_data(cls,d):
        if d['kind']!='verified_expansion_library':raise ValueError('unknown library')
        result=cls(tuple(Macro.from_data(m) for m in d['macros']))
        if len({m.name for m in result.macros})!=len(result.macros):raise ValueError('duplicate macro')
        return result


class LearningCatalog:
    """Explicit shared learning session across otherwise independent goals.

    Retain proof-derived definitions only, with evidence. A caller can export
    the current catalog or provide it to later ProcedureSessions. This state is
    local to the caller, not a hidden global learning side effect.
    """
    def __init__(self,limit=4):
        self.learner=Learner()
        self.limit=limit
        self.active=MacroLibrary(())
        self.last_report={}
    def observe(self,program):
        self.learner.observe(program)
        selected,self.last_report=self.learner.promote(self.limit)
        self.active=MacroLibrary(selected)
        return self.active
