"""V164 development experiment. Actual paired counterfactual continuations
from deterministic prefix replay; no target answers or teacher score labels.
"""
import itertools,json,random,time
from pathlib import Path
from psolve import (outcome_learning as O, preference_learning as L, evidence_allocation as E,
    costed_bounds as C, recursive_bounds as D, bound_composition as B, task_population as Q,terms as T)
from v163_experiment import Runtime,input_of,run_source,PROTOCOL as PRIOR
ROOT=Path('runs/v164_development')
PROTOCOL=dict(training=['grid6','interval29','random160'],transfer=['grid7','cap3','coupled35','random161','random162','hyper164','source_cap2'],
    prefix_capture=2,alternatives_per_prefix=3,work_cap=192000,search_cap=3000,local_limit=1000,quantum=256,candidate_cap=4,
    learning='enumerated one/two V163 elementary keys plus identity tie, lexicographic weighted empirical gap loss / equal-gap proxy loss / mistakes / syntax size / indices',
    outcome='smaller independently verified residual width, then continuation proxy; tied outcomes abstain',
    synthetic_control={'label':'hyper164','seed':164,'vertices':36,'arity':3,'edge_probability':.05},
    note='Exposed training and transfer workloads except fresh deterministic synthetic hypergraph generated after freeze. Neither a blind olympiad nor a held-out G1/G2 test. Every intervention pays full restart+suffix; all verification and metadata costs separately exposed.')

def input_case(label):
    if label!='hyper164':return input_of(label)
    f=PROTOCOL['synthetic_control'];rng=random.Random(f['seed']);g=tuple(range(f['vertices']))
    es=B.normalized(len(g),(sum(1<<i for i in vs) for vs in itertools.combinations(g,f['arity']) if rng.random()<f['edge_probability']))
    return g,es,None,None,0.0

def inherited_name():return json.loads(Path('runs/v163_development/frozen_policy.json').read_text())
def save(path,data):
    ROOT.mkdir(parents=True,exist_ok=True);(ROOT/(path+'.json')).write_text(json.dumps(data,indent=1,sort_keys=True)+'\n')

def run_arm(label,data,name,capture=0,intervention=None):
    g,es,origin,_,_=data;rt=Runtime()
    budget=D.Budget(search_nodes=PROTOCOL['search_cap'],local_limit=PROTOCOL['local_limit'],candidate_cap=PROTOCOL['candidate_cap'],quantum=PROTOCOL['quantum'])
    binding=Q.digest((g,es,tuple(sorted(vars(budget).items())),PROTOCOL['work_cap'],PROTOCOL['search_cap'],name['name']))
    c=O.InterventionController(rt,name,binding,budget,C.Cost(PROTOCOL['work_cap']),capture=capture,intervention=intervention)
    t=time.monotonic();cert=D.drain(c.optimize(g,es,PROTOCOL['search_cap']));sec=time.monotonic()-t
    if intervention is not None and c.intervened is None:raise ValueError('intervention was not reached')
    t=time.monotonic();checked=E.verify(len(g),es,cert)
    if origin:
        x,p=origin;w=frozenset(v for i,v in enumerate(g) if cert['witness']['mask']>>i&1)
        assert T.fast(x.args[-1])(dict(p,**{x.args[0].args[0]:w}))
    vsec=time.monotonic()-t
    assert 0<=c.paid()<=PROTOCOL['work_cap'] and not c.reserve
    for d in c.decisions:assert rt.pop.records[d['task']].status=='done'
    z=dict(label=label,policy=name['name'],case_binding=binding,verified=checked,paid=c.paid(),nodes=c.usage['search_nodes'],
           seconds=sec,verify_seconds=vsec,external_replay_proxy=C.metrics({},checked['replay']),
           fingerprint_bytes=c.fingerprint_bytes,fingerprint_seconds=c.fingerprint_seconds,
           stats=c.stats(),checkpoints=c.checkpoints,intervened=c.intervened,certificate=cert,
           population_work=rt.pop.work,population_cpu_ns=rt.pop.cpu)
    f='forced '+str(c.intervened['chosen'])+'@'+str(c.intervened['index']) if c.intervened else 'policy'
    print(label,f,checked['lower'],checked['upper'],'paid',c.paid(),'nodes',z['nodes'],'secs',round(sec,3),flush=True)
    return z,rt

def record(z):return {k:z[k] for k in ('verified','paid','nodes','seconds','verify_seconds','external_replay_proxy','fingerprint_bytes','fingerprint_seconds')}
def training(name):
    all_labels=[];all_ties=[];summary={};runs=[]
    for label in PROTOCOL['training']:
        data=input_case(label);base,rt=run_arm(label,data,name,capture=PROTOCOL['prefix_capture']);save(label+'_baseline',base);runs.append(base)
        groups=[]
        for frame in base['checkpoints']:
            # Bounded, deterministic exploration order, not a teacher ranking.
            ids=sorted(r[0] for r in frame['rows'] if r[0]!=frame['chosen'])[:PROTOCOL['alternatives_per_prefix']]
            alts=[];paths=[]
            for i in ids:
                z,_=run_arm(label,data,name,intervention=dict(frame,forced=i));key=label+'_fork_'+str(frame['index'])+'_'+str(i)
                save(key,z);alts.append(z);paths.append(key);runs.append(z)
            ls,ts=O.labels(frame,base,alts);all_labels.extend(ls);all_ties.extend(ts)
            groups.append(dict(checkpoint=frame,alternatives=paths,labels=ls,ties=ts,
                               outcomes=[dict(action=frame['chosen'],continuation=O.result_cost(base,frame['prefix_paid']))]+[dict(action=z['intervened']['chosen'],continuation=O.result_cost(z,frame['prefix_paid'])) for z in alts]))
        summary[label]=dict(baseline=record(base),groups=groups,projection_seconds=data[-1])
    acquisition_cost=dict(runs=len(runs),interventions=sum(x['intervened'] is not None for x in runs),
        entire_restart_proxy=sum(x['paid'] for x in runs),external_replay_proxy=sum(x['external_replay_proxy'] for x in runs),
        duplicated_prefix_proxy=sum(x['intervened']['prefix_paid'] for x in runs if x['intervened'] is not None),
        run_seconds=sum(x['seconds'] for x in runs),verify_seconds=sum(x['verify_seconds'] for x in runs),
        fingerprint_bytes=sum(x['fingerprint_bytes'] for x in runs),fingerprint_seconds=sum(x['fingerprint_seconds'] for x in runs))
    save('measured_preferences',dict(labels=all_labels,ties=all_ties,training=summary,acquisition_cost=acquisition_cost))
    print('TRAINING',acquisition_cost,'strict',len(all_labels),'ties',len(all_ties),flush=True)
    return all_labels,all_ties,summary,acquisition_cost,rt

def source_record(name,arm):
    z=run_source(name);save('source_cap2_'+arm,z)
    return {k:z[k] for k in ('verified','paid','nodes','seconds','decision_contexts','term_tasks')}

def main():
    save('protocol',PROTOCOL);name=inherited_name();ls,ts,tr,charge,rt=training(name)
    t=time.monotonic();before=rt.pop.tick;rec=O.learn(rt,ls);rec['seconds']=time.monotonic()-t;rec['task_transitions']=rt.pop.tick-before
    rec['task_events']=rt.pop.events[before:];save('acquisition',rec)
    s=dict(training=tr,acquisition_cost=charge,strict_measured_pairs=len(ls),ties=len(ts),acquisition={k:v for k,v in rec.items() if k not in ('component_evidence','task_events')},transfer={})
    if rec['name'] is None:save('summary',s);print('NO MEASURED POLICY',flush=True);return
    new=rec['name'];save('frozen_policy',new);base_keys=L.read_name(name)[2];new_keys=L.read_name(new)[2]
    pairs=O.validate_labels(ls);s['empirical_loss']={'V163':O.loss(base_keys,pairs),'V164':O.loss(new_keys,pairs)}
    print('ACQUIRED',new_keys,'loss',s['empirical_loss'],'secs',round(rec['seconds'],3),flush=True)
    for label in PROTOCOL['transfer']:
        if label=='source_cap2':
            a=source_record(new,'V164');b=source_record(name,'V163');s['transfer'][label]={'V164':a,'V163':b};continue
        data=input_case(label);a,_=run_arm(label,data,new);save(label+'_V164',a)
        b,_=run_arm(label,data,name);save(label+'_V163',b)
        s['transfer'][label]={'V164':record(a),'V163':record(b),'projection_seconds':data[-1],
            'V164_decisions':len(a['stats']['decisions']),'V163_decisions':len(b['stats']['decisions']),
            'V164_agrees_with_V163_on_encountered_offers':sum(min(d['rows'],key=lambda r:L.key_for(base_keys,r))[0]==d['chosen'] for d in a['stats']['decisions'])}
    save('summary',s);print('COMPLETE',flush=True)
if __name__=='__main__':main()
