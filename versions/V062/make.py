"""Generate incidence only. Metadata never travels to the solver."""
from itertools import combinations,product
from random import Random
from pathlib import Path
import json,time
def write(p,a):Path(p).write_text(json.dumps(a,sort_keys=True,separators=(',',':'))+'\n')
def generate(f,i,r):
    if f in ('domino','tromino'):
        n=(5,6,7,8)[i%4];q=2 if f=='domino' else 3
        holes=n*n%q+q*(i//4%3)
        board=list(product(range(n),repeat=2))
        cells=sorted(set(board)-set(r.sample(board,holes)))
        shapes=[[(0,0),(0,1)],[(0,0),(1,0)]] if q==2 else [[(0,0),(1,0),(2,0)],[(0,0),(0,1),(0,2)]]
        if q==3 and i%2:shapes+=list(combinations(list(product(range(2),repeat=2)),3))
        E=[]
        for a,b in board:
            for s in shapes:
                t=[(a+x,b+y) for x,y in s]
                if all(v in cells for v in t):E.append([cells.index(v) for v in t])
        return len(cells),E,[n,cells]
    if f=='random':
        q=3+i%2;n=q*(7+i%4)
        return n,r.sample(list(combinations(range(n),q)),n*(1+i//8)),[n,q]
    if f in ('cyclic','product'):
        dims=[(4,),(5,),(6,),(7,),(8,),(9,),(10,),(11,),(12,),(8,),(10,),(12,)] if f=='cyclic' else [(2,2),(2,3),(2,4),(3,3),(2,5),(3,4),(2,6),(2,2,2),(2,2,3),(4,4),(2,4),(3,4)]
        D=dims[i];group=list(product(*(range(z) for z in D)));n=len(group)
        E=[[u,n+v,2*n+group.index(tuple((x+y)%m for x,y,m in zip(a,b,D)))] for u,a in enumerate(group) for v,b in enumerate(group)]
        return 3*n,E,D
    if f=='sum':
        n=3*(5+i%6)
        a=[r.randrange(1,10+i%4) for _ in range(n)]
        a[-1]+=(-sum(a))%(n//3)
        E=[t for t in combinations(range(n),3) if sum(a[j] for j in t)==sum(a)//(n//3)]
        return n,E,a
    if f=='progression':
        n=3*(5+i%6)
        a=sorted(r.sample(range(n+3+i%5),n))
        return n,[t for t in combinations(range(n),3) if a[t[0]]+a[t[2]]==2*a[t[1]]],a
    if f=='queens':
        n=4+i%9
        E=[[i,n+j,2*n+i+j,5*n-2+i-j] for i,j in product(range(n),repeat=2)]
        return 6*n-2,E+[[k] for k in range(2*n,6*n-2)],[n]
    if f=='easy':
        n=3*(5+i)
        return n,[list(range(j,j+3)) for j in range(0,n,3)],[n]
    raise ValueError(f)
if __name__=='__main__':
    start=time.perf_counter_ns();meta=[]
    for split,F,N,off in [('train',['domino','tromino','random'],24,0),('test',['cyclic','product','sum','progression','queens','easy'],12,1000)]:
        data=[]
        for f in F:
            for i in range(N):
                seed=620000+off+len(data);r=Random(seed)
                n,E,param=generate(f,i,r)
                perm=list(range(n));r.shuffle(perm)
                masks=sorted({sum(1<<perm[j] for j in t) for t in E});r.shuffle(masks)
                assert all(m and m.bit_length()<=n for m in masks)
                data.append([n,masks])
                meta.append(dict(split=split,family=f,rep=i,seed=seed,param=param,perm=perm))
        write(split+'.json',data);print(split,len(data),sum(len(x) for n,x in data))
    write('meta.json',meta);write('make_ns.json',time.perf_counter_ns()-start)
