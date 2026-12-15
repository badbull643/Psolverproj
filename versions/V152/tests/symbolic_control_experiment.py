"""Frozen V143 pilots, symbolic calibration, new relation transfer."""
from pathlib import Path
import json,time,sys
from itertools import product
from psolve import symbolic_control as M,budget_naming as B,compose_agenda as A,reasoning as R,terms as T
from psolve.spec import Spec
from compose_agenda_experiment import read,digest,path,literal
ROOT=Path('runs/v143_development');FIXTURE=Path('tests/fixtures/v143_symbolic_control.json')
OLD=Path('runs/v141_development/agenda_experiment.json')
def frozen():
    for line in (ROOT/'evaluation_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d
    return read(FIXTURE)
def ctx(row,f):
    p=Path('tests/meta_composition_encodings',row['encoding']+'.py')
    if not p.exists():p=path(row['encoding'])
    return A.context(Spec(str(p)).term,row['parameters'],f['assignment_cap'])
def library(f):
    old=read(OLD);ps=[]
    for i in (0,3):
        cert=old['training'][i]['certificate'];A.verify(cert);c=A.context(R.decode(cert['source']),cert['parameters'])
        p=cert['program'];ps.append((p['name'],A.execute(c,p)[0],c.root_types))
    flat=[x['fragment'] for x in read(Path('runs/v142_development/learned_fragments.json'))]
    base=[x for x in flat if x['body']['output']!='goal']
    hs=M.mine_hierarchy(ps,base,f['fragment_min'],f['fragment_max'],f['arity_cap'],f['support_min'],f['hierarchy_cap'])
    assert hs
    return dict(flat=flat,base=base,hierarchy=hs)
def registry(mode,lib):
    if mode=='primitive':return B.Registry()
    if mode=='intermediate':return B.Registry(lib['base'])
    if mode=='flat_always':return B.Registry(lib['flat'])
    if mode=='hierarchical':return M.Hierarchy(lib['base'],[v['fragment'] for v in lib['hierarchy']])
    raise ValueError(mode)
def save(p,z):p.write_text(json.dumps(z,separators=(',',':')))
def pilots(group,f,lib):
    cs=[ctx(r,f) for r in group['rows']];traces={};evidence={};timings={}
    for arm in f['control_arms']:
        start=time.monotonic_ns();cpu=time.process_time_ns();checked={}
        lane=M.Lane(cs,registry(arm,lib),f,checked);steps=[]
        while lane.avail and lane.a.trials<f['pilot_trial_cap']:
            s=lane.step(min(f['quantum'],f['pilot_trial_cap']-lane.a.trials),start+int(f['wall_seconds']*1e9));steps.append(s)
            if s['consumed']==0:break
        traces[arm]=steps;evidence[arm]=checked;timings[arm]=dict(cpu_ns=time.process_time_ns()-cpu,wall_ns=time.monotonic_ns()-start)
        print('pilot',group['id'],arm,lane.a.trials,M.score(lane.best),s['reason'],flush=True)
    return dict(group=group,traces=traces,evidence=evidence,timings=timings)
def calibrate(f,pilots):
    candidates=[]
    for p,k in product(f['patience_candidates'],f['fairness_candidates']):
        policy=dict(patience=p,fairness=k,min_trials=f['min_trials'])
        rr=[M.simulate(z['traces'],policy,f['control_arms'],f['quantum'],f['pilot_trial_cap']) for z in pilots]
        candidates.append(dict(policy=policy,missing=sum(v['best'] is None for v in rr),
            quality=[list(M.score(v['best'])) if v['best'] is not None else [10**9]*3 for v in rr],trials=sum(v['spent'] for v in rr),runs=rr))
    result=M.select_policy(candidates);return dict(candidates=candidates,selection=result,policy=candidates[result['selected']]['policy'])
def solve(cs,best,checked,f):
    if best is None:return []
    p=A.distill(cs[0],R.decode(best['expanded']));entry=checked[p['name']];out=[]
    for c,x in zip(cs,entry['checks']):
        cert=x['certificate'];assert A.verify(cert)
        res=A.optimize(c,cert,node_cap=f['solve_cap'],count_cap=f['count_cap'],restarts=f['restarts'],seed=f['seed'])
        val,done=literal(c,4096);assert done
        assert R.same(A.C.eval_term(R.decode(cert['projected']),c.parameters),val)
        if res is not None:
            if res['status']=='infeasible_checked':assert val is None
            else:assert res['lower']<=val<=res['upper']
        out.append(dict(certificate=cert,literal=R.encode(val),result=res))
    return out
def run(group,mode,f,lib,policy,replay=None):
    cs=[ctx(r,f) for r in group['rows']];checked={}
    arms=f['control_arms'] if mode in ('adaptive','round_robin') else [{'pause_primitive':'primitive','pause_flat':'flat_always'}.get(mode,mode)]
    if mode=='round_robin':policy=dict(policy,fairness=1)
    start=time.monotonic_ns();cpu=time.process_time_ns()
    port=M.LivePortfolio(cs,{arm:(lambda arm=arm:registry(arm,lib)) for arm in arms},f,policy)
    if mode=='round_robin':port.alloc=M.RoundRobinAllocation(policy,arms,f['quantum'])
    deadline=None if replay is not None else start+int(f['wall_seconds']*1e9)
    stop=port.advance(f['trial_cap'],deadline,force=mode not in ('adaptive','round_robin','pause_primitive','pause_flat'),replay=replay)
    alloc=port.alloc;steps=port.steps;lanes=port.lanes;checked=port.checked
    search_cpu=time.process_time_ns()-cpu;search_wall=time.monotonic_ns()-start
    t=time.process_time_ns();results=solve(cs,alloc.best,checked,f);solve_cpu=time.process_time_ns()-t
    result=dict(group=group,mode=mode,policy=policy,steps=steps,decisions=alloc.decisions,stop=stop,spent=alloc.spent,
                best=alloc.best,lanes=[arms[i] for i in lanes],checked=checked,results=results,
                search_cpu_ns=search_cpu,search_wall_ns=search_wall,solve_cpu_ns=solve_cpu)
    print(group['id'],mode,'trials',alloc.spent,'quality',M.score(alloc.best),'stop',stop,'names',result['lanes'],'checked',len(checked),'sec',round(search_wall/1e9,2),flush=True)
    return result
def main():
    f=frozen();lib=library(f);cmd=sys.argv[1]
    if cmd=='pilot':
        group=next(g for g in f['pilot_groups'] if g['id']==sys.argv[2]);z=pilots(group,f,lib);save(ROOT/(group['id']+'.json'),z)
    elif cmd=='calibrate':
        p=[read(ROOT/(g['id']+'.json')) for g in f['pilot_groups']];z=calibrate(f,p);save(ROOT/'calibration.json',z);save(ROOT/'hierarchy.json',lib);print(z['policy'],[(c['policy'],c['quality'],c['trials']) for c in z['candidates']],flush=True)
    elif cmd=='heldout':
        group=next(g for g in f['heldout_groups'] if g['id']==sys.argv[2]);policy=read(ROOT/'calibration.json')['policy']
        for mode in f['modes']:
            z=run(group,mode,f,lib,policy);save(ROOT/(group['id']+'_'+mode+'.json'),z)
if __name__=='__main__':main()
