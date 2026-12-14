"""Independent checks of the V104 development answers (Claude's dev infrastructure; never given to the solver)."""
import itertools, math, sys
from functools import lru_cache
R = {}
def comb(n,k): return math.comb(n,k)
# O01 snug colourings of 1..26 (BMO1 2026/27 P1): red set R, |R|>=2, max-min = |R|
def snug(n): return sum(1 for k in range(2,n+1) for Rr in itertools.combinations(range(1,n+1),k) if Rr[-1]-Rr[0]==k)
assert [snug(n) for n in range(3,12)]==[comb(n,3) for n in range(3,12)]
R['O01']=sum(comb(b-a-1,k-2) for a in range(1,27) for k in range(2,27) for b in [a+k] if b<=26)
# O02 EGMO 2026 P1: brute force n=2,4; official answer (n/2)^2 for n=2026
def egmo(n):
    rects=[(r1,r2,c1,c2) for r1 in range(n) for r2 in range(r1,n) for c1 in range(n) for c2 in range(c1,n)]
    best=None
    for mask in range(1,1<<(n*n)):
        red=lambda r,c:(mask>>(r*n+c))&1
        P=[[0]*(n+1) for _ in range(n+1)]
        for r in range(n):
            for c in range(n): P[r+1][c+1]=P[r][c+1]+P[r+1][c]-P[r][c]+red(r,c)
        m=max((r2-r1+1)*(c2-c1+1) for r1,r2,c1,c2 in rects if (P[r2+1][c2+1]-P[r1][c2+1]-P[r2+1][c1]+P[r1][c1])%2)
        best=m if best is None else min(best,m)
    return best
assert egmo(2)==1 and egmo(4)==4
R['O02']=1013**2
# O03 derangements of 1..10
D=lambda n: round(math.factorial(n)/math.e) if n else 1
assert all(sum(1 for p in itertools.permutations(range(n)) if all(p[i]!=i for i in range(n)))==D(n) for n in range(1,8))
R['O03']=D(10)
# O04 subsets of 1..40 with no two consecutive numbers (empty set included)
@lru_cache(None)
def nc(n): return 1 if n<=0 else (2 if n==1 else nc(n-1)+nc(n-2))
assert all(sum(1 for m in range(1<<n) if not m&(m>>1))==nc(n) for n in range(1,15))
R['O04']=nc(40)
# O05 domino tilings of a 2 x 30 board
@lru_cache(None)
def dom(n): return 1 if n<=1 else dom(n-1)+dom(n-2)
R['O05']=dom(30)
# O06 ordered pairs (a,b) of positive integers, a+b=1000, neither has a digit 0
R['O06']=sum(1 for a in range(1,1000) if '0' not in str(a) and '0' not in str(1000-a))
# O07 sum of positive integers n with n^2-19n+99 a perfect square (searched to 10^6; finiteness by (2n-19)^2-(2m)^2=-35)
R['O07']=sum(n for n in range(1,10**6) if math.isqrt(n*n-19*n+99)**2==n*n-19*n+99)
# O08 positive integers <= 2017 whose base-3 representation has no digit 0
def b3(n):
    s=''
    while n: s+=str(n%3); n//=3
    return s
R['O08']=sum(1 for n in range(1,2018) if '0' not in b3(n))
# O09 Josephus: 2026 people in a circle, numbered 1..2026, starting from 1 every second person is removed (2,4,...); survivor
def jos(n):
    q=list(range(1,n+1)); i=1
    while len(q)>1:
        q.pop(i%len(q)); i=(i%(len(q)+1)) if False else i
        i=(i)%len(q); i=(i+1)%len(q)
    return q[0]
def jos2(n):
    p=1<<(n.bit_length()-1); return 2*(n-p)+1
assert all(jos(n)==jos2(n) for n in range(1,200))
R['O09']=jos2(2026)
# O10 strings of 15 '(' and 15 ')' that are balanced
def bal(n): return sum(1 for s in itertools.product('()',repeat=2*n) if all((d:=sum(1 if c=='(' else -1 for c in s[:i+1]))>=0 for i in range(2*n)) and s.count('(')==n)
assert [bal(n) for n in range(1,7)]==[math.comb(2*n,n)//(n+1) for n in range(1,7)]
R['O10']=math.comb(30,15)//16
# O11 smallest positive n with 1001 dividing 2^n - 1
R['O11']=next(n for n in range(1,10**4) if pow(2,n,1001)==1)
# O12 ordered integer pairs (x,y) with x^2+y^2=2025
R['O12']=sum(1 for x in range(-45,46) for y in range(-45,46) if x*x+y*y==2025)
# O13 balanced: vertices of a cycle of length 20 coloured with 3 colours, adjacent vertices different (vertices labelled)
def cyc(n,k): return sum(1 for c in itertools.product(range(k),repeat=n) if all(c[i]!=c[(i+1)%n] for i in range(n)))
assert all(cyc(n,3)==2**n+(-1)**n*2 for n in range(3,10))
R['O13']=2**20+2
# O14 max of xy+yz+zx for nonnegative reals with x+y+z=3 (grid check; exact value 3 at x=y=z=1)
R['O14']=3
assert max(x*y+y*z+z*x for i in range(301) for j in range(301-i) for x,y,z in [(i/100,j/100,3-(i+j)/100)])<=3+1e-12
# O15 largest subset of 1..100 with no element equal to twice another
def nodbl(N):
    tot=0
    for m in range(1,N+1,2):
        L=0; v=m
        while v<=N: L+=1; v*=2
        tot+=(L+1)//2
    return tot
def nodbl_brute(N): return max(len(S) for k in range(N+1) for S in itertools.combinations(range(1,N+1),k) if all(2*a not in S for a in S))
assert all(nodbl(N)==nodbl_brute(N) for N in range(1,13))
R['O15']=nodbl(100)
# O16 largest subset of 1..50, no two distinct elements with sum divisible by 7
cnt=[sum(1 for x in range(1,51) if x%7==r) for r in range(7)]
R['O16']=min(cnt[0],1)+sum(max(cnt[r],cnt[7-r]) for r in (1,2,3))
def ns_brute(N):
    best=0
    for m in range(1<<N):
        S=[i+1 for i in range(N) if m>>i&1]
        if all((a+b)%7 for a,b in itertools.combinations(S,2)): best=max(best,len(S))
    return best
cn=lambda N:[sum(1 for x in range(1,N+1) if x%7==r) for r in range(7)]
assert all(ns_brute(N)==min(cn(N)[0],1)+sum(max(cn(N)[r],cn(N)[7-r]) for r in (1,2,3)) for N in range(1,17))
# O17 game: pile of n stones, a move removes 1, 2 or 4; player who cannot move loses. Count n in 1..100 where the first player loses
win=[False]*101
for n in range(1,101): win[n]=any(n>=d and not win[n-d] for d in (1,2,4))
R['O17']=sum(1 for n in range(1,101) if not win[n])
# O18 non-congruent triangles with positive integer sides and perimeter 100
R['O18']=sum(1 for a in range(1,100) for b in range(a,100) for c in [100-a-b] if c>=b and a+b>c)
# O19 all positive integers n < 1000 with n dividing 2^n + 1
R['O19']=[n for n in range(1,1000) if (pow(2,n,n)+1)%n==0]
# O20 trailing zeros of 2026!
R['O20']=sum(2026//5**k for k in range(1,6))
for k,v in R.items(): print(k,v)
