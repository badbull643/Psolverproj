"""V172 frozen scale, separator width, heterogeneity and relabeling matrix."""
import itertools,json,random,time,math
from pathlib import Path
from collections import Counter
from functools import lru_cache
from dataclasses import replace
from psolve import (conditional_decomposition as X,proof_obligations as O,
                    scoped_preferences as S,preference_learning as L,
                    bound_composition as B,recursive_bounds as D,costed_bounds as C,
                    task_population as Q)
from v163_experiment import Runtime
from v168_experiment import budget as inherited_budget,names
from v171_experiment import block

ROOT=Path('runs/v172_development')
PROTOCOL=dict(sizes=[48,84,120],families=['width1_repeat','width2_repeat','width3_permuted','width2_heterogeneous','random_connected'],
 caps=[64000,192000,576000],seeds=[17201,17202],second_seed_cap=192000,
 arms=['V171','V172'],older_controls=['V163','V166'],older_cap=192000,
 ablations='V171_component_only first seed middle cap all families; V172_positional first seed middle cap four planted-separator families',
 solver_limits=dict(max_local=128,table_entries=131072,search_nodes='cap//64',separator_width=X.WIDTH,permutation_cap=X.PERMUTATION_CAP,meta_planning='min(cap//2,80000)'),
 generator='balanced connected blocks <=12, separator width 1/2/3 with a pair and triple attachment per separator per block, separator pair/triple conflict when width>1, identical block+attachment pattern by size except heterogeneous, fully relabeled width3; random connected cycle plus pair/triple density; no oracle hints to solver',
 fairness='same cap and inherited workers across all arms, V172 incremental planning including failures and structural checker charged in same proxy, pre-existing unmetered V171 metadata and inherited heuristic costs unchanged; internal table verification charged, external independent replay separate; wall and process CPU separately',
 audit='all certificates individually independently verified, all conditional branch/relabel tables checked; rerun first-seed middle-cap V171/V172 all 15 cells, exact relevant traces, standard regression subset',
 limitations='two seeds at middle cap, first at others; repeated graph horizons not independent; synthetic planted separators; 120 inside existing hard 128 bound, no unlimited-size claim; no training, no G2 or blind benchmark')
def save(k,z):
    ROOT.mkdir(parents=True,exist_ok=True);(ROOT/(k+'.json')).write_text(json.dumps(z,indent=1,sort_keys=True)+'\n')
def budget(cap):return replace(inherited_budget(cap),max_local=128,table_entries=131072)
def label(f,n,r,cap,arm):return f'{f}_{n}_{r}_{cap}_{arm}'
@lru_cache(None)
def data(f,n,r):
    rng=random.Random(PROTOCOL['seeds'][r]+1009*n+100003*PROTOCOL['families'].index(f));g=tuple(range(n))
    if f=='random_connected':
        es=[(1<<i)|(1<<((i+1)%n)) for i in g]
        es += [sum(1<<i for i in vs) for a,p in [(2,5/(n-1)),(3,4/math.comb(n-1,2))] for vs in itertools.combinations(g,a) if rng.random()<p]
    else:
        w=int(f[5]);m=math.ceil((n-w)/12);q,extra=divmod(n-w,m);sizes=[q+(j<extra) for j in range(m)]
        # Interleaved global labels. No component or separator metadata is
        # given to the solver; the planted structure is in the generator.
        groups=[[] for _ in sizes]
        i=0
        for k in range(max(sizes)):
            for j,s in enumerate(sizes):
                if k<s:groups[j].append(i);i+=1
        sep=list(range(i,n));assert len(sep)==w
        patterns={};es=[]
        for j,vs in enumerate(groups):
            k=len(vs);key=(k,j if f=='width2_heterogeneous' else 0)
            if key not in patterns:
                pat=block(rng,k)
                attach=[tuple(rng.sample(range(k),3)) for _ in range(w)]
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
        a+=PROTOCOL['older_controls']
        if r==0:
            a+=['V171_component_only']
            if f!='random_connected':a+=['V172_positional']
    return a
def run(f,n,r,cap,arm):
    g,es=data(f,n,r);ns=names();rt=Runtime();b=budget(cap);cost=C.Cost(cap)
    if arm in ('V172','V172_positional'):
        c=X.Controller(rt,ns['V166'],ns['V163'],b,cost,canonicalize=arm=='V172')
    elif arm=='V171':c=O.Controller(rt,ns['V166'],ns['V163'],b,cost)
    elif arm=='V171_component_only':c=X.ComponentOnly(rt,ns['V166'],ns['V163'],b,cost)
    elif arm=='V166':c=S.Controller(rt,ns['V166'],ns['V163'],b,cost)
    else:c=L.Controller(rt,ns['V163'],b,cost)
    t=time.monotonic();cpu=time.process_time()
    cert=D.drain(c.optimize(g,es,b.search_nodes));sec=time.monotonic()-t;cpu=time.process_time()-cpu
    t=time.monotonic();v=X.verify_any(n,es,cert);vs=time.monotonic()-t
    assert 0<=c.paid()<=cap and not c.reserve
    for d in c.decisions:assert rt.pop.records[d['task']].status=='done'
    cond=getattr(c,'conditional_trace',None);component=getattr(c,'component_trace',None)
    if cond and cond['status']=='closed':
        assert rt.pop.records[cond['goals']['task']].status=='done'
        assert rt.pop.records[cond['maximum_task']].status=='done'
    if component and 'goals' in component:assert rt.pop.records[component['goals']['task']].status=='done'
    z=dict(family=f,n=n,rep=r,cap=cap,arm=arm,binding=D.binding(n,es),edges=es,
        verified=v,paid=c.paid(),seconds=sec,cpu_seconds=cpu,verify_seconds=vs,
        stats=c.stats(),certificate=cert,conditional=cond,component=component,
        obligations=getattr(c,'obligation_trace',[]),old_meta=dict(getattr(c,'meta',{})),
        population_work=rt.pop.work,population_cpu_ns=rt.pop.cpu,
        term_tasks=sum(j.spec[Q.KIND]=='term' for j in rt.pop.records.values()))
    print(label(f,n,r,cap,arm),v['lower'],v['upper'],'paid',c.paid(),'s',round(sec,3),
          'conditional',cond['reason'] if cond else '-',flush=True)
    return z
def compact(z):
    v=z['verified'];u=z['stats']['usage'];tr=z['conditional'] or {}
    return dict(family=z['family'],n=z['n'],rep=z['rep'],cap=z['cap'],arm=z['arm'],lower=v['lower'],upper=v['upper'],
        gap=v['upper']-v['lower'],exact=v['exact'],paid=z['paid'],seconds=z['seconds'],cpu=z['cpu_seconds'],
        verify=z['verify_seconds'],external_replay=C.metrics({},v['replay'])+v.get('structural_replay_proxy',0),
        entries=u.get('table_entries',0),reuse=u.get('name_reuses',0),conditional_reuse=u.get('conditional_name_reuses',0),
        search_nodes=u.get('search_nodes',0),planning=u.get('conditional_planning',0),check=u.get('conditional_check',0),
        conditional=tr.get('status'),reason=tr.get('reason'),width=len(tr.get('separator',[])),raw_patterns=tr.get('raw_patterns'),
        unique_patterns=tr.get('unique_patterns'),planned_entries=tr.get('entries'),occurrences=tr.get('pattern_occurrences'),
        canonical_modes=tr.get('canonical_modes'),term_tasks=z['term_tasks'],old_meta=z['old_meta'])
def main():
    save('protocol',PROTOCOL);out=[]
    for f,n,r,cap in cases():
        for arm in arms(f,n,r,cap):
            z=run(f,n,r,cap,arm);save(label(f,n,r,cap,arm),z);out.append(compact(z))
    save('summary',out)
if __name__=='__main__':main()
