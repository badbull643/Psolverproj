"""V141: typed term-construction agenda and reusable finite relation transport.

The action catalogue is explicit and bounded; it is not a seven-slot recipe.
Every action builds an ordinary term (no new evaluator opcode or kernel
rule). Intermediate observational equivalence is a search heuristic only.
"""
from dataclasses import dataclass
from itertools import product
from collections import defaultdict
from hashlib import sha256
import heapq,json
from . import terms as T,reasoning as R,composition as C,projection as P

Unsupported=C.Unsupported
canonical=C.canonical

@dataclass
class Context:
    source:object
    parameters:dict
    mode:str
    roots:dict
    root_types:dict
    r:object
    x:object
    i:object
    w:object
    f:object
    ground:object
    shape:object=None
    outer:object=None
    terminal:object=None
    outer_var:object=None
    inner_var:object=None
    outer_q:str=''
    inner_q:str=''

def fiber_context(t,p,cap):
    if t.op not in C.OUTER or t.args[1].op!='dom_subsets':raise Unsupported('not a finite subset problem')
    if type(p) is not dict or any(type(k) is not str or type(v) is not int for k,v in p.items()):raise Unsupported('integer parameters required')
    s,dom=t.args[:2];g,k=dom.args
    if s.op!='var' or T.free_vars(g) or T.free_vars(k):raise Unsupported('bad subset domain')
    n=P.ground_size(g,p)
    if not (k.op=='const' and k.args[0] is None):
        if not 0<=P._static(k,p)<=n:raise Unsupported('infeasible subset cardinality')
    a=t.args[-1]
    if a.op not in ('forall','exists'):raise Unsupported('no quantified ambient relation')
    w,D,b=a.args
    if b.op not in ('forall','exists'):raise Unsupported('no inner quantifier')
    x,E,phi=b.args
    if w.op!='var' or x.op!='var' or len({s.args[0],w.args[0],x.args[0]})!=3 or not R.same(E,s) or T.free_vars(D):raise Unsupported('not independent ambient/selected axes')
    m=P.ground_size(D,p)
    if n*m>cap:raise Unsupported('assignment cap')
    if T.free_vars(phi)-{w.args[0],x.args[0]}:raise Unsupported('terminal depends on foreign or subset variable')
    if set(p)&{u.args[0] for u in T.walk(t) if u.op=='var'}:raise Unsupported('parameter variable collision')
    if any(u.args[0] not in p for u in T.walk(t) if u.op=='param'):raise Unsupported('missing parameter')
    def check(u,used):
        if u.op in ('forall','exists','count'):
            v,d,z=u.args
            if v.op!='var' or v.args[0] in used or T.free_vars(d):raise Unsupported('dependent inner quantifier')
            P.ground_size(d,p);check(z,used|{v.args[0]});return
        if u.op not in C.ALLOWED:raise Unsupported('unsupported terminal op '+u.op)
        for v in u.args:
            if isinstance(v,T.Node):check(v,used)
    check(phi,{s.args[0],w.args[0],x.args[0]});R.encode(t)
    if phi.op not in ('eq','ne','lt','le','and','or','not','forall','exists','member','const') or (phi.op=='const' and type(phi.args[0]) is not bool):raise Unsupported('nonboolean relation')
    for d,size in ((g,n),(D,m)):
        vs=tuple(T.fast(d)(p))
        if len(vs)!=size or len(frozenset(vs))!=size:raise Unsupported('inconsistent domain')
        R.encode(vs)
    return g,D,w,x,phi,a.op,b.op

def context(t,p,cap=600000):
    r,x,i,w,f=C.fresh(t,'row','element','index','ambient','other')
    s=t.args[0]
    roots=dict(member=T.member(x,s),smaller=(T.card(f)<T.card(r))&T.forall(x,f,T.member(x,r)),
               larger=(T.card(r)<T.card(f))&T.forall(x,r,T.member(x,f)))
    types=dict(member='element_test',smaller='comparison',larger='comparison')
    try:
        sh=C.shape(t,p,cap)
        if not sh.independent:raise Unsupported('not independent universal ranges')
    except Unsupported:
        g,D,ow,ix,phi,oq,iq=fiber_context(t,p,cap)
        roots.update(outer_domain=D,element_domain=g,fiber_test=T.substitute_many(phi,{ow.args[0]:w,ix.args[0]:x}))
        types.update(outer_domain='ambient_domain',element_domain='element_domain',fiber_test='fiber_test')
        return Context(t,p,'fiber',roots,types,r,x,i,w,f,g,None,D,phi,ow,ix,oq,iq)
    n=len(sh.names)
    roots.update(rows=sh.assignment_domain,row_test=T.substitute_many(sh.terminal,{v:r[j] for j,v in enumerate(sh.names)}),
                 coordinate=r[i],indices=T.integers(0,n-1),first=T.integers(0,0),last=T.integers(n-1,n-1))
    types.update(rows='rows',row_test='ordered_test',coordinate='coordinate',indices='index_domain',first='index_domain',last='index_domain')
    return Context(t,p,'universal',roots,types,r,x,i,w,f,sh.ground,sh)

# Explicit general typed actions. The scheduler applies all type-compatible
# actions to available registers, not a prescribed sequence/slot layout.
RULES={}
def rule(name,inputs,output,fn):RULES[name]=(inputs,output,fn)
for ty in ('ordered_test','fiber_test','element_test','row_filter','row_test','goal'):
    rule('not_'+ty,(ty,),ty,lambda c,a:~a if a.op!='not' else a.args[0])
rule('collect_rows',('rows','ordered_test'),'rows',lambda c,d,p:T.setof(c.r,d,p))
rule('collect_family',('family','row_filter'),'family',lambda c,d,p:T.setof(c.r,d,p))
rule('collect_fiber',('element_domain','fiber_test'),'fiber',lambda c,d,p:T.setof(c.x,d,p))
rule('image_index',('index_domain','coordinate'),'mapper',lambda c,d,m:T.image(c.i,d,m))
rule('image_rows',('rows','mapper'),'family',lambda c,d,m:T.image(c.r,d,m))
rule('image_fiber',('ambient_domain','fiber'),'family',lambda c,d,m:T.image(c.w,d,m))
for q in ('forall','exists'):
    Q=getattr(T,q)
    rule(q+'_other',('family','comparison'),'row_filter',lambda c,d,p,Q=Q:Q(c.f,d,p))
    rule(q+'_element',('element_test',),'row_test',lambda c,p,Q=Q:Q(c.x,c.r,p))
    for ty in ('family','rows'):
        rule(q+'_'+ty,(ty,'row_test'),'goal',lambda c,d,p,Q=Q:Q(c.r,d,p))
# Binary Boolean combination is legal and searchable too; it is not
# necessary for the admitted proof-transport format (check separately).
for op in ('and','or'):
    rule(op+'_goal',('goal','goal'),'goal',lambda c,a,b,op=op:T.Node(op,a,b))

def root_names(ctx):return tuple(sorted(ctx.roots))
def op_cost(expr):
    if type(expr) is str:return frozenset()
    return frozenset((expr,)).union(*(op_cost(a) for a in expr[1:]))
def build(c,expr):
    if type(expr) is str:return c.root_types[expr],c.roots[expr]
    op,*xs=expr
    ins,out,fn=RULES[op];args=[build(c,a) for a in xs]
    if tuple(x[0] for x in args)!=ins:raise ValueError('typed action mismatch')
    return out,fn(c,*(x[1] for x in args))
def family_registers(expr):
    if type(expr) is str:return frozenset()
    op,*xs=expr
    if op in ('forall_family','exists_family','forall_rows','exists_rows'):return frozenset((xs[0],))
    return frozenset().union(*(family_registers(x) for x in xs))
def literal_table(c,cap=65536):
    D=T.fast(c.source.args[1])(c.parameters)
    if D.size()>cap:raise Unsupported('literal training cap')
    pred=T.fast(c.source.args[-1]);name=c.source.args[0].args[0]
    return tuple((S,bool(pred(dict(c.parameters,**{name:S})))) for S in D)
def eval_family(c,t):
    return frozenset(T.fast(t)(c.parameters))
def evaluate_goal(c,t,table):
    f=T.fast(t);s=c.source.args[0].args[0]
    return tuple(bool(f(dict(c.parameters,**{s:v}))) for v,_ in table)
def goal_signature(expr):
    # Normalise nested Boolean negation by duality. Only the two
    # quantified row/member levels are admitted for transport proof.
    def strip(e,neg=False):
        while type(e) is tuple and e[0].startswith('not_'):
            neg=not neg;e=e[1]
        return e,neg
    e,n=strip(expr);op,*xs=e
    if op not in ('forall_family','exists_family','forall_rows','exists_rows'):raise Unsupported('goal has no single nested quantifier transport')
    outer=op.split('_')[0];fam,p=xs
    p,neg=strip(p,n)
    q,*es=p
    if q not in ('forall_element','exists_element'):raise Unsupported('row predicate not element quantifier')
    inner=q.split('_')[0];z,pol=strip(es[0],neg)
    if z!='member':raise Unsupported('not membership literal')
    flip=lambda q:'exists' if q=='forall' else 'forall'
    return (flip(outer) if n else outer,flip(inner) if neg else inner,not pol,fam)

def search(contexts,max_cost=10,register_cap=2500,trial_cap=12000,agenda_cap=40000):
    """Forward cost agenda over typed term registers, semantic dedup of
    observed family values, and exact training goal truth tables.
    No reference support sets or expected program supplied.
    """
    if not contexts or any(root_names(c)!=root_names(contexts[0]) or c.root_types!=contexts[0].root_types for c in contexts):raise ValueError('heterogeneous root interface')
    tables=[literal_table(c,4096) for c in contexts];targets=[tuple(y for _,y in a) for a in tables]
    types=contexts[0].root_types;accepted=defaultdict(list);terms={};values={};seen=set();observed=defaultdict(set);heap=[];serial=0;trials=0;generated=0;dedup=0;reasons=set();goals=0;valid=[];expanded=0;peak=0
    # A structural expression is stored once; type-directed actions enter
    # the heap whenever their operands become available.
    def add_expr(e):
        nonlocal serial,generated,peak
        if e in seen:return
        cost=len(op_cost(e))
        if cost>max_cost:return
        if len(heap)>=agenda_cap:reasons.add('agenda_cap');return
        seen.add(e);serial+=1;generated+=1
        heapq.heappush(heap,(cost,serial,e));peak=max(peak,len(heap))
    def schedule(e,ty):
        for op,(ins,out,fn) in RULES.items():
            for k,b in enumerate(ins):
                if b!=ty:continue
                domains=[(e,) if j==k else tuple(accepted[v]) for j,v in enumerate(ins)]
                for xs in product(*domains):
                    if op.startswith('not_') and type(xs[0]) is tuple and xs[0][0]==op:continue
                    if op in ('and_goal','or_goal'):
                        if xs[0]==xs[1] or canonical(xs[0])>canonical(xs[1]):continue
                    add_expr((op,*xs))
    for name in root_names(contexts[0]):add_expr(name)
    # Goal truth-table buckets retain one representative for further
    # Boolean composition, but every reached matching goal is scored.
    while heap:
        if trials>=trial_cap:reasons.add('trial_cap');break
        if expanded>=register_cap:reasons.add('register_cap');break
        cost,_,e=heapq.heappop(heap);trials+=1
        try:
            if type(e) is str:ty=types[e];ts=tuple(c.roots[e] for c in contexts)
            else:
                op,*args=e;ins,ty,fn=RULES[op]
                ts=tuple(fn(c,*(terms[x][j] for x in args)) for j,c in enumerate(contexts))
            if ty in ('family','rows'):
                vals=tuple(eval_family(c,t) for c,t in zip(contexts,ts))
                key=canonical(R.encode(vals));values[e]=vals
            elif ty=='goal':
                goals+=1;vals=tuple(evaluate_goal(c,t,tab) for c,t,tab in zip(contexts,ts,tables));key=canonical(vals)
                if all(x==y for x,y in zip(vals,targets)):
                    fams=family_registers(e)
                    counts=[];elems=[]
                    for fam in fams:
                        v=values[fam];counts.append(sum(len(z) for z in v));elems.append(sum(len(row) for z in v for row in z))
                    try:goal_signature(e);transportable=True
                    except (Unsupported,TypeError,ValueError):transportable=False
                    valid.append(dict(expr=R.encode(e),rows=sum(counts),elements=sum(elems),cost=cost,transportable=transportable))
            else:
                key=canonical(R.encode(ts))
        except (ValueError,TypeError,KeyError,ArithmeticError) as exc:
            # Candidate evaluation failure is not a proof of no solution.
            continue
        if key in observed[ty]:dedup+=1;continue
        observed[ty].add(key);terms[e]=ts;accepted[ty].append(e);expanded+=1;schedule(e,ty)
    # Explicit proof-format eligibility is a post-synthesis restriction,
    # not a correctness assumption. Verify independently before promotion.
    pool=[(j,(v['rows'],v['elements'],v['cost'],j)) for j,v in enumerate(valid) if v['transportable']]
    q=T.var('_candidate');domain=T.wrap(tuple(pool));query=T.minimum(q,domain,q[1]); score=T.fast(query)({})
    if score is None:chosen=None;witness=None
    else:
        chosen=valid[score[-1]];witness=T.exists(q,domain,(q[0]==score[-1])&(q[1]==T.wrap(score)));assert T.fast(witness)({});witness=R.encode(witness)
    return dict(trials=trials,expanded=expanded,generated=generated,dedup=dedup,goals=goals,peak=peak,reasons=sorted(reasons),
                valid=valid,selected=chosen,query=R.encode(query),witness=witness,score=R.encode(score),
                type_counts={k:len(v) for k,v in sorted(accepted.items())})

def distill(ctx,expr):
    """Extract only reachable register instructions, preserving shared nodes."""
    roots=[];code=[];memo={}
    def refs(e):
        if e in memo:return memo[e]
        if type(e) is str:
            if e not in ctx.roots:raise ValueError('unknown input')
            if e not in roots:roots.append(e)
            ix=('root',roots.index(e))
        else:
            op,*xs=e;args=tuple(refs(x) for x in xs)
            ix=('step',len(code));code.append((op,args))
        memo[e]=ix;return ix
    result=refs(expr)
    body=dict(roots=roots,code=R.encode(tuple(code)),result=R.encode(result))
    return dict(name='composition_'+sha256(canonical(body).encode()).hexdigest()[:20],body=body)
def execute(ctx,program):
    body=program['body']
    if program['name']!='composition_'+sha256(canonical(body).encode()).hexdigest()[:20]:raise ValueError('foreign program identity')
    roots=body['roots'];code=R.decode(body['code']);result=R.decode(body['result'])
    if type(roots) is not list or len(set(roots))!=len(roots) or not set(roots)<=set(ctx.roots) or type(code) is not tuple or len(code)>32:raise ValueError('bad program interface')
    base=[(ctx.root_types[k],ctx.roots[k]) for k in roots];reg=[];expressions=[]
    def read(ref):
        if type(ref) is not tuple or len(ref)!=2 or type(ref[1]) is not int or ref[1]<0:raise ValueError('invalid register link')
        tag,j=ref
        if tag=='root' and j<len(base):return base[j],roots[j]
        if tag=='step' and j<len(reg):return reg[j],expressions[j]
        raise ValueError('forward or invalid register link')
    for op,rr in code:
        if op not in RULES:raise ValueError('unknown construction action')
        vs=[read(r) for r in rr];ins,out,fn=RULES[op]
        if tuple(v[0][0] for v in vs)!=ins:raise ValueError('register type mismatch')
        reg.append((out,fn(ctx,*(v[0][1] for v in vs))));expressions.append((op,*(v[1] for v in vs)))
    (ty,t),expr=read(result)
    if ty!='goal' or distill(ctx,expr)!=program:raise ValueError('nonminimal or not goal program')
    return expr,t

def source_family(ctx):
    """Derive canonical nested quantified family by the finite guard and
    collect/image laws. Separately enumerate literal source rows/fibers."""
    p=ctx.parameters;G=tuple(T.fast(ctx.ground)(p));r,x,w=ctx.r,ctx.x,ctx.w
    if ctx.mode=='universal':
        sh=ctx.shape;f=T.fast(sh.terminal);D=sh.assignment_domain
        phi=T.substitute_many(sh.terminal,{v:r[j] for j,v in enumerate(sh.names)})
        bad=T.setof(r,D,~phi)
        term=T.image(r,bad,T.image(ctx.i,T.integers(0,len(sh.names)-1),r[ctx.i]))
        expected=set();visits=0
        for row in product(*(tuple(T.fast(d)(p)) for d in sh.domains)):
            v=f(dict(p,**dict(zip(sh.names,row))));visits+=1
            if type(v) is not bool:raise Unsupported('undefined Boolean source row')
            if not v:expected.add(frozenset(row))
        signature=('forall','exists',False)
        laws=('guarded_universal_product','collect_complement','image_quantification','quantifier_duality')
    else:
        D=ctx.outer;phi=ctx.roots['fiber_test'];positive=ctx.inner_q=='exists'
        term=T.image(w,D,T.setof(x,ctx.ground,phi if positive else ~phi))
        pred=T.fast(ctx.terminal);expected=set();visits=0
        for a in T.fast(D)(p):
            row=set()
            for b in G:
                v=pred(dict(p,**{ctx.outer_var.args[0]:a,ctx.inner_var.args[0]:b}));visits+=1
                if type(v) is not bool:raise Unsupported('undefined Boolean fiber')
                if v==positive:row.add(b)
            expected.add(frozenset(row))
        signature=(ctx.outer_q,ctx.inner_q,positive)
        laws=('guarded_inner_range','collect_membership','image_quantification')
    val=frozenset(expected)
    if frozenset(T.fast(term)(p))!=val:raise ValueError('source family comprehension mismatch')
    return term,val,signature,laws,visits

def transport_obligation(A,B,outer,inner):
    """Generic local witness transport for Q row Q element literal.
    If the inner quantifier is exists, row truth is upward-monotone in
    row inclusion; if forall it is downward-monotone. Outer forall
    requires coverage of all destination rows; exists of source rows.
    Return an ordinary closed proof obligation (not a kernel axiom)."""
    a,b,x=map(T.var,('_from','_to','_element'))
    if A==B:return T.wrap(A)==T.wrap(B)
    domain_a,domain_b=T.wrap(A),T.wrap(B)
    # row(a) implies row(b) when a subset b (exists), or b subset a (forall)
    small,large=(a,b) if inner=='exists' else (b,a)
    included=T.forall(x,small,T.member(x,large))
    if outer=='forall':return T.forall(b,domain_b,T.exists(a,domain_a,included))
    return T.forall(a,domain_a,T.exists(b,domain_b,included))
def check_transport(A,B,outer,inner):
    def implies(a,b):return a<=b if inner=='exists' else b<=a
    direct=(all(any(implies(a,b) for a in A) for b in B) if outer=='forall' else
            all(any(implies(a,b) for b in B) for a in A)) if A!=B else True
    q=transport_obligation(A,B,outer,inner)
    if bool(T.fast(q)({}))!=direct or not direct:raise Unsupported('missing directional inclusion witness')
    return R.encode(q)

def certificate(ctx,program):
    expr,goal=execute(ctx,program)
    outer,inner,polarity,fam=goal_signature(expr)
    ty,term=build(ctx,fam)
    if ty not in ('family','rows'):raise ValueError('not collection')
    source,A,sig,laws,visits=source_family(ctx)
    if (outer,inner,polarity)!=sig:raise Unsupported('quantifier/polarity transport mismatch')
    B=frozenset(frozenset(row) for row in eval_family(ctx,term))
    # Prove BOTH directions, not just numerical agreement on tiny training.
    forward=check_transport(A,B,outer,inner);backward=check_transport(B,A,outer,inner)
    new=C.replace_condition(ctx.source,goal)
    return dict(kind='finite_quantifier_transport_v1',source=R.encode(ctx.source),parameters=ctx.parameters,program=program,
                source_family=R.encode(source),candidate_family=R.encode(term),source_rows=R.encode(A),candidate_rows=R.encode(B),
                signature=list(sig),source_laws=list(laws),forward=forward,backward=backward,projected=R.encode(new),visits=visits)
def verify(cert):
    if cert.get('kind')!='finite_quantifier_transport_v1':raise ValueError('wrong kind')
    ctx=context(R.decode(cert['source']),cert['parameters'])
    if canonical(certificate(ctx,cert['program']))!=canonical(cert):raise ValueError('certificate replay mismatch')
    return True

def optimize(ctx,cert,node_cap=3000,count_cap=100000,restarts=32,seed=0):
    """Use existing V139 solver; for forall-exists-present, complement
    the original candidate so hitting supports becomes avoiding supports.
    Verify witness in the literal original. Other shapes abstain."""
    ty=tuple(cert['signature']);S=ctx.source.args[0];t,p=ctx.source,ctx.parameters;k=t.args[1].args[1]
    g=tuple(T.fast(ctx.ground)(p));B=R.decode(cert['candidate_rows']);n=len(g);ix={v:i for i,v in enumerate(g)}
    if not (k.op=='const' and k.args[0] is None):
        if ty!=('forall','exists',False) or t.op!='count':return None
    if ty==('forall','exists',False) and ctx.mode=='universal':
        return C.backend(ctx.shape,B,node_cap,count_cap,restarts,seed)
    if ty!=('forall','exists',True) or t.op!='minimum' or not R.same(t.args[2],T.card(S)) or not (k.op=='const' and k.args[0] is None):return None
    if frozenset() in B:return dict(status='infeasible_checked',lower=None,upper=None,witness=R.encode(None),search=None,transport='complement')
    masks=tuple(sorted((sum(1<<ix[v] for v in b) for b in B),key=lambda v:(v.bit_count(),v)))
    stat=P.maximum_search(n,masks,node_cap,restarts,seed)
    w=frozenset(v for i,v in enumerate(g) if not stat['best_mask']&(1<<i))
    if not T.fast(t.args[-1])(dict(p,**{S.args[0]:w})):raise ValueError('complement witness not feasible')
    lo=n-stat['upper'];hi=n-stat['relaxation_lower']
    return dict(status='exact' if lo==hi else 'bounded_unresolved',lower=lo,upper=hi,witness=R.encode(w),search=stat,transport='complement')
