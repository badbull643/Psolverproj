import json,random,time,resource
from collections import Counter
def read(s):return json.load(open(s+'.json'))
t=time.perf_counter();data=read('binary');real=read('real');out=read('results');plans=read('plans')
c=Counter();stats={};rng=random.Random(3403)
def check(y):
    assert all(v>=0 for v in y)
    assert all(sum(v*x[j] for v,x in zip(y,A))%2==0 if p else sum(v*x[j] for v,x in zip(y,A))==0 for j in range(n))
    z=sum(v*w for v,w in zip(y,b))
    assert z%2==1 if p else z<0
def bits(h):return [h>>i&1 for i in range(len(b))]
def verify(tree,w):
    if isinstance(tree,int):return [tree],0,0,0
    qs,children=tree
    assert 1<=len(qs)<=w and len(qs)+1==len(children)
    L=[];depth=queries=work=0;add=0
    for j,child in enumerate(children):
        J,d,k,u=verify(child,w)
        L+=J;depth=max(depth,d);queries=max(queries,k);work=max(work,u)
        if j<len(qs):
            q,r=qs[j];z=[sum(y[i]*A[i][l] for i in J) for l in range(n)]
            rhs=sum(y[i]*b[i] for i in J)
            if p:z=[v%2 for v in z];rhs%=2
            assert z==(bits_n(q) if p else q) and rhs==r
            add+=sum(v!=0 for v in z)
    return L,1+depth,queries+len(qs),work+add
def bits_n(q):return [(q>>i)&1 for i in range(n)]
def replay(tr,x):
    while not isinstance(tr,int):
        qs,ch=tr
        for j,(q,r) in enumerate(qs):
            if (((q&x).bit_count()%2)!=r if p else sum(v*w for v,w in zip(q,x))>r):break
        else:j=len(qs)
        tr=ch[j]
    return tr
for s,r in out.items():
    p=s in data
    if p:
        n,a,b=data[s];A=[bits_n(v) for v in a]
        if r['exact']==None:r['exact']=read('compiled');plans[s]=read('newplans')
        if n==8:
            f={0:0}
            for q,z in zip(a,b):
                for u,d in list(f.items()):
                    v=u^((q<<1)|z);f[v]=min(d+1,f.get(v,999))
            assert f.get(1,0)==r['exact'].bit_count()
        for key in ['first','delete']:
            if r[key]:check(bits(r[key]))
            assert bool(r[key])==bool(r['exact'])
        y=bits(r['exact'])
    else:
        A,b=real[s];n=len(A[0]);y=r['exact']
        assert sum(map(bool,y))==out[s.removesuffix('mix')]['graph']
        assert bool(y)==bool(r['lp'])
        if r['lp']:check(r['lp'])
    k=sum(map(bool,y))
    if not k:
        assert s not in plans;c['feasible']+=1;continue
    check(y);c['binary' if p else 'real']+=1
    for key in (['first','delete'] if p else ['lp']):
        m=r[key].bit_count() if p else sum(map(bool,r[key]))
        assert k<=m
        c[key+' larger']+=int(m>k);c[key+' deeper']+=int((m-1).bit_length()>(k-1).bit_length())
    stats[s]={'s':k}
    for width,tr in plans[s].items():
        w=int(width);L,d,q,u=verify(tr,w)
        assert sorted(L)==[i for i,v in enumerate(y) if v]
        assert (1+w)**d>=k and (d==0 or (1+w)**(d-1)<k)
        stats[s][w]=[d,q,u]
        for _ in range(64):
            x=rng.getrandbits(n) if p else [rng.randint(-7,7) for i in range(n)]
            j=replay(tr,x)
            assert ((a[j]&x).bit_count()%2!=b[j] if p else sum(v*z for v,z in zip(A[j],x))>b[j])
            c['replays']+=1
        c['trees']+=1
json.dump(stats,open('audit.json','w'))
print(c)
for s in ('r256_16_0','cycle256','g48_1','g48_1mix','r32_32_0'):print(s,stats[s])
print(time.perf_counter()-t,resource.getrusage(0).ru_maxrss)
