from experiment import *
from search import study
from itertools import product
import numpy as np
t=time.perf_counter()
for d in (6,7):
 g=bytes(json.load(open('witness%d.json'%d))[4]);w=(1,)*4
 print('initial',d,sig(g,w))
 for i in range(4):
    print(i,[(sig(a,w[1:]),last(sig(a,w[1:]),bytes([1,3]),(1,))) for a in split(g,i)])
 F=bytes(y>>j&1 for y in (1,3) for j in g)
 print('top',sum(a*(-1)**x.bit_count() for x,a in enumerate(F)))
 result=[]
 for m in (1,2):
    def expand(x):
        return sum((((x>>(m*i))&((1<<m)-1)).bit_count()%2)<<i for i in range(5))
    G=bytes(g[expand(x)] for x in range(1<<(4*m)))
    W=(1,)*(4*m);v=(1,)*m;h=bytes([1,3][x.bit_count()%2] for x in range(1<<m))
    H=bytes(F[expand(x)] for x in range(1<<(5*m)))
    S=study(H,W+v,[tuple(range(4*m))]);D=S[0];Z=S[2][0][1][0] if S[2] else D
    assert (D,Z)==((d-2)*m,5*m)
    print('lift',m,D,Z,S[1],S[3:],time.perf_counter()-t,flush=True)
    for depth in range(m):
        for I in combinations(range(len(W)),depth):
            for vals in product((0,1),repeat=depth):
                A=G
                for j,k in reversed(list(zip(I,vals))):A=split(A,j)[k]
                r=4*m-depth
                assert sig(A,(1,)*r)==((0,1,2),(r,r,r),((r,r,r),))
    result.append(S[:3])
 json.dump(result,open('probe%d.json'%d,'w'))
print(time.perf_counter()-t,resource.getrusage(0).ru_maxrss)
