"""Exploratory compositional quotient audit. Public boundary b, private x_i.
Actions owned by one component; local labelled relation on (b,x_i).
No supplied equivalence used by refinement. Exact quotient reach only, not counts.
"""
import itertools as it, random, json,time
from collections import deque

def refine(rel,obs,B,N):
    p=[int(v) for v in obs]; rounds=0; inspected=0
    while True:
        ids={}; q=[]
        for x in range(N):
            sig=(p[x],tuple(tuple(sorted({(b1,p[y]) for b1,y in rel[b,x]})) for b in range(B)))
            inspected+=sum(len(rel[b,x]) for b in range(B)); q.append(ids.setdefault(sig,len(ids)))
        rounds+=1
        if len(set(q))==len(set(p)):return q,rounds,inspected
        p=q

def closure(rel,start):
    seen={start}; queue=deque([start]); transitions=0
    while queue:
        s=queue.popleft(); b,*xs=s
        for i,x in enumerate(xs):
            for b1,y in rel[i][b,x]:
                t=(b1,*xs[:i],y,*xs[i+1:]);transitions+=1
                if t not in seen:seen.add(t);queue.append(t)
    return seen,transitions

def quotient(rel,p,B):
    out={}
    for b in range(B):
        for x,q in enumerate(p):
            t={(b1,p[y]) for b1,y in rel[b,x]}
            if (b,q) in out:assert out[b,q]==t
            else:out[b,q]=t
    return out

def main():
    # Counterexample: A and B compete to set b irreversibly and mark their own private bit.
    A={(b,x):({(1,1-x)} if b==0 else set()) for b,x in it.product(range(2),repeat=2)}
    exact,_=closure([A,A],(0,0,0)); L={(b,x) for b,x,y in exact}; R={(b,y) for b,x,y in exact}; join={(b,x,y) for b,x in L for b1,y in R if b==b1}
    assert exact=={(0,0,0),(1,1,0),(1,0,1)} and join-exact=={(1,0,0),(1,1,1)}
    # Exhaustive concrete/quotient class comparison on fresh random finite modules.
    rows=[]
    for seed in range(93000,93100):
        rng=random.Random(seed); B=3; rel=[]; observations=[]; start=(0,0,0); N=8
        for i in range(2):
            # First 50 have hidden pairs of states with matching projected transition sets;
            # representatives chosen independently, so concrete reach need not saturate a class.
            if seed<93050:
                h=4; hidden=[x//2 for x in range(N)];rng.shuffle(hidden);obs=[q%2 for q in hidden]
                base={(b,q):{(rng.randrange(B),rng.randrange(h)) for _ in range(rng.randrange(4))} for b,q in it.product(range(B),range(h))}
                r={(b,x):{(b1,rng.choice([y for y in range(N) if hidden[y]==q])) for b1,q in base[b,hidden[x]]} for b,x in it.product(range(B),range(N))}
            else:
                obs=[rng.randrange(2) for _ in range(N)];r={(b,x):{(rng.randrange(B),rng.randrange(N)) for _ in range(rng.randrange(4))} for b,x in it.product(range(B),range(N))}
            rel.append(r);observations.append(obs)
        t=time.perf_counter(); ps=[]; cost=0; rounds=0
        for r,o in zip(rel,observations):p,k,w=refine(r,o,B,N);ps.append(p);rounds+=k;cost+=w
        qr=[quotient(r,p,B) for r,p in zip(rel,ps)]; qstart=(0,ps[0][0],ps[1][0]); qs,qw=closure(qr,qstart); qms=(time.perf_counter()-t)*1000
        t=time.perf_counter(); full,fw=closure(rel,start); fms=(time.perf_counter()-t)*1000
        image={(b,ps[0][x],ps[1][y]) for b,x,y in full}; assert image==qs
        # Count represented concrete states: this upper bound need not be exact.
        sizes=[{q:p.count(q) for q in set(p)} for p in ps]; upper=sum(sizes[0][x]*sizes[1][y] for b,x,y in qs);assert upper>=len(full)
        rows.append(dict(seed=seed,classes=[len(s) for s in sizes],full_states=len(full),quotient_states=len(qs),represented_upper=upper,full_transitions=fw,quotient_transitions=qw,refinement_edge_inspections=cost,rounds=rounds,full_ms=fms,quotient_ms=qms))
    json.dump(dict(counterexample=dict(exact=sorted(exact),projection_join=sorted(join)),records=rows),open('dynamic_results.json','w'),indent=2)
    for g in [rows[:50],rows[50:]]:
        print(dict(cases=len(g),full_states=sum(r['full_states'] for r in g),quotient_states=sum(r['quotient_states'] for r in g),count_overestimates=sum(r['represented_upper']>r['full_states'] for r in g),refinement_edge_inspections=sum(r['refinement_edge_inspections'] for r in g),full_transitions=sum(r['full_transitions'] for r in g),quotient_transitions=sum(r['quotient_transitions'] for r in g),full_ms=sum(r['full_ms'] for r in g),quotient_ms=sum(r['quotient_ms'] for r in g)))
if __name__=='__main__':main()
