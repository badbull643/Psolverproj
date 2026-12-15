"""Matched real lane graph with V152 reference/template control."""
from v152_experiment import *
from psolve import evaluator_lane_population as V
ROOT=Path('runs/v153_development')
def frozen153():
    for line in (ROOT/'evaluation_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d,p
    return read(Path('tests/fixtures/v153_evaluation.json'))
def run(tag,mode,replay=False):
    f=frozen153();policy,name=fixed();g=next(z for z in f['groups'] if z['tag']==tag)
    f['resume_cap']=g['resume_cap'];group={k:g[k] for k in ('id','sizes')};box={}
    f['task_templates']=g.get('templates',False)
    f['eval_mode']='shared' if mode in ('shared','term_only','fallback') else mode
    f['eval_ready']=mode!='term_only'
    if mode=='fallback':f['eval_limits']={**f['eval_limits'],'syntax_cap':0,'value_cap':0,'memo_cap':0,'plan_cap':0}
    def cls(*args):
        r=(J.Population if mode=='wire' else V.Population)(*args,policy,name);box['r']=r;return r
    p=ROOT/(tag+'_'+mode+'.json')
    prior=Path('runs/v152_development')/(g['prior']+('_templates.json' if g.get('templates') else '_refs.json')) if 'prior' in g else ROOT/(tag+'_wire.json')
    control=read(prior) if prior.exists() else None
    z=experiment(group,'round_robin',f,cls,control=control);z['variant']=mode
    r=box['r'];store=r.cap.store
    z.update(learned_calls=r.calls,name=r.name['name'],gates=r.gates,active=r.active,evidence=store.report(),
        evidence_rows=R.encode(store.snapshot()),work_rows=R.encode(store.cost_rows()),objects=r.pop.report())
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
    e=z['objects'].get('evaluator',{})
    print(tag,mode,'CPU',round(z['graph_cpu_ns']/1e9,3),'events',len(z['events']),'eval',e.get('counts'),'eval_cpu',round(e.get('cpu_ns',0)/1e9,3),flush=True)
if __name__=='__main__':run(sys.argv[1],sys.argv[2],'--replay' in sys.argv)
