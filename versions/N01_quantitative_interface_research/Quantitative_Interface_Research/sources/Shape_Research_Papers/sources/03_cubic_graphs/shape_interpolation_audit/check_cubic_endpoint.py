"""Construct valid B/M/A proofs of relaxed cubic endpoint, and verify port optima independently."""
from check_diagonal import Proof,subsets,independent
from prior_check_interpolation import conflict
from itertools import combinations,product
from collections import Counter
from random import Random
import networkx as nx
R=Random(2026120403);C=Counter()

def cubic(G):
    H=nx.Graph();paths={};odd={};even={};fillers=[];ports={}
    for v in G:
        d=max(1,G.degree(v));p=tuple(range(len(H),len(H)+2*d-1));H.add_nodes_from(p);H.add_edges_from(zip(p,p[1:]));paths[v]=p;odd[v]=p[::2];even[v]=p[1::2]
        for j,u in enumerate(G[v]):ports[v,u]=p[2*j]
    for u,v in G.edges:H.add_edge(ports[u,v],ports[v,u])
    for v in list(H):
        for _ in range(3-H.degree(v)):
            p=tuple(range(len(H),len(H)+5));H.add_nodes_from(p);H.add_edges_from((p[a],p[b]) for a,b in combinations(range(4),2) if (a,b)!=(0,1));H.add_edges_from(((p[0],p[4]),(p[1],p[4]),(p[4],v)));fillers.append(p)
    assert set(dict(H.degree()).values())=={3};return H,paths,odd,even,fillers,ports

def endpoint(G,groups,exact_opt=False):
    H,paths,odd,even,fillers,ports=cubic(G);P=Proof(H)
    assert set().union(*map(set,groups))==set(G) and sum(map(len,groups))==len(G)
    for group in groups:assert all(G.has_edge(v,w) for v,w in combinations(group,2))
    def add(a,b):
        A,t,*_=P.lines[a];B,r,*_=P.lines[b];return P.add(A|B,t+r,'A',(a,b))
    def mono(a,W):return P.add(W,P.lines[a][1],'M',(a,))
    def path_bound(W):
        # Match consecutive vertices in each induced path component; singleton remainder.
        p=P.T
        for component in nx.connected_components(H.subgraph(W)):
            order=sorted(component) # consecutive path labels are integer intervals
            assert all(H.has_edge(u,v) for u,v in zip(order,order[1:]))
            for j in range(0,len(order),2):p=add(p,P.exact(frozenset(order[j:j+2])))
        assert P.lines[p][0]==W
        return p
    def group_bound(group):
        p=P.T;rest=[];Brest=0
        for v in group:
            V=frozenset(paths[v]);Wrest=frozenset().union(*(frozenset(paths[u]) for u in rest));assert P.lines[p][0]==Wrest
            d=len(odd[v]);Ws=[V|Wrest]
            for o in odd[v]:Ws.append(Ws[-1]-({o}|set(H[o])))
            assert not Ws[-1]&V
            q=P.T
            for u in rest:
                W=Ws[-1]&frozenset(paths[u]);assert not set(odd[u])<=W
                a=path_bound(W);assert P.lines[a][1]<=len(even[u]);q=add(q,a)
            assert P.lines[q][0]==Ws[-1] and P.lines[q][1]<=Brest
            for j in reversed(range(d)):
                o=odd[v][j];W=Ws[j];Wex=W-{o};a=path_bound(Wex&V);assert P.lines[a][1]<=d-j-1
                b=mono(p,Wex-V);e=add(a,b);t=max(P.lines[e][1],P.lines[q][1]+1);q=P.add(W,t,'B',(o,e,q));assert t<=Brest+d-j;C['group_branch_steps']+=1
            assert P.lines[q][0]==V|Wrest and P.lines[q][1]<=Brest+d
            p=q;rest.append(v);Brest+=d-1
        return p
    root=P.T
    for group in groups:root=add(root,group_bound(group))
    for f in fillers:
        p=P.exact(frozenset(f));assert P.lines[p][1]==2;root=add(root,p)
    baseline=sum(map(len,even.values()))+2*len(fillers);T=baseline+len(groups)
    assert P.lines[root][0]==frozenset(H) and P.lines[root][1]<=T
    if exact_opt:
        # Enumerate chosen port subsets, then solve each path locally by independent-set enumeration.
        choices=[]
        for v in G:
            vals={}
            for I in subsets(paths[v]):
                if independent(H,I):
                    key=I&set(odd[v]);vals[key]=max(vals.get(key,0),len(I))
            choices.append(list(vals.items()))
        best=0
        for entries in product(*choices):
            selected=set().union(*(p for p,_ in entries))
            if any(ports[u,v] in selected and ports[v,u] in selected for u,v in G.edges):continue
            best=max(best,sum(a for _,a in entries));C['port_assignments']+=1
        opt=max(len(I) for I in subsets(G) if independent(G,I));assert best==sum(map(len,even.values()))+opt;C['exact_optima']+=1
    C['cubic_graphs']+=1;C['cubic_vertices']+=len(H);C['proof_lines']+=len(P.lines);C['max_lines']=max(C['max_lines'],len(P.lines));C['max_vertices']=max(C['max_vertices'],len(H))
    return len(H),T,len(P.lines)

def partition(G):
    groups=[]
    for v in G:
        for W in groups:
            if all(G.has_edge(v,w) for w in W):W.append(v);break
        else:groups.append([v])
    return groups
if __name__=='__main__':
    for n in range(1,5):
        E=list(combinations(range(n),2))
        for mask in range(1<<len(E)):
            G=nx.Graph();G.add_nodes_from(range(n));G.add_edges_from(e for j,e in enumerate(E) if mask>>j&1);endpoint(G,partition(G),True)
    for n in range(5,9):
        for _ in range(8):
            G=nx.gnp_random_graph(n,.45,seed=R.randrange(10**8));endpoint(G,partition(G))
    for M,k,c in [(3,2,1),(3,3,1),(3,3,2),(4,3,2)]:
        G,A,labels,al,bo=conflict(M,k,c);groups={}
        for v in G:groups.setdefault(v[:3],[]).append(v)
        n,t,s=endpoint(G,list(groups.values()));print('conflict',M,k,c,'cubic_vertices',n,'endpoint',t,'proof_lines',s,flush=True);C['conflict_endpoints']+=1
    print('seed=2026120403');print('\n'.join(f'{k}={v}' for k,v in sorted(C.items())));print('ALL ASSERTIONS PASSED')
