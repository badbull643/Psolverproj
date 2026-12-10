"""Exact safe-group test, independent-set cores, and higher-order conflict control."""
from topology_first import *
from collections import defaultdict

def independence(E,V):return len(V)-tau(incident(E,V)-incident(E,vertices(E)-V))

def induced(E,V):return frozenset(e for e in E if set(e)<=V)
def alpha_on(E,V):return len(V)-tau(induced(E,V))
def independent(E,I):return not any(set(e)<=I for e in E)
def group_test(E,b,A,prefixes):
    V=vertices(E);U=V-A;K=A-frozenset().union(*prefixes);q=max(len(A-P) for P in prefixes)
    if not independent(E,K):return True
    Phi=vertices(incident(E,K))&U
    return q+alpha_on(E,U-Phi)<=len(V)-b-1

def core_cover(E,A,Xs,r):
    """minimum number of groups covering the distinct selected prefixes Xs.
    Each X has the same size, and is assumed feasible individually.
    Enumerate exact safe cores; direct set cover over the prefix family.
    """
    V=vertices(E);U=V-A;Xs=tuple(Xs);N=len(Xs);full=(1<<N)-1;options=set()
    for K in subsets(A):
        if not independent(E,K):continue
        Phi=vertices(incident(E,K))&U
        if alpha_on(E,U-Phi)>r:continue
        mask=sum(1<<i for i,X in enumerate(Xs) if K<=X)
        if mask:options.add(mask)
    @lru_cache(None)
    def opt(mask):
        if not mask:return 0
        bit=mask&-mask
        return 1+min(opt(mask&~z) for z in options if z&bit)
    return opt(full),len(options)

def direct_partition(E,A,Xs,r):
    U=vertices(E)-A
    def valid(group):
        K=frozenset.intersection(*group);Phi=vertices(incident(E,K))&U
        return alpha_on(E,U-Phi)<=r
    ans=len(Xs)
    for part in group_partitions(list(Xs)):
        if len(part)<ans and all(valid(grp) for grp in part):ans=len(part)
    return ans

if __name__=='__main__':
    E=frozenset({(0,1),(0,2),(0,6),(1,3),(1,5),(2,4),(2,7),(3,4),(3,5),(4,6),(5,7),(6,7)})
    V=vertices(E);A=frozenset({0,1,3,4,5,7});U=V-A;alpha=len(V)-tau(E);assert alpha==3
    Xs=tuple(map(frozenset,({0,4,5},{0,3,7},{1,4,7})))
    assert all(independent(E,X) and len(X)==alpha for X in Xs)
    assert all(group_test(E,tau(E)-1,A,[A-X for X in grp]) for grp in combinations(Xs,2))
    assert not group_test(E,tau(E)-1,A,[A-X for X in Xs]);assert core_cover(E,A,Xs,0)[0]==2
    print('8-vertex cubic control alpha',alpha,'A',sorted(A),'U',sorted(U),'prefixes',[sorted(x) for x in Xs])
    for grp in combinations(Xs,2):print('pair core',sorted(frozenset.intersection(*grp)),'unblocked suffix',sorted(U-vertices(incident(E,frozenset.intersection(*grp)))))
    print('all three common core empty; pairwise relaxation needs 1 group, true optimum 2')
    rng=Random(3502);tests=cover_tests=0
    graphs=[E,complete_graph(4),complete_graph(4)|complete_graph(4,4),frozenset({(0,1),(1,2),(0,2),(3,4),(4,5),(3,5),(0,3),(1,4),(2,5)})]
    for _ in range(4000):
        H=rng.choice(graphs);V=vertices(H);order=list(sorted(V));rng.shuffle(order);j=rng.randrange(len(V)+1);A=frozenset(order[:j]);b=rng.randrange(-1,tau(H))
        Ps=list(subsets(A));P=rng.sample(Ps,min(len(Ps),rng.randrange(1,5)));D=delete(H,frozenset().union(*P));g=min(map(len,P))
        assert group_test(H,b,A,P)==safe(H,b,order,j,D,g);tests+=1
    for H in graphs:
        V=vertices(H);a=len(V)-tau(H);maxI=[I for I in subsets(V) if len(I)==a and independent(H,I)]
        for _ in range(40):
            A=frozenset(rng.sample(sorted(V),rng.randrange(len(V)+1)));families=defaultdict(set)
            for I in maxI:families[len(I&A)].add(I&A)
            for k,fam in families.items():
                if len(fam)>8:continue
                Xs=tuple(fam);assert core_cover(H,A,Xs,a-k)[0]==direct_partition(H,A,Xs,a-k);cover_tests+=1
    print('safe-group formula direct comparisons',tests,'exact core-cover vs partition comparisons',cover_tests)
