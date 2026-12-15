"""Frozen fresh source cohorts; learned name vs atomic and handwritten.
Actual lane/proof task work and literal outcomes at identical ceilings.
"""
from v148_train import *
from v147_experiment import experiment,strip
from psolve import lane_tasks as L,lane_task_fusion as F,learned_task_fusion as D
def frozen_name():
    for line in (ROOT/'name_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d
    return read(ROOT/'learned_name.json')['name']
def main():
    f=frozen();name=frozen_name();group=next(g for g in f['groups'] if g['id']==sys.argv[1]);mode=sys.argv[2]
    p=ROOT/(group['id']+'_'+mode+'.json');oldpath=ROOT/(group['id']+'_atomic.json');box={}
    if mode=='atomic':cls=L.LanePopulation
    elif mode=='manual':cls=F.FusedLanePopulation
    elif mode=='learned':
        def cls(*args):
            r=D.LearnedLanePopulation(*args,name);box['r']=r;return r
    else:raise ValueError('variant')
    replay='--replay' in sys.argv
    control=read(p) if replay else (read(oldpath) if mode!='atomic' else None)
    z=experiment(group,'round_robin',f,cls,control=control);z['variant']=mode
    if mode=='learned':z['learned_calls']=box['r'].calls;z['name']=name['name']
    if mode!='atomic':
        old=read(oldpath)
        for k in ('steps','proofs','checked','results','unique_proofs','reused_proofs','surface_reuse'):
            assert A.canonical(z[k])==A.canonical(old[k]),k
        assert A.canonical(strip(z['phases']))==A.canonical(strip(old['phases']))
        def dec(z):return [{k:v for k,v in t.items() if k!='task'} for t in z['decisions']]
        assert A.canonical(dec(z))==A.canonical(dec(old))
    print('variant',group['id'],mode,'events',len(z['events']),'groups',len(z.get('fusions',[])),'grouped',sum(x['count'] for x in z.get('fusions',[])),
          'fallback',sum(not x['accepted'] for x in z.get('learned_calls',[])),'cpu',round(z['graph_cpu_ns']/1e9,3),flush=True)
    if replay:assert A.canonical(strip(z))==A.canonical(strip(read(p)));print('exact variant replay passed')
    else:save(p,z)
if __name__=='__main__':main()
