from methods import *
from itertools import combinations_with_replacement
def space(b):
    h=(0,)
    for v in b:h=extend(h,v)
    return set(h)
def analyze(a):
    n=len(a).bit_length()-1
    ok,_=scan(a,True);r=max(map(len,ok))
    top=[b for b in ok if len(b)==r]
    shared=set.intersection(*map(space,top))
    return dict(rank=n-r,greedy=n-len(firstfit(a)),basis=top[0],count=len(top),shared=sorted(shared),extra=next((b for b in ok if len(b)==2 and len(a)-1 not in space(b)),None))
t=clock();data={}
for s,a in json.load(open('tables.json')).items():
    if s.startswith('vote'):
        data[s]=analyze(a);print(s,data[s])
for n in [5,6]:
    out=[]
    for w in combinations_with_replacement(range(1,7),n):
        if sum(w)%2==0:continue
        a=[x if 2*sum(v for i,v in enumerate(w) if x>>i&1)>sum(w) else x^((1<<n)-1) for x in range(1<<n)]
        if any(not any((a[x]==x)!=(a[x^(1<<i)]==(x^(1<<i))) for x in range(1<<n)) for i in range(n)):continue
        out.append(dict(w=w,**analyze(a)))
    data[str(n)]=out
    print(n,len(out),Counter(r['rank'] for r in out),sum(bool(r['extra']) for r in out),next((r for r in out if r['extra']),None),sum(r['greedy']>r['rank'] for r in out))
rng=random.Random(3301);out=[]
for i in range(1000):
    a=[rng.randrange(1,16) for j in range(16)]
    r=analyze(a);assert r['rank']==4-max(map(len,scan(a,False)[0]))
    out.append(dict(a=a,**r))
data['random']=out
print('random',Counter((r['rank'],r['greedy']) for r in out),next((r for r in out if r['greedy']>r['rank']),None))
save('challenge.json',data)
print(clock()-t,resource.getrusage(0).ru_maxrss)
