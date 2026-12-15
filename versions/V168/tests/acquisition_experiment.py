"""V144 frozen prior-prefix calibration and held-out selective acquisition."""
from pathlib import Path
import sys,json,time
from psolve import name_acquisition as N,symbolic_control as M,budget_naming as B,compose_agenda as A,reasoning as R,terms as T
from psolve.spec import Spec
from symbolic_control_experiment import read,save,digest,ctx as old_ctx,registry as old_registry,solve
ROOT=Path('runs/v144_development');OLD=Path('runs/v143_development');FIXTURE=Path('tests/fixtures/v144_acquisition.json')
def frozen():
    for line in (ROOT/'evaluation_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d
    return read(FIXTURE)
def ctx(row,f):
    p=Path('tests/acquisition_encodings',row['encoding']+'.py')
    if p.exists():return A.context(Spec(str(p)).term,row['parameters'],f['assignment_cap'])
    return old_ctx(row,f)
def library():return read(OLD/'hierarchy.json')
def registry(mode,lib):
    if mode=='terminal':return B.Registry([x for x in lib['flat'] if x['body']['output']=='goal'])
    return old_registry(mode,lib)
def setup_rows(cs):return sum(T.fast(c.source.args[1])(c.parameters).size() for c in cs)
def get_prior(tag,f):
    if tag.startswith('prior_'):
        p=OLD/(tag+'.json');z=read(p)
        return z['group'],z['traces'],{a:str(p) for a in z['traces']}
    traces={};paths={}
    for a in ('primitive','hierarchical'):
        p=OLD/(tag+'_'+a+'.json');z=read(p);traces[a]=[s['state'] for s in z['steps']];paths[a]=str(p)
    return z['group'],traces,paths
def pilot(tag,f,lib):
    group,old,paths=get_prior(tag,f);cs=[ctx(r,f) for r in group['rows']]
    traces={};evidence={};paid={}
    for arm in ('primitive','intermediate','terminal','hierarchical'):
        if arm in old:
            traces[arm]=[s for s in old[arm] if s['spent']<=f['pilot_trial_cap']]
            continue
        t=time.process_time_ns();wall=time.monotonic_ns();checked={}
        lane=M.Lane(cs,registry(arm,lib),f,checked);steps=[]
        while lane.avail and lane.a.trials<f['pilot_trial_cap']:
            s=lane.step(min(f['quantum'],f['pilot_trial_cap']-lane.a.trials),wall+int(f['wall_seconds']*1e9));steps.append(s)
            if s['consumed']==0 or s['reason']=='wall_cutoff':break
        traces[arm]=steps;evidence[arm]=checked;paid[arm]=dict(cpu_ns=time.process_time_ns()-t,wall_ns=time.monotonic_ns()-wall,
            trials=lane.a.trials,literal_rows=setup_rows(cs),context_checks=sum(len(z['checks']) for z in checked.values()))
        print('new paid pilot',tag,arm,lane.a.trials,M.score(lane.best),s['reason'],flush=True)
    return dict(group=group,feature=N.features(cs),setup_rows=setup_rows(cs),traces=traces,source_paths=paths,evidence=evidence,paid=paid)
def calibrate(f,pilots):
    records=[]
    for z in pilots:
        outcomes=[]
        for a in f['portfolios']:
            x=N.simulate(z['traces'],a,f['pause_policy'],f['quantum'],f['pilot_trial_cap'],z['setup_rows'])
            outcomes.append(x)
        records.append(dict(group=z['group']['id'],feature=list(z['feature']),outcomes=N.rank_outcomes(outcomes)))
    # remove bulky symbolic allocation decisions from predictive model while
    # keeping them in full training outcome records for replay.
    profiles=[dict(group=r['group'],feature=r['feature'],outcomes=[{k:v for k,v in o.items() if k!='decisions'} for o in r['outcomes']]) for r in records]
    chosen=N.calibrate(profiles,f['portfolios'],f['feature_modes'],f['activation_fees'])
    return dict(records=records,profiles=profiles,calibration=chosen)
def run(group,mode,f,lib,model,replay=None):
    cs=[ctx(r,f) for r in group['rows']];feature=N.features(cs)
    t=time.process_time_ns();wall=time.monotonic_ns();purchase=None
    if mode=='selected':
        c=model['calibration'];purchase=N.purchase(feature,model['profiles'],f['portfolios'],c['mode'],c['fee'])
        arms=f['portfolios'][purchase['selected']]
    else:arms={'primitive_pause':['primitive'],'named_pause':['flat_always'],'terminal_pause':['terminal'],'round_robin':f['portfolios'][-1]}[mode]
    port=M.LivePortfolio(cs,{a:(lambda a=a:registry(a,lib)) for a in arms},f,f['pause_policy'])
    port.alloc=M.RoundRobinAllocation(f['pause_policy'],arms,f['quantum'])
    deadline=None if replay is not None else wall+int(f['wall_seconds']*1e9)
    stop=port.advance(f['trial_cap'],deadline,replay=replay)
    search_cpu=time.process_time_ns()-t;search_wall=time.monotonic_ns()-wall
    t=time.process_time_ns();results=solve(cs,port.alloc.best,port.checked,f);solve_cpu=time.process_time_ns()-t
    r=dict(group=group,mode=mode,feature=R.encode(feature),purchase=purchase,arms=arms,opened=[arms[i] for i in port.lanes],steps=port.steps,
           decisions=port.alloc.decisions,stop=stop,spent=port.alloc.spent,best=port.alloc.best,checked=port.checked,results=results,
           setup_rows=len(port.lanes)*setup_rows(cs),search_cpu_ns=search_cpu,search_wall_ns=search_wall,solve_cpu_ns=solve_cpu)
    print('heldout',group['id'],mode,'arms',arms,'spent',r['spent'],'score',M.score(r['best']),'stop',stop,'sec',round(search_wall/1e9,2),flush=True)
    return r
def main():
    f=frozen();lib=library();cmd=sys.argv[1]
    if cmd=='pilot':
        tag=sys.argv[2];save(ROOT/(tag+'_prior.json'),pilot(tag,f,lib))
    elif cmd=='calibrate':
        t=time.process_time_ns();ps=[read(ROOT/(tag+'_prior.json')) for tag in f['prior_groups']];m=calibrate(f,ps);elapsed=time.process_time_ns()-t
        save(ROOT/'model.json',m);save(ROOT/'calibration_timing.json',dict(cpu_ns=elapsed))
        print('calibration',m['calibration']['mode'],m['calibration']['fee'],[(c['mode'],c['fee'],c['loss'],c['spent']) for c in m['calibration']['candidates']],flush=True)
    elif cmd=='heldout':
        group=next(z for z in f['heldout_groups'] if z['id']==sys.argv[2]);model=read(ROOT/'model.json')
        for mode in f['modes']:
            save(ROOT/(group['id']+'_'+mode+'.json'),run(group,mode,f,lib,model))
if __name__=='__main__':main()
