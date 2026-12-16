"""Exact weighted quotient and conditional polynomial fibres (V208 prior)."""
import itertools,math
from . import base_objects as O,base_engine as B,compact as Q,compact_fibre as F,semantic as S,residual_unified as U
Invalid=B.Invalid
def fail(msg):raise U.Unsupported(msg)
def ci(a,x):return a.value(O.need(x,'term/const',1)[0])
def coordinate(a,x):return ci(a,x.args[1])
def polynomial(a,x,m):
    m.pay('symbolic_period_polynomial')
    if x.op=='term/const':return type(ci(a,x)) in (int,bool)
    if x.op=='term/index':return True
    if x.op in ('term/add','term/sub','term/neg','term/mul','term/pow'):
        return all(polynomial(a,q,m) for q in x.args)
    return False
def period(a,x,i,m):
    m.pay('symbolic_period_node')
    if x.op=='term/index':return None if coordinate(a,x)==i else 1
    if x.op=='term/const':return 1
    if x.op=='term/mod' and polynomial(a,x.args[0],m):
        p=ci(a,x.args[1])
        if type(p) is not int or p<=0:fail('invalid modulus')
        return p if period(a,x.args[0],i,m)!=1 else 1
    ps=[period(a,q,i,m) for q in x.args]
    return None if None in ps else math.lcm(*ps)
def setup(a,t,m):
    _,ds,ix,g,s=Q.component(a,t)
    for x in g.args+s.args:
        if not Q.scope(a,x,len(ds),m)<=set(ix):fail('foreign fibre factor')
    ps={}
    for i in ix:
        pp=[period(a,x,i,m) for x in g.args+s.args]
        ps[i]=None if None in pp else math.lcm(*pp)
    return ds,ix,g,s,ps
def width(ds,i,p):
    n=max(0,ds[i][1]-ds[i][0]+1)
    return n if p is None else min(n,p)
def choices(ds,i,p):
    lo,hi=ds[i]
    for j in range(lo,lo+width(ds,i,p)):
        yield j,1 if p is None else (hi-j)//p+1
def plan(a,t,m):
    ds,ix,g,s,ps=setup(a,t,m)
    # Choose exact elimination coordinate by outer weighted-cover size.
    def cost(i):
        m.pay('symbolic_fibre_plan')
        return math.prod(width(ds,j,ps[j]) for j in ix if j!=i),i
    _,i=min(cost(i) for i in ix)
    if math.prod(width(ds,j,ps[j]) for j in ix if j!=i)*4>min(40_000,m.cap-m.paid):fail('conditional outer cover allowance')
    if not any(ps[j] is not None and width(ds,j,ps[j])<max(0,ds[j][1]-ds[j][0]+1) for j in ix) and len(ix)==1:fail('no new quotient or conditional fibre')
    return a.atom(i)
def fibre(a,t,witness,m):
    cap=m.cap;m.cap=min(cap,m.paid+max(1000,(cap-m.paid)*3//4))
    try:return _fibre(a,t,witness,m)
    except U.Stop as e:
        if str(e)=='paid cap' and m.cap<cap:fail('conditional fibre trial allowance')
        raise
    finally:m.cap=cap
def _fibre(a,t,witness,m):
    ds,ix,g,s,ps=setup(a,t,m);i=witness.atom
    if type(i)is not int or i not in ix:fail('invalid eliminated coordinate')
    if any(ds[j][0]>ds[j][1] for j in ix):return 0,0
    outer=tuple(j for j in ix if j!=i)
    size=math.prod(width(ds,j,ps[j]) for j in outer)
    if size*4>min(40_000,m.cap-m.paid):fail('conditional outer cover allowance')
    z=[0]*len(ds);lo,hi=ds[i]
    deps={x:Q.scope(a,x,len(ds),m) for x in g.args+s.args}
    def v(x):return S.scalar(a,x,{'_compact':tuple(z)},m)
    def score():
        r=[v(x) for x in s.args]
        if any(type(y)is not int for y in r):fail('noninteger fibre score')
        return sum(r)
    def pcoeff(x):
        m.pay('symbolic_conditional_poly')
        o=x.op;q=x.args
        if o=='term/const':return [ci(a,x)]
        if o=='term/index':return [0,1] if coordinate(a,x)==i else [z[coordinate(a,x)]]
        if o=='term/neg':return [-c for c in pcoeff(q[0])]
        if o in ('term/add','term/sub','term/mul'):
            p,r=map(pcoeff,q)
            return F.mul_poly(p,r,m) if o=='term/mul' else F.add_poly(p,r,m,-1 if o=='term/sub' else 1)
        if o=='term/pow':
            p=pcoeff(q[0]);k=ci(a,q[1]);out=[1]
            for _ in range(k):out=F.mul_poly(out,p,m)
            return out
        if i not in Q.scope(a,x,len(ds),m):
            r=v(x)
            if type(r) not in (int,bool):fail('noninteger coefficient')
            return [r]
        fail('nonpolynomial conditional expression')
    def pcval(p,j):
        m.pay('symbolic_polynomial_residue',len(p));r=0
        for c in reversed(p):r=r*j+c
        return r
    def polynomial_cover():
        spans=[(lo,hi)];classes={(0,1)}
        for x in g.args:
            if i not in deps[x]:
                if not v(x):return 0,0
                continue
            if x.op not in ('term/eq','term/ne','term/le','term/lt'):fail('not conditional comparison')
            l,r=x.args
            if x.op=='term/eq' and (l.op=='term/mod' or r.op=='term/mod'):
                if r.op=='term/mod':l,r=r,l
                if i in Q.scope(a,r,len(ds),m):fail('variable residue target')
                q=ci(a,l.args[1]);target=v(r)
                if not 0<=target<q:return 0,0
                p=F.trim(pcoeff(l.args[0]))
                if len(p)<=2:
                    b=p[0];aa=p[1] if len(p)==2 else 0
                    d=math.gcd(aa,q);delta=target-b
                    if delta%d:return 0,0
                    k=q//d;res=[(((delta//d)*pow(aa//d,-1,k))%k if k>1 else 0,k)]
                else:
                    if q>m.cap-m.paid:fail('residue enumeration allowance')
                    res=[(j,q) for j in range(q) if pcval(p,j)%q==target]
                nxt=set()
                for u,w in classes:
                    for j,k in res:
                        a0=F.crt(u,w,j,k,m)
                        if a0 is not None:nxt.add(a0)
                classes=nxt
                if not classes:return 0,0
                continue
            p=F.add_poly(pcoeff(l),pcoeff(r),m,-1)
            allowed={'term/eq':{0},'term/ne':{-1,1},'term/le':{-1,0},'term/lt':{-1}}[x.op]
            spans=F.intersect(spans,[(l,h) for l,h,sign in F.signs(p,lo,hi,m) if sign in allowed],m)
            if not spans:return 0,0
        pol=[0]
        for x in s.args:pol=F.add_poly(pol,pcoeff(x),m)
        mass=total=0
        for r,q in classes:
            for l,h in spans:
                m.pay('symbolic_progression')
                first=l+(r-l)%q;n=max(0,(h-first)//q+1)
                if not n:continue
                mass+=n
                ys=[pcval(pol,first+q*k) for k in range(len(pol))]
                for k in range(1,len(pol)+1):
                    m.pay('symbolic_difference',len(ys));total+=ys[0]*math.comb(n,k)
                    ys=[v-u for u,v in zip(ys,ys[1:])]
        return mass,total
    total=mass=0
    # Only enumerate compressed residue representatives when the whole cover is
    # small; otherwise use exact polynomial/CRT slices of the final coordinate.
    periodic=ps[i] is not None and size*width(ds,i,ps[i])*12<=min(50_000,m.cap-m.paid)
    for row in itertools.product(*(choices(ds,j,ps[j]) for j in outer)):
        m.pay('symbolic_outer_row');wt=1
        for j,(v0,w) in zip(outer,row):z[j]=v0;wt*=w
        if periodic:
            n0=s0=0
            for j,w in choices(ds,i,ps[i]):
                m.pay('symbolic_residue_row');z[i]=j
                if all(v(x) for x in g.args):n0+=w;s0+=w*score()
        else:
            n0,s0=polynomial_cover()
        mass+=wt*n0;total+=wt*s0
    return mass,total
