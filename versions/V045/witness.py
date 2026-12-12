from bounds import choices
from profiles import *
from search import study
import ast
p,h,v,w,*G=ast.literal_eval(open('collide.log').readlines()[1][2:])
for d,g in G:
    f=bytes(x>>i&1 for x in h for i in g)
    Z=study(f,tuple(w+v),[tuple(range(4))]);assert Z[0]==d
    z=measure(bytes(g),tuple(w),bytes(h),tuple(v))
    assert list(z[0])==p
    print(d,z,Z[1],Z[2][0][1:3] if Z[2] else 'zero gap')
    print(choices(bytes(g),tuple(w),bytes(h),tuple(v)))
