"""Exposed session: uninterrupted vs paused across prior acquisition and transfer."""
import json,os,pathlib,subprocess,sys,tempfile
from tranche8_controls import DATA,POLICY_DATA,CONFIG,CONFIG5
p=pathlib.Path(__file__).resolve().parents[1]
def run_control(data,config,reuse=True,selective=False,portfolio_experiments=False,economic_experiments=False):
    with tempfile.TemporaryDirectory(prefix='v212-curriculum-') as td:
        root=pathlib.Path(td)
        (root/'input.json').write_text(json.dumps(data));(root/'config.json').write_text(json.dumps(dict(config,checkpoint_every=250,wall_seconds=60)))
        env=dict(os.environ,PYTHONPATH=str(p/'strict_source'),PYTHONDONTWRITEBYTECODE='1')
        args=[sys.executable,'-B','-m','psolve.curriculum_worker','--input',str(root/'input.json'),'--config',str(root/'config.json')]
        if not reuse:args.append('--recompute-acquisition-regions')
        if not selective:args.append('--whole-catalogue-activation')
        if not portfolio_experiments:args.append('--no-portfolio-experiments')
        elif not economic_experiments:args.append('--eager-portfolio-experiments')
        def run(d,*extra):
            subprocess.run(args+['--directory',str(root/d),*extra],env=env,check=True)
            return json.loads((root/d/'result.json').read_text())
        full=run('full');assert full['status']=='completed',full
        log=(root/'full/events.jsonl').read_bytes()
        ev=[json.loads(r)['event'] for r in log.splitlines()]
        first=next(r for r in ev if r['status']=='curriculum_startup')
        assert first['initial_programs']==first['initial_grammar']==first['initial_receipts']==0 and first['initial_policy'] is None
        inner=[dict(e['event'],branch=e['branch'],tick=e['tick']) for e in ev if e['status']=='curriculum_engine_event']
        arms=[{k:v for k,v in e.items() if k!='report'} for e in inner if e['status']=='portfolio_trial_observed']
        decisions=[{k:v for k,v in e.items() if k!='selection'} for e in inner if e['status']=='portfolio_task_checked']
        gates=[e for e in inner if e['status']=='economy_gate_declined' and e.get('reason')=='insufficient-observed-work-or-reserve']
        pause0=gates[0]['tick'] if economic_experiments else next(e['tick'] for e in arms) if portfolio_experiments else 10
        target=next((e for e in ev if e['status']==('curriculum_name_activated' if selective else 'curriculum_policy_used')),None)
        if target is None:target=next(e for e in ev if e['status']=='curriculum_task_start' and e['role']=='validate' and e['mode']=='candidate')
        if economic_experiments:
            target=next(e for e in gates if e['tick']>pause0);pause1=target['tick']
        elif portfolio_experiments:
            target=next(e for e in inner if e['status']=='portfolio_lease_applied')
            pause1=target['tick']
        else:pause1=target['tick']+(0 if target['status'] in ('curriculum_policy_used','curriculum_name_activated') else 2)
        assert run('resumed','--slice-transitions',str(pause0))['status']=='paused'
        assert run('resumed','--resume','--slice-transitions',str(pause1-pause0))['status']=='paused'
        # The pause must truly be inside an active branch, and for the
        # policy control inside its imported lease, not just after rollback.
        from psolve import base_objects as O
        a=O.Arena();cp=json.loads((root/'resumed/checkpoint.json').read_text())
        active=O.need(a.unpack(cp['state']),'session/state',9)[6]
        O.need(active,'session/active',8)
        if economic_experiments:
            sel=O.need(O.need(a.unpack(cp['state']),'session/state',9)[8],'session/economic-cache',3)[2]
            assert O.need(O.need(sel,'session/economic-selector',2)[1],'economy/state',3)[0].args
        elif portfolio_experiments:
            sel=O.need(O.need(a.unpack(cp['state']),'session/state',9)[8],'session/portfolio-cache',3)[2]
            assert O.need(sel,'session/experimental-selector',2)[1].atom>0
        if target['status']=='curriculum_policy_used':assert active.args[5].atom>0
        if target['status']=='curriculum_name_activated':
            session=O.need(a.unpack(cp['state']),'session/state',9)
            sel=O.need(session[8],'session/selective-cache',3)[2]
            assert O.need(sel,'session/selective-activation',4)[1].args
        final=run('resumed','--resume');assert final==full,(full,final)
        f,r=(json.loads((root/d/'checkpoint.json').read_text()) for d in ('full','resumed'))
        for k in ('state','paid','counts','log_hash','log_events'):assert f[k]==r[k],k
        assert log==(root/'resumed/events.jsonl').read_bytes()
        from psolve.worker import digest
        terminal=a.unpack(f['state'])
        proofs=[dict(assignment=digest(a.pack(r.args[0])),outcome=r.args[1].atom,certificate=digest(a.pack(r.args[2]))) for r in terminal.args[3].args]
        rows=[dict(role=e['role'],mode=e['mode'],outcome=e['outcome'],paid=e['total_branch_paid'],telemetry=e['telemetry']) for e in ev if e['status']=='curriculum_task_finished']
        return dict(result=full,rows=rows,pause_ticks=[pause0,pause1],proofs=proofs,catalogue_identity=digest(a.pack(terminal.args[4])),uninterrupted_wall_seconds=f["elapsed_seconds"],resumed_wall_seconds=r["elapsed_seconds"],same_state=True,same_paid_ledger=True,same_append_only_event_bytes=True,
                    economy_events=[e for e in inner if e['status'].startswith('economy_')],
                    portfolio_arms=arms,portfolio_decisions=decisions,portfolio_rollbacks=sum(e['status']=='portfolio_lease_rollback' for e in inner),portfolio_live_demands=sum(e['status']=='portfolio_live_demand' for e in inner),
                    practices=sum(e['status']=='curriculum_practice_generated' for e in ev),
                    policy_leases=sum(e['status']=='curriculum_policy_lease' for e in ev),
                    policy_actual_uses=sum(e['status']=='curriculum_policy_used' for e in ev),
                    policy_rollbacks=sum(e['status']=='curriculum_policy_rollback' for e in ev),
                    region_publications=sum(e['status']=='curriculum_acquisition_region_published' for e in ev),
                    region_activations=sum(e['status']=='curriculum_acquisition_region_reused' for e in ev),
                    name_activations=sum(e['status']=='curriculum_name_activated' for e in ev),
                    dormant_starts=sum(e['status']=='curriculum_portfolio_dormant' for e in ev))
if __name__=='__main__':
    print(json.dumps(dict(fixture='exposed engineering only',primary_discovery=False,acquisition=run_control(DATA,CONFIG),
                          policy=run_control(POLICY_DATA,CONFIG5)),indent=2))
