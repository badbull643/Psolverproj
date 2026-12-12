import json,time,resource
from collections import defaultdict,Counter
t=time.perf_counter()
D=json.load(open('cases.json'))
def verify(C,b,I,w,P):
    N=1<<len(C)
    # Directly evaluate input coordinates along the recorded path. Check row labels within their obligations.
    observed=0
    for x in range(N):
        p=P;seen=cost=0
        while isinstance(p,list):
            H,f,l,r,previous,shift=p;assert previous&~seen==0;v=((previous&x).bit_count()%2)^shift
            for i in H:
                assert not seen>>i&1
                seen|=1<<i;cost+=w[i];v^=x>>i&1
            p=r if v else l
        y=b
        for j,a in enumerate(C):
            if x>>j&1:y^=a
        if type(I)==list:
            assert len(p['out'])==len(I) and all(g&y&(1<<j) for j,g in zip(p["out"],I)),(s,x,y,p,I,C,b,P)
        else:
            V=[(g&y).bit_count() for g in I['bins']]
            assert V[p['out']]==min(V)
        observed=max(observed,cost)
    return observed,N
def cuts(P,C,J):
    if type(P)==dict:return
    H,f,l,r,_,_=P;K=set(J)-set(H)
    assert set(H)=={i for i in J if (C[i]&f).bit_count()%2}
    def span(U):
        S={0}
        for i in U:S|={x^C[i] for x in S}
        return S
    assert len(span(J))==2*len(span(K))
    for p in (l,r):cuts(p,C,K)
def graph(E):
    from functools import cache
    @cache
    def rec(E):
        if not E:return 0
        best=999
        for i,x in enumerate(E):
            todo=set(E)-{x}
            z=0
            while todo:
                S={todo.pop()};u=next(iter(S))
                while True:
                    L={y for y in todo if u&y}
                    if not L:break
                    S.update(L);todo-=L
                    for y in L:u|=y
                z=max(z,rec(tuple(sorted(S))))
            best=min(best,z+1)
        return best
    return rec(tuple(sorted(E)))
tot=defaultdict(Counter);gaps=[];count=0
for i,line in enumerate(open('raw.jsonl')):
    s,C,b,I,w=D[i];r=json.loads(line);assert s==r['name']
    group='old' if s.startswith('old') else 'loads' if s.startswith('load') else 'weighted' if s[0]=='w' else s[:2]
    st=tot[group];st['cases']+=1
    v=r['rank'][0];assert v==r['coordinate'][0] and v is not None
    if 'reference' in r:assert v==r['reference'][0];st['raw_s']+=r['reference'][2]
    if 'discard' in r:
        a=r['discard'][0];assert a>=v
        st['discard']+=1;st['discard_s']+=r['discard'][2]
        if a>v:gaps.append([s,C,b,w,v,a]);st['gap']+=1
        if all(x.bit_count()==2 for x in C):
            assert v==a
            if len(C)==len(set(C)) and set(w)=={1}:assert v==graph(C);st['graph']+=1
    P=r['rank'][4];cuts(P,C,set(range(len(C))))
    h,N=verify(C,b,I,w,P);assert h==v;st['replays']+=N
    for k in ['rank','coordinate']:
        st[k+'_states']+=r[k][1];st[k+'_tests']+=r[k][2];st[k+'_s']+=r[k][3]
    st['emit_s']+=r['rank'][5]
    count+=1
assert count==len(D)
for g,x in tot.items():print(g,x)
print('gaps',len(gaps),gaps[:5]);print('time rss',time.perf_counter()-t,resource.getrusage(0).ru_maxrss)
json.dump([tot,gaps],open('audit.json','w'))
