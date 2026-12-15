"""V152 paired live reference-population comparisons, exact V151 replay."""
from v151_experiment import *
from psolve import reference_lane_population as J
ROOT=Path('runs/v152_development')
def frozen152():
    for line in (ROOT/'evaluation_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d,p
    return read(Path('tests/fixtures/v152_objects.json'))
def run(tag,mode,replay=False):
    f=frozen152();policy,name=fixed();g=next(z for z in f['groups'] if z['tag']==tag)
    f['resume_cap']=g['resume_cap'];group={k:g[k] for k in ('id','sizes')};box={}
    def cls(*args):
        r=(H.StructuralPopulation if mode=='wire' else J.Population)(*args,policy,name);box['r']=r;return r
    f['task_templates']=mode=='templates'
    if mode=='no_rows':f['task_share_rows']=False
    if mode=='no_static':f['task_cache_validation']=False
    if mode=='fallback':f['task_object_cap']=0;f['task_alias_cap']=0;f['task_wire_cap']=0
    if mode=='no_wire_cache':f['task_wire_cap']=0
    p=ROOT/(tag+'_'+mode+'.json')
    prior=Path('runs/v151_development')/(g['prior']+'_carry.json') if 'prior' in g else ROOT/(tag+'_wire.json')
    control=read(prior) if prior.exists() else None
    z=experiment(group,'round_robin',f,cls,control=control);z['variant']=mode
    r=box['r'];store=r.cap.store
    z.update(learned_calls=r.calls,name=r.name['name'],gates=r.gates,active=r.active,
             evidence=store.report(),evidence_rows=R.encode(store.snapshot()),work_rows=R.encode(store.cost_rows()))
    if hasattr(r.pop,'report'):z['objects']=r.pop.report()
    from psolve.task_capabilities import Capabilities
    pop=Q.Population(Capabilities(f,{}).handlers(),8,1,8)
    t=pop.submit(Q.descriptor('term',W.work_query(),env={'_work':store.cost_rows()}));pop.step(t)
    assert pop.records[t].public==tuple(sum(row[k] for row in store.cost_rows()) for k in (1,2,3))
    z['work_evaluation']=R.encode(pop.records[t].public);z['work_events']=pop.events
    if control is not None:
        for k in ('steps','decisions','proofs','checked','results','events','gates','fusions','final_rows','task_count','name','learned_calls','work_rows','work_evaluation','work_events','evidence_rows'):
            assert A.canonical(z[k])==A.canonical(control[k]),k
        for k in ('counts','roles','snapshot_digest'):assert A.canonical(z['evidence'][k])==A.canonical(control['evidence'][k]),k
    if replay:
        assert A.canonical(strip(z))==A.canonical(strip(read(p)));print('exact replay')
    else:save(p,z)
    print(tag,mode,'CPU',round(z['graph_cpu_ns']/1e9,3),'events',len(z['events']),'ref population',z.get('objects'),flush=True)
if __name__=='__main__':run(sys.argv[1],sys.argv[2],'--replay' in sys.argv)
