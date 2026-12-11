import json,itertools as it,random,time
from collections import defaultdict,Counter
from functools import lru_cache
from engine import run
P=json.load(open('protocol.json')); R=[json.loads(l) for l in open('results.jsonl')]

def brute(c, widths_order=None):
    # Independent predicates and direct enumeration, not residual transitions.
    n,d=c['n'],c['d']; fs=[]
    for f in c['factors']:
        s=f['scope']; k=f['kind']; allowed=set(map(tuple,f.get('allowed',[])))
        if k=='table': fs.append((s,lambda t,A=allowed:t in A))
        elif k=='sum':fs.append((s,lambda t,a=f['coeff'],b=f['rhs']:sum(x*y for x,y in zip(t,a))==b))
        else:fs.append((s,lambda t,a=f['coeff'],b=f['rhs'],m=f['mod']:(sum(x*y for x,y in zip(t,a))-b)%m==0))
    count=0; marg=[[0]*d for _ in range(n)]; sols=[]
    for x in it.product(range(d),repeat=n):
        if all(test(tuple(x[v] for v in s)) for s,test in fs):
            count+=1
            for v,a in enumerate(x):marg[v][a]+=1
            if widths_order is not None:sols.append(tuple(x[v] for v in widths_order))
    widths=None
    if widths_order is not None:
        widths=[]
        for i in range(n+1):
            rows=defaultdict(set)
            for s in sols:rows[s[:i]].add(s[i:])
            distinct={frozenset(v) for v in rows.values()}
            if len(rows)<d**i:distinct.add(frozenset())
            widths.append(len(distinct))
    return count,marg,widths

def gridref(r,c,d,kind):
    def ok(a,b):return not(a==b==1) if kind=='independent' else a!=b
    rows=[t for t in it.product(range(d),repeat=c) if all(ok(a,b) for a,b in zip(t,t[1:]))]
    adj={x:[y for y in rows if all(ok(a,b) for a,b in zip(x,y))] for x in rows}
    f=[{x:1 for x in rows}];
    for i in range(1,r):f.append({x:sum(f[-1][y] for y in adj[x]) for x in rows})
    count=sum(f[-1].values()); marg=[]
    for i in range(r):
        for j in range(c):marg.append([sum(f[i][x]*f[r-1-i][x] for x in rows if x[j]==a) for a in range(d)])
    return count,marg

def dominoref(c,r,k):
    edges=[(i*k+j,(i+1)*k+j) for i in range(r-1) for j in range(k)]+[(i*k+j,i*k+j+1) for i in range(r) for j in range(k-1)]
    adj=[[] for _ in range(r*k)]
    for a,b in edges:adj[a].append(b);adj[b].append(a)
    @lru_cache(None)
    def rec(mask):
        if not mask:return 1
        a=(mask&-mask).bit_length()-1
        return sum(rec(mask^(1<<a)^(1<<b)) for b in adj[a] if mask>>b&1)
    full=(1<<(r*k))-1; count=rec(full); marg=[]
    for a,b in edges:
        y=rec(full^(1<<a)^(1<<b));marg.append([count-y,y])
    return count,marg

def partitionref(n):
    target=n*(n+1)//4
    def poly(skip):
        p=[1]+[0]*target
        for a in range(1,n+1):
            if a!=skip:
                for j in range(target,a-1,-1):p[j]+=p[j-a]
        return p
    cnt=poly(0)[target]; marg=[]
    for a in range(1,n+1):
        p=poly(a);marg.append([p[target],p[target-a] if target>=a else 0])
    return cnt,marg

checked=0; margchecked=0; refs={}
for c in P['cases']:
    name=c['id']; k=name.split('-')[0]
    if k in ('independent','colour'):
        r,s=map(int,name.split('-')[1].split('x')); count,marg=gridref(r,s,c['d'],k)
    elif k=='domino':
        r,s=map(int,name.split('-')[1].split('x')); count,marg=dominoref(c,r,s)
    elif k=='partition':count,marg=partitionref(c['n'])
    else:count,marg,_=brute(c)
    refs[name]={'count':count,'marginals':marg}
    for rec in R:
        if rec['id']!=name or rec['status']!='exact':continue
        assert rec['count']==count,(name,rec['arm'],rec['count'],count);checked+=1
        if 'marginals' in rec:assert rec['marginals']==marg; margchecked+=1
    print(name,count,'verified',flush=True)
randomtests=0; widthtests=0
for seed in range(92000,92080):
    rng=random.Random(seed);n=rng.randrange(1,8);d=rng.choice([2,3]);fs=[]
    for j in range(rng.randrange(0,6)):
        s=rng.sample(range(n),rng.randrange(1,n+1));k=rng.choice(['table','sum','mod']); f=dict(scope=s,kind=k)
        if k=='table':f['allowed']=[list(t) for t in it.product(range(d),repeat=len(s)) if rng.random()<.6]
        else:f.update(coeff=[rng.randrange(-3,4) for _ in s],rhs=rng.randrange(-4,5),mod=3 if k=='mod' else None)
        fs.append(f)
    c=dict(id=str(seed),n=n,d=d,factors=fs)
    for arm in P['arms']:
        res=run(c,arm,200000);assert res['status']=='exact';cnt,marg,widths=brute(c,res['order'] if arm.startswith('quotient') else None);assert cnt==res['count'];randomtests+=1
        if arm.startswith('quotient'):
            assert marg==res['marginals']
            if res['residual_widths']:assert widths==res['residual_widths'],(seed,widths,res['residual_widths']);widthtests+=1
            # Exhaustively evaluate the emitted diagram, not just counts.
            if 'diagram' in res:
                dia=res['diagram']; fcount=0
                for a in it.product(range(d),repeat=n):
                    q=dia['root']
                    for i,v in enumerate(dia['order']):q=dia['rows'][i][q][a[v]]
                    # Verify each assignment using original constraints.
                    truth=True
                    for f in fs:
                        t=tuple(a[v] for v in f['scope']);k=f['kind']
                        if k=='table':truth &= list(t) in f['allowed']
                        else:
                            z=sum(x*y for x,y in zip(t,f['coeff']))-f['rhs'];truth &= z==0 if k=='sum' else z%f['mod']==0
                    assert bool(q)==truth
result=dict(benchmark_cases=len(refs),decisive_count_checks=checked,marginal_record_checks=margchecked,random_cases=80,random_arm_checks=randomtests,exact_width_checks=widthtests,notes='Independent reference algorithms; internal audit, not independent peer review.')
json.dump(refs,open('reference_results.json','w'),indent=2);json.dump(result,open('verification.json','w'),indent=2);print(result)
