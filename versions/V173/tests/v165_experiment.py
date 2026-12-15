"""Frozen V165 experiment. Reuse V164 measured outcomes, not their fitted key.
The comparison arms are rerun with the same inherited per-problem budget.
"""
import itertools,json,random,time
from pathlib import Path
from collections import Counter
from psolve import (typed_preferences as N,outcome_learning as O,preference_learning as L,
    evidence_allocation as E,costed_bounds as C,recursive_bounds as D,bound_composition as B,
    task_population as Q,terms as T,reasoning as R)
from v163_experiment import Runtime,cap,PROTOCOL as PRIOR
from v164_experiment import input_case,PROTOCOL as P164

ROOT=Path('runs/v165_development')
PROTOCOL=dict(roles=N.ROLES,positive=N.POSITIVE,train='exact V164 measured_preferences.json (reuse, no reacquisition)',
    transfer=P164['transfer']+['mixed165'],arms=['V165','V163','V164'],
    work_cap=P164['work_cap'],search_cap=P164['search_cap'],local_limit=P164['local_limit'],
    quantum=P164['quantum'],candidate_cap=P164['candidate_cap'],
    objective='lexicographic gap loss, equal-gap work loss, failed strict comparisons (ties charged in full), tied comparisons, syntax size, indices',
    relabels='every transposition on six V164 checkpoint menus, actual source-cap2 menu and synthetic identical-feature menu; plus one disjoint bijection and order reversal per menu',
    new_case=dict(seed=165,vertices=42,pair_probability=.07,triple_probability=.018),
    note='Exposed experiments plus deterministic mixed-arity control generated after freeze; not blind. Single dispatch tie=min ID outside invariant preference. Training labels are conditional on V163 suffix and horizon.')
def read(path):return json.loads(Path(path).read_text())
def save(k,z):
    ROOT.mkdir(parents=True,exist_ok=True);(ROOT/(k+'.json')).write_text(json.dumps(z,indent=1,sort_keys=True)+'\n')
def input_data(label):
    if label!='mixed165':return input_case(label)
    f=PROTOCOL['new_case'];rng=random.Random(f['seed']);g=tuple(range(f['vertices']))
    es=B.normalized(len(g),(sum(1<<i for i in vs) for arity,p in [(2,f['pair_probability']),(3,f['triple_probability'])] for vs in itertools.combinations(g,arity) if rng.random()<p))
    return g,es,None,None,0.0
def get_names():
    return {v:read(f'runs/{v.lower()}_development/frozen_policy.json') for v in ['V163','V164']}
def controller(rt,arm,name):
    budget=D.Budget(search_nodes=PROTOCOL['search_cap'],local_limit=PROTOCOL['local_limit'],
                    candidate_cap=PROTOCOL['candidate_cap'],quantum=PROTOCOL['quantum'])
    return (N.Controller if arm=='V165' else L.Controller)(rt,name,budget,C.Cost(PROTOCOL['work_cap']))
def run_arm(label,arm,name,data=None):
    rt=Runtime();c=controller(rt,arm,name);t=time.monotonic()
    if label=='source_cap2':
        cert=D.drain(c.source(cap(),{'N':2}));sec=time.monotonic()-t;t=time.monotonic()
        v={'upper':D.Verifier().verify_source(cap(),{'N':2},cert).root_upper if cert else None}
    else:
        g,es,origin,_,_=data;cert=D.drain(c.optimize(g,es,PROTOCOL['search_cap']));sec=time.monotonic()-t;t=time.monotonic()
        v=E.verify(len(g),es,cert)
        if origin:
            x,p=origin;w=frozenset(k for i,k in enumerate(g) if cert['witness']['mask']>>i&1)
            assert T.fast(x.args[-1])(dict(p,**{x.args[0].args[0]:w}))
    vsec=time.monotonic()-t
    assert 0<=c.paid()<=PROTOCOL['work_cap'] and not c.reserve
    assert all(rt.pop.records[d['task']].status=='done' for d in c.decisions)
    z=dict(label=label,arm=arm,policy=name['name'],verified=v,paid=c.paid(),nodes=c.usage['search_nodes'],
        seconds=sec,verify_seconds=vsec,external_replay_proxy=C.metrics({},v['replay']) if 'replay' in v else None,
        decision_contexts=dict(Counter(d['context']['kind'] for d in c.decisions)),stats=c.stats(),certificate=cert,
        term_tasks=sum(r.spec[Q.KIND]=='term' for r in rt.pop.records.values()),population_work=rt.pop.work,population_cpu_ns=rt.pop.cpu,
        tie_decisions=sum(d.get('tie',False) for d in c.decisions),decisions=len(c.decisions))
    save(label+'_'+arm,z);print(label,arm,v.get('lower'),v['upper'],'paid',z['paid'],'decisions',z['decisions'],'ties',z['tie_decisions'],'secs',round(sec,3),flush=True)
    return z
def relabel_diagnostic(names,measured,source_rows):
    menus=[(f'{label}_{j}',g['checkpoint']['rows']) for label,s in measured['training'].items() for j,g in enumerate(s['groups'])]
    menus += [('source_cap2',source_rows),('indistinguishable',[[4,5,7,9],[1,5,7,9]])]
    out=[];rt=Runtime();start=time.monotonic()
    ks={v:L.read_name(names[v])[2] for v in ['V163','V164']}
    for label,rows in menus:
        ids=[r[0] for r in rows];_,best=N.choose(rt,names['V165'],rows)
        old={v:min(rows,key=lambda r:L.key_for(k,r))[0] for v,k in ks.items()}
        maps=[]
        for i,j in itertools.combinations(range(len(ids)),2):
            vs=ids[:];vs[i],vs[j]=vs[j],vs[i];maps.append(vs)
        maps.append([10000+31*i for i in range(len(ids))]);maps.append(ids[:])
        for j,vs in enumerate(maps):
            m=dict(zip(ids,vs));inv={v:k for k,v in m.items()}
            rr=[(m[r[0]],*r[1:]) for r in rows]
            if j==len(maps)-1:rr.reverse()
            tid,b=N.choose(rt,names['V165'],rr)
            mapped=sorted(inv[i] for i in b)
            if mapped!=sorted(best):raise AssertionError('typed minimizer changed')
            old_mapped={v:inv[min(rr,key=lambda r:L.key_for(k,r))[0]] for v,k in ks.items()}
            out.append(dict(menu=label,rows=rows,renamed=rr,mapping=list(zip(ids,vs)),order_reversed=j==len(maps)-1,
                 task=tid,best=sorted(best),mapped_best=mapped,baseline_choices=old,mapped_choices=old_mapped,
                 typed_dispatch=min(best),mapped_typed_dispatch=inv[min(b)]))
    return dict(trials=out,tests=len(out),semantic_failures=sum(x['best']!=x['mapped_best'] for x in out),
        single_dispatch_changes=sum(x['typed_dispatch']!=x['mapped_typed_dispatch'] for x in out),
        prior_dispatch_changes={v:sum(x['baseline_choices'][v]!=x['mapped_choices'][v] for x in out) for v in ks},
        term_transitions=rt.pop.tick,term_work=rt.pop.work,seconds=time.monotonic()-start)
def main():
    save('protocol',PROTOCOL);m=read('runs/v164_development/measured_preferences.json');names=get_names()
    rt=Runtime();start=time.monotonic();a=N.learn(rt,m['labels'])
    a['seconds']=time.monotonic()-start;a['task_transitions']=rt.pop.tick;a['task_events']=rt.pop.events;a['population_work']=rt.pop.work;save('acquisition',a)
    name=a['name'];assert name;names['V165']=name;save('frozen_policy',name)
    pairs=O.validate_labels(m['labels'])
    s=dict(reused_acquisition=m['acquisition_cost'],source_pairs=len(pairs),excluded_outcome_ties=len(m['ties']),
        acquisition={k:v for k,v in a.items() if k not in ('grammar_audit','component_evidence','task_events')},
        empirical_loss={v:O.loss(L.read_name(n)[2],pairs) for v,n in names.items() if v!='V165'},
        V165_conservative_loss=a['score'][:4],transfer={})
    print('ACQUIRED',N.read_name(name),'score',a['score'],'missing',a['missing_information'],'secs',round(a['seconds'],3),flush=True)
    for label in PROTOCOL['transfer']:
        data=None if label=='source_cap2' else input_data(label)
        z={v:run_arm(label,v,names[v],data) for v in PROTOCOL['arms']}
        s['transfer'][label]={v:{k:x[k] for k in ('verified','paid','nodes','seconds','verify_seconds','external_replay_proxy','decisions','tie_decisions','term_tasks','population_work')} for v,x in z.items()}
        s['transfer'][label]['projection_seconds']=0 if data is None else data[-1]
        if label=='source_cap2':source_rows=z['V164']['stats']['decisions'][0]['rows']
    d=relabel_diagnostic(names,m,source_rows);save('relabeling',d);s['relabeling']={k:v for k,v in d.items() if k!='trials'}
    # Counterexample from indistinguishable supplied semantics, NOT a measured
    # additional training label or a real conflicting solver outcome.
    neg=O.validate_labels([dict(winner=[4,5,7,9],loser=[1,5,7,9],winner_outcome=[0,2],loser_outcome=[1,1],gap_loss=1,work_loss=0)])
    s['negative_control']=N.missing_information(neg)
    save('summary',s);print('COMPLETE',s['relabeling'],flush=True)
if __name__=='__main__':main()
