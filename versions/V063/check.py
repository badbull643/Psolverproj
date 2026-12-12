from common import *
from fractions import Fraction as Q
from itertools import combinations,product
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sq(a):return dot(a,a)
def mid(a,b):return tuple(Q(x+y,2) for x,y in zip(a,b))
def geometry():
    # 36 integer points on a circle of radius 65.
    P=[(x,y) for x in range(-65,66) for y in range(-65,66) if x*x+y*y==65**2]
    count=other=0
    for a,b,c in combinations(P,3):
        cyc=((a,b,c),(b,c,a),(c,a,b))
        if not all(dot(sub(y,x),sub(z,x))>0 for x,y,z in cyc):continue
        H=add(add(a,b),c)
        assert all(dot(sub(H,x),sub(y,z))==0 for x,y,z in cyc)
        M=[mid(y,z) for _,y,z in cyc]
        def radii(p):return [sq(m)+sq(sub(p,m)) for m in M]
        R=radii(H)
        assert all(2*r==sq(H)+65**2 for r in R)
        assert all(dot(M[j],sub(y,z))==0 for j,(_,y,z) in enumerate(cyc))
        for delta in [(1,0),(0,1),(2,-3)]:
            T=radii(add(H,delta));assert len(set(T))>1
            assert all(T[i]-T[j]==-2*dot(delta,sub(M[i],M[j])) for i,j in combinations(range(3),2));other+=1
        count+=1
    return dict(points=len(P),acute=count,displaced=other)
def algebra():
    def validate(x,y,z):
        assert x*y*z==1 and 1 not in (x,y,z)
        T=[a/(a-1) for a in (x,y,z)]
        L=sum(a*a for a in T)-1;assert L==(sum(T)-1)**2
        return L==0
    for t in range(2,1002):assert validate(Q(-t*(t-1)),Q(-t,(t-1)**2),Q(t-1,t*t))
    R=sorted({Q(a,b) for a in range(-7,8) for b in range(1,8) if a and a!=b})
    q=[validate(x,y,1/(x*y)) for x,y in product(R,repeat=2) if x*y!=1]
    return dict(family=1000,grid=len(q),equality=sum(q))
def number():
    P=primes(5000)[1:];data=[]
    for p in P:
        for n in range(1,(p+1)//2):
            j=(-n*n)%p
            for c in range(j,33,p):
                if c==0:continue
                d=p-2*n;k,r=divmod(d*d+4*c,p);assert not r and k>=1
                ok=d*d>2*n
                if p>16*c*c+4*c or (c==1 and p>13):assert ok
                if c==1 and p%8==1:assert k%8==5 and d*d>10*n
                data.append(dict(c=c,p=p,n=n,d=d,k=k,passed=int(ok)))
    table('roots.csv',data)
    return dict(primes=len(P),roots=len(data),one=sum(q['c']==1 for q in data),small_exceptions=[q['p'] for q in data if q['c']==1 and not q['passed']])
if __name__=='__main__':
    results={};times={}
    for f in [geometry,algebra,number]:
        t=now();results[f.__name__]=f();times[f.__name__]=now()-t;print(results[f.__name__])
    save('checks.json',results);save('check_ns.json',times)
