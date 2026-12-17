"""CP65 provenance audit (includes frozen CP63 compatibility), in addition to exact execution trace replay."""
import collections,hashlib,json,sys,time
from pathlib import Path
root=Path(sys.argv[1]).resolve();sys.path.insert(0,str(root/'stage'/'source'))
from psolve import curriculum as CU,scoped_proof as C,worker,residual_unified as U
from psolve import construction_learning as CL,occurrence_interfaces as OI
from psolve import hypergraph_programs as GP,hypergraph_composition as GC,hypergraph_economics as EC
from psolve import parameterized_interfaces as PI,proof_composition as PC
from psolve.structural_runtime import RuntimeArena

def read(p):return json.loads(p.read_bytes())
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return dict(sha256=h.hexdigest(),bytes=p.stat().st_size)
cfg=read(root/'config.json');r=read(root/'out/result.json');audit=read(root/'replay.json');trace=read(root/'trace_replay.json')
assert r['identity']['source']==worker.source_hash() and audit['empty_startup_verified']
assert r['status']=='completed' and audit['status']=='replayed_curriculum' and trace['status']=='exact_frozen_trace_replayed'
a=RuntimeArena(None);m=U.Meter(300_000_000,time.monotonic()+600)
state=a.unpack(read(root/'out/checkpoint.json')['state']);cat=CU.choice_catalogue(a,state.args[4])
_,entries=CL.verify_catalogue(a,m,cat,64)
branches=[];prior={};tasks={};certs={};proofs=[];observed=collections.defaultdict(collections.Counter);examples=[]
for report,raw in zip(audit['reports'],state.args[3].args):
    row={k:report[k] for k in ('branch','role','mode','outcome','branch_paid','total_branch_paid','claim_ordinal')}
    i=row['branch'];t=raw.args[0].args[1]
    prior[i]=a.pack(CU.choice_catalogue(a,raw.args[6]));tasks[i]=a.pack(t)
    if row['outcome']=='certified':
        p=raw.args[2];assert C.replay(a,m,t,p)
        certs[i]=a.pack(p);proofs.append(dict(branch=i,task=tasks[i],certificate=certs[i]))
    branches.append(row)
pc_examples=[];view_examples=[];last=None
def is_view(f):return getattr(OI,'is_view',lambda f:False)(f)
def inspect_front(f):
    phase=f.args[10].args[0].atom;observed[b]['stage_'+str(phase)]+=1
    if is_view(f):
        from psolve import structural_views as SV
        learning,rows,bindings,trials=f.args[10].args[6].args
        assert learning.atom==cfg.get('learned_views',False) and cfg.get('structural_views',False)
        assert SV.space(A,M,t,inherited,learning.atom,f.args[10].args[1].atom).args[1] is f
        assert rows.args==(SV.acquired(A,M,inherited) if learning.atom else ())
        observed[b]['view_frontiers']+=1
        observed[b]['view_acquired_definitions']+=len(rows.args)
        observed[b]['view_bound_definitions']+=len(bindings.args)
        observed[b]['view_singleton_focus']+=any(e.args[0].atom=='identity' and e.args[3].args[0] is A.datum((1,)) and len(e.args[2].args)==1 for e in f.args[4].args[2].args)
        for d,status,binding in (x.args for x in trials.args):
            observed[b]['view_trial_'+status.atom]+=1
            if status.atom!='refused':assert SV.bind(A,M,f.args[4],d) is binding
        return
    assert OI.parameterized_mode(f)==cfg.get('parameterized_interfaces',False)
    for rec in f.args[6].args:
        assert GP.measure(A,M,f.args[4],rec.args[0]) is rec
        observed[b]['measurements']+=1
        observed[b]['parameterized_offers']+=any(q.op=='gp/bind' for q in GC.nodes(rec.args[0].args[0]))
    assert OI.proof_composition_mode(f)==cfg.get('parameterized_proof_composition',False)
    if OI.proof_composition_mode(f):
        rows,calls=f.args[10].args[5].args
        if phase!=1:assert not rows.args and not calls.args
        else:
            baseports=tuple(x for x in f.args[2].args if x.args[2].atom!='closed-region')
            extra,acquired,cs=PC.offer(A,M,f.args[4],inherited,f.args[10].args[4].args[0].args,baseports)
            assert acquired==rows.args and cs==calls.args and tuple(x for x in f.args[2].args if x.args[2].atom=='closed-region')==extra
            for d,es,paid,promoted in (x.args for x in rows.args):
                assert PC.definition(A,M,d.args[1]) is d and {e.args[0] for e in es.args}<=set(owners)
                assert paid.atom==sum(x.args[4].atom for x in es.args)
                assert promoted.atom==sum(x.args[5].atom for x in es.args)
                for owner,ss,needs,children,price,used in (x.args for x in es.args):
                    source=owner.args[3].args[1];sr,pl,ch=C.proof_parts(A,source.args[0],source.args[2])
                    assert sr.atom=='exists-intro' and ch is children
                    assert C.checked_premises(A,M,source.args[0],sr.atom,pl.args)==needs.args
                    assert all(C.replay(A,M,q,p) for q,p in zip(needs.args,children.args))
                    assert used.atom==(source.args[3].args[0].op=='choice/pcall' and source.args[3].args[0].args[0] is d)
                observed[b]['proof_contracts']+=1
                observed[b]['promoted_contracts']+=bool(promoted.atom)
            for call in calls.args:
                assert PC.check_target(A,M,t.args[0],call) is call.args[2]
                assert call.args[0] in {x.args[0] for x in rows.args}
                observed[b]['proof_composition_offers']+=1
    if not OI.parameterized_mode(f):return
    rows,trials=f.args[10].args[4].args
    if phase!=1:
        assert not rows.args and not trials.args;return
    ms,closure,acquired,ts=PI.measurements(A,M,f.args[4],inherited)
    assert ms==f.args[6].args and closure is f.args[9] and acquired==rows.args and ts==trials.args
    for d,es,paid in (x.args for x in acquired):
        assert len({e.args[0] for e in es.args})>=2 and {e.args[0] for e in es.args}<=set(owners)
        assert paid.atom==sum(e.args[5].atom for e in es.args)
        common=set.intersection(*(set(A.value(e.args[4])) for e in es.args))
        assert PI.definition(A,M,d.args[1],A.datum(tuple(sorted(common)))) is d
        for owner,code,sub,ss,facts,cost in (e.args for e in es.args):
            assert code in OI.leaves(A,owner.args[3].args[1].args[3].args[0])
            pattern,slots=PI.abstract(A,M,sub);assert pattern is d.args[1] and slots==ss.args
        observed[b]['parameterized_interfaces']+=1
    for p,status,price,rec in (x.args for x in trials.args):
        observed[b]['binding_'+status.atom]+=1
        assert price.atom>=0
        if status.atom in ('offered','not-offered'):assert GP.measure(A,M,f.args[4],rec.args[0]) is rec
        if status.atom=='set-bound':assert GP.evaluator(A,M,f.args[4],True)[1](p) is rec
        if status.atom=='offered' and p.op=='gp/invoke':
            assert any(q.op=='gp/bind' for q in GC.nodes(p));observed[b]['parameterized_composition_offers']+=1
for line in (root/'out/events.jsonl').open('rb'):
    if not any(k in line for k in (b'"status":"occurrence_offered"',b'"status":"occurrence_step"',b'"status":"occurrence_used"')):continue
    z=json.loads(line);e=z['event']
    if e['status']!='curriculum_engine_event':continue
    b=e['branch'];v=e['event'];status=v['status']
    if b!=last:
        A=RuntimeArena(None);M=U.Meter(300_000_000,time.monotonic()+600);inherited=A.unpack(prior[b]);t=A.unpack(tasks[b]);_,owners=CL.verify_catalogue(A,M,inherited,64);last=b
    if status=='occurrence_offered':
        sp=A.unpack(v['space'])
        if sp.op=='ec/space':sp=sp.args[3]
        inspect_front(sp.args[1])
    elif status=='occurrence_step':
        # Widen events can be identified in the wire without materializing
        # every step; exact trace replay independently checks all of them.
        if not any(k in line for k in (b'"ec/widen"',b'"ec/launch"',b'"ec/refused"',b'"ec/winner"',b'"ec/alias"',b'"ec/normal-refused"')):continue
        obs=A.unpack(v['observation'])
        if obs.op=='ec/widen':inspect_front(obs.args[2].args[1])
        if obs.op in ('ec/launch','ec/refused','ec/winner','ec/alias','ec/normal-refused'):
            rr=obs.args[1].args[0] if obs.op in ('ec/refused','ec/winner') else obs.args[0]
            if any(x.op=='choice/view' for x in OI.leaves(A,rr.args[0])):
                observed[b]['view_'+obs.op.split('/')[-1]]+=1
                if rr.args[-1].args:observed[b]['learned_view_'+obs.op.split('/')[-1]]+=1
        if obs.op=='ec/launch':
            if obs.args[0].args[0].op=='choice/pcall':observed[b]['pc_launched']+=1
        elif obs.op in ('ec/refused','ec/winner'):
            trial=obs.args[1]
            if trial.args[0].args[0].op=='choice/pcall':
                observed[b]['pc_checked' if obs.op=='ec/winner' else 'pc_refused']+=1
                observed[b]['pc_completed_direct_quote']+=trial.args[3].atom
        elif obs.op in ('ec/alias','ec/normal-refused'):
            if obs.args[0].args[0].op=='choice/pcall':observed[b]['pc_alias_refused' if obs.op=='ec/alias' else 'pc_normal_refused']+=1
    elif status=='occurrence_used':
        rec=A.unpack(v['receipt']);f=rec.args[1];proof=rec.args[2]
        assert rec.args[0] is t and OI.execute(A,M,inherited,rec) is proof and C.replay(A,M,t,proof)
        assert A.unpack(certs[b]) is proof
        root_code=rec.args[3].args[0]
        if is_view(f):
            from psolve import structural_views as SV
            leaves=OI.leaves(A,root_code)
            assert all(x.op=='choice/view' for x in leaves)
            lookup={p:n for p,n,_ in (x.args for x in f.args[2].args)}
            assert all(SV.resolve(A,M,t.args[0],x) is lookup[x] for x in leaves)
            lr=rec.args[3].args[-1].args
            observed[b]['view_proof_consumed']+=1
            observed[b]['learned_view_consumed']+=bool(lr)
            row=dict(branch=b,claim_ordinal=branches[b]['claim_ordinal'],event=z['index'],event_hash=z['hash'],view_name=leaves[0].args[0].args[0].atom,paths=[A.value(q.args[2]) for q in leaves],slots=[q.args[1].atom for q in leaves],learned=bool(lr),receipt=A.pack(rec))
            if lr:
                acquired,=lr
                d,owner,old=acquired.args
                assert acquired in f.args[10].args[6].args[1].args and all(x.args[0] is d for x in leaves)
                assert owner in owners and acquired in SV.acquired(A,M,inherited)
                source=owner.args[3].args[1]
                assert old.args==OI.leaves(A,source.args[3].args[0])
                oldpaths=[A.value(x.args[2]) for x in old.args]
                # Compare actual projection location sets (not just operand order).
                moved=set(oldpaths)!=set(row['paths'])
                def heads(code):
                    if code.op=='choice/view':return ('slot',)
                    h,l,r=OI.decompose(A,code);return (h.atom,heads(l),heads(r))
                changed=heads(source.args[3].args[0])!=heads(root_code)
                observed[b]['learned_view_relocated']+=moved
                observed[b]['learned_view_new_constructor']+=changed
                row.update(source_paths=oldpaths,relocated=moved,changed_constructor=changed,source_constructor=heads(source.args[3].args[0]),target_constructor=heads(root_code),acquired=A.pack(acquired))
            view_examples.append(row)
        if root_code.op=='choice/pcall':
            d,ss,body=root_code.args
            assert OI.proof_composition_mode(f) and PC.check_target(A,M,t.args[0],root_code) is body
            rows,calls=f.args[10].args[5].args;assert root_code in calls.args
            owner=next(x for x in rows.args if x.args[0] is d)
            prior_calls=[e.args[0].args[3].args[1].args[3].args[0] for e in owner.args[1].args if e.args[5].atom]
            observed[b]['proof_composition_consumed']+=1
            observed[b]['promoted_composition_consumed']+=bool(prior_calls)
            moved=bool(prior_calls) and ss not in {p.args[1] for p in prior_calls}
            observed[b]['promoted_composition_relocated']+=moved
            def bindings(xs):
                return [dict(kind='closed',path=A.value(q.args[0])) if q.op=='choice/project' else dict(kind='measurement',paths=[A.value(y.args[-1]) for y in q.args[0].args[1].args]) for q in xs.args]
            pc_examples.append(dict(branch=b,phase=f.args[10].args[0].atom,name=d.args[0].atom,prior_checked_calls=len(prior_calls),relocated=moved,bindings=bindings(ss),prior_bindings=[bindings(x.args[1]) for x in prior_calls],event=z['index'],event_hash=z['hash'],receipt=A.pack(rec),contract_evidence=A.pack(owner)))
        for code in OI.leaves(A,root_code):
            if code.op!='choice/hyper-program':continue
            observed[b]['consumed_programs']+=1
            phase=f.args[10].args[0].atom;observed[b]['winner_stage_'+str(phase)]+=1
            for p in (q for q in GC.nodes(code.args[0]) if q.op=='gp/bind'):
                observed[b]['parameterized_calls_consumed']+=1
                d,ss,body=p.args;PI.materialize(A,M,p)
                rows=PI.acquire(A,M,inherited)
                source=next((x for x in rows if x.args[0] is d),None)
                current=ss.args
                moved=source is not None and current not in {x.args[3].args for x in source.args[1].args}
                observed[b]['moved_calls_consumed']+=bool(moved)
                if moved:
                    def paths(ss):return [A.value(s.args[-1]) for s in ss]
                    examples.append(dict(branch=b,phase=phase,interface=d.args[0].atom,source_paths=[paths(x.args[3].args) for x in source.args[1].args],target_paths=paths(current),event=z['index'],event_hash=z['hash'],receipt=A.pack(rec),interface_evidence=A.pack(source)))
            observed[b]['parameterized_composition_consumed']+=code.args[0].op=='gp/invoke' and any(q.op=='gp/bind' for q in GC.nodes(code.args[0]))
for row in branches:row['events']=dict(observed[row['branch']])
summary=dict(schema='cp65-exposed-summary-1',status=r['status'],source_sha256=r['identity']['source'],parameterized=cfg.get('parameterized_interfaces',False),proof_composition=cfg.get('parameterized_proof_composition',False),proofs_replayed=len(proofs),empty_startup_verified=audit['empty_startup_verified'],exact_trace_replayed=True,paid=r['paid'],ticks=r['ticks'],log_events=r['log_events'],training_origins=len(entries),branches=branches,event_counts=dict(sum(observed.values(),collections.Counter())),moved_examples=[{k:v for k,v in x.items() if k not in ('receipt','interface_evidence')} for x in examples],proof_composition_examples=[{k:v for k,v in x.items() if k not in ('receipt','contract_evidence')} for x in pc_examples],view_examples=[{k:v for k,v in x.items() if k not in ('receipt','acquired')} for x in view_examples],primary_discovery=False)
save(root/'PUBLIC_SUMMARY.json',summary);save(root/'PROOF_ARCHIVE.json',dict(proofs=proofs,moved_examples=examples,proof_composition_examples=pc_examples,view_examples=view_examples,catalogue=a.pack(cat)))
files=['out/events.jsonl','out/checkpoint.json','out/result.json','input.json','config.json','replay.json','trace_replay.json','PUBLIC_SUMMARY.json','PROOF_ARCHIVE.json','FROZEN_MANIFEST.json','freeze_commit.txt']
save(root/'ARTIFACT_HASHES.json',{f:digest(root/f) for f in files})
print(json.dumps(summary,indent=2))
