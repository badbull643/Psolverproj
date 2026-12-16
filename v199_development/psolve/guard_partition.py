"""V199: checked Boolean case programs over total-defined finite guards.

A new B rule composes exact aggregate proofs over a disjoint exhaustive
partition. The proposal is untrusted; the verifier reconstructs every
child from the original expression and checks every required proof.
"""
import hashlib,json
from . import base_engine as B,base_objects as O,base_ring as P,obligation_rules as V,strategy_rules as S,hyper_program as H,terms as T
Invalid=B.Invalid
AGG=('term/count','term/total','term/exists','term/minimum','term/maximum')
MAX_SPLITS=7
MAX_LEAVES=8

def scope(a,t,m):
    x,env=O.need(t,'task/evaluate',2)
    x=B.freeze_params(a,x,a.value(env))
    if x.op not in AGG:raise Invalid('unsupported case aggregate')
    tupled,bounds,_=V.parts(a,x,m)
    # V194 validates guard totality and finite integer carrier. Require
    # total score too, so logical normalisation cannot hide undefined work.
    if x.op in ('term/total','term/minimum','term/maximum'):
        V.arithmetic(a,x.args[2],x.args[0],len(bounds),tupled,m)
    return x

def constant(t):
    if t.op=='term/const' and len(t.args)==1 and type(t.args[0].atom) is bool:return t.args[0].atom
    return None

def compl(a,t,m):
    # Actual V191/V189-era hyper_program.nnf semantic complement
    # (order swapping and De Morgan). Type/arity already verified.
    z=a.to_term(t)
    for _ in T.walk(z):m.pay('case_nnf')
    return a.term(H.nnf(z,True))

def simplify(a,t,m):
    m.pay('case_simplify')
    if t.op=='term/not':
        u=simplify(a,t.args[0],m);v=constant(u)
        if v is not None:return P.const(a,not v)
        return a.call('term/not',u)
    if t.op not in ('term/and','term/or'):return t
    x,y=(simplify(a,z,m) for z in t.args);u,v=constant(x),constant(y)
    and_=t.op=='term/and'
    if x is y:return x
    if u is not None:return y if u==and_ else x
    if v is not None:return x if v==and_ else y
    return a.call(t.op,x,y)

def initial(a,x,m):
    z=a.to_term(x.args[-1])
    for _ in T.walk(z):m.pay('case_nnf')
    return simplify(a,a.term(H.nnf(z)),m)

def choices(t,m):
    """Every atom below an unresolved positive OR, anywhere in guard.
    No target labels, derived inequalities or hand-picked coordinates."""
    out=[];seen=set()
    def visit(z,inside=False):
        m.pay('case_scan')
        if z.op in ('term/and','term/or'):
            for u in z.args:visit(u,inside or z.op=='term/or')
        elif inside and constant(z) is None and z not in seen:
            # NNF after total-defined check has comparison leaves only.
            if z.op not in ('term/eq','term/ne','term/le','term/lt'):raise Invalid('unsupported NNF leaf')
            seen.add(z);out.append(z)
    visit(t);return out

def has_or(t,m):
    m.pay('case_disjunction')
    return t.op=='term/or' or t.op=='term/and' and any(has_or(x,m) for x in t.args)

def condition(a,z,p,q,truth,m):
    m.pay('case_condition')
    if z is p:return P.const(a,truth)
    if z is q:return P.const(a,not truth)
    if z.op not in ('term/and','term/or'):return z
    return simplify(a,a.call(z.op,*(condition(a,x,p,q,truth,m) for x in z.args)),m)

def size(t,m):
    m.pay('case_rank')
    return 1+sum(size(x,m) for x in t.args)

def propose(a,x,m):
    """Construct a bounded decision program from the missing OR support.
    Smallest structural atom first is only a prior, not proof authority."""
    g=initial(a,x,m);splits=0;leaves=0
    def go(r):
        nonlocal splits,leaves
        if constant(r) is False:return a.call('case/empty')
        cs=choices(r,m)
        if not cs:
            if has_or(r,m):raise Invalid('unresolved disjunction')
            leaves+=1
            if leaves>MAX_LEAVES:raise Invalid('case leaf limit')
            return a.call('case/leaf')
        splits+=1
        if splits>MAX_SPLITS:raise Invalid('case split limit')
        p=min(cs,key=lambda z:size(z,m));q=compl(a,p,m)
        return a.call('case/split',p,go(condition(a,r,p,q,True,m)),go(condition(a,r,p,q,False,m)))
    if not has_or(g,m):raise Invalid('no unresolved disjunction')
    return go(g)

def plan_name(a,p,m):
    wire=a.pack(p)
    m.pay('case_identity',1+len(wire['nodes']))
    return 'B-case-'+hashlib.sha256(json.dumps(wire,sort_keys=True,separators=(',',':')).encode()).hexdigest()[:24]

def reconstruct(a,x,p,m):
    """Policy-free check of the decision tree, original guard and every
    leaf. Never calls the proposal search or accepts supplied leaf guards."""
    g=initial(a,x,m);leaves=[];splits=0
    if not has_or(g,m):raise Invalid('no disjunction to discharge')
    def go(r,path,z):
        nonlocal splits
        m.pay('case_partition_check')
        if z.op=='case/empty':
            O.need(z,z.op,0)
            if constant(r) is not False:raise Invalid('omitted live branch')
            return
        if z.op=='case/leaf':
            O.need(z,z.op,0)
            if has_or(r,m) or constant(r) is False:raise Invalid('undischarged case')
            # Exact conjunction of branch decisions and residual guard.
            cs=list(path)
            if constant(r) is not True:cs.extend(S.flatten(r,m))
            distinct=list(dict.fromkeys(cs))
            guard=S.conj(a,distinct)
            q=a.call(x.op,*x.args[:-1],guard)
            leaves.append(q)
            if len(leaves)>MAX_LEAVES:raise Invalid('case leaf limit')
            return
        p,l,h=O.need(z,'case/split',3)
        if p not in choices(r,m):raise Invalid('foreign case decision')
        splits+=1
        if splits>MAX_SPLITS:raise Invalid('case split limit')
        q=compl(a,p,m)
        go(condition(a,r,p,q,True,m),(*path,p),l)
        go(condition(a,r,p,q,False,m),(*path,q),h)
    go(g,(),p)
    if not splits:raise Invalid('identity case program')
    return tuple(leaves)

def existence(a,x):return a.call('term/exists',*x.args[:2],x.args[-1])

def combine(kind,vals):
    if kind=='term/count':
        if any(type(v) is not int or v<0 for v in vals):raise Invalid('invalid count child')
        return sum(vals)
    if kind=='term/exists':
        if any(type(v) is not bool for v in vals):raise Invalid('invalid exists child')
        return any(vals)
    if any(type(v) is not int for v in vals):raise Invalid('noninteger aggregate child')
    if kind=='term/total':return sum(vals)
    if not vals:raise Invalid('empty optimum')
    if kind=='term/minimum':return min(vals)
    if kind=='term/maximum':return max(vals)
    raise Invalid('unknown case combine')
