"""Post-run exposed CP61 audit; not shipped into candidate.
Exact original claims, owned programs, hypothesis refusals, consumption and
promotion are checked in a separate arena against the frozen source.
"""
import collections,hashlib,json,sys,time
from pathlib import Path
root=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root/'stage'/'source'))
from psolve import base_objects as O,curriculum as CU,scoped_proof as C,worker,residual_unified as U
from psolve import construction_learning as CL,durable_fragments as DF,induced_interfaces as IF,hypothesis_runtime as HR, cold_runtime as CR, goal_construction as GD, cold_composition as CC, graph_interfaces as GI, cut_interfaces as CI,occurrence_interfaces as OI,hypergraph_interfaces as HI,hypergraph_runtime as H,hypergraph_programs as GP,hypergraph_composition as GC,hypergraph_economics as EC
from psolve.program_kernel import Invalid
from psolve import hypergraph_capabilities as HC,global_purchases as P,capability_composition as NC
from psolve.structural_runtime import RuntimeArena

def read(p):return json.loads(p.read_bytes())
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,separators=(',',':'))+'\n')
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):h.update(block)
    return dict(sha256=h.hexdigest(),bytes=p.stat().st_size)

r=read(root/'out'/'result.json');audit=read(root/'replay.json');cfg=read(root/'config.json')
assert r['identity']['source']==worker.source_hash() and audit['empty_startup_verified']
assert r['status']=='completed' and audit['status']=='replayed_curriculum'
a=RuntimeArena(None);m=U.Meter(300_000_000,time.monotonic()+600)
state=a.unpack(read(root/'out'/'checkpoint.json')['state']);cat=CU.choice_catalogue(a,state.args[4])
examples,entries=CL.verify_catalogue(a,m,cat,64)
bundles=DF.catalogue_bundles(cat)
assert all(b.op==IF.BUNDLE for b in bundles)
proofs=[];branches=[];prior_wires={};root_wires={};cert_wires={}
for report,raw in zip(audit['reports'],state.args[3].args):
    row={k:report[k] for k in ('branch','role','mode','outcome','branch_paid','total_branch_paid','claim_ordinal')}
    row['outer_overhead_paid']=row['total_branch_paid']-row['branch_paid']
    for key in ('setup_paid','search_paid'):
        if key in report['telemetry']:row[key]=report['telemetry'][key]
    i=row['branch'];t=raw.args[0].args[1];prior_wires[i]=a.pack(CU.choice_catalogue(a,raw.args[6]));root_wires[i]=a.pack(t)
    if row['outcome']=='certified':
        p=raw.args[2];assert C.replay(a,m,t,p)
        cert_wires[i]=a.pack(p);proofs.append(dict(branch=i,task=a.pack(t),certificate=a.pack(p)))
    branches.append(row)
counts=collections.defaultdict(collections.Counter);samples=[];last=None
keys=(b'"status":"task_checked_result"',b'"status":"proof_transfer_',b'"status":"proof_fragment_',b'"status":"construction_choice_acquired"',b'"status":"goal_revision_',b'"status":"hypothesis_',b'"status":"cold_',b'"status":"goal_construction_',b'"lane":"cold-search"',b'"status":"graph_',b'"status":"cut_',b'"status":"occurrence_',b'"status":"worklet_slice"',b'"status":"worklet_suspended"',b'"status":"worklet_resumed"',b'"status":"worklet_cancelled"',b'"status":"worklet_finished"')
for line in (root/'out'/'events.jsonl').open('rb'):
    if not any(k in line for k in keys):continue
    z=json.loads(line);e=z['event']
    if e['status']!='curriculum_engine_event':continue
    b=e['branch'];v=e['event'];s=v['status']
    if b!=last:
        last=b;memo={};purchases=P.ProgressObservations() if cfg.get('proof_progress_purchases') else P.Observations();pending=0;pending_checked=set();root_links={};root_links_before=set();local_progress=0;phase_before=None;phase_after=None;A=RuntimeArena(None);M=U.Meter(300_000_000,time.monotonic()+600)
        inherited=A.unpack(prior_wires[b]);t=A.unpack(root_wires[b])
        ex,es=CL.verify_catalogue(A,M,inherited,64);ib=DF.catalogue_bundles(inherited)
        offered=set();replayed=set();used=set();acquired=set();refused=set()
        policy=None;ps=None;past=A.seq();run_status=None;run_value=None;run_plan=None;price=0
        cold=None;cold_kind=None;winner=None;cold_memo=[];handoff=None;last_offer=None
        controller=None;compose=False;cold_spent=0;cold_grants=0;gs=None;graph_used=set();graph_credit=0;graph_outcome=None;cs=None;cut_used=set();cut_credit=0;cut_outcome=None;os=None;occ_credit=0;occ_outcome=None;occ_used=set()
    def decode(k):return A.unpack(v[k])
    if s in ('worklet_suspended','worklet_resumed','worklet_cancelled','worklet_finished'):
        if cfg.get('proof_progress_purchases'):
            if s=='worklet_suspended' and decode('task') is t:
                q=decode('dependency')
                if q.op in ('task/prove','task/return'):root_links[v['worklet']]=q
            elif s!='worklet_suspended':root_links.pop(v['worklet'],None)
        continue
    if s=='worklet_slice':
        if cfg.get('global_purchases') or cfg.get('proof_progress_purchases'):
            fam=v['purchase_family'];d=v['delta'];reward=v['purchase_payoff'];inc=v['purchase_increment'];floor=v['purchase_floor']
            expected=('structure-'+str(phase_before) if v['lane']=='occurrence-search' else 'cold' if v['lane'].startswith('cold-') else 'meta' if v['lane']=='meta' else 'ordinary')
            assert fam==expected,(b,fam,expected)
            if cfg.get('proof_progress_purchases'):
                expected_progress=[int(bool(root_links_before&pending_checked)),int(t in pending_checked),local_progress]
                assert v['purchase_root_progress']==expected_progress,(b,v['purchase_root_progress'],expected_progress)
                assert reward==sum(expected_progress) and floor==0
                for k,val in zip(('dependency','root','local'),expected_progress):counts[b]['purchase_root_'+k]+=val
            else:assert reward==pending,(b,pending,reward)
            assert inc==purchases.quote(fam,d)
            assert v['purchase_after']==max(v['purchase_before']+inc,floor)
            if floor:assert phase_after!=phase_before and v['lane']=='occurrence-search'
            if v['lane']=='occurrence-search':
                counts[b]['purchase_stage_changes']+=phase_after!=phase_before
                counts[b]['purchase_widen_requotes']+=bool(floor)
                phase_before=phase_after
            purchases.add(fam,d,reward)
            counts[b]['purchase_slices']+=1;counts[b]['purchase_'+fam+'_paid']+=d
            counts[b]['purchase_'+fam+'_checked']+=reward
            counts[b]['purchase_discounted']+=inc<max(1,d);counts[b]['purchase_surcharged']+=inc>max(1,d)
        else:assert 'purchase_family' not in v
        pending=0;pending_checked.clear();root_links_before=set(root_links.values());local_progress=0
        if v.get('lane')=='cold-search':
            assert v['worklet_paid']==cold_spent+v['delta'];cold_spent=v['worklet_paid']
        continue
    if s=='task_checked_result':
        q=decode('task');rr=decode('result');assert rr.args[0] is q;memo[q]=rr;pending+=1;pending_checked.add(q);continue
    assert not s.startswith('goal_revision_'),'feedback/revision event in disabled arm'
    if s=='occurrence_offered':
        assert cfg.get('occurrence_interfaces') and decode('task') is t and os is None
        sp=OI.space(A,M,t,inherited,cfg.get('occurrence_counts',False),cfg.get('hypergraph_interfaces',False),cfg.get('hypergraph_batch',False),cfg.get('hypergraph_programs',False),cfg.get('hypergraph_proof_reuse',False),cfg.get('hypergraph_composition',False),cfg.get('hypergraph_subprogram_reuse',False),cfg.get('hypergraph_economics',False),cfg.get('hypergraph_economic_feedback',False),cfg.get('hypergraph_capabilities',False),cfg.get('capability_composition',False))
        assert sp is decode('space')
        os=OI.initial(A,sp);occ_credit=v['credit'];assert occ_credit==OI.credit(sp)
        def inspect_front(sp):
            counts[b]['occurrence_plans']+=len(sp.args[2].args)
            counts[b]['occurrence_inherited_plans']+=sum(r.args[2].op=='definition/choice-origin-occurrence' for r in sp.args[2].args)
            counts[b]['occurrence_groups']+=len(sp.args[1].args[1].args)
            counts[b]['occurrence_focus_paths']+=len(sp.args[1].args[1].args[0].args[2].args)
            counts[b]['occurrence_ports']+=len(sp.args[1].args[2].args)
            counts[b]['occurrence_count_ports']+=sum(r.args[0].op=='choice/occurrence-count' for r in sp.args[1].args[2].args)
            if cfg.get('hypergraph_interfaces'):
                f=sp.args[1];hg=f.args[4]
                assert OI.mode(f)==(False,True,cfg['hypergraph_batch']) and HI.graph(A,M,t) is hg
                counts[b]['hyper_vertices']+=len(hg.args[1].args)
                counts[b]['hyper_identity_edges']+=sum(e.args[0].atom=='identity' for e in hg.args[2].args)
                counts[b]['hyper_constructor_edges']+=sum(e.args[0].atom=='constructor' for e in hg.args[2].args)
                for e in hg.args[2].args:
                    tail=e.args[2].args
                    assert len(set(tail))==len(tail) and set(tail)<=set(hg.args[1].args)
                    counts[b]['hyper_multiway_edges']+=len(tail)>2
                assert OI.program_mode(f)==(cfg.get('hypergraph_programs',False),cfg.get('hypergraph_proof_reuse',False))
                assert OI.composition_mode(f)==cfg.get('hypergraph_composition',False)
                assert OI.subprogram_mode(f)==cfg.get('hypergraph_subprogram_reuse',False)
                assert OI.economic_mode(f)==(cfg.get('hypergraph_economics',False),cfg.get('hypergraph_economic_feedback',False))
                assert OI.capability_mode(f)==cfg.get('hypergraph_capabilities',False)
                named=()
                assert OI.capability_composition_mode(f)==cfg.get('capability_composition',False)
                if OI.capability_mode(f):
                    if OI.capability_composition_mode(f):
                        named,profiles=NC.selection(A,M,inherited)
                        assert profiles==f.args[10].args[3].args[0].args
                        counts[b]['hc_selection_profiles']+=len(profiles)
                        counts[b]['hc_selection_discarded']+=sum(not x.args[-1].atom for x in profiles)
                        trials=f.args[10].args[3].args[1].args
                        if f.args[10].args[0].atom==1:
                            ms,trace,trs=NC.compose(A,M,hg,inherited,named)
                            assert ms==f.args[6].args and trace is f.args[9] and trs==trials
                        else:assert not trials
                        definitions={x.args[0] for x in named}
                        for d,status,price,rec in (x.args for x in trials):
                            body,kind=HC.inspect(A,M,d)
                            assert kind=='numeric' and set(NC.calls(body))<=definitions and NC.calls(body)
                            counts[b]['hc_composition_'+status.atom]+=1
                            if status.atom in ('offered','same-target-result'):
                                assert GP.measure(A,M,hg,rec.args[0]) is rec
                            elif status.atom=='binding-refused':
                                try:GP.measure(A,M,hg,GP.wrap(A,A.call('gp/invoke',d)))
                                except Invalid:pass
                                else:raise AssertionError('unreproducible composition refusal')
                            else:assert status.atom=='known-structure' and price.atom==0
                    else:named=HC.acquire(A,M,inherited)
                    assert f.args[10].args[2].args==named
                    for d,owners,paid in (row.args for row in named):
                        body,kind=HC.inspect(A,M,d)
                        assert paid.atom>0 and len(set(owners.args))>=(1 if OI.capability_composition_mode(f) else 2) and set(owners.args)<=set(es)
                        for owner in owners.args:
                            src=owner.args[3].args[1].args[3].args[0]
                            assert any(d in NC.calls(q.args[0]) or HC.expand(A,M,body) in set(GC.nodes(HC.expand(A,M,q.args[0]))) for q in OI.leaves(A,src) if q.op=='choice/hyper-program')
                    counts[b]['hc_acquired_definitions']+=len(named)
                if cfg.get('hypergraph_economics'):
                    phase=f.args[10].args[0].atom
                    counts[b]['ec_stage_'+str(phase)+'_offered']+=1
                    assert len(sp.args[2].args)<=(EC.COMPOSE_LIMITS if OI.capability_composition_mode(f) else EC.LIMITS)[phase]
                    if phase==0:
                        source=EC.source_rows(A,M,inherited)
                        assert set(r.args[0] for r in f.args[6].args)<=set(r.args[0] for r in source)|{GP.wrap(A,HC.invocation(A,x)) for x in named if x.args[0].args[2].atom=='numeric'}
                if cfg.get('hypergraph_composition'):
                    trace=f.args[9];owned,stats,selected,learning=trace.args
                    assert learning.atom==cfg.get('hypergraph_subprogram_reuse',False)
                    assert owned.args==(GC.learned(A,M,inherited) if learning.atom else ())
                    assert len(selected.args)==len(f.args[6].args)
                    for i,(row,rec) in enumerate(zip(selected.args,f.args[6].args)):
                        assert row.args[0] is rec.args[0] and row.args[1].atom==i and row.args[2].atom>0
                        assert row.args[3].atom>=1
                        counts[b]['gc_deep_offers']+=sum(q.op=='gp/scalar' for q in GC.nodes(rec.args[0].args[0]))>=2
                    for x in owned.args:
                        p,origins,quote=x.args;assert quote.atom>0 and origins.args and set(origins.args)<=set(es)
                        for owner in origins.args:
                            src=owner.args[3].args[1].args[3].args[0]
                            assert any(p in set(GC.nodes(q.args[0])) for q in OI.leaves(A,src) if q.op=='choice/hyper-program')
                    counts[b]['gc_owned_subtrees']+=len(owned.args)
                    for x in stats.args:
                        counts[b]['gc_'+x.args[0].atom]+=x.args[1].atom
                    assert dict((x.args[0].atom,x.args[1].atom) for x in stats.args)['pair_trials']<=GC.PAIR_CAP
                if cfg.get('hypergraph_programs'):
                    assert f.args[8] is (GP.interfaces(A,M,inherited) if cfg.get('hypergraph_proof_reuse') else A.seq())
                    counts[b]['gp_compiled_interfaces']+=len(f.args[8].args)
                    assert all(p.args[0].op!='choice/hyper-fold' for p in f.args[2].args)
                for rec in f.args[6].args:
                    if cfg.get('hypergraph_programs'):
                        assert GP.measure(A,M,hg,rec.args[0]) is rec
                        counts[b]['gp_generated_programs']+=1
                        counts[b]['hc_named_offers']+=any(q.op=='gp/invoke' for q in GC.nodes(rec.args[0].args[0]))
                        counts[b]['gp_generated_compound']+=rec.args[0].args[0].op=='gp/scalar'
                    else:assert HI.measure(A,M,hg,rec.args[0]) is rec
                    counts[b]['hyper_measurement_programs']+=1
                assert all(p.args[0].op!='choice/occurrence-count' for p in f.args[2].args)
            return sp.args[1]
        if sp.op=='ec/space':sp=sp.args[3]
        assert sp.args[2].args
        f=inspect_front(sp)
        if cfg.get('hypergraph_economics'):phase_before=phase_after=f.args[10].args[0].atom
    elif s=='occurrence_step':
        assert os is not None
        old_os=os
        # Canonical HC naming exports an immutable program wire. The
        # isolated audit arena cannot reproduce unrelated live LRU history.
        # Bound ONLY measured export variance, and independently compare the
        # full live log with the separate exact frozen trace replay.
        exports=[];pack=A.pack
        def tracked(q):
            hit=A.m is not None and not A.frozen_export and q in A.wires
            w=pack(q);n=len(w['nodes']);exports.append((1 if hit else n,n));return w
        if cfg.get('hypergraph_capabilities'):A.pack=tracked
        try:(occ_outcome,os,obs),cost=HR.measured(A,M,OI.advance,os)
        finally:A.pack=pack
        assert occ_outcome==v['outcome'] and obs is decode('observation')
        actual=sum(x for x,_ in exports);lower=cost-actual+len(exports);upper=cost-actual+sum(n for _,n in exports)
        assert lower<=v['step_paid']<=upper,(b,obs.op,cost,v['step_paid'],lower,upper)
        counts[b]['hc_cache_sensitive_step_prices']+=cost!=v['step_paid']
        counts[b]['occurrence_execution_paid']+=v['step_paid']
        counts[b]['occurrence_'+occ_outcome]+=1
        if obs.op=='hyper/premise-return':local_progress=1
        if obs.op is not None:counts[b]['occurrence_'+obs.op.split('/')[-1]]+=1
        if obs.op=='ec/widen':
            oldphase,newphase,sp,debt=obs.args
            assert newphase.atom>oldphase.atom and sp is os.args[1]
            assert debt.atom==len(old_os.args[4].args)
            assert EC.stage_space(A,M,t,inherited,newphase.atom,cfg.get('hypergraph_economic_feedback',False),cfg.get('hypergraph_capabilities',False),cfg.get('capability_composition',False)) is sp
            f=inspect_front(sp);counts[b]['ec_purchases']+=1;phase_after=newphase.atom
        elif obs.op=='ec/launch':
            recipe,norm,estimate,phase=obs.args
            assert recipe in old_os.args[2].args and phase.atom==f.args[10].args[0].atom
            if cfg.get('hypergraph_economic_feedback'):
                assert EC.normalize(A,M,recipe.args[1]) is norm
            else:assert norm is A.atom(None)
            counts[b]['ec_launches']+=1
        elif obs.op=='ec/alias':
            recipe,norm,prior=obs.args
            assert cfg.get('hypergraph_economic_feedback') and prior in old_os.args[4].args
            assert EC.normalize(A,M,recipe.args[1]) is norm and norm.args[1] is prior.args[1]
            assert prior.args[2].atom=='refused' and prior.args[4].atom<=EC.size(M,recipe.args[1])
            counts[b]['ec_alias_skips']+=1
        elif obs.op=='ec/normal-refused':
            try:EC.normalize(A,M,obs.args[0].args[1])
            except Invalid:pass
            else:raise AssertionError('unreproducible normal refusal')
            counts[b]['ec_normal_refusals']+=1
        elif obs.op in ('ec/refused','ec/winner'):
            inner,record=obs.args
            assert record.args[3].atom>0 and record.args[2].atom==occ_outcome
            if obs.op=='ec/refused':assert record in os.args[4].args
            counts[b]['ec_trial_quote']+=record.args[3].atom
            counts[b]['ec_completed_trials']+=1
            counts[b]['ec_trials_'+occ_outcome]+=1
        if obs.op=='hyper/admitted':
            req,refused,edges,shared,reuse=obs.args[:5]
            if len(obs.args)==6:
                assert cfg.get('hypergraph_proof_reuse') and obs.args[5] in f.args[8].args
                assert (req,obs.args[5]) in GP.proof_requests(A,M,f,req.args[0])
                assert len(obs.args[5].args[2].args)>=2 and obs.args[5].args[3].atom>0
                counts[b]['gp_proof_interface_hits']+=1
                counts[b]['gp_proof_interface_placements']+=len(edges.args)
            counts[b]['hyper_admitted_placements']+=len(edges.args)
            counts[b]['hyper_fanout_batches']+=len(edges.args)>1
            counts[b]['hyper_extra_placements']+=len(edges.args)-1
            counts[b]['hyper_register_hits']+=reuse.atom is True
            for p in edges.args:
                q,rule,pl,ns=p.args
                assert C.checked_premises(A,M,q,rule.atom,pl.args)==ns.args
                counts[b]['hyper_multi_premise_edges']+=len(ns.args)>1
        if obs.op=='hyper/purchase':counts[b]['hyper_continuation_purchases']+=1
    elif s=='occurrence_used':
        receipt=decode('receipt');task,front,proof,recipe=receipt.args
        assert occ_outcome=='checked' and os is receipt and task is t
        assert OI.execute(A,M,inherited,receipt) is proof
        assert decode('result') is memo[t] and memo[t].args[2] is proof and A.unpack(cert_wires[b]) is proof
        assert C.replay(A,M,t,proof);occ_used.add(receipt)
        ls=OI.leaves(A,recipe.args[0])
        counts[b]['occurrence_count_consumed']+=sum(x.op=='choice/occurrence-count' for x in ls)
        if cfg.get('hypergraph_interfaces'):
            folds=[p for p in ls if p.op=='choice/hyper-fold']
            counts[b]['hyper_folds_consumed']+=len(folds)
            assert not any(p.op=='choice/occurrence-count' for p in ls)
            for p in folds:
                counts[b]['hyper_winning_'+p.args[2].atom.split('/')[-1]]+=1
                assert HI.resolve(A,M,t.args[0],p) is next(x.args[1] for x in front.args[2].args if x.args[0] is p)
            programs=[p for p in ls if p.op=='choice/hyper-program']
            for p in programs:
                assert cfg.get('hypergraph_programs') and not folds
                assert GP.resolve(A,M,t.args[0],p) is next(x.args[1] for x in front.args[2].args if x.args[0] is p)
                counts[b]['gp_consumed_programs']+=1
                calls=[q for q in GC.nodes(p.args[0]) if q.op=='gp/invoke']
                if calls:
                    assert OI.capability_mode(front)
                    defs={r.args[0] for r in front.args[10].args[2].args}
                    composed=OI.capability_composition_mode(front)
                    if composed:
                        trials=front.args[10].args[3].args[1].args
                        allowed=defs|{r.args[0] for r in trials if r.args[1].atom=='offered'}
                        # Constituents can also belong to a reused composite.
                        allowed.update(d for x in tuple(allowed) for d in NC.calls(x.args[1]))
                        assert all(q.args[0] in allowed for q in calls)
                        counts[b]['hc_composite_consumed']+=sum(bool(NC.calls(q.args[0].args[1])) for q in calls)
                        counts[b]['hc_new_composite_consumed']+=sum(q.args[0] not in defs and bool(NC.calls(q.args[0].args[1])) for q in calls)
                    else:assert all(q.args[0] in defs for q in calls)
                    counts[b]['hc_named_consumed']+=len(calls)
                    counts[b]['hc_independent_consumed']+=p not in {x.args[0] for x in EC.source_rows(A,M,inherited)}
                counts[b]['gp_consumed_compound']+=p.args[0].op=='gp/scalar'
                if cfg.get('hypergraph_economics'):counts[b]['ec_winner_stage_'+str(front.args[10].args[0].atom)]+=1
                if cfg.get('hypergraph_composition'):
                    counts[b]['gc_deep_consumed']+=sum(q.op=='gp/scalar' for q in GC.nodes(p.args[0]))>=2
                    subnodes=set(GC.nodes(p.args[0]));owned_nodes={x.args[0] for x in front.args[9].args[0].args}
                    counts[b]['gc_owned_nodes_consumed']+=len(subnodes&owned_nodes)
                    counts[b]['gc_subtree_only_winners']+=bool((subnodes-{p.args[0]})&owned_nodes) and p.args[0] not in owned_nodes
            for rel in recipe.args[3].args:
                p,owner,oldleaf=rel.args;assert p in folds+programs and owner in es
                assert oldleaf in OI.leaves(A,owner.args[3].args[1].args[3].args[0])
                if p in programs:
                    assert p is oldleaf
                    counts[b]['gp_program_reuses']+=1
                    counts[b]['gp_program_only_reuses']+=recipe.args[2] is A.atom(None)
                else:assert p.args[0] is oldleaf.args[0] and p.args[2] is oldleaf.args[2]
                counts[b]['hyper_measurement_reuses']+=1
                counts[b]['hyper_measurement_only_reuses']+=recipe.args[2] is A.atom(None)
        counts[b]['occurrence_shared_group_present']+=len(front.args[1].args)>1
        entry=recipe.args[2]
        if entry.op=='definition/choice-origin-occurrence':
            assert entry in es
            old=entry.args[3].args[1].args[1]
            counts[b]['occurrence_transferred']+=1
            counts[b]['occurrence_cross_cardinality']+=len(old.args[1].args[0].args[2].args)!=len(front.args[1].args[0].args[2].args)
        else:
            assert entry is A.atom(None)
            counts[b]['occurrence_cold_winner']+=1
    elif s=='cut_transfer_offered':
        assert cfg.get('cut_interfaces') and decode('task') is t and cs is None
        cps=CI.plans(A,M,t,inherited,cfg.get('cut_wide',False));assert cps is decode('plans') and cps.args
        cs=CI.initial(A,cps);cut_credit=v['credit'];assert cut_credit==CI.CREDIT
        counts[b]['cut_plans']+=len(cps.args)
        # Actual source cut ownership and typed projection bindings are
        # independently reproduced by plans, not trusted from the event.
        for p in cps.args:
            assert p.args[7].atom==cfg.get('cut_wide',False)
            for link in p.args[4].args:assert link.args[0].args[0].args[0] in es
    elif s=='cut_transfer_step':
        assert cs is not None
        (cut_outcome,cs,obs),cost=HR.measured(A,M,CI.advance,cs)
        assert cut_outcome==v['outcome'] and obs is decode('observation')
        assert cost==v['step_paid'],(b,obs.op,cost,v['step_paid'])
        counts[b]['cut_execution_paid']+=v['step_paid']
        counts[b]['cut_'+cut_outcome]+=1
        if obs.op is not None:counts[b]['cut_'+obs.op.split('/')[-1]]+=1
    elif s=='cut_transfer_used':
        receipt=decode('receipt')
        assert cut_outcome=='checked' and cs is receipt
        plan,mem,proof=receipt.args
        assert CI.execute(A,M,t,inherited,plan) is receipt
        assert decode('result') is memo[t] and memo[t].args[2] is proof and A.unpack(cert_wires[b]) is proof
        assert C.replay(A,M,t,proof);cut_used.add(receipt)
        _,d,code,w,links,nodes,root_index,wide=plan.args
        origins={link.args[0].args[0].args[0] for link in links.args}
        assert origins<=set(es)
        assert all(not GI.align(M,e.args[2].args[0].args[2],t.args[0].args[2],1) for e in origins)
        counts[b]['cut_cross_topology_used']+=1
        counts[b]['cut_links_used']+=len(links.args)
        counts[b]['cut_distinct_origins']+=len(origins)
        counts[b]['cut_multi_origin_used']+=len(origins)>1
        counts[b]['cut_proof_nodes']+=len(nodes.args)
        counts[b]['cut_source_ports']+=len(d.args[1].args)
        counts[b]['cut_wide_used']+=len(d.args[1].args)>4
        counts[b]['cut_branching_nodes']+=sum(len(n.args[3].args)>1 for n in nodes.args)
        ports=[GD.at(d.args[0],A.value(r.args[0])) for r in d.args[1].args]
        counts[b]['cut_repeated_literal_used']+=len(ports)!=len(set(ports))
    elif s=='cut_interface_acquired':
        bundle=decode('bundle');entry=bundle.args[0].args[0];assert entry in acquired
        assert CI.compile_origin(A,M,entry) is bundle
        counts[b]['cut_acquisition_paid']+=v['compilation_paid']
        counts[b]['cut_acquired_cuts']+=len(bundle.args[1].args)
        counts[b]['cut_acquired_grouped']+=sum(len(c.args[2].args)>1 for c in bundle.args[1].args)
    elif s=='cut_interface_refused':
        entry=decode('entry');assert entry in acquired
        try:CI.compile_origin(A,M,entry)
        except Invalid as exc:assert str(exc)==v['reason']
        else:raise AssertionError('unreproducible cut refusal')
    elif s=='graph_transfer_offered':
        assert cfg.get('graph_interfaces') and decode('task') is t and gs is None
        gps=GI.plans(A,M,t,inherited);assert gps is decode('plans') and gps.args
        gs=GI.initial(A,gps)
        graph_credit=v['credit'];assert graph_credit==GI.CREDIT
        counts[b]['graph_plans']+=len(gps.args)
    elif s=='graph_transfer_step':
        assert gs is not None
        (graph_outcome,gs,obs),cost=HR.measured(A,M,GI.advance,gs)
        assert graph_outcome==v['outcome'] and obs is decode('observation')
        assert cost==v['step_paid'],(b,obs.op,cost,v['step_paid'])
        counts[b]['graph_execution_paid']+=v['step_paid']
        counts[b]['graph_'+graph_outcome]+=1
        if obs.op is not None:counts[b]['graph_'+obs.op.split('/')[-1]]+=1
    elif s=='graph_transfer_used':
        receipt=decode('receipt')
        assert graph_outcome=='checked' and gs is receipt
        plan,mem,proof=receipt.args
        assert GI.execute(A,M,t,inherited,plan) is receipt
        assert decode('result') is memo[t] and memo[t].args[2] is proof and A.unpack(cert_wires[b]) is proof
        assert C.replay(A,M,t,proof);graph_used.add(receipt)
        graph=plan.args[1]
        counts[b]['graph_recipe_nodes']+=len(graph.args[2].args)
        counts[b]['graph_proof_nodes']+=len(graph.args[4].args)
        counts[b]['graph_branching_nodes']+=sum(len(n.args[3].args)>1 for n in graph.args[4].args)
        counts[b]['graph_cross_shape_used']+=CL.shape(A,M,graph.args[0].args[2].args[0]) is not CL.shape(A,M,t.args[0])
    elif s=='graph_interface_acquired':
        g=decode('graph');entry=g.args[0];assert entry in acquired
        assert GI.compile_origin(A,M,entry) is g
        counts[b]['graph_acquisition_paid']+=v['compilation_paid']
        counts[b]['graph_acquired_recipe_nodes']+=len(g.args[2].args)
        counts[b]['graph_acquired_proof_nodes']+=len(g.args[4].args)
    elif s=='graph_interface_refused':
        entry=decode('entry');assert entry in acquired
        try:GI.compile_origin(A,M,entry)
        except Invalid as exc:assert str(exc)==v['reason']
        else:raise AssertionError('unreproducible graph refusal')
    elif s=='cold_composition_offered':
        assert cfg.get('cold_composition') and not compose and decode('task') is t
        assert cfg.get('cold_purchase',False)==v['adaptive'];compose=True
    elif s=='cold_acquisition_offered':
        assert cfg.get('cold_acquisition') and cold is None and decode('task') is t
        assert not IF.plans(A,M,t,inherited,cfg['induced_hypotheses']).args
        space=GD.Book(A,M,True).create(t)
        assert len(space.args[2].args)==v['recipes'] and CR.credit(space)==v['credit']
        assert v['learned']==cfg.get('cold_policy',True)
        cold=CR.initial(A,space,v['learned'])
        if compose:
            assert CC.eligible(space)
            controller=CC.initial(A,space,v['learned'],cfg.get('cold_purchase',False))
        counts[b]['cold_credit']=v['credit']
    elif s=='cold_composition_step':
        assert controller is not None and winner is None and compose
        cold_kind,controller,obs,quote,wire=CC.advance(A,M,controller)
        assert cold_kind!='exhausted' and obs is decode('observation') and wire==v['observation']
        assert v['step']==controller.args[2].atom and v['quote']==quote
        # Root cold producer starts at zero priority in these runs.
        assert v['grant']==min(quote,max(0,cold_spent+graph_credit+cut_credit+occ_credit-cold_grants))
        cold_grants+=v['grant']
        counts[b]['composition_paid']+=v['step_paid']
        counts[b]['composition_quote']+=quote
        counts[b]['composition_grant']+=v['grant']
        ext,_,local,price,launch,_=obs.args
        counts[b]['composition_inner_paid']+=price.atom
        if launch.op=='goal/space':
            counts[b]['composition_sources']+=1
            counts[b]['composition_rows']+=len(launch.args[2].args)
            assert CC.candidates(A,M,t,launch.args[1]) is launch.args[2]
        if local.op=='cold/start':
            counts[b]['composition_extension_trials' if ext.atom else 'composition_base_trials']+=1
        elif local.op=='cold/refusal':
            counts[b]['composition_extension_refusals' if ext.atom else 'composition_base_refusals']+=1
        elif local.op=='cold/premise-return':
            assert C.replay(A,M,local.args[1],local.args[2])
            counts[b]['composition_checked_premises']+=1
        if cold_kind=='winner':cold=CC.winner(controller)
    elif s.startswith('cold_rehearsal_'):
        assert cold is not None and winner is None and cfg.get('cold_acquisition')
        cold_kind,cold,obs=CR.advance(A,M,cold)
        assert cold_kind!='exhausted' and obs is decode('observation')
        assert v['step']==cold.args[5].atom and s=='cold_rehearsal_'+obs.op.split('/')[1]
        counts[b]['cold_rehearsal_paid']+=v['step_paid']
        if obs.op=='cold/start':
            counts[b]['cold_noncanonical_order']+=tuple(x.atom for x in obs.args[4].args)!=tuple(range(len(obs.args[3].args)))
        if obs.op=='cold/request-admitted':
            counts[b]['cold_kernel_paid']+=obs.args[2].atom
        if obs.op=='cold/request-refused':
            counts[b]['cold_kernel_paid']+=obs.args[2].atom
        if obs.op=='cold/premise-return':
            assert C.replay(A,M,obs.args[1],obs.args[2])
    elif s=='cold_candidate_replayed':
        assert cold_kind=='winner'
        winner=decode('winner');assert winner is cold.args[4]
        assert C.replay(A,M,t,winner.args[3])
    elif s=='cold_premise_consumed':
        assert winner is not None
        rr=decode('result');q=winner.args[1].args[len(cold_memo)]
        assert rr is memo[q] and rr.args[0] is q and C.replay(A,M,q,rr.args[2])
        cold_memo.append(rr)
    elif s=='goal_construction_proposed':
        last_offer=decode('offer')
        continue
    elif s=='cold_candidate_handed_off':
        assert winner is not None and decode('recipe') is winner.args[0]
        assert len(cold_memo)==len(winner.args[1].args)
        assert last_offer.args[0] is t and last_offer.args[2] is winner.args[0]
        assert last_offer.args[4].args[2] is winner.args[1]
        handoff=last_offer
    elif s=='goal_construction_used':
        u=decode('evidence');q,_,p=GD.use_parts(A,M,u)
        assert u.args[1] is memo[q]
        if handoff is u.args[0]:
            assert q is t and A.unpack(cert_wires[b]) is p
            counts[b]['cold_goal_consumed']+=1
            if u.args[0].args[1].op=='goal/widen-demand':
                assert controller is not None and decode('evidence') is u
                counts[b]['composition_goal_consumed']+=1
    elif s=='construction_choice_acquired':
        entry=decode('entry');p=entry.args[2];q=C.task(A,p.args[0])
        assert memo[q].args[2] is p
        if entry.op=='definition/choice-origin-single':assert CL.single_origin(A,M,p,entry.args[3]) is entry
        elif entry.op=='definition/choice-origin-induced':
            ic,receipt=entry.args[3].args;assert ic is inherited and receipt in used
            assert CL.induced_origin(A,M,p,entry.args[3],ex,es,ib) is entry
            counts[b]['induced_origins']+=1
        elif entry.op=='definition/choice-origin-graph':
            ic,receipt=entry.args[3].args;assert ic is inherited and receipt in graph_used
            assert CL.graph_origin(A,M,p,entry.args[3],ex,es,ib) is entry
            counts[b]['graph_origins']+=1
        elif entry.op=='definition/choice-origin-cut':
            ic,receipt=entry.args[3].args;assert ic is inherited and receipt in cut_used
            assert CL.cut_origin(A,M,p,entry.args[3],ex,es,ib) is entry
            counts[b]['cut_origins']+=1
        elif entry.op=='definition/choice-origin-occurrence':
            ic,receipt=entry.args[3].args;assert ic is inherited and receipt in occ_used
            assert CL.occurrence_origin(A,M,p,entry.args[3],ex,es,ib) is entry
            counts[b]['occurrence_origins']+=1
        acquired.add(entry)
    elif s=='proof_fragment_acquired':
        bundle=decode('bundle');entry=bundle.args[0];assert entry in acquired
        assert IF.compile_origin(A,M,entry) is bundle
        counts[b]['fragments_acquired']+=len(bundle.args[2].args)
        counts[b]['compilation_paid']+=v['compilation_paid']
    elif s=='proof_fragment_refused':
        entry=decode('entry');assert entry in acquired
        try:assert IF.compile_origin(A,M,entry) is None and v['reason']=='unsupported construction origin'
        except Invalid as exc:assert str(exc)==v['reason']
        counts[b]['compilation_paid']+=v['compilation_paid']
    elif s=='hypothesis_policy_selected':
        ps=IF.plans(A,M,t,inherited,cfg['induced_hypotheses'])
        policy=decode('policy')
        assert decode('task') is t and HR.policy(A,M,t,inherited,ps,cfg['hypothesis_policy']) is policy
        counts[b]['policy_credit']=policy.args[3].atom
        counts[b]['quote_source_paid']=sum(x.args[1].atom for x in policy.args[2].args)
        counts[b]['positive_observations']=len(policy.args[1].args)
    elif s=='proof_transfer_offered':
        assert policy is not None and ps is decode('plans')
        assert decode('task') is t and IF.plans(A,M,t,inherited,cfg['induced_hypotheses']) is ps
        for p in ps.args:
            IF.checked_plan(A,M,t,inherited,p)
            rows=p.args[5].args;unknown=sum(not x.args[5].atom for x in rows)
            assert unknown<=1 and unknown<len(rows)
            if unknown:assert cfg['induced_hypotheses']
            counts[b]['hypothesis_plans']+=unknown
        offered.update(ps.args);counts[b]['transfer_plans']+=len(ps.args)
    elif s=='hypothesis_candidate_started':
        assert run_status is None and policy is not None
        run_plan=decode('plan');assert run_plan in offered and HR.pick(A,M,ps,policy,past) is run_plan
        (run_status,run_value,obs),price=HR.measured(A,M,HR.begin,t,inherited,run_plan)
        assert obs is decode('observation') and price==v['step_paid']
        counts[b]['candidate_start_paid']+=price
        counts[b]['supported_novel_attempts']+=sum(bool(HR.support(policy,run_plan,row)) for row in HR.unknowns(run_plan))
    elif s=='hypothesis_program_step':
        assert run_status=='active' and v['step']==run_value.args[7].atom+1
        (run_status,run_value,obs),cost=HR.measured(A,M,HR.advance,run_value);price+=cost
        assert obs is decode('observation') and cost==v['step_paid']
        counts[b]['local_step_paid']+=cost
        names={'hypothesis/checked-edge':'prepared_requests','hypothesis/checked-return':'checked_returns','hypothesis/branch-return':'branch_returns','hypothesis/root-return':'root_returns'}
        if obs.op in names:counts[b][names[obs.op]]+=1
    elif s=='hypothesis_checked_refusal':
        assert run_status=='refused'
        record=decode('refusal');assert record is A.call('hypothesis/refusal-record',run_value,A.atom(price))
        counts[b]['refusal_phase_'+run_value.args[2].op.split('/')[-1]]+=1
        past=A.seq(*past.args,record)
    elif s=='proof_transfer_refused':
        p=decode('plan');assert p in offered and p not in refused
        assert run_status=='refused' and run_plan is p and run_value.args[3].atom==v['reason'] and price==v['execution_paid']
        run_status=None;run_value=None;run_plan=None
        try:IF.execute(A,M,t,inherited,p)
        except Invalid as exc:assert str(exc)==v['reason']
        else:raise AssertionError('unreproducible refusal')
        refused.add(p);counts[b]['hypotheses_refused']+=sum(not x.args[5].atom for x in p.args[5].args)
        counts[b]['refusal_paid']+=v['execution_paid']
    elif s=='proof_transfer_replayed':
        receipt=decode('receipt');p=receipt.args[0];assert p in offered and IF.execute(A,M,t,inherited,p) is receipt
        assert run_status=='checked' and run_value is receipt and run_plan is p and price==v['execution_paid']
        run_status=None;run_value=None;run_plan=None
        replayed.add(receipt);counts[b]['execution_paid']+=v['execution_paid']
    elif s=='proof_transfer_used':
        receipt=decode('receipt');p,rs,proof=receipt.args;assert receipt in replayed and b in cert_wires
        assert decode('result') is memo[t] and memo[t].args[2] is proof and A.unpack(cert_wires[b]) is proof
        assert C.replay(A,M,t,proof);used.add(receipt)
        rows=p.args[5].args;counts[b]['hypotheses_consumed']+=sum(not x.args[5].atom for x in rows)
        counts[b]['typed_receipts']+=sum(len(x.args) for x in rs.args)
        counts[b]['cross_shape_used']+=all(CL.shape(A,M,x.args[4].args[0].args[2].args[0]) is not CL.shape(A,M,t.args[0]) for x in rows)
    else:continue
    counts[b][s]+=1
    samples.append(dict(branch=b,index=z['index'],hash=z['hash'],event=v))
for row in branches:
    event=counts[row['branch']]
    event['incomplete_attempts']=event['hypothesis_candidate_started']-event['proof_transfer_used']-event['proof_transfer_refused']
    assert 0<=event['incomplete_attempts']<=1
    row['events']=dict(event)
summary=dict(schema='cp61-exposed-summary-1',status=r['status'],replay_status=audit['status'],
             source_sha256=r['identity']['source'],proofs_replayed=len(proofs),empty_startup_verified=audit['empty_startup_verified'],
             paid=r['paid'],ticks=r['ticks'],log_events=r['log_events'],learned_policy=cfg['hypothesis_policy'],cold_acquisition=cfg.get('cold_acquisition',False),cold_policy=cfg.get('cold_policy'),cold_composition=cfg.get('cold_composition',False),cold_purchase=cfg.get('cold_purchase'),
             capability_composition=cfg.get('capability_composition',False),proof_progress_purchases=cfg.get('proof_progress_purchases',False),hypergraph_capabilities=cfg.get('hypergraph_capabilities',False),global_purchases=cfg.get('global_purchases',False),hypergraph_economics=cfg.get('hypergraph_economics',False),hypergraph_economic_feedback=cfg.get('hypergraph_economic_feedback',False),hypergraph_composition=cfg.get('hypergraph_composition',False),hypergraph_subprogram_reuse=cfg.get('hypergraph_subprogram_reuse',False),hypergraph_programs=cfg.get('hypergraph_programs',False),hypergraph_proof_reuse=cfg.get('hypergraph_proof_reuse',False),hypergraph_interfaces=cfg.get('hypergraph_interfaces',False),hypergraph_batch=cfg.get('hypergraph_batch',False),occurrence_interfaces=cfg.get('occurrence_interfaces',False),occurrence_counts=cfg.get('occurrence_counts',False),training_occurrence_origins=sum(e.op=='definition/choice-origin-occurrence' for e in entries),cut_interfaces=cfg.get('cut_interfaces',False),cut_wide=cfg.get('cut_wide',False),training_cut_origins=sum(e.op=='definition/choice-origin-cut' for e in entries),graph_interfaces=cfg.get('graph_interfaces',False),training_graph_origins=sum(e.op=='definition/choice-origin-graph' for e in entries),training_origins=len(entries),training_bundles=len(bundles),training_fragments=sum(len(b.args[2].args) for b in bundles),
             training_induced_origins=sum(e.op=='definition/choice-origin-induced' for e in entries),
             branches=branches,event_counts=dict(sum(counts.values(),collections.Counter())),primary_discovery=False)
save(root/'PUBLIC_SUMMARY.json',summary)
save(root/'PROOF_ARCHIVE.json',dict(proofs=proofs,induction_samples=samples,catalogue=a.pack(cat)))
files=['out/events.jsonl','out/checkpoint.json','out/result.json','input.json','config.json','replay.json','PUBLIC_SUMMARY.json','PROOF_ARCHIVE.json','FROZEN_MANIFEST.json','freeze_commit.txt','replay_script.sha256']
save(root/'ARTIFACT_HASHES.json',{f:digest(root/f) for f in files})
print(json.dumps({k:v for k,v in summary.items() if k!='branches'},indent=2))
for row in branches:print(row)
