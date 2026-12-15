"""V158 opt-in checked local bound experiments.
Primary uses exact rechecked V156 projection certificates; no independent
oracle is supplied to construction, bounds, or search.
"""
import json,time
from pathlib import Path
from psolve import bound_composition as B,projection as P,reasoning as R,terms as T,resumable_optimization as O,compose_agenda as A,task_population as Q,lane_tasks as L
from v156_stress import source,independent_lines,literal_witness
from v157_experiment import runtime
ROOT=Path('runs/v158_development')
F=json.loads(Path('tests/fixtures/v158_bounds.json').read_text())
def save(name,z):
    p=ROOT/(name+'.json');q=p.with_suffix('.tmp');q.write_text(json.dumps(z,indent=1,sort_keys=True)+'\n');q.replace(p)
def previous(d):
    c=json.loads(Path(f'runs/v156_development/projection_certificate_{d}.json').read_text())
    assert P.check_projection(c,True) and c['complete']
    g=R.decode(c['ground']);es=tuple(r['mask'] for r in c['conflicts'])
    obs={frozenset(v for i,v in enumerate(g) if e>>i&1) for e in es}
    assert obs==independent_lines(d)[1]
    return g,es
def search(s,tag,caps,predicate):
    start=time.monotonic_ns();deadline=start+F['optimizer_wall_seconds']*10**9;rows=[]
    initial=s.snapshot()
    for cap in caps:
        reason=None
        while s.nodes<cap:
            q=s.advance(min(cap,s.nodes+256),deadline)
            if s.stop!='node_cutoff':reason=s.stop;break
            if len(s.heap)>=F['frontier_guard']:reason='frontier_guard';break
        q=s.snapshot()
        assert predicate(q['best_mask'])
        row=dict(requested_cap=cap,stop=reason or 'node_cutoff',wall_seconds=(time.monotonic_ns()-start)/1e9,search=q)
        rows.append(row)
        print(tag,cap,q['expanded'],q['relaxation_lower'],q['upper'],row['stop'],round(row['wall_seconds'],3),flush=True)
        if reason or q['proved_relaxation']:break
    z=dict(initial=initial,stages=rows,greedy_calls=s.greedy_calls,bound_calls=s.bound.calls if hasattr(s,'bound') else None)
    save(tag,z)
    return z
def cap_case(d,proof=None):
    g,es=previous(d);n=len(g)
    def pred(m):return literal_witness(d,[v for i,v in enumerate(g) if m>>i&1])
    caps=F['dimension3_caps'] if d==3 else F['dimension4_caps']
    base=search(O.MaximumSession(n,es,F['optimizer_restarts'],F['seed']),f'cap{d}_baseline',caps,pred)
    start=time.monotonic()
    defs=B.partitions(g,F['local_table_cap'],F['partition_cap'],F['seed'])
    cert=B.conflict_certificate(n,es,defs);bound=B.verify_conflicts(n,es,cert)
    setup=time.monotonic()-start;save(f'cap{d}_table_cert',cert)
    print('table setup',d,len(cert['covers']),len(cert['patterns']),bound.root_upper,round(setup,3),flush=True)
    result=search(B.CoveredMaximumSession(n,es,bound,F['optimizer_restarts'],F['seed']),f'cap{d}_table',caps,pred)
    save(f'cap{d}_table_setup',dict(wall_seconds=setup,covers=len(cert['covers']),patterns=len(cert['patterns']),root_upper=bound.root_upper,table_entries=sum(len(p['table']) for p in cert['patterns'].values())))
    if d==3:
        last=result['stages'][-1]['search']
        assert last['proved_relaxation'] and last['upper']==9
        proof=B.search_proof(n,es,cert,caps[-1],last,F['optimizer_restarts'],F['seed'])
        assert B.verify_search_proof(proof)==9;save('named_cap3_search',proof)
        return proof
    start=time.monotonic();sc=B.conflict_search_certificate(n,es,B.partitions(g,F['local_search_block_cap'],F['search_partition_cap']),[proof])
    sb=B.verify_conflict_search(n,es,sc);joint=B.CombinedBound(bound,sb);setup2=time.monotonic()-start
    save('cap4_search_cert',sc)
    print('search setup',d,len(sc['covers']),sb.root_upper,round(setup2,3),flush=True)
    search(B.CoveredMaximumSession(n,es,joint,F['optimizer_restarts'],F['seed']),'cap4_hierarchical',caps,pred)
    save('cap4_search_setup',dict(wall_seconds=setup2,covers=len(sc['covers']),patterns=len(sc['proofs']),root_upper=sb.root_upper))
def large(proof):
    t=source();p={'N':5};g=B.source_ground(t,p);n=len(g)
    assert n==243
    try:P.inspect(P.descriptor(t,p))
    except P.Unsupported as e:old_reason=str(e)
    else:raise AssertionError('old ground cap unexpectedly changed')
    start=time.monotonic();defs=B.partitions(g,F['local_table_cap'],F['dimension5_local_covers'])
    c=B.source_certificate(t,p,defs);b=B.verify_source(t,p,c);a=time.monotonic()-start;save('cap5_table_cert',c)
    start=time.monotonic();defs=B.partitions(g,F['local_search_block_cap'],F['dimension5_search_covers'])
    s=B.source_search_certificate(t,p,defs,[proof]);sb=B.verify_source_search(t,p,s);h=time.monotonic()-start;save('cap5_search_cert',s)
    # Same checked source binding, no global projected conflict family.
    joint=B.CombinedBound(b,sb)
    start=time.monotonic_ns();w=B.greedy_source(t,p,c,F['dimension5_greedy_restarts'],F['seed'],start+F['dimension5_greedy_wall_seconds']*10**9)
    assert literal_witness(5,R.decode(w['witness'])) and w['lower']<=joint.root_upper
    z=dict(ground=n,global_ordered_triples=n**3,legacy_rejection=old_reason,
           global_projection_performed=False,table_upper=b.root_upper,search_upper=sb.root_upper,upper=joint.root_upper,
           lower=w['lower'],witness=w,table_setup_seconds=a,search_setup_seconds=h,greedy_seconds=(time.monotonic_ns()-start)/1e9,
           table_patterns=len(c['patterns']),search_patterns=len(s['proofs']),table_blocks=sum(len(x['blocks']) for x in c['covers']),
           search_blocks=sum(len(x['blocks']) for x in s['covers']))
    save('cap5_result',z);print('cap5',w['lower'],joint.root_upper,z['table_blocks'],z['search_blocks'],flush=True)
    return joint
def odd_cycle():
    N=T.param('N');S,a,b=map(T.var,('S','a','b'));G=T.integers(0,N-1)
    t=T.maximum(S,T.subsets(G),T.card(S),T.forall(a,S,T.forall(b,S,~(((a-b)%N==1)|((b-a)%N==1)))))
    n=F['heldout_odd_cycle'];p={'N':n};c=P.projection(P.descriptor(t,p))
    assert P.check_projection(c,True)
    g=R.decode(c['ground']);es=tuple(r['mask'] for r in c['conflicts'])
    def pred(m):return T.fast(t.args[-1])({'N':n,'S':frozenset(v for i,v in enumerate(g) if m>>i&1)})
    baseline=search(O.MaximumSession(n,es,F['optimizer_restarts'],F['seed']),'cycle_baseline',(3000,),pred)
    # Exact positive integer overlap combination, each edge block weight 1,
    # coverage denominator 2. No cycle-specific code in bound module.
    cover=B.edge_cover(n,es);cert=B.conflict_certificate(n,es,(cover,));b=B.verify_conflicts(n,es,cert)
    result=search(B.CoveredMaximumSession(n,es,b,F['optimizer_restarts'],F['seed']),'cycle_cover',(3000,),pred)
    truth=max(m.bit_count() for m in range(1<<n) if not any(m&((1<<i)|(1<<((i+1)%n)))==((1<<i)|(1<<((i+1)%n))) for i in range(n)))
    assert result['stages'][-1]['search']['upper']==truth
    save('cycle_cert',cert);save('cycle_truth',dict(exact=truth,root_upper=b.root_upper,baseline=baseline['initial']['upper']))
def task_control(joint):
    # Real V157 TaskBounds adapter; re-check named representation through
    # a fresh actual transport task. Actual term tasks validate coverage.
    r=runtime()
    stored=json.loads(Path('runs/v157_development/cold_cap3_certificate.json').read_text())
    t=source();p={'N':3};c=A.context(t,p,r.limits['assignment_cap']);expr,_=A.execute(c,stored['program'])
    pid=r.pop.submit(L.proof_descriptor(L.sources([c]),expr));r.pop.step(pid);r.adopt(pid,True)
    a=B.TaskBounds(r);cert=json.loads((ROOT/'cap3_table_cert.json').read_text())
    name,evidence=a.register(pid,cert)
    i=r.pop.submit(Q.descriptor('optimize',t,p,options={'bounds':name,'limit':F['task_cap'],'quantum':F['task_quantum']},deps=(pid,)))
    phases=[];hold=None
    for steps in (2,32):
        if r.pop.records[i].status=='done':break
        r.pop.advance(min(r.pop.max_steps,r.pop.tick+steps),scope=(i,));rec=r.pop.records[i]
        phases.append(dict(status=rec.status,spent=rec.spent,public=R.encode(rec.public)))
        if rec.status=='pending':hold=rec.continuation
    assert rec.status=='done' and hold is rec.continuation and rec.continuation.session.greedy_calls==1
    z=rec.result['solve'];ref=json.loads((ROOT/'cap3_table.json').read_text())['stages'][0]['search']
    assert z['search']==ref
    # Coverage arithmetic also verified as actual term tasks on the 243
    # point source, without claiming that its original optimizer admitted.
    large_evidence=B.term_evidence(r,joint)
    wrong=r.pop.submit(Q.descriptor('optimize',t,{'N':4},options={'bounds':name,'limit':100,'quantum':100},deps=(pid,)))
    r.pop.step(wrong);assert r.pop.records[wrong].status=='failed'
    save('task_control',dict(mode='existing_optimize',proof_task=pid,task=i,bound_name=name,phases=phases,solve=z,
                             evidence=evidence,large_evidence=large_evidence,foreign_task=wrong,foreign_result=r.pop.records[wrong].result,
                             events=r.pop.events,work=r.pop.work,retained=True))
    print('task',z['lower'],z['upper'],len(evidence),len(large_evidence),flush=True)
def main():
    proof=cap_case(3);cap_case(4,proof);joint=large(proof);odd_cycle();task_control(joint)
if __name__=='__main__':main()
