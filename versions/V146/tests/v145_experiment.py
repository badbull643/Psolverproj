"""Frozen held-out proof activation and exact optimiser prefix comparisons."""
from acquisition_experiment import library,registry,setup_rows
from symbolic_control_experiment import read,save,digest,solve
from pathlib import Path
import time,sys
from psolve import proof_activation as G,resumable_optimization as O,symbolic_control as M,compose_agenda as A,reasoning as R
from psolve.spec import Spec
ROOT=Path('runs/v145_development')
def frozen():
    for line in (ROOT/'evaluation_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d
    return read(Path('tests/fixtures/v145_proof_gate.json'))
def ctx(row,f):
    return A.context(Spec('tests/proof_gate_encodings/'+row['encoding']+'.py').term,row['parameters'],f['assignment_cap'])
def run(group,mode,f,lib,replay=None):
    cs=[ctx(r,f) for r in group['rows']];t=time.process_time_ns();wall=time.monotonic_ns()
    deadline=None if replay is not None else wall+int(f['wall_seconds']*1e9)
    factories={a:(lambda a=a:registry(a,lib)) for a in f['arms']}
    activation=None;gate_cpu=0
    if mode in ('proof_gate','probe_then_all'):
        p=G.DelayedPortfolio(cs,factories,f,f['pause_policy'])
        while p.alloc.spent<f['probe_cap'] and p.alloc.best is None:
            stop=p.advance(min(p.alloc.spent+f['quantum'],f['probe_cap']),deadline,force=True,replay=replay)
            if stop!='trial_cutoff':break
        if stop!='wall_cutoff':
            start=time.process_time_ns()
            activation=p.decide(control=mode=='probe_then_all')
            gate_cpu=time.process_time_ns()-start
            stop=p.advance(f['trial_cap'],deadline,replay=replay)
    else:
        arms=['primitive'] if mode=='primitive_pause' else f['arms']
        p=M.LivePortfolio(cs,{a:factories[a] for a in arms},f,f['pause_policy'])
        p.alloc=M.RoundRobinAllocation(f['pause_policy'],arms,f['quantum'])
        stop=p.advance(f['trial_cap'],deadline,replay=replay)
    search_cpu=time.process_time_ns()-t;search_wall=time.monotonic_ns()-wall
    t=time.process_time_ns();results=solve(cs,p.alloc.best,p.checked,f);solve_cpu=time.process_time_ns()-t
    z=dict(group=group,mode=mode,activation=activation,arms=list(p.arms),opened=[p.arms[i] for i in p.lanes],
           steps=p.steps,decisions=p.alloc.decisions,stop=stop,spent=p.alloc.spent,best=p.alloc.best,checked=p.checked,results=results,
           setup_rows=len(p.lanes)*setup_rows(cs),search_cpu_ns=search_cpu,search_wall_ns=search_wall,gate_cpu_ns=gate_cpu,solve_cpu_ns=solve_cpu)
    print(group['id'],mode,activation and activation['state'],z['spent'],M.score(z['best']),stop,'cpu',round(search_cpu/1e9,3),'gate',round(gate_cpu/1e9,3),flush=True)
    return z
def deterministic(z):
    return {k:v for k,v in z.items() if not k.endswith('_ns')}
def stress(f,replay=False,extension=False):
    src=read(Path(f['stress_sources'][0]))['records'];old=read(Path(f['stress_sources'][1]))
    cases=[('progression_'+str(x['N']),x['certificate']) for x in src]
    for x in old:
        c=x['certificate'];sig=tuple(c['signature']);t=R.decode(c['source'])
        if t.op in ('maximum','minimum') and sig in (('forall','exists',False),('forall','exists',True)):
            cases.append((x['encoding']+'_'+str(x['N']),c))
    path=ROOT/'optimization.json';budgets=f['stress_budgets']
    if extension:
        for line in (ROOT/'resume_extension_freeze.txt').read_text().splitlines():
            d,p=line.split();assert digest(Path(p))==d
        e=read(Path('tests/fixtures/v145_resume_extension.json'))
        cases=[(r['row']['encoding']+'_'+str(next(iter(r['row']['parameters'].values()))),r['certificate']) for p in e['sources'] for r in read(Path(p))]
        path=ROOT/'optimization_extension.json';budgets=e['budgets']
    out=[]
    for name,cert in cases:
        t=time.process_time_ns();s=O.VerifiedMaximumSession(cert,f['restarts'],f['seed']);setup=time.process_time_ns()-t
        rows=[]
        for cap in budgets:
            before=s.session.nodes if s.session else 0
            t=time.process_time_ns();res=s.advance(cap);retained=time.process_time_ns()-t
            t=time.process_time_ns();baseline=A.optimize(s.ctx,cert,node_cap=cap,restarts=f['restarts'],seed=f['seed']);fresh=time.process_time_ns()-t
            assert A.canonical(res)==A.canonical(baseline),(name,cap)
            rows.append(dict(cap=cap,result=res,incremental_nodes=(s.session.nodes if s.session else 0)-before,retained_cpu_ns=retained,fresh_cpu_ns=fresh))
            print(name,cap,res['lower'],res['upper'],'increment',rows[-1]['incremental_nodes'],flush=True)
        out.append(dict(name=name,certificate=cert,setup_cpu_ns=setup,rows=rows,greedy_calls=s.session.greedy_calls if s.session else 0,witness_checks=s.witness_checks))
    def strip(z):
        if isinstance(z,dict):return {k:strip(v) for k,v in z.items() if not k.endswith('_ns')}
        if isinstance(z,list):return [strip(v) for v in z]
        return z
    if replay:assert A.canonical(strip(out))==A.canonical(strip(read(path)));print('exact optimization replay passed')
    else:save(path,out)
if __name__=='__main__':
    f=frozen();cmd=sys.argv[1]
    if cmd.startswith('stress'):stress(f,cmd.endswith('replay'),'extension' in cmd)
    else:
        lib=library();group=next(g for g in f['groups'] if g['id']==sys.argv[2])
        for mode in f['modes']:
            path=ROOT/(group['id']+'_'+mode+'.json')
            old=read(path) if cmd=='replay' else None
            r=run(group,mode,f,lib,old)
            if old is None:save(path,r)
            else:assert A.canonical(deterministic(r))==A.canonical(deterministic(old)),(group['id'],mode)
        if cmd=='replay':print('exact heldout replay passed',flush=True)
