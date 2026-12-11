import json,time,resource
from functools import cache
from collections import Counter
from itertools import combinations
start=time.perf_counter();D=json.load(open('inputs.json'));raw={r['name']:r for r in map(json.loads,open('raw.jsonl'))}
def even(x):return x.bit_count()%2==0
def spaces(n):
    cur={frozenset([0])}
    while cur:
        yield cur
        cur={S.union(v^x for v in S) for S in cur for x in range(1,1<<n) if x not in S and x==min(x^v for v in S)}
def support(S,A):
    signs={0}
    for a in A:
        if a>>1 in S:signs|={x^a for x in signs}
    return 1 in signs
def direct(n,G):
    N=1<<n;allx=(1<<N)-1
    Q=[sum(1<<x for x in range(N) if not even(x&q)) for q in range(N)]
    valid=[[Q[v>>1]^(allx if v&1 else 0) for v in A] for A in G]
    @cache
    def go(X,d):
        if all(any(X&mask==X for mask in row) for row in valid):return 0
        if not d:return 999
        val=999
        for q in range(1,N):
            Y=X&Q[q]
            if Y and X!=Y:val=min(val,q.bit_count()+max(go(Y,d-1),go(X^Y,d-1)))
        return val
    d=next(i for i in range(n+1) if go(allx,i)<999)
    return d,go(allx,d),go(allx,min(n,d+1))
def checktree(G,t,path):
    if isinstance(t,list):
        assert len(t)==len(G)
        assert all(A[i]^1 in path for A,i in zip(G,t))
        return 0,0
    q=t['q'];assert q>0 and q*2 not in path and q*2+1 not in path
    r=[checktree(G,t[k],path|{x^(q*2+b) for x in path}) for b,k in enumerate(('zero','one'))]
    return 1+max(x for x,y in r),q.bit_count()+max(y for x,y in r)
stats=Counter();report={};big=json.load(open('large.json'))
for n in [4,5,6]:
    H=list(spaces(n));print(n,list(map(len,H)))
    for s,(m,G) in D.items():
        if m!=n:continue
        r=raw[s];a=r['filter'];b=r['plain'];F=r['fixed']
        for k in ('cost','depth','extra'):assert a.get(k)==b.get(k)
        d=a['depth'];c=a['cost'];e=a.get('extra',c)
        assert checktree(G,a['tree'],{0})==(d,c)
        if 'extra' in a:
            dd,ee=checktree(G,a['extra_tree'],{0});assert dd<=d+1 and ee==e
        if n<=5:assert direct(n,G)==(d,c,e);stats['direct']+=1
        j,T,L=F['joint']
        assert next(i for i,X in enumerate(H) if any(all(support(S,A) for A in G) for S in X))==j
        for A,I in zip(G,L):
            x=0
            for i in I:x^=A[i]
            assert x==1
        stats['n']+=1
        stats['beats_first']+=int(j<F['first']);stats['beats_local']+=int(j<F['local'][0]);stats['adaptive']+=int(d<j)
        stats['saves']+=int(e<c);stats['infeasible_pass']+=int(a['roots'].get(str(d-1),0)>0)
        stats['depth_sum_gain']+=int(d<sum(k.bit_length() for k in F['individual']))
        stats['filter_faster']+=int(a['seconds']<b['seconds'])
        report[s]=[F['first'],F['local'][0],j,d,c,e,a['roots'].get(str(d-1),0)]
for s,(k,t,dt) in big.items():
    if t:print('big verified',checktree(D[s][1],t,{0}))
    else:assert k==0
print(stats)
for key in ('filter','plain'):
    print(key,[sum(r[key]['counts'][i] for s,r in raw.items() if s in report) for i in ('states','tested')],sum(r[key]['seconds'] for s,r in raw.items() if s in report))
print('fixed',sum(raw[s]['fixed_t'] for s in report))
print('wall rss',time.perf_counter()-start,resource.getrusage(0).ru_maxrss)
json.dump(report,open('audit.json','w'))
