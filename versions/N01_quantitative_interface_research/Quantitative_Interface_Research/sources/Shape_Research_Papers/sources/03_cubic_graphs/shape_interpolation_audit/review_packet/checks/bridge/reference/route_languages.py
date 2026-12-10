"""Exact finite route-language diagnostic; no random-graph inference."""
from canonical_segments import *

def make_segment(E,b,order,family):
    # Extend only prefixes of a chosen family through the first 4 layers;
    # close other branches immediately, then extend the common merged fact once.
    A=frozenset(order[:4]);U=frozenset().union(*family);g=min(map(len,family))
    nodes={};labels={};goal=None
    def add(j,D,g):
        label=(j,D,g)
        if label in labels:return labels[label]
        u=len(nodes);labels[label]=u;nodes[u]=(j,D,g,None);return u
    goal=add(4,delete(E,U),g)
    def build(j,P):
        if j==4 and P in family:return goal
        D=delete(E,P);u=add(j,D,len(P))
        if not any(Q&frozenset(order[:j])==P for Q in family) or j>=4:return u
        assert not isdead(D,frozenset(order[:j]));v=order[j]
        ch=(build(j+1,P),build(j+1,P|{v}));nodes[u]=(j,D,len(P),ch);return u
    r=build(0,frozenset());j,D,g,_=nodes[goal];v=order[j]
    nodes[goal]=(j,D,g,(add(j+1,D,g),add(j+1,delete(D,{v}),g+1)))
    verify_segment(E,b,order,nodes,r)
    return nodes,r,goal

def route_support(E,order,nodes,r):
    # Exact family, encoded here as a Python set of frozensets. Split on one
    # vertex then union all incoming contributions in topological layer order.
    V=vertices(E);m=len(V)-tau(E);allmax={I for I in subsets(V) if len(I)==m and not any(set(e)<=I for e in E)}
    supports={r:allmax}
    for u in sorted(nodes,key=lambda u:nodes[u][0]):
        j,D,g,ch=nodes[u];fam=supports.get(u,set())
        for I in fam:
            assert len(frozenset(order[:j])-I)==g or ch is None
        if ch:
            v=order[j]
            for k,w in enumerate(ch):
                new={I for I in fam if int(v not in I)==k}
                old=supports.setdefault(w,set());assert not old&new;old.update(new)
    # Direct independent check by walking every maximum set.
    direct={}
    for I in allmax:
        u=r
        while True:
            direct.setdefault(u,set()).add(I);j,D,g,ch=nodes[u]
            if ch is None:break
            u=ch[int(order[j] not in I)]
    assert all(supports.get(u,set())==direct.get(u,set()) for u in nodes)
    return supports,len(allmax)

if __name__=='__main__':
    E=frozenset({(0,3),(1,2),(4,5),(6,7),(0,4),(1,6)});order=tuple(range(8));b=tau(E)-1
    A=frozenset(range(4));F1={frozenset({0,1}),frozenset({2,3})};F2={frozenset({0,2}),frozenset({1,3})}
    assert b==3
    outputs=[]
    for F in (F1,F2):
        nodes,r,goal=make_segment(E,b,order,F)
        support,N=route_support(E,order,nodes,r);assert check_language(E,order,nodes,r)>0
        # Count actual max-set support, including exact suffix.
        mass=support[goal];counts={v:sum(v in P for P in F) for v in A}
        exact_suffix=sum(I-A=={4,6} for I in mass)
        outputs.append((nodes[goal][:3],counts,len(mass),exact_suffix,N))
    assert outputs[0][:2]==outputs[1][:2] and outputs[0][2:]==(5,1,9) and outputs[1][2:]==(4,0,9)
    print('Tight true instance: tau',tau(E),'LP',lp2(E)/2,'maximum sets',outputs[0][-1])
    print('identical normalized fact, prefix count and vertex marginals',outputs[0][:2])
    print('F1 maximum-set support',outputs[0][2],'with suffix {4,6}',outputs[0][3])
    print('F2 maximum-set support',outputs[1][2],'with suffix {4,6}',outputs[1][3])
    print('Both segment witnesses verified; all nondead closures have true residuals.')

# Exact boundary-count state for an unconditionally entered segment.
from collections import Counter

def boundary_counts(E,order,nodes,root):
    V=vertices(E);tables={root:Counter({(frozenset(),0):1})}
    for u in sorted(nodes,key=lambda u:nodes[u][0]):
        j,D,g,ch=nodes[u];T=tables.get(u,Counter())
        if ch is None:continue
        v=order[j];U=V-frozenset(order[:j+1]);N=vertices(incident(E,{v}))&U
        for (B,k),num in T.items():
            if v not in B:tables.setdefault(ch[0],Counter())[((B-{v})|N,k)]+=num
            tables.setdefault(ch[1],Counter())[(B-{v},k+1)]+=num
    return tables

def count_at(E,order,nodes,tables,u,target):
    j=nodes[u][0];U=vertices(E)-frozenset(order[:j]);ans=0
    for (B,k),num in tables.get(u,{}).items():
        # prefix independent-set size = j-k
        need=target-j+k
        if need<0:continue
        ans+=num*sum(len(S)==need and not any(set(e)<=S for e in E) for S in subsets(U-B))
    return ans

if __name__=='__main__':
    rng=Random(3403);checks=0;table_entries=0
    for i in range(100):
        E=complete_graph(4) if i%2==0 else frozenset((a,b) for a in range(3) for b in range(3,6))
        order=list(sorted(vertices(E)));rng.shuffle(order);b=tau(E)-1
        nodes,r,_=generate(E,b,order,rng,4);nodes,r=normalize(E,b,order,nodes,r)
        T=boundary_counts(E,order,nodes,r);table_entries+=sum(len(x) for x in T.values());V=vertices(E)
        exact=Counter()
        for I in subsets(V):
            if any(set(e)<=I for e in E):continue
            u=r
            while True:
                exact[u,len(I)]+=1;j,D,g,ch=nodes[u]
                if ch is None:break
                u=ch[int(order[j] not in I)]
        for u in nodes:
            for k in range(len(V)+1):
                assert count_at(E,order,nodes,T,u,k)==exact[u,k];checks+=1
    print('boundary-mask count replay: 100 normalized segments;',checks,'node/cardinality counts;',table_entries,'table entries')
