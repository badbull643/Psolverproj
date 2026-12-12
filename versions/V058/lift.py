"""Discover operations on rows from closure and commutation. No target functions."""
from mine import *
def apply(t,u,v):return t>>(2*u+v)&1
def binary(t):
    return all(any(apply(t,a,b)!=apply(t,a^i,b^j) for a,b in product(range(2),repeat=2))
            for i,j in [(1,0),(0,1)])
def commutes(t,o):
    return all(apply(o,apply(t,a,b),apply(t,c,d))==apply(t,apply(o,a,c),apply(o,b,d))
               for a,b,c,d in product(range(2),repeat=4))
def search(R,ops):
    idx={tuple(r):i for i,r in enumerate(R)};assert len(idx)==len(R)
    result={}
    for t in range(16):
        if not binary(t) or not all(commutes(t,o) for o in ops):continue
        pairs=[[idx.get(tuple(apply(t,a,b) for a,b in zip(x,y))) for y in R] for x in R]
        if all(None not in p for p in pairs):result[t]=pairs
    return result
def run():
    output={}
    for name in names:
        for g in range(3):
            D,R,O=presentation(name,g);got=search(R,O)
            rng=Random(58088);rows=list(range(len(D)));cols=list(range(len(R[0])))
            rng.shuffle(rows);rng.shuffle(cols)
            anon=search([[R[i][j] for j in cols] for i in rows],O)
            assert set(anon)==set(got)
            for t,G in got.items():
                assert all(rows[anon[t][i][j]]==G[x][y] for i,x in enumerate(rows) for j,y in enumerate(rows))
            output[name+str(g)]=got;print(name,g,sorted(got))
    save('lift.json',output)
if __name__=='__main__':
    t=now();run();save('lift_ns.json',now()-t)
