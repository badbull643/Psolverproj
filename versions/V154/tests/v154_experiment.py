"""V154 frozen prefix evidence; independent held-out regimes.
No trial cap or mathematical allocation change."""
from v153_experiment import *
from psolve import region_learning as L,region_population as LP,shared_evaluator as E,reference_population as P,evaluator_population as EP
ROOT=Path('runs/v154_development')
def protocol():
    for line in (ROOT/'protocol_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d,p
    return read(Path('tests/fixtures/v154_protocol.json'))
def learn_kw(f,warmup):
    return dict(warmup=warmup,capacity=f['capacity'],evidence_cap=f['evidence_cap'],key_cap=f['key_cap'])
def assert_parity(a,b,keys):
    for k in keys:assert A.canonical(a[k])==A.canonical(b[k]),k
def replay_decision(d):
    rows=R.decode(d['rows']);catalog={n[0]:n for n in R.decode(d['catalog'])}
    chosen,now=L.select(rows,catalog,d['capacity'])
    assert R.encode(chosen)==d['names']
    assert_parity(d,now,('rows','conflicts','query','selected','names','catalog','events','work','capacity'))
def data(bound,n,novel=False,drift=False):
    # V153 exposure family and an independent nonlinear weighted count
    # family. Holdout uses new snapshots, including distinct input keys.
    if novel:
        r,k,j=map(T.var,('item','u','j'))
        score=T.count(k,T.integers(1,T.param('bound')+r[1]%29),
                      ((k*r[1]+k*k)%53<r[1]%19)&((k+r[1])%5!=0))
        # A genuinely different consumer in holdout: shared count, distinct
        # outer operator. Both outputs checked against ordinary evaluation.
        q=T.image(r,T.param('data'),T.wrap((r[0],score))) if n<4 else T.total(r,T.param('data'),score)
        rows=tuple((i,(i*9+11)%37+n*997 if drift and n>=4 else (i*9+11+n*(i%11==0))%37) for i in range(36))
    else:
        r,k=T.var('row'),T.var('k')
        score=T.total(k,T.integers(1,T.param('bound')+r[1]%31),(k*k+r[1]*k+11)%43,(k+r[1])%7!=0)
        q=T.image(r,T.setof(r,T.param('data'),r[2]),T.wrap((r[0],score)))
        rows=tuple((i,((i*17+3)%31+n*997) if drift and n>=4 else ((i*17+3+(n if i==n else 0))%31),(i%3!=0 or i<n*2)) for i in range(48))
    return q,{'data':rows,'bound':bound}
def direct(tag,bound,novel=False,drift=False):
    f=protocol();cut=f['train_snapshots'];total=cut+f['holdout_snapshots'];case=[data(bound,n,novel,drift) for n in range(total)]
    z=[]
    for mode in ('wire','coarse','coarse_plan','adaptive'):
        if mode=='adaptive':e=L.Adaptive(**learn_kw(f,cut))
        elif mode!='wire':e=E.Evaluator(mode)
        else:e=None
        start=time.process_time_ns();values=[];phases=[]
        for i,(t,env) in enumerate(case):
            v=T.fast(t)(env) if e is None else e.evaluate(t,env);values.append(R.encode(v))
            if i==cut-1 or i==total-1:phases.append(time.process_time_ns()-start)
        out=dict(mode=mode,values=values,train_cpu_ns=phases[0],holdout_cpu_ns=phases[1]-phases[0],cpu_ns=phases[1])
        if e is not None:out['evaluator']=e.report()
        if mode=='adaptive':
            d=out['evaluator']['selection'];replay_decision(d)
            # Independent exact replay from frozen discovered names,
            # without evidence or training values in the deployment cache.
            s=L.Selected(R.decode(d['names']))
            assert [R.encode(s.evaluate(t,env)) for t,env in case[cut:]]==values[cut:]
        if z:assert out['values']==z[0]['values']
        z.append(out)
        report=out.get('evaluator',{});print(tag,bound,mode,'train',round(out['train_cpu_ns']/1e9,4),'holdout',round(out['holdout_cpu_ns']/1e9,4),'total',round(out['cpu_ns']/1e9,4),'names',len(report.get('selection',{}).get('selected',[])) if mode=='adaptive' else '-', 'hits',report.get('active',report).get('counts',{}).get('cross_hits',0),flush=True)
    return z
def direct_main():
    f=protocol();out={}
    for b in f['exposure_bounds']:out['exposure_'+str(b)]=direct('exposure',b)
    for drift in (False,True):out['novel_drift' if drift else 'novel_transfer']=direct('novel_drift' if drift else 'novel_transfer',f['novel_bound'],novel=True,drift=drift)
    # No recurrence even in training: independently changing inputs and
    # unique bound; profile cannot assert repetition of the costly region.
    save(ROOT/'direct.json',out)
def lane(tag,mode):
    f=frozen153();p=protocol();policy,name=fixed()
    if tag=='fresh_quad_weighted':g=p['fresh_group'];prior=ROOT/(tag+'_wire.json')
    else:
        g=next(x for x in f['groups'] if x['tag']==tag)
        prior=Path('runs/v153_development')/(tag+('_coarse.json' if tag!='old_null' else '_shared.json'))
    group={k:g[k] for k in ('id','sizes')};f['resume_cap']=g['resume_cap'];f['task_templates']=g.get('templates',False)
    f['eval_mode']='coarse_plan';f['learn_limits']=learn_kw(p,p['lane_warmup']);box={}
    def cls(*args):
        r=(J.Population if mode=='wire' else LP.Population)(*args,policy,name);box['r']=r;return r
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
        assert_parity(z,control,('steps','decisions','proofs','checked','results','events','gates','fusions','final_rows','task_count','name','learned_calls','work_rows','work_evaluation','work_events','evidence_rows'))
        assert_parity(z['evidence'],control['evidence'],('counts','roles','snapshot_digest'))
    e=z['objects'].get('evaluator',{})
    if mode=='adaptive' and e['selection'] is not None:replay_decision(e['selection'])
    save(ROOT/(tag+'_'+mode+'.json'),z)
    print(tag,mode,'CPU',round(z['graph_cpu_ns']/1e9,3),'events',len(z['events']),'names',len(e['selection']['selected']) if e.get('selection') else '-', 'active_eval',e.get('active',{}).get('counts'),flush=True)
def workflow(mode):
    f=protocol();n=f['workflow_rounds'];m=f['workflow_sources_per_round'];lim={'max_objects':256,'max_depth':3,'max_steps':512}
    start=time.process_time_ns()
    if mode=='wire':pop=P.runtime(lim,{})
    elif mode=='adaptive':pop=LP.runtime(lim,{},evaluate_ready=False,learn_limits=learn_kw(f,f['workflow_warmup']))
    else:pop=EP.runtime(lim,{},evaluator_mode=mode,evaluate_ready=False)
    ids=tuple(pop.submit(Q.descriptor('term',T.param('n')*T.param('n')+1,env={'n':i},locks=(i%9,))) for i in range(n*m))
    r,k,s=map(T.var,('task','v','other'));rows=T.param('rows')
    x=r[Q.DESC][Q.ENV][0][1]
    score=T.total(k,T.integers(1,T.param('bound')+x%19),((k*k+x*k+x*x)%59),(k+x)%11!=0)
    done=T.setof(r,rows,r[Q.STATUS]=='done')
    rquery=T.image(r,done,T.wrap((r[Q.ID],score)))
    # After three rounds, a different query consumes the learned region;
    # no explicit name label supplied by the caller or task descriptor.
    total=T.total(r,done,score)
    values=[];phases=[]
    for j in range(n):
        pop.advance(pop.tick+m,scope=ids)
        rel=pop.project(ids)
        t=rquery if j<3 else total
        i=pop.submit(Q.descriptor('term',t,env={'rows':rel,'bound':f['workflow_bound']}));pop.step(i)
        v=pop.records[i].public
        # independent literal check in the experiment, excluded from CPU
        # comparisons (same extra cost avoided via separate oracle below).
        values.append(R.encode(v))
        if j==2 or j==n-1:phases.append(time.process_time_ns()-start)
    out=dict(mode=mode,values=values,events=pop.events,snapshot=R.encode(pop.snapshot()),work=pop.work,
             cpu_ns=phases[1],train_cpu_ns=phases[0],holdout_cpu_ns=phases[1]-phases[0],objects=pop.report())
    for j,v in enumerate(values):
        scores=[sum((k*k+x*k+x*x)%59 for k in range(1,f['workflow_bound']+x%19+1) if (k+x)%11!=0) for x in range((j+1)*m)]
        assert R.decode(v)==(frozenset(zip(ids[:(j+1)*m],scores)) if j<3 else sum(scores))
    if mode=='adaptive':replay_decision(out['objects']['evaluator']['selection'])
    print('workflow',mode,'events',len(pop.events),'train',round(out['train_cpu_ns']/1e9,4),'holdout',round(out['holdout_cpu_ns']/1e9,4),'total',round(out['cpu_ns']/1e9,4),'names',len(out['objects']['evaluator']['selection']['selected']) if mode=='adaptive' else '-',flush=True)
    return out
def workflow_main():
    out=[workflow(m) for m in ('wire','coarse','coarse_plan','adaptive')]
    for z in out[1:]:assert_parity(out[0],z,('values','events','snapshot','work'))
    save(ROOT/'workflow.json',out)
if __name__=='__main__':
    if sys.argv[1]=='direct':direct_main()
    elif sys.argv[1]=='workflow':workflow_main()
    elif sys.argv[1]=='lane':lane(sys.argv[2],sys.argv[3])
