"""V176: bounded finite residual-state composition (no new term primitives).
Restriction of exact indexed reads, grouping by remaining dependency state,
collecting multiplicities and repetition. Finite literal grammar only.
Replaying regenerates local factors and every layer from source. No sampled
equivalence, no rule keyed by case names. New composition, not learned.
"""
from itertools import product
import math,time,collections,hashlib,json
from . import terms as T, reasoning as R, projection as P, dependency_factorization as D, spaces as SP
class Unsupported(ValueError):pass
NODE_CAP=1_000_000
STATE_CAP=250_000
TRANS_CAP=5_000_000
LOCAL_CAP=300_000
OPS=frozenset(('const','param','var','index','add','sub','mul','neg','abs','mod','floordiv','pow','eq','ne','le','lt','and','or','not','if'))
def check(deadline):
    if time.monotonic()>=deadline:raise TimeoutError('residual composition deadline')
def desc(t,p):
    return P.descriptor(t,p)
def finite(d,p,cap=128):
    size=P.ground_size(d,p)
    if size>cap:raise Unsupported('finite domain cap')
    g=tuple(T.fast(d)(p))
    if len(g)!=size or len(set(g))!=size or any(type(x) is not int for x in g):raise Unsupported('integer coordinate domain')
    return g
def static(t,p):
    if T.free_vars(t):raise Unsupported('nonstatic')
    if any(u.op not in OPS or u.op=='var' for u in T.walk(t)):raise Unsupported('static grammar')
    z=T.fast(t)(p)
    if type(z) not in (int,bool):raise Unsupported('not exact scalar')
    return z
def domain(t,p):
    o,a=t.op,t.args;perm=False;mapping=False
    if o=='dom_sequences':
        n=static(a[1],p)
        if type(n) is not int or not 0<=n<=128:raise Unsupported('sequence length')
        vals=finite(a[0],p,32);keys=tuple(range(n));ds=(vals,)*n
    elif o=='dom_permutations':
        vals=finite(a[0],p,18);n=len(vals);keys=tuple(range(n));ds=(vals,)*n;perm=True
    elif o=='dom_tuples':
        if len(a)>128:raise Unsupported('tuple length')
        ds=tuple(finite(d,p,32) for d in a);keys=tuple(range(len(ds)))
    elif o=='dom_functions':
        keys=finite(a[0],p);vals=finite(a[1],p,32);ds=(vals,)*len(keys);mapping=True
    elif o=='dom_colourings':
        keys=finite(a[0],p);k=static(a[1],p)
        if type(k) is not int or not 0<=k<=32:raise Unsupported('colour cap')
        ds=(tuple(range(k)),)*len(keys);mapping=True
    else:raise Unsupported('not finite indexed object')
    return keys,ds,perm,mapping
def simplify(t,p,q,env=None):
    # Exact constant folding after bound variables have been instantiated.
    # Reject opaque/unsupported syntax, all dynamic indexing, noninteger reads.
    env=env or {};o=t.op
    if o not in OPS:raise Unsupported('terminal '+o)
    if o=='var':
        if t.args[0] in env:return env[t.args[0]]
        if t.args[0]!=q:raise Unsupported('free foreign variable')
        return t
    if o=='const':
        if type(t.args[0]) not in (int,bool):raise Unsupported('constant type')
        return t
    if o=='param':return T.wrap(static(t,p))
    if o=='index':
        a,i=t.args
        if a.op!='var' or a.args[0]!=q:raise Unsupported('nested/dynamic read')
        k=simplify(i,p,q,env)
        if k.op!='const':raise Unsupported('dynamic index')
        k=k.args[0]
        if type(k) is not int:raise Unsupported('noninteger key')
        return T.Node('index',a,T.wrap(k))
    args=tuple(simplify(a,p,q,env) for a in t.args)
    z=T.Node(o,*args)
    if o=='pow' and (args[1].op!='const' or type(args[1].args[0]) is not int or not 0<=args[1].args[0]<=8):raise Unsupported('power cap')
    if all(a.op=='const' for a in args):
        v=[a.args[0] for a in args]
        if o in T.ARITH:r=T.ARITH[o](*v)
        elif o=='neg':r=-v[0]
        elif o=='abs':r=abs(v[0])
        elif o=='not':r=not v[0]
        elif o=='and':r=bool(v[0]) and bool(v[1])
        elif o=='or':r=bool(v[0]) or bool(v[1])
        elif o=='if':r=v[1] if v[0] else v[2]
        else:raise Unsupported('constant fold')
        if type(r) not in (int,bool):raise Unsupported('noninteger fold')
        return T.wrap(r)
    if o in ('and','or'):
        for x,y in (args,):
            if x.op=='const' and type(x.args[0]) is bool:
                if o=='and' and not x.args[0]:return T.wrap(False)
                if o=='or' and x.args[0]:return T.wrap(True)
                if y.op in ('eq','ne','lt','le','and','or','not'):return y
    return z
def atoms(t,p,q,deadline):
    seen=0
    def walk(u,env):
        nonlocal seen
        seen+=1
        if seen>NODE_CAP:raise Unsupported('instantiation cap')
        if seen%256==0:check(deadline)
        if u.op=='and':
            for a in u.args:yield from walk(a,env)
        elif u.op=='forall':
            v,d,b=u.args;name=v.args[0]
            if name==q or name in p or name in env:raise Unsupported('shadowed binder')
            g=finite(T.substitute_many(d,env),p)
            for x in g:yield from walk(b,dict(env,**{name:T.wrap(x)}))
        else:yield (u,env)
    yield from walk(t,{})
def read_scope(a,q,ix):
    scope=set()
    def visit(u):
        access=D.access(u,frozenset())
        if access is not None:
            kind,name,path=access
            if kind!='var' or name!=q or len(path)!=1 or path[0] not in ix:raise Unsupported('unsupported access')
            scope.add(ix[path[0]]);return
        for v in u.args:
            if isinstance(v,T.Node):visit(v)
    visit(a)
    return tuple(sorted(scope))
def object_for(keys,mapping,inds,row):
    vals=[None]*len(keys)
    for i,v in zip(inds,row):vals[i]=v
    return SP.FrozenMap(zip(keys,vals)) if mapping else tuple(vals)
def additive_atom(a,env,p,q,keys,ds,mapping,ix,deadline):
    # A quantified sum/count of univariate functions is just a collection
    # of local contributions; group partial objects by these totals.
    if a.op not in ('eq','le','lt'):return None
    agg,target=a.args
    if agg.op not in ('count','total'):return None
    limit=simplify(target,p,q,env)
    if limit.op!='const' or type(limit.args[0]) is not int:raise Unsupported('additive threshold')
    lim=limit.args[0]-(a.op=='lt')
    if not 0<=lim<=100000:raise Unsupported('additive threshold cap')
    v,dom=agg.args[:2];name=v.args[0]
    if name in (*env,q,*p):raise Unsupported('aggregate shadowing')
    vals=finite(T.substitute_many(dom,env),p)
    score=agg.args[2] if agg.op=='total' else T.wrap(1)
    cond=agg.args[-1]
    table=[dict.fromkeys(d,0) for d in ds];constant=0
    for x in vals:
        check(deadline);e=dict(env,**{name:T.wrap(x)})
        ss=simplify(score,p,q,e);cc=simplify(cond,p,q,e)
        scope=tuple(sorted(set(read_scope(ss,q,ix)+read_scope(cc,q,ix))))
        if len(scope)>1:raise Unsupported('aggregate with multivariate contribution')
        sf,cf=T.fast(ss),T.fast(cc)
        rows=ds[scope[0]] if scope else (None,)
        for y in rows:
            obj=object_for(keys,mapping,scope,(y,));ctx=dict(p,**{q:obj})
            b=cf(ctx)
            if type(b) is not bool:raise Unsupported('aggregate predicate type')
            r=sf(ctx) if b else 0
            if type(r) is not int or not 0<=r<=100000:raise Unsupported('nonnegative integer aggregate')
            if not scope:constant+=r
            else:table[scope[0]][y]+=r
    return ('eq' if a.op=='eq' else 'le',lim,constant,table)
def factorize(descriptor,deadline):
    t=R.decode(descriptor['term']);p=descriptor['parameters']
    if desc(t,p)!=descriptor or t.op not in ('count','exists','forall'):raise Unsupported('indexed count/decision only')
    q=t.args[0].args[0]
    if q in p or t.args[0].op!='var':raise Unsupported('binder')
    keys,ds,perm,mapping=domain(t.args[1],p);ix={k:i for i,k in enumerate(keys)}
    if math.prod(len(d) for d in ds)==0:return keys,ds,perm,[],True,0,[]
    factors={};evaluations=0;checked=0;false=False;additives=[]
    for raw,env in atoms(t.args[-1],p,q,deadline):
        agg=additive_atom(raw,env,p,q,keys,ds,mapping,ix,deadline)
        if agg is not None:
            if len(additives)>=8:raise Unsupported('aggregate count cap')
            additives.append(agg);continue
        a=simplify(raw,p,q,env)
        if a.op=='const':
            if type(a.args[0]) is not bool:raise Unsupported('not Boolean')
            false|=not a.args[0];continue
        order=read_scope(a,q,ix)
        if not order:raise Unsupported('no scope')
        key=json.dumps((R.encode(a),order),separators=(',',':'))
        if key in factors:continue
        cert,_=D.discover(a)
        if cert is None:raise Unsupported('not exactly factorable')
        D.check(cert);checked+=1
        size=math.prod(len(ds[i]) for i in order)
        if size+evaluations>LOCAL_CAP:raise Unsupported('local factor table cap')
        fn=T.fast(a);allow=[]
        for row in product(*(ds[i] for i in order)):
            evaluations+=1
            if evaluations%256==0:check(deadline)
            v=fn(dict(p,**{q:object_for(keys,mapping,order,row)}))
            if type(v) is not bool:raise Unsupported('nonboolean local factor')
            if v:allow.append(row)
        factors[key]=(order,tuple(allow),size)
    unique=sorted(set((o,a) for o,a,n in factors.values() if len(a)!=n))
    return keys,ds,perm,unique,false,checked,additives
def compose(descriptor,deadline):
    t=R.decode(descriptor['term']);keys,ds,perm,factors,false,checked,additives=factorize(descriptor,deadline)
    n=len(keys);total=math.factorial(n) if perm else math.prod(map(len,ds))
    ends=[[] for _ in keys];last=list(range(n))
    for scope,allow in factors:
        j=max(scope);ends[j].append((scope,set(allow)))
        for i in scope:last[i]=max(last[i],j)
    initial=tuple(a[2] for a in additives);limits=tuple(a[1] for a in additives)
    states={((),0,initial):1};before=();trans=0;layers=[]
    if false or any(a>b for a,b in zip(initial,limits)):states={}
    value_ix={v:i for i,v in enumerate(ds[0])} if perm and n else {}
    for j,d in enumerate(ds):
        check(deadline)
        after=tuple(i for i in (*before,j) if last[i]>j)
        pos={i:k for k,i in enumerate((*before,j))}
        local=[(tuple(pos[i] for i in scope),allow) for scope,allow in ends[j]]
        keep=tuple(pos[i] for i in after);new=collections.defaultdict(int)
        choices={};prior_positions=tuple(sorted({k for ps,_ in local for k in ps if k<len(before)}))
        contrib={v:tuple(a[3][j][v] for a in additives) for v in d}
        for (old,used,totals),ways in states.items():
            key=tuple(old[k] for k in prior_positions)
            options=choices.get(key)
            if options is None:
                options=[]
                for v in d:
                    vals=(*old,v)
                    if all(tuple(vals[k] for k in ps) in allowed for ps,allowed in local):options.append(v)
                choices[key]=options
            for v in options:
                trans+=1
                if trans>TRANS_CAP:raise Unsupported('transition cap')
                if trans%4096==0:check(deadline)
                bit=1<<value_ix[v] if perm else 0
                if used&bit:continue
                sums=tuple(a+b for a,b in zip(totals,contrib[v])) if additives else ()
                if any(a>b for a,b in zip(sums,limits)):continue
                vals=(*old,v)
                new[(tuple(vals[k] for k in keep),used|bit,sums)]+=ways
        if len(new)>STATE_CAP:raise Unsupported('state cap')
        states=new;before=after
        layers.append([j,len(states),sum(states.values()),len(after)])
    count=sum(ways for (_,_,sums),ways in states.items() if all(a[0]!='eq' or v==a[1] for a,v in zip(additives,sums)))
    if not 0<=count<=total:raise ValueError('count outside domain')
    value=count if t.op=='count' else (count>0 if t.op=='exists' else count==total)
    return dict(kind='finite_residual_count_v1',descriptor=descriptor,total=total,count=count,value=value,
                factors=len(factors),additive_constraints=len(additives),dependency_expansions=checked,transitions=trans,layers=layers)
def verify(cert,deadline=float('inf')):
    if compose(cert['descriptor'],deadline)!=cert:raise ValueError('residual composition replay mismatch')
    return cert['value']
