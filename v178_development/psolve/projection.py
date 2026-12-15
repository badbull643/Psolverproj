"""V139 generic finite universal-subset constraint projection.

For forall x1 in S ... forall xr in S: phi(x1,...,xr), with S absent
from phi and a finite explicit ground G, the bad ordered assignments
in G^r yield forbidden supports (sets of their coordinates). This is
an exact representation if the traversal is complete, and a relaxation
otherwise. No domain-specific rules or sampled completeness inference.
"""
from itertools import product,combinations
from collections import defaultdict
from hashlib import sha256
import heapq,json,math,random
from . import terms as T,reasoning as R,spaces as SP
MAX_GROUND=128;MAX_ARITY=4;MAX_ASSIGNMENTS=2_000_000;MAX_NODES=100_000
SCALARS=frozenset(('const','var','param','add','sub','mul','neg','abs','mod','floordiv','eq','ne','lt','le','and','or','not','index','tuple','if'))
class Unsupported(ValueError):pass

def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'))

def _static(t,p):
    if any(u.op not in SCALARS or u.op=='var' for u in T.walk(t)):raise Unsupported('nonstatic or unsupported domain argument')
    R.encode(t);v=T.fast(t)(p)
    if type(v) is not int:raise Unsupported('noninteger finite bound')
    return v

def ground_size(t,p):
    if t.op=='dom_integers':
        lo,hi=(_static(x,p) for x in t.args);size=max(0,hi-lo+1)
    elif t.op=='dom_cells':
        a,b=(_static(x,p) for x in t.args);size=max(0,a)*max(0,b)
    elif t.op=='dom_sequences':
        a,n=t.args;n=_static(n,p)
        if not 0<=n<=16:raise Unsupported('sequence length out of projection scope')
        size=ground_size(a,p)**n
    elif t.op=='dom_tuples':
        size=math.prod(ground_size(a,p) for a in t.args)
    elif t.op=='const' and type(t.args[0]) in (tuple,frozenset,str):size=len(t.args[0])
    else:raise Unsupported('ground is not an admitted explicit finite domain')
    if size>MAX_GROUND:raise Unsupported('ground size cap')
    return size

def check_body(t,p):
    # V175: portable exact scalar bases (integer or rational) can be
    # raised to a static nonnegative integer exponent. Restrict to one
    # level and exponent 0..4; no variable exponent or domain expansion.
    if t.op=='pow':
        base,exp=t.args
        if exp.op not in ('const','param'):raise Unsupported('nonliteral exponent')
        e=_static(exp,p)
        if not 0<=e<=4 or any(u.op=='pow' for u in T.walk(base)):raise Unsupported('bounded exponent scope')
        check_body(base,p);return
    if t.op in ('forall','exists'):
        var,dom,body=t.args
        if var.op!='var' or dom.op!='dom_integers':raise Unsupported('unsupported inner quantifier')
        ground_size(dom,p);check_body(body,p);return
    if t.op not in SCALARS:raise Unsupported('unsupported terminal operation: '+t.op)
    for a in t.args:
        if isinstance(a,T.Node):check_body(a,p)

def descriptor(term,parameters):
    R.encode(term)
    if type(parameters) is not dict or any(type(k) is not str or type(v) is not int for k,v in parameters.items()):raise Unsupported('exact integer parameters required')
    return dict(term=R.encode(term),parameters=dict(sorted(parameters.items())))

def inspect(d):
    t=R.decode(d['term']);p=d['parameters']
    if descriptor(t,p)!=d:raise Unsupported('noncanonical problem descriptor')
    if t.op not in ('maximum','count'):raise Unsupported('only cardinal maximum or count admitted')
    binder,domain=t.args[:2]
    if binder.op!='var' or domain.op!='dom_subsets':raise Unsupported('not an explicit subset domain')
    name=binder.args[0];ground,k=domain.args
    size=ground_size(ground,p)
    if t.op=='maximum' and not R.same(t.args[2],T.card(binder)):raise Unsupported('not cardinality objective')
    if k.op=='const' and k.args[0] is None:card=None
    else:card=_static(k,p)
    if t.op=='maximum' and card is not None:raise Unsupported('fixed cardinality maximum unsupported')
    if t.op=='count' and (card is None or not 0<=card<=size):raise Unsupported('count requires fixed feasible cardinality')
    cond=t.args[-1];body=cond;names=[]
    while body.op=='forall' and R.same(body.args[1],binder):
        v=body.args[0]
        if v.op!='var' or v.args[0] in (*names,name):raise Unsupported('shadowed outer subset binder')
        names.append(v.args[0]);body=body.args[2]
    if not 1<=len(names)<=MAX_ARITY:raise Unsupported('no admitted universal subset chain')
    if name in T.free_vars(body) or not T.free_vars(body)<=set(names):raise Unsupported('terminal predicate depends on subset or foreign variable')
    if any(u.args[0] not in p for u in T.walk(t) if u.op=='param'):raise Unsupported('missing parameter')
    if set(p)&{u.args[0] for u in T.walk(t) if u.op=='var'}:raise Unsupported('parameter and variable collision')
    check_body(body,p)
    g=tuple(T.fast(ground)(p))
    if len(g)!=size or len(set(g))!=size:raise Unsupported('ground not distinct or size discrepancy')
    R.encode(g)
    return t,p,name,names,body,cond,g,card

def projection(d,cap=600000):
    if type(cap) is not int or not 1<=cap<=MAX_ASSIGNMENTS:raise ValueError('invalid assignment cap')
    t,p,name,names,body,cond,g,k=inspect(d)
    n=len(g);total=n**len(names);pred=T.fast(body);env=dict(p);bad={};visited=evaluated=0
    for a in product(range(n),repeat=len(names)):
        if visited>=cap:break
        visited+=1;mask=sum(1<<i for i in set(a))
        env.update(zip(names,(g[i] for i in a)))
        try:v=pred(env)
        except (ArithmeticError,IndexError,TypeError,KeyError,ValueError) as ex:raise Unsupported('undefined terminal predicate on ground assignment') from ex
        evaluated+=1
        if type(v) is not bool:raise Unsupported('nonboolean terminal predicate')
        if not v:bad.setdefault(mask,a)
    minimal=[]
    for e in sorted(bad,key=lambda e:(e.bit_count(),e)):
        if not any(x&e==x for x in minimal):minimal.append(e)
    out=dict(kind='finite_universal_subset_projection_v1',descriptor=d,assignment_cap=cap,ground=R.encode(g),arity=len(names),
        assignments_total=total,visited=visited,evaluated=evaluated,complete=visited==total,
        conflicts=[dict(mask=e,assignment=list(bad[e])) for e in minimal],cardinality=k)
    out['projected_term']=R.encode(projected_term(out))
    return out

def projected_term(cert):
    # Reify the induced constraint language as an ordinary problem term.
    # All values are the original ground values, not synthetic cap-set data.
    t,p,name,names,body,cond,g,k=inspect(cert['descriptor'])
    used=T.names(t);e=T.var(T.fresh_name(used,'_conflict'));used.add(e.args[0]);x=T.var(T.fresh_name(used,'_element'))
    rows=tuple(frozenset(v for i,v in enumerate(g) if r['mask']&(1<<i)) for r in cert['conflicts'])
    projected=T.forall(e,T.wrap(rows),T.exists(x,e,~T.member(x,t.args[0])))
    return T.Node(t.op,*t.args[:-1],projected)

def relation_term(cert):
    t=R.decode(cert['descriptor']['term']);p=projected_term(cert)
    # Exact equivalence if exhaustive; otherwise original implies projected.
    condition=(t.args[-1]==p.args[-1]) if cert['complete'] else (~t.args[-1]|p.args[-1])
    return T.forall(t.args[0],t.args[1],condition)

def check_projection(cert,reproduce=True):
    d=cert['descriptor'];t,p,name,names,body,cond,g,k=inspect(d)
    if cert['kind']!='finite_universal_subset_projection_v1' or cert['ground']!=R.encode(g) or cert['arity']!=len(names) or cert['cardinality']!=k:raise ValueError('foreign projected context')
    if cert['assignments_total']!=len(g)**len(names) or cert['complete']!=(cert['visited']==cert['assignments_total']) or not 0<=cert['evaluated']<=cert['visited']<=cert['assignment_cap']:raise ValueError('incorrect projection accounting')
    pred=T.fast(cond);edges=[]
    for row in cert['conflicts']:
        a=row['assignment']
        if len(a)!=len(names) or any(type(i) is not int or not 0<=i<len(g) for i in a):raise ValueError('invalid conflict assignment')
        e=sum(1<<i for i in set(a))
        if e!=row['mask'] or e==0 or any(x&e==x for x in edges):raise ValueError('invalid conflict support')
        if pred(dict(p,**{name:frozenset(g[i] for i in a)})):raise ValueError('conflict does not violate original predicate')
        edges.append(e)
    if cert['projected_term']!=R.encode(projected_term(cert)):raise ValueError('foreign reified projected term')
    if reproduce and canonical(projection(d,cert['assignment_cap']))!=canonical(cert):raise ValueError('projection traversal did not reproduce')
    return True

def bits(x):
    while x:
        b=x&-x;yield b;x^=b

def _upper(mask,edges):
    used=0;pack=0
    for e in edges:
        if not e&used:used|=e;pack+=1
    return mask.bit_count()-pack

def _greedy(n,edges,restarts,seed):
    incident=defaultdict(list)
    for e in edges:
        for b in bits(e):incident[b].append(e)
    best=0;rng=random.Random(seed);order=list(range(n))
    for k in range(restarts):
        if k: rng.shuffle(order)
        mask=0
        for i in order:
            x=mask|(1<<i)
            if not any(e&x==e for e in incident[1<<i]):mask=x
        if mask.bit_count()>best.bit_count():best=mask
    return best

def maximum_search(n,edges,node_cap=3000,restarts=32,seed=0):
    if type(node_cap) is not int or not 1<=node_cap<=MAX_NODES or type(restarts) is not int or not 1<=restarts<=256:raise ValueError('invalid generic search limits')
    edges=tuple(edges);allmask=(1<<n)-1;best=_greedy(n,edges,restarts,seed);seen={allmask};serial=0;heap=[]
    degree=defaultdict(int)
    for e in edges:
        for b in bits(e):degree[b]+=1
    def offer(mask,active):
        nonlocal best,serial
        if not active:
            if mask.bit_count()>best.bit_count():best=mask
            return
        u=_upper(mask,active)
        if u>best.bit_count():
            serial+=1;heapq.heappush(heap,(-u,-mask.bit_count(),serial,mask,active))
    offer(allmask,edges);nodes=0
    while heap and nodes<node_cap:
        nu,_,_,mask,active=heapq.heappop(heap)
        if -nu<=best.bit_count():continue
        nodes+=1
        # Every valid subset of mask omits some member of this conflict.
        # Overlapping child families are fine for maximizing, not counting.
        e=min(active,key=lambda e:(e.bit_count(),-sum(degree[x] for x in bits(e)),e))
        for b in sorted(bits(e),key=lambda b:(-degree[b],b)):
            child=mask^b
            if child in seen:continue
            seen.add(child);offer(child,tuple(f for f in active if not f&b))
    upper=max(best.bit_count(),-heap[0][0] if heap else 0)
    return dict(best_mask=best,relaxation_lower=best.bit_count(),upper=upper,expanded=nodes,seen=len(seen),open_nodes=len(heap),proved_relaxation=upper==best.bit_count())

def count_search(n,edges,k,cap):
    if type(cap) is not int or not 1<=cap<=MAX_ASSIGNMENTS:raise ValueError('invalid counting cap')
    total=math.comb(n,k);visited=count=0;witness=None
    for a in combinations(range(n),k):
        if visited>=cap:break
        visited+=1;mask=sum(1<<i for i in a)
        if not any(e&mask==e for e in edges):
            count+=1
            if witness is None:witness=mask
    return dict(visited=visited,total=total,lower=count,upper=count+total-visited,witness_mask=witness)

def solve(cert,node_cap=3000,count_cap=100000,restarts=32,seed=0):
    # Internal caller supplies generated cert; external verify_result
    # rechecks all projection evidence and reconstructs search.
    t,p,name,names,body,cond,g,k=inspect(cert['descriptor'])
    edges=[r['mask'] for r in cert['conflicts']];pred=T.fast(cond)
    if t.op=='maximum':
        s=maximum_search(len(g),edges,node_cap,restarts,seed);w=frozenset(x for i,x in enumerate(g) if s['best_mask']&(1<<i))
        if not pred(dict(p,**{name:w})):w=frozenset()
        if not pred(dict(p,**{name:w})):raise ValueError('even empty set failed universal premise')
        lower=len(w);upper=s['upper'];assert lower<=upper
    elif cert['complete']:
        s=count_search(len(g),edges,k,count_cap);lower=s['lower'];upper=s['upper'];mask=s['witness_mask'];w=None if mask is None else frozenset(x for i,x in enumerate(g) if mask&(1<<i))
        if w is not None and not pred(dict(p,**{name:w})):raise ValueError('incorrect count witness')
    else:
        s=None;lower=0;upper=math.comb(len(g),k);w=None
    return dict(projection_sha256=sha256(canonical(cert).encode()).hexdigest(),limits=dict(node_cap=node_cap,count_cap=count_cap,restarts=restarts,seed=seed),
                lower=lower,upper=upper,status='exact' if lower==upper else 'bounded_unresolved',witness=R.encode(w),search=s)

def verify_result(cert,r,reproduce=True):
    check_projection(cert,True)
    if canonical(solve(cert,**r['limits']))!=canonical(r):raise ValueError('bounded search result did not reproduce')
    return True
