"""Independent post-run reference computations; NOT imported by any measured arm.
References are derived from statements, not from engine results or encodings."""
import json, math,itertools,collections,functools,time
from pathlib import Path
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import lil_matrix
import sympy as sp
ROOT=Path(__file__).resolve().parents[1]; rows=json.loads((ROOT/'cases/exposed/index.json').read_text()); P={r['id']:r['params'] for r in rows}
def rng(p):return range(p['lo'],p['hi']+1)
def residues(lo,hi,m):return [(hi-r)//m-(lo-1-r)//m for r in range(m)]
def ref(v,method,**extra):return dict(exact=True,answer=v,method=method,**extra)
def opt_ind(vertices,bad,limit=18):
    pairs=[(i,j) for i,j in itertools.combinations(range(len(vertices)),2) if bad(vertices[i],vertices[j])]
    n=len(vertices);mat=lil_matrix((len(pairs),n))
    for i,(a,b) in enumerate(pairs):mat[i,a]=mat[i,b]=1
    r=milp(-np.ones(n),integrality=np.ones(n),bounds=Bounds(0,1),constraints=LinearConstraint(mat.tocsr(),-np.inf,1),options={'time_limit':limit,'mip_rel_gap':0.0})
    witness=[vertices[i] for i,x in enumerate(r.x) if x>0.5] if r.x is not None else None
    assert witness is None or all(not bad(a,b) for a,b in itertools.combinations(witness,2))
    if r.status==0 and witness is not None and abs(r.fun+len(witness))<1e-5 and abs(r.fun-r.mip_dual_bound)<1e-5:
        return ref(len(witness),'independent SciPy HiGHS binary ILP (optimal; witness checked)',witness=witness,dual_bound=float(r.mip_dual_bound))
    return dict(exact=False,answer=None,method='independent ILP no proven optimum',witness=witness,lower=len(witness) if witness is not None else None,upper=math.floor(-r.mip_dual_bound+1e-6) if getattr(r,'mip_dual_bound',None) is not None else None,status=int(r.status),message=str(r.message))
def binary(n,dist):
    width=max(dist);mask=(1<<width)-1;dp={0:1}
    for _ in range(n):
        nxt=collections.Counter()
        for st,c in dp.items():
            nxt[(st<<1)&mask]+=c
            if not any(st>>(d-1)&1 for d in dist):nxt[((st<<1)|1)&mask]+=c
        dp=nxt
    return sum(dp.values())
def knapsack(items,cap):
    dp=[0]*(cap+1)
    for w,v in items:
        for i in range(cap,w-1,-1):dp[i]=max(dp[i],dp[i-w]+v)
    return dp[-1]
def solve(k,p):
    if k=='N1':return ref(residues(p['lo'],p['hi'],p['m'])[p['r']],'residue class count')
    if k=='N2':return ref(next(x for x in rng(p) if x%p['m']==p['r'] and x%p['k']==p['t']),'independent ascending enumeration')
    if k=='N3':
        c=residues(p['lo'],p['hi'],p['m']);return ref(sum(a*b for i,a in enumerate(c) for j,b in enumerate(c) if i*j%p['m']==p['r']),'residue-class product counts')
    if k=='N4':
        return ref(math.prod(e+1 for e in sp.factorint(p['n']).values()),'prime factorization divisor formula')
    if k=='N5':
        c=residues(p['lo'],p['hi'],p['m']);return ref(sum(a for i,a in enumerate(c) if i*i%p['m']==p['r']),'periodic residue count')
    if k=='N6':
        m=p['m']*p['k'];c=residues(p['lo'],p['hi'],m);ys=collections.Counter();yz=collections.Counter()
        for y,a in enumerate(c):
            ys[y%p['m']]+=a
            if y%p['k']==0:yz[y%p['m']]+=a
        return ref(sum(a*(ys if x%p['k']==0 else yz)[-x%p['m']] for x,a in enumerate(c)),'joint residue class counts')
    if k=='A1':
        x=sp.Symbol('x');r=sp.solve(x*x+p['a']*x-p['b'],x);return ref(sum(bool(v.is_integer and p['lo']<=v<=p['hi']) for v in r),'symbolic polynomial roots')
    if k=='A2':return ref(max(p['a']*x*x+p['b']*x+p['c'] for x in rng(p)),'independent integer enumeration')
    if k=='A3':
        ct=0
        for y in rng(p):
            r=p['b']-p['a']*y*y
            if r>=0 and math.isqrt(r)**2==r:ct+=sum(p['lo']<=x<=p['hi'] for x in {math.isqrt(r),-math.isqrt(r)})
        return ref(ct,'integer square check')
    if k=='A4':return ref(min((x-y)**2+(x+p['a']*y-p['b'])**2 for x,y in itertools.product(rng(p),repeat=2)),'independent integer enumeration')
    if k=='A5':
        x=sp.Symbol('x',real=True);f=x**4-p['a']*x*x+p['b'];vs=[p['lo'],p['hi']]+[v for v in sp.solve(sp.diff(f,x),x) if p['lo']<=v<=p['hi']]
        return ref(int(min(f.subs(x,v) for v in vs)),'derivative roots and endpoints')
    if k=='A6':
        x=sp.Symbol('x');f=sp.Poly(x**5-p['a']*x**3+p['b']*x,x);return ref(int(f.count_roots(p['lo'],p['hi'])),'exact symbolic distinct real root count')
    if k=='C1':return ref(math.comb(p['n'],p['k']),'binomial coefficient')
    if k=='C2':return ref(sum(sum(a)==p['t'] for a in itertools.combinations(rng(p),p['k'])),'independent combination enumeration')
    if k=='C3':return ref(binary(p['n'],[1]),'binary suffix dynamic programming')
    if k=='C4':return opt_ind(list(rng(p)),lambda a,b:a+b==p['t'])
    if k=='C5':
        n=p['hi']-p['lo']+1;full=(1<<n)-1;adj=[sum(1<<j for j in range(n) if abs(i-j)>=p['d']) for i in range(n)]
        @functools.lru_cache(None)
        def dp(mask,last):
            if mask==full:return 1
            choices=adj[last]&~mask;ct=0
            while choices:
                b=choices&-choices;choices^=b;ct+=dp(mask|b,b.bit_length()-1)
            return ct
        v=sum(dp(1<<i,i) for i in range(n));dp.cache_clear();return ref(v,'Hamilton path subset DP')
    if k=='C6':
        # For largest selected b, distinct pairs summing to b forbid simultaneous selection.
        # At most floor(b/2)+1 selected; upper half incl midpoint attains for even hi.
        b=p['hi'];w=list(range((b+1)//2,b+1));assert all(a+c!=d for a,c,d in itertools.permutations(w,3))
        return ref(len(w),'pair partition below largest selected element; explicit attaining upper-half witness',witness=w)
    if k=='G1':return ref(sum(x*x+y*y<=p['r2'] for x,y in itertools.product(rng(p),repeat=2)),'independent integer lattice enumeration')
    if k=='G2':
        pts=list(itertools.product(rng(p),repeat=2));return ref(sum(a!=b and sum((x-y)**2 for x,y in zip(a,b))==p['d2'] for a,b in itertools.product(pts,repeat=2)),'independent ordered lattice pair enumeration')
    if k=='G3':
        return ref(sum(max(0,min(p['hi'],(p['b']-x)//p['a'],p['d']-p['c']*x)-p['lo']+1) for x in rng(p)),'count integer y range for each x')
    if k=='G4':
        return opt_ind(list(itertools.product(rng(p),repeat=2)),lambda a,b:sum((x-y)**2 for x,y in zip(a,b))<p['d2'])
    if k=='G5':
        return ref(str(sp.sqrt(2*p['r2'])),'Cauchy-Schwarz bound; equal coordinates attain it within box')
    if k=='G6':
        pts=list(itertools.product(rng(p),repeat=2));w=[(x,y) for x,y in pts if (x+y)%2==0]
        assert not any(sum((x-y)**2 for x,y in zip(a,b)) in [p['a'],p['b']] for a,b in itertools.combinations(w,2))
        return ref(len(w),'checkerboard feasible; partition grid into adjacent pairs gives matching upper bound',witness=w)
    if k=='H1':return opt_ind(list(rng(p)),lambda a,b:abs(a-b) in [p['a'],p['b']])
    if k=='H2':
        n=p['hi']-p['lo']+1;return ref((p['k']-1)**n+(-1)**n*(p['k']-1),'cycle chromatic polynomial')
    if k=='H3':return opt_ind(list(rng(p)),lambda a,b:abs(a-b) in [p['a'],p['b'],p['c']])
    if k=='H4':return ref(p['k']*(p['k']-1)**(p['hi']-p['lo']),'path colourings formula')
    if k=='H5':
        w=list(range(p['lo'],p['hi']+1,2));assert all(abs(a-b) not in [p['a'],p['b'],p['c'],p['d']] for a,b in itertools.combinations(w,2))
        return ref(len(w),'pair matching from consecutive edges; even vertices attain upper',witness=w)
    if k=='H6':
        w=list(range(p['lo'],p['lo']+p['m']));assert all((a-b)%p['m']!=0 and abs(a-b)!=p['d'] for a,b in itertools.combinations(w,2))
        return ref(len(w),'residue classes are cliques; one from each class is feasible',witness=w)
    if k=='L1':return ref(2**(p['n']-2),'one fixed variable and one equality eliminate two free bits')
    if k=='L2':
        return ref(any(a[p['a']]+a[p['b']]+a[p['c']]==p['t'] and a[p['c']]+a[p['d']]==p['z'] for a in itertools.product(range(2),repeat=p['n'])),'independent Boolean enumeration')
    if k=='L3':
        return ref(sum(all(sum(x[i:i+3])==1 for i in range(p['n']-2)) for x in itertools.product(range(2),repeat=p['n'])),'independent Boolean enumeration')
    if k=='L4':
        dp={(None,0):1}
        for _ in range(p['n']):
            nxt=collections.Counter()
            for (last,s),ct in dp.items():
                for d in rng(p):
                    if d!=last:nxt[d,s+d]+=ct
            dp=nxt
        return ref(sum(ct for (_,s),ct in dp.items() if s==p['t']),'digit DP by last digit and sum')
    if k=='L5':return ref(binary(p['n'],[p['a'],p['b']]),'binary suffix DP')
    if k=='L6':return ref(bool(p['t']>=0 and 2*p['r2']<=p['t']**2),'Cauchy-Schwarz bounds x+y')
    if k=='S1':return ref(math.comb(p['n'],p['k']),'choose jobs on machine 1')
    if k=='S2':return ref(math.ceil(p['hi']/p['k']),'capacity counting lower bound and partition into batches')
    if k=='S3':return ref(knapsack([(i,1) for i in rng(p)],p['cap']),'0/1 knapsack DP')
    if k=='S4':return ref(math.ceil((p['hi']-p['lo']+1)/p['d']),'partition into consecutive groups, equally spaced feasible witness')
    if k=='S5':return opt_ind(list(rng(p)),lambda a,b:abs(a-b) in [p['a'],p['b']])
    if k=='S6':
        ans=0
        for a,b in itertools.product(range(p['cap']+1),repeat=2):
            c=p['n']-a-b
            if 0<=c<=p['cap']:ans+=math.comb(p['n'],a)*math.comb(p['n']-a,b)
        return ref(ans,'multinomial occupancy enumeration')
    if k=='D1':return ref(knapsack([(i,i) for i in rng(p)],p['cap']),'0/1 knapsack DP')
    if k=='D2':return ref(min(sum(x*x for x in a) for a in itertools.product(rng(p),repeat=3) if sum(a)==p['t']),'independent tuple enumeration')
    if k=='D3':return ref(knapsack([(i,i*i%p['m']+p['one']) for i in rng(p)],p['cap']),'0/1 knapsack DP')
    if k=='D4':return ref(p['m'],'residue clique partition; consecutive representatives attain bound')
    if k=='D5':return opt_ind(list(rng(p)),lambda a,b:abs(a-b) in [p['a'],p['b'],p['c']])
    if k=='D6':return ref(knapsack([(i%p['wm']+p['one'],i*i%p['vm']+p['one']) for i in rng(p)],p['cap']),'0/1 knapsack DP')
    raise KeyError(k)
if __name__=='__main__':
    out={}
    for k,p in P.items():
        t=time.monotonic()
        try:z=solve(k,p)
        except Exception as e:z=dict(exact=False,answer=None,error=repr(e))
        z['seconds']=time.monotonic()-t;out[k]=z
        print(k,z.get('answer'),z.get('exact'),round(z['seconds'],2),z.get('error',''),flush=True)
        (ROOT/'references.json').write_text(json.dumps(out,indent=1,sort_keys=True)+'\n')
