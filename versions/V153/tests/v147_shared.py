"""Two distinct active task scopes within one retained task population."""
from v147_experiment import *
def main():
    f=frozen()
    for line in (ROOT/'shared_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d
    e=read(Path('tests/fixtures/v147_shared_extension.json'));f.update(max_objects=e['max_objects'],max_steps=e['max_steps'])
    lib=library();groups=[next(g for g in f['groups'] if g['id']==x) for x in e['groups']]
    runs=[];start=time.process_time_ns()
    for g in groups:
        shared=(runs[0].cap,runs[0].pop) if runs else None
        runs.append(L.LanePopulation(make_contexts(g,f),f['arms'],f,lib,e['mode'],shared=shared))
    pop=runs[0].pop;assert runs[1].pop is pop
    assert not set(runs[0].ids)&set(runs[1].ids)
    controls=[read(ROOT/(g['id']+'_'+e['mode']+'.json')) for g in groups]
    x=T.var('_scope');q=T.minimum(x,T.param('_scopes'),T.wrap((x[1],x[0])),x[2])
    phases=[];choices=[]
    for j,cap in enumerate((f['first_cap'],f['cap'])):
        stop=[None]*len(runs)
        while True:
            rows=tuple((i,r.spent,stop[i] is None and r.spent<cap) for i,r in enumerate(runs))
            d=Q.descriptor('term',q,env={'_scopes':rows})
            k=pop.submit(d)
            if pop.records[k].status=='pending':pop.step(k)
            v=pop.records[k].public
            if v is None:break
            i=v[1];r=runs[i];lane=r.decision(False)
            choices.append(dict(scope=i,task=k,spent=r.spent,selected=lane))
            if lane is None:stop[i]='retained_agendas_exhausted'
            elif lane==-1:stop[i]='policy_pause'
            else:r.one_slice(lane,min(f['quantum'],cap-r.spent))
        phase=[]
        for i,r in enumerate(runs):
            c=controls[i]['phases'][j];reason=stop[i] or 'trial_cutoff'
            assert (r.spent,r.best,reason,len(r.steps),len(r.decisions))==(c['spent'],c['best'],c['stop'],c['step_end'],c['decision_end'])
            assert A.canonical(r.steps)==A.canonical(controls[i]['steps'][:c['step_end']])
            assert A.canonical(r.proof_requests)==A.canonical(controls[i]['proofs'][:len(r.proof_requests)])
            phase.append(dict(group=groups[i]['id'],spent=r.spent,stop=reason,score=M.score(r.best)))
        phases.append(phase)
    z=dict(groups=groups,phases=phases,choices=choices,scope_ids=[r.ids for r in runs],events=pop.events,work=pop.work,
           total_tasks=len(pop.records),cpu_ns=time.process_time_ns()-start)
    print('shared',phases,'task count',z['total_tasks'],'scope decisions',len(choices),'cpu',round(z['cpu_ns']/1e9,3),flush=True)
    p=ROOT/'shared_extension.json'
    if '--replay' in sys.argv:assert A.canonical(strip(z))==A.canonical(strip(read(p)));print('exact shared replay passed')
    else:save(p,z)
if __name__=='__main__':main()
