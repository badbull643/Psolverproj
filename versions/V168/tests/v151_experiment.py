"""Frozen matched V150 and V151 runs; carry vs rebuild vs wire ablation."""
from v150_experiment import *
from psolve import structural_task_evidence as H
from v147_experiment import make_contexts
ROOT=Path('runs/v151_development')
def frozen151():
    for line in (ROOT/'evaluation_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d,p
    return read(Path('tests/fixtures/v151_identity.json'))
def run(tag,mode,replay=False):
    f=frozen151();policy,name=fixed();g=next(z for z in f['groups'] if z['tag']==tag)
    f['resume_cap']=g['resume_cap'];group={k:g[k] for k in ('id','sizes')}
    box={}
    def cls(*args):
        if mode=='atomic':return L.LanePopulation(*args)
        r=(S.SharedLanePopulation if mode=='wire' else H.StructuralPopulation)(*args,policy,name);box['r']=r;return r
    f['carry_refs']=mode!='reintern'
    f['arena_cap']=0 if mode=='fallback' else f['arena_cap']
    p=ROOT/(tag+'_'+mode+'.json')
    if g.get('prior'):control=read(Path('runs/v150_development')/(g['prior']+'_shared.json'))
    elif mode!='atomic':control=read(ROOT/(tag+('_atomic.json' if mode=='wire' else '_wire.json')))
    else:control=None
    z=experiment(group,'round_robin',f,cls,control=control);z['variant']=mode
    if mode!='atomic':
        r=box['r'];store=r.cap.store
        z.update(learned_calls=r.calls,name=r.name['name'],gates=r.gates,active=r.active,
                 evidence=store.report(),evidence_rows=R.encode(store.snapshot()),work_rows=R.encode(store.cost_rows()))
        from psolve.task_capabilities import Capabilities
        pop=Q.Population(Capabilities(f,{}).handlers(),8,1,8)
        t=pop.submit(Q.descriptor('term',W.work_query(),env={'_work':store.cost_rows()}));pop.step(t)
        assert pop.records[t].public==tuple(sum(row[k] for row in store.cost_rows()) for k in (1,2,3))
        z['work_evaluation']=R.encode(pop.records[t].public);z['work_events']=pop.events
        if g.get('prior') or mode!='wire':
            for k in ('steps','decisions','proofs','checked','results','events','gates','fusions','final_rows','task_count','name','learned_calls','work_rows','work_evaluation','work_events','evidence_rows'):
                assert A.canonical(z[k])==A.canonical(control[k]),k
            for k in ('counts','roles','snapshot_digest'):assert A.canonical(z['evidence'][k])==A.canonical(control['evidence'][k]),k
    if replay:
        assert A.canonical(strip(z))==A.canonical(strip(read(p)));print('exact replay')
    else:save(p,z)
    e=z.get('evidence',{})
    print(tag,mode,'CPU',round(z['graph_cpu_ns']/1e9,3),'work',z.get('work_evaluation'),'lookup CPU',round(sum(e.get('cpu_ns',{}).values())/1e9,3),'arena',e.get('arena'),'candidate refs',e.get('candidate_refs'),flush=True)
if __name__=='__main__':run(sys.argv[1],sys.argv[2],'--replay' in sys.argv)
