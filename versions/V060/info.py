"""Only yes-sets and a signed integer contrast enter either solver."""
from data import *
from math import gcd
from functools import reduce
from itertools import product
def direct(P,c):
    cnt=0
    for k in range(1,len(P)+1):
        for subset in combinations(range(len(P)),k):
            z=(1<<len(c))-1
            for j in subset:z&=P[j]
            cnt+=1
            if sum(c[i] for i in bits(z)):return subset,cnt
    return None,cnt
def grow(P,c):
    assert not sum(c)
    N=len(c);full=(1<<N)-1
    B={};count=0;work=0
    def add(z):
        nonlocal work
        v={i:1 for i in bits(z)}
        while v:
            i=min(v)
            if i not in B:B[i]=v;return True
            a,b=B[i][i],v[i]
            w={j:a*v.get(j,0)-b*B[i].get(j,0) for j in v.keys()|B[i].keys()}
            work+=len(w)
            g=reduce(gcd,w.values()) or 1
            v={j:x//g for j,x in w.items() if x}
        return False
    assert add(full)
    front=[(full,())]
    while front:
        nex=[]
        for y,path in front:
            for j,p in enumerate(P):
                if j in path:continue
                count+=1;z=y&p
                if sum(c[i] for i in bits(z)):return path+(j,),count,len(B),work
                if add(z):nex.append((z,path+(j,)))
        front=nex
    return None,count,len(B),work
def marginal(P,c):
    for k in range(1,len(P)+1):
        for J in combinations(P,k):
            s=Counter()
            for i,v in enumerate(c):s[tuple((p>>i)&1 for p in J)]+=v
            if any(s.values()):return k
    return 0
def columns(n):
    return [sum(1<<x for x in range(1<<n) if x>>j&1) for j in range(n)]
def test():
    P=columns(3);cnt=Counter()
    for a,b in combinations(range(1,256),2):
        c=[((a>>j)&1)*b.bit_count()-((b>>j)&1)*a.bit_count() for j in range(8)]
        k=marginal(P,c)
        assert k==len(grow(P,c)[0])==len(direct(P,c)[0])
        cnt[k]+=1
    print('marginal orders',sorted(cnt.items()))
    # On the same grid, every order-k yes intersection is a cylinder of a depth-k fixed tree.
    return cnt
def cases():
    P=columns(9);c=[(-1)**sum(((x>>j)&7).bit_count()>=2 for j in (0,3,6)) for x in range(512)]
    yield 'majorities',P,c
    # Equal class prior, integer masses on worlds [0,1]. The sign is immaterial.
    D=10**6
    left,right=[D,0],[D-1,1]
    assert sum(left)==sum(right)
    yield 'rare',[2],[a-b for a,b in zip(left,right)]
    for n in (7,):
        P=columns(n);c=[(-1)**parity(x) for x in range(1<<n)]
        yield 'plain',P,c
        L=P+[p^((1<<len(c))-1) for p in P]
        Random(607).shuffle(L)
        yield 'redundant',L,c
        yield 'restricted',P[:-1],c
        yield 'recoded',[sum(1<<x for x in range(1<<n) if parity(x))]+P[1:],c
if __name__=='__main__':
    t=now();test();T=dict(census=now()-t);out={}
    for name,P,c in cases():
        t=now();J,e,b,w=grow(P,c);T[name+'_basis']=now()-t
        t=now();K,f=direct(P,c);T[name+'_direct']=now()-t
        assert len(J or ())==len(K or ())
        if J:assert sum(c[i] for i in bits(reduce(int.__and__,(P[j] for j in J))))
        out[name]=dict(basis=J,direct=K,expanded=e,direct_checks=f,rank=b,elimination_entries=w)
        print(name,out[name])
    write('info.json',out);write('info_ns.json',T)
