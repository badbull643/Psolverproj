"""Fresh families and sizes: atomic, original V148 and economic V149."""
from v149_train import *
from v147_experiment import experiment
from psolve import lane_tasks as L,learned_task_fusion as D,economic_task_fusion as E
from v148_experiment import frozen_name as old_name
def frozen_policy():
    for line in (ROOT/'policy_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d
    return read(ROOT/'acquisition.json')['policy']
def run(tag,mode,replay=False):
    f=frozen();g=next(x for x in f['groups'] if x['tag']==tag);group={k:v for k,v in g.items() if k!='tag'}
    p=ROOT/(tag+'_'+mode+'.json');oldpath=ROOT/(tag+'_atomic.json');box={}
    if mode=='atomic':cls=L.LanePopulation
    elif mode=='always':
        def cls(*args):
            r=D.LearnedLanePopulation(*args,old_name());box['r']=r;return r
    elif mode=='economic':
        policy=frozen_policy()
        def cls(*args):
            r=E.EconomicLanePopulation(*args,policy,old_name());box['r']=r;return r
    else:raise ValueError(mode)
    z=experiment(group,'round_robin',f,cls,control=read(p) if replay else read(oldpath) if mode!='atomic' else None);z['variant']=mode
    if mode!='atomic':
        r=box['r'];z['learned_calls']=r.calls;z['name']=r.name['name']
        if mode=='economic':z['gates']=r.gates;z['active']=r.active
        old=read(oldpath)
        for k in ('steps','proofs','checked','results','unique_proofs','reused_proofs','surface_reuse'):assert A.canonical(z[k])==A.canonical(old[k]),k
        assert A.canonical(strip(z['phases']))==A.canonical(strip(old['phases']))
        def dec(x):return [{k:v for k,v in r.items() if k!='task'} for r in x['decisions']]
        assert A.canonical(dec(z))==A.canonical(dec(old))
    print(tag,mode,'transitions',len(z['events']),'groups',len(z.get('fusions',[])),'rows',sum(x['count'] for x in z.get('fusions',[])),'abstain',sum(not x['admit'] for x in z.get('gates',[])),'cpu',round(z['graph_cpu_ns']/1e9,3),flush=True)
    if replay:assert A.canonical(strip(z))==A.canonical(strip(read(p)));print('exact experiment replay')
    else:save(p,z)
if __name__=='__main__':run(sys.argv[1],sys.argv[2],'--replay' in sys.argv)
