"""Post-primary diagnostic, frozen before running: size transfer within the
training family (new sizes), plus execution on the old training cohort.
No retraining, no change to name, guard, caps or family."""
from v148_experiment import *
from v147_experiment import make_contexts,library
def main():
    f=frozen();name=frozen_name()
    for line in (ROOT/'extension_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d
    ext=read(Path('tests/fixtures/v148_extension.json'));g=ext['groups'][int(sys.argv[1])];mode=sys.argv[2]
    f['resume_cap']=ext['resume_cap'];p=ROOT/(g['tag']+'_'+mode+'.json');oldpath=ROOT/(g['tag']+'_atomic.json');group={k:v for k,v in g.items() if k!='tag'};box={}
    if mode=='atomic':cls=L.LanePopulation
    elif mode=='manual':cls=F.FusedLanePopulation
    elif mode=='learned':
        def cls(*args):
            r=D.LearnedLanePopulation(*args,name);box['r']=r;return r
    elif mode=='wrong':
        def cls(*args):
            r=D.LearnedLanePopulation(*args,name);r.query=T.setof(T.var('_x'),T.param('_requests'),False);box['r']=r;return r
    else:raise ValueError(mode)
    replay='--replay' in sys.argv
    z=experiment(group,'round_robin',f,cls,control=read(p) if replay else read(oldpath) if mode!='atomic' else None);z['variant']=mode
    if mode in ('learned','wrong'):z['learned_calls']=box['r'].calls;z['name']=name['name']
    if mode!='atomic':
        old=read(oldpath)
        for k in ('steps','proofs','checked','results','unique_proofs','reused_proofs','surface_reuse'):assert A.canonical(z[k])==A.canonical(old[k]),k
        if mode=='wrong':assert z['learned_calls'] and not any(x['accepted'] for x in z['learned_calls']) and not z['fusions']
    print(g['tag'],mode,'events',len(z['events']),'groups',len(z.get('fusions',[])),'grouped',sum(x['count'] for x in z.get('fusions',[])), 'fallback',sum(not x['accepted'] for x in z.get('learned_calls',[])),'cpu',round(z['graph_cpu_ns']/1e9,3),flush=True)
    if replay:assert A.canonical(strip(z))==A.canonical(strip(read(p)));print('exact replay passed')
    else:save(p,z)
if __name__=='__main__':main()
