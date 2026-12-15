"""Cold recursive acquisition and warm named DAG transfer, no target optimum supplied."""
import json,time
from pathlib import Path
from psolve import recursive_bounds as D,bound_composition as B,projection as P,terms as T,reasoning as R
from v158_experiment import previous
from v157_experiment import runtime
from v156_stress import source,literal_witness
ROOT=Path('runs/v160_development')
def save(label,z):
    (ROOT/(label+'.json')).write_text(json.dumps(z,indent=1,sort_keys=True)+'\n')
def main():
    c=D.Controller(runtime())
    g,es=previous(4);start=time.monotonic()
    gen=c.solve(g,es,12000);pause=None
    for event in gen:
        if event['size']==27 and event['phase']=='search' and event['spent']>=32768 and event['status']=='pending':
            pause=event;break
    assert pause is not None
    save('cold_pause',dict(event=pause,stats=c.stats()))
    print('paused',pause['spent'],c.stats()['usage'],flush=True)
    tid,name=D.drain(gen);root=c.nodes[name];q=root['result']
    assert literal_witness(4,[v for i,v in enumerate(g) if q['best_mask']>>i&1])
    assert q['expanded']==12000 and q['upper']<=27
    print('cap4',q['relaxation_lower'],q['upper'],c.stats()['usage'],c.stats()['verification'],round(time.monotonic()-start,2),flush=True)
    save('cap4_dag',dict(root=name,nodes=c.nodes));save('cap4_result',dict(result=q,stats=c.stats(),wall_seconds=time.monotonic()-start))
    # Independent verifier: whole DAG must replay exactly once per name.
    independent=D.Verifier();assert independent.check(name,c.nodes)==q['upper']
    save('cold_independent_replay',dict(usage=dict(independent.usage)))
    # Warm reuse, including a larger 81-point partial proof. Verify only
    # complete restrictions of the original source, not global projection.
    t=source();p={'N':5};before=c.stats();start=time.monotonic()
    cert=D.drain(c.source(t,p));b=c.bound
    assert b is not None and b.root_upper<=81
    use={k:c.usage[k]-before['usage'].get(k,0) for k in c.usage}
    ver={k:c.verifier.usage[k]-before['verification'].get(k,0) for k in c.verifier.usage}
    print('cap5 root',b.root_upper,'new work',use,'verification',ver,round(time.monotonic()-start,2),flush=True)
    save('cap5_certificate',cert)
    evidence=B.term_evidence(c.runtime,b)
    # greedy_source only needs first cover's vertices for preflight.
    w=B.greedy_source(t,p,cert,4,0,time.monotonic_ns()+15*10**9)
    assert literal_witness(5,R.decode(w['witness'])) and w['lower']<=b.root_upper
    save('cap5_result',dict(lower=w['lower'],upper=b.root_upper,witness=w,global_projection=False,work_delta=use,verification_delta=ver,
                            evidence=evidence,stats=c.stats(),setup_greedy_seconds=time.monotonic()-start))
    print('cap5',w['lower'],b.root_upper,'proof sizes',sorted(n['size'] for n in cert['nodes'].values()),flush=True)
    save('population',dict(events=c.pop.events,work=c.pop.work))
    # Independently recheck original source and recursively replay all names.
    verify=D.Verifier();checked=verify.verify_source(t,p,cert)
    assert checked.root_upper==b.root_upper
    save('cap5_independent_replay',dict(upper=checked.root_upper,usage=dict(verify.usage)))
    # 35-point coupled cycles from V159, separate cold catalog.
    groups,period=5,7;S,x,y=map(T.var,('S','x','y'))
    G=T.wrap(tuple((i,j) for i in range(groups) for j in range(period)))
    local=(x[0]==y[0])&((((x[1]-y[1])%period)==1)|(((y[1]-x[1])%period)==1))
    cross=(x[1]==0)&(y[1]==0)&((((x[0]-y[0])%groups)==1)|(((y[0]-x[0])%groups)==1))
    t=T.maximum(S,T.subsets(G),T.card(S),T.forall(x,S,T.forall(y,S,~(local|cross))))
    co=P.projection(P.descriptor(t,{}));assert P.check_projection(co,True)
    g=R.decode(co['ground']);es=tuple(row['mask'] for row in co['conflicts'])
    h=D.Controller(runtime(),D.Budget(search_nodes=3000,local_limit=1000))
    _,ref=D.drain(h.solve(g,es,3000));z=h.nodes[ref]['result']
    assert z['proved_relaxation'] and z['upper']==15
    assert T.fast(t.args[-1])({'S':frozenset(v for i,v in enumerate(g) if z['best_mask']>>i&1)})
    save('coupled_cycles',dict(root=ref,nodes=h.nodes,stats=h.stats(),result=z))
    print('coupled cycles',z,h.stats()['usage'],flush=True)
def stress():
    # Unstructured graph with no coordinate or component labels. Compare
    # the same total construction/outer branch-node ceiling; verification
    # and table work accounted separately, not equated to branch nodes.
    import random
    from psolve import resumable_optimization as O
    rng=random.Random(160);n=60;g=tuple(range(n))
    es=B.normalized(n,((1<<i)|(1<<j) for i in range(n) for j in range(i+1,n) if rng.random()<.16))
    start=time.monotonic();base=O.MaximumSession(n,es,32,0).advance(3000);bt=time.monotonic()-start
    h=D.Controller(runtime(),D.Budget(search_nodes=3000,local_limit=1000,candidate_cap=4,quantum=256))
    start=time.monotonic();_,ref=D.drain(h.solve(g,es,3000));at=time.monotonic()-start
    z=h.nodes[ref]['result']
    for q in (base,z):
        assert not any(e&q['best_mask']==e for e in es) and q['relaxation_lower']==q['best_mask'].bit_count()
    assert h.usage['search_nodes']<=3000
    v=D.Verifier();assert v.check(ref,h.nodes)==z['upper']
    save('unstructured_graph',dict(seed=160,n=n,edges=list(es),baseline=base,adaptive=z,stats=h.stats(),root=ref,nodes=h.nodes,
                                  baseline_seconds=bt,adaptive_seconds=at,independent_replay=dict(v.usage)))
    print('unstructured graph',base['relaxation_lower'],base['upper'],'recursive',z['relaxation_lower'],z['upper'],h.stats()['usage'],flush=True)
if __name__=='__main__':
    main()
    stress()
