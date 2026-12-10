"""Live-state proof hypergraph: keeps AND obligations; relaxes segment context.
Local fact rule generator and exact three-node certificates for test graphs.
Not a full minimum DAG optimizer.
"""
from live_routes import *
DEAD=('dead',)

def branch_targets(s,v,take):
    _,D,J,c,h=s
    T=vertices(D)-J
    assert v in T or (v is None and h>0)
    A=J|({v} if v is not None else set())
    D0=delete(D,{v}) if take and v is not None else D
    out=set()
    for D1 in subsets(sorted(D0)):
        if any(set(e)<=A for e in D1):
            out.add(DEAD);continue
        J1=A&vertices(D1);T1=vertices(D1)-J1
        h1=h+len(T)-len(T1)-1
        Phi=vertices(incident(D1,J1))-J1
        H=delete(D1,J1|Phi)
        for c1 in range(c-int(take),len(Phi)+tau(H)):
            out.add(('f',D1,J1,c1,h1))
    return out

def fact_and_rules(s):
    if s==DEAD:return (((),('dead',)),)
    _,D,J,c,h=s;T,K,_,W,b,_,Phi=info(s)
    out=[]
    if not T and h==0:
        assert c<0
        return (((),('terminal',)),)
    out.append(((('i',delete(D,J|Phi),b),),('close',)))
    for v in list(sorted(T))+([None] if h else []):
        skip=branch_targets(s,v,False);take=branch_targets(s,v,True)
        for a in skip:
            for b in take:
                out.append((tuple(sorted({a,b},key=repr)),('extend',v)))
    return tuple(out)

def three_node_test(G):
    """Find a 3-node exact proof and certify no <=2-node quotient proof.
    Requires nonempty cubic graph, root tight and non-LP-closable.
    Under either composition convention (empty blocks allowed or not).
    """
    n=len(vertices(G));b=tau(G)-1
    assert all(len(incident(G,{v}))==3 for v in vertices(G))
    if lp2(G)>2*b:return (1,None)
    # One-node proof impossible; a two-node proof requires root's only
    # distinct child be a leaf. Weakening cannot raise LP; segment entry
    # is nondead and not terminal at layer zero; composition of a nonempty
    # graph needs >=2 distinct true child labels (two nonempty blocks or
    # one nonempty + empty); exact cubic children differ in budget.
    for v in sorted(vertices(G)):
        N=vertices(incident(G,{v}))-{v}
        E1=delete(G,{v});E2=delete(G,N|{v})
        if lp2(E1)>2*(b-1) and lp2(E2)>2*(b-3):
            return (3,(v,lp2(E1),b-1,lp2(E2),b-3))
    return (None,None)

if __name__=='__main__':
    import networkx as nx
    from experiment import edges
    m8=nx.cycle_graph(8);m8.add_edges_from((i,i+4) for i in range(4))
    for name,g in [('K4',nx.complete_graph(4)),('K33',nx.complete_bipartite_graph(3,3)),('prism',nx.circular_ladder_graph(3)),('cube',nx.cubical_graph()),('M8',m8),('Petersen',nx.petersen_graph()),('random10',nx.random_regular_graph(3,10,seed=32)),('random12',nx.random_regular_graph(3,12,seed=32))]:
        G=edges(g);print(name,'n',len(g),'alpha',len(g)-tau(G),'minimum',three_node_test(G))
