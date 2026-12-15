"""Resume retained agendas after policy pause; no outcome/cap tuning."""
from v145_experiment import *
from psolve import proof_activation as G
def main():
    f=frozen();lib=library()
    for line in (ROOT/'pause_extension_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d
    ext=read(Path('tests/fixtures/v145_pause_extension.json'))
    group=next(g for g in f['groups'] if g['id']==sys.argv[1]);mode=sys.argv[2]
    path=ROOT/(group['id']+'_'+mode+'_extended.json')
    old=read(ROOT/(group['id']+'_'+mode+'.json'))
    cs=[ctx(r,f) for r in group['rows']]
    factories={a:(lambda a=a:registry(a,lib)) for a in f['arms']}
    if mode=='primitive_pause':
        p=M.LivePortfolio(cs,{'primitive':factories['primitive']},f,f['pause_policy'])
        p.alloc=M.RoundRobinAllocation(f['pause_policy'],p.arms,f['quantum'])
    else:
        p=G.DelayedPortfolio(cs,factories,f,f['pause_policy'])
        while p.alloc.best is None and p.alloc.spent<f['probe_cap']:
            p.advance(min(p.alloc.spent+f['quantum'],f['probe_cap']),force=True)
        assert A.canonical(p.decide())==A.canonical(old['activation'])
    stop=p.advance(f['trial_cap'])
    assert A.canonical(p.steps)==A.canonical(old['steps']) and A.canonical(p.alloc.decisions)==A.canonical(old['decisions']) and stop==old['stop']
    out=[]
    replay='--replay' in sys.argv
    if replay:prior=read(path)
    for i,cap in enumerate(ext['budgets']):
        before=p.alloc.spent;t=time.process_time_ns()
        deadline=None if replay else time.monotonic_ns()+int(ext['wall_seconds_per_phase']*1e9)
        oldphase=prior['phases'][i] if replay else None
        phase_replay=dict(steps=prior['steps'],stop=oldphase['stop']) if replay and oldphase['stop']=='wall_cutoff' else None
        # If a wall cutoff occurred, replay its recorded consumed prefix.
        # Each phase's trace is truncated so LivePortfolio sees the end of
        # that phase rather than later resume records.
        if phase_replay:phase_replay['steps']=phase_replay['steps'][:oldphase['step_end']]
        stop=p.advance(cap,deadline,force=True,replay=phase_replay)
        cpu=time.process_time_ns()-t
        z=dict(cap=cap,increment=p.alloc.spent-before,spent=p.alloc.spent,stop=stop,best=p.alloc.best,
               results=solve(cs,p.alloc.best,p.checked,f),step_end=len(p.steps),cpu_ns=cpu)
        out.append(z)
        print(group['id'],mode,cap,p.alloc.spent,M.score(p.alloc.best),stop,round(cpu/1e9,3),flush=True)
    z=dict(group=group,mode=mode,phases=out,steps=p.steps,decisions=p.alloc.decisions,checked=p.checked)
    if replay:
        def strip(x):return {**x,'phases':[deterministic(r) for r in x['phases']]}
        assert A.canonical(strip(z))==A.canonical(strip(prior));print('exact continuation replay passed')
    else:save(path,z)
if __name__=='__main__':main()
