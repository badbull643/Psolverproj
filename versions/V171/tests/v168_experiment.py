"""Frozen V168 experiment: within-trajectory dimension-consistent induction on real root
interventions; independently checked prospective transfers. No new math
workers. Outcomes are conditional on the V163 continuation, not causally
sufficient for arbitrary future policies.
"""
import itertools,json,random,time
from pathlib import Path
from collections import Counter
from psolve import (trajectory_preferences as A,typed_preferences as N,scoped_preferences as S,
    outcome_learning as O,preference_learning as L,evidence_allocation as E,
    costed_bounds as C,recursive_bounds as D,bound_composition as B,
    task_population as Q,terms as T,reasoning as R)
from v163_experiment import Runtime
from v166_experiment import spec as oldspec,check,PROTOCOL as P166

ROOT=Path('runs/v168_development')
PROTOCOL=dict(training=['grid6','interval29','random160','hyper164','mixed165'],training_caps=[192000],capture=4,alternatives=2,
    validation=['fresh168a','fresh168b','fresh168c'],
    transfer=['grid7','cap3','random161','random162','mixed166','fresh168d','fresh168e'],
    heldout_contrasts=['fresh168d','fresh168e'],work_cap=192000,local_limit=P166['local_limit'],
    quantum=P166['quantum'],candidate_cap=P166['candidate_cap'],
    new_cases={'fresh168a':dict(seed=1681,vertices=45,pair_probability=.06,triple_probability=.012),
               'fresh168b':dict(seed=1682,vertices=50,pair_probability=.10,triple_probability=.009),
               'fresh168c':dict(seed=1683,vertices=38,pair_probability=.08,triple_probability=.020),
               'fresh168d':dict(seed=1684,vertices=44,pair_probability=.075,triple_probability=.014),
               'fresh168e':dict(seed=1685,vertices=52,pair_probability=.09,triple_probability=.010)},
    arms=['V168','candidate','uniform','V166','V163','extra_budget_V166'],
    continuation='fixed V163 prefix/suffix; first nontrivial root opportunity in each encumbered-budget quarter, full verified restarts charged',
    learner='dimension-compatible V165 scalar keys; one depth-one state threshold; >=2 cases BOTH sides at one horizon; gap, work, missed strict, ties, constant first, syntax size, enumeration indices',
    validation_gate='frozen candidate nonconstant; >=2 crossing validation cases; strictly lower aggregate loss; no case gap-loss regression; otherwise same-data uniform; never refit',
    budget_control='V166 cap = standard cap + quotient/remainder allocation of full NEW train+validation paid proxy; search cap=floor(work_cap/64); external replay/meta CPU excluded',
    note='Old tasks exposed; fresh deterministic synthetic cases generated after source freeze. Contrast after all live arms. No blind G1/G2.')
def read(p):return json.loads(Path(p).read_text())
def save(k,z):
    ROOT.mkdir(parents=True,exist_ok=True);(ROOT/(k+'.json')).write_text(json.dumps(z,indent=1,sort_keys=True)+'\n')
def names():return {v:read(f'runs/{v.lower()}_development/frozen_policy.json') for v in ['V163','V166']}
def data(case):
    if case not in PROTOCOL['new_cases']:
        m,d=oldspec(case);assert m=='root';return d
    f=PROTOCOL['new_cases'][case];rng=random.Random(f['seed']);g=tuple(range(f['vertices']))
    es=B.normalized(len(g),(sum(1<<i for i in vs) for arity,p in [(2,f['pair_probability']),(3,f['triple_probability'])] for vs in itertools.combinations(g,arity) if rng.random()<p))
    return g,es,None,None,0.0

def budget(cap):
    return D.Budget(search_nodes=cap//64,local_limit=PROTOCOL['local_limit'],candidate_cap=PROTOCOL['candidate_cap'],quantum=PROTOCOL['quantum'])

class Measure(O.InterventionController):
    def sampling_band(self):
        return min(3,(4*(self.cost.work_cap-self.remaining()))//self.cost.work_cap)
    def frame(self,rows,context):
        z=super().frame(rows,context);z['remaining']=self.remaining()
        z['state']=list(A.state(rows,context,self.paid(),self.remaining(),self.cost.work_cap))
        z['band']=self.sampling_band()
        return z
    def decide(self,rows,context):
        if self.intervention is not None:
            i=super().decide(rows,context)
            if self.intervened is not None and len(self.decisions)-1==self.intervened['index']:
                assert all(self.intervened[k]==self.intervention[k] for k in ('remaining','state','band'))
            return i
        rows=L.validated_rows(rows,4,(2,))
        take=(context.get('kind')=='joint_evidence' and len(rows)>1 and len(self.checkpoints)<self.capture
              and self.sampling_band() not in {f['band'] for f in self.checkpoints})
        f=self.frame(rows,context) if take else None
        i=L.Controller.decide(self,rows,context)
        if f is not None:self.checkpoints.append(dict(f,chosen=i))
        return i

def run(case,arm,name,prior,scope,d,cap,capture=0,intervention=None,measuring=False):
    rt=Runtime();b=budget(cap);cost=C.Cost(cap);binding=Q.digest((d[0],d[1],tuple(sorted(vars(b).items())),cap,name['name']))
    if measuring:c=Measure(rt,name,binding,b,cost,capture=capture,intervention=intervention)
    elif arm in ('V168','candidate','uniform'):c=A.Controller(rt,name,scope,prior,b,cost)
    elif arm in ('V166','extra_budget_V166'):c=S.Controller(rt,name,prior,b,cost,guard=True)
    else:c=L.Controller(rt,name,b,cost)
    t=time.monotonic();cert=D.drain(c.optimize(d[0],d[1],b.search_nodes));sec=time.monotonic()-t
    v,vs=check('root',d,cert)
    assert 0<=c.paid()<=cap and not c.reserve
    for x in c.decisions:
        assert rt.pop.records[x['task']].status=='done'
        if x.get('guard_task'):assert rt.pop.records[x['guard_task']].status=='done'
    f=getattr(c,'intervened',None)
    if intervention is not None and f is None:raise ValueError('missing intervention')
    z=dict(case=case,arm=arm,cap=cap,search_cap=b.search_nodes,policy=name['name'],case_binding=binding,verified=v,
        paid=c.paid(),nodes=c.usage['search_nodes'],seconds=sec,verify_seconds=vs,external_replay_proxy=C.metrics({},v['replay']),
        stats=c.stats(),certificate=cert,checkpoints=getattr(c,'checkpoints',[]),intervened=f,
        fingerprint_bytes=getattr(c,'fingerprint_bytes',0),fingerprint_seconds=getattr(c,'fingerprint_seconds',0),
        decisions=len(c.decisions),branches=dict(Counter(x.get('branch','other') for x in c.decisions)),
        fallback=sum(x.get('fallback_task') is not None for x in c.decisions),term_tasks=sum(r.spec[Q.KIND]=='term' for r in rt.pop.records.values()),
        population_work=rt.pop.work,population_cpu_ns=rt.pop.cpu)
    print(case,cap,arm,('forced '+str(f['chosen']) if f else ''),v['lower'],v['upper'],'paid',z['paid'],'branches',z['branches'],flush=True)
    return z
def cost_of(runs):
    return dict(runs=len(runs),interventions=sum(z['intervened'] is not None for z in runs),
        entire_restart_proxy=sum(z['paid'] for z in runs),external_replay_proxy=sum(z['external_replay_proxy'] for z in runs),
        duplicated_prefix_proxy=sum(z['intervened']['prefix_paid'] for z in runs if z['intervened'] is not None),
        run_seconds=sum(z['seconds'] for z in runs),verify_seconds=sum(z['verify_seconds'] for z in runs),
        fingerprint_bytes=sum(z['fingerprint_bytes'] for z in runs),fingerprint_seconds=sum(z['fingerprint_seconds'] for z in runs),
        term_tasks=sum(z['term_tasks'] for z in runs))
def measure(tag,cases,caps,prior,scoped):
    labels=[];ties=[];groups=[];runs=[]
    for case in cases:
        d=data(case)
        for cap in caps:
            prefix=f'{tag}_{case}_{cap}'
            base=run(case,'measure',prior,prior,scoped,d,cap,capture=PROTOCOL['capture'],measuring=True)
            save(prefix+'_baseline',base);runs.append(base);group=[]
            for f in base['checkpoints']:
                alts=[];paths=[]
                for i in sorted(r[0] for r in f['rows'] if r[0]!=f['chosen'])[:PROTOCOL['alternatives']]:
                    z=run(case,'measure',prior,prior,scoped,d,cap,intervention=dict(f,forced=i),measuring=True)
                    path=prefix+'_fork_'+str(f['index'])+'_'+str(i);save(path,z);paths.append(path);alts.append(z);runs.append(z)
                ls,ts=O.labels(f,base,alts);ls=A.attach(ls,f,case,cap)
                labels+=ls;ties+=ts;group.append(dict(checkpoint=f,alternatives=paths,labels=ls,ties=ts))
            groups.append(dict(case=case,cap=cap,base=prefix+'_baseline',checkpoints=group))
    return dict(labels=labels,ties=ties,groups=groups,cost=cost_of(runs))
def rec(z):return {k:z[k] for k in ('cap','search_cap','verified','paid','nodes','seconds','verify_seconds','external_replay_proxy','decisions','branches','fallback','term_tasks','population_work')}
def diag(n,m):
    rt=Runtime();tr=[]
    for g in m['groups']:
        for z in g['checkpoints']:
            f=z['checkpoint'];rr=f['rows'];x=f['state'];_,_,best,branch=A.evaluate(rt,n,rr,x);ids=[r[0] for r in rr]
            maps=[]
            for i,j in itertools.combinations(range(len(ids)),2):
                vs=ids[:];vs[i],vs[j]=vs[j],vs[i];maps.append(vs)
            maps.append([2000+113*i for i in range(len(ids))])
            for vs in maps:
                mp=dict(zip(ids,vs));inv={v:k for k,v in mp.items()}
                rows=[(mp[r[0]],*r[1:]) for r in rr];gt,tid,b,br=A.evaluate(rt,n,rows,x)
                assert sorted(best)==sorted(inv[i] for i in b) and branch==br
                tr.append(dict(state=x,rows=rr,renamed=rows,mapping=list(zip(ids,vs)),best=sorted(best),
                    mapped=sorted(inv[i] for i in b),branch=br,guard_task=gt,term_task=tid))
            scaled=[(r[0],3*r[1],7*r[2],11*r[3]) for r in rr]
            _,_,sb,sbr=A.evaluate(rt,n,scaled,x)
            assert sorted(sb)==sorted(best) and sbr==branch
            for e in A.action_grammar():
                for i,j in itertools.combinations(range(len(rr)),2):
                    a,b=L.literal(e,rr[i]),L.literal(e,rr[j]);c,d=L.literal(e,scaled[i]),L.literal(e,scaled[j])
                    assert (a>b)-(a<b)==(c>d)-(c<d)
            tr.append(dict(state=x,rows=rr,scaled=scaled,best=sorted(best),mapped=sorted(sb),branch=sbr))
    return dict(tests=len(tr),scale_trials=sum('scaled' in z for z in tr),failures=0,term_transitions=rt.pop.tick,trials=tr)
def main():
    save('protocol',PROTOCOL);ns=names();prior,scoped=ns['V163'],ns['V166']
    m=measure('train',PROTOCOL['training'],PROTOCOL['training_caps'],prior,scoped);save('measured_preferences',m)
    rt=Runtime();t=time.monotonic();a=A.learn(rt,m['labels']);a['seconds']=time.monotonic()-t
    a['task_transitions']=rt.pop.tick;a['task_events']=rt.pop.events;a['population_work']=rt.pop.work
    save('acquisition',a);n=a['name'];u=a['unconditional'];save('candidate_policy',n);save('uniform_policy',u)
    print('ACQUIRED',A.read_name(n),'UNIFORM',A.read_name(u),'scores',a['score'],a['unconditional_score'],flush=True)
    v=measure('validation',PROTOCOL['validation'],[PROTOCOL['work_cap']],prior,scoped);save('validation_preferences',v)
    gate=A.validation_gate(n,u,v['labels']);dname=n if gate['accepted'] else u
    save('validation_gate',gate);save('frozen_policy',dname)
    print('VALIDATION',gate,flush=True)
    s=dict(training=m['cost'],strict_pairs=len(m['labels']),ties=len(m['ties']),acquisition={k:v for k,v in a.items() if k not in ('component_evidence','predicate_evidence','leaf_evidence','task_events')},
           validation=dict(cost=v['cost'],strict_pairs=len(v['labels']),ties=len(v['ties']),gate=gate),transfer={})
    per,rem=divmod(m['cost']['entire_restart_proxy']+v['cost']['entire_restart_proxy'],len(PROTOCOL['transfer']))
    for j,case in enumerate(PROTOCOL['transfer']):
        d=data(case);r={}
        for arm in PROTOCOL['arms']:
            nm={'V168':dname,'candidate':n,'uniform':u,'V166':scoped,'V163':prior,'extra_budget_V166':scoped}[arm]
            cap=PROTOCOL['work_cap']+(per+(j<rem) if arm=='extra_budget_V166' else 0)
            z=run(case,arm,nm,prior,scoped,d,cap);save(case+'_'+arm,z);r[arm]=rec(z)
        s['transfer'][case]=r
    h=measure('contrast',PROTOCOL['heldout_contrasts'],[PROTOCOL['work_cap']],prior,scoped)
    save('contrast_preferences',h)
    s['contrast']=dict(cost=h['cost'],strict_pairs=len(h['labels']),ties=len(h['ties']),
        V168=list(A.empirical(dname,h['labels'])),candidate=list(A.empirical(n,h['labels'])),uniform=list(A.empirical(u,h['labels'])),
        candidate_support=A.split_support(n,h['labels']))
    d=diag(n,m);save('relabeling',d);s['relabeling']={k:v for k,v in d.items() if k!='trials'}
    save('summary',s);print('COMPLETE',s['contrast'],s['relabeling'],flush=True)
if __name__=='__main__':main()
