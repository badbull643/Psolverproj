from collections import Counter,deque
from itertools import combinations_with_replacement
def masks(w):
    while w:
        a=w&-w;yield a;w-=a
def network(hist,counter,C):
    # Push integer flow through allowed-set type nodes and answer nodes.
    T=list(hist);h=len(T);B=list(counter);s=h+len(B);t=s+1;n=t+1
    cap=[{} for i in range(n)]
    def edge(i,j,c):
        cap[i][j]=c;cap[j][i]=0
    for i,w in enumerate(T):
        edge(s,i,hist[w])
        for b in masks(w):edge(i,h+b.bit_length()-1,hist[w])
    for j,b in enumerate(B):edge(h+j,t,counter[b])
    total=sum(hist.values())
    while total:
        parent=[-1]*n;parent[s]=s;Q=deque([s])
        while Q and parent[t]<0:
            u=Q.popleft()
            for v,z in cap[u].items():
                if z and parent[v]<0:parent[v]=u;Q.append(v)
        if parent[t]<0:return None
        z=total;v=t
        while v!=s:
            u=parent[v];z=min(z,cap[u][v]);v=u
        v=t
        while v!=s:
            u=parent[v];cap[u][v]-=z;cap[v][u]+=z;v=u
        total-=z;C['augment']+=1
    D={w:0 for w in T}
    for j,b in enumerate(B):
        start=h+j;seen={start};Q=deque([start])
        while Q:
            u=Q.popleft()
            for v,z in cap[u].items():
                if z and v<s and v not in seen:seen.add(v);Q.append(v)
        for i in range(h):
            if i in seen and T[i]&b:D[T[i]]|=b
    return D
def propagate(D,mode):
    p,m,Y=D;H=Counter(Y);B=[1<<i for i in range(m)];V=(1<<m)-1
    assert 0 not in H
    lo={b:H[b] for b in B};hi={b:sum(n for w,n in H.items() if b&w) for b in B}
    L=len(Y)//4
    S=[w for w in range(1,V) if mode=='hall' or w.bit_count()==1 or (V^w).bit_count()==1]
    h={w:sum(n for a,n in H.items() if not a&~w) for w in S} if mode!='flow' else {}
    ret={w:0 for w in H};K=Counter();trace=[]
    for a in combinations_with_replacement(B,4):
        K['tried']+=1;c={b:L*a.count(b) for b in B}
        if any(not lo[b]<=c[b]<=hi[b] for b in B):continue
        K['boxes']+=1
        if mode=='flow':
            F=network(H,c,K)
            if F is None:continue
        else:
            tight=[]
            for w in S:
                K['subsets']+=1
                z=sum(c[b] for b in masks(w))-h[w]
                if z<0:break
                if not z:tight.append(w)
            else:
                F={a:a for a in H}
                for w in tight:
                    for label in H:
                        if label&~w:F[label]&=~w
            if z<0:continue
        # For the interval relaxation, capacities must hold independently for
        # each proposed row. Some other rows may have no support in that vector.
        for w in H:ret[w]|=F[w]
        trace.append([list(c.values()),[F[w] for w in sorted(H)]])
    return [ret[w] for w in Y],trace,dict(K)
