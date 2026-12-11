import json,time,random,statistics,resource
from collections import Counter
def load(s):return json.load(open(s+'.json'))
def total(J):
    z=zero
    for i in J:z=plus(z,rows[i])
    return z
def tree(I,greedy):
    if len(I)==1:return I[0]
    J=[];K=I[:];a=zero
    if greedy:
        for _ in range(len(I)//2):
            i=min(K,key=lambda i:(wt(plus(a,rows[i])),i));a=plus(a,rows[i]);J.append(i);K.remove(i)
    else:
        rng.shuffle(K);J=K[:len(I)//2];K=K[len(J):];a=total(J)
    return [[a,sum(y[i]*b[i] for i in J)%2 if p else sum(y[i]*b[i] for i in J)],tree(J,greedy),tree(K,greedy)]
def verify(t):
    if isinstance(t,int):return [t],0,0
    (v,r),l,h=t;L,dl,u=verify(l);H,dh,w=verify(h)
    assert v==total(L)
    c=sum(y[i]*b[i] for i in L)
    assert r==(c%2 if p else c)
    return L+H,1+max(dl,dh),wt(v)+max(u,w)
t=time.perf_counter();rng=random.Random(3405);bs=load('binary');rs=load('real');raw=load('results');out={};stats=load('audit');calls=0
for s,r in stats.items():
    p=s in bs
    if p:
        n,A,b=bs[s];h=raw[s]['exact'] or load('compiled');y=[(h>>i)&1 for i in range(len(A))]
        rows=A;zero=0;plus=int.__xor__;wt=int.bit_count
    else:
        A,b=rs[s];y=raw[s]['exact'];rows=[tuple(v*z for v in a) for a,z in zip(A,y)]
        zero=(0,)*len(A[0]);plus=lambda a,b:tuple(x+y for x,y in zip(a,b));wt=lambda a:sum(map(bool,a))
    I=[i for i,z in enumerate(y) if z];assert total(I)==zero
    record=[]
    for j in range(33):
        start=time.perf_counter();tr=tree(I,j==0);dt=time.perf_counter()-start
        if j==0:best=tr
        L,d,u=verify(tr);assert sorted(L)==I and d==r['1'][0],(s,j,L,I,d,r)
        record.append([u,dt])
    out[s]=dict(original=r['1'][2],greedy=record[0][0],median=statistics.median(x for x,_ in record[1:]),runs=record,tree=best)
json.dump(out,open('cost.json','w'))
for k in ['original','median']:
    print(k,Counter((v['greedy']>v[k])-(v['greedy']<v[k]) for v in out.values()))
for s in ('cycle256','g48_1','g48_1mix','r256_16_0'):print(s,[out[s][x] for x in ('original','median','greedy')])
print('greedy, random per sweep',sum(v['runs'][0][1] for v in out.values()),sum(sum(y for x,y in v['runs'][1:]) for v in out.values())/32)
print(time.perf_counter()-t,resource.getrusage(0).ru_maxrss)
