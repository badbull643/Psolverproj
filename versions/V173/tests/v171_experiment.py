"""V171 frozen prospective scale and structure experiment."""
import itertools,json,random,time,math
from pathlib import Path
from collections import Counter
from psolve import (proof_obligations as O,scoped_preferences as S,preference_learning as L,
                    evidence_allocation as E,bound_composition as B,recursive_bounds as D,
                    costed_bounds as C,task_population as Q)
from v163_experiment import Runtime
from v168_experiment import budget,names
ROOT=Path('runs/v171_development')
PROTOCOL=dict(sizes=[36,60,84],families=['random','connected','decomposable'],caps=[64000,192000,576000],
    seeds=[17101,17102],second_seed_cap=192000,arms=['V166','V171'],older_control='V163 at 192000 only',
    families_definition='random expected pair degree 6 and triple incidence 4; connected cyclic pair/three-edge structure with seeded offset; decomposable interleaved 12-vertex connected blocks, alternating two seeded patterns; no hints passed to solver',
    metric='checked interval gap (absolute and /n), exact closures, lower/upper separately; paid proxy incl construction and internal replay, search nodes, table entries/reuses, actual wall/CPU, external replay separately; no significance claim',
    pairing='same generated conflict relation, cap, root search limit, worker caps, frozen V163/V166 names; fresh runtime each arm; V171 preflight+route control only; no fit',
    audit='independent checker for each certificate; verify trace bounds with explicit feasible witnesses and disjoint packs; replay first seed middle cap at all sizes/families on both main arms; selected inherited regressions',
    limitations='synthetic exploratory matrix, two replicates middle cap, one elsewhere; positional reuse only; metadata op counter and wall/CPU, not all Python operations equal proxy; no blind G1/G2 or full archive verifier.')
def save(k,z):
    ROOT.mkdir(parents=True,exist_ok=True);(ROOT/(k+'.json')).write_text(json.dumps(z,indent=1,sort_keys=True)+'\n')
def block(rng,n):
    es={((1<<i)|(1<<((i+1)%n))) for i in range(n)}
    for arity,p in [(2,.14),(3,.035)]:
        for vs in itertools.combinations(range(n),arity):
            if rng.random()<p:es.add(sum(1<<i for i in vs))
    return B.normalized(n,es)
def data(f,n,r):
    rng=random.Random(PROTOCOL['seeds'][r]+1009*n+100003*PROTOCOL['families'].index(f));g=tuple(range(n))
    if f=='random':
        es=[sum(1<<i for i in vs) for a,p in [(2,6/(n-1)),(3,4/math.comb(n-1,2))] for vs in itertools.combinations(g,a) if rng.random()<p]
    elif f=='connected':
        d=rng.choice([2,3,4,5]);shift=rng.randrange(n)
        es=[sum(1<<v for v in {i,(i+j)%n}) for i in g for j in (1,d)]
        es += [sum(1<<v for v in {i,(i+2)%n,(i+7)%n}) for i in g if (i+shift)%3==0]
    else:
        m=n//12;patterns=[block(rng,12) for _ in range(2)]
        es=[sum(1<<(i*m+b) for i in range(12) if e>>i&1) for b in range(m) for e in patterns[b%2]]
    return g,B.normalized(n,es),None,None,0.
def cases():
    for cap in PROTOCOL['caps']:
        for n in PROTOCOL['sizes']:
            for f in PROTOCOL['families']:
                for r in range(2 if cap==PROTOCOL['second_seed_cap'] else 1):
                    yield f,n,r,cap
def label(f,n,r,cap,arm):return f'{f}_{n}_{r}_{cap}_{arm}'
def run(f,n,r,cap,arm):
    g,es,*_=data(f,n,r);ns=names();rt=Runtime();b=budget(cap);cost=C.Cost(cap)
    if arm=='V171':c=O.Controller(rt,ns['V166'],ns['V163'],b,cost)
    elif arm=='V166':c=S.Controller(rt,ns['V166'],ns['V163'],b,cost)
    else:c=L.Controller(rt,ns['V163'],b,cost)
    t=time.monotonic();cpu=time.process_time()
    cert=D.drain(c.optimize(g,es,b.search_nodes));sec=time.monotonic()-t;cpu=time.process_time()-cpu
    t=time.monotonic();v=E.verify(n,es,cert);vs=time.monotonic()-t
    assert 0<=c.paid()<=cap and not c.reserve
    for d in c.decisions:assert rt.pop.records[d['task']].status=='done'
    trace=getattr(c,'obligation_trace',[])
    for fr in trace:
        assert rt.pop.records[fr['goals']['task']].status=='done'
        if fr['route']=='guaranteed':assert rt.pop.records[fr['task']].status=='done'
    component=getattr(c,'component_trace',None)
    if component and 'goals' in component:assert rt.pop.records[component['goals']['task']].status=='done'
    z=dict(family=f,n=n,rep=r,cap=cap,arm=arm,binding=D.binding(n,es),edge_count=len(es),edges=es,
           verified=v,paid=c.paid(),seconds=sec,cpu_seconds=cpu,verify_seconds=vs,
           stats=c.stats(),certificate=cert,component=component,obligations=trace,
           meta=dict(getattr(c,'meta',{})),population_work=rt.pop.work,population_cpu_ns=rt.pop.cpu,
           term_tasks=sum(q.spec[Q.KIND]=='term' for q in rt.pop.records.values()))
    print(label(f,n,r,cap,arm),v['lower'],v['upper'],'paid',c.paid(),'seconds',round(sec,3),
          'component',component['status'] if component else '-',flush=True)
    return z
def compact(z):
    v=z['verified'];u=z['stats']['usage']
    return dict(family=z['family'],n=z['n'],rep=z['rep'],cap=z['cap'],arm=z['arm'],lower=v['lower'],upper=v['upper'],
        gap=v['upper']-v['lower'],exact=v['exact'],paid=z['paid'],seconds=z['seconds'],cpu=z['cpu_seconds'],verify=z['verify_seconds'],
        table_entries=u.get('table_entries',0),reuse=u.get('name_reuses',0),search_nodes=u.get('search_nodes',0),
        external_replay=C.metrics({},v['replay']),term_tasks=z['term_tasks'],meta=z['meta'],component=z['component']['status'] if z['component'] else None,
        statuses=dict(Counter(p['status'] for fr in z['obligations'] for p in fr['plans'].values())),
        choices=dict(Counter(fr['route'] for fr in z['obligations'])))
def main():
    save('protocol',PROTOCOL);out=[]
    for f,n,r,cap in cases():
        for arm in PROTOCOL['arms']+(['V163'] if cap==192000 else []):
            z=run(f,n,r,cap,arm);save(label(f,n,r,cap,arm),z);out.append(compact(z))
    save('summary',out)
if __name__=='__main__':main()
