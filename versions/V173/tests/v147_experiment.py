"""Exact parity on frozen cohorts, including retained boundary and forced
continuation. All proof requests are actual task records."""
from pathlib import Path
import sys,time
from psolve import lane_tasks as L, task_population as Q, terms as T, reasoning as R, compose_agenda as A, symbolic_control as M
from psolve.spec import Spec
from acquisition_experiment import library,registry
from symbolic_control_experiment import read,save,digest
ROOT=Path('runs/v147_development')
def frozen():
    for line in (ROOT/'evaluation_freeze.txt').read_text().splitlines():
        d,p=line.split();assert digest(Path(p))==d
    return read(Path('tests/fixtures/v147_lane_tasks.json'))
def make_contexts(group,f):
    t=Spec('tests/lane_task_encodings/'+group['id']+'.py').term
    return [A.context(t,{'N':n},f['assignment_cap']) for n in group['sizes']]
def full(run):
    return dict(steps=run.steps,decisions=run.decisions,checked=run.checked,best=run.best,spent=run.spent)
def experiment(group,mode,f,cls=L.LanePopulation,control=None):
    cs=make_contexts(group,f);lib=library();arms=('primitive',) if mode=='primitive' else tuple(f['arms'])
    start=time.process_time_ns();r=cls(cs,arms,f,lib,mode)
    phases=[]
    def phase(cap,force):
        t=time.process_time_ns();start_spent=r.spent;stop=r.advance(cap,force=force)
        phases.append(dict(cap=cap,force=force,stop=stop,spent=r.spent,increment=r.spent-start_spent,best=r.best,
                           step_end=len(r.steps),decision_end=len(r.decisions),cpu_ns=time.process_time_ns()-t))
    phase(f['first_cap'],False)
    lanes={i:r.pop.records[i].continuation for i in r.ids if r.pop.records[i].continuation is not None}
    phase(f['cap'],False);phase(f['resume_cap'],True)
    assert all(r.pop.records[i].continuation is l for i,l in lanes.items())
    graph_cpu=time.process_time_ns()-start
    # Primary fresh comparison runs the legacy engine; a replay or
    # fusion compares the already verified exact primary trace.
    if control is None:
        start=time.process_time_ns()
        old=M.LivePortfolio(cs,{a:(lambda a=a:registry(a,lib)) for a in arms},f,f['pause_policy'])
        if mode!='adaptive':old.alloc=M.RoundRobinAllocation(f['pause_policy'],arms,f['quantum'])
        for x in phases:
            stop=old.advance(x['cap'],force=x['force'])
            assert (stop,old.alloc.spent,old.alloc.best,len(old.steps),len(old.alloc.decisions))==(x['stop'],x['spent'],x['best'],x['step_end'],x['decision_end'])
        baseline_cpu=time.process_time_ns()-start
        assert A.canonical(old.steps)==A.canonical(r.steps)
        assert A.canonical(old.checked)==A.canonical(r.checked)
        assert A.canonical(old.alloc.best)==A.canonical(r.best)
        assert len(r.decisions)==len(old.alloc.decisions)
        for a,b in zip(r.decisions,old.alloc.decisions):
            a={k:v for k,v in a.items() if k!='task'}
            b=dict(rows=R.encode(R.decode(b['rows'])[:-1]),spent=b['spent'],stale=b['stale'],have_best=b['have_best'],force=b['force'],value=b['value'],selected=b['selected'])
            assert A.canonical(a)==A.canonical(b),(a,b)
    else:
        baseline_cpu=0
        for x,y in zip(phases,control['phases']):
            assert {k:v for k,v in x.items() if k!='cpu_ns'}=={k:v for k,v in y.items() if k!='cpu_ns'}
        assert A.canonical(r.steps)==A.canonical(control['steps'])
        assert A.canonical(r.checked)==A.canonical(control['checked'])
        def plain(ds):return [{k:v for k,v in d.items() if k!='task'} for d in ds]
        assert A.canonical(plain(r.decisions))==A.canonical(plain(control['decisions']))
    # Actual proof work exactly the old unique program ledger. Every
    # named surface was expanded/typed before its request descriptor.
    pr=[rec for rec in r.pop.records.values() if rec.spec[Q.KIND]=='transport']
    assert len(pr)==len(r.checked)==sum(x['new'] for x in r.proof_requests)
    assert r.pop.work.get('transport',0)==len(pr)*len(cs)
    reuse=sum(not x['new'] for x in r.proof_requests);surface_reuse=0;first={}
    for x in r.proof_requests:
        p=x['task']
        if p in first and first[p]['surface']!=x['surface']:surface_reuse+=1
        first.setdefault(p,x)
    # Independently solve/check original mathematical condition for final
    # best certificate for each context, not merely score parity.
    results=[]
    if r.best is not None:
        p=A.distill(cs[0],R.decode(r.best['expanded']))
        for c,ch in zip(cs,r.checked[p['name']]['checks']):
            cert=ch['certificate'];assert A.verify(cert)
            val=T.fast(c.source)(c.parameters)
            assert A.C.eval_term(R.decode(cert['projected']),c.parameters)==val
            opt=A.optimize(c,cert,node_cap=f['solve_cap'],restarts=f['restarts'],seed=f['seed'])
            if opt is not None:assert opt['lower']<=val<=opt['upper']
            results.append(dict(literal=R.encode(val),optimize=opt))
    out=dict(group=group,mode=mode,arms=arms,phases=phases,steps=r.steps,decisions=r.decisions,checked=r.checked,
        proofs=r.proof_requests,results=results,events=r.pop.events,lane_ids=r.ids,final_rows=R.encode(r.rows()),work=r.pop.work,
        task_count=len(r.pop.records),unique_proofs=len(pr),reused_proofs=reuse,surface_reuse=surface_reuse,
        graph_cpu_ns=graph_cpu,baseline_cpu_ns=baseline_cpu,handler_cpu_ns=r.pop.cpu)
    if hasattr(r,'fusions'):out['fusions']=r.fusions
    print(group['id'],mode,'phases',[(x['spent'],M.score(x['best']),x['stop']) for x in phases],
          'proofs',len(pr),'reused',reuse,'distinct surface reuse',surface_reuse,'tasks',len(r.pop.records),
          'cpu',round(graph_cpu/1e9,3),'baseline',round(baseline_cpu/1e9,3),flush=True)
    return out
def strip(v):
    if isinstance(v,dict):return {k:strip(x) for k,x in v.items() if not k.endswith('_ns')}
    if isinstance(v,list):return [strip(x) for x in v]
    return v
def main():
    f=frozen();group=next(g for g in f['groups'] if g['id']==sys.argv[1]);mode=sys.argv[2]
    p=ROOT/(group['id']+'_'+mode+'.json');z=experiment(group,mode,f,control=read(p) if '--replay' in sys.argv else None)
    if '--replay' in sys.argv:assert A.canonical(strip(z))==A.canonical(strip(read(p)));print('exact task replay passed')
    else:save(p,z)
if __name__=='__main__':main()
