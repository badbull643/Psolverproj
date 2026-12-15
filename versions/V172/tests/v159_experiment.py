"""Prospective V159 controls. No archived local proof is loaded in cold run."""
import json,time
from pathlib import Path
from psolve import adaptive_bounds as A,bound_composition as B,projection as P,terms as T,reasoning as R,resumable_optimization as O
from v158_experiment import previous
from v157_experiment import runtime,cube
from v156_stress import source,literal_witness
ROOT=Path('runs/v159_development')
def save(label,z):
    (ROOT/(label+'.json')).write_text(json.dumps(z,indent=1,sort_keys=True)+'\n')
def acquire(label,cat,g,es=None,t=None,p=None,budget=A.Budget(),split=None):
    start=time.monotonic();a=A.Acquisition(cat,g,es,t,p,budget);discovery=time.monotonic()-start
    phases=[]
    if split is not None:
        phases.append(a.run(split))
        print(label,'first',phases[-1]['usage'],phases[-1]['best'],flush=True)
    z=a.run();z['phases']=phases;z['wall_seconds']=time.monotonic()-start;z['discovery_seconds']=discovery
    for k,c in a.certificates.items():save(label+'_'+k+'_cert',c)
    save(label+'_acquisition',z)
    print(label,z['usage'],z['best'],round(z['wall_seconds'],2),flush=True)
    return a,z
def solve(label,g,es,bound,caps,predicate):
    s=B.CoveredMaximumSession(len(g),es,bound) if bound else O.MaximumSession(len(g),es,32,0)
    stages=[]
    start=time.monotonic()
    for cap in caps:
        z=s.advance(cap);assert predicate(z['best_mask'])
        stages.append(z)
        print(label,cap,z['expanded'],z['relaxation_lower'],z['upper'],flush=True)
    save(label,dict(stages=stages,wall_seconds=time.monotonic()-start))
    return stages
def main():
    cat=A.Catalog(runtime())
    g,es=previous(4)
    a,z=acquire('cap4_cold',cat,g,es,budget=A.Budget(candidate_cap=6),split=32768)
    assert a.bound() is not None
    solve('cap4_adaptive',g,es,a.bound(),(3000,12000),lambda m:literal_witness(4,[v for i,v in enumerate(g) if m>>i&1]))
    t=source();p={'N':5};g=B.source_ground(t,p)
    # Only local projection; no global assignment family is constructed.
    a,z=acquire('cap5_warm',cat,g,t=t,p=p,budget=A.Budget(candidate_cap=2,search_nodes=0))
    if a.certificates:
        start=time.monotonic_ns()
        w=B.greedy_source(t,p,next(iter(a.certificates.values())),4,0,start+15*10**9)
        assert literal_witness(5,R.decode(w['witness'])) and w['lower']<=a.bound().root_upper
        save('cap5_result',dict(witness=w,upper=a.bound().root_upper,global_projection=False))
        print('cap5 result',w['lower'],a.bound().root_upper,flush=True)
    # Entirely fresh separate catalog, no cap-set patterns in held-out trials.
    held=A.Catalog(runtime())
    N=T.param('N');S,x,y=map(T.var,('S','x','y'))
    t=T.maximum(S,T.subsets(T.integers(0,N-1)),T.card(S),T.forall(x,S,T.forall(y,S,~(((x-y)%N==1)|((y-x)%N==1)))))
    for label,t,p in [('cycle',t,{'N':15}),('cube',cube('independent'),{'dimension':4})]:
        c=P.projection(P.descriptor(t,p));assert P.check_projection(c,True)
        g=R.decode(c['ground']);es=tuple(row['mask'] for row in c['conflicts'])
        a,z=acquire(label,held,g,es,budget=A.Budget(candidate_cap=4,search_nodes=0))
        pred=lambda m:T.fast(t.args[-1])(dict(p,S=frozenset(v for i,v in enumerate(g) if m>>i&1)))
        base=solve(label+'_baseline',g,es,None,(3000,),pred)
        result=solve(label+'_adaptive',g,es,a.bound(),(3000,),pred)
        # Independent exhaustive enumeration is post hoc only.
        truth=max(m.bit_count() for m in range(1<<len(g)) if not any(m&e==e for e in es))
        assert result[-1]['upper']==truth
        fixed=B.conflict_certificate(len(g),es,B.partitions(g,12,12)+(B.edge_cover(len(g),es),))
        b=B.verify_conflicts(len(g),es,fixed)
        control=solve(label+'_fixed',g,es,b,(3000,),pred)
        save(label+'_control',dict(truth=truth,fixed_upper=b.root_upper,fixed_entries=sum(len(p['table']) for p in fixed['patterns'].values()),adaptive_entries=z['usage'].get('table_entries',0)))
    # An unrelated coupled-component problem: 5 seven-cycles with
    # additional cross-component conflicts. Exact independent oracle
    # enumerates 7-bit components and combines them only after solving.
    groups,period=5,7
    S,x,y=map(T.var,('S','x','y'))
    ground=T.wrap(tuple((i,j) for i in range(groups) for j in range(period)))
    local=(x[0]==y[0])&((((x[1]-y[1])%period)==1)|(((y[1]-x[1])%period)==1))
    cross=(x[1]==0)&(y[1]==0)&((((x[0]-y[0])%groups)==1)|(((y[0]-x[0])%groups)==1))
    t=T.maximum(S,T.subsets(ground),T.card(S),T.forall(x,S,T.forall(y,S,~(local|cross))))
    c=P.projection(P.descriptor(t,{}));assert P.check_projection(c,True)
    g=R.decode(c['ground']);es=tuple(row['mask'] for row in c['conflicts'])
    a,z=acquire('coupled_cycles',A.Catalog(runtime()),g,es,budget=A.Budget(candidate_cap=6,search_nodes=0))
    pred=lambda m:T.fast(t.args[-1])({'S':frozenset(v for i,v in enumerate(g) if m>>i&1)})
    base=solve('coupled_cycles_baseline',g,es,None,(3000,),pred)
    result=solve('coupled_cycles_adaptive',g,es,a.bound(),(3000,),pred)
    local_truth=max(m.bit_count() for m in range(1<<period) if not any(m&(1<<j) and m&(1<<((j+1)%period)) for j in range(period)))
    witness=frozenset((i,j) for i in range(groups) for j in (1,3,5))
    assert T.fast(t.args[-1])({'S':witness}) and len(witness)==groups*local_truth
    assert result[-1]['upper']==len(witness)
    fixed=B.conflict_certificate(len(g),es,B.partitions(g,12,12)+(B.edge_cover(len(g),es),))
    b=B.verify_conflicts(len(g),es,fixed)
    solve('coupled_cycles_fixed',g,es,b,(3000,),pred)
    save('coupled_cycles_control',dict(truth=len(witness),fixed_upper=b.root_upper,fixed_entries=sum(len(p['table']) for p in fixed['patterns'].values()),adaptive_entries=z['usage'].get('table_entries',0)))
    save('population',dict(events=cat.pop.events,work=cat.pop.work,heldout_events=held.pop.events,heldout_work=held.pop.work))
if __name__=='__main__':main()
