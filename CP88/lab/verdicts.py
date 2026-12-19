"""Independent finite transitivity judge. No predicate synthesis dependencies."""
from itertools import permutations,product

def missing(case):
    f,s=case
    edges=[{row[i] for i in s} for row in f]
    for a,row in enumerate(edges):
        for b in sorted(row):
            for c in sorted(edges[b]):
                if c not in row:
                    return a,b,c
    return None

def judge(case):
    return missing(case) is None

def table(n,fn):
    return tuple(tuple(fn(x,y) for y in range(n)) for x in range(n))

def cyclic(n):
    return table(n,lambda x,y:(x+y)%n)

def compose(maps):
    return table(len(maps),lambda x,y:maps.index(tuple(maps[x][k] for k in maps[y])))

def allsets(f):
    for m in range(1<<len(f)):
        yield (f,tuple(i for i in range(len(f)) if m>>i&1))

def small():
    for t in product(range(3),repeat=9):
        yield tuple(t[i:i+3] for i in (0,3,6))

def associative(f):
    return all(f[f[x][y]][z]==f[x][f[y][z]] for x,y,z in product(range(len(f)),repeat=3))

def identity(f):
    return any(all(f[x][e]==x==f[e][x] for x in range(len(f))) for e in range(len(f)))

def panels():
    seed=[c for n in (2,3) for c in allsets(cyclic(n))]
    more=[cyclic(n) for n in (4,5,6)]+[f for f in small() if identity(f) and associative(f) and f!=cyclic(3)]
    pool=[c for f in more for c in allsets(f)]
    unseen={'addition7':cyclic(7),'xor8':table(8,lambda x,y:x^y),
            'permutation3':compose(list(permutations(range(3)))),
            'functions2':compose(list(product(range(2),repeat=2)))}
    return seed,pool,unseen
