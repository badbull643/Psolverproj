"""Independent finite checks of the T14 omitted-edge witness conditions and T19.
No external dependencies. Run with Python 3. These checks complement proofs.
"""
from itertools import combinations, product
from collections import Counter


def patterns(edges=(), n=0):
    # Relabel vertices in order of first encounter. Every ordered sequence of
    # six edges occurs up to renaming, though equivalent patterns may repeat.
    if len(edges) == 6:
        yield edges, n
        return
    options = [(e, n) for e in combinations(range(n), 2)]
    options += [((i,n),n+1) for i in range(n)]
    options += [((n,n+1),n+2)]
    for e, nn in options:
        if len(edges)%2 and e == edges[-1]:
            continue
        yield from patterns(edges+(e,),nn)


def mixed_a(s1,s2,s3):
    # Need a chosen omitted edge of b1 with an endpoint outside the clique,
    # and chosen omitted edges of b2 and b3 contained in the clique.
    return any(set(e0)-set(e2)-set(e3)
               for e0,e2,e3 in product(s1,s2,s3))


def mixed_b(s1,s2,s3,n):
    # Identify endpoints of selected ignored edges of b2 and b3.
    # A candidate h in S1 can belong to a clique in q+e_i exactly if
    # it equals e_i, or crosses classes and does not require an extra
    # vertex of the duplicated class of e_i.
    for e2,e3 in product(s2,s3):
        cls=list(range(n))
        for a,b in (e2,e3):
            old,new=cls[b],cls[a]
            cls=[new if x==old else x for x in cls]
        def eligible(h,e):
            return h==e or (cls[h[0]]!=cls[h[1]] and all(
                cls[v]!=cls[e[0]] or v in e for v in h))
        # Each requirement is at most three distinct classes. Two such
        # all-different constraints are jointly 3-colourable by aligning
        # the colours on their intersection; this fact is proved in report.
        if all(any(eligible(h,e) for h in s1) for e in (e2,e3)):
            return True
    return False


def check_t14():
    counts=Counter()
    for es,n in patterns():
        s1,s2,s3=es[:2],es[2:4],es[4:]
        assert mixed_a(s1,s2,s3), ('A',es)
        assert mixed_b(s1,s2,s3,n), ('B',es)
        counts[n]+=1
    print('T14: checked',sum(counts.values()),'canonical labelled-order patterns; both mixed witness conditions passed.')
    print('Patterns by vertex count:',dict(sorted(counts.items())))


def monotone_functions(n):
    # Recursively choose each upward-closed truth set by selecting f0 <= f1.
    if n==0:
        return [0,1]
    prev=monotone_functions(n-1)
    shift=1<<(n-1)
    return [lo|(hi<<shift) for lo in prev for hi in prev if lo&~hi==0]


def check_t19(m=5,h=2):
    s=2*h-1
    assert m>=3*h-1
    fs=monotone_functions(m)
    all_points=(1<<(1<<m))-1
    low_mask=(1<<s)-1
    def width(mask):
        return sum(any(((mask>>z)^(mask>>(z^(1<<j))))&1
                       for z in range(1<<m)) for j in range(m))
    for f in fs:
        P,Q=f,all_points^f
        H=all_points
        for A in range(1<<s):
            mask=0
            small=A.bit_count()<h
            for z in range(1<<m):
                fa=(f>>((z&~low_mask)|A))&1
                u=z&low_mask
                a= not(fa and (u&A)==A) if small else bool(fa or (u&(~A&low_mask)))
                mask|=int(a)<<z
            assert width(mask)<=m-h
            assert ((Q if small else P)&~mask)==0
            H&=mask
        threshold=sum(1<<z for z in range(1<<m) if (z&low_mask).bit_count()>=h)
        assert width(threshold)<=m-h
        assert (P&H&~threshold)==0
        H&=threshold
        assert (Q&H)==0
        H=0 # terminal Q message
    print(f'T19: checked all {len(fs)} monotone functions on {m} bits, h={h}; widths and soundness passed.')

if __name__=='__main__':
    check_t14()
    check_t19(5,1)
    check_t19(5,2)
