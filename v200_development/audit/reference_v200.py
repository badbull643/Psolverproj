"""Independent references, run only after all frozen solver arms finish.
No import of solver. Permutation reference uses direct constrained assignment,
subset reference uses graph deletion DP, sequences use direct prefix DP.
"""
import functools,itertools,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def permutations(n,edges,unary):
    # Literal independent assignment, memo only values required by later tests.
    prior=[[] for _ in range(n)];future=[-1]*n
    for i,j,p in edges:prior[j].append((i,p));future[i]=max(future[i],j)
    active=[tuple(i for i in range(k) if future[i]>=k) for k in range(n+1)]
    @functools.lru_cache(None)
    def go(k,used,env):
        if k==n:return 1
        d=dict(zip(active[k],env));z=0
        for v in range(n):
            if used>>v&1 or not unary(k,v) or not all(p(d[i],v) for i,p in prior[k]):continue
            d[k]=v;z+=go(k+1,used|1<<v,tuple(d[i] for i in active[k+1]))
        return z
    z=go(0,0,());go.cache_clear();return z
def independent(n,conflict,weight):
    neighbors=[sum(1<<j for j in range(n) if i!=j and conflict(i,j)) for i in range(n)]
    @functools.lru_cache(None)
    def go(mask):
        if not mask:return 0
        v=(mask&-mask).bit_length()-1;s=mask^(1<<v)
        return max(go(s),weight(v)+go(s&~neighbors[v]))
    z=go((1<<n)-1);go.cache_clear();return z
def sequences(n,values,edges,unary,kind):
    prior=[[] for _ in range(n)];future=[-1]*n
    for i,j,p in edges:prior[j].append((i,p));future[i]=max(future[i],j)
    active=[tuple(i for i in range(k) if future[i]>=k) for k in range(n+1)]
    @functools.lru_cache(None)
    def go(k,env):
        if k==n:return 1,0,0
        d=dict(zip(active[k],env));mass=total=0;maximum=None
        for v in values:
            if not unary(k,v) or not all(p(d[i],v) for i,p in prior[k]):continue
            d[k]=v;c,s,m=go(k+1,tuple(d[i] for i in active[k+1]))
            mass+=c;total+=s+v*c
            if c:maximum=v+m if maximum is None else max(maximum,v+m)
        return mass,total,maximum
    r=go(0,());go.cache_clear();return {'count':r[0],'total':r[1],'maximum':r[2],'exists':bool(r[0])}[kind]
def main():
    refs={}
    def put(i,v):refs[f'{i:02d}']=dict(answer=v)
    sep=lambda a,b:abs(a-b)>=3
    put(1,permutations(10,[(i,i+1,sep) for i in range(9)]+[(0,9,sep)],lambda i,v:i!=0 or v%2==0))
    put(2,permutations(11,[(i,i+1,sep) for i in range(10)],lambda i,v:(i!=0 or v<=4) and (i!=10 or v>=7)))
    put(3,permutations(11,[(i,i+4,sep) for i in range(7)]+[(3,7,lambda a,b:a+b<=8)],lambda i,v:True))
    put(4,permutations(10,[(i,i+1,sep if i%2==0 else lambda a,b:a+b<=12) for i in range(9)],lambda i,v:i!=0 or v<=5))
    put(5,independent(42,lambda a,b:abs(a-b) in (4,9,13),lambda x:1))
    put(6,independent(50,lambda a,b:abs(a-b) in (5,8,14),lambda x:1))
    put(7,independent(35,lambda a,b:abs(a-b) in (2,7,12),lambda x:1+x%5))
    put(8,independent(35,lambda a,b:abs(a-b)==5 or a+b in (17,37),lambda x:1))
    unequal=lambda a,b:a!=b
    put(9,sequences(16,range(1,5),[(i,i+1,unequal) for i in range(15)]+[(i,i+4,unequal) for i in range(12)],lambda i,v:(i!=0 or v==1) and (i!=15 or v!=1),'count'))
    put(10,sequences(16,range(1,5),[(i,i+1,unequal) for i in range(15)]+[(i,i+3,lambda a,b:a+b<=5) for i in range(13)],lambda i,v:True,'maximum'))
    put(11,sequences(12,range(-1,3),[(i,i+3,unequal) for i in range(9)]+[(0,11,lambda a,b:a+b<=1)],lambda i,v:True,'total'))
    put(12,sequences(15,range(2),[(i,i+1,unequal) for i in range(14)]+[(0,14,unequal)],lambda i,v:True,'exists'))
    put(13,sum(x+y<=12 or y+z==23 for x,y,z in itertools.product(range(31),repeat=3)))
    put(14,27) # square nonnegative, x=-3 attains
    put(15,sum(sum(q)==18 and q[0]!=q[-1] for q in itertools.product(range(1,5),repeat=8)))
    put(16,sum(3*x*x+2*y*y<=653 and (x+y)%7==0 for x,y in itertools.product(range(-100,101),repeat=2)))
    (ROOT/'cases/v200_references.json').write_text(json.dumps(refs,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
