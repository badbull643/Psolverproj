"""Independent reconstruction and full ranking of E2's finite word bank."""
from itertools import permutations,product
from collections import Counter
import json
def even(p):
    return sum(x>y for i,x in enumerate(p) for y in p[i+1:])%2==0
def build(S):
    def compose(p,q): return tuple(q[j] for j in p)
    ind={p:i for i,p in enumerate(S)}
    return [[ind[compose(p,q)] for q in S] for p in S]
def audit():
    S=[p for p in permutations(range(5)) if even(p)]
    T=build(S);n=len(S);V=range(n);a=S.index((1,2,3,4,0));I=[r.index(0) for r in T]
    classes=[frozenset(T[T[I[y]][x]][y] for y in V) for x in V]
    base=[(x==0,T[x][x]==0,T[T[x][x]][x]==0) for x in V]
    rows=[];labels='xXyYaA'
    for l in (2,3,4):
        for w in product(labels,repeat=l):
            if not ('x' in ''.join(w).lower() and 'a' in ''.join(w).lower()) or any(i==j.swapcase() for i,j in zip(w,w[1:])):continue
            f=[]
            for x in V:
                v=0
                for y in V:
                    D=dict(zip(labels,(x,I[x],y,I[y],a,I[a])));z=0
                    for c in w:z=T[z][D[c]]
                    v+=z==0
                f.append(v)
            refine=list(zip(base,f))
            gain=sum(base[x]==base[y] and f[x]!=f[y] for x in V for y in range(x))
            exact=all((refine[x]==refine[y])==(classes[x]==classes[y]) for x in V for y in range(x))
            rows.append(dict(position=len(rows)+1,word=''.join(w),gain=gain,exact=exact,sizes=sorted(Counter(refine).values())))
    return rows
if __name__=='__main__':
    rows=audit()
    with open('a5_full.json','w') as f:json.dump(rows,f)
    print(len(rows),rows[0],rows[407],max(rows,key=lambda r:r['gain']))
    print(Counter((r['gain'],r['exact']) for r in rows));print(next(r for r in rows if r['exact']))
