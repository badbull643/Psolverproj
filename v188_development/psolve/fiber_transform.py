"""Generate and execute a one-coordinate polynomial/affine fibre program.
A constraint is compiled from its arithmetic DAG to coefficients in a
chosen coordinate, with the other coordinates as parameters.  Intersect
its exact integer interval and congruence obligations; no fitting of
observed solutions. A polynomial score is summed by finite differences.
The checker reconstructs the selected program, not the discovery policy.
"""
import itertools,math
from . import transform_core as C,residual_unified as U,program_kernel as K
from fractions import Fraction

class Builder:
    def __init__(self,e,v):self.e=e;self.v=v;self.memo={};self.z=e.lit(0);self.one=e.lit(1)
    def trim(self,a):
        while len(a)>1 and a[-1]==self.z:a.pop()
        return a
    def add(self,a,b,sign=1):
        e=self.e
        r=[e.op('add',a[i] if i<len(a) else self.z,e.op('mul',e.lit(sign),b[i]) if i<len(b) else self.z) for i in range(max(len(a),len(b)))]
        return self.trim(r)
    def mul(self,a,b):
        self.e.m.pay('coefficient_product',len(a)*len(b))
        e=self.e;r=[self.z]*(len(a)+len(b)-1)
        for i,x in enumerate(a):
            for j,y in enumerate(b):r[i+j]=e.op('add',r[i+j],e.op('mul',x,y))
        return self.trim(r)
    def poly(self,i):
        if i in self.memo:return self.memo[i]
        e=self.e;e.m.pay('coefficient_node');o,a=e.nodes[i]
        if self.v not in e.deps[i]:r=[i]
        elif o=='slot':r=[self.z,self.one]
        elif o in ('add','mul'):
            r=[self.z] if o=='add' else [self.one]
            for j in a:r=(self.add if o=='add' else self.mul)(r,self.poly(j))
        elif o=='sub':r=self.add(self.poly(a[0]),self.poly(a[1]),-1)
        elif o in ('neg','num'):r=self.mul([e.lit(-1 if o=='neg' else 1)],self.poly(a[0]))
        elif o=='pow' and e.static(a[1]) and type(e.value(a[1])) is int and e.value(a[1])>=0:
            k=e.value(a[1]);r=[self.one];b=self.poly(a[0])
            while k:
                if k&1:r=self.mul(r,b)
                k//=2
                if k:b=self.mul(b,b)
        else:raise U.Unsupported('nonpolynomial coordinate')
        self.memo[i]=r;return r
    def affine(self,a,b=None):
        p=self.poly(a) if b is None else self.add(self.poly(a),self.poly(b),-1)
        if len(p)>2:raise U.Unsupported('nonaffine constraint')
        return p+[self.z]*(2-len(p))
    def plan(self,cs,s,kind):
        e=self.e;out=[]
        for i in cs:
            if self.v not in e.deps[i]:out.append(['guard',i]);continue
            o,a=e.nodes[i]
            if o=='bool' and e.nodes[a[0]][0] in ('eq','lt','le'):o,a=e.nodes[a[0]]
            if o=='eq':
                found=False
                for lhs,rhs in (a,a[::-1]):
                    op,args=e.nodes[lhs]
                    if op=='mod' and self.v not in e.deps[args[1]] and self.v not in e.deps[rhs]:
                        out.append(['mod',*self.affine(args[0]),args[1],rhs]);found=True;break
                if found:continue
            if o not in ('eq','lt','le'):raise U.Unsupported('nonaffine guard')
            out.append([o,*self.affine(*a)])
        p=self.poly(s) if s is not None else []
        if kind in ('minimum','maximum') and len(p)>2:raise U.Unsupported('nonaffine extremum')
        return dict(slot=self.v,guards=out,score=p)

def try_plans(e,c,s,kind):
    cs=C.factors(e,c)
    # Economic priority based on the eliminated cardinality. Remaining
    # domains are exact descriptors; reject only candidates whose minimum
    # possible row work cannot fit the live paid budget.
    n=math.prod(len(d) for d in e.slots)
    for v in sorted(range(len(e.slots)),key=lambda k:(-len(e.slots[k]),k)):
        d=e.slots[v]
        if not isinstance(d,range) or d.step!=1 or not d:continue
        outer=n//len(d)
        if outer*max(1,len(cs))>e.m.cap-e.m.paid:continue
        if len(d)<=max(2,len(cs)):continue
        try:yield Builder(e,v).plan(cs,s,kind)
        except U.Unsupported:continue

def crt(r,q,s,m):
    g=math.gcd(q,m)
    if (s-r)%g:return None
    t=m//g;k=((s-r)//g*pow(q//g,-1,t))%t if t>1 else 0
    q2=q*t;return (r+q*k)%q2,q2

def execute(e,plan,kind):
    v=plan['slot'];ds=e.slots;d=ds[v];m=e.m
    if not isinstance(d,range) or d.step!=1:raise K.Invalid('not arithmetic fibre')
    outer=[k for k in range(len(ds)) if k!=v];z=None if kind in ('minimum','maximum') else 0;stats=dict(rows=0,nonempty=0)
    for row in itertools.product(*(ds[k] for k in outer)):
        m.pay('fibre_row');stats['rows']+=1;env=dict(zip(outer,row));cache={};lo,hi=d.start,d.stop-1;r,q=0,1
        def val(i):return C.eval_node(e,i,env,cache)
        good=True
        for g in plan['guards']:
            m.pay('fibre_obligation');o,*a=g
            if o=='guard':
                if not val(a[0]):good=False;break
                continue
            b,k=map(lambda i:C.asint(val(i)),a[:2])
            if o=='mod':
                mod,res=map(lambda i:C.asint(val(i)),a[2:])
                if not mod or res%mod!=res:good=False;break
                mod=abs(mod);rhs=res-b;gg=math.gcd(k,mod)
                if rhs%gg:good=False;break
                mm=mod//gg;rr=rhs//gg*pow(k//gg,-1,mm)%mm if mm>1 else 0
                pair=crt(r,q,rr,mm)
                if pair is None:good=False;break
                r,q=pair
            elif o=='eq':
                if not k:
                    if b:good=False;break
                elif (-b)%k:good=False;break
                else:lo=max(lo,-b//k);hi=min(hi,-b//k)
            else:
                rhs=-b-(o=='lt')
                if not k:
                    if rhs<0:good=False;break
                elif k>0:hi=min(hi,rhs//k)
                else:lo=max(lo,-((-rhs)//k))
            if lo>hi:good=False;break
        if not good:continue
        first=lo+(r-lo)%q
        if first>hi:continue
        n=(hi-first)//q+1;stats['nonempty']+=1
        if kind in ('exists','forall'):return kind=='exists',stats
        if kind=='count':z+=n;continue
        coeff=[val(i) for i in plan['score']]
        if not all(C.exact(x) for x in coeff):raise U.Unsupported('inexact polynomial score')
        def f(x):
            t=0
            for a in reversed(coeff):m.pay('polynomial_instruction');t=t*x+a
            return t
        if kind=='total':
            # Sum Newton basis over t=0..n-1: sum binom(t,j)=binom(n,j+1).
            ys=[f(first+q*j) for j in range(len(coeff))];j=1
            while ys:
                m.pay('finite_difference',len(ys));z+=ys[0]*math.comb(n,j);j+=1
                ys=[b-a for a,b in zip(ys,ys[1:])]
        else:
            g=(min if kind=='minimum' else max);candidate=g(f(first),f(first+q*(n-1)));z=candidate if z is None else g(z,candidate)
    if kind in ('exists','forall'):return kind=='forall',stats
    if z is None:raise U.Unsupported('empty optimum')
    return z,stats
