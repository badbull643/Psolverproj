import json,random,resource
from time import perf_counter as clock
from collections import Counter
def tasks():
    rng=random.Random(33)
    for name,w in [('vote'+str(n),[1]*n) for n in (3,5,7)]+[('weight'+str(i),w) for i,w in enumerate([[1,1,1,1,3],[1,2,3,4,5],[1,1,1,1,5]])]+[('cycle'+str(n),[1]*n) for n in range(3,7)]+[('pigeon',[1]*3)]:
        n=len(w);a=[]
        for x in range(1<<n):
            if name.startswith('cycle'):y=x^((x<<1)%(1<<n))^(x>>(n-1))^1
            elif name=='pigeon':
                y=sum(1<<(2*i+((x>>i)&1)) for i in range(3) if not ((x>>i)^(x>>((i+1)%3)))&1)
            else:y=x if 2*sum(v for i,v in enumerate(w) if x>>i&1)>sum(w) else x^((1<<n)-1)
            assert y
            a.append(y)
        yield name,a
        idx=list(range(len(a)))
        for _ in range(5*n):
            i,j=rng.sample(range(n),2)
            idx=[x^(((x>>i)&1)<<j) for x in idx]
        yield name+'mix',[a[x] for x in idx]
def meet(a,h):
    z=-1
    for x in h:z&=a[x]
    return z
def legal(a,h):
    todo=set(range(len(a)))
    while todo:
        x=todo.pop();z=-1
        for v in h:
            z&=a[x^v]
            if not z:return False
            todo.discard(x^v)
    return True
def extend(h,v):return h+tuple(x^v for x in h)
def scan(a,fast):
    ok=[];count=0
    def rec(b,h,lo,used,ans):
        nonlocal count
        count+=1
        if fast or legal(a,h):ok.append(b)
        for v in range(1,len(a)):
            pivot=v&-v
            if pivot<=lo or pivot&used:continue
            if fast:
                m=[]
                for x,z in enumerate(ans):
                    t=z&ans[x^v]
                    if not t:break
                    m.append(t)
                else:rec(b+(v,),None,pivot,used|v,m)
                if len(m)<len(a):count+=1
            else:rec(b+(v,),extend(h,v),pivot,used|v,None)
    rec((),(0,),0,0,a)
    return ok,count
def firstfit(a):
    h=(0,);b=[]
    for v in range(1,len(a)):
        if v not in h and legal(a,extend(h,v)):h=extend(h,v);b.append(v)
    return b
def periods(a):return len(a).bit_length()-sum(all(z==a[x^v] for x,z in enumerate(a)) for v in range(len(a))).bit_length()
def annihilator(b,n,weight=None):
    h=(0,);rows=[]
    for r in range(1,1<<n):
        if weight and r.bit_count()!=weight:continue
        if r not in h and all((v&r).bit_count()%2==0 for v in b):
            h=extend(h,r);rows.append(r)
            if len(rows)==n-len(b):break
    return rows
def cost(ok,n,w):return min([n-len(b) for b in ok if len(annihilator(b,n,w))==n-len(b)],default=None)
def run(a):
    n=len(a).bit_length()-1
    t=clock();ok,k=scan(a,True);b=max(ok,key=len);fast=clock()-t
    t=clock();other,l=scan(a,False);full=clock()-t
    assert ok==other
    t=clock();g=firstfit(a);gt=clock()-t
    t=clock();p=periods(a);q=periods([x&-x for x in a]);pt=clock()-t
    t=clock();c=cost(ok,n,1);d=cost(ok,n,2);ct=clock()-t
    return dict(basis=b,rank=n-len(b),fast=fast,full=full,tries=k,total=l,counts=dict(Counter(map(len,ok))),greedy=n-len(g),gt=gt,preserve=p,first=q,pt=pt,coord=c,pair=d,ct=ct)
def save(f,x):
    with open(f,'w') as s:json.dump(x,s)
start=clock()
tables=dict(tasks());save('tables.json',tables)
print('tables',clock()-start)
results={}
for s,a in tables.items():
    r=results[s]=run(a)
    print(s,*[r[k] for k in 'rank greedy preserve first coord pair tries total counts basis'.split()])
save('spans.json',results)
for s,r in results.items():
    t=clock();a=tables[s];n=len(a).bit_length()-1
    rows=annihilator(r['basis'],n);assert len(rows)==r['rank']
    obs=[sum(((x&v).bit_count()%2)<<i for i,v in enumerate(rows)) for x in range(len(a))]
    dec=[-1]*(1<<len(rows))
    for x,z in enumerate(obs):dec[z]&=a[x]
    dec=[v&-v for v in dec]
    assert all(a[x]&dec[z] for x,z in enumerate(obs))
    r.update(rows=rows,decoder=dec,decode=clock()-t)
save('finite.json',results)
for k in 'fast full tries total gt pt ct decode'.split():print(k,sum(r[k] for r in results.values()))
print(clock()-start,resource.getrusage(0).ru_maxrss)
