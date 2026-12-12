"""Sparse controls where all triangle constraints are globally sufficient."""
from core import *
def check(w):
    # A wheel, with vertex w at centre. The rim answers have odd parity.
    rim=[(1<<i)|(1<<((i+1)%w)) for i in range(w)]
    spokes=[(1<<i)|(1<<w) for i in range(w)]
    X=rim+spokes
    triples={tuple(sorted((i,w+i,w+(i+1)%w))) for i in range(w)}
    import itertools
    assert triples=={(i,j,k) for i,j,k in itertools.combinations(range(2*w),3) if X[i]^X[j]^X[k]==0}
    @lru_cache(None)
    def opt(known,yes):
        for i in range(w):
            j=(i+1)%w
            if known>>i&known>>j&1 and ((yes>>i^yes>>j)&1)!=(i==0):return 0
        return 1+min(max(opt(known|1<<i,yes),opt(known|1<<i,yes|1<<i)) for i in range(w) if not known>>i&1)
    from math import ceil,log2
    x=opt(0,0);assert x==1+ceil(log2(w))
    print(w,x,opt.cache_info().currsize)
if __name__=='__main__':
    t=now()
    for w in range(4,11):check(w)
    save('wheel_ns.json',now()-t)
