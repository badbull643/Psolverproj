"""Matched controls, optional shared exact evidence and no-reuse ablation."""
import sys,time
from pathlib import Path
from psolve import lane_tasks as L,learned_task_fusion as D,economic_task_fusion as E,shared_task_evidence as S,work_evidence as W,compose_agenda as A,task_population as Q,terms as T,reasoning as R
from symbolic_control_experiment import read,save,digest
from v147_experiment import experiment,strip
ROOT=Path('runs/v150_development')
def frozen():
    for line in (ROOT/'evaluation_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d
    return read(Path('tests/fixtures/v150_evidence.json'))
def fixed():
    for line in (ROOT/'implementation_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d
    policy=read(Path('runs/v149_development/acquisition.json'))['policy']
    name=read(Path('runs/v148_development/learned_name.json'))['name']
    return policy,name
def run(tag,mode,replay=False):
    f=frozen();policy,name=fixed();g=next(x for x in f['groups'] if x['tag']==tag)
    f['resume_cap']=g['resume_cap'];group={k:g[k] for k in ('id','sizes')}
    p=ROOT/(tag+'_'+mode+'.json');oldpath=ROOT/(tag+'_atomic.json');box={}
    if mode=='atomic':cls=L.LanePopulation
    elif mode=='always':
        def cls(*args):
            r=D.LearnedLanePopulation(*args,name);box['r']=r;return r
    elif mode=='economic':
        def cls(*args):
            r=E.EconomicLanePopulation(*args,policy,name);box['r']=r;return r
    elif mode in ('shared','recompute'):
        f['evidence_reuse']=mode=='shared'
        def cls(*args):
            r=S.SharedLanePopulation(*args,policy,name);box['r']=r;return r
    else:raise ValueError(mode)
    control=read(p) if replay else read(oldpath) if mode!='atomic' else read(Path('runs/v149_development')/(g['old']+'_atomic.json')) if 'old' in g else None
    z=experiment(group,'round_robin',f,cls,control=control);z['variant']=mode
    if mode!='atomic':
        r=box['r'];z['learned_calls']=r.calls;z['name']=r.name['name']
        if hasattr(r,'gates'):z['gates']=r.gates;z['active']=r.active
        if mode in ('shared','recompute'):
            store=r.cap.store;z['evidence']=store.report();z['evidence_rows']=R.encode(store.snapshot());z['work_rows']=R.encode(store.cost_rows())
            # Actual symbolic term task over computation counts, detached
            # diagnostic scope (not charged to primary graph runtime).
            from psolve.task_capabilities import Capabilities
            pop=Q.Population(Capabilities(f,{}).handlers(),8,1,8)
            t=pop.submit(Q.descriptor('term',W.work_query(),env={'_work':store.cost_rows()}));pop.step(t)
            assert pop.records[t].public==tuple(sum(row[k] for row in store.cost_rows()) for k in (1,2,3))
            z['work_evaluation']=R.encode(pop.records[t].public);z['work_events']=pop.events
        old=read(oldpath)
        for k in ('steps','proofs','checked','results','unique_proofs','reused_proofs','surface_reuse'):assert A.canonical(z[k])==A.canonical(old[k]),k
        assert A.canonical(strip(z['phases']))==A.canonical(strip(old['phases']))
        def dec(x):return [{k:v for k,v in r.items() if k!='task'} for r in x['decisions']]
        assert A.canonical(dec(z))==A.canonical(dec(old))
        if mode in ('shared','recompute'):
            e=read(ROOT/(tag+'_economic.json'))
            for k in ('events','learned_calls','fusions','gates','work','task_count','final_rows'):assert A.canonical(z[k])==A.canonical(e[k]),k
    print(tag,mode,'transitions',len(z['events']),'groups',len(z.get('fusions',[])),'rows',sum(x['count'] for x in z.get('fusions',[])),'cpu',round(z['graph_cpu_ns']/1e9,3),'evidence',z.get('work_evaluation'),flush=True)
    if replay:assert A.canonical(strip(z))==A.canonical(strip(read(p)));print('exact experiment replay')
    else:save(p,z)
if __name__=='__main__':run(sys.argv[1],sys.argv[2],'--replay' in sys.argv)
