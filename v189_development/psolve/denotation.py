"""Typed finite denotation and exact polynomial fibre algebra.

A goal is an aggregate over independent coordinate carriers, a predicate,
additive score and nonnegative multiplicity factors. All instructions
must preserve this denotation. Carrier indices are not problem labels.
"""
import math,itertools
from fractions import Fraction
from . import lazy_symbolic as S,lazy_reduce as V,transform_core as C,program_kernel as K,residual_unified as U,fiber_transform as F

def conjuncts(e,i):
    e.m.pay('conjunct_instruction');o,a=e.nodes[i]
    if o=='bool':return conjuncts(e,a[0])
    if o=='and':return [n for j in a for n in conjuncts(e,j)]
    return [i]

class Goal:
    def __init__(self,e,c,s,kind,live=None,weights=()):
        self.e=e;self.c=c;self.s=s;self.kind=kind
        self.live=tuple(sorted(range(len(e.slots)) if live is None else live));self.weights=tuple(weights)
        self.check()
    @classmethod
    def lower(cls,d,m):return cls(*S.lower(d,m))
    def check(self):
        e=self.e
        if len(set(self.live))!=len(self.live) or any(v<0 or v>=len(e.slots) for v in self.live):raise K.Invalid('invalid carrier')
        for i in [self.c,*self.weights]+([self.s] if self.s is not None else []):
            if not e.deps[i]<=set(self.live):raise K.Invalid('dangling coordinate')
        if self.kind not in ('count','total','exists','forall','minimum','maximum'):raise K.Invalid('aggregate')
    def size(self):return math.prod(len(self.e.slots[v]) for v in self.live)
    def project(self):
        if self.weights:raise K.Invalid('projection requires unweighted goal')
        n0=len(self.e.slots);p=S.Demands(self.e);c,s,w,live,trace=p.construct(self.c,self.s,self.kind)
        live=set(live)&(set(self.live)|set(range(n0,len(self.e.slots))))
        return Goal(self.e,c,s,self.kind,live,w),trace
    def factors(self):
        vm=V.VM(self.e,self.kind)
        return [('guard',i) for i in conjuncts(self.e,self.c)]+[('score',i) for i in vm.score_parts(self.s)]+[('mass',i) for i in self.weights]

def compile_expr(e,i,scope):
    """Data-only closure compilation, exact scalar operations. No eval/exec.
    Work meter charges compiled instruction creation and caller row steps."""
    rank={v:j for j,v in enumerate(scope)};cache={}
    def go(i):
        if i in cache:return cache[i]
        e.m.pay('compiled_instruction');o,a=e.nodes[i]
        if o=='lit':
            z=e.value(i);f=lambda row,z=z:z
        elif o=='slot':
            k=rank[a];f=lambda row,k=k:row[k]
        else:
            fs=tuple(go(j) for j in a)
            if o=='if':f=lambda row,fs=fs:fs[1](row) if fs[0](row) else fs[2](row)
            elif o=='index':f=lambda row,fs=fs:fs[0](row)[fs[1](row)]
            else:f=lambda row,o=o,fs=fs:K.fn(o,[g(row) for g in fs])
        cache[i]=f;return f
    return go(i)
def integer(x):
    if type(x) in (int,bool):return int(x)
    if isinstance(x,Fraction) and x.denominator==1:return x.numerator
    raise U.Unsupported('noninteger coefficient')

def poly_eval(p,x):
    z=0
    for a in reversed(p):z=z*x+a
    return z
def trim(p):
    p=list(p)
    while len(p)>1 and p[-1]==0:p.pop()
    return p
def difference(p,m):
    # f(x+1)-f(x): exact binomial coefficients, degree decreases.
    n=len(p);m.pay('difference_coefficients',n*(n+1)//2)
    return trim([sum(p[k]*math.comb(k,j) for k in range(j+1,n)) for j in range(n-1)] or [0])
def merge(intervals):
    out=[]
    for a,b in sorted(intervals):
        if a>b:continue
        if out and a<=out[-1][1]+1:out[-1]=(out[-1][0],max(b,out[-1][1]))
        else:out.append((a,b))
    return out
def intersect(a,b):
    out=[];i=j=0
    while i<len(a) and j<len(b):
        x,y=a[i];u,v=b[j];l,h=max(x,u),min(y,v)
        if l<=h:out.append((l,h))
        if y<v:i+=1
        else:j+=1
    return out
def signs(p,lo,hi,m):
    """Exact sign intervals on integers. Recursively partition finite
    differences into signs; then f is monotonic on each edge run.
    Binary searches find the first nonnegative and positive point."""
    p=trim(p)
    if lo>hi:return []
    def sign(x):return (x>0)-(x<0)
    def value(x):m.pay('polynomial_value',len(p));return poly_eval(p,x)
    if len(p)==1 or lo==hi:return [(lo,hi,sign(value(lo)))]
    edge=signs(difference(p,m),lo,hi-1,m);out=[]
    for a,b,d in edge:
        # Allocate edge run's points disjointly, last endpoint separately.
        if d==0:out.append((a,b,sign(value(a))));continue
        def first(pred):
            l,h=a,b+1
            while l<h:
                k=(l+h)//2
                if pred(d*value(k)):h=k
                else:l=k+1
            return l
        k=first(lambda z:z>=0);j=first(lambda z:z>0)
        if a<k:out.append((a,k-1,-d))
        if k<j:out.append((k,j-1,0))
        if j<=b:out.append((j,b,d))
    out.append((hi,hi,sign(value(hi))))
    return out

class Fibre:
    """Local fibre instruction: arbitrary integer polynomial comparisons,
    affine congruences, exact finite-difference sums. Can materialize a
    relation or reduce a component, without enumerating a dense domain."""
    def __init__(self,e,v,cs,s=None):
        self.e=e;self.v=v;self.b=F.Builder(e,v);self.guards=[];self.compiled={}
        d=e.slots[v]
        if not isinstance(d,range) or d.step!=1:raise U.Unsupported('not unit integer carrier')
        for i in cs:
            if v not in e.deps[i]:self.guards.append(('guard',i));continue
            o,a=e.nodes[i]
            if o=='bool':o,a=e.nodes[a[0]]
            if o=='eq':
                found=False
                for x,y in (a,a[::-1]):
                    op,args=e.nodes[x]
                    if op=='mod' and v not in e.deps[args[1]] and v not in e.deps[y]:
                        self.guards.append(('mod',self.b.affine(args[0]),args[1],y));found=True;break
                if found:continue
            if o not in ('eq','le','lt','ne'):raise U.Unsupported('not polynomial comparison')
            self.guards.append((o,self.b.add(self.b.poly(a[0]),self.b.poly(a[1]),-1)))
        self.score=self.b.poly(s) if s is not None else []
    def pieces(self,env):
        e=self.e;m=e.m;d=e.slots[self.v];cache={};spans=[(d.start,d.stop-1)] if d else [];r,q=0,1
        def val(i):
            if i in cache:return cache[i]
            if i not in self.compiled:
                scope=tuple(sorted(e.deps[i]));self.compiled[i]=(scope,compile_expr(e,i,scope))
            scope,fn=self.compiled[i];m.pay('fibre_coefficient');z=fn(tuple(env[k] for k in scope));cache[i]=z;return z
        for g in self.guards:
            m.pay('fibre_guard');o,*a=g
            if o=='guard':
                if not val(a[0]):return [],None
            elif o=='mod':
                b,k=map(lambda i:integer(val(i)),a[0]);mod,res=map(lambda i:integer(val(i)),a[1:])
                if not mod or res%mod!=res:return [],None
                mod=abs(mod);rhs=res-b;gg=math.gcd(k,mod)
                if rhs%gg:return [],None
                mm=mod//gg;rr=rhs//gg*pow(k//gg,-1,mm)%mm if mm>1 else 0
                pair=F.crt(r,q,rr,mm)
                if pair is None:return [],None
                r,q=pair
            else:
                p=trim([integer(val(i)) for i in a[0]])
                if len(p)<=2:
                    b=p[0];k=p[1] if len(p)>1 else 0
                    # Use exact affine closure without binary searches.
                    if k==0:
                        if not {'eq':b==0,'ne':b!=0,'le':b<=0,'lt':b<0}[o]:return [],None
                    elif o in ('eq','ne'):
                        if (-b)%k:
                            if o=='eq':return [],None
                        else:
                            x=(-b)//k;spans=intersect(spans,[(x,x)] if o=='eq' else [(d.start,x-1),(x+1,d.stop-1)])
                    else:
                        h=-b-(o=='lt')
                        spans=intersect(spans,[(d.start,h//k)] if k>0 else [(-((-h)//k),d.stop-1)])
                else:
                    z=[]
                    for l,h in spans:
                        z.extend((a,b) for a,b,s in signs(p,l,h,m) if {'eq':s==0,'ne':s!=0,'le':s<=0,'lt':s<0}[o])
                    spans=merge(z)
            if not spans:return [],None
        pieces=[]
        for l,h in spans:
            a=l+(r-l)%q
            if a<=h:pieces.append((a,q,(h-a)//q+1))
        return pieces,([val(i) for i in self.score] if self.score else [])
    def reduce(self,outer,kind):
        m=self.e.m;ds=self.e.slots
        if math.prod(len(ds[v]) for v in outer)>m.cap-m.paid:raise U.Unsupported('outer fibre rows exceed budget')
        ans=None if kind in ('minimum','maximum') else 0;stats={'rows':0,'pieces':0}
        for row in itertools.product(*(ds[v] for v in outer)):
            m.pay('fibre_row');stats['rows']+=1
            pieces,p=self.pieces(dict(zip(outer,row)));stats['pieces']+=len(pieces)
            for a,q,n in pieces:
                if kind in ('exists','forall'):return kind=='exists',stats
                if kind=='count':ans+=n
                elif kind=='total':
                    if not all(C.exact(x) for x in p):raise U.Unsupported('nonexact polynomial')
                    ys=[poly_eval(p,a+q*j) for j in range(len(p))];j=1
                    while ys:
                        m.pay('sum_coefficient',len(ys));ans+=ys[0]*math.comb(n,j);j+=1;ys=[b-a for a,b in zip(ys,ys[1:])]
                else:
                    if not all(C.exact(x) for x in p):raise U.Unsupported('nonexact polynomial')
                    # Discrete extrema: partition finite differences in t.
                    # Evaluate endpoints of every monotonic edge interval.
                    p=trim(p);cand={0,n-1}
                    if n>1 and len(p)>1:
                        tpoly=[sum(p[k]*math.comb(k,j)*a**(k-j)*q**j for k in range(j,len(p))) for j in range(len(p))]
                        for l,h,_ in signs(difference(tpoly,m),0,n-2,m):cand.update((l,h+1))
                    v=(min if kind=='minimum' else max)(poly_eval(p,a+q*t) for t in cand)
                    ans=v if ans is None else (min if kind=='minimum' else max)(ans,v)
        if kind in ('exists','forall'):return kind=='forall',stats
        if ans is None:raise U.Unsupported('empty optimum')
        return ans,stats
