from random import Random
from itertools import combinations
def scramble(n,edges,g):
    order=list(range(n));g.shuffle(order)
    A=sorted({sum(1<<order[i] for i in e) for e in edges});g.shuffle(A)
    assert all(0<a<1<<n for a in A)
    return [n,A]
def ports(r,sizes,kind='complete'):
    n=r;edges=[]
    for s in sizes:
        edges.extend((i,n) for i in range(r))
        if kind=='complete':edges.extend(combinations(range(n,n+s),2))
        elif kind=='wheel':
            # A rim of even size with all spokes to its port.
            for i in range(1,s):edges.extend([(n,n+i),(n+i,n+1+i%(s-1))])
        else:raise ValueError
        n+=s
    return n,edges
def triangle(r,gap):
    n,E=ports(r,[3]*(r+gap))
    return n,[sum(1<<i for i in e) for e in E]
def held():
    """Generation only. Deterministic seeds. No filtering by output."""
    for trial,F in [('A',['clique','clique_control','triple','block']),('B',['wheel','wheel_control','four','gap'])]:
        for family in F:
            for t in range(6):
                seed=640000+100*int(trial=='B')+6*F.index(family)+t
                g=Random(seed)
                if family in ['clique','wheel','clique_control','wheel_control']:
                    r=[3,4,5,6,7,8][t]
                    gap=2 if family in ['clique','wheel'] else (0 if t%2==0 else 4)
                    sizes=[5]*(r+gap)
                    if trial=='A':
                        for i in range(1,len(sizes),2):sizes[i]=3
                    n,E=ports(r,sizes,'complete' if trial=='A' else 'wheel')
                elif family in ['triple','four']:
                    k=3 if trial=='A' else 4
                    n=k*(9+t)
                    E=g.sample(list(combinations(range(n),k)),n*(3+t%2))
                elif family=='block':
                    # Two disconnected odd complete components, with one optional crossing.
                    a=9+2*(t//2); n=2*a
                    E=list(combinations(range(a),2))+list(combinations(range(a,n),2))
                    if t%2:E.append((0,a))
                else:
                    # Tripartite triples. Distinct class sizes force a linear obstruction.
                    s=8+t; n=3*s
                    E=[(a,b,c) for a in range(s-1) for b in range(s-1,2*s) for c in range(2*s,3*s) if g.random()<0.105]
                yield trial,family,t,seed,scramble(n,E,g)
