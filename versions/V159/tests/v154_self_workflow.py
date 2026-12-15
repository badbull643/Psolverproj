"""No add_process for this diagnostic: ordinary T queries emit task specs.
The same recipes apply to user goals and an engine scheduling goal."""
from v146_experiment import *
from psolve import reference_population as P,evaluator_population as EP,region_population as LP
DEST=Path("runs/v154_development")
def main():
    f=frozen()
    for line in (ROOT/'workflow_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d
    ext=read(Path('tests/fixtures/v146_workflow_extension.json'))
    mode=sys.argv[1];pop=LP.runtime(f,library(),learn_limits={"warmup":24,"capacity":4}) if mode=="adaptive" else P.runtime(f,library());start=time.process_time_ns()
    case=next(c for c in f['meta_cases'] if c['id']==ext['meta_case'])
    _,candidate_ids=emit_population(pop,case)
    rows=pop.ready(candidate_ids);meta=Q.batch_problem(rows)
    source_records=[]
    for e in ext['external']:
        t=Spec('tests/task_encodings/'+e['encoding']+'.py').term
        source_records.append((Q.term_data(t),(('N',e['N']),),f['representation_cap'],e['encoding']+'_'+str(e['N'])))
    source_records.append((Q.term_data(meta),(),f['meta_representation_cap'],'self_'+case['id']))
    # The finite source relation carries encoded terms, not Python callables.
    # Generate a representation descriptor per source via ordinary image.
    x=T.var('_source')
    opts=T.wrap((T.wrap(('arms',('primitive',))),T.wrap(('limit',x[2]))))
    spec=T.wrap(('represent',x[0],x[1],opts,(),frozenset(),1))
    rquery=T.image(x,T.wrap(frozenset(source_records)),spec)
    emitter=pop.submit(Q.descriptor('term',rquery,options={'emit':True}))
    pop.advance(pop.tick+1,scope=(emitter,));repids=tuple(pop.events[-1]['emitted'])
    assert len(repids)==len(source_records)
    pop.advance(f['max_steps'],scope=repids)
    assert all(pop.records[i].status=='done' for i in repids)
    # Read completed task objects, pair them with generic capability
    # templates, and emit dependent requests. No per-source dispatch code.
    d=T.var('_completed');z=T.var('_application')
    completed=T.setof(d,T.param('_population'),(d[Q.STATUS]=='done')&(d[Q.DESC][Q.KIND]=='represent')&T.member(d[Q.ID],T.wrap(frozenset(repids))))
    templates=frozenset((('proof',()),('optimize',(('limit',f['solve_cap']),('quantum',f['solve_quantum'])))))
    follow=T.wrap((z[1][0],Q.term_data(None),(),z[1][1],T.wrap((z[0][Q.ID],)),frozenset(),2))
    fquery=T.image(z,T.tuples(completed,T.wrap(templates)),follow)
    downstream=pop.submit(Q.descriptor('term',fquery,env={'_population':pop.snapshot()},options={'emit':True},depth=1))
    pop.advance(pop.tick+1,scope=(downstream,));children=tuple(pop.events[-1]['emitted'])
    assert len(children)==2*len(repids)
    pop.advance(f['max_steps'],scope=children)
    outrows=[];metaopt=None
    for goal,env,limit,tag in source_records:
        i=next(i for i in repids if pop.records[i].spec[Q.GOAL]==goal and pop.records[i].spec[Q.ENV]==env)
        p,o=(next(k for k in children if pop.records[k].spec[Q.KIND]==name and pop.records[k].spec[Q.DEPS]==(i,)) for name in ('proof','optimize'))
        file=('meta_'+case['id'] if tag.startswith('self_') else 'external_'+tag)+'_primitive.json'
        old=read(ROOT/file);now=read_process(pop,(i,p,o));assert A.canonical(now)==A.canonical(old['process'])
        if tag.startswith('self_'):metaopt=o
        outrows.append(dict(source=tag,representation=i,proof=p,optimize=o,optimization_status=pop.records[o].status))
    assert metaopt is not None
    selected=pop.apply_batch(rows,metaopt);pop.advance(f['max_steps'],scope=candidate_ids)
    out=dict(sources=R.encode(tuple(source_records)),representation_emitter=emitter,representation_query=R.encode(rquery),
             downstream_emitter=downstream,downstream_query=R.encode(fquery),repids=repids,children=children,
             workflows=outrows,selected=selected,events=pop.events,work=pop.work,cpu_ns=time.process_time_ns()-start)
    print('emitted representations',len(repids),'emitted dependent tasks',len(children),'applied meta schedule',len(selected),'total transitions',pop.tick,flush=True)
    control=read(ROOT/'workflow_extension.json');assert A.canonical(strip(out))==A.canonical(strip(control))
    if hasattr(pop,'report'):out['objects']=pop.report()
    if mode=='adaptive' and out['objects']['evaluator']['selection'] is not None:
        from v154_experiment import replay_decision
        replay_decision(out['objects']['evaluator']['selection'])
    path=DEST/('workflow_'+mode+'.json')
    if '--replay' in sys.argv:assert A.canonical(strip(out))==A.canonical(strip(read(path)));print('exact workflow replay passed')
    else:save(path,out)
if __name__=='__main__':main()
