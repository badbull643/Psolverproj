"""V161 cost-aware alternatives. Records proxy work and actual time, not interchangeable."""
import json,time,random
from pathlib import Path
from psolve import costed_bounds as C,recursive_bounds as D,projection as P,bound_composition as B,resumable_optimization as O,terms as T,reasoning as R
from v158_experiment import previous
from v157_experiment import runtime
from v156_stress import source,literal_witness
ROOT=Path('runs/v161_development')
def save(label,z):(ROOT/(label+'.json')).write_text(json.dumps(z,indent=1,sort_keys=True)+'\n')
def result(c,job,g,es):
    tid,name=job;q=c.nodes[name]['result']
    # Cover-only results can lack an incumbent. Use independent feasible
    # greedy in that case; never infer exactness from an upper alone.
    if 'best_mask' not in q:
        m=P._greedy(len(g),es,32,0);q=dict(q,best_mask=m,relaxation_lower=m.bit_count(),proved_relaxation=m.bit_count()==q['upper'])
    assert not any(e&q['best_mask']==e for e in es)
    return q
def run_graph(label,g,es,budget,cost,limit):
    c=C.Controller(runtime(),budget,cost);start=time.monotonic();job=D.drain(c.solve(g,es,limit));q=result(c,job,g,es)
    assert c.paid()<=cost.work_cap
    z=dict(result=q,stats=c.stats(),root=job[1],nodes=c.nodes,wall_seconds=time.monotonic()-start)
    save(label,z);print(label,q['relaxation_lower'],q['upper'],c.paid(),dict(c.usage),dict(c.verifier.usage),round(z['wall_seconds'],2),flush=True)
    return c,job,z
def main():
    g,es=previous(4)
    c,job,z=run_graph('cap4',g,es,D.Budget(search_nodes=112000),C.Cost(8000000),12000)
    assert literal_witness(4,[v for i,v in enumerate(g) if z['result']['best_mask']>>i&1])
    v=D.Verifier();assert v.check(job[1],c.nodes)==z['result']['upper']
    save('cap4_independent',dict(usage=dict(v.usage)))
    # Warm source uses only the locally acquired DAG; no archive proof loaded.
    t=source();p={'N':5};before=c.stats();start=time.monotonic()
    cert=D.drain(c.source(t,p))
    if cert is not None:
        b=c.bound;w=B.greedy_source(t,p,cert,4,0,time.monotonic_ns()+15*10**9)
        assert literal_witness(5,R.decode(w['witness'])) and w['lower']<=b.root_upper
        evidence=B.term_evidence(c.runtime,b)
        save('cap5_certificate',cert);save('cap5_result',dict(lower=w['lower'],upper=b.root_upper,witness=w,work_delta=c.paid()-before['paid'],usage_delta={k:v-before['usage'].get(k,0) for k,v in c.usage.items()},verification_delta={k:v-before['verification'].get(k,0) for k,v in c.verifier.usage.items()},decisions=c.decisions[len(before['decisions']):],evidence=evidence,wall_seconds=time.monotonic()-start))
        print('cap5',w['lower'],b.root_upper,c.paid()-before['paid'],dict(c.usage),flush=True)
        fresh=D.Verifier();assert fresh.verify_source(t,p,cert).root_upper==b.root_upper;save('cap5_independent',dict(usage=dict(fresh.usage)))
    else:save('cap5_result',dict(status='deferred',decisions=c.decisions[len(before['decisions']):]))
    save('population',dict(events=c.pop.events,work=c.pop.work))
    # Reproduce V160 random stress, same total weighted work ceiling
    # as 3000 direct branch constructions plus independent replay.
    rng=random.Random(160);n=60;g=tuple(range(n));es=B.normalized(n,((1<<i)|(1<<j) for i in range(n) for j in range(i+1,n) if rng.random()<.16))
    base=O.MaximumSession(n,es,32,0).advance(3000)
    h,job,a=run_graph('unstructured',g,es,D.Budget(search_nodes=3000,local_limit=1000,candidate_cap=4,quantum=256),C.Cost(192000),3000)
    assert C.metrics({'search_nodes':base['expanded']},{'replay_nodes':base['expanded']})<=192000
    save('unstructured_comparison',dict(baseline=base,policy=a['result'],baseline_paid=2*32*base['expanded'],policy_paid=h.paid()))
    # Held-out fresh seed and density, same cap; no curriculum tuned here.
    rng=random.Random(161);n=55;g=tuple(range(n));es=B.normalized(n,((1<<i)|(1<<j) for i in range(n) for j in range(i+1,n) if rng.random()<.20))
    base=O.MaximumSession(n,es,32,0).advance(3000)
    h,job,a=run_graph('heldout',g,es,D.Budget(search_nodes=3000,local_limit=1000,candidate_cap=4,quantum=256),C.Cost(192000),3000)
    save('heldout_comparison',dict(baseline=base,policy=a['result'],baseline_paid=2*32*base['expanded'],policy_paid=h.paid()))
    # Positive control with repeated structure and nontrivial original
    # predicate. Separate fresh controller.
    groups,period=5,7;S,x,y=map(T.var,('S','x','y'));G=T.wrap(tuple((i,j) for i in range(groups) for j in range(period)))
    local=(x[0]==y[0])&((((x[1]-y[1])%period)==1)|(((y[1]-x[1])%period)==1))
    cross=(x[1]==0)&(y[1]==0)&((((x[0]-y[0])%groups)==1)|(((y[0]-x[0])%groups)==1))
    t=T.maximum(S,T.subsets(G),T.card(S),T.forall(x,S,T.forall(y,S,~(local|cross))))
    co=P.projection(P.descriptor(t,{}));assert P.check_projection(co,True)
    g=R.decode(co['ground']);es=tuple(row['mask'] for row in co['conflicts'])
    h,job,a=run_graph('coupled_cycles',g,es,D.Budget(search_nodes=3000,local_limit=1000,candidate_cap=4,quantum=256),C.Cost(192000),3000)
    assert a['result']['proved_relaxation'] and a['result']['upper']==15
    assert T.fast(t.args[-1])({'S':frozenset(v for i,v in enumerate(g) if a['result']['best_mask']>>i&1)})
if __name__=='__main__':main()
