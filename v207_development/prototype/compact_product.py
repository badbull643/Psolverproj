"""V207 development-only independent B checker for one compact denotation slice.
No legacy solver, no rule acquisition, no candidate scheduling. Exact univariate
integer-coordinate conjunction/additive factorization. Local fibre witnesses
either a checked arithmetic progression or a complete finite local cover.
This is a supplied contract prototype, not a frozen inference release.
"""
import math
from psolve import base_objects as O,base_engine as B,semantic as S
Invalid=B.Invalid
def fail(msg):raise Invalid(msg)
def flatten(x,op,m):
    m.pay('compact_factor_node')
    if x.op=='term/'+op:
        for q in x.args:yield from flatten(q,op,m)
    else:yield x
def closed(a,x,e,m):
    v=S.scalar(a,x,e,m)
    if type(v) is not int:fail('expected exact integer bound')
    return v
def scope(a,x,e,name,n,m,kind):
    """Check total integer/Boolean grammar and return exact coordinate support."""
    m.pay('compact_scope');op=x.op
    if op=='term/const':
        v=a.value(x.args[0])
        if type(v) not in (int,bool) or kind=='score' and type(v)is not int:fail('noninteger scalar')
        return set()
    if op=='term/param':
        v=e[x.args[0].atom]
        if type(v) not in (int,bool) or kind=='score' and type(v)is not int:fail('noninteger parameter')
        return set()
    if op=='term/index':
        q,j=O.need(x,op,2)
        if q.op!='term/var' or q.args[0].atom!=name or j.op not in ('term/const','term/param'):fail('noncoordinate access')
        i=closed(a,j,e,m)
        if not 0<=i<n:fail('foreign coordinate')
        return {i}
    arities={'term/add':2,'term/sub':2,'term/mul':2,'term/neg':1,'term/pow':2}
    if kind=='guard':arities.update({'term/mod':2,'term/abs':1,'term/eq':2,'term/ne':2,'term/lt':2,'term/le':2,'term/and':2,'term/or':2,'term/not':1})
    if op not in arities or len(x.args)!=arities[op]:fail('unsupported/partial compact term')
    if op in ('term/pow','term/mod'):
        if x.args[1].op not in ('term/const','term/param'):fail('nonstatic exponent/modulus')
        k=closed(a,x.args[1],e,m)
        if op=='term/pow' and not 0<=k<=64 or op=='term/mod' and k<=0:fail('partial or excessive arithmetic')
    return set().union(*(scope(a,q,e,name,n,m,kind) for q in x.args))
def children(a,t,m):
    x,env=O.need(t,'task/evaluate',2);e=a.value(env)
    if x.op not in ('term/count','term/total'):fail('not product aggregate')
    q,dom,*body=x.args;name=O.need(q,'term/var',1)[0].atom
    ds=O.need(dom,'term/dom_tuples')
    if not ds or name in e:fail('empty or shadowed coordinate binder')
    ranges=[]
    for d in ds:
        lo,hi=O.need(d,'term/dom_integers',2);ranges.append((closed(a,lo,e,m),closed(a,hi,e,m)))
    def groups(expr,op,kind):
        out=[[] for _ in ds]
        for f in flatten(expr,op,m):
            deps=scope(a,f,e,name,len(ds),m,kind)
            if len(deps)>1:fail('coupled factor outside this prototype')
            out[next(iter(deps),0)].append(f)
        return out
    g=groups(body[-1],'and','guard');s=groups(body[0],'add','score') if x.op=='term/total' else [[] for d in ds]
    return a.seq(*(B.req(a,'compact-component',x,env,a.atom(i),a.seq(*gs),a.seq(*ss),a.atom(lo),a.atom(hi))
        for i,(gs,ss,(lo,hi)) in enumerate(zip(g,s,ranges))))
def degree(x):
    op=x.op
    if op in ('term/const','term/param'):return 0
    if op=='term/index':return 1
    if op in ('term/add','term/sub'):return max(map(degree,x.args))
    if op=='term/mul':return sum(map(degree,x.args))
    if op=='term/neg':return degree(x.args[0])
    # Caller handles exponent using exact task environment.
    fail('unlowered degree')
def poly_degree(a,x,e,m):
    m.pay('compact_degree')
    if x.op=='term/pow':return poly_degree(a,x.args[0],e,m)*closed(a,x.args[1],e,m)
    if x.op in ('term/add','term/sub'):return max(poly_degree(a,q,e,m) for q in x.args)
    if x.op=='term/mul':return sum(poly_degree(a,q,e,m) for q in x.args)
    if x.op=='term/neg':return poly_degree(a,x.args[0],e,m)
    return degree(x)
def trim(p):
    p=list(p)
    while len(p)>1 and p[-1]==0:p.pop()
    return p
def add_poly(p,q,m,sign=1):
    k=max(len(p),len(q));m.pay('compact_coefficient_add',k)
    return trim([(p[i] if i<len(p) else 0)+sign*(q[i] if i<len(q) else 0) for i in range(k)])
def mul_poly(p,q,m):
    if len(p)+len(q)-2>64:fail('degree cap')
    m.pay('compact_coefficient_product',len(p)*len(q))
    out=[0]*(len(p)+len(q)-1)
    for i,x in enumerate(p):
        for j,y in enumerate(q):out[i+j]+=x*y
    return trim(out)
def coefficients(a,x,e,m):
    m.pay('compact_polynomial_node');op=x.op
    if op in ('term/const','term/param'):return [closed(a,x,e,m)]
    if op=='term/index':return [0,1]
    if op=='term/neg':return [-v for v in coefficients(a,x.args[0],e,m)]
    if op in ('term/add','term/sub','term/mul'):
        p,q=[coefficients(a,z,e,m) for z in x.args]
        return mul_poly(p,q,m) if op=='term/mul' else add_poly(p,q,m,-1 if op=='term/sub' else 1)
    if op=='term/pow':
        k=closed(a,x.args[1],e,m);p=coefficients(a,x.args[0],e,m);v=[1]
        for _ in range(k):v=mul_poly(v,p,m)
        return v
    fail('not an exact integer polynomial')
def signs(p,lo,hi,m):
    """Exact integer sign partition via finite differences (V189 prior).
    Difference sign certifies monotonicity on each edge run. Binary search
    locates sign changes; every integer point belongs to exactly one run."""
    p=trim(p)
    if lo>hi:return []
    def val(j):
        m.pay('compact_polynomial_value',len(p));v=0
        for c in reversed(p):v=v*j+c
        return v
    def sg(v):return (v>0)-(v<0)
    if len(p)==1 or lo==hi:return [(lo,hi,sg(val(lo)))]
    n=len(p);m.pay('compact_difference_coefficients',n*(n+1)//2)
    dp=[sum(p[k]*math.comb(k,j) for k in range(j+1,n)) for j in range(n-1)]
    out=[]
    for l,h,d in signs(dp,lo,hi-1,m):
        if d==0:out.append((l,h,sg(val(l))));continue
        def first(strict):
            a,b=l,h+1
            while a<b:
                k=(a+b)//2;z=d*val(k)
                if z>0 if strict else z>=0:b=k
                else:a=k+1
            return a
        k=first(False);j=first(True)
        if l<k:out.append((l,k-1,-d))
        if k<j:out.append((k,j-1,0))
        if j<=h:out.append((j,h,d))
    out.append((hi,hi,sg(val(hi))));return out
def intersect(spans,allowed,m):
    out=[];i=j=0
    while i<len(spans) and j<len(allowed):
        m.pay('compact_interval_intersection')
        a,b=spans[i];c,d=allowed[j];l,h=max(a,c),min(b,d)
        if l<=h:out.append((l,h))
        if b<d:i+=1
        else:j+=1
    return out
def crt(r,q,s,p,m):
    m.pay('compact_crt');g=math.gcd(q,p)
    if (s-r)%g:return None
    k=p//g;u=((s-r)//g*pow(q//g,-1,k))%k if k>1 else 0
    modulus=q*k;return (r+q*u)%modulus,modulus
def fibre(a,t,mode,m):
    x,env,idx,guards,scores,low,high=O.need(t,'task/compact-component',7)
    e=a.value(env);i=idx.atom;lo=low.atom;hi=high.atom
    var,dom,*body=x.args;name=var.args[0].atom;n=len(dom.args)
    def row(j):return {**e,name:tuple(j if k==i else 0 for k in range(n))}
    def val(c,j):return S.scalar(a,c,row(j),m)
    def score(j):
        vs=[val(c,j) for c in scores.args]
        if any(type(v)is not int for v in vs):fail('noninteger score')
        return sum(vs)
    if lo>hi:return (0,0)
    if mode=='enumerate':
        m.pay('compact_local_cover',hi-lo+1)
        mass=total=0
        for j in range(lo,hi+1):
            if all(bool(val(c,j)) for c in guards.args):mass+=1;total+=score(j)
        return mass,total
    if mode!='progression':fail('unknown fibre witness')
    r,q=0,1;spans=[(lo,hi)]
    for c in guards.args:
        deps=scope(a,c,e,name,n,m,'guard')
        if not deps:
            if not bool(val(c,lo)):return (0,0)
            continue
        if c.op not in ('term/eq','term/ne','term/le','term/lt'):fail('not polynomial/congruence guard')
        left,right=c.args
        if c.op=='term/eq' and (left.op=='term/mod' or right.op=='term/mod'):
            if right.op=='term/mod':left,right=right,left
            coord,mod=left.args
            if coord.op!='term/index' or scope(a,coord,e,name,n,m,'guard')!={i} or scope(a,right,e,name,n,m,'guard'):fail('foreign congruence')
            p=closed(a,mod,e,m);s=closed(a,right,e,m)
            if not 0<=s<p:return (0,0)
            ans=crt(r,q,s,p,m)
            if ans is None:return (0,0)
            r,q=ans;continue
        poly=add_poly(coefficients(a,left,e,m),coefficients(a,right,e,m),m,-1)
        allowed={'term/eq':{0},'term/ne':{-1,1},'term/le':{-1,0},'term/lt':{-1}}[c.op]
        spans=intersect(spans,[(l,h) for l,h,sign in signs(poly,lo,hi,m) if sign in allowed],m)
        if not spans:return (0,0)
    # Degree bound derived from syntax, NOT interpolation as a conjecture.
    deg=max((poly_degree(a,z,e,m) for z in scores.args),default=0)
    if deg>64:fail('degree cap')
    mass=total=0
    for l,h in spans:
        first=l+(r-l)%q;n0=max(0,(h-first)//q+1)
        if not n0:continue
        mass+=n0;ys=[score(first+q*k) for k in range(deg+1)]
        for k in range(1,deg+2):
            m.pay('compact_difference',len(ys));total+=ys[0]*math.comb(n0,k)
            ys=[v-u for u,v in zip(ys,ys[1:])]
    return mass,total

def check(a,t,w,m):
    task,b=O.need(w,'proof',2)
    if task is not t:fail('foreign task')
    if b.op!='proof/compact-product':fail('unknown compact root')
    ps,=O.need(b,b.op,1);cs=children(a,t,m)
    if ps.kind!='tuple' or len(ps.args)!=len(cs.args):fail('incomplete product cover')
    mass,total=1,0
    for c,p in zip(cs.args,ps.args):
        k,body=O.need(p,'proof',2)
        if k is not c:fail('foreign component')
        mode,=O.need(body,'proof/compact-fibre',1)
        if mode.kind!='atom':fail('invalid fibre witness')
        n,s=fibre(a,c,mode.atom,m);m.pay('compact_product_fold')
        mass,total=mass*n,total*n+s*mass
    return mass if t.args[0].op=='term/count' else total
def certificate(a,t,m,modes):
    cs=children(a,t,m)
    if len(cs.args)!=len(modes):fail('incomplete proposed modes')
    return B.proof(a,t,'compact-product',a.seq(*(B.proof(a,c,'compact-fibre',a.atom(mode)) for c,mode in zip(cs.args,modes))))
