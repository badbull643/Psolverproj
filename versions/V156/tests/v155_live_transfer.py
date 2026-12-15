"""Independent fixed actual-workflow transfer through new task identities.
Every round admits distinct source tasks with the same n field but a new
batch value, result and descriptor identity. Query their actual completed
rows; after three rounds change outer consumer. No projection supplied.
"""
from v155_experiment import *
def run(mode):
    f=config();rounds=10;m=16;bound=4096;warmup=3*(m+1)
    limits={'max_objects':256,'max_depth':3,'max_steps':256}
    start=time.process_time_ns()
    if mode=='wire':pop=P.runtime(limits,{})
    elif mode=='v154':pop=LP.runtime(limits,{},evaluate_ready=False,learn_limits=learn(f,warmup))
    else:pop=FP.runtime(limits,{},evaluate_ready=False,learn_limits=factor(f,warmup))
    r,k=T.var('task'),T.var('k');rows=T.param('rows');v=r[Q.DESC][Q.ENV][1][1]
    score=T.total(k,T.integers(1,T.param('bound')+v%17),(k*k+v*k+3*v*v)%67,(k+v)%7!=0)
    q=T.image(r,rows,T.wrap((r[Q.ID],score)));total=T.total(r,rows,score)
    values=[];phases=[];batches=[]
    for batch in range(rounds):
        ids=[]
        for n in range(m):
            i=pop.submit(Q.descriptor('term',T.param('n')+T.param('batch'),env={'n':n,'batch':batch}))
            pop.step(i);ids.append(i)
        ids=tuple(ids);batches.append(ids);rel=pop.project(ids)
        i=pop.submit(Q.descriptor('term',q if batch<3 else total,env={'rows':rel,'bound':bound}));pop.step(i)
        values.append(R.encode(pop.records[i].public))
        if batch==2 or batch==rounds-1:phases.append(time.process_time_ns()-start)
    assert len({x for batch in batches for x in batch})==rounds*m
    out=dict(mode=mode,events=pop.events,values=values,snapshot=R.encode(pop.snapshot()),work=pop.work,batches=batches,
             cpu_ns=phases[1],train_cpu_ns=phases[0],holdout_cpu_ns=phases[1]-phases[0],objects=pop.report())
    expected=[sum((k*k+v*k+3*v*v)%67 for k in range(1,bound+v%17+1) if (k+v)%7!=0) for v in range(m)]
    for j,v in enumerate(values):
        assert R.decode(v)==(frozenset(zip(batches[j],expected)) if j<3 else sum(expected))
    if mode=='v154':replay_decision(out['objects']['evaluator']['selection'])
    if mode=='v155':F.replay(out['objects']['evaluator'])
    e=out['objects'].get('evaluator',{}).get('active',{})
    print('live transfer',mode,'events',len(pop.events),'CPU',round(out['cpu_ns']/1e9,4),'holdout',round(out['holdout_cpu_ns']/1e9,4),'hits',e.get('counts',{}).get('cross_hits',0),'factor',e.get('factor_counts',{}),flush=True)
    return out
def main():
    out=[run(mode) for mode in ('wire','v154','v155')]
    for z in out[1:]:assert_parity(z,out[0],('events','values','snapshot','work','batches'))
    save(ROOT/'live_transfer.json',out)
if __name__=='__main__':main()
