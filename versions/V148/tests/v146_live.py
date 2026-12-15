"""Apply a verified scheduling result to real retained representation tasks."""
from v146_experiment import *
def main():
    f=frozen()
    for line in (ROOT/'live_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d
    cases=read(Path('tests/fixtures/v146_live_extension.json'))['tasks']
    pop=runtime(f);start=time.process_time_ns();traces=[];ids=[]
    for row in cases:
        t=Spec('tests/task_encodings/'+row['encoding']+'.py').term
        arms=('primitive',) if row['mode']=='primitive' else ('primitive','intermediate','hierarchical')
        i=pop.submit(rep_spec(t,{'N':row['N']},f,arms,locks=(row['encoding'],)));ids.append(i)
    # Readiness itself becomes an ordinary task evaluating a population
    # snapshot. Its result can be fed to another task as symbolic data.
    snap=pop.snapshot()
    rq=pop.submit(Q.descriptor('term',Q.ready_query(ids),env={'_population':snap},depth=1))
    n=T.param('rows');cq=pop.submit(Q.descriptor('term',T.card(n),options={'input_names':('rows',)},deps=(rq,),depth=1))
    pop.advance(f['max_steps'],scope=(rq,cq))
    assert pop.records[cq].public==len(ids)
    rows=pop.ready(ids);assert frozenset(rows)==pop.records[rq].public
    query=Q.batch_problem(rows);meta=add_process(pop,query,{},f,depth=1,meta=True)
    pop.advance(f['max_steps'],scope=meta)
    assert pop.records[meta[2]].status=='done';res=pop.records[meta[2]].result['solve']
    assert res['lower']==res['upper']==T.fast(query)({})
    chosen=pop.apply_batch(rows,meta[2])
    assert all(pop.records[i].spent==f['quantum'] for i in chosen)
    assert all(pop.records[i].spent==0 for i in ids if i not in chosen)
    retained={i:pop.records[i].continuation for i in chosen}
    pop.advance(f['max_steps'],scope=ids)
    for i,row in zip(ids,cases):
        r=pop.records[i];old=read(ROOT/('external_'+row['encoding']+'_'+str(row['N'])+'_'+row['mode']+'.json'))
        assert r.status=='done';assert A.canonical(r.result)==A.canonical(old['process'][0]['result'])
        if i in chosen:assert retained[i] is r.continuation
        traces.append(dict(task=i,case=row,spent=r.spent,score=M.score(r.result['best'])))
    out=dict(cases=cases,ids=ids,ready_task=rq,ready_count_task=cq,snapshot=R.encode(rows),meta_ids=meta,query=R.encode(query),
             selected=chosen,meta_result=read_process(pop,meta),result=res,events=pop.events,traces=traces,work=pop.work,cpu_ns=time.process_time_ns()-start)
    path=ROOT/'live_extension.json'
    print('live',len(ids),'compatible batch',len(chosen),'actual first slices',len(chosen),'representation total',sum(x['spent'] for x in traces),'meta trials',pop.records[meta[0]].spent,flush=True)
    if '--replay' in sys.argv:assert A.canonical(strip(out))==A.canonical(strip(read(path)));print('exact live replay passed')
    else:save(path,out)
if __name__=='__main__':main()
