"""Public adapters. Only vector length, example pairs, request and oracle reach policies."""
from random import Random

families=('walk','domino','divisor','ring','dense')
def make(f,n,r):
    if f=='walk':
        return [sum(1<<i for i in r.sample(range(n),3)) for j in range(n)]
    if f=='ring':
        return [(1<<((j-1)%n))^(1<<j)^(1<<((j+1)%n)) for j in range(n)]
    if f=='divisor':
        return [sum(1<<(i-1) for i in range(j,n+1,j)) for j in range(1,n+1)]
    if f=='domino':
        def fill(used,out):
            b=(n-1)^used
            if not b:return 1<<out
            q=b&-b
            x=fill(used|q,out|q)
            if b&(q<<1):x^=fill(used|q|(q<<1),out)
            return x
        return [fill(j,0) for j in range(n)]
    assert f=='dense'
    return [r.getrandbits(n) for j in range(n)]

def action(A,x):
    y=0
    while x:
        b=x&-x;y^=A[b.bit_length()-1];x-=b
    return y
def cases():
    for idx,f in enumerate(families):
        for n in (32,64):
            for rep in range(3):
                seed=660000+idx*100+n+rep
                r=Random(seed);B=make(f,n,r)
                p=list(range(n));r.shuffle(p)
                A=[0]*n
                for j,col in enumerate(B):A[p[j]]=sum(1<<p[i] for i in range(n) if col>>i&1)
                v=r.randrange(1,1<<n)
                old=[v]
                for h in range(8):old.append(action(A,old[-1]))
                random=[v]+[r.randrange(1,1<<n) for j in range(11)]
                mix=[v]
                while len(mix)<12:
                    x=action(old[:8],r.randrange(1,256))
                    if x:mix.append(x)
                yield dict(seed=seed,family=f,n=n,columns=A,history=old,independent=random,mixture=mix)
