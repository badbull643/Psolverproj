"""Typed, data-level inference programs, with parameter holes.

A method is a path in the typed rule graph, not a function name or a
solution lookup. The search enumerates well-typed compositions and
instantiates parameters under the current semantic obligation. The
replay executes the supplied steps, checking their contracts again.
Library entries contain only generic rule names and layout expressions;
no task digests, graph sizes, numeric bindings, or answers.
"""
from dataclasses import dataclass
import collections,itertools,math
from . import residual_unified as U,program_kernel as K,transform_core as C,injective_program as J,forest_profile as F,layout_dsl as L,dual_program as D,hyper_frontier as H

@dataclass(frozen=True)
class Rule:
    name:str
    source:str
    target:str
    estimate:int
    apply:object
    propose:object

def plain(fn):
    def apply(x,arg,m):
        if arg is not None:raise K.Invalid('unexpected argument')
        return fn(x,m)
    def propose(x,m,learned):yield None,fn(x,m)
    return apply,propose

def path_relations(g,m):
    p,o=J.compile(g,m)
    n=len(o)
    if n<2 or any(q!=n for q in p['sizes']) or any(mask!=(1<<n)-1 for mask in p['masks']):raise U.Unsupported('not full bijection carrier')
    r=p['adj'][o[0]][o[1]]
    # All consecutive relations identical, symmetric; no other extra
    # pair relations by J.compile's checked all-different transport.
    if any(p['adj'][a][b]!=r for a,b in zip(o,o[1:])):raise U.Unsupported('nonhomogeneous path relation')
    for a in range(n):
        for b in range(a+1,n):
            m.pay('symmetric_relation')
            if bool(r[a]>>b&1)!=bool(r[b]>>a&1):raise U.Unsupported('directed adjacency')
    return n,tuple(r)

def forbidden(x,m):
    n,rel=x;es=[]
    for a in range(n):
        for b in range(a+1,n):
            m.pay('event_extraction')
            if not rel[a]>>b&1:es.append((a,b))
    return n,tuple(es)
def inclusion(x,m):
    n,es=x;m.pay('complement_expansion')
    # Product of (1-event indicator): graded sign = (-1)**edge count.
    return n,es,'alternating'
def contraction(x,m):
    n,es,sign=x;m.pay('chain_contraction_law')
    if sign!='alternating':raise K.Invalid('missing complement expansion')
    F.validate(n,es,list(range(n)))
    # Exact counting law: forced edge sets with branching or a cycle
    # are impossible; path blocks and isolated vertices are freely ordered.
    return n,es
def profile_brute(x,m):
    n,es=x
    if 1<<len(es)>m.cap-m.paid:raise U.Unsupported('explicit subset profile budget')
    return n,F.brute(n,es,m)
def profile_layout(x,arg,m):
    n,es=x;vs=list(range(n));a=L.adjacency(vs,[1<<u|1<<v for u,v in es],m)
    o=L.order(arg['expr'],arg['parameter'],vs,a,m);p,_=F.recurrence(n,es,o,m)
    return n,p
def profile_propose(x,m,learned):
    n,es=x;vs=list(range(n));a=L.adjacency(vs,[1<<u|1<<v for u,v in es],m)
    base=L.cost(vs,a,m)
    # Natural coordinate order is one grammar expression. For narrow
    # boundaries its recurrence is economical; otherwise synthesize keys.
    trials=[]
    if base[0]<=4:trials=[(base,['rank'],1,vs)]
    else:trials=L.candidates(vs,a,m,learned)[:3]
    for _,expr,k,order in trials:
        p,_=F.recurrence(n,es,order,m);yield dict(expr=expr,parameter=k),(n,p)
def eval_profile(x,m):return F.evaluate(*x,m)

def ground_layout(x,arg,m):
    mask,edges,w=x;vs=list(C.members(mask));a=L.adjacency(vs,edges,m)
    o=L.order(arg['expr'],arg['parameter'],vs,a,m)
    return x,o
def ground_propose(x,m,learned):
    mask,edges,w=x;vs=list(C.members(mask));a=L.adjacency(vs,edges,m)
    base=L.cost(vs,a,m)
    # Very small raw frontiers need no coordinate synthesis.
    if base[0]<=6:raise U.Unsupported('no economical new layout')
    # A learned key family can be instantiated directly; only if it
    # genuinely lowers the estimated frontier on the current graph.
    if learned:
        # This still enumerates parameter bindings on the new graph.
        ranked=L.candidates(vs,a,m,learned,only=True)
        for score,e,k,o in ranked[:1]:
            if score[1]*2<base[1]:yield dict(expr=e,parameter=k),(x,o);return
    ranked=L.candidates(vs,a,m)
    for score,e,k,o in ranked[:2]:
        if score[1]*2<base[1]:yield dict(expr=e,parameter=k),(x,o)
def hyper_eval(x,m):
    (mask,edges,w),order=x;return H.run(mask,edges,w,order,m)[0]

def scope_compile(x,m):
    from . import scope_ground as G
    return G.Projected(*x,m)
def scope_apply(x,arg,m):
    mask,edges,_=x.generate(arg);return mask,edges,tuple(x.w)
def scope_propose(x,m,learned):
    mask,edges,pr=x.generate();yield pr,(mask,edges,tuple(x.w))
def absorb(x,m):
    from . import scope_ground as G
    return G.minimize(x,m)
def natural(x,m):
    m.pay('natural_order')
    return x,list(C.members(x[0]))
def real_compile(x,m):return D.compile(*x,m)
def active_apply(x,arg,m):return D.select(x,arg,m)
def active_propose(x,m,learned):
    for a in D.options(x,m):m.pay('active_set_proposal');yield a,D.select(x,a,m)
def root_apply(x,arg,m):return D.witness(x,arg,m)
def root_propose(x,m,learned):
    for w in D.roots(x,m):m.pay('intersection_candidate');yield [D.encode(z) for z in w],(x[0],x[1],w)

def P(name,a,b,est,fn):
    ap,pr=plain(fn);return Rule(name,a,b,est,ap,pr)
RULES=(
    P('path_relation','finite_goal','path_relation',1,path_relations),
    P('forbidden_events','path_relation','event_graph',1,forbidden),
    P('indicator_complement','event_graph','alternating_subsets',1,inclusion),
    P('contract_paths','alternating_subsets','linear_forest_spec',1,contraction),
    Rule('frontier_profile','linear_forest_spec','profile',2,profile_layout,profile_propose),
    P('explicit_profile','linear_forest_spec','profile',4,profile_brute),
    P('factorial_pairing','profile','scalar',1,eval_profile),
    Rule('coordinate_layout','ground','ordered_ground',2,ground_layout,ground_propose),
    P('project_violation_scope','subset_goal','projected_clauses',1,scope_compile),
    Rule('ground_clauses','projected_clauses','projected_ground',1,scope_apply,scope_propose),
    P('absorb_supersets','projected_ground','minimal_ground',1,absorb),
    P('natural_layout','minimal_ground','ordered_ground',1,natural),
    Rule('projected_layout','minimal_ground','ordered_ground',2,ground_layout,ground_propose),
    P('maxplus_frontier','ordered_ground','scalar',1,hyper_eval),
    P('polynomial_denotation','real_goal','real_polynomials',1,real_compile),
    Rule('active_equalities','real_polynomials','active_polynomials',1,active_apply,active_propose),
    Rule('algebraic_intersection','active_polynomials','attaining_candidate',1,root_apply,root_propose),
    P('linear_dual','attaining_candidate','dual_candidate',1,D.multipliers),
    P('support_identity','dual_candidate','scalar',1,D.support),
)
BY={r.name:r for r in RULES}
def typecheck(start,names):
    if not isinstance(names,list) or not names:raise K.Invalid('empty inference method')
    s=start
    for n in names:
        r=BY.get(n)
        if r is None or r.source!=s:raise K.Invalid('inference sort mismatch')
        s=r.target
    if s!='scalar':raise K.Invalid('unclosed inference method')
    return True
def paths(start,m):
    # Uniform-cost search over the data-level typed graph (cycles are
    # excluded for this acyclic calculus; no handpicked complete method).
    import heapq
    q=[(0,(),start,())]
    while q:
        cost,ns,s,seen=heapq.heappop(q)
        m.pay('schema_state')
        if s=='scalar':yield list(ns);continue
        for r in RULES:
            if r.source==s and r.target not in seen:
                m.pay('schema_unification')
                heapq.heappush(q,(cost+r.estimate,ns+(r.name,),r.target,seen+(s,)))
def methods(start,library,m):
    seen=set()
    for x in library or []:
        if x.get('input')!=start:continue
        ns=x['ops'];typecheck(start,ns)
        for a in x.get('layouts',[]):L.check_expr(a)
        key=tuple(ns)
        if key not in seen:
            m.pay('learned_schema_instantiation');seen.add(key);yield ns,x.get('layouts',[]),True
    for ns in paths(start,m):
        if tuple(ns) not in seen:yield ns,[],False
def synthesize(start,data,m,library=()):
    errors=[]
    def walk(ns,i,x,steps,learned):
        if i==len(ns):yield x,steps;return
        r=BY[ns[i]]
        try:
            for arg,y in r.propose(x,m,learned):
                m.pay('inference_instruction')
                yield from walk(ns,i+1,y,steps+[dict(rule=r.name,arg=arg)],learned)
        except (U.Unsupported,K.Invalid,ArithmeticError,ValueError,TypeError,KeyError,IndexError) as ex:errors.append(str(ex)[:100])
    for ns,layouts,learned in methods(start,library,m):
        for v,steps in walk(ns,0,data,[],layouts):
            return v,dict(input=start,steps=steps,learned=learned)
    raise U.Unsupported('no inferred program: '+('; '.join(errors[-3:]) if errors else 'unclosed premises'))

def replay(start,data,proof,m):
    if proof.get('input')!=start:raise K.Invalid('foreign inference sort')
    steps=proof['steps'];typecheck(start,[s['rule'] for s in steps]);x=data
    for s in steps:
        m.pay('inference_instruction');x=BY[s['rule']].apply(x,s['arg'],m)
    return x
def fragment(proof):
    start=proof['input'];ns=[s['rule'] for s in proof['steps']];typecheck(start,ns)
    # Generalization erases all numerical bindings and active/root indices.
    layouts=[]
    for s in proof['steps']:
        if s['rule'] in ('frontier_profile','coordinate_layout','projected_layout'):
            a=s['arg']['expr'];L.check_expr(a);layouts.append(a)
    return dict(input=start,ops=ns,layouts=layouts)
