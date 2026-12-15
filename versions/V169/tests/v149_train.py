"""Mine objective candidates from existing atomic proof and emission histories."""
import sys,time
from pathlib import Path
from collections import defaultdict
from psolve import task_opportunities as O,task_names as N,reasoning as R,compose_agenda as A,terms as T
from symbolic_control_experiment import read,save,digest
from v147_experiment import strip
ROOT=Path('runs/v149_development')
def frozen():
    for line in (ROOT/'evaluation_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d
    return read(Path('tests/fixtures/v149_opportunities.json'))
def collect(f):
    frames=[];profile={};raw=defaultdict(int);counts=defaultdict(int)
    def add(fr,source):
        raw[source]+=1;frames.append((fr,source))
    def ingest(path,source):
        z=read(path);s=O.slices(z)
        counts[source]+=len(s)
        profits=[O.disjoint_savings(q,f['fusion_window'],f['min_prefix']) for q in s]
        profile[path.stem]=dict(savings=sum(x['savings'] for x in profits),groups=sum(x['groups'] for x in profits),rows=sum(x['rows'] for x in profits),transitions=len(z['events']))
        for q in s:
            for fr in O.observations(q,f['fusion_window']):add(fr,source)
    for g in f['train_groups']:
        for m in f['train_modes']:ingest(Path('runs/v147_development')/(g+'_'+m+'.json'),g)
    for g in f['train_primary']:ingest(Path('runs/v148_development')/(g+'_atomic.json'),g)
    for p in f['emission_files']:
        z=read(Path(p))
        for fr in O.emitted_frames(z['events'],f['fusion_window']):add(fr,'generic_emissions')
    objectives=defaultdict(dict);supports=defaultdict(lambda:defaultdict(int))
    for fr,source in frames:
        for view,x in O.classes(fr):
            objectives[view].setdefault(x,set()).add(source)
            if len(x[3])>=f['min_support']:supports[view][source]+=1
    return objectives,supports,profile,dict(raw),dict(counts)
def main():
    f=frozen();start=time.process_time_ns();objs,support,profile,raw,counts=collect(f);extract=time.process_time_ns()-start
    print('frames',dict(raw),'slices',counts,'potential',sum(x['savings'] for x in profile.values()),flush=True)
    out={}
    # Rank by observed multi-row support, synthesized only when supported.
    # Commit eligibility separately depends on an existing verified adapter.
    for view in sorted(objs,key=lambda k:(-sum(support[k].values()),k)):
        z=objs[view];examples=sorted(z,key=lambda x:A.canonical(R.encode(x)));sample=O.samples(examples,f['training_sample_cap'])
        print('objective',view,'unique',len(examples),'multi-row support',dict(support[view]),flush=True)
        t=time.process_time_ns()
        result=N.synthesize(sample,examples,f['search_cost_cap'],f['search_trial_cap']) if support[view] else dict(expression=None,stop='no_repeated_support',trials=0)
        name=None
        if result['expression'] is not None:
            expr=R.decode(result['expression'])
            if result['cost']>=2:name=N.make_name(expr,sorted(support[view]))
            q=N.named_query(name) if name else N.compile_expr(expr)
            fn=T.fast(q);assert all(fn(N.env_of(x))==x[3] for x in examples)
        elapsed=time.process_time_ns()-t
        out[view]=dict(search=result,name=name,examples=R.encode(tuple(examples)),samples=R.encode(tuple(sample)),sample_count=len(sample),unique_count=len(examples),
                       support=dict(support[view]),search_cpu_ns=elapsed,commit_adapter='negative_cached_prefix' if view=='leading' else None)
        print('learned',view,result.get('cost'),result['trials'],R.decode(result['expression']) if result['expression'] else None,'named',bool(name),'cpu',round(elapsed/1e9,3),flush=True)
    acquire=time.process_time_ns()-start
    econ=O.rank_economics(profile,[read(Path(p)) for p in f['calibration_files']],acquire,f['horizons'])
    admit=next(x['admit'] for x in econ['horizon_estimates'] if x['horizon']==f['horizon']) and out['leading']['name'] is not None
    policy=dict(view='leading' if admit else None,name=out['leading']['name'] if admit else None,min_prefix=f['min_prefix'],horizon=f['horizon'],forecast=econ)
    record=dict(raw_frames=raw,slice_counts=counts,objectives=out,profile=profile,extraction_cpu_ns=extract,acquisition_cpu_ns=acquire,policy=policy)
    print('policy',policy['view'],'break-even',econ['break_even_workloads'],'acquisition',round(acquire/1e9,3),'forecast',econ['horizon_estimates'],flush=True)
    p=ROOT/'acquisition.json'
    if '--replay' in sys.argv:
        old=read(p);assert A.canonical(strip({k:v for k,v in record.items() if k!='policy'}))==A.canonical(strip({k:v for k,v in old.items() if k!='policy'}))
        assert O.rank_economics(profile,[read(Path(p)) for p in f['calibration_files']],old['acquisition_cpu_ns'],f['horizons'])==old['policy']['forecast']
        print('objective mining exact replay; frozen CPU forecast reconstructed')
    else:save(p,record)
if __name__=='__main__':main()
