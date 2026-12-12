"""Post-comparison exact audits. The rational-function experiment uses a supplied identity template."""
from common import *
from itertools import product
from collections import Counter
from math import gcd,log,sqrt
from collision import polys,val
from fractions import Fraction as Q
def transform():
    # Check sum f_i^2 - 1 == (sum f_i - 1)^2 at z=(xy)^-1
    # by expanding the original equation over the six linear factors.
    def mul(U,V):
        C=Counter()
        for (i,j),a in U.items():
            for (k,l),b in V.items():C[i+k,j+l]+=a*b
        return C
    def many(L):
        out={(0,0):1}
        for x in L:out=mul(out,x)
        return out
    def lin(a,b):return [{(1,0):a,(0,0):b},{(0,1):a,(0,0):b},{(0,0):a,(1,1):b}]
    def identity(a,b,c,d):
        N=lin(a,b);D=lin(c,d);terms=[]
        for i in range(3):
            terms.append([N[i]]+[D[j] for j in range(3) if j!=i])
        # Pair sum minus single sum plus constant.
        r=many(D)
        for i in range(3):
            r.update(many([D[i]]+[N[j] for j in range(3) if j!=i]))
            r.subtract(many(terms[i]))
        return not any(r.values())
    A=[v for v in product(range(-4,5),repeat=4) if v[0]*v[3]!=v[1]*v[2] and gcd(*v)==1 and next(x for x in v if x)>0]
    R=[v for v in A if identity(*v)]
    assert set(R)=={(1,0,1,-1),(0,1,-1,1)}
    print('primitive Mobius maps',len(A),'passing',R)
def progression():
    H=json.loads(Path('cover.json').read_text())
    for h in H:
        m=h['m'];c=h['c'];k=h['k']
        for j in range(2,m+1,2):
            # Independent direct criterion, no reuse across c.
            works=all((d*d+4*c)%j>=k for d in range(1,j,2))
            assert works==(j==m)
        assert set(sum(h['blocked'].values(),[]))==set(range(1,k,2))
    print('least moduli verified',len(H))
    r=json.loads(Path('progression.json').read_text())
    m,a=r['m'],r['a']
    constraints=[(j,u) for j in range(4,m+1,4) for u in range(1,j,4) if gcd(j,u)==1]
    def floor(j,u):
        values={(d*d+4)%j for d in range(1,j,2)}
        return next(k for k in range(1,j+1) if k*u%j in values)
    first=next((j,u) for j,u in constraints if floor(j,u)>=13)
    assert first==(m,a)
    roots=[q for q in csv.DictReader(open('roots.csv')) if int(q['p'])%m==a and int(q['c'])==1]
    assert roots and all(int(t['k'])>=13 for t in roots)
    print('first progression',first,'matching primes through 5000',len(roots),'first',roots[0])
def independent():
    # Obtain largest factors directly by trial division instead of stripping all small primes at each bound.
    def largest(x):
        i=2;last=1
        while i*i<=x:
            while x%i==0:x//=i;last=i
            i+=1 if i==2 else 2
        return max(last,x)
    rows=list(csv.DictReader(open('frequency.csv')))
    for name,f,k in polys[:-1]:
        L=[largest(abs(val(f,n))) for n in range(1,2001)]
        for row in rows:
            if row['poly']!=name:continue
            N=int(row['N'])
            for B,t in zip([N,N*sqrt(log(N)),N*log(N)],['above_N','above_N_sqrtlog','above_N_log']):
                assert sum(x>B for x in L[:N])==int(row[t])
    print('largest factors independently checked',10000)
if __name__=='__main__':
    t=now();transform();progression();independent();save('audit_ns.json',now()-t)
