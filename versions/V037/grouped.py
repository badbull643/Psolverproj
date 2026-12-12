from engine import *
cases=[r for r in json.load(open('cases.json')) if r[0].startswith('load')][:10]
out=[]
for k in (4,64):
    for s,C,b,I,w in cases:
        expected=raw(C,b,I,w)[0]*k
        for mode in ('rank','coordinate'):
            L=C*k;W=w*k;t=clock()
            unique={}
            for j,v in enumerate(L):unique.setdefault(v,[]).append(j)
            groups=list(unique.values())
            weights=[sum(W[i] for i in group) for group in groups]
            r=solve(list(unique),b,I,weights,mode,mode=='rank')
            assert r[0]==expected
            if mode=='rank':
                def expand(P):
                    if type(P)==dict:return P
                    H,f,l,h,m,z=P
                    V=[i for j in H for i in groups[j]]
                    old=sum(1<<i for j,g in enumerate(groups) if m>>j&1 for i in g)
                    return [V,f,expand(l),expand(h),old,z]
                P=expand(r[4])
            dt=clock()-t
            if mode=='rank':
                for x in range(1<<len(C)):
                    u=P
                    while type(u)!=dict:
                        H,f,l,h,m,z=u
                        u=(l,h)[(sum(x>>i&1 for i in H)+(m&x).bit_count()+z)%2]
                    y=reduce(xor,(v for i,v in enumerate(C) if x>>i&1),b)
                    v=[(y&g).bit_count() for g in I['bins']]
                    assert v[u['out']]==min(v)
            out.append([s,k,mode,r[0],dt,r[3]])
    for mode in ('rank','coordinate'):
        L=[r for r in out if r[1:3]==[k,mode]]
        print(k,mode,sum(r[-2] for r in L),sum(r[-1] for r in L))
json.dump(out,open('grouped.json','w'))
