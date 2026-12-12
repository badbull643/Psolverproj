from engine import *
start=clock();examples=json.load(open('cases.json'));out=[]
for s,C,b,I,w in [r for r in examples if r[0].startswith('load')][:10]:
    for k in (4,64):
        expanded=C*k;cost=w*k
        st=clock();rank=solve(expanded,b,I,cost,'rank',True);exact=clock()-st
        st=clock();agg={}
        for v,p in zip(expanded,cost):agg[v]=agg.get(v,0)+p
        grouped=solve(list(agg),b,I,list(agg.values()),'coordinate')
        ref=clock()-st
        assert rank[0]==grouped[0]==k*raw(C,b,I,w)[0]
        # Replay all group XORs via one representative assignment and verify each
        # emitted measurement consumes every or no copy of each original bit.
        def audit(P,X):
            if type(P)==dict:return
            H,f,L,R,prior,shift=P
            assert not set(H)&X and all((j in H)==(j%len(C) in H) for j in range(len(expanded)))
            assert all((prior>>j&1)==(prior>>(j%len(C))&1) for j in range(len(expanded)))
            audit(L,X|set(H));audit(R,X|set(H))
        audit(rank[4],set())
        for x in range(1<<len(C)):
            P=rank[4]
            while type(P)!=dict:
                H,f,L,R,prior,shift=P
                P=(L,R)[(sum((x>>j)&1 for j in H)+(prior&x).bit_count()+shift)%2]
            y=reduce(xor,(a for j,a in enumerate(C) if x>>j&1),b)
            V=[(g&y).bit_count() for g in I['bins']];assert V[P['out']]==min(V)
        out.append([s,k,len(expanded),rank[:4],grouped,exact,ref])
json.dump(out,open('replicate.json','w'))
for k in (4,64):
    A=[r for r in out if r[1]==k]
    print(k,[sum(r[j] for r in A) for j in (5,6)],max(r[2] for r in A))
print('wall/rss',clock()-start,resource.getrusage(0).ru_maxrss)
