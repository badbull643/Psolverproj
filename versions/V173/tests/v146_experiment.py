"""Frozen task population experiments: real previous operations and
self-application to an ordinary maximum-subset scheduling term."""
import sys,time
from pathlib import Path
from psolve import task_population as Q, task_capabilities as K, terms as T, reasoning as R, compose_agenda as A, symbolic_control as M, proof_activation as G, resumable_optimization as O, projection as P
from psolve.spec import Spec
from acquisition_experiment import library,registry
from symbolic_control_experiment import read,save,digest
ROOT=Path('runs/v146_development')
def frozen():
    for line in (ROOT/'evaluation_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d
    return read(Path('tests/fixtures/v146_tasks.json'))
def runtime(f):
    k=K.Capabilities(f,library());return Q.Population(k.handlers(),f['max_objects'],f['max_depth'],f['max_steps'])
def rep_spec(t,p,f,arms=('primitive',),depth=0,meta=False,locks=()):
    return Q.descriptor('represent',t,p,dict(limit=f['meta_representation_cap'] if meta else f['representation_cap'],arms=arms),depth=depth,locks=locks)
def add_process(pop,t,p,f,arms=('primitive',),depth=0,meta=False,locks=()):
    r=pop.submit(rep_spec(t,p,f,arms,depth,meta,locks))
    proof=pop.submit(Q.descriptor('proof',deps=(r,),depth=depth))
    opt=pop.submit(Q.descriptor('optimize',options=dict(limit=f['solve_cap'],quantum=f['solve_quantum']),deps=(r,),depth=depth))
    return r,proof,opt
def read_process(pop,ids):
    return [dict(status=pop.records[i].status,result=pop.records[i].result,public=R.encode(pop.records[i].public),spent=pop.records[i].spent) for i in ids]
def direct(t,p,f,arms,cap):
    c=A.context(t,p,f['assignment_cap']);lib=library();port=M.LivePortfolio([c],{a:(lambda a=a:registry(a,lib)) for a in arms},f,f['pause_policy'])
    port.alloc=M.RoundRobinAllocation(f['pause_policy'],arms,f['quantum'])
    stop=port.advance(cap);best=port.alloc.best
    assert best is not None;cert=port.checked[A.distill(c,R.decode(best['expanded']))['name']]['checks'][0]['certificate']
    rec=dict(certificate=cert,best=best,steps=port.steps,decisions=port.alloc.decisions,checked=port.checked,stop=stop,spent=port.alloc.spent)
    diag=G.extremal(cert)
    return rec,diag,c
def assert_process(pop,ids,t,p,f,arms,meta=False):
    r,proof,op=[pop.records[i] for i in ids]
    start=time.process_time_ns()
    rec,diag,c=direct(t,p,f,arms,f['meta_representation_cap'] if meta else f['representation_cap'])
    assert A.canonical(r.result)==A.canonical(rec)
    assert A.canonical(proof.result['diagnostic'])==A.canonical(diag)
    if op.status=='done':
        res=A.optimize(c,rec['certificate'],node_cap=op.result['cap'],restarts=f['restarts'],seed=f['seed'])
        assert A.canonical(res)==A.canonical(op.result['solve'])
        val=T.fast(t)(p);assert res['lower']<=val<=res['upper']
        assert A.C.eval_term(R.decode(rec['certificate']['projected']),p)==val
    else:
        assert op.status=='failed';assert A.optimize(c,rec['certificate'],node_cap=f['solve_cap']) is None
        val=T.fast(t)(p);assert A.C.eval_term(R.decode(rec['certificate']['projected']),p)==val
    return time.process_time_ns()-start,R.encode(val)
def external(row,f,mode='primitive'):
    t=Spec('tests/task_encodings/'+row['encoding']+'.py').term;p={'N':row['N']};arms=('primitive',) if mode=='primitive' else ('primitive','intermediate','hierarchical')
    pop=runtime(f);start=time.process_time_ns();ids=add_process(pop,t,p,f,arms)
    # Two clients ask for identical proof/solve work; reuse equal descriptors.
    assert add_process(pop,t,p,f,arms)==ids
    # An ordinary term task consumes the checked proof's *public* value.
    q=T.param('_proof');consumer=pop.submit(Q.descriptor('term',q[2]-q[3],options=dict(input_names=('_proof',)),deps=(ids[1],)))
    assert pop.advance(3)=='transition_cutoff';retained=pop.records[ids[0]].continuation
    stop=pop.advance(f['max_steps']);assert pop.records[ids[0]].continuation is retained
    assert stop=='quiescent' and pop.records[consumer].status=='done'
    cpu=time.process_time_ns()-start;direct_cpu,val=assert_process(pop,ids,t,p,f,arms)
    # Matched scheduling control uses same population operations, literal
    # readiness/priority instead of T selection, no new solver code.
    other=runtime(f);ids2=add_process(other,t,p,f,arms);assert add_process(other,t,p,f,arms)==ids2
    other.submit(Q.descriptor('term',q[2]-q[3],options=dict(input_names=('_proof',)),deps=(ids2[1],)))
    other.advance(f['max_steps'],symbolic=False)
    assert A.canonical(other.events)==A.canonical(pop.events)
    print('external',row,mode,'trials',pop.work.get('represent'),'status',pop.records[ids[2]].status,'transitions',pop.tick,'duplicates',pop.duplicates,'cpu',round(cpu/1e9,3),flush=True)
    return dict(row=row,mode=mode,ids=ids,process=read_process(pop,ids),events=pop.events,work=pop.work,duplicate_requests=pop.duplicates,
                literal=val,public_consumer=pop.records[consumer].result,cpu_ns=cpu,direct_cpu_ns=direct_cpu,handler_cpu_ns=pop.cpu)
def emit_population(pop,case):
    # An ordinary image manufactures full portable task descriptors from
    # rows of claims. No precomputed conflict relation or task IDs.
    rows=frozenset((i,frozenset(x)) for i,x in enumerate(case['claims']))
    x=T.var('_request');goal=Q.term_data(T.param('i')*T.param('i')+1)
    d=T.wrap(('term',goal,T.wrap((T.wrap(('i',x[0])),)),(),(),x[1],1))
    query=T.image(x,T.wrap(rows),d)
    e=pop.submit(Q.descriptor('term',query,options={'emit':True},depth=0))
    pop.advance(pop.tick+1,scope=(e,));assert pop.records[e].status=='done'
    ids=tuple(pop.events[-1]['emitted']);assert len(ids)==len(rows)
    return e,ids
def greedy(rows):
    held=set();chosen=[]
    for row in rows:
        ls=row[Q.DESC][Q.LOCKS]
        if not held.intersection(ls):chosen.append(row[Q.ID]);held.update(ls)
    return chosen
def meta(case,f,mode):
    pop=runtime(f);start=time.process_time_ns();e,ids=emit_population(pop,case)
    rows=pop.ready(ids);assert len(rows)==len(ids)
    query=Q.batch_problem(rows);arms=('primitive',) if mode=='primitive' else ('primitive','intermediate','hierarchical')
    # The *same* capability graph as an external problem, but source is
    # generated from its actual symbolic work population. Meta depth
    # cannot recurse: scoped dispatcher uses the fixed ordinary min.
    mid=add_process(pop,query,{},f,arms,depth=1,meta=True)
    assert pop.advance(f['max_steps'],scope=mid)=='quiescent'
    ctime=time.process_time_ns()-start
    rep,pr,solve=[pop.records[i] for i in mid]
    assert solve.status=='done';result=solve.result['solve']
    control_cpu,truth=assert_process(pop,mid,query,{},f,arms,meta=True)
    direct_truth=R.decode(truth);assert result['lower']==result['upper']==direct_truth
    # Apply the verified task result, rather than evaluating a separate
    # scheduling rule, to the same ready snapshot.
    selected=pop.apply_batch(rows,mid[-1]);assert len(selected)==direct_truth
    assert all(pop.records[i].status=='done' for i in selected)
    assert all(pop.records[i].status=='pending' for i in ids if i not in selected)
    pop.advance(f['max_steps'],scope=ids);assert all(pop.records[i].status=='done' for i in ids)
    print('meta',case['id'],mode,'ready',len(rows),'opt',direct_truth,'greedy',len(greedy(rows)),'trials',rep.spent,'nodes',solve.spent,'cpu',round(ctime/1e9,3),flush=True)
    return dict(case=case,mode=mode,snapshot=R.encode(rows),query=R.encode(query),emitter=e,ids=ids,meta_ids=mid,process=read_process(pop,mid),result=result,
                selected=selected,greedy=greedy(rows),literal=truth,events=pop.events,work=pop.work,handler_cpu_ns=pop.cpu,cpu_ns=ctime,direct_cpu_ns=control_cpu)
def strip(z):
    return {k:v for k,v in z.items() if not k.endswith('_ns')}
def main():
    f=frozen();kind=sys.argv[1];tag=sys.argv[2];mode=sys.argv[3];replay='--replay' in sys.argv
    if kind=='external':
        row=next(r for r in f['external'] if r['encoding']+'_'+str(r['N'])==tag);z=external(row,f,mode)
    else:
        row=next(r for r in f['meta_cases'] if r['id']==tag);z=meta(row,f,mode)
    path=ROOT/(kind+'_'+tag+'_'+mode+'.json')
    if replay:assert A.canonical(strip(z))==A.canonical(strip(read(path)));print('exact replay passed')
    else:save(path,z)
if __name__=='__main__':main()
