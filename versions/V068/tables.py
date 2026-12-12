import random,itertools
from math import prod
def even(p):
    return sum(x>y for i,x in enumerate(p) for y in p[i+1:])%2==0
def table(S,mul):
    S=list(S);ix={x:i for i,x in enumerate(S)}
    return tuple(tuple(ix[mul(x,y)] for y in S) for x in S)
def perms(S):
    return table(S,lambda x,y:tuple(y[i] for i in x))
def source():
    for i in (5,):
        yield 'exposed','A5',perms(p for p in itertools.permutations(range(i)) if even(p))
        yield 'exposed','S5',perms(itertools.permutations(range(i)))
    for i in (3,4):yield 'group','S'+str(i),perms(itertools.permutations(range(i)))
    for n in (5,8,15):yield 'group','C'+str(n),table(range(n),lambda i,j:(i+j)%n)
    for n in (5,7,12):
        yield 'group','D'+str(n*2),table(itertools.product(range(n),range(2)),lambda x,y:((x[0]+(-1)**x[1]*y[0])%n,x[1]^y[1]))
    def quat(x,y):
        a,b=x%4,y%4
        return (a^b)+4*((x//4)^(y//4)^int(a*b!=0 and (a==b or (b-a)%3!=1)))
    yield 'group','Q8',table(range(8),quat)
    yield 'monoid','T3',perms(itertools.product(range(3),repeat=3))
    def mul(x,y):
        return tuple((x[2*i]*y[j]+x[2*i+1]*y[j+2])%2 for i in (0,1) for j in (0,1))
    yield 'monoid','M2',table(itertools.product(range(2),repeat=4),mul)
    yield 'monoid','U5',table(range(32),lambda x,y:x|y)
    for n in (7,11,17):
        for a,b in [(2,3),(2,-1)]:
            yield 'affine',f'F{n}_{b}',table(range(n),lambda x,y:(a*x+b*y)%n)
    r=random.Random(68023)
    for n in (5,6,7):
        for i in range(12):
            a,b,c=(r.sample(range(n),n) for _ in range(3))
            yield 'isotope',f'L{n}_{i}',table(range(n),lambda x,y:c[(a[x]+b[y])%n])
def data():
    r=random.Random(68023)
    for kind,name,T in source():
        V=range(len(T))
        for rep in range(2):
            p=r.sample(V,len(T));q=[p.index(i) for i in V]
            yield kind,name,rep,tuple(tuple(p[T[q[i]][q[j]]] for j in V) for i in V),p
