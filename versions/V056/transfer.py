"""Independent transfer to sparse subset tests and comparison with unrestricted DP."""
from functools import lru_cache
from itertools import count
from language import save,now
def capacity(t,b):
    return sum(min(b,2**i) for i in range(t))
def formula(m,b):
    return next(t for t in count() if capacity(t,b)>=m)
@lru_cache(None)
def exact(remaining,b):
    if remaining.bit_count()<=1:return 0
    # Bit zero = no marked item. Enumerate actual yes sets, not sizes.
    eligible=remaining&~1
    s=eligible
    best=1000
    while s:
        if s!=remaining and s.bit_count()<=b:
            best=min(best,1+max(exact(s,b),exact(remaining^s,b)))
        s=(s-1)&eligible
    return best
if __name__=='__main__':
    t=now()
    for m in range(1,11):
        for b in range(1,m+1):
            assert formula(m,b)==exact((2<<m)-1,b)
    print('55 size pairs checked',exact.cache_info())
    print('898 items plus none',[(b,formula(898,b)) for b in (1,4,8,32,64,128,256,387,388,512,898)])
    save('transfer_ns.json',now()-t)
