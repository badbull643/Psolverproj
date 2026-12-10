import random,json,time
from collections import deque
from discover import *
def make_family(n,d,seed):
    rng=random.Random(seed); anchor=rng.randrange(n); low=[i for i in range(n) if i!=anchor]
    mons=[sum(1<<i for i in c) for c in combinations(low,d)]
    p=set(rng.sample(mons,min(len(mons),max(1,n//2))))
    p.update(1<<i for i in low if rng.randrange(3)==0)
    p=frozenset(p); rules=[]
    for i in low:
        diff=frozenset(m^(1<<i) for m in p if m&(1<<i))
        o=list(identity(n)); o[i]=o[i]^ONE; o[anchor]=o[anchor]^diff
        rules.append(Rule(tuple(o)))
    return rules,anchor,p
def bfs(rules,s,t):
    q=deque([s]); seen={s}; checks=0
    while q:
        x=q.popleft()
        if x==t:return True,len(seen),checks
        for rule in rules:
            checks+=1
            if rule.enabled(x):
                y=rule.apply(x)
                if y not in seen:seen.add(y);q.append(y)
    return False,len(seen),checks
def exhaustive_verify(n,rules,s,t,poly):
    assert ev(poly,s)!=ev(poly,t)
    for x in range(1<<n):
        for rule in rules:
            if rule.enabled(x):assert ev(poly,x)==ev(poly,rule.apply(x))
def main():
    records=[]
    for d,nvals in [(1,[8,12,20]),(2,[8,12,16,24]),(3,[8,12,16])]:
        for n in nvals:
            for seed in [1729,4049,9001]:
                rules,a,p=make_family(n,d,seed); target=1<<a
                attempts=[]; start=time.perf_counter()
                for k in range(1,d+1):
                    r=synth(n,k,rules,0,target); attempts.append(r)
                    assert (r['status']=='PROVED_UNREACHABLE')==(k==d)
                elapsed=time.perf_counter()-start
                assert set(r['polynomial'])==set(p|frozenset({1<<a}))
                if n<=12:exhaustive_verify(n,rules,0,target,r['polynomial'])
                reachable=rules[0].apply(0); neg=synth(n,d,rules,0,reachable)
                assert neg['status']=='NO_CONSERVATION_SEPARATOR'
                b=compiled_basis(n,d,rules); assert len(b.rows)==len(features(n,d))-1
                rec=dict(n=n,planted_degree=d,seed=seed,elapsed_seconds=elapsed,attempts=attempts,reachable_control=neg)
                if n<=12:
                    ts=time.perf_counter(); result,visited,checks=bfs(rules,0,target); assert not result and visited==2**(n-1)
                    rec['bfs']=dict(visited=visited,rule_checks=checks,seconds=time.perf_counter()-ts)
                records.append(rec)
                print(n,d,seed,'rounds',sum(a['rounds'] for a in attempts),'rule_checks',sum(a['rule_checks'] for a in attempts),'elapsed',round(elapsed,4),flush=True)
    rng=random.Random(7641); comparisons=0; rank_checks=0
    for case in range(60):
        n=3 if case<30 else 4; rules=[]
        for j in range(1+rng.randrange(4)):
            o=list(identity(n)); i=rng.randrange(n)
            o[i]=o[i]^frozenset(rng.sample(range(1<<n),rng.randrange(1,4)))
            guard=rng.choice([ONE,frozenset({1<<rng.randrange(n)}),frozenset({0,1<<rng.randrange(n)})])
            rules.append(Rule(tuple(o),guard))
        for d in range(1,n+1):
            cb=concrete_basis(n,d,rules); sb=compiled_basis(n,d,rules); ms=features(n,d)
            assert len(cb.rows)==len(sb.rows) and all(not cb.reduce(v)[0] for v,_ in sb.rows.values());rank_checks+=1
            for _ in range(5):
                s,t=rng.randrange(1<<n),rng.randrange(1<<n); r=synth(n,d,rules,s,t)
                expect=bool(cb.reduce(lift(ms,s)^lift(ms,t))[0]); assert (r['status']=='PROVED_UNREACHABLE')==expect
                if expect:exhaustive_verify(n,rules,s,t,r['polynomial'])
                comparisons+=1
    rule=Rule((ONE,),frozenset({0,1})); directed=synth(1,1,[rule],1,0)
    assert directed['status']=='NO_CONSERVATION_SEPARATOR' and bfs([rule],1,0)[0]==False
    out=dict(family=records,random_rank_checks=rank_checks,random_query_comparisons=comparisons,directed_counterexample=directed)
    with open('results.json','w') as f:json.dump(out,f,indent=2)
    print('PASS',len(records),'positive cases and matching reachable controls;',rank_checks,'rank comparisons;',comparisons,'random query comparisons; directed limitation confirmed',flush=True)
if __name__=='__main__':main()
