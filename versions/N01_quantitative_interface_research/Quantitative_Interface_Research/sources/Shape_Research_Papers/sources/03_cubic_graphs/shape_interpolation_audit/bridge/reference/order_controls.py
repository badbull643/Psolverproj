from topology_first import *
from collections import Counter
G=complete_graph(4)|complete_graph(4,4);b=tau(G)-1;hist=Counter();rows=[]
# Up to automorphisms within each clique and exchange of cliques, first vertex is in A.
for A in combinations(range(8),4):
    if 0 not in A:continue
    a=iter(range(4));z=iter(range(4,8));order=tuple(next(a) if j in A else next(z) for j in range(8))
    for k in range(1,40):
        ans,calls=solve(G,b,order,k)
        if ans is not None:
            f,l,*_=verify_topology(G,b,order,ans);assert f==k;hist[f]+=1;rows.append((f,l,order));break
    else:raise AssertionError(order)
assert sum(hist.values())==35 and hist=={9:20,13:10,19:1,21:4}
print('All 35 component-membership order patterns checked; histogram:',sorted(hist.items()))
print('minimum:',min(rows),'maximum:',max(rows))
print('component-contiguous:',next(r for r in rows if r[2]==tuple(range(8))))
for row in sorted(rows):print(row)
