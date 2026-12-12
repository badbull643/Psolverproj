"""Private generator. Learning reads only examples.json, no law or generator arguments."""
from itertools import combinations
from random import Random
from time import perf_counter_ns as now
from pathlib import Path
import json
families='braid fork votes triangle mixed ordered rare null'.split()
def write(p,o):Path(p).write_text(json.dumps(o,sort_keys=True,separators=(',',':'))+'\n')
def law(f,b):
    if f=='null':return [8]*8
    if f=='ordered':
        v=1-2*b[0]
        return [15+v,13,11,9,7,5,3,1-v]
    if f=='rare' and not all(b[4:10]):return [8]*8
    width=4
    if f=='rare':z=b[0]
    if f=='braid':z=b[0]^b[1]^b[2]
    if f=='fork':
        j=1+2*b[0];width=1;z=4*b[0]+2*b[j]+b[j+1]
    if f=='mixed':width=1;z=4*(b[0]^b[1])+2*b[2]+b[3]
    if f=='votes':z=(sum(b[:3])>=2)^(sum(b[3:6])>=2)
    if f=='triangle':
        edges={e for e,a in zip(combinations(range(4),2),b) if a}
        z=int(any(set(combinations(t,2))<=edges for t in combinations(range(4),3)))
    return [1+56//width*(i//width==z) for i in range(8)]
def generate(k):
    f=families[k//12];rng=Random(610000+10*k)
    col=list(range(12));row=list(range(8));rng.shuffle(col);rng.shuffle(row)
    flip=rng.randrange(4096)
    c=[8]*8 if f=='votes' else [2]*4+[10]*4 if f=='mixed' else [4]*8
    C=[c[i] for i in row]
    worlds=[]
    for u in range(1024):
        b=[(u>>i)&1 for i in range(10)]
        b.extend([1-b[8],int(all(b[6:10]))])
        w=law(f,b);assert min(w)>=0 and sum(w)==64
        x=flip^sum(b[i]<<j for j,i in enumerate(col))
        worlds.append([x,[w[i] for i in row]])
    assert len(set(x for x,w in worlds))==1024
    def draw(stage,n):
        r=Random(610000+10*k+stage);out=[]
        for _ in range(n):
            x,w=worlds[r.randrange(1024)];z=r.randrange(64)
            for i,h in enumerate(w):
                z-=h
                if z<0:break
            assert z<0
            out.append([x,i])
        return out
    samples=dict(cost=C,fit=draw(1,1024),select=draw(2,512),confirm=draw(3,512))
    return samples,dict(family=f,rep=k%12,columns=col,rows=row,flip=flip,cost=C,worlds=worlds)
if __name__=='__main__':
    t=now();a,b=zip(*(generate(i) for i in range(96)))
    write('examples.json',a);write('truth.json',b);write('sim_ns.json',now()-t)
    print(len(a),'encodings,',sum(len(v['fit'])+len(v['select'])+len(v['confirm']) for v in a),'sampled cases')
