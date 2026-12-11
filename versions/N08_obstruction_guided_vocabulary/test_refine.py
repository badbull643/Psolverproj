from refine import *
from random import Random
from time import perf_counter
import json

def cost(m,weights):return sum(weights[i] for i in bits(m))
def minimum_brute(p,weights,pred):
    return next((m for m in sorted(range(1<<p),key=lambda m:(cost(m,weights),m)) if pred(m)),None)
def brute_conservation(selected,edges,s,t,values):
    c=selected
    while True:
        if dot(c,values[s]^values[t]) and all(not dot(c,values[x]^values[y]) for x,y in edges):return True
        if not c:return False
        c=(c-1)&selected

def brute_direction(selected,edges,s,t,values):
    reach={s}
    while True:
        seen={values[x]&selected for x in reach}
        more={x for x,v in enumerate(values) if v&selected in seen}
        more.update(y for x,y in edges if x in reach)
        if more<=reach:return t not in reach
        reach.update(more)

def graph(n,rules):return [(x,r.apply(x)) for x in range(1<<n) for r in rules if r.enabled(x)]
def triangular(n,terms,directed=False):
    rules=[]
    for i in range(1,n):
        out=list(identity(n));out[i]^=ONE
        out[0]^=frozenset(m^(1<<i) for m in terms if m&(1<<i))
        rules.append(Rule(tuple(out)))
    if directed:
        out=list(identity(n));out[0]^=ONE
        rules.append(Rule(tuple(out),ONE^frozenset({1})^frozenset(terms)))
    return rules

def check_cuts(out,p,weights,pred):
    feasible=[m for m in range(1<<p) if pred(m)]
    for c in out['cuts']:assert all(c&m for m in feasible)
    optimum=min((cost(m,weights) for m in feasible),default=None)
    assert out.get('cost')==optimum
    return len(feasible)

def main():
    rng=Random(4172026); stats={};start=perf_counter()
    for p in range(1,10):
        for _ in range(20):
            weights=[rng.randrange(1,6) for i in range(p)];cuts=[rng.randrange(1<<p) for i in range(rng.randrange(12))]
            got,_=minimum_hit(cuts,weights); expect=minimum_brute(p,weights,lambda m:all(m&c for c in cuts))
            assert (got is None)==(expect is None)
            if got is not None:assert cost(got,weights)==cost(expect,weights) and all(got&c for c in cuts)
    print('weighted hitting sets: 180 exhaustive comparisons PASS',flush=True)
    stats['weighted_hitting_set_checks']=180
    c_cases=[];d_cases=[]
    for case in range(80):
        n=3;ms=features(n,2);base=ms[:rng.randrange(3)];pool=ms[len(base):];b=len(base);p=len(pool)
        rules=[]
        for _ in range(rng.randrange(1,5)):
            out=list(identity(n));i=rng.randrange(n);out[i]^=frozenset(rng.sample(range(1<<n),rng.randrange(1,4)))
            rules.append(Rule(tuple(out),rng.choice([ONE,frozenset({1<<rng.randrange(n)}),frozenset({0,1<<rng.randrange(n)})])))
        s,t=rng.sample(range(1<<n),2);weights=[rng.randrange(1,5) for _ in pool]
        values=[lift(ms,x) for x in range(1<<n)];edges=graph(n,rules);fixed=(1<<b)-1
        co=ConservationOracle(rules,s,t,base,pool);out=optimise(co,weights)
        f=check_cuts(out,p,weights,lambda m:brute_conservation(fixed|(m<<b),edges,s,t,values));c_cases.append(dict(status=out['status'],cost=out.get('cost'),feasible=f,queries=len(out['trace'])))
        do=DirectionOracle(values,edges,s,t,b,p);out=optimise(do,weights)
        f=check_cuts(out,p,weights,lambda m:brute_direction(fixed|(m<<b),edges,s,t,values));d_cases.append(dict(status=out['status'],cost=out.get('cost'),feasible=f,queries=len(out['trace'])))
    print('random weighted vocabulary checks: 80 conservation + 80 directional PASS',flush=True)
    stats['random_conservation']=c_cases;stats['random_direction']=d_cases
    sparse=[]
    for n,degree,h in [(6,2,1),(8,2,2),(10,2,3),(12,2,2),(16,2,1),(8,3,2),(12,3,1)]:
        pool=tuple(m for m in features(n,degree) if m.bit_count()>=2);base=features(n,1)
        options=[m for m in pool if not m&1 and m.bit_count()==degree]
        terms=rng.sample(options,h);rules=triangular(n,terms);co=ConservationOracle(rules,0,1,base,pool)
        ts=perf_counter();out=optimise(co,[1]*len(pool));elapsed=perf_counter()-ts
        assert out['status']=='PROVED_UNREACHABLE' and out['cost']==h and set(out['trace'][-1]['polynomial'])==set(terms)|{1}
        row=dict(n=n,degree=degree,terms=terms,pool=len(pool),cost=h,queries=len(out['trace']),constraints=len(co.rows),rule_checks=co.checks,compiled_columns=co.compiled_columns,possible_columns=len(rules)*len(co.ms),compiled_terms=co.compiled_terms,elapsed_seconds=elapsed,certificate=out)
        sparse.append(row);print('sparse',n,degree,'pool',len(pool),'chosen',h,'queries',row['queries'],'seconds',round(elapsed,3),flush=True)
    stats['sparse']=sparse
    directional=[]
    for n,terms in [(4,[6]),(5,[6,24]),(6,[6,24,48]),(7,[14,48]),(8,[6,24,96])]:
        rules=triangular(n,terms,True);edges=graph(n,rules)
        base=(1,);pool=tuple(m for m in features(n,max(m.bit_count() for m in terms)) if m!=1)
        ms=base+pool;values=[lift(ms,x) for x in range(1<<n)]
        do=DirectionOracle(values,edges,1,0,1,len(pool));ts=perf_counter();out=optimise(do,[1]*len(pool));elapsed=perf_counter()-ts
        assert out['status']=='PROVED_UNREACHABLE'
        co=ConservationOracle(rules,1,0,base,pool);negative=optimise(co,[1]*len(pool));assert negative['status']=='NO_SEPARATOR_IN_POOL'
        row=dict(n=n,pool=len(pool),terms=terms,cost=out['cost'],chosen=[pool[i] for i in bits(out['mask'])],queries=len(out['trace']),edge_scans=do.checks,elapsed_seconds=elapsed,certificate=out,conservation_negative=negative)
        directional.append(row);print('directed',n,'pool',len(pool),'chosen',row['chosen'],'queries',row['queries'],'seconds',round(elapsed,3),flush=True)
        rev=DirectionOracle(values,edges,0,1,1,len(pool));assert optimise(rev,[1]*len(pool))['status']=='NO_SEPARATOR_IN_POOL'
    stats['directional']=directional;stats['elapsed_seconds']=perf_counter()-start
    with open('results.json','w') as f:json.dump(stats,f,indent=2)
    print('PASS all tests',round(stats['elapsed_seconds'],3),'seconds',flush=True)
if __name__=='__main__':main()
