"""V126: transportable, composable register procedures derived from verified DAGs.

Definitions are untrusted executable proof constructors. All concrete calls
produce only existing primitive kernel steps; numeric schemas are also checked
abstractly. No new logical rule or assumption is introduced.
"""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
from collections import defaultdict
import json, math
from . import terms as T, reasoning as R, obligations as O, macros as M, lemmas as L, equivalence as E, egraph as G, spaces as S

canonical=L.canonical
MAX_INPUTS=8
MAX_STEPS=32
MAX_RESULTS=8
MAX_BINDINGS=16384
OPS=frozenset((*O.RULES,'algebra','equation','rewrite','explicit_rewrite'))
ERRORS=(ValueError,TypeError,IndexError,KeyError,AttributeError,ArithmeticError)

def index(i,n):return type(i) is int and 0<=i<n

def _abstract(terms):
    """One joint substitution of numeric atoms, preserving literal coefficients.

    Only binder-free numeric expressions/comparisons reach here. Holes bind to
    exact polynomial terms; repeated atoms remain repeated bindings.
    """
    bindings={}
    def go(t):
        if t.op in ('var','param'):
            k=(t.op,t.args[0])
            if k not in bindings:
                if len(bindings)>=8:raise ValueError('numeric hole limit')
                bindings[k]=T.Node('hole',len(bindings))
            return bindings[k]
        if t.op not in ('const','add','sub','mul','neg','le','lt','eq'):
            raise ValueError('unsupported numeric procedure template')
        return T.Node(t.op,*(go(a) if isinstance(a,T.Node) else a for a in t.args))
    return tuple(go(t) for t in terms)

def _schema(ps,out,cert,kind):
    terms=_abstract((*ps,out,*cert.multipliers));n=len(ps);p,q,m=terms[:n],terms[n],terms[n+1:]
    c=L.Certificate(m,cert.slack) if kind=='algebra' else E.Certificate(m)
    return canonical(dict(premises=R.encode(p),result=R.encode(q),certificate=c.to_data()))

@lru_cache(maxsize=512)
def _read_schema(kind,data):
    d=json.loads(data)
    ps,out=R.decode(d['premises']),R.decode(d['result'])
    c=(L.Certificate if kind=='algebra' else E.Certificate).from_data(d['certificate'])
    if type(ps) is not tuple or not c.verify(ps,out,True):raise ValueError('uncertified procedure schema')
    terms=(*ps,out,*c.multipliers)
    if any(u.op in ('var','param') for t in terms for u in T.walk(t)):raise ValueError('fixed numeric symbol')
    bound=set().union(*(L.hole_ids(t) for t in ps))
    if kind=='rewrite':bound|=L.hole_ids(out.args[0])
    if not set().union(*(L.hole_ids(t) for t in (out,*c.multipliers)))<=bound:raise ValueError('unbound numeric procedure hole')
    if canonical(dict(premises=R.encode(ps),result=R.encode(out),certificate=c.to_data()))!=data:raise ValueError('noncanonical schema')
    return ps,out,c

def _instantiate(kind,data,ps,before=None):
    patterns,out,c=_read_schema(kind,data); bindings={}
    if len(patterns)!=len(ps) or not all(L.match(p,a,bindings) for p,a in zip(patterns,ps)):raise ValueError('numeric premise pattern mismatch')
    if kind=='rewrite' and not L.match(out.args[0],before,bindings):raise ValueError('rewrite site mismatch')
    result=L.replace(out,bindings)
    m=tuple(L.replace(t,bindings) for t in c.multipliers)
    cert=L.Certificate(m,c.slack) if kind=='algebra' else E.Certificate(m)
    if not cert.verify(ps,result):raise ValueError('invalid instantiated certificate')
    return result,cert

@dataclass(frozen=True,eq=False)
class Procedure:
    arity:int
    # (operation, semantic premise register tuple, sort evidence registers, operand)
    code:tuple
    results:tuple
    def __post_init__(self):
        if type(self.arity) is not int or not 0<=self.arity<=MAX_INPUTS or type(self.code) is not tuple or len(self.code)>MAX_STEPS:raise ValueError('procedure size')
        if type(self.results) is not tuple or not 1<=len(self.results)<=MAX_RESULTS or any(not index(i,self.arity+len(self.code)) for i in self.results):raise ValueError('procedure results')
        for k,ins in enumerate(self.code):
            if type(ins) is not tuple or len(ins)!=4:raise ValueError('malformed procedure instruction')
            op,refs,guards,arg=ins
            if op not in OPS or type(refs) is not tuple or type(guards) is not tuple or any(not index(i,self.arity+k) for i in refs+guards):raise ValueError('unlinked procedure operand')
            if op in O.RULES:
                if guards or len(refs)!=(2 if op=='instantiate_one' else 1) or type(arg) is not int or arg not in ((0,1) if op=='conjunct' else (0,)):raise ValueError('invalid logical instruction')
            elif op in ('algebra','equation'):
                ps,_,_=_read_schema(op,arg)
                if len(ps)!=len(refs):raise ValueError('numeric instruction arity')
            else:
                if type(arg) is not tuple or len(arg)!=2 or type(arg[0]) is not tuple or not arg[0] or any(type(i) is not int or i<0 for i in arg[0]):raise ValueError('bad rewrite site')
                if op=='explicit_rewrite':
                    if len(refs)!=2 or type(arg[1]) is not int or arg[1] not in (0,1):raise ValueError('explicit rewrite direction')
                else:
                    ps,_,_=_read_schema(op,arg[1])
                    if len(refs)!=len(ps)+1:raise ValueError('rewrite arity')
        self.tags()

    def core(self):return dict(arity=self.arity,code=R.encode(self.code),results=R.encode(self.results))
    @property
    def name(self):return 'procedure_'+sha256(canonical(self.core()).encode()).hexdigest()[:20]
    @classmethod
    def from_core(cls,d):
        p=cls(d['arity'],R.decode(d['code']),R.decode(d['results']))
        if p.core()!=d:raise ValueError('noncanonical procedure')
        return p
    def tags(self):
        """Static necessary root tags inferred from direct consumers."""
        tags={}
        def req(i,ts):
            if i>=self.arity:return
            tags[i]=tags.get(i,set(ts))&set(ts)
            if not tags[i]:raise ValueError('inconsistent input requirements')
        for op,rs,gs,arg in self.code:
            for i in gs:req(i,('member',))
            if op in O.RULES:
                req(rs[0],(M._TAG[op],))
                if op=='instantiate_one':req(rs[1],('member',))
            elif op in ('algebra','equation'):
                ps,_,_=_read_schema(op,arg)
                for i,p in zip(rs,ps):req(i,(p.op,))
            else:
                req(rs[0],E.COMPARISONS)
                if op=='explicit_rewrite':req(rs[1],('eq',))
                else:
                    ps,_,_=_read_schema(op,arg[1])
                    for i,p in zip(rs[1:],ps):req(i,(p.op,))
        return tuple(tuple(sorted(tags.get(i,()))) for i in range(self.arity))
    def applicability(self):
        p=T.var('_binding')
        return T.setof(p,T.Node('dom_procedure_bindings',T.wrap(canonical(self.core())),T.param('context_data')),
                       T.Node('procedure_legal',T.wrap(canonical(self.core())),T.param('context_data'),p))
    def to_data(self):
        return dict(name=self.name,core=self.core(),input_tags=[list(t) for t in self.tags()],
                    applicability=R.encode(self.applicability()),return_condition='ordered primitive result registers')
    @classmethod
    def from_data(cls,d):
        p=cls.from_core(d['core'])
        if p.to_data()!=d:raise ValueError('procedure contract differs from definition')
        return p

    def expand(self,context,indices,max_nodes=256):
        """Run the procedure in a concrete context. Return full DAG and ordered result IDs."""
        context.validate()
        if type(indices) is not tuple or len(indices)!=self.arity or any(not index(i,len(context.assumptions)) for i in indices):raise ValueError('bad procedure binding')
        facts=list(context.assumptions); mapping=list(indices);steps=[]
        for op,refs,guards,arg in self.code:
            rs=tuple(mapping[i] for i in refs);gs=tuple(mapping[i] for i in guards)
            ps=tuple(facts[i] for i in rs)
            if op in O.RULES:
                _,st=M.primitive(facts,op,rs[0],rs[1] if op=='instantiate_one' else arg,max_nodes)
            elif op in ('algebra','equation'):
                result,cert=_instantiate(op,arg,ps)
                links=rs+gs
                if op=='algebra':
                    st=O.Step('algebra_typed' if gs else 'algebra',rs[0],
                              (result,canonical(cert.to_data()),len(rs)) if gs else (result,canonical(cert.to_data())),links)
                else:st=O.Step('equation',links[0] if links else None,(result,canonical(cert.to_data()),len(rs)),links)
            else:
                path,body=arg
                if op=='explicit_rewrite':
                    E.eqpoly(ps[1]);eq=ps[1].args[body]==ps[1].args[1-body];data=None
                else:
                    eq,cert=_instantiate('rewrite',body,ps[1:],E.at(ps[0],path));data=canonical(cert.to_data())
                st=O.Step('rewrite',rs[0],(path,eq,data,len(rs)-1),rs+gs)
            actual=O.checked_step(context,facts,st)
            if sum(1 for _ in T.walk(actual))>max_nodes:raise S.SearchIncomplete('procedure term node budget')
            mapping.append(len(facts));facts.append(actual);steps.append(st)
        return tuple(steps),tuple(mapping[i] for i in self.results),tuple(facts)
    def programs(self,context,indices,max_nodes=256):
        ss,results,_=self.expand(context,indices,max_nodes)
        return tuple(G.slice_program(context,ss,i) for i in results)
    def choices(self,context):
        return tuple(sorted(T.fast(self.applicability())({'context_data':canonical(context.to_data())})))

@lru_cache(maxsize=256)
def from_json(data):return Procedure.from_core(json.loads(data))
@lru_cache(maxsize=256)
def context_from_json(data):return O.context_from_data(json.loads(data))

def binding_space(data,context_data):
    p=from_json(data);c=context_from_json(context_data)
    slots=tuple(tuple(i for i,t in enumerate(c.assumptions) if not tags or t.op in tags) for tags in p.tags())
    if math.prod(map(len,slots))>MAX_BINDINGS:raise S.SearchIncomplete('procedure binding tuple budget')
    from itertools import product
    return tuple(product(*slots))

def procedure_legal(data,context_data,indices):
    try:from_json(data).expand(context_from_json(context_data),indices);return True
    except ERRORS:return False

def _instruction(st,facts,mapping):
    op=st.operation;rs=st.premises
    if op in O.RULES:
        return op,tuple(mapping[i] for i in rs),(),st.arguments[0] if op=='conjunct' else 0
    if op in ('algebra','algebra_typed','equation'):
        result,data=st.arguments[:2];n=len(rs) if op=='algebra' else st.arguments[2]
        kind='equation' if op=='equation' else 'algebra';ps=tuple(facts[i] for i in rs[:n])
        cert=(E.Certificate if kind=='equation' else L.Certificate).from_data(json.loads(data))
        return kind,tuple(mapping[i] for i in rs[:n]),tuple(mapping[i] for i in rs[n:]),_schema(ps,result,cert,kind)
    if op=='rewrite':
        path,eq,data,n=st.arguments
        a=rs[:n+1];gs=rs[n+1:];refs=tuple(mapping[i] for i in a);guards=tuple(mapping[i] for i in gs)
        if data is None:
            direction=0 if R.same(facts[a[1]],eq) else 1
            return 'explicit_rewrite',refs,guards,(path,direction)
        cert=E.Certificate.from_data(json.loads(data))
        return 'rewrite',refs,guards,(path,_schema(tuple(facts[i] for i in a[1:]),eq,cert,'rewrite'))
    raise ValueError('unsupported primitive procedure instruction')

def derive(context,steps,results):
    """Abstract union dependency slice, then replay the definition on its source."""
    facts=O.replay(context,steps);n=len(context.assumptions)
    if type(results) is not tuple or not results or any(not index(i,len(facts)) for i in results):raise ValueError('invalid derivation results')
    todo=list(results);used=set();roots=set()
    while todo:
        i=todo.pop()
        if i<n:roots.add(i);continue
        if i in used:continue
        used.add(i);todo.extend(steps[i-n].premises)
    inputs=tuple(sorted(roots));mapping={i:k for k,i in enumerate(inputs)};code=[]
    for i in sorted(used):
        code.append(_instruction(steps[i-n],facts,mapping));mapping[i]=len(inputs)+len(code)-1
    p=Procedure(len(inputs),tuple(code),tuple(mapping[i] for i in results))
    ss,out,ff=p.expand(context,inputs)
    if not all(R.same(ff[i],facts[j]) for i,j in zip(out,results)):raise ValueError('abstraction failed source replay')
    return p,inputs

def from_program(program):
    program.run();return derive(program.obligation,program.steps,(program.result,))
def from_bundle(bundle):
    from . import proofopt as P
    P.verify_bundle(bundle)
    return derive(O.context_from_data(bundle['context']),tuple(O.Step.from_data(s) for s in bundle['steps']),tuple(bundle['results']))

def compose(arity,calls,results):
    """Inline calls connected by virtual result registers. Each call contributes
    its ordered outputs, not its private internal registers."""
    if type(arity) is not int or not 0<=arity<=MAX_INPUTS:raise ValueError('composition arity')
    virtual=list(range(arity));code=[]
    for p,inputs in calls:
        if len(inputs)!=p.arity or any(not index(i,len(virtual)) for i in inputs):raise ValueError('invalid composition wire')
        m=[virtual[i] for i in inputs]
        for op,rs,gs,arg in p.code:
            code.append((op,tuple(m[i] for i in rs),tuple(m[i] for i in gs),arg));m.append(arity+len(code)-1)
        virtual.extend(m[i] for i in p.results)
        if len(code)>MAX_STEPS:raise ValueError('composition step limit')
    if any(not index(i,len(virtual)) for i in results):raise ValueError('bad composition result')
    return Procedure(arity,tuple(code),tuple(virtual[i] for i in results))

def cse(p):
    """Exact common instruction elimination, same actual parents/guards/schema."""
    mapping=list(range(p.arity));code=[];seen={}
    for op,rs,gs,arg in p.code:
        inst=op,tuple(mapping[i] for i in rs),tuple(mapping[i] for i in gs),arg
        if inst not in seen:
            seen[inst]=p.arity+len(code);code.append(inst)
        mapping.append(seen[inst])
    return Procedure(p.arity,tuple(code),tuple(mapping[i] for i in p.results))
def prune(p):
    """Remove dead instructions; preserves results on original legal bindings.
    Can broaden applicability by eliminating irrelevant failed checks."""
    todo=list(p.results);used=set()
    while todo:
        i=todo.pop()
        if i<p.arity or i in used:continue
        used.add(i);_,rs,gs,_=p.code[i-p.arity];todo.extend(rs+gs)
    mapping={i:i for i in range(p.arity)};code=[]
    for i in sorted(used):
        op,rs,gs,arg=p.code[i-p.arity]
        code.append((op,tuple(mapping[j] for j in rs),tuple(mapping[j] for j in gs),arg));mapping[i]=p.arity+len(code)-1
    return Procedure(p.arity,tuple(code),tuple(mapping[i] for i in p.results))

def optimization_rows(p):
    candidates=(p,cse(p),prune(p),prune(cse(p)),cse(prune(p)))
    return tuple(sorted({(len(q.code),canonical(q.core())) for q in candidates}))
def optimize(p):
    """Ordinary minimum + existential witness over structural alternatives."""
    from .evaluate import witness_term
    x=T.var('_procedure');d=T.wrap(optimization_rows(p));q=T.minimum(x,d,x[0]);score=T.fast(q)({})
    w=T.exists(x,d,x[0]==score);answer=witness_term(w,{})
    result=from_json(answer['witness'][1])
    return result,dict(source=p.to_data(),selected=result.to_data(),minimum=score,minimum_query=R.encode(q),witness_query=R.encode(w),witness=R.encode(answer['witness']))

@dataclass(frozen=True,eq=False)
class Library:
    procedures:tuple
    def __post_init__(self):
        if type(self.procedures) is not tuple or len(self.procedures)>16 or any(not isinstance(p,Procedure) for p in self.procedures) or len({p.name for p in self.procedures})!=len(self.procedures):raise ValueError('invalid procedure library')
    def to_data(self):return dict(kind='verified_expansion_procedures',procedures=[p.to_data() for p in self.procedures])
    @classmethod
    def from_data(cls,d):
        result=cls(tuple(Procedure.from_data(p) for p in d['procedures']))
        if result.to_data()!=d:raise ValueError('noncanonical procedure library')
        return result

class Learner:
    """Caller-local evidence catalogue, no unattended promotion from failed traces."""
    def __init__(self):self.procedures={};self.observations=defaultdict(set)
    def observe(self,program):
        p,indices=from_program(program);p,_=optimize(p)
        if not p.code:raise ValueError('no executable reasoning to learn')
        self.procedures[p.name]=p;self.observations[p.name].add(canonical(program.obligation.to_data()))
        return p,indices
    def promote(self,limit=16):
        # Rank reusable definitions with at least two distinct checked source contexts.
        if type(limit) is not int or not 0<=limit<=16:raise ValueError('promotion limit')
        rows=tuple(sorted((len(self.observations[n]),len(p.code),n) for n,p in self.procedures.items() if len(self.observations[n])>=2))
        x=T.var('_definition');selected=[]
        while rows and len(selected)<limit:
            best=T.fast(T.maximum(x,T.wrap(rows),x))({})
            selected.append(self.procedures[best[2]]);rows=tuple(r for r in rows if r!=best)
        return Library(tuple(selected))

def synthesize_definition(goal,library,env=None,max_depth=4,max_states=512):
    """Search over existing procedure calls, reify and optimize a new definition.

    Construction uses a concrete checked source obligation; the new definition
    is not certified by that sample alone. Its abstract numeric schemas must
    check, and each subsequent binding is independently replayed.
    """
    from . import synthesis as Y
    env={} if env is None else env
    grammar=Y.Grammar(rules=(),procedures=library.procedures)
    r=Y.synthesize(goal,env,grammar,max_depth,max_states)
    report=dict(synthesis=r.to_data(),definition=None,inputs=None,optimization=None)
    if r.program is None:return report
    try:
        raw,inputs=from_program(r.program);selected,opt=optimize(raw)
        if not R.same(selected.programs(goal.context,inputs)[0].run(),r.program.run()):raise ValueError('optimized definition changed source result')
        report.update(definition=selected.to_data(),inputs=list(inputs),optimization=opt)
    except (S.SearchIncomplete,*ERRORS) as e:report['abstraction_open']=str(e)
    return report
