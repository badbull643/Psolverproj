import random,time,json,itertools
t0=time.perf_counter();r=random.Random(3601)
def incidence(n,E):
    a=[0]*n
    for i,(x,y) in enumerate(E):
        a[x]^=2<<i;a[y]^=2<<i
    r.shuffle(a)
    for i in range(n-1):
        if r.randrange(2):a[i]^=1;a[-1]^=1
    a[-1]^=1
    return a
def build(h):
    if h==3:return 4,[(0,i) for i in (1,2,3)]
    n,e=build(h-1)
    return 2*n,e+[(x+n,y+n) for x,y in e]+[(0,n)]
small={s:v for s,v in json.load(open('old.json')).items() if v[0]<=6}
for n in [4,5,6]:
    for j in range(10):
        v=r.randint(4,n+1)
        E=[(r.randrange(i),i) for i in range(1,v)]
        E+=r.sample(sorted(set(itertools.combinations(range(v),2))-set(E)),n-v+1)
        r.shuffle(E);small[f'graph{n}_{j}']=[n,[incidence(v,E)]]
        A=incidence(n+1,[(i,i+1) for i in range(n)])
        for _ in range(8*n):
            i,k=r.sample(range(1,n+1),2)
            A=[x^(((x>>i)&1)<<k) for x in A]
        small[f'basis{n}_{j}']=[n,[A]]
json.dump(small,open('small.json','w'))
print('small',len(small),time.perf_counter()-t0)
large={}
for h in [3,4,5,7,9,11]:
    v,E=build(h)
    for t in [1,3,6]:
        e=E*t;r.shuffle(e)
        large[f'{h}_{t}']=incidence(v,e)
json.dump(large,open('large.json','w'));print('total',time.perf_counter()-t0)
