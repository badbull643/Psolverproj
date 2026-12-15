"""V166: frozen empirical scope experiment. No new mathematical workers."""
import itertools,json,random,time
from pathlib import Path
from collections import Counter
from psolve import (scoped_preferences as S,typed_preferences as N,outcome_learning as O,preference_learning as L,
    evidence_allocation as E,costed_bounds as C,recursive_bounds as D,bound_composition as B,task_population as Q,
    terms as T,reasoning as R)
from v163_experiment import Runtime,grid,cap
from v165_experiment import input_data,PROTOCOL as P165

ROOT=Path('runs/v166_development')
PROTOCOL=dict(root_training='exact V164 strict labels',new_training=['source_cap2','source_grid3','local_random160','local_random161','local_hyper164'],
    capture=2,alternatives=3,support_min=S.MIN_STATES,
    transfer=['grid7','cap3','coupled35','random161','random162','hyper164','mixed165','mixed166',
              'source_grid4','source_cap3','local_random162','local_mixed165','local_mixed166'],
    arms=['V166','V166_unguarded','V165','V163'],
    work_cap=P165['work_cap'],search_cap=P165['search_cap'],local_limit=P165['local_limit'],quantum=P165['quantum'],candidate_cap=P165['candidate_cap'],
    new_case=dict(seed=166,vertices=46,pair_probability=.075,triple_probability=.018),
    scope='context kind and unordered pair of nominal operation roles; >=2 distinct strict outcome checkpoint signatures; no quantified reliability claim',
    objective='root checked interval width; source/local checked upper (trivial n on defer), then whole continuation proxy',
    dispatch='supported strict edges under one learned key per context; nondominated survivors; explicit V163 fallback restricted to survivors, even if tied; unguarded ablation enables all role pairs in learned context, same fallback',
    note='All old cases exposed; new mixed166 generated after freeze. Reuse root labels, new source/local interventions on separate tasks; prior V163 fixed suffix. No blind/G2 claim.')
def read(path):return json.loads(Path(path).read_text())
def save(k,z):
    ROOT.mkdir(parents=True,exist_ok=True);(ROOT/(k+'.json')).write_text(json.dumps(z,indent=1,sort_keys=True)+'\n')
def names():return {v:read(f'runs/{v.lower()}_development/frozen_policy.json') for v in ['V163','V165']}
def spec(label):
    if label.startswith('source_'):
        k=label[7:];t,n=(cap(),int(k[3:])) if k.startswith('cap') else (grid(),int(k[4:]))
        p={'N':n};return 'source',(t,p,B.source_ground(t,p))
    mode='local' if label.startswith('local_') else 'root';k=label[6:] if mode=='local' else label
    if k=='mixed166':
        f=PROTOCOL['new_case'];rng=random.Random(f['seed']);g=tuple(range(f['vertices']))
        es=B.normalized(len(g),(sum(1<<i for i in v) for a,p in [(2,f['pair_probability']),(3,f['triple_probability'])] for v in itertools.combinations(g,a) if rng.random()<p))
        return mode,(g,es,None,None,0.0)
    return mode,input_data(k)
def budget():return D.Budget(search_nodes=PROTOCOL['search_cap'],local_limit=PROTOCOL['local_limit'],
    candidate_cap=PROTOCOL['candidate_cap'],quantum=PROTOCOL['quantum'])

class Measure(O.InterventionController):
    def __init__(self,*a,scope,**kw):self.scope=scope;super().__init__(*a,**kw)
    def decide(self,rows,context):
        if self.intervention is not None:
            return super().decide(rows,context)
        rows=L.validated_rows(rows,4,(2,))
        cap=context.get('kind')==self.scope and len(rows)>1 and len(self.checkpoints)<self.capture
        q=self.frame(rows,context) if cap else None
        i=L.Controller.decide(self,rows,context)
        if q is not None:self.checkpoints.append(dict(q,chosen=i))
        return i

def binding(mode,data,name):
    if mode=='source':
        t,p,g=data;identity=(R.encode(t),tuple(sorted(p.items())),g)
    else:identity=data[:2]
    return Q.digest((mode,identity,tuple(sorted(vars(budget()).items())),PROTOCOL['work_cap'],name['name']))
def check(mode,data,cert):
    start=time.monotonic()
    if mode=='root':
        g,es,origin,_,_=data;v=E.verify(len(g),es,cert)
        if origin:
            t,p=origin;w=frozenset(x for i,x in enumerate(g) if cert['witness']['mask']>>i&1)
            assert T.fast(t.args[-1])(dict(p,**{t.args[0].args[0]:w}))
        v['certificate']=True
    else:
        g=data[2] if mode=='source' else data[0];vr=D.Verifier();n=len(g)
        if mode=='source':
            t,p,_=data;upper=vr.verify_source(t,p,cert).root_upper if cert else n
        else:
            if cert:
                p=cert['nodes'][cert['root']];assert p['size']==n and p['edges']==list(data[1])
                upper=vr.check(cert['root'],cert['nodes'])
            else:upper=n
        assert 0<=upper<=n
        # 0 is only a bookkeeping reference for upper-bound objective, not an
        # acquired incumbent or a lower-bound search result. n if no proof
        # is the cardinality bound of the supplied ground set.
        v=dict(lower=0,upper=upper,certificate=cert is not None,replay=dict(vr.usage))
    return v,time.monotonic()-start

def run(label,arm,name,prior,data,capture=0,intervention=None,measuring=False):
    mode,d=data;rt=Runtime();b=budget();cost=C.Cost(PROTOCOL['work_cap']);bind=binding(mode,d,name)
    if measuring:
        scope={'root':'joint_evidence','local':'conflict','source':'source_probe'}[mode]
        c=Measure(rt,name,bind,b,cost,scope=scope,capture=capture,intervention=intervention)
    elif arm in ('V166','V166_unguarded'):
        c=S.Controller(rt,name,prior,b,cost,guard=arm=='V166')
    else:c=(N.Controller if arm=='V165' else L.Controller)(rt,name,b,cost)
    start=time.monotonic()
    if mode=='root':cert=D.drain(c.optimize(d[0],d[1],PROTOCOL['search_cap']))
    elif mode=='source':cert=D.drain(c.source(d[0],d[1]))
    else:
        job=D.drain(c.solve(d[0],d[1],PROTOCOL['local_limit']))
        cert=dict(root=job[1],nodes=c.nodes) if job else None
    sec=time.monotonic()-start;v,vs=check(mode,d,cert)
    if intervention is not None and c.intervened is None:raise ValueError('missing intervention')
    assert 0<=c.paid()<=PROTOCOL['work_cap'] and not c.reserve
    assert all(rt.pop.records[x['task']].status=='done' for x in c.decisions)
    checkpts=getattr(c,'checkpoints',[]);forced=getattr(c,'intervened',None)
    z=dict(label=label,arm=arm,mode=mode,policy=name['name'],case_binding=bind,verified=v,paid=c.paid(),
        nodes=c.usage['search_nodes'],seconds=sec,verify_seconds=vs,external_replay_proxy=C.metrics({},v['replay']),
        stats=c.stats(),certificate=cert,checkpoints=checkpts,intervened=forced,
        fingerprint_bytes=getattr(c,'fingerprint_bytes',0),fingerprint_seconds=getattr(c,'fingerprint_seconds',0),
        decision_contexts=dict(Counter(x['context']['kind'] for x in c.decisions)),decisions=len(c.decisions),
        unsupported_pairs=sum(len(x.get('unsupported',[])) for x in c.decisions),
        unsupported_menus=sum(bool(x.get('unsupported')) for x in c.decisions),
        fallback=sum(x.get('fallback_task') is not None for x in c.decisions),
        term_tasks=sum(r.spec[Q.KIND]=='term' for r in rt.pop.records.values()),population_work=rt.pop.work,population_cpu_ns=rt.pop.cpu)
    print(label,arm,('forced '+str(forced['chosen']) if forced else ''),v['lower'],v['upper'],'certificate',v['certificate'],'paid',z['paid'],'choices',z['decisions'],'unsupported',z['unsupported_menus'],'fallback',z['fallback'],flush=True)
    return z
def train(prior):
    m=read('runs/v164_development/measured_preferences.json')
    labels=[S.annotate(d,'joint_evidence') for d in m['labels']];groups={};runs=[];ties=[]
    for label in PROTOCOL['new_training']:
        data=spec(label);base=run(label,'measure',prior,prior,data,capture=PROTOCOL['capture'],measuring=True)
        save(label+'_baseline',base);runs.append(base);gs=[]
        for q in base['checkpoints']:
            alts=[];paths=[]
            for i in sorted(r[0] for r in q['rows'] if r[0]!=q['chosen'])[:PROTOCOL['alternatives']]:
                z=run(label,'measure',prior,prior,data,intervention=dict(q,forced=i),measuring=True)
                path=label+'_fork_'+str(q['index'])+'_'+str(i);save(path,z);paths.append(path);alts.append(z);runs.append(z)
            ls,ts=O.labels(q,base,alts);ls=[S.annotate(x,q['context']['kind']) for x in ls]
            labels.extend(ls);ties.extend(ts);gs.append(dict(checkpoint=q,alternatives=paths,labels=ls,ties=ts))
        groups[label]=gs
    charge=dict(runs=len(runs),interventions=sum(z['intervened'] is not None for z in runs),
        entire_restart_proxy=sum(z['paid'] for z in runs),external_replay_proxy=sum(z['external_replay_proxy'] for z in runs),
        duplicated_prefix_proxy=sum(z['intervened']['prefix_paid'] for z in runs if z['intervened'] is not None),
        run_seconds=sum(z['seconds'] for z in runs),verify_seconds=sum(z['verify_seconds'] for z in runs),
        fingerprint_bytes=sum(z['fingerprint_bytes'] for z in runs),fingerprint_seconds=sum(z['fingerprint_seconds'] for z in runs))
    return dict(labels=labels,new_ties=ties,groups=groups,new_cost=charge,reused_cost=m['acquisition_cost'],
        reused_labels=len(m['labels']),reused_ties=len(m['ties']))
def record(z):
    return {k:z[k] for k in ('mode','verified','paid','nodes','seconds','verify_seconds','external_replay_proxy','decision_contexts','decisions','unsupported_pairs','unsupported_menus','fallback','term_tasks','population_work')}
def diagnostic(name,data):
    # Metamorphic test acts on *typed* offers; preserve original roles when
    # recoding dispatch tokens, including sentinel values. No new training.
    menus=[]
    for label,gs in data['groups'].items():
        for j,g in enumerate(gs):menus.append((label+'_'+str(j),g['checkpoint']['context'],g['checkpoint']['rows']))
    old=read('runs/v164_development/measured_preferences.json')
    for label,z in old['training'].items():
        for j,g in enumerate(z['groups']):menus.append((label+'_'+str(j),g['checkpoint']['context'],g['checkpoint']['rows']))
    menus.append(('unsupported_control',{'kind':'joint_evidence'},[[-1,1,1,8],[-2,2,1,8],[0,3,1,7],[1,3,1,7]]))
    rt=Runtime();tr=[]
    for label,ctx,rows in menus:
        rr=S.offers(rows,ctx);_,best,missing=S.evaluate(rt,name,ctx['kind'],rr)
        ids=[r[0] for r in rr];maps=[]
        for i,j in itertools.combinations(range(len(ids)),2):
            vs=ids[:];vs[i],vs[j]=vs[j],vs[i];maps.append(vs)
        maps.append([1000+97*i for i in range(len(ids))])
        for vs in maps:
            mp=dict(zip(ids,vs));inv={v:k for k,v in mp.items()}
            new=[(mp[r[0]],*r[1:]) for r in rr];task,b,u=S.evaluate(rt,name,ctx['kind'],new)
            assert sorted(best)==sorted(inv[x] for x in b)
            assert sorted(missing)==sorted((inv[a],inv[b],c,d) for a,b,c,d in u)
            tr.append(dict(label=label,context=ctx,typed_rows=rr,renamed=new,mapping=list(zip(ids,vs)),
                task=task,preferred=sorted(best),mapped=sorted(inv[x] for x in b),missing=missing,renamed_missing=u))
    return dict(trials=tr,tests=len(tr),failures=0,term_transitions=rt.pop.tick,term_work=rt.pop.work)
def main():
    save('protocol',PROTOCOL);ns=names();prior=ns['V163'];m=train(prior);save('measured_preferences',m)
    rt=Runtime();t=time.monotonic();a=S.learn(rt,m['labels']);a['seconds']=time.monotonic()-t
    a['task_transitions']=rt.pop.tick;a['task_events']=rt.pop.events;a['population_work']=rt.pop.work
    save('acquisition',a);new=a['name'];save('frozen_policy',new)
    summary=dict(new_cost=m['new_cost'],reused_cost=m['reused_cost'],reused_labels=m['reused_labels'],new_labels=len(m['labels'])-m['reused_labels'],
        new_ties=len(m['new_ties']),scopes={k:dict(strict_pairs=z['strict_pairs'],distinct_states=z['distinct_states'],support=z['support'],
            acquisition={x:y for x,y in z['acquisition'].items() if x not in ('grammar_audit','component_evidence')}) for k,z in a['scopes'].items()},
        acquisition_seconds=a['seconds'],acquisition_transitions=a['task_transitions'],transfer={})
    print('ACQUIRED',S.read_name(new),'secs',round(a['seconds'],3),flush=True)
    for label in PROTOCOL['transfer']:
        data=spec(label);ss={}
        for arm in PROTOCOL['arms']:
            z=run(label,arm,new if arm.startswith('V166') else ns[arm],prior,data);save(label+'_'+arm,z);ss[arm]=record(z)
        summary['transfer'][label]=ss
    d=diagnostic(new,m);save('relabeling',d);summary['relabeling']={k:v for k,v in d.items() if k!='trials'}
    save('summary',summary);print('COMPLETE',summary['relabeling'],flush=True)
if __name__=='__main__':main()
