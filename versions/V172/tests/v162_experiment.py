"""V162 frozen root policy. Cold literal and checked-representation controls.
No optimum or target-specific strategy supplied to the controller."""
import json,random,time,sys
from pathlib import Path
from psolve import evidence_allocation as E,costed_bounds as C,recursive_bounds as D,bound_composition as B,reasoning as R,projection as P
from v161_end_to_end_challenge import grid,interval,cap,from_transport,independently_check,PROTOCOL
from v157_experiment import runtime

ROOT=Path('runs/v162_development')
OLD=Path('runs/end_to_end_challenge')
def save(label,z):
    p=ROOT/(label+'.json');q=p.with_suffix('.tmp');q.write_text(json.dumps(z,indent=1,sort_keys=True)+'\n');q.replace(p)
def load(p):return json.loads(p.read_text())
def run(label,g,es,r,limit=100000,work=8000000):
    c=E.Controller(r,D.Budget(search_nodes=112000 if limit==100000 else limit,local_limit=100000 if limit==100000 else 1000,
                            candidate_cap=6 if limit==100000 else 4,quantum=8192 if limit==100000 else 256),
                   C.Cost(work),E.Policy())
    start=time.monotonic();cert=D.drain(c.optimize(g,es,limit));elapsed=time.monotonic()-start
    check=E.verify(len(g),es,cert)
    assert c.paid()<=work and not c.reserve
    witness=frozenset(v for i,v in enumerate(g) if cert['witness']['mask']>>i&1)
    z=dict(label=label,ground=len(g),conflicts=len(es),verified=check,seconds=elapsed,stats=c.stats(),joint_decisions=c.root_decisions,
           witness=R.encode(witness),certificate=cert)
    save(label,z)
    print(label,check,'paid',c.paid(),'nodes',c.usage['search_nodes'],'root_greedy',c.usage['root_greedy_offers'],
          'batches',[(e['restarts'],e['seed'],e['gain']) for e in c.events if e['event']=='witness_batch'],'secs',round(elapsed,2),flush=True)
    return z,witness
def literal(label,t,p,cold):
    r=runtime(radius=64,variant_cap=64)
    start=time.monotonic()
    if cold:
        s=r.request(t,p);s.advance(PROTOCOL['representation_trial_cap'],PROTOCOL['transfer_cap'],
                     time.monotonic_ns()+PROTOCOL['representation_wall_seconds']*10**9)
        assert s.status=='represented'
        _,rep,_,_=r.checked(s.proof);save(label+'_representation_run',s.report())
        trials=s.spent
    else:
        rep=load(OLD/(label+'_representation_certificate.json'));trials=0
    g,es=from_transport(t,p,rep);rep_seconds=time.monotonic()-start
    z,w=run(label,g,es,r)
    check,lit=independently_check(t,p,'synthesized_transport',rep,z['certificate']['root'],z['certificate']['nodes'],w,z['verified'])
    z.update(cold_representation=cold,representation_trials=trials,representation_seconds=rep_seconds,
             original_check=check,total_seconds=time.monotonic()-start)
    save(label,z);save(label+'_representation',rep)
    save(label+'_population',dict(events=r.pop.events,work=r.pop.work))
    print(label,'literal independently checked',check,'total',round(z['total_seconds'],2),flush=True)
def controls():
    old=load(Path('runs/v160_development/coupled_cycles.json'));node=old['nodes'][old['root']]
    run('coupled35',tuple((i,j) for i in range(5) for j in range(7)),tuple(node['edges']),runtime(),3000,192000)
    for seed,n,p in ((160,60,.16),(161,55,.20),(162,48,.18)):
        rng=random.Random(seed);es=B.normalized(n,((1<<i)|(1<<j) for i in range(n) for j in range(i+1,n) if rng.random()<p))
        run('random'+str(seed),tuple(range(n)),es,runtime(),3000,192000)
if __name__=='__main__':
    save('protocol',dict(policy=vars(E.Policy()),cost=vars(C.Cost()),root_node_cap=100000,
        literal_cases={'grid6':'cold','grid7':'cold','cap3':'checked prior representation','interval29':'checked prior representation'},
        controls=['coupled35','random160','random161','random162 (new holdout)'],
        notes='Shared policy, no target optimum; root greedy vertex offers and conflict checks additional charged proxies; representation reported separately.'))
    mode=sys.argv[1] if len(sys.argv)>1 else 'all'
    if mode in ('all','grid'): 
        literal('grid6',grid(),{'N':6},True);literal('grid7',grid(),{'N':7},True)
    if mode in ('all','other'):
        literal('cap3',cap(),{'N':3},False);literal('interval29',interval(),{'N':29},False)
    if mode in ('all','controls'):controls()
