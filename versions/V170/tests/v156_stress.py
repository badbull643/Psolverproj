"""V156: unchanged V155 engine under a cap-set stress workload.

Pair-generated lines and independent enumeration are diagnostics ONLY;
never provided to the engine or used to guide construction or projection.
"""
import itertools, json, sys, time, traceback
from pathlib import Path
from psolve import terms as T, reasoning as R, projection as P, compose_agenda as A
from psolve import budget_naming as B, resumable_optimization as O, factor_population as FP
from psolve import task_capabilities as K, symbolic_control as M, composition as C
from acquisition_experiment import library
from v155_experiment import frozen153, fixed, config, factor
ROOT=Path('runs/v156_development')
F=json.loads(Path('tests/fixtures/v156_stress.json').read_text())
def save(name, data):
    p=ROOT/(name+'.json')
    tmp=p.with_suffix('.tmp')
    tmp.write_text(json.dumps(data,sort_keys=True,indent=1,default=str)+'\n')
    tmp.replace(p)
def source():
    N=T.param('N')
    S,a,b,c,i=map(T.var,('S','a','b','c','i'))
    g=T.sequences(T.integers(0,2),N)
    bad=(a!=b)&(a!=c)&(b!=c)&T.forall(i,T.integers(0,N-1),(a[i]+b[i]+c[i])%3==0)
    return T.maximum(S,T.subsets(g),T.card(S),T.forall(a,S,T.forall(b,S,T.forall(c,S,~bad))))
def independent_lines(d):
    g=tuple(itertools.product(range(3),repeat=d));ix={v:i for i,v in enumerate(g)}
    edges={frozenset((a,b,tuple((-x-y)%3 for x,y in zip(a,b)))) for a,b in itertools.combinations(g,2)}
    assert all(len(e)==3 for e in edges)
    masks=tuple(sorted(sum(1<<ix[v] for v in e) for e in edges))
    return g,edges,masks
def literal_witness(d,w):
    return bool(T.fast(source().args[-1])({'N':d,'S':frozenset(w)}))
def oracle(d):
    start=time.monotonic()
    g,edges,masks=independent_lines(d)
    if d==2:
        best=max((m for m in range(1<<len(g)) if not any(m&e==e for e in masks)),key=int.bit_count)
        visits=1<<len(g)
    else:
        # Independent increasing-subset enumeration; a new point is allowed
        # iff no line consists of it and two previously selected points.
        # Every independent set has a unique sorted enumeration.
        pairs=[[] for _ in g]
        for e in masks:
            ids=[i for i in range(len(g)) if e>>i&1]
            for i in ids:pairs[i].append(e^(1<<i))
        best=0;visits=0
        def visit(chosen,remaining):
            nonlocal best,visits
            visits+=1
            if chosen.bit_count()>best.bit_count():best=chosen
            while chosen.bit_count()+remaining.bit_count()>best.bit_count():
                b=remaining&-remaining;remaining^=b
                i=b.bit_length()-1
                if any(chosen&p==p for p in pairs[i]):continue
                new=chosen|b
                avail=remaining
                for p in pairs[i]:
                    if p&chosen:avail&=~p
                visit(new,avail)
        visit(0,(1<<len(g))-1)
    w=[p for i,p in enumerate(g) if best>>i&1]
    assert literal_witness(d,w) and not any(best&e==e for e in masks)
    out=dict(dimension=d,ground=len(g),lines=len(edges),exact=best.bit_count(),visits=visits,witness=R.encode(frozenset(w)),wall_seconds=time.monotonic()-start)
    save('oracle_'+str(d),out);print('oracle',d,out['exact'],visits,flush=True)
def project(d):
    start=time.monotonic();t=source();p={'N':d};out=dict(dimension=d,ground=3**d,subset_count=2**(3**d),ordered_triples=3**(3*d))
    try:
        cert=P.projection(P.descriptor(t,p),F['assignment_cap'])
    except P.Unsupported as e:
        out.update(admission='rejected',reason=str(e));save('projection_'+str(d),out);print('projection',d,'rejected',e,flush=True);return
    out.update(admission='admitted',complete=cert['complete'],visited=cert['visited'],conflicts=len(cert['conflicts']),projection_wall_seconds=time.monotonic()-start)
    save('projection_certificate_'+str(d),cert)
    start=time.monotonic();assert P.check_projection(cert,True);out['proof_replay_wall_seconds']=time.monotonic()-start
    g=R.decode(cert['ground']);masks=tuple(r['mask'] for r in cert['conflicts'])
    # Independent reference is evaluated AFTER proof; compare actual supports.
    _,reference,_=independent_lines(d)
    observed={frozenset(v for i,v in enumerate(g) if m>>i&1) for m in masks}
    assert observed==reference and cert['complete']
    out.update(projection_replayed=True,independent_support_match=True,stages=[])
    print('projection',d,'complete',out['visited'],out['conflicts'],flush=True)
    start=time.monotonic_ns();deadline=start+F['optimization_wall_seconds_per_dimension']*10**9
    session=O.MaximumSession(len(g),masks,F['restarts'],F['seed'])
    for cap in F['optimization_node_caps']:
        # MaximumSession itself checks wall at node boundaries. Chunk to
        # bound the retained heap without changing its deterministic order.
        reason=None
        while session.nodes<cap:
            s=session.advance(min(cap,session.nodes+256),deadline)
            if session.stop!='node_cutoff':reason=session.stop;break
            if len(session.heap)>=F['optimization_frontier_memory_guard']:
                reason='frontier_guard';break
        s=session.snapshot()
        w=frozenset(v for i,v in enumerate(g) if s['best_mask']>>i&1)
        assert literal_witness(d,w) and not any(e&s['best_mask']==e for e in masks)
        row=dict(requested_cap=cap,stop=reason or 'node_cutoff',wall_seconds=(time.monotonic_ns()-start)/1e9,lower=len(w),upper=s['upper'],witness=R.encode(w),search=s)
        out['stages'].append(row);save('projection_'+str(d),out);print('optimize',d,cap,row['stop'],s['expanded'],len(w),s['upper'],flush=True)
        if reason or s['proved_relaxation']:break
def setup():
    f=frozen153();p=config();policy,name=fixed()
    f['eval_mode']='coarse_plan';f['learn_limits']=factor(p,p['lane_warmup'])
    f['task_templates']=False
    # Avoid historical controller's object cap masking the scientific trial cap;
    # leave frozen limits intact; report any task cap separately.
    return f,policy,name,library()
def admission(d):
    f,policy,name,lib=setup();t=source();p={'N':d}
    out=dict(dimension=d,ground=3**d,subset_count=2**(3**d),arms={})
    try:
        sh=C.shape(t,p,f['assignment_cap']);out['shape']='admitted'
    except Exception as e:out['shape']=str(e)
    try:c=A.context(t,p,f['assignment_cap'])
    except (ValueError,TypeError) as e:
        out['context']=str(e);save('admission_'+str(d),out);print('context',d,out,flush=True);return
    out['context']=c.mode
    for arm in f['arms']:
        r=FP.Population([c],(arm,),f,lib,'round_robin',policy,name)
        try:
            r.advance(1)
            out['arms'][arm]=dict(spent=r.spent,stop='admitted')
        except (ValueError,TypeError,AttributeError) as e:
            rec=r.pop.records[r.ids[0]]
            out['arms'][arm]=dict(spent=r.spent,status=rec.status,result=rec.result,exception=str(e))
        print('admission',d,arm,out['arms'][arm],flush=True)
    save('admission_'+str(d),out)
def construction():
    f,policy,name,lib=setup();c=A.context(source(),{'N':2},f['assignment_cap'])
    r=FP.Population([c],tuple(f['arms']),f,lib,'round_robin',policy,name)
    start=time.monotonic();phases=[];last=None;stop=None
    def checkpoint():
        z=dict(dimension=2,arms=f['arms'],phases=phases,steps=r.steps,decisions=r.decisions,checked=r.checked,best=r.best,spent=r.spent,
               proof_requests=r.proof_requests,events=r.pop.events,work=r.pop.work,objects=r.pop.report(),evidence=r.cap.store.report(),wall_seconds=time.monotonic()-start)
        if r.best is not None:
            program=A.distill(c,R.decode(r.best['expanded']))
            z['program']=program
            assert program['name'] in r.checked
        save('construction',z)
    for j,cap in enumerate(F['construction_trial_caps']):
        force=j>0;begin=r.spent
        while r.spent<cap:
            if time.monotonic()-start>=F['construction_wall_seconds']:
                stop='wall_cutoff';break
            try:status=r.advance(min(cap,r.spent+f['quantum']),force=force)
            except Exception as e:
                stop='runtime_error: '+repr(e);traceback.print_exc();break
            if status!='trial_cutoff':stop=status;break
            if last!=M.score(r.best) or len(r.steps)%8==0:
                print('construction',r.spent,M.score(r.best),round(time.monotonic()-start,1),flush=True);last=M.score(r.best);checkpoint()
        phases.append(dict(requested_cap=cap,force=force,spent=r.spent,increment=r.spent-begin,stop=stop or 'trial_cutoff',score=M.score(r.best),wall_seconds=time.monotonic()-start))
        checkpoint();print('construction phase',phases[-1],flush=True)
        if stop not in (None,'policy_pause'):break
        stop=None
def transfer(d):
    run=json.loads((ROOT/'construction.json').read_text())
    if 'program' not in run:
        save('transfer_'+str(d),dict(dimension=d,stop='no_small_checked_program'));return
    t=source();p={'N':d};program=run['program'];start=time.monotonic()
    try:
        c=A.context(t,p,F['assignment_cap']);cert=A.certificate(c,program);assert A.verify(cert)
        _,reference,_=independent_lines(d);rows=R.decode(cert['candidate_rows'])
        # Transport may use redundant rows; equivalence is checked by A.
        minimal={e for e in rows if not any(f<e for f in rows)}
        assert minimal==reference
        save('transfer_certificate_'+str(d),cert)
        out=dict(dimension=d,stop='checked',name=program['name'],candidate_rows=len(rows),minimal_rows=len(minimal),source_visits=cert['visits'],wall_seconds=time.monotonic()-start)
    except (ValueError,TypeError) as e:out=dict(dimension=d,stop='rejected',name=program['name'],reason=str(e),wall_seconds=time.monotonic()-start)
    save('transfer_'+str(d),out);print('transfer',out,flush=True)
if __name__=='__main__':
    globals()[sys.argv[1]](*[int(x) for x in sys.argv[2:]])
