"""Prospective V173 matrix: incremental obligations, gate ablations and negatives."""
import itertools,json,random,time,math
from pathlib import Path
from collections import Counter
from functools import lru_cache
from psolve import (incremental_conditional as I,conditional_decomposition as X,proof_obligations as O,
                    bound_composition as B,recursive_bounds as D,costed_bounds as C,task_population as Q)
from v163_experiment import Runtime
from v168_experiment import names
from v172_experiment import budget
from v171_experiment import block

ROOT=Path('runs/v173_development')
PROTOCOL=dict(sizes=[48,84,120],families=['width1_repeat','width2_heterogeneous','width3_permuted','width3_heterogeneous','width4_repeat','random_connected'],
 caps=[64000,192000,576000],seeds=[17301,17302],second_seed_cap=192000,
 arms=['V172','V173'],older_control='V171 at middle cap',ablations='V173_full and V173_always first seed middle cap four <=3 planted families',
 solver_limits=dict(max_local=128,table_entries=131072,separator_width=X.WIDTH,permutation_cap=X.PERMUTATION_CAP,
    split_candidates=I.SPLIT_CANDIDATES,meta_planning='min(cap//2,80000)',fallback_hold='quarter post-check work if all uncertain tables unaffordable'),
 generator='fresh balanced connected blocks <=12, width1 repeated/width2 heterogeneous/width3 repeated globally permuted/width3 heterogeneous/width4 repeated; pair+triple attachment per separator per block, full separator conflict when width>1; random connected cycle plus pair/triple density; no hints; width4 negative control is planted, not certified minimum width',
 fairness='same caps and inherited workers; V172 charges original conditional discovery, V173 new planning/check/scheduler and table witness recovery charged, inherited metadata and local heuristic costs unchanged; CPU and wall observed not equal hard CPU limits; compare middle/high budgets',
 audit='all certificates independently checked; V173 initial witnesses, packs, exact acquisition menus and monotone intervals replayed; 36 first-seed middle-cap V172/V173 reruns and scoped tests',
 limitations='36 distinct synthetic graphs, 2 seeds middle cap and first at other caps; repeated horizons not independent, no fit or promotion, no hard CPU budget, blind/G2/historical verifier outside scope')
def save(k,z):
    ROOT.mkdir(parents=True,exist_ok=True);(ROOT/(k+'.json')).write_text(json.dumps(z,indent=1,sort_keys=True)+'\n')
def label(f,n,r,cap,arm):return f'{f}_{n}_{r}_{cap}_{arm}'
@lru_cache(None)
def data(f,n,r):
    rng=random.Random(PROTOCOL['seeds'][r]+1009*n+100003*PROTOCOL['families'].index(f));g=tuple(range(n))
    if f=='random_connected':
        es=[(1<<i)|(1<<((i+1)%n)) for i in g]
        es += [sum(1<<i for i in vs) for a,p in [(2,5/(n-1)),(3,4/math.comb(n-1,2))] for vs in itertools.combinations(g,a) if rng.random()<p]
    else:
        w=int(f[5]);m=math.ceil((n-w)/12);q,extra=divmod(n-w,m);sizes=[q+(j<extra) for j in range(m)]
        groups=[[] for _ in sizes];i=0
        for k in range(max(sizes)):
            for j,s in enumerate(sizes):
                if k<s:groups[j].append(i);i+=1
        sep=list(range(i,n));assert len(sep)==w
        patterns={};es=[]
        for j,vs in enumerate(groups):
            k=len(vs);key=(k,j if 'heterogeneous' in f else 0)
            if key not in patterns:
                pat=block(rng,k);attach=[tuple(rng.sample(range(k),3)) for _ in range(w)]
                patterns[key]=(pat,attach)
            pat,attach=patterns[key]
            es.extend(sum(1<<vs[h] for h in range(k) if e>>h&1) for e in pat)
            for a,(u,v,t) in zip(sep,attach):
                es.extend([(1<<a)|(1<<vs[u]),(1<<a)|(1<<vs[v])|(1<<vs[t])])
        if w>1:es.append(sum(1<<i for i in sep))
        if f=='width3_permuted':
            p=rng.sample(list(g),n);es=[sum(1<<p[i] for i in X.indices(e)) for e in es]
    return g,B.normalized(n,es)
def cases():
    for cap in PROTOCOL['caps']:
        for n in PROTOCOL['sizes']:
            for f in PROTOCOL['families']:
                for r in range(2 if cap==192000 else 1):yield f,n,r,cap
def arms(f,n,r,cap):
    a=list(PROTOCOL['arms'])
    if cap==192000:
        a+=['V171']
        if r==0 and f not in ('width4_repeat','random_connected'):a+=['V173_full','V173_always']
    return a
def run(f,n,r,cap,arm):
    g,es=data(f,n,r);ns=names();rt=Runtime();b=budget(cap);cost=C.Cost(cap)
    if arm=='V172':c=X.Controller(rt,ns['V166'],ns['V163'],b,cost)
    elif arm=='V171':c=O.Controller(rt,ns['V166'],ns['V163'],b,cost)
    else:c=I.Controller(rt,ns['V166'],ns['V163'],b,cost,canonical_mode='always' if arm=='V173_always' else 'gated',full=arm=='V173_full')
    t=time.monotonic();cpu=time.process_time()
    cert=D.drain(c.optimize(g,es,b.search_nodes));sec=time.monotonic()-t;cpu=time.process_time()-cpu
    t=time.monotonic();v=I.verify_any(n,es,cert);vs=time.monotonic()-t
    assert 0<=c.paid()<=cap and not c.reserve
    for d in c.decisions:assert rt.pop.records[d['task']].status=='done'
    tr=getattr(c,'incremental_trace',None);cond=getattr(c,'conditional_trace',None);component=getattr(c,'component_trace',None)
    if tr and 'goals' in tr:assert rt.pop.records[tr['goals']['task']].status=='done'
    if tr:
        for step in tr['steps']:assert rt.pop.records[step['task']].status=='done'
    if cond and cond['status']=='closed':
        assert rt.pop.records[cond['goals']['task']].status=='done'
        assert rt.pop.records[cond['maximum_task']].status=='done'
    if component and 'goals' in component:assert rt.pop.records[component['goals']['task']].status=='done'
    z=dict(family=f,n=n,rep=r,cap=cap,arm=arm,binding=D.binding(n,es),edges=es,verified=v,paid=c.paid(),
        seconds=sec,cpu_seconds=cpu,verify_seconds=vs,stats=c.stats(),certificate=cert,incremental=tr,conditional=cond,component=component,
        obligations=getattr(c,'obligation_trace',[]),old_meta=dict(getattr(c,'meta',{})),population_work=rt.pop.work,
        population_cpu_ns=rt.pop.cpu,term_tasks=sum(j.spec[Q.KIND]=='term' for j in rt.pop.records.values()))
    at=tr if tr is not None else cond
    print(label(f,n,r,cap,arm),v['lower'],v['upper'],'paid',c.paid(),'s',round(sec,3),
        'route',at['reason'] if at else '-','tables',tr.get('acquired','-') if tr else '-',flush=True)
    return z
def compact(z):
    v=z['verified'];u=z['stats']['usage'];tr=z['incremental'] or z['conditional'] or {}
    return dict(family=z['family'],n=z['n'],rep=z['rep'],cap=z['cap'],arm=z['arm'],lower=v['lower'],upper=v['upper'],
        gap=v['upper']-v['lower'],exact=v['exact'],paid=z['paid'],seconds=z['seconds'],cpu=z['cpu_seconds'],verify=z['verify_seconds'],
        external_replay=C.metrics({},v['replay'])+v.get('structural_replay_proxy',0),entries=u.get('table_entries',0),
        search_nodes=u.get('search_nodes',0),reuse=u.get('conditional_name_reuses',0)+u.get('name_reuses',0),
        planning=u.get('incremental_planning',0)+u.get('conditional_planning',0),check=u.get('incremental_check',0)+u.get('conditional_check',0),
        scheduler=u.get('incremental_scheduler',0),route=tr.get('status'),reason=tr.get('reason'),
        raw_patterns=tr.get('raw_patterns'),unique_patterns=tr.get('unique_patterns'),occurrences=tr.get('pattern_occurrences'),
        initial_interval=tr.get('initial_interval'),conditional_interval=tr.get('conditional_interval'),fallback_interval=tr.get('fallback_interval'),
        acquired=tr.get('acquired'),uncertain=tr.get('uncertain_patterns'),skipped=tr.get('skipped_uncertain'),dominated=len(tr.get('dominated',[])),
        all_fit=tr.get('all_uncertain_fit'),canonical_modes=tr.get('canonical_modes'),term_tasks=z['term_tasks'])
def main():
    save('protocol',PROTOCOL);out=[]
    for f,n,r,cap in cases():
        for arm in arms(f,n,r,cap):
            z=run(f,n,r,cap,arm);save(label(f,n,r,cap,arm),z);out.append(compact(z))
    save('summary',out)
if __name__=='__main__':main()
