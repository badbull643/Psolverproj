"""Learn a task composition from observed cached disposition runs."""
from pathlib import Path
import time,sys,json
from collections import defaultdict
from hashlib import sha256
from psolve import task_names as N, task_population as Q,lane_tasks as L,terms as T,reasoning as R,compose_agenda as A
from symbolic_control_experiment import read,save,digest
ROOT=Path('runs/v148_development')
def frozen():
    for line in (ROOT/'evaluation_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d
    return read(Path('tests/fixtures/v148_task_names.json'))
def trace_examples(z,window):
    # For each completed search slice, align the checking transitions
    # with the actual proof request stream. Snapshot completed fact
    # records *before* the checked request; never read fusion decisions.
    known={};seq=[];slices=[];at=0
    for event in z['events']:
        if event['kind']=='transport':
            v=R.decode(event['public']);assert v[0]=='transport' and event['status']=='done'
            known[event['id']]=v[1]
        elif event['kind']=='lane':
            v=R.decode(event['public'])
            if v[L.PHASE]=='checking':
                r=z['proofs'][at];at+=1
                assert Q.digest(v[L.REQUEST])==r['task'];assert r['new']==(r['task'] not in known)
                result=z['checked'][r['program']];outcome=all('certificate' in k for k in result['checks'])
                seq.append((r['task'],r['new'],outcome,tuple(sorted(known.items()))))
            else:
                if seq:slices.append(seq);seq=[]
    assert at==len(z['proofs']) and not seq
    out=[]
    for seq in slices:
        for j,entry in enumerate(seq):
            tail=seq[j:j+window];old=entry[3];mapping={}
            for key,*_ in tail:
                if key not in mapping:mapping[key]=len(mapping)
            for key,_ in old:
                if key not in mapping:mapping[key]=len(mapping)
            rows=frozenset((k,mapping[v[0]]) for k,v in enumerate(tail))
            facts=frozenset((mapping[key],value) for key,value in old)
            for flag in (False,True):
                # Observed run of cached requests of the same outcome.
                # Label from actual recorded actions, not a query formula.
                target=[]
                for k,v in enumerate(tail):
                    if v[1] or v[2]!=flag:break
                    target.append((k,mapping[v[0]]))
                out.append((rows,facts,flag,frozenset(target)))
    return out
def training(f):
    groups={};all_examples={}
    for g in f['train_groups']:
        es=[]
        for mode in f['train_modes']:
            z=read(Path('runs/v147_development')/(g+'_'+mode+'.json'))
            es.extend(trace_examples(z,f['fusion_window']))
        groups[g]=len(es)
        for x in es:all_examples[x]=all_examples.get(x,set())|{g}
    unique=sorted(all_examples,key=lambda x:A.canonical(R.encode(x)))
    buckets=defaultdict(list)
    for a in unique:
        kind=0 if not a[3] else 2 if a[0]==a[3] else 1
        buckets[a[2],kind].append(a)
    for b in buckets.values():b.sort(key=lambda x:sha256(A.canonical(R.encode(x)).encode()).hexdigest())
    # Stratify only by observed output coverage and flag, fixed pre-run.
    samples=[]
    while len(samples)<f['training_sample_cap'] and any(buckets.values()):
        for k in sorted(buckets):
            if buckets[k] and len(samples)<f['training_sample_cap']:samples.append(buckets[k].pop(0))
    return groups,unique,samples,all_examples
def main():
    f=frozen();t=time.process_time_ns();groups,unique,samples,support=training(f);extraction=time.process_time_ns()-t
    print('training observations',groups,'unique',len(unique),'sample',len(samples),flush=True)
    t=time.process_time_ns();z=N.synthesize(samples,unique,f['search_cost_cap'],f['search_trial_cap']);search=time.process_time_ns()-t
    if z['expression'] is None:raise RuntimeError('no composition found within frozen budget')
    expr=R.decode(z['expression']);active_groups=sorted(set().union(*(support[a] for a in unique if a[3])))
    name=N.make_name(expr,active_groups);q=N.named_query(name)
    assert all(T.fast(q)(N.env_of(a))==a[3] for a in unique)
    out=dict(training_groups=groups,unique_count=len(unique),sample_count=len(samples),examples=R.encode(tuple(unique)),
             samples=R.encode(tuple(samples)),search=z,name=name,query=R.encode(q),extraction_cpu_ns=extraction,search_cpu_ns=search)
    print('discovered',expr,'trials',z['trials'],'cost',z['cost'],'positive support',active_groups,'cpu',round(search/1e9,3),flush=True)
    if '--replay' in sys.argv:
        old=read(ROOT/'learned_name.json');assert A.canonical({k:v for k,v in out.items() if not k.endswith('_ns')})==A.canonical({k:v for k,v in old.items() if not k.endswith('_ns')});print('exact training replay passed')
    else:save(ROOT/'learned_name.json',out)
if __name__=='__main__':main()
