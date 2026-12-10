"""Independent diagonal compiler, exhaustive small graphs, relaxed lines and edit projection."""
from itertools import combinations
from functools import lru_cache
from collections import Counter
from random import Random
import networkx as nx
rng=Random(2026120401); stats=Counter()

def subsets(W):
    W=tuple(sorted(W)); return [frozenset(s) for r in range(len(W)+1) for s in combinations(W,r)]
def independent(G,W): return all(not G.has_edge(u,v) for u,v in combinations(W,2))
class Proof:
    def __init__(self,G):self.G=G;self.lines=[];self.T=self.add(frozenset(),0,'T',())
    def add(self,W,t,rule,args):
        W=frozenset(W);assert t>=0 and W<=set(self.G);L=self.lines
        assert all(j<len(L) for j in (args[1:] if rule=='B' else args))
        if rule=='T':assert not W and t==0
        elif rule=='M':assert W<=L[args[0]][0] and t>=L[args[0]][1]
        elif rule=='B':
            v,a,b=args;assert v in W and L[a][0]==W-{v} and L[b][0]==W-({v}|set(self.G[v])) and t==max(L[a][1],1+L[b][1])
        elif rule=='A':
            a,b=args;assert not L[a][0]&L[b][0] and W==L[a][0]|L[b][0] and t==L[a][1]+L[b][1]
        elif rule=='F':pass # checked against private maxima at compilation
        else:raise AssertionError(rule)
        L.append((W,t,rule,args));return len(L)-1
    @lru_cache(None)
    def exact(self,W):
        if not W:return self.T
        v=min(W);a=self.exact(W-{v});b=self.exact(W-({v}|set(self.G[v])));return self.add(W,max(self.lines[a][1],1+self.lines[b][1]),'B',(v,a,b))
    def project(self,U):
        Q=Proof(self.G.subgraph(U).copy());mp={self.T:Q.T}
        for l,(W,t,rule,args) in enumerate(self.lines):
            if l==self.T:continue
            V=W&U
            if rule=='B':
                v,a,b=args
                if v in U: z=Q.add(V,t,'B',(v,mp[a],mp[b]))
                else:z=Q.add(V,t,'M',(mp[a],))
            else:z=Q.add(V,t,rule,tuple(mp[a] for a in args))
            mp[l]=z
        stats['projected_lines']+=len(Q.lines)
        return Q,mp

def verify(P,A,labels,al,bo):
    """Construct actual shared binary gates; evaluate on extremal records independently."""
    G=P.G;R=frozenset(G)-A; n=len(G);records=al+bo;mask=(1<<len(records))-1
    # Inputs: minimal legal positive / maximal legal negative; arbitrary repeated labels allowed.
    xs={e:sum(1<<i for i,(_,X) in enumerate(records) if e in X) for e in set(labels.values())}
    wires=[0,mask];inp={e:len(wires)+j for j,e in enumerate(xs)};wires.extend(xs.values());base=len(wires)
    def gate(op,u,v):
        wires.append(wires[u]&wires[v] if op=='and' else wires[u]|wires[v]);return len(wires)-1
    def fold(op,L):
        L=list(L)
        if not L:return int(op=='and')
        a=L[0]
        for b in L[1:]:a=gate(op,a,b)
        return a
    for I,X in al:
        assert I<=A and independent(G,I)
        assert all(e in X for uv,e in labels.items() if uv&I)
    for I,Y in bo:
        assert I<=R and independent(G,I)
        assert all(e not in Y for uv,e in labels.items() if uv&I)
    caps=[];delta=[];matching=[]
    for W,t,rule,args in P.lines:
        a=max(len(I&W) for I,_ in al);b=max(len(I&W) for I,_ in bo)
        assert max(a,b)<=t
        if rule=='F':assert a+b<=t
        D=max(0,a+b-t);caps.append((a,b));delta.append(D)
        H=nx.Graph();H.add_nodes_from(W);H.add_edges_from(tuple(e) for e in labels if e<=W)
        m=len(nx.algorithms.bipartite.maximum_matching(H,top_nodes=W&A))//2
        assert D<=m;matching.append(m);stats['matching_bounds']+=1
    @lru_cache(None)
    def diag(l,i):
        W,t,rule,args=P.lines[l];j=t+1-i;assert i>=0 and j>=0
        a,b=caps[l]
        if i>a:return 0
        if j>b:return 1
        assert i>=1 and j>=1 and delta[l]>0
        if rule=='M':out=ask(args[0],i,j)
        elif rule=='B':
            v,e,f=args;leaves=[inp[labels[frozenset((v,u))]] for u in G[v] if u in W and ((v in A)!=(u in A))]
            if v in A:out=gate('or',ask(e,i,j),fold('and',[ask(f,i-1,j)]+leaves))
            else:out=gate('and',ask(e,i,j),fold('or',[ask(f,i,j-1)]+leaves))
        elif rule=='A':
            e,f=args;te=P.lines[e][1];tf=P.lines[f][1]
            out=fold('or',[gate('and',ask(e,z,max(0,te+1-z)),ask(f,i-z,max(0,tf+1-i+z))) for z in range(i+1)])
        else:raise AssertionError('nonconstant axiom')
        stats['active_states']+=1
        return out
    def ask(l,i,j):
        t=P.lines[l][1];assert min(i,j)>=0 and i+j>t
        a,b=caps[l]
        if i>a:return 0
        if j>b:return 1
        ii=min(i,t+1);jj=t+1-ii;assert 0<=jj<=j
        return diag(l,ii)
    for l,(W,t,rule,args) in enumerate(P.lines):
        a,b=caps[l]
        for i in range(a+2):
            for j in range(b+2):
                if i+j<=t:continue
                out=wires[ask(l,i,j)]
                for r,(I,_) in enumerate(records):
                    if r<len(al) and len(I&W)>=i:assert out>>r&1;stats['positive_checks']+=1
                    elif r>=len(al) and len(I&W)>=j:assert not(out>>r&1);stats['negative_checks']+=1
        stats['rule_'+rule]+=1
    gates=len(wires)-base
    assert gates<=(2*n+4)*sum(delta[l] for l,(_,_,r,_) in enumerate(P.lines) if r in ('B','A'))
    stats['gates']+=gates;stats['proof_lines']+=len(P.lines);stats['delta_sum']+=sum(delta);stats['matching_sum']+=sum(matching)

def records(G,A,labels):
    all_labels=set(labels.values());R=set(G)-A
    al=[(I,{e for uv,e in labels.items() if uv&I}) for I in subsets(A) if independent(G,I)]
    bo=[(I,all_labels-{e for uv,e in labels.items() if uv&I}) for I in subsets(R) if independent(G,I)]
    return al,bo

def run_graph(G,all_parts):
    W=frozenset(G);P=Proof(G);P.exact(W)
    for U in subsets(W):
        p=P.exact(U);t=P.lines[p][1];P.add(U,t+1,'M',(p,)) # deliberately loose
        P.add(frozenset(sorted(U)[::2]),t,'M',(p,)) # support restriction
        if len(U)>=2:
            V=frozenset(sorted(U)[::2]);a=P.exact(V);b=P.exact(U-V);P.add(U,P.lines[a][1]+P.lines[b][1],'A',(a,b))
    for A in all_parts:
        labels={frozenset((u,v)):i%3 for i,(u,v) in enumerate(G.edges) if (u in A)!=(v in A)}
        al,bo=records(G,A,labels);verify(P,A,labels,al,bo);stats['partition_systems']+=1
    stats['graphs']+=1

def edits():
    for n in range(3,8):
        for _ in range(12):
            G=nx.gnp_random_graph(n,.45,seed=rng.randrange(10**8));A=frozenset(range(n//2));labels={frozenset((u,v)):i for i,(u,v) in enumerate(G.edges) if (u in A)!=(v in A)};al,bo=records(G,A,labels)
            D=frozenset(rng.sample(range(n),rng.randrange(1,n)));U=frozenset(G)-D;H=G.copy()
            for u,v in combinations(G,2):
                if {u,v}&D and rng.random()<.5:
                    if H.has_edge(u,v):H.remove_edge(u,v)
                    else:H.add_edge(u,v)
            P=Proof(H);p=P.exact(frozenset(H));P.add(frozenset(H),P.lines[p][1]+1,'M',(p,));Q,mp=P.project(U)
            verify(Q,A&U,{e:l for e,l in labels.items() if e<=U},[(I&U,X) for I,X in al],[(I&U,Y) for I,Y in bo]);stats['edit_systems']+=1

def free_separable():
    for n in range(2,8):
        for _ in range(12):
            G=nx.gnp_random_graph(n,.45,seed=rng.randrange(10**8));A=frozenset(range(n//2));labels={frozenset((u,v)):i for i,(u,v) in enumerate(G.edges) if (u in A)!=(v in A)};al,bo=records(G,A,labels);P=Proof(G)
            free={}
            for W in subsets(G):
                a=max(len(I&W) for I,_ in al);b=max(len(I&W) for I,_ in bo);p=P.add(W,a+b,'F',());free[W]=p;P.add(W,a+b+1,'M',(p,))
            for W in subsets(G):
                if not W:continue
                v=min(W);e=free[W-{v}];f=free[W-({v}|set(G[v]))];P.add(W,max(P.lines[e][1],1+P.lines[f][1]),'B',(v,e,f))
                S=frozenset(sorted(W)[::2]);e=free[S];f=free[W-S];P.add(W,P.lines[e][1]+P.lines[f][1],'A',(e,f))
            P.exact(frozenset(G));verify(P,A,labels,al,bo);stats['free_separable_systems']+=1
if __name__=='__main__':
    for n in range(1,5):
        E=list(combinations(range(n),2))
        for m in range(1<<len(E)):
            G=nx.Graph();G.add_nodes_from(range(n));G.add_edges_from(e for j,e in enumerate(E) if m>>j&1);run_graph(G,subsets(G))
    for n in range(5,8):
        for _ in range(8):
            G=nx.gnp_random_graph(n,.5,seed=rng.randrange(10**8));run_graph(G,[frozenset(rng.sample(range(n),rng.randrange(n+1))) for _ in range(3)])
    edits();free_separable();print('seed=2026120401');print('\n'.join(f'{k}={v}' for k,v in sorted(stats.items())));print('ALL ASSERTIONS PASSED')
