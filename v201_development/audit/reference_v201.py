"""Independent reference implementation; execute only after all primary and diagnostic workers.
Finite cases use prefix DP and independent set deletion; real cases have
explicit separate exact polynomial support identities. No solver import.
"""
import itertools,functools,json
import sympy as sp
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def prefix(n,vals,edges,unary,weights,injective=False):
    prior=[[] for _ in range(n)];future=[-1]*n
    for i,j,fn in edges:prior[j].append((i,fn));future[i]=max(future[i],j)
    active=[tuple(i for i in range(k) if future[i]>=k) for k in range(n+1)]
    @functools.lru_cache(None)
    def go(k,used,env):
        if k==n:return 1,0,0,0
        d=dict(zip(active[k],env));mass=total=0;lo=hi=None
        for ix,v in enumerate(vals):
            if injective and used>>ix&1 or not unary(k,v) or not all(f(d[i],v) for i,f in prior[k]):continue
            d[k]=v;a,b,c,e=go(k+1,used|1<<ix if injective else 0,tuple(d[i] for i in active[k+1]))
            if a:
                w=weights(k,v);mass+=a;total+=b+a*w
                c+=w;e+=w;lo=c if lo is None else min(lo,c);hi=e if hi is None else max(hi,e)
        return mass,total,lo,hi
    v=go(0,0,());go.cache_clear();return v
def independent(n,conflict,weight):
    adj=[sum(1<<j for j in range(n) if i!=j and conflict(i,j)) for i in range(n)]
    @functools.lru_cache(None)
    def go(s):
        if not s:return 0
        v=(s&-s).bit_length()-1;r=s^(1<<v)
        return max(go(r),weight(v)+go(r&~adj[v]))
    z=go((1<<n)-1);go.cache_clear();return z
def support(xs,point,f,gs,mus,sign=1):
    # Independently form the global quadratic polynomial identity and prove
    # its nonnegative residual by exact principal minors. Constraints listed
    # directly from statements; feasible w and all guard multipliers checked.
    sub=dict(zip(xs,point))
    assert all(abs(x)<=7 for x in point)
    assert all(g.subs(sub)<=0 for g in gs)
    assert all(mu>=0 and (mu==0 or g.subs(sub)==0) for mu,g in zip(mus,gs))
    fstar=f.subs(sub)
    rem=sp.expand(fstar-f+sum(mu*g for mu,g in zip(mus,gs)))
    assert rem.subs(sub)==0 and all(sp.diff(rem,x).subs(sub)==0 for x in xs)
    H=sp.hessian(rem,xs)/2
    for k in range(1,len(xs)+1):
        for idx in itertools.combinations(range(len(xs)),k):assert H.extract(idx,idx).det()>=0
    v=sign*fstar;assert v.is_Rational
    return int(v) if v.q==1 else str(v)
def main():
    refs={}
    def put(i,v,method):refs[f'{i:02d}']=dict(answer=v,method=method)
    yes=lambda i,v:True;zero=lambda i,v:0
    sep=lambda a,b:abs(a-b)>=3
    put(1,prefix(11,range(11),[(i,i+1,sep) for i in range(10)]+[(0,10,sep)],lambda i,v:(i!=0 or v<=5) and (i!=10 or v%2==1),zero,True)[0],'independent prefix/value usage DP')
    put(2,prefix(9,range(9),[(i,i+2,lambda a,b:a+b!=7) for i in range(7)],yes,lambda i,v:(2 if i==0 else -3 if i==4 else 1 if i==8 else 0)*v,True)[1],'independent prefix DP with signed score')
    put(3,independent(38,lambda a,b:abs(a-b) in (4,7,11),lambda x:1+x%4),'exhaustive include/exclude deletion recurrence')
    put(4,prefix(14,range(4),[(i,i+1,lambda a,b:a!=b) for i in range(13)]+[(i,i+3,lambda a,b:a+b>=2) for i in range(11)],yes,lambda i,v:(i%3-1)*v)[2],'independent prefix minimum DP')
    put(5,prefix(11,range(11),[(i,i+5,lambda a,b:a<b) for i in range(6)],lambda i,v:i!=0 or v%2==1,zero,True)[0],'independent prefix/value usage DP')
    put(6,bool(prefix(17,range(2),[(i,i+1,lambda a,b:a!=b) for i in range(16)]+[(0,16,lambda a,b:a!=b)],yes,zero)[0]),'independent prefix DP')
    put(7,prefix(13,range(-2,2),[(i,i+4,lambda a,b:a!=b) for i in range(9)]+[(0,12,lambda a,b:a+b<=-1)],yes,lambda i,v:v)[1],'independent prefix signed mass/total DP')
    put(8,independent(40,lambda a,b:abs(a-b)==6 or a+b in (23,41),lambda x:2+x%5),'exhaustive include/exclude deletion recurrence')
    x,y,z,u=sp.symbols('x y z u');t=(x,y,z);r=(x,y,z,u);s=(x,y)
    put(9,support(t,(2,1,2),12*x+10*y+28*z,[x*x+y*y+z*z-9,2*(x-1)**2+(y+1)**2+3*z*z-18],[1,2]),'independent exact polynomial identity')
    put(10,support(r,(1,-1,2,1),10*x-2*y+12*z+12*u,[x*x+y*y+z*z+u*u-7,3*x*x+(y+2)**2+2*(z-1)**2+4*u*u-10],[2,1],-1),'independent exact polynomial identity')
    put(11,support(s,(2,-1),8*x-8*y,[x*x+y*y-5,2*(x-1)**2+3*y*y-5],[1,1]),'independent exact polynomial identity')
    put(12,support(t,(1,2,-1),12*x+16*y-12*z,[x*x+y*y+z*z-6,2*x*x+(y-1)**2+3*z*z-6,(x+y)**2+(z-1)**2+y*y-17],[1,1,1]),'independent exact polynomial identity')
    put(13,support(r,(1,2,1,-1),10*x+12*y+5*z-5*u,[x*x+y*y+z*z+u*u-7,2*x*x+y*y+3*(z-1)**2+2*(u+1)**2-6,z-u-2],[1,2,3]),'independent exact polynomial identity')
    put(14,support(s,(sp.Rational(1,2),sp.Rational(3,2)),4*x+48*y,[4*x*x+4*y*y-10,4*(x-1)**2+8*y*y-19],[2,1]),'independent exact polynomial identity')
    # Cauchy Schwarz: x+y+z<=sqrt(6) attained at all sqrt(2/3), second guard =4<100.
    put(15,'sqrt(6)','Cauchy-Schwarz inequality and feasible equality')
    put(16,support(t,(1,1,2),5*x+7*y+4*z,[x*x+y*y+z*z-6,2*x*x+y*y+z*z-50,x-1,y-1],[1,0,3,5]),'independent exact polynomial identity')
    put(17,sum(x+y==7 or x*x+z*z<=25 for x,y,z in itertools.product(range(-20,21),repeat=3)),'full literal enumeration')
    put(18,sum(i*i+j**3 for i in range(1,121) for j in range(-9,28)),'full literal sum')
    put(19,31,'nonnegative square attains zero at x=2')
    put(20,sum(sum(q)==14 and q[0]!=q[-1] for q in itertools.product(range(4),repeat=9)),'full literal enumeration')
    (ROOT/'cases/v201_references.json').write_text(json.dumps(refs,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
