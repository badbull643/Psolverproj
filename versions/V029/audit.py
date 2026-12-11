import json, itertools, time
from fractions import Fraction as Q
from collections import Counter
from sympy import Matrix

start=time.perf_counter()
cases=json.load(open('inputs.json'))
primary=json.load(open('raw.json'))
rank=json.load(open('rank.json'))
counts=Counter()
trials=0
improvements=[]
for name,n,outputs in cases:
    records=primary[name]
    P=[(a,c,b,d) for lo,hi in outputs for a,c in lo for b,d in hi]
    masks=records['skip'][0][0]
    assert all(set(records[m][0][0])==set(masks) for m in ['vertices','full','endpoint'])
    # Each pair of incompatible corners requires observing a differing coordinate.
    edges=set()
    corners=list(itertools.product([-1,1],repeat=n))
    for lo,hi in outputs:
        def values(forms,x):
            return [c+sum(i*j for i,j in zip(a,x)) for a,c in forms]
        lower=[max(values(lo,x)) for x in corners]
        upper=[min(values(hi,x)) for x in corners]
        for i,l in enumerate(lower):
            for j,u in enumerate(upper):
                if l>u:
                    edges.add(int(format(i^j,'0%db'%n)[::-1],2))
    for m in range(2**n):
        assert all(m&e for e in edges)==any(m&s==s for s in masks)
        trials+=1
    assert all(not any(m!=s and m&s==s for s in masks) for m in masks)
    kind,log,dt=rank[name]
    counts[kind]+=1
    assert (kind=='impossible')==(not masks)
    assert (kind=='zero')==(0 in masks)
    if not masks:
        continue
    for r,rows in records['linear'][0]:
        assert r==len(Matrix(rows).rref()[1])
        for (a,c,b,d),p in zip(P,rows):
            assert sum(abs(x-z)+abs(y-z) for x,y,z in zip(a,b,p))<=d-c
    active=[(a,c,b,d) for a,c,b,d in P if sum(abs(x) for x in a+b)>d-c]
    if kind=='multiple':
        assert {tuple(signs) for signs,_,_ in log}=={(1,)+s for s in itertools.product([1,-1],repeat=len(active)-1)}
    for signs,status,proof in log:
        counts[status]+=1
        z=list(map(Q,proof))
        if status=='yes':
            assert kind=='one'
            for i,((a,c,b,d),s) in enumerate(zip(active,signs)):
                t=z[n+i*(2*n+1)]
                assert t>=1 and sum(abs(x-s*z[j%n]/t) for j,x in enumerate(a+b))<=d-c
        else:
            assert status=='no' and min(z)>=0
            # Recover coefficients of the weighted sum directly from the dual blocks.
            offset=0
            direction=[0]*n
            for i,((a,c,b,d),s) in enumerate(zip(active,signs)):
                block=z[i*(4*n+2):(i+1)*(4*n+2)]
                offset-=block[0]
                scale=-block[0]+block[-1]*(c-d)
                for j,x in enumerate(a+b):
                    minus,plus=block[1+2*j:3+2*j]
                    assert plus+minus==block[-1]
                    direction[j%n]+=s*(minus-plus)
                    scale+=x*(plus-minus)
                assert scale==0,(name,i,block,scale,a,b,c,d)
            assert offset<0 and not any(direction)
    if kind=='one':
        assert log[-1][1]=='yes'
        size=min(m.bit_count() for m in masks)
        if size>1:
            improvements.append((name,size,log[-1][2][:n]))
print(counts,trials,improvements,sum(x[2] for x in rank.values()),time.perf_counter()-start)
