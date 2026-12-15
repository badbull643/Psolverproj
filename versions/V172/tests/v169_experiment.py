"""Frozen V169 comparison: decision-targeted acquisition vs band control.
Two fixed V168 names; no training/refit, no deployment of rejected candidate.
"""
import itertools,json,random,time
from pathlib import Path
from collections import Counter
from psolve import (decision_relevance as I,trajectory_preferences as A,
    outcome_learning as O,preference_learning as L,scoped_preferences as S,
    costed_bounds as C,recursive_bounds as D,bound_composition as B,task_population as Q)
from v163_experiment import Runtime
from v168_experiment import Measure,read,names as previous_names,budget,check,cost_of,rec,run as live, data as olddata
ROOT=Path('runs/v169_development')
PROTOCOL=dict(acquisition=['fresh169a','fresh169b','fresh169c','fresh169d','fresh169e','fresh169f'],
    transfer=['grid7','random161','fresh169g','fresh169h','fresh169i','fresh169j'],
    work_cap=192000,slots=18,max_menus=64,arms=['uniform','candidate','V166','V163','extra_target','extra_band'],
    new_cases={
        'fresh169a':(1691,36,.075,.014),'fresh169b':(1692,42,.055,.011),
        'fresh169c':(1693,48,.10,.008),'fresh169d':(1694,50,.13,.008),
        'fresh169e':(1695,38,.045,.006),'fresh169f':(1696,44,.09,.018),
        'fresh169g':(1697,40,.07,.010),'fresh169h':(1698,46,.11,.014),
        'fresh169i':(1699,52,.075,.008),'fresh169j':(1700,35,.06,.016)},
    continuation='V163 fixed deterministic prefix and suffix, same horizon; full fingerprint verified restart',
    sampling='both independent full surveys all nontrivial root menus (cap 64). Target first different semantic set AND dispatch per quarter; band first nontrivial per quarter, same requested pair if disagreement; otherwise shared dispatch plus lowest other offered ID. Round-robin by case over per-case band-ordered plans.',
    budget='each baseline or fork consumes a full cap slot before execution; 18 slots per design, reserve whole query, skip if cannot fund, no partial contrast; actual paid <= allocated. Survey all 6 before any counterfactual.',
    stopping='>=4 strict direct comparisons including >=2 distinct strict cases with observed both guard branches in surveys; no direction requirement; else exhausted slots or plans. All unpurchased plans recorded.',
    deployment='no refit, no promotion; V168 rejected candidate diagnostic. Report original validation gate on each queried-pair label set (no weakening), observed crossing != strict crossing.',
    direct='split target and band actual allocated slots *192000 independently over six transfer cases, add 192000 base, quotient/remainder; V166 direct cap controls; all costs and external replay separate. Independent test/live diagnostics done regardless of acquisition result.',
    limitation='fixed V163 suffix local outcomes, no expected value calibration or full solver causal guarantee. All old cases exposed; new seeded synthetic development cases. No G2/blind.')
def save(k,z):
    ROOT.mkdir(parents=True,exist_ok=True);(ROOT/(k+'.json')).write_text(json.dumps(z,indent=1,sort_keys=True)+'\n')
def names():
    n=previous_names()
    for p in ('candidate','uniform'):n[p]=read(f'runs/v168_development/{p}_policy.json')
    assert read('runs/v168_development/frozen_policy.json')==n['uniform']
    return n
def data(case):
    if case not in PROTOCOL['new_cases']:return olddata(case)
    seed,n,p,q=PROTOCOL['new_cases'][case];rng=random.Random(seed);g=tuple(range(n))
    es=B.normalized(n,(sum(1<<i for i in vs) for arity,prob in [(2,p),(3,q)] for vs in itertools.combinations(g,arity) if rng.random()<prob))
    return g,es,None,None,0.0

class Survey(Measure):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw);self.omitted=0
    def decide(self,rows,context):
        if self.intervention is not None:return super().decide(rows,context)
        rows=L.validated_rows(rows,4,(2,))
        relevant=context.get('kind')=='joint_evidence' and len(rows)>1
        take=relevant and len(self.checkpoints)<PROTOCOL['max_menus']
        if relevant and not take:self.omitted+=1
        f=self.frame(rows,context) if take else None
        i=L.Controller.decide(self,rows,context)
        if f is not None:self.checkpoints.append(dict(f,chosen=i))
        return i

def survey(case,prior,intervention=None):
    d=data(case);cap=PROTOCOL['work_cap'];rt=Runtime();b=budget(cap);cst=C.Cost(cap)
    binding=Q.digest((d[0],d[1],tuple(sorted(vars(b).items())),cap,prior['name']))
    c=Survey(rt,prior,binding,b,cst,intervention=intervention)
    t=time.monotonic();cert=D.drain(c.optimize(d[0],d[1],b.search_nodes));sec=time.monotonic()-t
    v,vs=check('root',d,cert)
    assert 0<=c.paid()<=cap and not c.reserve
    for x in c.decisions:assert rt.pop.records[x['task']].status=='done'
    if intervention is not None:assert c.intervened is not None
    z=dict(case=case,arm='survey' if intervention is None else 'fork',cap=cap,search_cap=b.search_nodes,policy=prior['name'],case_binding=binding,verified=v,
        paid=c.paid(),nodes=c.usage['search_nodes'],seconds=sec,verify_seconds=vs,external_replay_proxy=C.metrics({},v['replay']),
        stats=c.stats(),certificate=cert,checkpoints=c.checkpoints,intervened=c.intervened,omitted=c.omitted,
        fingerprint_bytes=c.fingerprint_bytes,fingerprint_seconds=c.fingerprint_seconds,
        decisions=len(c.decisions),term_tasks=sum(r.spec[Q.KIND]=='term' for r in rt.pop.records.values()),
        population_work=rt.pop.work,population_cpu_ns=rt.pop.cpu)
    print('SURVEY',case,z['arm'],v['lower'],v['upper'],z['paid'],'menus',len(c.checkpoints),'forced',None if c.intervened is None else c.intervened['chosen'],flush=True)
    return z

def acquire(mode,ns):
    cap=PROTOCOL['work_cap'];prior=ns['V163'];n=ns['candidate'];u=ns['uniform'];cases=PROTOCOL['acquisition']
    runs=[];groups=[];labels=[];ties=[];cross=[];records=[];slots=0;started=time.monotonic()
    for case in cases:
        assert slots<PROTOCOL['slots'];slots+=1
        base=survey(case,prior);path=f'{mode}_{case}_base';save(path,base);runs.append(base)
        rt=Runtime();t=time.monotonic();qs=[I.inspect(rt,n,u,prior,f) for f in base['checkpoints']]
        selected=I.select(rt,qs,mode);branches=sorted({q['candidate']['branch'] for q in qs})
        if branches==['left','right']:cross.append(case)
        by={q['index']:q for q in qs};frames={f['index']:f for f in base['checkpoints']}
        plans=[dict(z,**I.request(frames[z['index']],by[z['index']],mode)) for z in selected]
        groups.append(dict(case=case,base=path,inspections=qs,plans=plans,branches=branches,
            meta_seconds=time.monotonic()-t,meta_transitions=rt.pop.tick,meta_work=rt.pop.work,meta_events=rt.pop.events))
    # Round robin in case order, each group sorted by budget band.
    queue=[(g,j) for j in range(4) for g in groups if j<len(g['plans'])]
    print('DESIGN',mode,'survey menus',sum(len(g['inspections']) for g in groups),'cross',cross,
          'disagreements',sum(q['disagreement'] for g in groups for q in g['inspections']),'plans',len(queue),flush=True)
    stop='plans_exhausted'
    for pos,(g,j) in enumerate(queue):
        p=g['plans'][j];case=g['case'];base=runs[cases.index(case)]
        f=next(f for f in base['checkpoints'] if f['index']==p['index'])
        if I.enough(records,cross):
            stop='sufficient_strict_direct_evidence';break
        if slots+len(p['forks'])>PROTOCOL['slots']:
            p['status']='unfunded';continue
        slots+=len(p['forks']);alternatives=[];paths=[]
        for i in p['forks']:
            z=survey(case,prior,dict(f,forced=i));path=f'{mode}_{case}_fork_{f["index"]}_{i}'
            save(path,z);runs.append(z);alternatives.append(z);paths.append(path)
        ls,ts=O.labels(f,base,alternatives);ls=A.attach(ls,f,case,cap)
        wanted=set(p['pair']);strict=[q for q in ls if {q['winner'][0],q['loser'][0]}==wanted]
        tied=[q for q in ts if set(q['actions'])==wanted];assert len(strict)+len(tied)==1
        byid={f['chosen']:base};byid.update({z['intervened']['chosen']:z for z in alternatives})
        outcomes=[list(O.result_cost(byid[i],f['prefix_paid'])) for i in p['pair']]
        winner=('candidate' if outcomes[0]<outcomes[1] else 'uniform' if outcomes[1]<outcomes[0] else 'tie') if p['direct'] else 'not_direct'
        r=dict(case=case,index=f['index'],band=f['band'],direct=p['direct'],strict=bool(strict),winner=winner,
            pair=p['pair'],outcomes=outcomes,paths=paths,labels=strict,ties=tied,all_labels=ls,all_ties=ts)
        p['status']='bought';records.append(r);labels+=strict;ties+=tied
    if any('status' not in p for g in groups for p in g['plans']):
        for g in groups:
            for p in g['plans']:p.setdefault('status','stopped')
    if stop!='sufficient_strict_direct_evidence' and any(p['status']=='unfunded' for g in groups for p in g['plans']):stop='budget_exhausted'
    if I.enough(records,cross):stop='sufficient_strict_direct_evidence'
    assert slots==len(runs)<=PROTOCOL['slots']
    cost=cost_of(runs);assert cost['entire_restart_proxy']<=slots*cap
    gate=A.validation_gate(n,u,labels)
    out=dict(mode=mode,groups=groups,records=records,labels=labels,ties=ties,cost=cost,slots=slots,
        allocated=slots*cap,limit=PROTOCOL['slots']*cap,stop=stop,observed_crossing=cross,observed_menus=sum(len(g['inspections']) for g in groups),
        disagreement_menus=sum(q['disagreement'] for g in groups for q in g['inspections']),
        direct_comparisons=sum(r['direct'] for r in records),direct_strict=sum(r['direct'] and r['strict'] for r in records),
        direct_winners=dict(Counter(r['winner'] for r in records if r['direct'])),validation_gate=gate,wall_seconds=time.monotonic()-started,
        meta_transitions=sum(g['meta_transitions'] for g in groups),meta_seconds=sum(g['meta_seconds'] for g in groups))
    save(mode+'_acquisition',out);return out

def main():
    save('protocol',PROTOCOL);ns=names()
    for p in ('candidate','uniform'):save(p+'_policy',ns[p])
    a=acquire('target',ns);b=acquire('band',ns)
    # Same names as V168, no fit or promotion. Live comparison independent
    # of acquisition status, with design-specific equal allocation controls.
    summary=dict(acquisition={mode:{k:v for k,v in x.items() if k not in ('groups','records','labels','ties')} for mode,x in [('target',a),('band',b)]},transfer={})
    cases=PROTOCOL['transfer'];base=PROTOCOL['work_cap']
    allocations={k:divmod(z['allocated'],len(cases)) for k,z in [('extra_target',a),('extra_band',b)]}
    for j,case in enumerate(cases):
        r={};d=data(case)
        for arm in PROTOCOL['arms']:
            actual='extra_budget_V166' if arm in allocations else arm
            name=ns['V166'] if arm in allocations else ns[arm]
            q,rem=allocations.get(arm,(0,0));cap=base+q+(j<rem)
            z=live(case,actual,name,ns['V163'],ns['V166'],d,cap);z['arm']=arm;save(case+'_'+arm,z);r[arm]=rec(z)
        summary['transfer'][case]=r
    save('summary',summary);print('COMPLETE',summary['acquisition'],flush=True)
if __name__=='__main__':main()
