"""Standalone verifier. No search or matrix algebra imports. Use without -O."""
from math import gcd
def check(n,A,proof):
    if not __debug__:raise RuntimeError('enable assertions')
    answer,p=proof;U=(1<<n)-1
    assert all(0<a<=U for a in A)
    w=len(A)+n
    if answer=='yes':
        mask=0
        for j in p:
            assert 0<=j<len(A) and not mask&A[j]
            mask|=A[j];w+=1
        assert mask==U
        return w
    assert answer=='no'
    B={int(a):b for a,b in p.items()}
    assert U in B and 0 not in B
    for S,rule in B.items():
        assert 0<S<=U
        live=[a for a in A if a&S==a];w+=len(A)
        if rule[0]=='cut':
            i=rule[1];assert 0<=i<n and (1<<i)&S
            for a in live:
                assert not (a>>i&1) or (S^a) in B
                w+=1
        elif rule[0]=='part':
            T=rule[1];assert T and S&T==T
            g=0
            for a in live:
                w+=1
                if a&T:
                    assert T&a==a
                    g=gcd(g,a.bit_count())
            assert not g or T.bit_count()%g
        else:
            assert rule[0]=='mod'
            _,m,h=rule;assert len(h)==n and m>=2 and all(isinstance(v,int) for v in h)
            assert sum(h[i] for i in range(n) if S>>i&1)%m
            w+=n
            for a in live:
                v=0
                while a:
                    b=a&-a;v+=h[b.bit_length()-1];a-=b;w+=1
                assert not v%m
    return w
