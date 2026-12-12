import json,resource,time
from functools import cache
from collections import Counter
def audit(n,G,row):
    N=1<<n;X=(1<<N)-1
    Q=[sum(1<<x for x in range(N) if (x&q).bit_count()%2) for q in range(N)]
    V=[[Q[a>>1]^(X if a&1 else 0) for a in A] for A in G]
    def leaf(s):return all(any(z&s==s for z in A) for A in V)
    def test(tr,s):
        if isinstance(tr,list):
            assert len(tr)==len(G) and all(A[i]&s==s for i,A in zip(tr,V));return (0,0)
        v=tr['q'];l,r=tr['children']
        a,b=test(l,s&~Q[v]);c,d=test(r,s&Q[v])
        return 1+max(a,c),v.bit_count()+max(b,d)
    @cache
    def opt(s,d):
        if leaf(s):return 0
        if not d:return 999
        return min((v.bit_count()+max(opt(s&q,d-1),opt(s&~q,d-1)) for v,q in enumerate(Q) if s&q and s&~q),default=999)
    d=row['d'];B=row['B']
    L={v for v,q in enumerate(Q) if v and v.bit_count()+max(opt(q,d-1),opt(X^q,d-1))==B}
    assert opt(X,d)==B
    for arm in ['plain','bound','coord']:
        assert row[arm][0][0] is None
        plans=row[arm][1][0] or {}
        if arm!='coord':assert set(map(int,plans))==L
        for q,tr in plans.items():
            assert int(q)==tr['q']
            a,b=test(tr,X);assert b==B and a<=d
    opt.cache_clear()
    return len(L)
def stats(rows):
    print(len(rows),'coord',sum(bool(r['coord'][1][0]) for r in rows),'unique',sum(r['optimal']==1 for r in rows))
    for k in ('plain','bound','coord'):
        c=Counter();t=0.0
        for r in rows:
            for a,x,z in r[k]:c.update(x);t+=z
        print(k,c,round(t,5))
    print('discovery',sum(t for r in rows for _,t in r['discovery']),'faster',sum(sum(l[2] for l in r['bound'])<sum(l[2] for l in r['plain']) for r in rows))
    print('roots at B',sum(r['bound'][1][1].get('root',0) for r in rows),sum(r['bound'][1][1].get('rootpruned',0) for r in rows),sum(r['optimal'] for r in rows))
t=time.perf_counter();D=json.load(open('small.json'));out=list(map(json.loads,open('decisions.jsonl')))
assert set(r['name'] for r in out)==set(D)
for r in out:r['optimal']=audit(*D[r['name']],r)
stats(out)
stats([r for r in out if r['slack']])
for m in ('basis','graph','old'):
    stats([r for r in out if r['name'].startswith(m) or m=='old' and not r['name'].startswith(('graph','basis'))])
print(time.perf_counter()-t,resource.getrusage(0).ru_maxrss)
