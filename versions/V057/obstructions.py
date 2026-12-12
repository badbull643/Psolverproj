"""Partial-label test of the conflict-colouring argument, independent of the V57 bound."""
from core import *
from itertools import product
from collections import Counter
def minimum(M,moves):
    @lru_cache(None)
    def c(s):
        if s==0:return 0
        return min([99]+[1+c(s&~t) for t in moves if s&-s&t])
    return c(M)
def run():
    D=range(8);rows=[]
    for signed in (False,True):
        terms={sum(1<<i for i in D if sub(p,i) and not i&b) for p in D for b in D if not p&b and (signed or b==0)}
        C=Counter();higher=0
        for digits in product([0,1,2],repeat=8):
            M=sum(1<<j for j,d in enumerate(digits) if d==1)
            N=sum(1<<j for j,d in enumerate(digits) if d==2)
            if not M:continue
            moves=[];x=M
            while x:
                lo=7;hi=0 if signed else 7
                for j in bits(x):lo&=j;hi|=j
                if not any(sub(lo,i) and sub(i,hi) for i in bits(N)):moves.append(x)
                x=(x-1)&M
            a=minimum(M,moves);b=minimum(M,[t for t in terms if not t&N])
            assert a==b
            C[a]+=1
            if a>1 and all(x in moves for x in D8 if sub(x,M) and x.bit_count()<=2):higher+=1
        print('signed',signed,'minimum terms',sorted(C.items()),'higher-order only',higher)
    for m in range(3,11):
        top=(1<<m)-1;Y=[top^(1<<i) for i in range(m)]
        for x in range(1,1<<m):
            z=top
            for j in bits(x):z&=Y[j]
            assert (z==0)==(x==top)
    print('unbounded witness family checked 3..10')
    assert all(bool(u&1)==bool(u&1 and not u&2) for u in [0,1,2])
    assert bool(3&1)!=bool(3&1 and not 3&2)
    print('restricted access masks exclusion')
if __name__=='__main__':
    D8=range(1,256);t=now();run();save('obstructions_ns.json',now()-t)
