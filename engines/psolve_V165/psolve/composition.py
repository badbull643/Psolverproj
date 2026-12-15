"""V140: finite relational compositions using the existing ordinary term language.

No new term opcode or logical kernel inference. The bounded recipe grammar is
supplied; selection uses only original truth tables. A separate dependency-local
construction is a composition of product, collect, image, subset, membership,
substitution and quantification. Certificates check stage obligations, not
unrestricted first-order theorem proofs.
"""
from dataclasses import dataclass
from itertools import product, combinations
from hashlib import sha256
from collections import Counter
import json,math
from . import terms as T, reasoning as R, termverbs as V, projection as P

Unsupported=P.Unsupported
GRAMMAR=dict(select=['true','false','all'],map=['identity','image_all','image_first','image_last'],
             reduce=['identity','minimal','maximal'],outer=['forall','exists'],inner=['forall','exists'],
             membership=['present','absent'],negate=[False,True])
ALLOWED=P.SCALARS|{'member'}
OUTER={'maximum','minimum','count','exists','forall','setof','total'}
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def conjunction(xs):return T.And(*xs) if xs else T.wrap(True)
def encoded(t):return R.encode(t)
def fresh(t,*prefixes):
    used=T.names(t)
    return tuple(T.var(T.fresh_name(used,'_'+p)) for p in prefixes)
def relation(source,new):
    return T.forall(source.args[0],source.args[1],source.args[-1]==new.args[-1])
def replace_condition(t,cond):return T.Node(t.op,*t.args[:-1],cond)

@dataclass(frozen=True)
class Shape:
    source:object
    parameters:dict
    subset:object
    ground:object
    names:tuple
    domains:tuple
    restricted:tuple
    terminal:object
    expressions:tuple
    size:int
    assignments:int
    @property
    def independent(self):return not self.expressions and all(self.restricted)
    @property
    def assignment_domain(self):return T.tuples(*self.domains)

def shape(t,p,assignment_cap=600000):
    # Reuse the existing finite-domain admission check. Do not call projection.
    if type(p) is not dict or any(type(k) is not str or type(v) is not int for k,v in p.items()):raise Unsupported('integer parameter environment required')
    if type(assignment_cap) is not int or not 1<=assignment_cap<=P.MAX_ASSIGNMENTS:raise ValueError('invalid assignment cap')
    if t.op not in OUTER or t.args[1].op!='dom_subsets':raise Unsupported('not a finite subset predicate problem')
    R.encode(t);s,d=t.args[:2];g,k=d.args
    if s.op!='var':raise Unsupported('invalid subset binder')
    if T.free_vars(g) or T.free_vars(k):raise Unsupported('nonstatic base domain')
    size=P.ground_size(g,p)
    if not (k.op=='const' and k.args[0] is None):
        n=P._static(k,p)
        if not 0<=n<=size:raise Unsupported('infeasible fixed cardinality')
    if set(p)&{u.args[0] for u in T.walk(t) if u.op=='var'}:raise Unsupported('parameter/binder collision')
    if any(u.args[0] not in p for u in T.walk(t) if u.op=='param'):raise Unsupported('missing parameter')
    body=t.args[-1];vs=[];ds=[];rr=[];sizes=[];S=s.args[0]
    while body.op=='forall':
        v,D,body=body.args
        if v.op!='var' or v.args[0] in (*vs,S):raise Unsupported('shadowed quantifier')
        restricted=R.same(D,s);D=g if restricted else D
        if T.free_vars(D):raise Unsupported('nonstatic lifted domain')
        vs.append(v.args[0]);ds.append(D);rr.append(restricted);sizes.append(P.ground_size(D,p))
    if not 1<=len(vs)<=P.MAX_ARITY:raise Unsupported('no admitted universal chain or arity cap')
    assignments=math.prod(sizes)
    if assignments>assignment_cap:raise Unsupported('assignment cap exceeded')
    expr=[]
    # Every occurrence of S must be a direct membership test. The queried
    # element must depend only on lifted variables/parameters, not S or
    # inner-scoped variables. This is a syntactic sufficiency condition.
    def check(u,inner=()):
        if u.op=='member' and R.same(u.args[1],s):
            x=u.args[0]
            if not T.free_vars(x)<=set(vs) or S in T.free_vars(x) or T.free_vars(x)&set(inner):raise Unsupported('membership query not assignment-local')
            check(x,inner)
            if not any(R.same(x,y) for y in expr):expr.append(x)
            return
        if u.op=='var' and u.args[0]==S:raise Unsupported('terminal subset dependence not direct membership')
        if u.op in ('forall','exists','count'):
            v,D,b=u.args
            if v.op!='var' or v.args[0] in (*vs,S,*inner) or T.free_vars(D):raise Unsupported('dependent or shadowed inner binder')
            P.ground_size(D,p);check(b,(*inner,v.args[0]));return
        if u.op not in ALLOWED:raise Unsupported('unsupported terminal operator: '+u.op)
        for x in u.args:
            if isinstance(x,T.Node):check(x,inner)
    check(body)
    if not T.free_vars(body)<=set(vs)|{S}:raise Unsupported('foreign terminal variable')
    if body.op not in ('eq','ne','lt','le','and','or','not','forall','exists','member','const') or (body.op=='const' and type(body.args[0]) is not bool):raise Unsupported('terminal not Boolean-shaped')
    # Distinct, portable finite domains. Product preserves ordered repetitions.
    for D,n in zip((g,*ds),(size,*sizes)):
        vals=tuple(T.fast(D)(p))
        if len(vals)!=n or len(set(vals))!=n:raise Unsupported('non-distinct or inconsistent finite domain')
        R.encode(vals)
    return Shape(t,dict(p),s,g,tuple(vs),tuple(ds),tuple(rr),body,tuple(expr),size,assignments)

def recipes():
    keys=tuple(GRAMMAR)
    return tuple(dict(zip(keys,values)) for values in product(*(GRAMMAR[k] for k in keys)))
def validate_recipe(r):
    if type(r) is not dict or set(r)!=set(GRAMMAR) or any(r[k] not in GRAMMAR[k] or type(r[k]) is not type(GRAMMAR[k][0]) for k in GRAMMAR):raise ValueError('foreign recipe')
def selection(sh,r):
    a,=fresh(sh.source,'assignment')
    phi=T.substitute_many(sh.terminal,{v:a[i] for i,v in enumerate(sh.names)})
    c={'true':phi,'false':~phi,'all':T.wrap(True)}[r['select']]
    return V.collect(a,sh.assignment_domain,c).term
def mapping(sh,r,D):
    a,i=fresh(sh.source,'assignment','index')
    m=r['map'];n=len(sh.names)
    if m=='identity':return D
    bounds={'image_all':(0,n-1),'image_first':(0,0),'image_last':(n-1,n-1)}[m]
    return T.image(a,D,T.image(i,T.integers(*bounds),a[i]))
def reduction(sh,r,D):
    if r['reduce']=='identity':return D
    e,f,x=fresh(sh.source,'row','other','element')
    a,b=(f,e) if r['reduce']=='minimal' else (e,f)
    smaller=(T.card(a)<T.card(b))&T.forall(x,a,T.member(x,b))
    return V.collect(e,D,~T.exists(f,D,smaller)).term
def interpret(sh,r,D):
    e,x=fresh(sh.source,'row','element')
    test=T.member(x,sh.subset)
    if r['membership']=='absent':test=~test
    inner=getattr(T,r['inner'])(x,e,test);out=getattr(T,r['outer'])(e,D,inner)
    return ~out if r['negate'] else out
def recipe_terms(sh,r):
    validate_recipe(r)
    if not sh.independent:raise Unsupported('recipe grammar requires independent terminal and subset ranges')
    a=selection(sh,r);b=mapping(sh,r,a);c=reduction(sh,r,b)
    return a,b,c,replace_condition(sh.source,interpret(sh,r,c))

def eval_term(t,p):return T.fast(R.decode(R.encode(t)))(p)
def values_of(sh):
    return tuple(T.fast(sh.source.args[1])(sh.parameters))
def truth(sh,cap=65536):
    domain=T.fast(sh.source.args[1])(sh.parameters)
    if domain.size()>cap:raise Unsupported('truth table cap')
    f=T.fast(sh.source.args[-1]);s=sh.subset.args[0]
    return tuple((x,bool(f(dict(sh.parameters,**{s:x})))) for x in domain)

def synthesize(training):
    """Enumerate the supplied Cartesian recipe space; no target supports.
    Training inputs are literal feasibility truth tables. Score only exact
    training matches using row/element counts, then structural cost and index.
    """
    allr=recipes();stats=[dict(index=i,recipe=r,ok=True,mismatches=0,rows=0,elements=0,syntax=0) for i,r in enumerate(allr)]
    for sh in training:
        if not sh.independent:raise Unsupported('independent training required')
        examples=truth(sh,4096);stage={}
        for q in stats:
            r=q['recipe'];k=(r['select'],r['map'],r['reduce'])
            if k not in stage:
                a=eval_term(selection(sh,r),sh.parameters)
                b=eval_term(mapping(sh,r,T.wrap(a)),sh.parameters)
                c=eval_term(reduction(sh,r,T.wrap(b)),sh.parameters)
                stage[k]=c
            c=stage[k];term=interpret(sh,r,T.wrap(c));f=T.fast(term)
            mismatch=sum(bool(f(dict(sh.parameters,**{sh.subset.args[0]:x})))!=y for x,y in examples)
            q['mismatches']+=mismatch;q['ok'] &= mismatch==0
            q['rows']+=len(c);q['elements']+=sum(len(x) for x in c)
            q['syntax']+=sum(1 for _ in T.walk(recipe_terms(sh,r)[-1]))
    # Ordinary finite symbolic minimum/witness, like previous control policies.
    admitted=tuple((q['index'],(q['rows'],q['elements'],q['syntax'],q['index'])) for q in stats if q['ok'])
    if not admitted:raise Unsupported('no recipe satisfies training')
    x=T.var('_candidate');query=T.minimum(x,T.wrap(admitted),x[1])
    score=T.fast(query)({});chosen=score[-1]
    witness=T.exists(x,T.wrap(admitted),(x[0]==chosen)&(x[1]==T.wrap(score)))
    assert T.fast(witness)({})
    return dict(records=stats,admitted=len(admitted),selected=chosen,recipe=allr[chosen],query=R.encode(query),witness=R.encode(witness),score=R.encode(score))

def exact_profile(sh,r):
    """Certificate of composition stages, separately replayed with local
    assignment witnesses and the coverage relation. No call to V139 projection."""
    a,b,c,out=recipe_terms(sh,r);p=sh.parameters
    A=eval_term(a,p);B=eval_term(b,p);C=eval_term(c,p)
    return dict(kind='ordinary_recipe_v1',source=R.encode(sh.source),parameters=p,recipe=r,
                terms=R.encode((a,b,c,out)),values=R.encode((A,B,C)))
def instance_obligation(sh,row,local):
    """Replay existing *single* universal-elimination steps with their
    membership premises. Exact finite evaluation refutes the conclusion
    in the supplied local environment. This is conditional evidence,
    not a kernel proof of negation-introduction or universal equivalence.
    """
    args=tuple(T.wrap(x) for x in row)
    steps=R.instantiation_procedure(args).run(sh.source.args[-1])
    env=dict(sh.parameters,**{sh.subset.args[0]:local})
    for d in steps:
        if not d.verify() or not T.fast(d.premises[1])(env):
            raise ValueError('unproved universal instance membership')
    if T.fast(steps[-1].conclusion)(env) is not False:
        raise ValueError('instance does not refute original terminal')
    return len(steps)

def verify_profile(record):
    sh=shape(R.decode(record['source']),record['parameters']);r=record['recipe'];validate_recipe(r)
    a,b,c,out=recipe_terms(sh,r)
    if record['kind']!='ordinary_recipe_v1' or record['terms']!=R.encode((a,b,c,out)):raise ValueError('foreign recipe term')
    A,B,C=R.decode(record['values'])
    if any(type(x) is not frozenset for x in (A,B,C)):raise ValueError('bad stage types')
    # Independently enumerate original ordered assignments and evaluate the
    # terminal with its original variable names. Check exact select coverage.
    source=tuple(tuple(T.fast(D)(sh.parameters)) for D in sh.domains);f=T.fast(sh.terminal)
    failed=set()
    for row in product(*source):
        v=f(dict(sh.parameters,**dict(zip(sh.names,row))))
        if type(v) is not bool:raise Unsupported('nonboolean terminal')
        if not v:failed.add(row)
    if A!=failed:raise ValueError('selection is not exact violation relation')
    # Require each row's support to be retained; tuple identity is allowed.
    expected=frozenset(frozenset(row) for row in A)
    if frozenset(frozenset(row) for row in B)!=expected:raise ValueError('support image not equivalent')
    # Check actual stage execution too; do not accept arbitrary equivalent
    # injected data in place of the declared program's output.
    if (A,B,C)!=(eval_term(a,sh.parameters),eval_term(b,sh.parameters),eval_term(c,sh.parameters)):raise ValueError('stage execution mismatch')
    F=frozenset(frozenset(row) for row in C)
    if not F<=expected or not all(any(e<=x for e in F) for x in expected):raise ValueError('filter does not preserve containment')
    # Two equivalent readings: forall row exists absent, or not exists row
    # forall present. This is local quantifier duality, including empties.
    sig=(r['outer'],r['inner'],r['membership'],r['negate'])
    if sig not in (('forall','exists','absent',False),('exists','forall','present',True)):raise ValueError('interpretation lacks containment-duality obligation')
    # Each retained support has an existing elementary derivation of
    # its terminal instance conditional on the original universal and
    # membership premises. The local valuation falsifies that terminal.
    reps={}
    for row in sorted(A,key=lambda x:canonical(R.encode(x))):
        reps.setdefault(frozenset(row),row)
    steps=sum(instance_obligation(sh,reps[e],e) for e in F)
    # Independent composition evidence: select, support, coverage, duality.
    return dict(assignments=sh.assignments,violations=len(A),mapped=len(B),reduced=len(C),
                witnessed_supports=len(F),instantiation_steps=steps,
                proved=['selection_coverage','support_image','containment_coverage','quantifier_duality'])

def local_terms(sh,local_cap=2000000):
    """Finite dependency-local representation. For each lifted assignment,
    collect exactly its queried ground elements M. Consider subsets J of M,
    not the global S; evaluate the original terminal with S := J.
    A local failure yields (required present J, required absent M minus J).
    Return an ordinary nested image, not a new relation opcode.
    """
    if type(local_cap) is not int or not 1<=local_cap<=P.MAX_ASSIGNMENTS:raise ValueError('invalid local cap')
    a,i,x,j,h,e,z=fresh(sh.source,'assignment','index','element','local','group','pattern','test')
    subst={v:a[k] for k,v in enumerate(sh.names)}
    queries=tuple(a[k] for k,r in enumerate(sh.restricted) if r)+tuple(T.substitute_many(v,subst) for v in sh.expressions)
    # All domains bounded by the already-checked assignment and local views.
    if len(queries)>16 or sh.assignments*(1<<len(queries))>local_cap:raise Unsupported('local pattern work cap')
    raw=T.image(i,T.integers(0,len(queries)-1),T.wrap(queries)[i]) if queries else T.wrap(frozenset())
    M=V.collect(x,raw,T.member(x,sh.ground)).term
    guard=conjunction([T.member(a[k],j) for k,r in enumerate(sh.restricted) if r])
    test=T.substitute_many(sh.terminal,{**subst,sh.subset.args[0]:j})
    bad=V.collect(j,T.subsets(M),guard&~test).term
    absent=V.collect(x,M,~T.member(x,j)).term
    local=T.image(j,bad,T.wrap((j,absent)))
    groups=T.image(a,sh.assignment_domain,local)
    # All local failures must be avoided. Empty required/absent sets work.
    avoid=T.exists(z,e[0],~T.member(z,sh.subset))|T.exists(z,e[1],T.member(z,sh.subset))
    cond=T.forall(h,groups,T.forall(e,h,avoid))
    return groups,replace_condition(sh.source,cond)

def local_certificate(sh,cap=2000000):
    groups,new=local_terms(sh,cap);value=eval_term(groups,sh.parameters)
    return dict(kind='local_membership_composition_v1',source=R.encode(sh.source),parameters=sh.parameters,
                local_cap=cap,terms=R.encode((groups,new)),groups=R.encode(value))

def local_check(cert):
    sh=shape(R.decode(cert['source']),cert['parameters']);groups,new=local_terms(sh,cert['local_cap'])
    if cert['kind']!='local_membership_composition_v1' or cert['terms']!=R.encode((groups,new)):raise ValueError('foreign local term')
    value=R.decode(cert['groups']);p=sh.parameters
    G=frozenset(T.fast(sh.ground)(p));domains=[tuple(T.fast(D)(p)) for D in sh.domains]
    expr=[T.fast(x) for x in sh.expressions];phi=T.fast(sh.terminal)
    out=set();visits=0;witnesses={}
    # Independent finite-stage checker: each ordered assignment and all
    # local patterns. Check guards and actual original terminal (not the
    # generated substitution or image) using the local environment.
    for row in product(*domains):
        env=dict(p,**dict(zip(sh.names,row)))
        required=frozenset(x for x,b in zip(row,sh.restricted) if b)
        relevant=(required|frozenset(f(env) for f in expr))&G
        seq=tuple(sorted(relevant,key=lambda x:canonical(R.encode(x))))
        bad=set()
        for k in range(len(seq)+1):
            for vals in combinations(seq,k):
                j=frozenset(vals);visits+=1
                if not required<=j:continue
                v=phi(dict(env,**{sh.subset.args[0]:j}))
                if type(v) is not bool:raise Unsupported('nonboolean terminal')
                if not v:
                    pair=(j,relevant-j);bad.add(pair);witnesses.setdefault(pair,row)
        out.add(frozenset(bad))
    if frozenset(out)!=value or eval_term(groups,p)!=value:raise ValueError('local pattern coverage or execution mismatch')
    steps=sum(instance_obligation(sh,row,pair[0]) for pair,row in witnesses.items())
    return dict(assignments=sh.assignments,patterns_checked=visits,groups=len(value),
                unique_patterns=len(frozenset(e for group in value for e in group)),instantiation_steps=steps,
                proved=['guarded_range','membership_dependency','local_pattern_coverage','quantifier_duality'])

def flat_patterns(cert):
    return frozenset(e for h in R.decode(cert['groups']) for e in h)

def positive_supports(sh,cert):
    """Ordinary containment reduction applied only to all-positive patterns.
    Signed patterns are not monotone conflicts. Abstain from that backend."""
    if cert['kind']=='ordinary_recipe_v1':
        return frozenset(frozenset(e) for e in R.decode(cert['values'])[2])
    pairs=flat_patterns(cert)
    if any(absent for _,absent in pairs):return None
    D=T.wrap(frozenset(present for present,_ in pairs))
    return eval_term(reduction(sh,{'reduce':'minimal'},D),sh.parameters)

def backend(sh,supports,node_cap=3000,count_cap=100000,restarts=32,seed=0):
    # Reuse V139's generic optimizer, not its projection. The independent
    # projection checker is a precondition; witness checked against original.
    if supports is None:return None
    t,p=sh.source,sh.parameters;S=t.args[0];k=t.args[1].args[1]
    ground=T.fast(sh.ground)(p)
    g=tuple(sorted(ground,key=lambda x:canonical(R.encode(x)))) if isinstance(ground,(set,frozenset)) else tuple(ground)
    ix={x:i for i,x in enumerate(g)}
    masks=tuple(sorted((sum(1<<ix[x] for x in e) for e in supports),key=lambda x:(x.bit_count(),x)))
    # Empty conflict means no feasible set. Existing maximum backend requires
    # a nonempty conflict to branch and assumes the empty set is feasible.
    if 0 in masks:return None
    pred=T.fast(t.args[-1])
    if t.op=='maximum' and R.same(t.args[2],T.card(S)) and k.op=='const' and k.args[0] is None:
        q=P.maximum_search(len(g),masks,node_cap,restarts,seed)
        w=frozenset(x for i,x in enumerate(g) if q['best_mask']&(1<<i))
        if not pred(dict(p,**{S.args[0]:w})):raise ValueError('backend witness violates original')
        lo,hi=len(w),q['upper']
    elif t.op=='count' and not(k.op=='const' and k.args[0] is None):
        q=P.count_search(len(g),masks,P._static(k,p),count_cap)
        lo,hi=q['lower'],q['upper']
        w=None if q['witness_mask'] is None else frozenset(x for i,x in enumerate(g) if q['witness_mask']&(1<<i))
        if w is not None and not pred(dict(p,**{S.args[0]:w})):raise ValueError('backend witness violates original')
    else:return None
    return dict(lower=lo,upper=hi,status='exact' if lo==hi else 'bounded_unresolved',witness=R.encode(w),search=q)
