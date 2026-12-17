"""External CP39 formal ledger/proof replay. Not shipped into the candidate mounts.

Uses the frozen declared proof kernel in a fresh process/arena, not an
independent mathematical oracle. No reference answers are read.
"""
import json,sys,time,resource
from pathlib import Path

def read(path):
    return json.loads(path.read_bytes())

def require(cond,msg):
    if not cond:raise ValueError(msg)

def ledger(row,cap):
    paid=row.get('paid');counts=row.get('counts')
    require(type(paid) is int and 0<=paid<=cap and type(counts) is dict and
            all(type(k) is str and type(v) is int and v>=0 for k,v in counts.items()) and
            sum(counts.values())==paid,'invalid paid ledger')

def main():
    stage,out=map(Path,sys.argv[1:3]);limits=json.loads(sys.argv[3])
    resource.setrlimit(resource.RLIMIT_AS,(limits['memory_bytes'],limits['memory_bytes']))
    sys.path.insert(0,str(stage/'source'))
    from psolve import worker,mission as M,curriculum as CU,base_engine as B,base_objects as O
    from psolve import scoped_proof as C,residual_unified as U,operation_algebra as A
    from psolve.structural_runtime import RuntimeArena
    m=read(stage/'manifest.json');r=read(out/'result.json')
    data=read(stage/'input.json');config=worker.valid_config(read(stage/'config.json'))
    is_curr=m['condition']=='empty-start-curriculum-with-paired-transfer'
    ids=dict(source=worker.source_hash(),input=worker.digest(data if is_curr else M.normalize(data)),config=worker.digest(config))
    require(ids==m['identity'],'manifest identity')
    if is_curr:ids.update(acquisition_reuse=True,selective_activation=True,portfolio_experiments=True,economic_experiments=True)
    require(ids==r['identity'],'worker identity')
    ledger(r,config['paid_cap'])
    cp=read(out/'checkpoint.json') if (out/'checkpoint.json').is_file() else None
    # The append-only log can be larger than the verifier memory budget.
    # Verify incrementally; retain only the report and provenance indexes.
    log=out/'events.jsonl';h='0'*64;n=0;starts=[];taskstarts=[];finished=[];review=[];last_status=None
    prefix=h if cp and cp['log_events']==0 else None
    keywords=('acquir','definition','recursive','grammar','program','structural_strategy','policy','construction_composition_used','construction_choice_used','goal_construction_used')
    if log.exists():
        with log.open('rb') as fp:
            for raw in fp:
                row=json.loads(raw);actual=row.pop('hash')
                require(row['prev']==h and row['index']==n and worker.digest(row)==actual,'log chain mismatch')
                event=row['event'];last_status=event['status']
                if last_status in ('startup','curriculum_startup'):
                    starts.append(event);require(len(starts)==1,'multiple startup events')
                if last_status=='curriculum_task_start':taskstarts.append(event)
                if last_status=='curriculum_task_finished':finished.append(event)
                require(len(taskstarts)<=2*CU.MAX_TASKS+1 and len(finished)<=2*CU.MAX_TASKS+1,'unexpected curriculum task count')
                if any(k in event.get('event',event).get('status','') for k in keywords):review.append(n)
                h=actual;n+=1
                if cp and n==cp['log_events']:prefix=h
    if starts:
        start=starts[0]
        require(start['identity']==ids,'startup identity')
        if is_curr:
            require(start['status']=='curriculum_startup' and all(type(start[k]) is int and start[k]==0 for k in ('initial_programs','initial_grammar','initial_receipts','initial_recursive')) and start['initial_policy'] is None and start['initial_construction_definitions']==start['initial_construction_examples']==0,'nonempty curriculum startup')
        else:
            require(start['status']=='startup' and all(type(start[k]) is int and start[k]==0 for k in ('derived_library_size','initial_grammar_definitions','initial_recursive_programs','initial_task_fragments','initial_fragment_sources','initial_service_contracts')) and start['initial_prior_knowledge'] is False and start['host_registry']==['proof-local-prepare'] and start['core_structural_operations']==list(A.SPECS) and start['initial_construction_definitions']==start['initial_construction_examples']==start['initial_goal_constructions']==0,'nonempty or altered cold startup')
    if 'log_hash' in r:require((r['log_hash'],r['log_events'])==(h,n),'result log mismatch')
    if cp:
        ledger(cp,config['paid_cap'])
        require(cp['identity']==ids and type(cp['terminal']) is bool and cp['paid']<=r['paid'],'checkpoint identity/work')
        require(all(v<=r['counts'].get(k,-1) for k,v in cp['counts'].items()),'checkpoint ledger exceeds result')
        k=cp['log_events']
        require(type(k) is int and 0<=k<=n and cp['log_hash']==prefix,'checkpoint log prefix')
        if cp['terminal']:require(k==n and cp['paid']==r['paid'] and cp['counts']==r['counts'],'terminal checkpoint/result mismatch')
    status=r['status']
    audit=dict(worker_status=status,paid=r['paid'],log_hash=h,log_events=n,empty_startup_verified=bool(starts),proofs_replayed=0,checkpoint_terminal=bool(cp and cp['terminal']))
    # Record potentially relevant events, never infer mathematical novelty
    # from an acquisition, grammar invocation, or a counter by itself.
    audit['review_event_indices']=review
    meter=U.Meter(limits['paid_cap'],time.monotonic()+limits['wall_seconds'])
    terminal=status==('completed' if is_curr else 'certified_claim')
    if terminal:
        require(starts and cp and cp['terminal'] and cp['log_hash']==h and cp['log_events']==n and cp['paid']==r['paid'] and cp['counts']==r['counts'],'terminal custody')
    if not is_curr:
        if status=='certified_claim':
            require(r['verified'] is True and r['answer'] is True,'claim envelope')
            a=O.Arena(meter);t=B.mission_task(a,M.normalize(data))
            x,p=O.need(t,'task/evaluate',2);g=B.freeze_params(a,x,a.value(p))
            require(worker.replay_claim(a,meter,g,a.unpack(r['certificate'])),'claim replay')
            require(r['replay_paid']==meter.paid,'claim replay meter mismatch')
            audit.update(status='replayed_claim',proofs_replayed=1,claim_sha256=worker.digest(data))
        else:
            require(status=='unresolved' and r.get('verified') is False and 'certificate' not in r and 'answer' not in r,'unadmitted cold result')
            require(last_status=='terminal_unresolved','missing unresolved terminal')
            audit.update(status='no_certified_claim',reason=r.get('reason'),claim_sha256=worker.digest(data))
    else:
        require(starts and status in ('completed','interrupted') and 'certificate' not in r,'curriculum outcome/startup')
        require(all(e['initial_checked_tasks']==0 and e['initial_fragment_names']==0 for e in taskstarts),'inherited proof memo')
        for e in taskstarts:
            if e['mode']=='cold' or e['branch']==0:
                require(all(e[k]==0 for k in ('inherited_programs','inherited_grammar','inherited_recursive','inherited_constructions','inherited_construction_examples')),'cold branch inheritance')
        require(r['completed']==len(finished),'curriculum report count')
        # For completed runs rebuild the whole session using real frozen
        # restore, including report sequence, catalogue lineage, source
        # proof receipts, prior policies, acquired recursion and replay.
        # Interrupted evidence is retained but cannot establish the gate.
        if terminal:
            a=RuntimeArena(None);plan=CU.plan(a,data)
            session=CU.Curriculum.restore(a,meter,config,plan,a.unpack(cp['state']),portfolio_experiments=True,economic_experiments=True)
            require(session.done and session.index==r['completed'] and session.ticks==r['ticks'],'curriculum terminal state')
            require(len(session.history)==len(finished),'report count')
            require(session.selection.args[1].atom==r['preferred'] and worker.digest(a.value(session.selection.args[2]))==worker.digest(r['comparison']),'selection/comparison mismatch')
            require(sum(z.args[4].atom for z in session.history)<=r['paid'],'branch costs exceed outer ledger')
            cat=session.catalogue;rec=CU.recursive_rows(cat)
            require((len(cat.args[0].args[0].args),len(cat.args[1].args[0].args),0 if rec is None else len(rec.args))==(r['programs'],r['grammar'],r['recursive_programs']),'catalogue cardinality mismatch')
            choices=CU.choice_catalogue(a,cat)
            require((len(choices.args[0].args),len(choices.args[1].args))==(r['construction_examples'],r['construction_definitions']),'construction catalogue cardinality mismatch')
            reports=[];ordinals={ass.args[1]:i for i,ass in enumerate(plan.args[0].args)}
            for i,(z,e) in enumerate(zip(session.history,finished)):
                ass,outcome,cert,bpaid,cost,steps,old,new,telemetry,origin,proposals,reason=z.args
                role,q,mode,_=ass.args
                require(a.unpack(e['report']) is z and (role.atom,mode.atom,outcome.atom,bpaid.atom,cost.atom)==(e['role'],e['mode'],e['outcome'],e['branch_paid'],e['total_branch_paid']) and e['branch']==i,'report/event mismatch')
                j=ordinals.get(q)
                require((j is None)==(role.atom=='practice'),'original claim ordinal')
                reports.append(dict(branch=i,role=role.atom,mode=mode.atom,outcome=outcome.atom,branch_paid=bpaid.atom,total_branch_paid=cost.atom,telemetry=a.value(telemetry),reason=reason.atom,
                                    claim_ordinal=j,claim_sha256=None if j is None else worker.digest(data['tasks'][j]['mission'])))
            audit.update(status='replayed_curriculum',proofs_replayed=sum(z['outcome']=='certified' for z in reports),reports=reports,preferred=r['preferred'])
        else:
            require(last_status=='curriculum_interrupted','missing interruption terminal')
            audit.update(status='interrupted_retained',reported_completed=len(finished),reason=r.get('reason'))
    audit['external_replay_paid']=meter.paid
    audit['method_discovery_verified']=False
    print(json.dumps(audit,separators=(',',':')))
if __name__=='__main__':main()
