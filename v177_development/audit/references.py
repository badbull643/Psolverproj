"""Independent reference computations, outside engine/runtime and after input
freeze. Never imported by the solver. Algebraic values analytic. Finite cases
use direct enumeration, combinatorial formulas, or separate specialized DPs.
"""
import itertools,math,collections,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def residues(lo,hi,m,k,r):
 return sum(( (hi-i)//m-(lo-1-i)//m ) for i in range(m) if pow(i,k,m)==r)
def pair_count(n,m,k):
 z=math.lcm(m,k);h=[n//z+(1 if 1<=r<=n%z else 0) for r in range(z)]
 return sum(h[i]*h[j] for i in range(z) for j in range(z) if (i+j)%m==0 and (i*j)%k==0)
def gap(n,gaps,op='count'):
 b=max(gaps);forbidden=sum(1<<(d-1) for d in gaps);limit=(1<<b)-1;st={0:1 if op=='count' else 0}
 for _ in range(n):
  new={}
  for mask,val in st.items():
   for x in (0,1):
    if x and mask&forbidden:continue
    k=((mask<<1)|x)&limit
    if op=='count':new[k]=new.get(k,0)+val
    else:new[k]=max(new.get(k,-1),val+x)
  st=new
 return sum(st.values()) if op=='count' else max(st.values())
def perm(n,d):
 st={(1<<j,j):1 for j in range(n)}
 for _ in range(1,n):
  new=collections.defaultdict(int)
  for (mask,last),v in st.items():
   for i in range(n):
    if not mask>>i&1 and abs(i-last)>=d:new[mask|1<<i,i]+=v
  st=new
 return sum(st.values())
def subsets(weights,cap,exact=False):
 dp=[1]+[0]*cap
 for w in weights:
  for j in range(cap,w-1,-1):dp[j]+=dp[j-w]
 return dp[cap] if exact else sum(dp)
def knapsack(weights,values,cap):
 dp=[0]*(cap+1)
 for w,v in zip(weights,values):
  for j in range(cap,w-1,-1):dp[j]=max(dp[j],dp[j-w]+v)
 return dp[-1]
def jobs(n,m,cap):
 return sum(math.factorial(n)//math.prod(math.factorial(x) for x in a) for a in itertools.product(range(cap+1),repeat=m) if sum(a)==n)
def grid(n,d2):
 # Row masks, check same row and last ceil(sqrt(d2))-1 rows exactly.
 masks=[m for m in range(1<<n) if all((i-j)**2>=d2 for i,j in itertools.combinations([i for i in range(n) if m>>i&1],2))]
 depth=math.isqrt(d2-1);compat={}
 for h in range(1,depth+1):
  for a in masks:
   for b in masks:
    compat[h,a,b]=all((i-j)**2+h*h>=d2 for i in range(n) for j in range(n) if a>>i&1 and b>>j&1)
 st={():0}
 for _ in range(n):
  nd={}
  for state,v in st.items():
   for row in masks:
    if all(compat[h,prev,row] for h,prev in enumerate(reversed(state),1)):
     k=(*state,row)[-depth:] if depth else ();nd[k]=max(nd.get(k,-1),v+row.bit_count())
  st=nd
 return max(st.values())
C={
'N1':sum(x%7==2 for x in range(-20,71)), 'N2':residues(1,2000003,17,3,4),'N3':pair_count(20000,11,7),'N4':residues(1,10000000,91,2,9),
'A1':13**3-9*14+81,'A2':max(-x*x+9*x-6 for x in range(-15,16)),'A3':26-9**2,'A4':5,
'C1':math.comb(15-5+1,5),'C2':gap(30,(1,3)),'C3':perm(12,3),'C4':subsets([x%6+1 for x in range(1,43)],25),
'G1':grid(4,4),'G2':grid(7,5),'G3':40,'G4':True,
'H1':math.ceil(39/3),'H2':7,'H3':gap(85,(2,5,9),'max'),'H4':gap(110,(7,12,19),'max'),
'L1':True,'L2':True,'L3':gap(55,(2,5)),'L4':True,
'S1':math.ceil(13/5),'S2':jobs(9,4,3),'S3':jobs(16,4,5),'S4':math.ceil(18/7),
'D1':max(i for i in range(26) if i*(i+1)//2<=23),'D2':knapsack([x%7+1 for x in range(1,66)],[x*x%11+1 for x in range(1,66)],50),'D3':subsets(list(range(1,36)),50,True),'D4':48//2+1
}
P={'N1':50,'N2':residues(1,999999,13,2,3),'A1':5-6**2,'A2':7*19+36,'C1':gap(32,(1,)),'C2':perm(9,2),'G1':grid(5,4),'G2':True,'H1':6,'H2':math.ceil(29/4),'L1':True,'L2':True,'S1':math.ceil(17/5),'S2':jobs(8,3,3),'D1':max(i for i in range(51) if i*(i+1)//2<=31),'D2':subsets(list(range(1,21)),20,True)}
# Real G3: Cauchy-Schwarz, attained at (24/5,32/5); G4 witness (3/2,1)
# with squared norm 13/4. A4 = x(x²-4)(x²-9), roots distinct.
# D4 max-set m gives disjoint conflicting pairs x and m-x; upper floor(m/2)+1.
# H2 residue cover gives upper 7; witness 0..6. Prose G2 (1,1).
print(C,P)
(ROOT/'references_fresh.json').write_text(json.dumps(dict(controlled=C,prose=P),indent=1)+'\n')
