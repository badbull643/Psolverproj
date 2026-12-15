"""Frozen V155 workloads. No projection labels supplied to evaluator."""
from v154_experiment import *
from psolve import factor_learning as F,dependency_factorization as DF,factor_population as FP,symbolic_control as M
ROOT=Path('runs/v155_development')
def config():
    for line in (ROOT/'protocol_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d,p
    return read(Path('tests/fixtures/v155_protocol.json'))
def learn(f,warmup):
    return dict(warmup=warmup,capacity=f['capacity'],evidence_cap=f['evidence_cap'],key_cap=f['key_cap'])
def factor(f,warmup):
    return {**learn(f,warmup),**{k:f[k] for k in ('factor_cap','path_cap','node_cap')}}
def cases(tag,f):
    if tag in ('projection_gap','manual_control'):
        r,u,k=map(T.var,('row','field','k'));bound=T.param('bound')
        def calc(v):return T.total(k,T.integers(1,bound),(k*k+v*k+3)%61,(k+v)%7!=0)
        q=T.image(r,T.param('rows'),T.wrap((r[0],calc(r[1]) if tag=='projection_gap' else T.total(u,T.wrap((r[1],)),calc(u)))))
        return [(q,{'bound':f['projection_bound'],'rows':tuple((n*1000+i,(i*13+3)%37,n) for i in range(32))}) for n in range(16)]
    r,k,z=map(T.var,('row','k','z'));bound=T.param('bound')
    x,y=r[1][0],r[2]
    score=T.count(k,T.integers(1,bound+y%13),((k*x+k*k+3*y)%71<(x+y)%31)&((k+y)%7!=0))
    if tag=='whole':
        # Same field value does not imply the same whole-object length.
        score=T.total(k,T.integers(1,bound),(k*r[1][0]+T.card(r))%71)
    elif tag=='dynamic':
        # Arbitrary runtime index: keep the entire indexed object.
        score=T.total(k,T.integers(1,bound),(k*r[T.param('which')])%71)
    elif tag=='lazy':
        # Empty row variants may never reach a speculative indexed field.
        score=T.total(k,T.integers(1,bound),T.if_(r[0],(k*r[1])%71,0))
    out=[]
    for n in range(f['warmup']+f['holdout']):
        if tag=='lazy':
            rows=tuple((False,) if i%3==0 else (True,(i+n*(i%11==0))%37,n*100+i) for i in range(30))
        elif tag=='dynamic':
            rows=tuple((1000*n+i,(i*7+n)%37,n*500+i) for i in range(30))
        elif tag=='whole':
            rows=tuple((1000*n+i,((i*7)%37,n),i%13)+tuple(range(n%4)) for i in range(30))
        else:
            # Nested path and two input fields. A new consumer after the
            # prefix. Some *relevant* fields change, and all metadata changes.
            rows=tuple((1000*n+i,((i*13+7+n*(i%11==0))%37,900*n+i),(i*5+n*(i%13==0))%29,n) for i in range(36))
            if tag=='drift' and n>=f['warmup']:
                rows=tuple((a,(b[0]+1000*n,b[1]),c+100*n,d) for a,b,c,d in rows)
        q=T.image(r,T.param('rows'),T.wrap((r[0],score))) if n<f['warmup'] else T.total(r,T.param('rows'),score)
        env={'rows':rows,'bound':f['novel_bound']}
        if tag=='dynamic':env['which']=n%3
        out.append((q,env))
    return out

def direct(tag):
    f=config();data=cases(tag,f);zs=[]
    for mode in ('wire','v154','v155'):
        if tag=='manual_control' and mode=='v155':continue
        e=None if mode=='wire' else L.Adaptive(**learn(f,f['warmup'])) if mode=='v154' else F.Adaptive(**factor(f,f['warmup']))
        start=time.process_time_ns();values=[];phases=[]
        for i,(t,env) in enumerate(data):
            values.append(R.encode(T.fast(t)(env) if e is None else e.evaluate(t,env)))
            if i==f['warmup']-1 or i==len(data)-1:phases.append(time.process_time_ns()-start)
        z=dict(tag=tag,mode=mode,values=values,train_cpu_ns=phases[0],holdout_cpu_ns=phases[1]-phases[0],cpu_ns=phases[1])
        if e:z['evaluator']=e.report()
        if zs:assert z['values']==zs[0]['values'],tag
        if mode=='v154':replay_decision(z['evaluator']['selection'])
        if mode=='v155':
            names,certs=F.replay(z['evaluator']);s=F.Selected(names,certs)
            assert [R.encode(s.evaluate(t,env)) for t,env in data[f['warmup']:]]==values[f['warmup']:]
        active=z.get('evaluator',{}).get('active',{})
        print(tag,mode,'train',round(phases[0]/1e9,4),'holdout',round((phases[1]-phases[0])/1e9,4),'total',round(phases[1]/1e9,4),'hits',active.get('counts',{}).get('cross_hits',0),'factor',active.get('factor_counts',{}),flush=True)
        zs.append(z)
    return zs
def direct_main():
    out={tag:direct(tag) for tag in ('projection_gap','manual_control','nested','drift','whole','dynamic','lazy')}
    assert out['projection_gap'][0]['values']==out['manual_control'][0]['values']
    save(ROOT/'direct.json',out)

def workflow(mode):
    f=config();n=f['workflow_rounds'];m=f['workflow_sources_per_round'];lim={'max_objects':256,'max_depth':3,'max_steps':512}
    start=time.process_time_ns()
    if mode=='wire':pop=P.runtime(lim,{})
    elif mode=='v154':pop=LP.runtime(lim,{},evaluate_ready=False,learn_limits=learn(f,f['workflow_warmup']))
    else:pop=FP.runtime(lim,{},evaluate_ready=False,learn_limits=factor(f,f['workflow_warmup']))
    ids=tuple(pop.submit(Q.descriptor('term',T.param('n')*T.param('n')+1,env={'n':i},locks=(i%9,))) for i in range(n*m))
    r,k=map(T.var,('task','v'));rows=T.param('rows');x=r[Q.DESC][Q.ENV][0][1]
    score=T.total(k,T.integers(1,T.param('bound')+x%19),(k*k+x*k+x*x)%59,(k+x)%11!=0)
    # Unlike V154's completed-only workflow, score all changing live rows
    # during training. Holdout consumes same inner score in a different
    # outer term selecting current done tasks. No source task is rewritten.
    q=T.image(r,rows,T.wrap((r[Q.ID],r[Q.STATUS],score)))
    total=T.total(r,T.setof(r,rows,r[Q.STATUS]=='done'),score)
    values=[];phases=[]
    for j in range(n):
        pop.advance(pop.tick+m,scope=ids);rel=pop.project(ids)
        i=pop.submit(Q.descriptor('term',q if j<3 else total,env={'rows':rel,'bound':f['workflow_bound']}));pop.step(i)
        values.append(R.encode(pop.records[i].public))
        if j==2 or j==n-1:phases.append(time.process_time_ns()-start)
    out=dict(mode=mode,values=values,events=pop.events,snapshot=R.encode(pop.snapshot()),work=pop.work,cpu_ns=phases[1],train_cpu_ns=phases[0],holdout_cpu_ns=phases[1]-phases[0],objects=pop.report())
    scores=[sum((k*k+x*k+x*x)%59 for k in range(1,f['workflow_bound']+x%19+1) if (k+x)%11!=0) for x in range(n*m)]
    for j,v in enumerate(values):
        expected=frozenset((ids[x],'done' if x<(j+1)*m else 'pending',scores[x]) for x in range(n*m)) if j<3 else sum(scores[:(j+1)*m])
        assert R.decode(v)==expected
    if mode=='v154':replay_decision(out['objects']['evaluator']['selection'])
    if mode=='v155':F.replay(out['objects']['evaluator'])
    e=out['objects'].get('evaluator',{}).get('active',{})
    print('workflow',mode,'events',len(pop.events),'CPU',round(out['cpu_ns']/1e9,3),'holdout',round(out['holdout_cpu_ns']/1e9,3),'hits',e.get('counts',{}).get('cross_hits',0),'factor',e.get('factor_counts',{}),flush=True)
    return out
def workflow_main():
    out=[workflow(m) for m in ('wire','v154','v155')]
    for z in out[1:]:assert_parity(z,out[0],('values','events','snapshot','work'))
    save(ROOT/'workflow.json',out)

def lane(tag,mode):
    f=frozen153();p=config();policy,name=fixed()
    if tag=='fresh_quad_parity':g=p['fresh_group'];prior=ROOT/(tag+'_wire.json')
    elif tag=='fresh_quad_weighted':
        g=protocol()['fresh_group'];prior=Path('runs/v154_development/fresh_quad_weighted_adaptive.json')
    else:
        g=next(x for x in f['groups'] if x['tag']==tag)
        prior=Path('runs/v154_development')/(tag+'_adaptive.json')
    group={k:g[k] for k in ('id','sizes')};f['resume_cap']=g['resume_cap'];f['task_templates']=g.get('templates',False)
    f['eval_mode']='coarse_plan';f['learn_limits']=factor(p,p['lane_warmup']);box={}
    def cls(*args):
        r=(J.Population if mode=='wire' else FP.Population)(*args,policy,name);box['r']=r;return r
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
    if mode!='wire' and e['selection'] is not None:F.replay(e)
    save(ROOT/(tag+'_'+mode+'.json'),z)
    print(tag,mode,'CPU',round(z['graph_cpu_ns']/1e9,3),'events',len(z['events']),'names',len(e['selection']['selected']) if e.get('selection') else '-', 'factor',e.get('active',{}).get('factor_counts'),flush=True)

if __name__=='__main__':
    if sys.argv[1]=='direct':direct_main()
    elif sys.argv[1]=='workflow':workflow_main()
    elif sys.argv[1]=='lane':lane(sys.argv[2],sys.argv[3])
